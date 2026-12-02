# CSI-Dashboard-Server — misst Turbulenz (1/s), loggt 10s-aggregiert auf Flash,
# serviert Dashboard + Zoom-History auf :80. 5+ Tage Historie (2 rotierende Dateien).
# Härtung: WDT (30s), Loop-Exceptions gefangen, Bounded Buffers, WiFi-Reconnect.
import gc
import json
import machine
import socket
import struct
import time

import network

from config import TRAFFIC_HOST, TRAFFIC_PORT, WIFI_PASS, WIFI_SSID

SUBC = (2, 7, 13, 18, 24, 29, 35, 40, 46, 51, 57, 62)
RING_MAX = 300  # 5 min @ 1/s Live-Chart (RAM)
TH = 0.015
DEFAULT_TAGS = ["leer", "vorne_50cm", "couch_4m", "kueche", "mehrere"]

# Flash-Log: 10s-Aggregate, 2 rotierende Dateien à ~235 KB
# Struktur pro Record: <I H H B B  = 10 B  (t, sd_max*1e4, sd_mean*1e4, n_mean, label+1)
LOG_FMT = "<IHHBB"
LOG_REC_SIZE = struct.calcsize(LOG_FMT)
LOG_FILE_MAX = 235 * 1024
LOG_FILES = ("/csi_log_a.bin", "/csi_log_b.bin")
LOG_AGG_S = 10  # Aggregationsfenster Sekunden

_ring = []  # [t, cv_std, cv_mean, n, label_idx]
_html = None
_tags = []
_label_idx = -1
_stats = {"dropped": 0, "boot_s": 0, "errors": 0, "last_err": "", "log_recs": 0}
_wdt = None
_log_idx = 0  # aktive Log-Datei
_agg = []  # 1s-Werte im Aggregationsfenster
_t_ntp = 0
_t_alive = 0  # letztes Lebenszeichen (CSI-Frame oder HTTP-Request)


# ---------------------------------------------------------------- Tags
def _load_tags():
    global _tags
    try:
        with open("tags.json") as f:
            _tags = json.load(f)
    except (OSError, ValueError):
        _tags = list(DEFAULT_TAGS)
        _save_tags()


def _save_tags():
    try:
        with open("tags.json", "w") as f:
            json.dump(_tags, f)
    except OSError:
        pass


def _urldecode(s):
    out = bytearray()
    i = 0
    b = s if isinstance(s, bytes) else s.encode()
    while i < len(b):
        c = b[i]
        if c == 0x25 and i + 2 < len(b):
            out.append(int(b[i + 1 : i + 3], 16))
            i += 3
        elif c == 0x2B:
            out.append(0x20)
            i += 1
        else:
            out.append(c)
            i += 1
    return out.decode()


# ---------------------------------------------------------------- Flash-Log
def _log_append(t, sd_max, sd_mean, mean, n_mean):
    global _log_idx
    try:
        rec = struct.pack(LOG_FMT, t, int(sd_max * 10000), int(sd_mean * 10000), min(n_mean, 255), _label_idx + 1)
        path = LOG_FILES[_log_idx]
        try:
            size = __import__("os").stat(path)[6]
        except OSError:
            size = 0
        if size >= LOG_FILE_MAX:
            _log_idx = 1 - _log_idx
            path = LOG_FILES[_log_idx]
            try:
                __import__("os").remove(path)  # ältestes überschreiben
            except OSError:
                pass
            _stats["log_recs"] = 0
        with open(path, "ab") as f:
            f.write(rec)
        _stats["log_recs"] += 1
    except OSError:
        pass


def _log_iter():
    """Alle Log-Records chronologisch (älteste Datei zuerst)."""
    import os

    sizes = []
    for p in LOG_FILES:
        try:
            sizes.append((os.stat(p)[6] // LOG_REC_SIZE, p))
        except OSError:
            sizes.append((0, p))
    sizes.sort()  # kleinere (ältere) zuerst — bei Rotation stimmt das bis auf den Umschaltmoment
    for count, p in sizes:
        if count == 0:
            continue
        with open(p, "rb") as f:
            while True:
                b = f.read(LOG_REC_SIZE * 256)
                if not b:
                    break
                for rec in struct.iter_unpack(LOG_FMT, b):
                    yield rec


def _ntp_sync():
    global _t_ntp
    try:
        import ntptime

        ntptime.settime()
        _t_ntp = time.time()
        return True
    except Exception:  # noqa: BLE001 — NTP optional
        return False


# ---------------------------------------------------------------- HTTP
def _load_html():
    global _html
    if _html is None:
        try:
            with open("dashboard.html") as f:
                _html = f.read()
        except OSError:
            _html = "<html><body>dashboard.html fehlt auf dem Device</body></html>"
    return _html


def _send_all(cli, data):
    mv = memoryview(data)
    while mv:
        sent = cli.send(mv)  # ehrt cli.settimeout -> OSError nach 2s
        mv = mv[sent:]


def _send_history(cli, q):
    """'/history' — ohne Parameter: Minuten-Aggregat (ganzes Log, kompakt).
    Mit from/to: 10s-Rohdaten für das Fenster (Zoom-Detail)."""
    frm = to = None
    if b"from=" in q:
        frm = int(q.split(b"from=")[1].split(b"&")[0])
    if b"to=" in q:
        to = int(q.split(b"to=")[1].split(b"&")[0])
    head = b"HTTP/1.0 200 OK\r\nContent-Type: application/x-ndjson\r\n\r\n"
    _send_all(cli, head)
    if frm is None:
        # Minuten-Aggregation: {t, sdx(max), sd(mean), m, n, l} pro Minute
        buckets = {}
        for t, sdx, sd, mean, n, lb in _log_iter():
            key = t // 60
            b_ = buckets.get(key)
            if b_ is None:
                buckets[key] = [t, sdx, sd, mean, n, lb, 1]
            else:
                if sdx > b_[1]:
                    b_[1] = sdx
                b_[2] = max(b_[2], sd)
                b_[3] = max(b_[3], mean)
                b_[4] = max(b_[4], n)
                b_[5] = lb
                b_[6] += 1
        for key in sorted(buckets):
            t, sdx, sd, mean, n, lb, _ = buckets[key]
            line = '{"t":%d,"sdx":%.4f,"sd":%.4f,"m":%.4f,"n":%d,"l":%d}\n' % (
                t, sdx / 10000, sd / 10000, mean / 10000, n, lb - 1)
            _send_all(cli, line.encode())
            if _wdt:
                _wdt.feed()
    else:
        for t, sdx, sd, mean, n, lb in _log_iter():
            if t < frm:
                continue
            if to is not None and t > to:
                break
            line = '{"t":%d,"sdx":%.4f,"sd":%.4f,"m":%.4f,"n":%d,"l":%d}\n' % (
                t, sdx / 10000, sd / 10000, mean / 10000, n, lb - 1)
            _send_all(cli, line.encode())
            if _wdt:
                _wdt.feed()


def _handle_http(cli):
    global _label_idx
    try:
        cli.settimeout(2)
        req = cli.recv(1024)
        path = req.split(b" ")[1] if b" " in req else b"/"
        if _wdt:
            _wdt.feed()
        if path.startswith(b"/data"):
            gc.collect()
            body = json.dumps(
                {
                    "pts": _ring,
                    "th": TH,
                    "label": _label_idx,
                    "tags": _tags,
                    "mem_free": gc.mem_free(),
                    "dropped": _stats["dropped"],
                    "uptime_s": int(time.time()) - _stats["boot_s"],
                    "errors": _stats["errors"],
                    "last_err": _stats["last_err"],
                    "log_recs": _stats["log_recs"],
                    "ntp": _t_ntp > 0,
                }
            ).encode()
            _send_all(cli, b"HTTP/1.0 200 OK\r\nContent-Type: application/json\r\n\r\n" + body)
        elif path.startswith(b"/history"):
            _send_history(cli, path.split(b"?", 1)[-1] if b"?" in path else b"")
        elif path.startswith(b"/tag"):
            q = path.split(b"?", 1)[-1]
            if q.startswith(b"i="):
                _label_idx = int(q[2:].split(b"&")[0])
            elif q.startswith(b"n="):
                name = _urldecode(q[2:].split(b"&")[0]).strip()
                if name and len(_tags) < 16:
                    _tags.append(name)
                    _save_tags()
                    _label_idx = len(_tags) - 1
            _send_all(
                cli,
                b"HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\nlabel="
                + str(_label_idx).encode(),
            )
        else:
            body = _load_html().encode()
            _send_all(cli, b"HTTP/1.0 200 OK\r\nContent-Type: text/html\r\n\r\n" + body)
    except Exception:  # noqa: BLE001 — kaputter Client darf den Server nicht killen
        pass
    finally:
        try:
            cli.close()
        except OSError:
            pass


# ---------------------------------------------------------------- Messung
def _turbulence(fr):
    d = fr[5]
    amps = []
    for i in SUBC:
        o = i * 2
        amps.append(abs(d[o]) + abs(d[o + 1]))
    m = sum(amps) / len(amps)
    if m == 0:
        return 0.0
    var = sum((a - m) ** 2 for a in amps) / len(amps)
    return (var ** 0.5) / m


def _traffic_connect():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(4)
    try:
        s.connect((TRAFFIC_HOST, TRAFFIC_PORT))
        s.setblocking(False)
        return s
    except OSError:
        s.close()
        return None


def serve():
    global _wdt, _log_idx, _agg, _t_alive
    wdt = machine.WDT(timeout=30000)
    _wdt = wdt
    _t_alive = time.ticks_ms()
    wlan = network.WLAN(network.STA_IF)
    _stats["boot_s"] = int(time.time())
    _load_tags()
    _ntp_sync()  # absolute Zeitstempel fürs Log (reboot-sicher)
    _stats["boot_s"] = int(time.time())  # NACH NTP: sonst springt uptime
    http = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    http.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    http.bind(("", 80))
    http.listen(1)
    http.setblocking(False)
    wlan.csi_enable(buffer_size=64)

    # aktive Log-Datei = die mit weniger Records (nach Reboot weitermachen)
    import os

    try:
        sizes = [os.stat(p)[6] for p in LOG_FILES]
        _log_idx = 0 if sizes[0] <= sizes[1] else 1
    except OSError:
        _log_idx = 0

    traffic = None
    t_win = time.ticks_ms()
    t_reconn = 0
    t_ntp_chk = time.ticks_ms()
    cvs = []

    while True:
        try:
            now = time.ticks_ms()
            # WDT NUR bei Lebenszeichen füttern: WiFi-Stack-Wedge (CSI-Lock)
            # tötet sonst Ping+HTTP, während der Loop den Watchdog füttert.
            # 90s totale Stille -> bewusster Reboot (Selbstheilung).
            if time.ticks_diff(now, _t_alive) < 90000:
                wdt.feed()
            fr = wlan.csi_read()
            if fr:
                cvs.append(_turbulence(fr))
                _t_alive = now
            if traffic:
                try:
                    traffic.recv(256)
                except OSError as e:
                    if e.args[0] not in (11, 35):
                        traffic.close()
                        traffic = None
            try:
                cli, _ = http.accept()
                _t_alive = time.ticks_ms()
                _handle_http(cli)
            except OSError:
                pass
            if time.ticks_diff(now, t_win) >= 1000:
                t = int(time.time())
                if cvs:
                    m = sum(cvs) / len(cvs)
                    sd = (sum((x - m) ** 2 for x in cvs) / len(cvs)) ** 0.5
                else:
                    m = sd = 0.0
                _ring.append([t, round(sd, 5), round(m, 4), len(cvs), _label_idx])
                if len(_ring) > RING_MAX:
                    del _ring[0]
                _agg.append((t, sd, m, len(cvs)))
                if len(_agg) >= LOG_AGG_S:
                    ts = [a[1] for a in _agg]
                    t_last = _agg[-1][0]
                    _log_append(
                        t_last, max(ts), sum(ts) / len(ts),
                        sum(a[2] for a in _agg) / len(_agg),
                        sum(a[3] for a in _agg) / len(_agg),
                    )
                    _agg = []
                cvs = []
                _stats["dropped"] = wlan.csi_dropped()
                t_win = now
                gc.collect()
            if time.ticks_diff(now, t_reconn) > 5000:
                if traffic is None:
                    traffic = _traffic_connect()
                if not wlan.isconnected():
                    wlan.connect(WIFI_SSID, WIFI_PASS)
                t_reconn = now
            if time.ticks_diff(now, t_ntp_chk) > 3600_000:
                if _ntp_sync():
                    _stats["boot_s"] = int(time.time())
                t_ntp_chk = now
        except Exception as e:  # noqa: BLE001 — zählt und weiter, Traceback für Diagnose
            import io
            import sys

            _stats["errors"] += 1
            try:
                buf = io.StringIO()
                sys.print_exception(e, buf)
                _stats["last_err"] = buf.getvalue()[:150]
            except Exception:
                _stats["last_err"] = repr(e)[:60]
            time.sleep_ms(100)

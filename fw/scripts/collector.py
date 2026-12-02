#!/usr/bin/env python3
"""CSI-Collector — streamt Dashboard-Daten des ESP32 in ein JSONL-Archiv.

Läuft auf einem Dauerbrenner (z.B. ssh lubu) oder lokal. Pollt /data alle
INTERVAL Sekunden, hängt neue Punkte an csi_stream.jsonl an (dedupliziert
per Zeitstempel, erkennt Device-Reboots). Rotation: ab MAX_MB wird die
Datei gzipped und ein neues Archiv begonnen; MAX_ARCHIVE alte bleiben.

Speicherbedarf: ~4.7 MB/Tag roh, gzipped ~10x kleiner. Default-Politik:
5 MB aktiv + 3 Archive (rotiert) ≈ deutlich unter 20 MB Gesamtobergrenze.

Usage (auf lubu):
    nohup python3 collector.py --host 192.168.0.209 --dir ~/csi/ \\
        > ~/csi/collector.log 2>&1 &

Stoppen: pkill -f collector.py
"""
import argparse
import gzip
import json
import os
import shutil
import subprocess
import time
import urllib.request

ACTIVE = "csi_stream.jsonl"


def fetch(url: str, timeout: int = 8) -> bytes:
    """GET url — urllib, mit curl-Fallback (macOS Local-Network-Permission)."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read()
    except OSError as e:
        errno = getattr(e, "errno", None) or getattr(getattr(e, "reason", None), "errno", None)
        if errno == 65 and shutil.which("curl"):
            out = subprocess.run(
                ["curl", "-s", "--max-time", str(timeout), url],
                capture_output=True,
                timeout=timeout + 4,
            )
            if out.returncode == 0 and out.stdout:
                return out.stdout
        raise


def rotateIfNeeded(d: str, max_mb: int, keep: int) -> None:
    p = os.path.join(d, ACTIVE)
    if not os.path.exists(p) or os.path.getsize(p) < max_mb * 1024 * 1024:
        return
    # vorhandene Archive hochzählen, älteste löschen
    arcs = sorted(
        f for f in os.listdir(d) if f.startswith("csi_stream.") and f.endswith(".jsonl.gz")
    )
    while len(arcs) >= keep:
        os.remove(os.path.join(d, arcs.pop(0)))
    n = len(arcs) + 1
    dst = os.path.join(d, f"csi_stream.{n}.jsonl.gz")
    with open(p, "rb") as fin, gzip.open(dst, "wb", compresslevel=6) as fout:
        while True:
            chunk = fin.read(65536)
            if not chunk:
                break
            fout.write(chunk)
    os.remove(p)
    print(f"rotiert -> {dst}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True, help="ESP32-IP oder -Name")
    ap.add_argument("--dir", default=".", help="Ablageverzeichnis")
    ap.add_argument("--interval", type=float, default=10.0)
    ap.add_argument("--max-mb", type=float, default=5.0, help="Rotate-Limit der aktiven Datei")
    ap.add_argument("--keep", type=int, default=3, help="Anzahl .gz-Archive")
    args = ap.parse_args()

    os.makedirs(args.dir, exist_ok=True)
    url = f"http://{args.host}/data"
    last_t = -1
    t_offset = 0  # Device-Reboots: Zeit springt zurück -> Offset summieren
    reboot_n = 0

    while True:
        try:
            d = json.loads(fetch(url).decode())
            new = []
            for p in d.get("pts", []):
                t = p[0] + t_offset
                if t <= last_t:
                    if t + 300 < last_t:  # deutlicher Rücksprung = Reboot
                        t_offset = last_t + 1 - p[0]
                        t = p[0] + t_offset
                        reboot_n += 1
                        print(f"device reboot erkannt (#{reboot_n}), offset={t_offset}")
                    else:
                        continue
                new.append(
                    {"t": t, "cv_std": p[1], "cv_mean": p[2], "n": p[3],
                     "label": (d.get("tags") or ["unbestimmt"])[p[4]] if p[4] >= 0 else "unbestimmt"}
                )
                last_t = t
            if new:
                with open(os.path.join(args.dir, ACTIVE), "a") as f:
                    for rec in new:
                        f.write(json.dumps(rec, separators=(",", ":")) + "\n")
                print(f"+{len(new)} pts (insgesamt offset {t_offset}, reboots {reboot_n})")
            rotateIfNeeded(args.dir, args.max_mb, args.keep)
        except Exception as e:  # noqa: BLE001 — Device down o.ä.: weitersuchen
            print("poll error:", e)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()

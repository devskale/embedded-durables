# CSI-Prototype Level 2 — Turbulenz-Detector.
# Pro Sekunde: CV-Turbulenz über 12 verteilte Subcarrier (ESPectre-Prinzip).
# Ausgabe: t, pps, cv_std, cv_mean — einfach zu plotten/analysieren.
# Protokoll: Phase 1 (0-60s) Raum LEER, Phase 2 (60-120s) Bewegung im Raum.
import socket
import time

import network

MAC_HOST = "192.168.0.248"
MAC_PORT = 8124

# 12 verteilte Subcarrier-Indizes (0..63), Ränder/DC gemieden
SUBC = (2, 7, 13, 18, 24, 29, 35, 40, 46, 51, 57, 62)

w = network.WLAN(network.STA_IF)
c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
c.settimeout(5)
c.connect((MAC_HOST, MAC_PORT))
c.setblocking(False)
w.csi_enable(buffer_size=64)


def frame_turbulence(fr):
    """CV über 12 Subcarrier-Amplituden (L1-Norm statt sqrt: schnell, monoton)."""
    d = fr[5]
    amps = []
    for i in SUBC:
        o = i * 2
        amps.append(abs(d[o]) + abs(d[o + 1]))
    m = sum(amps) / len(amps)
    if m == 0:
        return 0.0
    var = sum((a - m) ** 2 for a in amps) / len(amps)
    # std/m = CV; Varianz vermeiden: CV² = var/m²
    return (var ** 0.5) / m


DUR = 120
t_start = time.ticks_ms()
t_win = t_start
cvs = []
n_win = 0
while time.ticks_diff(time.ticks_ms(), t_start) < DUR * 1000:
    fr = w.csi_read()
    if fr:
        cvs.append(frame_turbulence(fr))
        n_win += 1
    try:
        c.recv(256)
    except OSError:
        pass
    if time.ticks_diff(time.ticks_ms(), t_win) >= 1000:
        t_rel = time.ticks_diff(time.ticks_ms(), t_start) // 1000
        if cvs:
            m = sum(cvs) / len(cvs)
            sd = (sum((x - m) ** 2 for x in cvs) / len(cvs)) ** 0.5
            print(f"{t_rel:4d}s n={n_win:3d} cv_mean={m:.4f} cv_std={sd:.4f}")
        cvs = []
        n_win = 0
        t_win = time.ticks_ms()
c.close()
print("done")

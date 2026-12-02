#!/usr/bin/env python3
"""MicroPython-Port des ertrag()-Kerns aus sw/pv/schaetzung.py (ADR-0002:
die EINE Physik-Kette — Firmware erbt sie, keine Zweit-Implementierung).

Läuft unverändert auf CPython (Selftest im Verify-Gate) und auf
MicroPython (ESP32-C3). Keine Imports außerhalb der Stdlib, keine
Datums-Bibliothek — der Node kennt sein Datum aus NTP/RTC.

API:
    leistung(ghi_wm2, panel_w, eta=0.6) -> W (== Wh der Stunde)
    tages_energie(ghi_werte, panel_w, eta=0.6) -> Wh/Tag
    bedarf_wh_tag(gefixt=True) -> 0.044 / 0.163 (panel-groessen.md)
    entscheidung(ertrag_wh, bedarf_wh) -> "normal"|"sparmodus"|"nachholmodus"

Die Entscheidung ist der smart-v2-Kern (BACKLOG #1): morgens Erwartung vs.
Bedarf vergleichen, statt reaktiv auf SoC zu warten.
"""
from __future__ import annotations

ETA_DEFAULT = 0.6                  # sw/pv/schaetzung.py (formeln-web-abgleich.md)
STC = 1000.0                       # W/m² Nennpunkt
BEDARF_WH_TAG = {"gefixt": 0.044, "ungefixt": 0.163}   # panel-groessen.md


def leistung(ghi_wm2, panel_w, eta=ETA_DEFAULT):
    # type: (float, float, float) -> float
    """W einer Stunde mit Stundenmittel GHI (== Wh der Stunde)."""
    return ghi_wm2 / STC * panel_w * eta


def tages_energie(ghi_werte, panel_w, eta=ETA_DEFAULT):
    # type: (list, float, float) -> float
    """Wh/Tag aus stündlichen GHI-Werten (W/m²)."""
    s = 0.0
    for g in ghi_werte:
        if g:
            s += g
    return s / STC * panel_w * eta


def bedarf_wh_tag(gefixt=True):
    # type: (bool) -> float
    return BEDARF_WH_TAG["gefixt" if gefixt else "ungefixt"]


def entscheidung(ertrag_wh, bedarf_wh):
    # type: (float, float) -> str
    """smart-v2 Lastmodus: Erwartung vs. Bedarf (ADR-0003).

    Ratio < 0.8  → "sparmodus"   (sofort runterstufen, nicht auf SoC warten)
    Ratio > 1.5  → "nachholmodus" (kalibrieren/senden, Energie ist da)
    sonst        → "normal"
    Degrade: bei ertrag_wh=None → "normal" (alter reaktiver Pfad, kein Regress).
    """
    if ertrag_wh is None:
        return "normal"
    if bedarf_wh <= 0:
        return "nachholmodus"
    r = ertrag_wh / bedarf_wh
    if r < 0.8:
        return "sparmodus"
    if r > 1.5:
        return "nachholmodus"
    return "normal"


# ------------------------------------------------------------- Selftest
# Identisch zur CPython-Referenz (sw/pv/schaetzung.py _selftest #1–#2):
# läuft im Verify-Gate UND auf dem Node (import ertrag_mp; ertrag_mp._selftest())

def _selftest():
    # 1. panel-groessen.md: 1h @1000 + 0.5h @500, 0.5 W Panel → 0.45 Wh
    e = tages_energie([1000.0, 500.0, 0.0], 0.5)
    assert abs(e - 0.45) < 1e-9, "Rechenbeispiel panel-groessen.md"
    # 2. STC: 0.5 W Panel → 0.3 W
    assert leistung(1000.0, 0.5) == 0.3, "STC-Check"
    # 3. Linearität in panel_w
    serie = [0, 200, 700, 300, 50]
    e05 = tages_energie(serie, 0.5)
    e20 = tages_energie(serie, 2.0)
    assert abs(e20 - 4.0 * e05) < 1e-9, "Linearität"
    # 4. None-Werte (Open-Meteo liefert nachts None) → 0
    assert tages_energie([None, 100.0], 1.0) == tages_energie([0.0, 100.0], 1.0)
    # 5. smart-v2 Entscheidung
    b = bedarf_wh_tag(True)
    assert entscheidung(None, b) == "normal", "Degrade ohne Forecast"
    assert entscheidung(b * 0.5, b) == "sparmodus"
    assert entscheidung(b * 2.0, b) == "nachholmodus"
    assert entscheidung(b * 1.0, b) == "normal"
    print("ertrag_mp selftest: alle Assertionen grün")
    return 0


if __name__ == "__main__":
    _selftest()

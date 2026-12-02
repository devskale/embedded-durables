#!/usr/bin/env python3
"""PV-Schätzmodul — GHI → Ertrag für flache Mini-Panels (durables v2).

Quell-agnostisch: nimmt stündliche GHI-Serien im Schema von `daten_holen.py`
({"t", "ghi_wm2", ...}) oder Open-Meteo ("hourly" dict) und rechnet Ertrag.
Kein Netz, kein Datei-IO (Lader akzeptieren dicts) — das Modul ist der
gemeine Kern für `vorhersage.py`, Simulation und künftiges Tooling.

Ertragskette (formeln-web-abgleich.md, flach liegende Mini-Panels):
  Wh = GHI_Whm²/1000 × Panel-W × η        (η = 0,6 gesamt: schwaches Licht
  + Lader-Verluste; GHI ist für flache Panels die Physik)

Rollen je Tag: "vergangen" (Schätzwert aus Rückblick), "heute" (Teiltag),
"prognose" (Vorhersage).

Upgrade-Pfade (bewusst NICHT hier): Neigung/Azimut (POA-Transposition),
Temperatur-Derating, MicroPython-Port — siehe pv/README.md.

CLI:
  python3 schaetzung.py --selftest    # Assertionen ohne Netz
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime

ETA_DEFAULT = 0.6                  # Ertragskette gesamt (formeln-web-abgleich.md)
STC = 1000.0                       # W/m² Nennleistungspunkt
BEDARF_WH_TAG = {"gefixt": 0.044, "ungefixt": 0.163}   # Node (panel-groessen.md)


# ------------------------------------------------------------- Kernformeln

def leistung(ghi_wm2: float, panel_w: float, eta: float = ETA_DEFAULT) -> float:
    """Leistung W einer Stunde mit Stundenmittel GHI (W/m²).

    Da das Stundenmittel × 1 h = Wh, ist der Rückgabewert zugleich
    die Energie der Stunde in Wh.
    """
    return ghi_wm2 / STC * panel_w * eta


def tages_energie(ghi_werte, panel_w: float, eta: float = ETA_DEFAULT) -> float:
    """Wh/Tag aus stündlichen GHI-Werten (W/m²)."""
    return sum((g or 0.0) for g in ghi_werte) / STC * panel_w * eta


# ------------------------------------------------------------- Tages-Serie

def _norm_tag(t: str) -> str:
    """'20260108:1300' (PVGIS) oder '2026-01-08T13:00' (Open-Meteo) → ISO-Tag."""
    if "-" in t:
        return t[:10]
    return f"{t[0:4]}-{t[4:6]}-{t[6:8]}"


def tages_serie(stunden, heute: date | None = None) -> list[dict]:
    """Stunden → Tages-Summen GHI (Wh/m²) + Rolle je Tag.

    Input: Records mit "t" + "ghi_wm2" (daten_holen-Schema) — Listen von
    dicts oder ein Open-Meteo-"hourly" dict {"time": [...], "shortwave_radiation": [...]}.
    """
    if isinstance(stunden, dict):
        stunden = [{"t": t, "ghi_wm2": g}
                   for t, g in zip(stunden["time"], stunden["shortwave_radiation"])]
    summe: dict[str, float] = {}
    for s in stunden:
        g = s["ghi_wm2"]
        if g is None:
            g = 0.0
        tag = _norm_tag(s["t"])
        summe[tag] = summe.get(tag, 0.0) + float(g)
    heute = heute or date.today()
    # TMY-Monate stammen aus verschiedenen Jahren — dann nach MM-DD sortieren
    # (chronologische Monatsfolge), sonst nach ISO-Datum (Forecast: Dec→Jan).
    jahre = {t[:4] for t in summe}
    schluessel = (lambda t: t[5:]) if len(jahre) > 1 else (lambda t: t)
    out = []
    for tag in sorted(summe, key=schluessel):
        d0 = date.fromisoformat(tag)
        rolle = "vergangen" if d0 < heute else ("heute" if d0 == heute else "prognose")
        out.append(dict(t=tag, rolle=rolle, ghi_whm2=round(summe[tag], 1)))
    return out


def ertrag(tage, panel_w: float, eta: float = ETA_DEFAULT) -> list[dict]:
    """η-Kette je Tag → + "ertrag_wh". Linear in panel_w."""
    f = panel_w * eta / STC
    return [{**t, "ertrag_wh": round(t["ghi_whm2"] * f, 2)} for t in tage]


def kwh_pro_kwp(tage, eta: float = ETA_DEFAULT) -> list[dict]:
    """Haushalts-Näherung: kWh/kWp/Tag (ohne Neigung/Temperatur-Korrektur)."""
    return [{**t, "kwh_kwp": round(t["ghi_whm2"] / 1000.0 * eta, 3)} for t in tage]


def tmy_monatsreferenz(tmy_daten: dict, eta: float = ETA_DEFAULT) -> dict[int, float]:
    """Monatsmittel Tages-GHI aus TMY-JSON (daten_holen-Schema) → kWh/kWp/Tag."""
    monat: dict[int, list[float]] = {}
    for s in tmy_daten["stunden"]:
        m = int(_norm_tag(s["t"])[5:7])
        monat.setdefault(m, []).append(s["ghi_wm2"])
    return {m: round(sum(v) / len(v) * 24 * eta / STC, 3) for m, v in monat.items()}


# ------------------------------------------------------------- Selftest

def _selftest() -> int:
    hier = os.path.dirname(os.path.abspath(__file__))

    # 1. Rechenbeispiel aus panel-groessen.md: 0,5 W × 1,5 h × 0,6 = 0,45 Wh
    assert abs(tages_energie([1000.0, 500.0, 0.0], 0.5) - 0.45) < 1e-9, \
        "panel-groessen Rechenbeispiel (1h @1000 + 0.5h @500 ... )"
    #    (1000 Wh/m² + 500 Wh/m²)/1000 × 0,5 × 0,6 = 0,45 — 1,5 Sonnenstunden
    assert leistung(1000.0, 0.5) == 0.3, "STC: 0.5 W Panel → 0.3 W"

    # 2. Linearität in panel_w
    serie = [{"t": "20260615", "ghi_wm2": g} for g in (0, 200, 700, 300, 50)]
    e05 = tages_energie([s["ghi_wm2"] for s in serie], 0.5)
    e20 = tages_energie([s["ghi_wm2"] for s in serie], 2.0)
    assert abs(e20 - 4.0 * e05) < 1e-9, "Linearität 2 W = 4 × 0,5 W"

    # 3. Normalisierung beider t-Formate → gleiche Tages-Serie
    a = tages_serie([{"t": "20260108:1300", "ghi_wm2": 100},
                     {"t": "20260108:1400", "ghi_wm2": 90}])
    b = tages_serie({"time": ["2026-01-08T13:00", "2026-01-08T14:00"],
                     "shortwave_radiation": [100, 90]}, heute=date(2026, 1, 8))
    assert [t["ghi_whm2"] for t in a] == [t["ghi_whm2"] for t in b] == [190.0]
    assert b[0]["rolle"] == "heute", "Rolle 'heute' am gleichen Tag"

    # 4. Rollen: gestern/heute/morgen
    d = date(2026, 11, 8)
    r = tages_serie([{"t": "20261107:1200", "ghi_wm2": 100},
                     {"t": "20261108:1200", "ghi_wm2": 100},
                     {"t": "20261109:1200", "ghi_wm2": 100}], heute=d)
    assert [t["rolle"] for t in r] == ["vergangen", "heute", "prognose"]

    # 5. TMY-Monatsreferenz aus echtem Datensatz: Juni ≫ Dezember
    with open(os.path.join(hier, "daten", "pvgis-tmy.json")) as f:
        tmy = json.load(f)
    ref = tmy_monatsreferenz(tmy)
    assert set(ref) == set(range(1, 13)), "12 Monate"
    assert ref[6] > 5 * ref[12], f"Saisonverlauf Juni {ref[6]} vs Dez {ref[12]}"
    # 7. TMY-Tages-Serie ist chronologisch Jan→Dez (MM-DD-Sort bei gemischten Jahren)
    tmy_tage = tages_serie(tmy["stunden"], heute=date(2007, 1, 1))
    monate = [int(t["t"][5:7]) for t in tmy_tage]
    assert monate == sorted(monate), f"TMY-Monatsfolge {monate[:6]}…"
    jahr = sum(ref[m] * 30.44 for m in ref)
    assert 700 < jahr < 820, f"TMY-Jahresertrag kWh/kWp ≈ 770 (η=0,6), war {jahr:.0f}"

    # 6. pvgis-2020 Cross-Check: Jahres-Ertrag ≈ 1264 kWh/m² × 0,6 ≈ 758 kWh/kWp
    with open(os.path.join(hier, "daten", "pvgis-2020.json")) as f:
        j2020 = json.load(f)
    tage = tages_serie(j2020["stunden"], heute=date(2020, 6, 15))
    kwp = kwh_pro_kwp(tage)
    jahr_kwh = sum(t["kwh_kwp"] for t in kwp)
    # 2020 hat 8760 h → 365 Tage; Toleranz 1 % um die Roh-Daten-Summe
    roh = sum(s["ghi_wm2"] for s in j2020["stunden"]) / 1000.0
    assert abs(jahr_kwh - roh * 0.6) / roh < 0.01, \
        f"2020: Modul {jahr_kwh:.0f} vs Roh {roh:.0f} × 0,6"

    print("selftest: alle Assertionen grün")
    print(f"  TMY-Referenz (kWh/kWp/Tag): Jun {ref[6]}, Dez {ref[12]}, "
          f"Jahres-Ø {jahr/365:.2f}")
    print(f"  pvgis-2020: Jahres-Ertrag 1 kWp × η: {jahr_kwh:.0f} kWh "
          f"(Roh {roh:.0f} kWh/m²)")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(_selftest())
    ap.print_help()

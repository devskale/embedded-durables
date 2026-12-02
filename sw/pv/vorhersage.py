#!/usr/bin/env python3
"""Hybrid-Solarleistungsabschätzung — Historie (Schätzwerte) + Wettervorausschau.

Eine API, eine kontinuierliche Serie: Open-Meteo Forecast liefert
stündliche shortwave_radiation (GHI, W/m²) für die Vergangenheit
(past_days, Reanalyse/Modell) UND die Zukunft (forecast_days, Vorhersage)
— kein Key, kein Datensatz-Bruch in der Mitte (siehe pv/README.md, Quelle #4).

Ertragskette (formeln-web-abgleich.md, flache Mini-Panels):
  Wh/Tag = Σ_h GHI_h/1000 × Panel-W × η      (η = 0,6 gesamt: schwaches
  Licht + Lader-Verluste; für flach liegende Panels ist GHI die Physik)

Rollen je Tag:
  "vergangen" — Schätzwert aus Wetter-Rückblick
  "heute"     — Teiltag (Mischung, im Diagramm separat gefärbt)
  "prognose"  — Vorhersage

CLI:
  python3 vorhersage.py                      # 14d zurück, 7d voraus, 0,5/1/2 W
  python3 vorhersage.py --ort wien,neusiedl-am-see   # definierte Standorte
  python3 vorhersage.py --lat 47.07 --lon 15.44      # beliebiger Standort
  python3 vorhersage.py --stunden            # + stündliche W/m²-Tabelle
  python3 vorhersage.py --past 30 --fwd 10   # Fenster ändern
  python3 vorhersage.py --watt 1             # nur 1-W-Panel
  python3 vorhersage.py --html               # diagramm.html generieren (1. Ort)
  python3 vorhersage.py --json               # Serien je Ort auf stdout

Standorte: siehe standorte.py (wien, neusiedl-am-see); TMY-Referenz gibt es
nur für Wien (PVGIS-Datensatz Wien-only).

Cache: pv/daten/open-meteo-<ort>-<heute>.json (Rohdaten je Run überschrieben).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)           # Import auch aus dem Repo-Root
import schaetzung as sch
import standorte

ZIEL = os.path.join(HERE, "daten")
LAT, LON = 48.208, 16.373          # Wien (wie daten_holen.py)
ETA = sch.ETA_DEFAULT              # Ertragskette gesamt (formeln-web-abgleich)
PANELS_DEFAULT = [0.5, 1.0, 2.0]   # W — flache Mini-Panels aus panel-groessen.md


def http(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "durables-v2/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def open_meteo(lat: float, lon: float, past: int, fwd: int) -> dict:
    """Stündliche GHI + T2m: Vergangenheit und Forecast aus einem Call."""
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "hourly": "shortwave_radiation,temperature_2m",
        "past_days": past, "forecast_days": fwd,
        "timezone": "auto",          # lokale Tagesgrenzen
    })
    return json.loads(http(f"https://api.open-meteo.com/v1/forecast?{q}"))


def tmy_daten_laden() -> dict:
    """TMY-JSON (daten_holen-Schema) laden — Modul rechnet die Referenz."""
    pfad = os.path.join(ZIEL, "pvgis-tmy.json")
    with open(pfad) as f:
        return json.load(f)


def sanity(tage: list[dict], panel_w: list[float], eta: float,
           tmy: dict[int, float] | None) -> str:
    g = [t["ghi_whm2"] for t in tage]
    rollen = {r: sum(1 for t in tage if t["rolle"] == r) for r in
              ("vergangen", "heute", "prognose")}
    p0 = panel_w[0]
    e = [t["ghi_whm2"] * p0 * eta / 1000.0 for t in tage]
    ref = ""
    if tmy:
        m0 = [tmy[int(t["t"][5:7])] * p0 for t in tage]        # kWh/kWp -> Wh für p0
        ref = f" vs. TMY-Ø {sum(m0)/len(m0):.2f} Wh/Tag"
    return (f"open-meteo: {len(tage)} Tage ({rollen['vergangen']} zurück/"
            f"{rollen['heute']} heute/{rollen['prognose']} voraus), "
            f"GHI Ø {sum(g)/len(g)/1000:.2f}, Min {min(g)/1000:.2f}, "
            f"Max {max(g)/1000:.2f} kWh/m²/Tag | {p0:g} W × η: "
            f"Ø {sum(e)/len(e):.2f} Wh/Tag{ref}")


# ---------------------------------------------------------------- diagramm

def html_schreiben(pfad: str, meta: dict, tage: list[dict],
                   panel_w: list[float], eta: float, tmy: dict[int, float]) -> None:
    """Diagramm mit inline Daten — Chart.js via CDN, kein Server nötig."""
    labels = [f"{int(t['t'][8:10]):02d}.{int(t['t'][5:7]):02d}." for t in tage]
    daten = {
        "labels": labels,
        "rolle": [t["rolle"] for t in tage],
        "jetztIdx": next(i for i, t in enumerate(tage) if t["rolle"] == "heute"),
        "kwh_kwp": [round(t["ghi_whm2"] * eta / 1000.0, 3) for t in tage],
        "tmy_kwh_kwp": [tmy[int(t["t"][5:7])] for t in tage] if tmy else None,
        "panels": [sch.ertrag(tage, w, eta) for w in panel_w],
        "watt": panel_w,
        "bedarf": sch.BEDARF_WH_TAG,
        "meta": meta,
    }
    payload = json.dumps(daten, ensure_ascii=False)
    with open(os.path.join(HERE, "diagramm.template.html")) as f:
        tpl = f.read()
    with open(pfad, "w") as f:
        f.write(tpl.replace("/*__DATEN__*/null", payload))
    print(f"Diagramm -> {pfad}")


# ---------------------------------------------------------------- main

def ort_liste(args, ap) -> list[tuple[str, float, float]]:
    """--ort (mehrfach/kommasepariert) oder --lat/--lon → [(label, lat, lon)]."""
    hat_ort = bool(args.ort)
    hat_koord = (args.lat != LAT or args.lon != LON)
    if hat_ort and hat_koord:
        ap.error("--ort und --lat/--lon schließen sich aus "
                 "(Standorte: python3 standorte.py)")
    if hat_ort:
        namen = [n.strip().lower() for o in args.ort for n in o.split(",") if n.strip()]
        return [standorte.resolve(n) for n in namen]
    if args.lat == LAT and args.lon == LON:
        return [("wien", LAT, LON)]          # Default = Wien (mit TMY-Referenz)
    return [(f"koord-{args.lat:.3f}_{args.lon:.3f}", args.lat, args.lon)]


def stunden_tabelle(hourly: dict) -> str:
    """Stündliche W/m² als Tag × 24-Stunden-Tabelle (kompakt)."""
    t, ghi = hourly["time"], hourly["shortwave_radiation"]
    pro_tag: dict[str, list[str]] = {}
    for tt, g in zip(t, ghi):
        pro_tag.setdefault(tt[:10], []).append(f"{g or 0:>5.0f}")
    kopf = "Datum       " + " ".join(f"{h:>5d}" for h in range(24))
    return kopf + "\n" + "\n".join(f"{tag} " + " ".join(v) for tag, v in pro_tag.items())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--past", type=int, default=14, help="Tage zurück (max 92)")
    ap.add_argument("--fwd", type=int, default=7, help="Tage Forecast (max 16)")
    ap.add_argument("--watt", default=",".join(str(w) for w in PANELS_DEFAULT),
                    help="Panel-Watt, kommasepariert (default 0.5,1,2)")
    ap.add_argument("--ort", action="append", default=None, metavar="NAME[,NAME]",
                    help="definierte Standorte (mehrfach/kommasepariert, "
                         "Liste: python3 standorte.py)")
    ap.add_argument("--lat", type=float, default=LAT, help="beliebiger Standort")
    ap.add_argument("--lon", type=float, default=LON, help="beliebiger Standort")
    ap.add_argument("--eta", type=float, default=ETA)
    ap.add_argument("--stunden", action="store_true",
                    help="stündliche W/m²-Tabelle + Block im JSON")
    ap.add_argument("--html", nargs="?", const="diagramm.html", default=None,
                    help="diagramm.html generieren (optional Pfad, 1. Standort)")
    ap.add_argument("--json", action="store_true", help="Serien auf stdout (Liste je Ort)")
    args = ap.parse_args()
    panel_w = [float(x) for x in args.watt.split(",")]
    heute = date.today()
    orte = ort_liste(args, ap)
    tmy_wien = sch.tmy_monatsreferenz(tmy_daten_laden(), args.eta)
    os.makedirs(ZIEL, exist_ok=True)
    blocks, html_daten = [], None

    for ort, lat, lon in orte:
        roh = open_meteo(lat, lon, args.past, args.fwd)
        cache = os.path.join(ZIEL, f"open-meteo-{ort}-{heute.isoformat().replace('-', '')}.json")
        meta = dict(quelle="open-meteo-forecast", ort=ort, lat=lat, lon=lon,
                    stand=datetime.now().isoformat(timespec="minutes"),
                    past_days=args.past, forecast_days=args.fwd,
                    einheit="W/m² (Stundenmittel, lokale Zeit)")
        with open(cache, "w") as f:
            json.dump({**meta, "hourly": roh["hourly"]}, f, separators=(",", ":"))

        tage = sch.tages_serie(roh["hourly"], heute)
        # TMY-Referenz gibt es nur für Wien (PVGIS-Datensatz Wien-only)
        tmy = tmy_wien if ort == "wien" else None
        print(sanity(tage, panel_w, args.eta, tmy_wien if tmy else None),
              "->", os.path.basename(cache))
        if args.stunden:
            print(stunden_tabelle(roh["hourly"]))

        if args.json:
            blocks.append({**meta, "eta": args.eta, "panel_w": panel_w,
                           "tmy_kwh_kwp": tmy,
                           "bedarf_wh_tag": sch.BEDARF_WH_TAG,
                           **({"stunden": roh["hourly"]} if args.stunden else {}),
                           "tage": [{**t, "ertrag_wh": {f"{w:g}W": round(
                               t["ghi_whm2"] * w * args.eta / 1000.0, 2) for w in panel_w}}
                               for t in tage]})
        if args.html and html_daten is None:
            html_daten = (meta, tage, tmy)

    if args.json:
        print(json.dumps(blocks, ensure_ascii=False, indent=2))
    if args.html:
        if len(orte) > 1:
            print(f"Hinweis: --html nutzt den 1. Standort ({html_daten[0]['ort']}) "
                  f"— Diagramm ist Single-Location.")
        meta, tage, tmy = html_daten
        pfad = args.html if os.path.isabs(args.html) else os.path.join(HERE, args.html)
        html_schreiben(pfad, meta, tage, panel_w, args.eta, tmy)


if __name__ == "__main__":
    main()

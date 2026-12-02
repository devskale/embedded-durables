#!/usr/bin/env python3
"""Stündliche Sonneneinstrahlung Wien holen — die Datenbasis von durables v2.

Quellen (frei, kein Key, Stand 2026-10-26 live verifiziert):
  pvgis     PVGIS v5.3 / SARAH2 (EU-JRC, Satellit)  — G(i) W/m² + T2m, 2005–2023
            https://re.jrc.ec.europa.eu/api/v5_3/seriescalc
  geosphere Geosphere Austria, Station Wien-Hohe Warte (Messung!) — GSW W/m²
            https://dataset.api.hub.geosphere.at/v1/station/historical/klima-v1-1h

Einheiten: Stundenwerte in W/m² (Leistung); Wh/m² = W/m² × 1 h pro Stunde.
Tages-/Jahres-Energie = Summe der Stundenwerte (Wh/m²).

CLI:
  python3 daten_holen.py                 # TMY + Jahre 2019/2020/2023 + Geosphere 2020
  python3 daten_holen.py 2015 2016 tmy   # nur diese

Ausgabe: pv/daten/*.json  — {"quelle", "jahr", "einheit", "stunden": [...]}
Jede Stunde: {"t": "YYYYMMDD:HHMM", "ghi_wm2": float, "t2m": float|null}
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HERE, "daten")
LAT, LON = 48.208, 16.373          # Wien
GEOSPHERE_STATION = 5904           # Wien-Hohe Warte


def http(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "durables-v2/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def pvgis_jahr(jahr: int | None) -> dict:
    """jahr=None → TMY via tmycalc (Monate aus verschiedenen Jahren)."""
    if jahr is None:
        url = (f"https://re.jrc.ec.europa.eu/api/v5_3/tmy?"
               f"lat={LAT}&lon={LON}&outputformat=json&browser=0")
        d = json.loads(http(url))
        stunden = [{"t": r["time(UTC)"], "ghi_wm2": r["G(h)"], "t2m": r["T2m"]}
                   for r in d["outputs"]["tmy_hourly"]]
        monate = d["outputs"]["months_selected"]
        return dict(quelle="pvgis-tmy", jahr=None,
                    einheit="W/m² (Stundenmittel)",
                    monate_aus_jahren=monate, stunden=stunden)
    url = (f"https://re.jrc.ec.europa.eu/api/v5_3/seriescalc?"
           f"lat={LAT}&lon={LON}&startyear={jahr}&endyear={jahr}"
           f"&pvcalculation=0&outputformat=json&browser=0")
    d = json.loads(http(url))
    stunden = [{"t": r["time"], "ghi_wm2": r["G(i)"], "t2m": r["T2m"]}
               for r in d["outputs"]["hourly"]]
    return dict(quelle=f"pvgis-{jahr}", jahr=jahr,
                einheit="W/m² (Stundenmittel)", stunden=stunden)


def geosphere_jahr(jahr: int) -> dict:
    """Stationsmessung Globalstrahlung (GSW) Hohe Warte, hourly, UTC."""
    url = (f"https://dataset.api.hub.geosphere.at/v1/station/historical/klima-v1-1h"
           f"?parameters=GSW&station_ids={GEOSPHERE_STATION}"
           f"&start={jahr}-01-01&end={jahr}-12-31")
    d = json.loads(http(url))
    ts = d.get("timestamps", [])
    vals = d["features"][0]["properties"]["parameters"]["GSW"]["data"]
    stunden = [{"t": t[:16].replace("T", " "), "ghi_wm2": v}
               for t, v in zip(ts, vals)]
    return dict(quelle=f"geosphere-{GEOSPHERE_STATION}", jahr=jahr,
                einheit="W/m² (Stundenmittel, Messung)", stunden=stunden)


def sanity(d: dict) -> str:
    """Jahres-/Tages-Energie in kWh/m² + Zahl gültiger Stunden."""
    g = [s["ghi_wm2"] for s in d["stunden"] if s["ghi_wm2"] is not None]
    jahr_whm2 = sum(g)
    tage = [sum(g[i:i + 24]) for i in range(0, len(g) - 23, 24)]
    return (f"{d['quelle']}: {len(g)} h gültig, Jahr {jahr_whm2/1000:.0f} kWh/m², "
            f"Tages-Ø {jahr_whm2/1000/len(tage):.2f}, Tages-Min {min(tage)/1000:.2f}, "
            f"Tages-Max {max(tage)/1000:.2f} kWh/m²")


def main() -> None:
    wunsch = sys.argv[1:] or ["tmy", "2019", "2020", "2023", "g2020"]
    os.makedirs(ZIEL, exist_ok=True)
    for w in wunsch:
        if w == "tmy":
            d = pvgis_jahr(None)
        elif w.startswith("g"):
            d = geosphere_jahr(int(w[1:]))
        else:
            d = pvgis_jahr(int(w))
        pfad = os.path.join(ZIEL, f"{d['quelle']}.json")
        with open(pfad, "w") as f:
            json.dump(d, f, separators=(",", ":"))
        print(sanity(d), "->", os.path.basename(pfad))


if __name__ == "__main__":
    main()

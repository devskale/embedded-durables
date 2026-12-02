#!/usr/bin/env python3
"""energie-api — Prototyp auf pi5.

Lastprofile (APCS synthload, in Postgres) + Solarleistungsabschätzung
(durables/pv-Module: schaetzung/standorte/vorhersage). FastAPI, Port 8008.

Start (Prototyp):  ~/apps/energie-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8008
"""
from __future__ import annotations

import json
import os
import sys
import datetime as dt

import psycopg
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schaetzung as sch          # noqa: E402
import standorte                  # noqa: E402
import vorhersage as vh           # noqa: E402

DB_DSN = os.environ.get("ENERGIE_DB_DSN", "dbname=energie user=energie host=/var/run/postgresql port=9043")  # Passwort via ENV, nie committen
JAHR_DEFAULT = 2026
JAHR_OK = (2026, 2027)
CACHE_MAX_MIN = 60                # Open-Meteo-Cache-Frische

app = FastAPI(
    title="energie-api",
    description="Lastprofile (APCS synthload, 15-min) + Solarleistungsabschätzung "
                "(PVGIS-TMY + Open-Meteo). Referenz: pvapp-Schnittstelle.",
    version="0.1.0-prototyp",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"]
)

conn = psycopg.connect(DB_DSN)


def q(sql: str, params: tuple = ()) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute(sql, params)
        try:
            return cur.fetchall()
        except psycopg.ProgrammingError:   # INSERT/UPDATE ohne Result
            return []


def q1(sql: str, params: tuple = ()) -> None:
    """Execute ohne Result-Erwartung."""
    with conn.cursor() as cur:
        cur.execute(sql, params)


# --- Stammdaten (einmal beim Start) --------------------------------------
KATS = q("SELECT typ, name, text FROM kategorien ORDER BY typ")
NAME2TYP = {name: typ for typ, name, _ in KATS}


def _typ(kategorie: str) -> int:
    if kategorie not in NAME2TYP:
        raise HTTPException(404, f"unbekannte Kategorie '{kategorie}' — "
                                 f"/api/categories listet alle")
    return NAME2TYP[kategorie]


def _jahr(jahr: int) -> int:
    if jahr not in JAHR_OK:
        raise HTTPException(404, f"kein Lastprofil für {jahr} — vorhanden: {JAHR_OK}")
    return jahr


# --- Lastprofil-Endpunkte (pvapp-Schnittstelle) --------------------------

@app.get("/api/categories")
def categories():
    """Alle Lastprofil-Typen (APCS synthload)."""
    return [{"typ": t, "name": n, "text": x} for t, n, x in KATS]


@app.get("/api/pd")
def plot_day(date: str = Query(..., description="YYYY-MM-DD"),
             kategorie: str = Query("H0"),
             yearly_sum: float = Query(1000),
             jahr: int = Query(JAHR_DEFAULT)):
    """Tagesprofil: Viertelstunden + Stundenwerte (kWh, % vom Jahr)."""
    typ, y = _typ(kategorie), _jahr(jahr)
    try: dt.date.fromisoformat(date)
    except ValueError: raise HTTPException(400, "date: YYYY-MM-DD")
    f = yearly_sum / 1000.0
    rows = q("SELECT ts, kwh FROM lastprofil WHERE jahr=%s AND typ=%s "
             "AND ts::date=%s::date ORDER BY ts", (y, typ, date))
    if not rows:
        raise HTTPException(404, f"kein Datum {date} in Profil {jahr}")
    vq = [r[1] * f for r in rows]
    stunden = {}
    for (ts, kwh) in rows:
        stunden[ts.hour] = stunden.get(ts.hour, 0) + kwh * f
    tag_kwh = sum(vq)
    return {
        "date": date, "kategorie": kategorie, "jahr": y, "yearly_sum": yearly_sum,
        "tages_kwh": round(tag_kwh, 2),
        "prozent_des_jahres": round(tag_kwh / yearly_sum * 100, 2),
        "stunden": [{"hour": h, "kwh": round(k, 4),
                     "prozent": round(k / yearly_sum * 100, 4)}
                    for h, k in sorted(stunden.items())],
        "viertelstunden": [{"ts": ts.isoformat(), "kwh": round(v, 5)}
                           for (ts, _), v in zip(rows, vq)],
    }


@app.get("/api/pm")
def plot_month(month: str = Query(..., description="YYYY-MM"),
               kategorie: str = Query("H0"),
               yearly_sum: float = Query(1000),
               jahr: int = Query(JAHR_DEFAULT)):
    """Monatsprofil: tageweise kWh + % vom Jahr."""
    typ, y = _typ(kategorie), _jahr(jahr)
    try: dt.datetime.strptime(month, "%Y-%m")
    except ValueError: raise HTTPException(400, "month: YYYY-MM")
    f = yearly_sum / 1000.0
    rows = q("SELECT ts::date d, sum(kwh) FROM lastprofil "
             "WHERE jahr=%s AND typ=%s AND to_char(ts,'YYYY-MM')=%s "
             "GROUP BY 1 ORDER BY 1", (y, typ, month))
    if not rows:
        raise HTTPException(404, f"kein Monat {month} in Profil {jahr}")
    return {"month": month, "kategorie": kategorie, "jahr": y,
            "yearly_sum": yearly_sum,
            "monat_kwh": round(sum(r[1] for r in rows) * f, 2),
            "tage": [{"date": r[0].isoformat(), "kwh": round(r[1] * f, 2),
                      "prozent": round(r[1] * f / yearly_sum * 100, 3)}
                     for r in rows]}


@app.get("/api/pym")
def plot_yearmonths(year: int = Query(JAHR_DEFAULT),
                    kategorie: str = Query("H0"),
                    yearly_sum: float = Query(1000)):
    """Jahr → Monatsverteilung."""
    typ, y = _typ(kategorie), _jahr(year)
    f = yearly_sum / 1000.0
    rows = q("SELECT extract(month from ts) m, sum(kwh) FROM lastprofil "
             "WHERE jahr=%s AND typ=%s GROUP BY 1 ORDER BY 1", (y, typ))
    mon = {int(m): round(v * f, 1) for m, v in rows}
    return {"year": y, "kategorie": kategorie, "yearly_sum": yearly_sum,
            "monate": [{"monat": m, "kwh": mon.get(m, 0.0),
                        "prozent": round(mon.get(m, 0.0) / yearly_sum * 100, 1)}
                       for m in range(1, 13)]}


@app.get("/api/pyd")
def plot_yeardays(year: int = Query(JAHR_DEFAULT),
                  kategorie: str = Query("H0"),
                  yearly_sum: float = Query(1000)):
    """Jahr → Tagesverteilung."""
    typ, y = _typ(kategorie), _jahr(year)
    f = yearly_sum / 1000.0
    rows = q("SELECT ts::date d, sum(kwh) FROM lastprofil "
             "WHERE jahr=%s AND typ=%s GROUP BY 1 ORDER BY 1", (y, typ))
    return {"year": y, "kategorie": kategorie, "yearly_sum": yearly_sum,
            "jahres_kwh": round(sum(r[1] for r in rows) * f, 1),
            "tage": [{"date": r[0].isoformat(), "kwh": round(r[1] * f, 2)}
                     for r in rows]}


# --- Solar-Endpunkte (durables/pv-Pipeline) ------------------------------

@app.get("/api/solar/referenz")
def solar_referenz(date: str = Query(..., description="YYYY-MM-DD"),
                   kwp: float = Query(1.0),
                   jahr: int = Query(JAHR_DEFAULT)):
    """Referenz-Solarleistung: APCS E1-Normprofil (AT-Fleet, wetter-normalisiert,
    1000 kWh/kWp/a) als 15-min-Leistungskurve in W für `kwp`.

    STATISTIK-Referenz (Form aus dem Standard-Profil, kein Live-Wetter) —
    für reale Standort-Einstrahlung: /api/solar/vorhersage."""
    typ, y = NAME2TYP.get("E1"), _jahr(jahr)
    try: dt.date.fromisoformat(date)
    except ValueError: raise HTTPException(400, "date: YYYY-MM-DD")
    rows = q("SELECT ts, kwh FROM lastprofil WHERE jahr=%s AND typ=%s AND ts::date=%s::date "
             "ORDER BY ts", (y, typ, date))
    if not rows:
        raise HTTPException(404, f"kein Datum {date} in Profil {jahr}")
    # kWh je Viertelstunde → Leistung W: ×4 (pro h) ×1000 (kW→W) ×kwp
    vq = [{"ts": ts.isoformat(), "w": round(kwh * 4 * 1000 * kwp)}
          for ts, kwh in rows]
    peak = max(v["w"] for v in vq)
    return {"date": date, "kwp": kwp, "jahr": y,
            "quelle": "APCS synthload E1 (Normprofil, 1000 kWh/kWp/a, AT-Fleet)",
            "note": "Statistik-Referenz ohne Live-Wetter — real: /api/solar/vorhersage",
            "tages_kwh_pro_kwp": round(sum(v["w"] for v in vq) / 1000 * 0.25 / kwp, 2),
            "peak_w": peak,
            "viertelstunden": vq}


@app.get("/api/solar/standorte")
def solar_standorte():
    """Definierte Standorte (Registry) + Hinweis auf beliebige Koordinaten."""
    return standorte.STANDORTE


def _ort_params(ort: str | None, lat: float | None, lon: float | None):
    if ort:
        label, la, lo = standorte.resolve(ort)
        return label, la, lo
    if lat is None or lon is None:
        raise HTTPException(400, "ort=<name> oder lat+lon angeben")
    return (f"koord-{lat:.3f}_{lon:.3f}", lat, lon)


def _vorhersage_roh(ort: str, lat: float, lon: float, past: int, fwd: int) -> dict:
    """Open-Meteo holen — mit DB-Cache (1 h Frische), sonst fetch."""
    row = q("SELECT fetched, payload FROM vorhersage_cache WHERE ort=%s "
            "AND past=%s AND fwd=%s ORDER BY fetched DESC LIMIT 1",
            (ort, past, fwd))
    if row and (dt.datetime.now(dt.timezone.utc) - row[0][0]).total_seconds() < CACHE_MAX_MIN * 60:
        return row[0][1]
    roh = vh.open_meteo(lat, lon, past, fwd)
    q1("INSERT INTO vorhersage_cache (ort, past, fwd, fetched, payload) "
       "VALUES (%s,%s,%s,now(),%s)", (ort, past, fwd, json.dumps(roh)))
    conn.commit()
    return roh


@app.get("/api/solar/vorhersage")
def solar_vorhersage(ort: str | None = Query("wien"),
                     lat: float | None = None, lon: float | None = None,
                     past: int = Query(14, le=92), fwd: int = Query(7, le=16),
                     watt: float = Query(1.0)):
    """Hybrid: Wh/Tag für Panel-W, Rollen vergangen/heute/prognose. 1 API-Call, gecacht."""
    label, la, lo = _ort_params(ort, lat, lon)
    roh = _vorhersage_roh(label, la, lo, past, fwd)
    tage = sch.tages_serie(roh["hourly"], dt.date.today())
    out = [{"t": t["t"], "rolle": t["rolle"],
            "ghi_kwh_m2": round(t["ghi_whm2"] / 1000, 2),
            "wh_tag": round(t["ghi_whm2"] * watt * sch.ETA_DEFAULT / 1000, 2)}
           for t in tage]
    return {"ort": label, "lat": la, "lon": lo, "eta": sch.ETA_DEFAULT,
            "panel_w": watt, "past_days": past, "forecast_days": fwd, "tage": out}


@app.get("/api/solar/referenz/jahr")
def solar_referenz_jahr(kwp: float = Query(1.0), jahr: int = Query(JAHR_DEFAULT)):
    """Ganzes Jahr als 15-min-Leistungsserie (E1-Referenz, W) — für Zoom-Diagramm.
    ~35k Punkte, kompakte Arrays ts[]/w[]."""
    typ, y = NAME2TYP.get("E1"), _jahr(jahr)
    rows = q("SELECT ts, kwh FROM lastprofil WHERE jahr=%s AND typ=%s ORDER BY ts", (y, typ))
    f = 4 * 1000 * kwp
    return {"jahr": y, "kwp": kwp, "n": len(rows),
            "ts": [r[0].isoformat() for r in rows],
            "w": [round(r[1] * f) for r in rows]}


@app.get("/api/solar/referenz/fenster")
def solar_referenz_fenster(von: str = Query(..., description="YYYY-MM-DD"),
                           bis: str = Query(..., description="YYYY-MM-DD"),
                           kwp: float = Query(1.0), jahr: int = Query(JAHR_DEFAULT)):
    """15-min-Leistungsserie für ein Zeitfenster (Lazy-Loading beim Zoom) —
    kWh je Viertelstunde → W für kwp."""
    typ, y = NAME2TYP.get("E1"), _jahr(jahr)
    try:
        v0, b0 = dt.date.fromisoformat(von), dt.date.fromisoformat(bis)
    except ValueError:
        raise HTTPException(400, "von/bis: YYYY-MM-DD")
    if (b0 - v0).days > 400:
        raise HTTPException(400, "Fenster > 400 Tage — /api/solar/referenz/jahr nutzen")
    rows = q("SELECT ts, kwh FROM lastprofil WHERE jahr=%s AND typ=%s "
             "AND ts::date >= %s::date AND ts::date <= %s::date ORDER BY ts",
             (y, typ, von, bis))
    f = 4 * 1000 * kwp
    return {"von": von, "bis": bis, "kwp": kwp, "n": len(rows),
            "ts": [r[0].isoformat() for r in rows],
            "w": [round(r[1] * f) for r in rows]}


@app.get("/api/solar/referenz/tmy")
def solar_referenz_tmy(kwp: float = Query(1.0)):
    """TMY-Langjahreslinie: Monatsmittel-Leistung (W pro kWp) — 12 Stufen.
    Die 'Erwartungslinie' aus PVGIS-TMY (pvgis-tmy.json, Monatsmittel × η). Kein API-Call."""
    rows = q("SELECT monat, ghi_mittel FROM tmy_stunden")
    if not rows:
        raise HTTPException(404, "kein TMY geladen")
    monat = {}
    for m, ghi in rows:
        monat.setdefault(m, []).append(ghi)
    out = [{"monat": m, "w": round(sum(v) / len(v) * sch.ETA_DEFAULT * kwp, 1)}
           for m, v in sorted(monat.items())]
    return {"kwp": kwp, "quelle": "PVGIS v5.3 TMY (Monatsmittel × η)", "monate": out}


@app.get("/api/solar/referenz/jahre")
def solar_referenz_jahre(kwp: float = Query(1.0)):
    """PVGIS-Realjahre (2019/2020/2023) als Tagesmittel-W-Serien — Referenz-
    Bandbreite (normal/schwankend). Aus pv_tagesref-Tabelle. Kein API-Call."""
    rows = q("SELECT quelle, datum, mean_w FROM pv_tagesref ORDER BY quelle, datum")
    if not rows:
        raise HTTPException(404, "keine Referenzjahre geladen (pv_tagesref leer)")
    serien = {}
    for q_, d, w in rows:
        serien.setdefault(q_, []).append({"x": d.isoformat(), "y": round(w * kwp)})
    return {"kwp": kwp, "quelle": "PVGIS v5.3 reale Jahre (Tagesmittel × η)",
            "jahre": serien}


@app.get("/api/solar/stunden")
def solar_stunden(ort: str | None = Query("wien"), lat: float | None = None,
                  lon: float | None = None,
                  past: int = Query(30, le=92), fwd: int = Query(7, le=16),
                  watt: float = Query(1.0)):
    """Real: stündliche Leistung (W) aus Open-Meteo-GHI × η-Kette — Zoom-Overlay.
    1 API-Call, DB-Cache 1 h."""
    label, la, lo = _ort_params(ort, lat, lon)
    roh = _vorhersage_roh(label, la, lo, past, fwd)
    t = roh["hourly"]["time"]
    g = roh["hourly"]["shortwave_radiation"]
    f = watt * sch.ETA_DEFAULT / 1000.0
    out = [{"ts": tt, "w": round((v or 0) * f, 1)} for tt, v in zip(t, g)]
    return {"ort": label, "watt": watt, "stunden": out}


@app.get("/api/solar/typisch")
def solar_typisch(ort: str = Query("wien"), monat: int = Query(..., ge=1, le=12),
                  watt: float = Query(1.0)):
    """TMY-Statistik: typischer Tag (Stunden-W/m²) + Tages-Wh für Panel-W. Kein API-Call."""
    if ort != "wien":
        raise HTTPException(404, "TMY nur für Wien (pvgis-tmy.json) — andere Orte via vorhersage")
    rows = q("SELECT stunde, ghi_mittel FROM tmy_stunden WHERE monat=%s ORDER BY stunde",
             (monat,))
    if not rows:
        raise HTTPException(404, f"Monat {monat} nicht im TMY")
    stunden = [r[1] for r in rows]
    wh_tag = sum(stunden) / 1000 * watt * sch.ETA_DEFAULT
    return {"ort": "wien", "monat": monat, "eta": sch.ETA_DEFAULT, "panel_w": watt,
            "wh_tag": round(wh_tag, 2),
            "stunden_w_m2": [round(s) for s in stunden]}


@app.get("/zoom")
def zoom():
    """Zoom-Diagramm: Jahr → Stunden (Maus-Scrollwheel), E1-Referenz + Real-Overlay."""
    return FileResponse(os.path.join(HERE, "zoom.html"))


@app.get("/ansichten")
def ansichten():
    """Diagramm-Seite: Tag (15-min Referenz) / Woche / Monat — client-seitig aus den API-Endpunkten."""
    return FileResponse(os.path.join(HERE, "ansichten.html"))


@app.get("/")
def root():
    return {"api": "energie-api", "docs": "/docs",
            "endpunkte": ["/api/categories", "/api/pd", "/api/pm", "/api/pym", "/api/pyd",
                          "/api/solar/referenz", "/api/solar/referenz/jahr",
                          "/api/solar/referenz/fenster", "/api/solar/referenz/tmy",
                          "/api/solar/referenz/jahre",
                          "/api/solar/standorte", "/api/solar/typisch",
                          "/api/solar/vorhersage", "/api/solar/stunden", "/zoom"]}

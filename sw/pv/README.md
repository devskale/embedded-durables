# datenbasis — stündliche Sonneneinstrahlung Wien (durables v2)

Grundlage des v2-Modells: **GHI stündlich in W/m²** (Leistung) —
**Wh/m² = W/m² × 1 h** pro Stunde; Tages-/Jahres-Energie = Summe.

## Quellen (frei zugänglich, kein Key, live verifiziert 2026-10-26)

| # | Quelle | Was | Auflösung/Periode | Status |
|---|--------|-----|-------------------|--------|
| 1 | **PVGIS v5.3** (EU-JRC) — [`seriescalc`](https://re.jrc.ec.europa.eu/api/v5_3/seriescalc), [`tmy`](https://re.jrc.ec.europa.eu/api/v5_3/tmy) | Satellit (SARAH2/SARAH3): GHI, DNI, DHI + T2m, Wind | hourly, reale Jahre 2005–2023 + TMY | **primär** |
| 2 | **Geosphere Austria** — [Data Hub `klima-v1-1h`](https://dataset.api.hub.geosphere.at/v1/station/historical/klima-v1-1h/metadata) | **Echte Messung** Station 5904 Wien-Hohe Warte: GSW (Globalstrahlung W/m²) | hourly, frei wählbar | **Gegenprobe** |
| 3 | NASA POWER ([power.larc.nasa.gov](https://power.larc.nasa.gov/)) | Satellit/Reanalyse CERES/MERRA-2, global | hourly ab 2001 | Fallback außerhalb Europas |
| 4 | Open-Meteo ([historical](https://open-meteo.com/en/docs/historical-weather-api), [forecast](https://open-meteo.com/en/docs)) | ERA5-Reanalyse + Forecast: `shortwave_radiation` stündlich, **past_days + forecast_days in einem Call** | hourly, kein Key | **aktiv** (`vorhersage.py`) |
| 5 | CAMS Radiation (Copernicus ADS) | 15-min-Auflösung, Heliosat | Registrierung nötig | Overkill für uns |

**Bewertung:** Für Mitteleuropa ist SARAH2/3 (Satellit, ∼3 km) der
Referenzstandard — genaueres Standortverhalten als ERA5-Reanalyse. Die
Geosphere-Station ist die Bodenwahrheit gegen Rechen- oder Datensatzfehler.

## Cross-Validierung (dieser Datensatz, 2020)

PVGIS 2020 vs. Messung Hohe Warte 2020 — 8726 gemeinsame Stunden:

- **Jahres-Summe: 1259 vs. 1262 kWh/m² → −0,2 % Abweichung**
- Monate: ±3–10 % (Jan +9,8 %, Jul −3,2 % …)
- **Dezember +41 %**: Station misst zu wenig (Sensorvereisung/Beschattung
  im Winter ist an Messstationen bekannt) — kein PVGIS-Fehler.

Konsequenz: PVGIS ist konsistent; die Station dient als Plausibilitäts-Check
(Jahres-Summe, Große Ereignisse), nicht als Bemessungsgrundlage.

## Datensätze in `daten/`

| Datei | Inhalt | Jahr-Summe |
|---|---|---:|
| `pvgis-tmy.json` | TMY (Monate aus realen Jahren, jetzt SARAH3-Basis) | 1284 kWh/m² |
| `pvgis-2019.json` | reales Jahr | 1279 |
| `pvgis-2020.json` | reales Jahr | 1278 |
| `pvgis-2023.json` | reales Jahr | 1264 |
| `geosphere-5904.json` | Messung Hohe Warte 2020 (Lücken möglich: 8726/8760 h) | 1262 |
| `pvgis_tmy_wien.csv` u. a. | Legacy-CSVs aus v1 (Referenz) | — |

## Schema (`*.json`)

```json
{ "quelle": "pvgis-2020", "jahr": 2020, "einheit": "W/m² (Stundenmittel)",
  "stunden": [ { "t": "20200101:0010", "ghi_wm2": 0.0, "t2m": 0.78 }, … ] }
```

- `t`: UTC. PVGIS-Stempel liegt auf :0010 (irradiance time offset 0,18 h —
  Stunden-Mittel, auf Minuten verschoben). Beim Vergleich mit Stationsdaten
  auf **Datum + Stunde** normalisieren, nicht auf den Stempel.
- `ghi_wm2`: Globalstrahlung horizontal, W/m². Wh/m² der Stunde = Wert × 1.
- `t2m`: °C — für die Temperatur-Effekte der Auslegung (LFP-Ladesperre,
  Frost-Derating).

## Nachholen

```bash
python3 daten_holen.py            # TMY + 2019/2020/2023 + Geosphere 2020
python3 daten_holen.py 2015 tmy   # beliebige Teilmenge (Jahr 2005–2023, tmy, g<jahr>)
```

## Offen (PRD-Entscheidung 1)

TMY (klimatologischer Mix, aber Monats-Sprünge) vs. ein reales Jahr
(2020 = normal, 2010 wäre schwach) — die Auslegung sollte beides können;
die Datensätze liegen bereit.

## energie-api (`api/`, deploy auf pi5)

FastAPI auf pi5 (intern, Port 8008): **Lastprofil-Endpunkte** im pvapp-Stil
(`pd/pm/pym/pyd/categories`, APCS synthload 2026+2027 aus Postgres `energie`)
+ **Solar-Endpunkte** (`solar/typisch` aus TMY, `solar/vorhersage` Open-Meteo
mit DB-Cache, `solar/standorte`). Deploy/Update: `./deploy-pi5.sh`
(`code|daten|systemd|status`). Details: [`api/README.md`](api/README.md).

## Standorte (`standorte.py`)

Definierte, benannte Orte für die Abschätzung — Koordinaten in Dezimalgrad:

| Standort | Breite | Länge |
|---|---|---|
| `wien` | 48.208 | 16.373 |
| `neusiedl-am-see` | 47.947 | 16.845 |

```bash
python3 vorhersage.py --ort wien,neusiedl-am-see        # mehrere Orte, je 1 API-Call
python3 vorhersage.py --ort neusiedl-am-see --stunden   # + stündliche W/m²-Tabelle
python3 vorhersage.py --lat 47.07 --lon 15.44           # beliebiger Standort (frei)
python3 standorte.py                                    # Registry-Liste
```

- **W/m² pro Tag/Stunde:** `--stunden` druckt Tag × 24-Stunden-Tabelle;
  im `--json` liegt der Block `stunden` (stündlich) und `tage` (Tagessummen)
  je Ort.
- **TMY-Referenz** gibt es nur für Wien (PVGIS-Datensatz Wien-only) — andere
  Orte laufen ohne Vergleichslinie.
- **Beliebige Standorte** (Erweiterung): ohne Registry-Eintrag direkt via
  `--lat/--lon`; das Diagramm bleibt Single-Location (1. Ort bei `--html`).

## Schätzmodul (`schaetzung.py`)

Der **gemeine Ertrags-Kern** — quell-agnostisch, stdlib-only, ohne Netz/IO
(Lader akzeptieren dicts): nimmt stündliche GHI-Serien im Schema von
`daten_holen.py` **oder** Open-Meteo und rechnet Ertrag. Nutzer:
`vorhersage.py`, künftige Simulation, Tooling.

```python
import schaetzung as sch

sch.leistung(ghi_wm2, panel_w)                    # W (bzw. Wh der Stunde)
sch.tages_energie(ghi_werte, panel_w)             # Wh/Tag
sch.tages_serie(stunden, heute)                   # Stunden → Tages-Summen + Rolle
sch.ertrag(tage, panel_w)                         # + ertrag_wh (η-Kette)
sch.kwh_pro_kwp(tage)                             # Haushalts-Näherung
sch.tmy_monatsreferenz(tmy_daten)                 # kWh/kWp/Tag je Monat
sch.ETA_DEFAULT, sch.BEDARF_WH_TAG                # Konstanten
```

```bash
python3 schaetzung.py --selftest   # Assertionen ohne Netz (inkl. Cross-Check
                                   # gegen daten/pvgis-2020.json + TMY)
```

**Upgrade-Pfade (bewusst nicht drin):** Neigung/Azimut (POA-Transposition),
Temperatur-Derating, MicroPython-Port — das Modul ist klein gehalten, damit
jeder Pfad einzeln eingeschlagen werden kann.

## Hybrid-Diagramm: Historie + Wettervorausschau (`vorhersage.py`)

**Eine API, eine kontinuierliche Serie:** Open-Meteo Forecast liefert
stündliche GHI für die **Vergangenheit** (past_days, Modell/Reanalyse) UND
die **Zukunft** (forecast_days, Vorhersage) — kein Datensatz-Bruch, kein Key.
Damit ist die Lücke der PVGIS-Daten (bis 2023, ~3 Tage Latenz) geschlossen:
die letzten 14 Tage kommen aus dem Wetter-Rückblick als **Schätzwerte**.

```bash
python3 vorhersage.py                    # 14d zurück, 7d voraus, 0,5/1/2 W
python3 vorhersage.py --html             # + diagramm.html generieren
python3 vorhersage.py --past 30 --fwd 16 --watt 1
python3 vorhersage.py --json             # Daily-Serie auf stdout
```

- **Ertragskette** wie oben: Wh/Tag = Σ GHI/1000 × Panel-W × η(0,6); die
  Panel-Größen skalieren linear (1 API-Call für alle).
- **Rollen je Tag:** `vergangen` (Schätzwert) / `heute` (Teiltag) / `prognose`.
- **TMY-Referenz:** Monatsmittel aus `daten/pvgis-tmy.json` → kWh/kWp/Tag,
  im Diagramm als Vergleichslinie (liegt der aktuelle Tag drüber oder drunter?).
- **Diagramm** (`diagramm.html`, Chart.js via CDN, Daten inline — kein Server):
  Node-Panels als Balken (Vergangenheit solide, heute orange, Prognose hell +
  gestrichelt), rote „jetzt"-Linie, Bedarfslinien Node (0,044/0,163 Wh/Tag),
  kWh/kWp-Näherung auf zweiter Achse, Serien per Checkbox toggelbar.
- **Limits:** GHI-basiert → korrekt für flache Mini-Panels; für geneigte
  Haushalts-PV nur Näherung (keine POA-/Temperatur-Korrektur — pvlib wäre
  der Upgrade-Pfad). Forecast-Tageswerte jenseits ~7 Tagen sind wackelig.
- **Cache:** `daten/open-meteo-<heute>.json` (Rohdaten, je Run überschrieben).

**Plausi-Stand 2026-11-08 (Wien, November):** Periode Ø 1,43 kWh/m²/Tag,
0,5-W-Panel 0,43 Wh/Tag vs. TMY-Ø 0,45 — graue Novemberwoche knapp unter
Langjahres-Mittel; TMY-Saisonverlauf Juni 3,8 → Dez 0,58 kWh/kWp/Tag.

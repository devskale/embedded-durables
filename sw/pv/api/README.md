# energie-api — Lastprofile + Solarleistungsabschätzung

FastAPI auf **pi5** (intern, Port 8008, LAN-only). Schnittstelle im pvapp-Stil
(`pd/pm/pym/pyd/categories`) + Solar-Endpunkte aus der durables/pv-Pipeline.

## Endpunkte

### Lastprofile (APCS synthload, 15-min, in Postgres `energie.lastprofil`)

| Endpoint | Parameter | Liefert |
|---|---|---|
| `GET /api/categories` | — | 27 Lastprofil-Typen (H0, G0–G7, L, U, **E1 = PV**) |
| `GET /api/pd` | `date=YYYY-MM-DD`, `kategorie=H0`, `yearly_sum=1000`, `jahr=2026\|2027` | Viertelstunden + Stundenwerte (kWh, % vom Jahr) |
| `GET /api/pm` | `month=YYYY-MM`, … | Tagewerte des Monats |
| `GET /api/pym` | `year`, … | Monatsverteilung |
| `GET /api/pyd` | `year`, … | Tagesverteilung des Jahres |

Werte sind kWh je 15-min-Intervall (wie im APCS-File), skaliert auf `yearly_sum`.
**Hinweis:** das PV-Erzeugungsprofil heißt `E1` (nicht „PV").

### Solar (durables/pv: TMY + Open-Meteo, η-Kette η=0,6)

| Endpoint | Parameter | Liefert |
|---|---|---|
| `GET /api/solar/referenz` | `date=YYYY-MM-DD`, `kwp=1`, `jahr` | **Referenz-Solarleistung**: APCS E1-Normprofil (AT-Fleet, 1000 kWh/kWp/a, wetter-normalisiert) als 15-min-W-Kurve für die Anlage. Sommer 4,25 / Dez 1,23 kWh/kWp/Tag, Peak 527/229 W/kWp. Statistik — real: `vorhersage` |
| `GET /api/solar/referenz/jahr` | `kwp`, `jahr` | **ganzes Jahr als 15-min-Serie** (35k Punkte, `ts[]`/`w[]`) — für das Zoom-Diagramm |
| `GET /api/solar/referenz/fenster` | `von`, `bis`, `kwp` | 15-min-Serie für ein Zeitfenster — Lazy-Loading beim Zoom |
| `GET /api/solar/referenz/tmy` | `kwp` | TMY-Monatsmittel-Linie (W pro kWp, 12 Stufen) — Erwartungslinie, kein API-Call |
| `GET /api/solar/referenz/jahre` | `kwp` | PVGIS-Realjahre 2019/2020/2023 als Tagesmittel-W (Tabelle `pv_tagesref`) — Referenz-Bandbreite |
| `GET /api/solar/stunden` | `ort`/`lat+lon`, `past`, `fwd`, `watt` | **Real: stündliche Leistung (W)** aus Open-Meteo × η — Zoom-Overlay, DB-Cache |
| `GET /api/solar/standorte` | — | Registry (wien, neusiedl-am-see) |
| `GET /api/solar/typisch` | `monat=1..12`, `watt` | TMY-Statistik-Tag (Stunden-W/m²) + Wh/Tag — **kein API-Call** |
| `GET /api/solar/vorhersage` | `ort` oder `lat+lon`, `past≤92`, `fwd≤16`, `watt` | Hybrid Wh/Tag mit Rolle vergangen/heute/prognose — **1 Open-Meteo-Call, DB-Cache 1 h** |

**Zoom-Diagramm:** `http://pi5:8008/zoom` (lokal am Mac: `python3 -m http.server 8080 --directory durables/pv/api` → `http://localhost:8080/zoom.html`) —
Jahr → Stunden in einer Ansicht mit **Lazy Loading**:
Jahr/Monat = Tagesmittel (365 Pkt, 1 Call), erst ab Zoom < 7 Tage werden 15-min-Fenster
nachgeladen (Hysterese 8 d, Fenster-Cache). **Maus-Scrollwheel zoomt, ziehen schwenkt**,
Reset, Anzeige „kWh im Fenster". Referenz-Einblendungen per Checkbox:
TMY-Langjahreslinie + PVGIS-Realjahre 2019/2020/2023 (Kalender-Mapping aufs gewählte Jahr,
`?ref=2020,2023` vorbefüllt). Real-Overlay lazy ab 92 d. Interactive Docs: `/docs`

## Deployment

```bash
cd durables/pv
./deploy-pi5.sh          # Code sync + Restart + Smoke
./deploy-pi5.sh daten    # + CSVs/TMY syncen & Postgres-Import (TRUNCATE + COPY)
./deploy-pi5.sh systemd  # systemd-Unit installieren (Dauerbetrieb)
./deploy-pi5.sh status   # nur Smoke + Prozess check
```

Code-Quelle (Source of Truth) ist dieses Repo: `durables/pv/api/` —
pi5:/`apps/energie-api/` ist nur Deploy-Ziel.

## Setup-Notizen (pi5)

- Postgres 17 läuft auf **Port 9043**, Socket-only → DB-Rolle `energie` (scram via
  pg_hba-Zeile `local energie energie scram-sha-256`), DSN: `host=/var/run/postgresql port=9043`
- Schema: `lastprofil (jahr, typ, ts, kwh)`, `kategorien`, `tmy_stunden (monat, stunde, ghi_mittel)`,
  `vorhersage_cache (ort, past, fwd, fetched, payload jsonb)`
- kategorien.csv ist ISO-8859 → import mit `iconv` nach UTF-8
- venv: `~/apps/energie-api/venv` mit fastapi, uvicorn, psycopg[binary] — **kein pandas**

## Bekannte Grenzen (Prototyp)

- Start aktuell via `start.sh` (nohup) — systemd-Unit liegt bereit, Install: `deploy-pi5.sh systemd`
- TMY nur Wien; `typisch` für andere Orte → 404 (Open-Meteo via `vorhersage` nutzen)
- Log: `/tmp/energie-api.log` auf pi5

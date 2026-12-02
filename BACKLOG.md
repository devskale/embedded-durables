# Backlog — Issues

## #1 Wettervorhau-Integration: „Wieviel Wh kommen heute?" (Prio: nach Serien-Basis)

> **Teil umgesetzt (2026-11-08):** Datenbasis + Abschätzung läuft —
> [`pv/vorhersage.py`](pv/vorhersage.py) holt Open-Meteo (past_days + forecast_days
> in **einem** Call) und rechnet die η-Kette zu Wh/Tag; Hybrid-Diagramm
> Historie+Forecast via `python3 pv/vorhersage.py --html` → `pv/diagramm.html`.
> Die Ertragsfunktion ist als **Modul** wiederverwendbar:
> [`pv/schaetzung.py`](pv/schaetzung.py) (`ertrag()`, selftest inkl.
> pvgis-2020-Cross-Check) — Port-Basis für sim smart-v2 und Firmware.
> Offen bleiben die Node-Integrations-Punkte (sim smart-v2, Gateway-Broadcast).

**Idee:** Der Lastmodus „smart" reagiert bisher **reaktiv** auf den SoC. Mit
Wettervorhersage weiß das Modul **morgens schon**, wieviel Ernte heute kommt —
und plant die Last proaktiv (früh runterstufen statt abwarten, bis der Akku
fällt; sonnige Tage für Nachhol-Arbeiten nutzen).

**Ziel-Mechanik:**
```
Forecast-GHI (heute, stündlich) → vorausgesagte Ernte Wh/d (unsere η-Kette)
→ morgens: Erwartung < Bedarf?  → sofort Stufe 2/3 (seltener senden)
→ Erwartung >> Bedarf?          → Nachholmodus (puffern + senden, kalibrieren)
```

**Datenquelle (bereits live verifiziert am 2026-10-24):**
Open-Meteo Forecast API, gratis, kein Key:
`https://api.open-meteo.com/v1/forecast?latitude=48.208&longitude=16.373&hourly=shortwave_radiation&forecast_days=1`
→ stündliche `shortwave_radiation` (W/m²) für heute/morgen. Alternativ
`cloud_cover` als grober Proxy.

**Architekturen (entscheiden):**
- **A — Node fetched selbst** (nur WiFi-Klasse): 1×/Tag beim Morgen-Wake,
  +1 HTTP-Request ≈ +0,5–1 s Connect-Kosten
- **B — Gateway fetched, broadcastet** (S-Klasse, ESP-NOW): Gateway (am Strom
  oder L-Klasse) holt 1×/Tag den Forecast und pusht „heute: X Wh erwartet" an
  alle Nodes ins Lausch-Fenster — Nodes bleiben beim Mini-Verbrauch ✦ bevorzugt

**Umsetzung im Modell (modell/web):**
- `sim.js`: `forecastWh(ghiForecast24h, pStc)` — analog `ernteStunden` auf 24 h
- Lastmodus **„smart-v2 (mit Forecast)"** in `rechner.html`: Staffelung nicht
  nach SoC, sondern nach `erwarteteErnteHeute / bedarfHeute`-Ratio
  (SoC bleibt Fallback, wenn kein Forecast verfügbar — Degrade-Pfad!)
- Website: Forecast-Modul live gegen Open-Meteo (Demo-Modus „heute in Wien")

**Abnahmekriterien:**
- [ ] Simulationsmodus smart-v2: bei Forecast-Verfügbarkeit weniger Blackout-h
      als reaktiv-smart bei gleichem Setup (Test: Dezember-Worstblock)
- [ ] Degrade ohne Forecast = altes smart-Verhalten (kein Regress)
- [ ] Gateway-Broadcast-Schema (Payload ≤ 20 B: Wh-Erwartung + Konfidenz)
- [ ] Live-Demo auf der Website (echter Open-Meteo-Call, Cache 6 h)

**Aufwandsschätzung:** Sim+Website ~2–3 h · Firmware-Gateway ~1 Tag ·
Node-Integration (Lausch-Fenster-Handling) ~1–2 Tage.

**Kontext:** `modell/wifi-pulsen-modi.md` (Lausch-Fenster-Trick) ·
`modell/web/rechner.html` (Virtuelle-Last-Sektion, 2026-10-24 hinzugefügt:
fix / smart-SoC-Staffel / sonnengetaktet).

---

## #2 CAD/Casing — Gehäuse für solar-charger-mini (Prio: hoch)

Board 76 × 31 mm, Panel auf Deckel. Benötigt: STEP, IP-Klasse klären
(indoor → IP20 reicht), LiPo 500 mAh (602535 o. ä.) Platzhalter.

- [ ] FreeCAD-Scripted-Design (agentic wiederholbar, parametrisch)
- [ ] STEP + STL export
- [ ] Toleranz-Check gegen BOM-Teile (JST-Stecker Höhen!)

## #3 Firmware — Node-Integration ertrag()-Modul (Prio: mittel)

> **Umgesetzt (2025-12):** [`fw/app/ertrag_mp.py`](fw/app/ertrag_mp.py) —
MicroPython-Port des η-Kerns (`leistung`, `tages_energie`) + smart-v2-Entscheidung
(`entscheidung()`: Erwartung vs. Bedarf → normal/sparmodus/nachholmodus, Degrade-Pfad
bei fehlendem Forecast). Läuft unverändert auf CPython — Selftest ist Verify-Gate 2b,
Cross-Check gegen `schaetzung.py` identisch. Offen: Deployment auf echtem Node +
Power-Budget-Messung.

- [x] MicroPython-Port + Selftest identisch zu Python-Referenz
- [ ] Power-Budget-Messung: was kostet der Port?
- [ ] Integration in Node-Wake-Zyklus (mit Gateway-Broadcast, ADR-0003)

## #4 CI — DRC-Gate ohne KiCad (Prio: mittel)

`drc_violations.json` committen ist Proxy. Besser: CI-Job mit KiCad
Headless (pcbnew CLI) führt DRC wirklich aus.

- [ ] GitHub-Action mit KiCad-Docker
- [ ] Gerber-Diff bei PRs (visuelles Review)

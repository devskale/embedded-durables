# Solar Charger — Inspiration (1-Cell Li-Ion/LiPo)

Kuratierte Liste von Videos als Inspiration für unser eigenes 1-Cell-Solar-Charger-Board.
Basis: Andreas Spiess #383 (transkribiert) + thematische YouTube-Suchen.

## Ausgangs-Video (transkribiert)

- [**#383 Cheap and simple Solar Power for our small Projects (ESP32, ESP8266, Arduino)**](https://www.youtube.com/watch?v=37kGva3NW8w) — Andreas Spiess · 14:11 · 336K views · 2021-05-16
  → Transkript: `transcripts/2021-05-16_andreas-spiess_383-cheap-and-simple-solar-power-for-our-small-projects-esp32-esp8266-arduino.md`
  Kernpunkte: TP4056 + DW01/FS8205-Schutz, 6V-Panel, LDO HT7333, Power-Path mit P-MOSFET, Ladestrom via Poti (10k→130mA), Batterie-Monitor.

## Transkribierte Videos (Erkenntnisse extrahiert)

- [**#154 Solar Charger for Microcontrollers**](https://www.youtube.com/watch?v=dBx-g1dkdDQ) — Andreas Spiess · 17:33 · 114K views
  → Transkript: `transcripts/2017-08-20_andreas-spiess_154-solar-charger-for-microcontrollers.md`
  Kernpunkte: **Echter Vergleichstest** mehrerer Charger-ICs unter Solar. CN3791 (switching, MPPT) = Sieger bei voller Sonne (5.6V ≈ MPP), TP4056 (linear) = Sieger bei bewölktem Himmel. **Rückstrom-Problem**: 3/6 Charger entladen Batterie ohne Sonne → Reverse-Blocking nötig. **MPP-Tracking überbewertet** bei kleinen Panels (3 Gründe: wenig-Licht-Optimierung, Tracker braucht Strom, größeres Panel billiger). Linear vs. Switching: Switching bei großer Differenz, Linear bei kleiner (6V→3.7V = linear gerechtfertigt).

- [**#400 The Best Power Source for ESP32/ESP8266 Projects**](https://www.youtube.com/watch?v=FrCgQgahzsI) — Andreas Spiess · 14:29
  → Transkript: `transcripts/2021-09-05_andreas-spiess_400-the-best-power-source-for-esp32-esp8266-projects.md`
  Kernpunkte: **Entscheidungsbaum nach Use-Case**. Solar (Use-Case 2): 5.5–6V-Panel + TP4056 mit Power-Path (#383) + HT7333-LDO. **LiFePO4 direkt an 3.3V-MCU ohne Regulator** (max 3.6V) — vermeidet LDO-Verluste. Für 24×7-Betrieb mit regelmäßigen Wakeups: **kein Lade-Circuit nötig**, austauschbare Batterie besser. AMS1117-LDO ist bei ~4V tot → HT7333.

- [**#408 Are LiFePO Batteries better?**](https://www.youtube.com/watch?v=eiyBavjQ1Rk) — Andreas Spiess · 14:17
  → Transkript: `transcripts/2021-11-14_andreas-spiess_408-are-lifepo-batteries-better-how-to-use-them-for-small-projects.md`
  Kernpunkte: LiFePO4 (3.65V) vs Li-Ion (4.2V) — **unterschiedliche Ladespannung, kein gemeinsamer Charger**. LiFePO4 direkt an 3.3V-MCU (kein Regulator nötig, max 3.6V). Flache Entladekurve → Spannungsmessung sagt nicht viel. **Sicherheit:** LiFePO4 kein thermisches Durchgehen. Charger für LiFePO4: TP5000 oder CN3058 (nicht TP4056). Für unser 1S-Board: **LiFePO4 als Chemie ernsthaft erwägen** — spart den LDO.

- [**Playing with Energy Harvesting - BQ25504**](https://www.youtube.com/watch?v=PCY8fLXnR3I) — Julian Ilett · 24:37
  → Transkript: `transcripts/2026-09-17_julian-ilett_playing-with-energy-harvesting-bq25504.md`
  Kernpunkte: Energy-Harvesting-IC, echter MPPT via VOC-Sampling (80% für Solar, 50% für TEG), 2-stufiger Boost (Cold-Start bei 600mV → synchron ab 1.8V), Battery-OK-Signal mit Hysterese, Load an Kapazität statt Batterie. **Wichtig:** BQ25504/70 sind tot (2011/2013, keine neuen) — kein Nachbau-Basis für heutiges Board.

- [**ESP32-S3 PowerFeather | Low Power ESP32 Dev Board**](https://www.youtube.com/watch?v=VF9AFk1Hf88) — PowerFeather · 58:30
  → Transkript: `transcripts/2024-06-06_powerfeather_esp32-s3-powerfeather-low-power-esp32-dev-board-for-solar-battery-powered-iot.md`
  Kernpunkte: **BQ25628E Switching-Charger** (effizienter als linear — 18V→3.8V wird nicht als Wärme verbraten), MPP-Spannung firmware-einstellbar (4.6–16.8V), Temperatur-Sensing (Reduzierung/Abschaltung), Ship-Mode (<2µA), Fuel-Gauge statt Spannungsteiler, Power-Path mit 3 Quellen (USB/VDC/Batterie). **Vorbild für unser Board** — aber BQ25628E > BQ25185 (switching vs. linear).

## Picks (direkt relevant für 1S-Solar-Board)

- [**#154 Solar Charger for Microcontrollers**](https://www.youtube.com/watch?v=dBx-g1dkdDQ) — Andreas Spiess · 17:33 · 114K views
  → Transkript vorhanden. **Vergleichstest** CN3791 vs TP4056 vs CN3065 vs MCP73871
- [**#400 The Best Power Source for ESP32/ESP8266 Projects**](https://www.youtube.com/watch?v=FrCgQgahzsI) — Andreas Spiess · 14:29 · 167K views ★0.50
  → Transkript vorhanden. Solar-Use-Case + Entscheidungsbaum
- [**#408 Are LiFePO Batteries better?**](https://www.youtube.com/watch?v=eiyBavjQ1Rk) — Andreas Spiess · 14:17 · 100K views ★0.48
  → Transkript vorhanden. LiFePO4-Chemie-Wahl + TP5000/CN3058-Charger
- [**#383 Cheap and simple Solar Power**](https://www.youtube.com/watch?v=37kGva3NW8w) — Andreas Spiess · 14:11 · 336K views
  → Transkript vorhanden. TP4056 + Power-Path
- [**#426 DIY Solar System vs Commercial Offer (Part 1)**](https://www.youtube.com/watch?v=VGDGO0U7l8s) — Andreas Spiess · 18:15 · 89K views
  → DIY-Solar-System-Vergleich (größer, aber Kontext)
- [**How to Design a Battery Charger Circuit**](https://www.youtube.com/watch?v=XBKOkvwgwNw) — 10:?? · Grundlagen Charger-Design
  → Transkript: `transcripts/2022-08-23_predictable-designs-with-_how-to-design-a-battery-charger-circuit.md`
- [**Playing with Energy Harvesting - BQ25504**](https://www.youtube.com/watch?v=PCY8fLXnR3I) — Julian Ilett · 24:37 · 23K views ★0.65
  → Energy-Harvesting-IC, µW–mW-Bereich, MPPT via VOC-Sampling
- [**Harvesting Solar Power for Low-Energy Electronics: Can We Run Forever on Scottish Winter Sun?**](https://www.youtube.com/watch?v=fRfm0HUeX4o) — Low-Power-Solar-Harvesting
- [**DIY battery charger and booster (power bank module)**](https://www.youtube.com/watch?v=VbhRocSKgy4) — Charger + Booster
- [**DIY charge controller for Solar Panel, MPPT Solar charge controller Homemade**](https://www.youtube.com/watch?v=B7FY5FM6KPI) — MPPT-Prinzip
- [**Simple NiMH battery charger (with PCB files)**](https://www.youtube.com/watch?v=wVnAH17f4jg) — PCB-files, alternativer Chemie-Ansatz

## Low-Power ESP32 + Solar (Kontext: was das Board versorgen soll)

- [**ESP32-S3 PowerFeather | Low Power ESP32 Dev Board for Solar & Battery Powered IoT**](https://www.youtube.com/watch?v=VF9AFk1Hf88) — Solar+battery Dev-Board
- [**MY DIY ULTRA-LOW POWER ESP32 DEV BOARD, is a 4 year battery life possible?**](https://www.youtube.com/watch?v=Q7HW9MqaQks) — Circuit Helper · 19:54 · 30K views ★0.57
- [**Solar Powered ESP32-C6 WiFi Extender**](https://www.youtube.com/watch?v=QHjl518MrCo) — onecircuit · 19:26 · 6K views ★0.46
- [**Ultra Long Battery Life for ESPHome/Arduino**](https://www.youtube.com/watch?v=oVrDZNoOu6s) — Low-Power-Strategien
- [**WSMS#4 - Solar Power your Smart Home Sensors**](https://www.youtube.com/watch?v=zpCm9TAhiMg) — Solar-Sensor-Node
- [**How to Power your Microcontroller Projects? | I Wish I Knew This Before Using Arduino**](https://www.youtube.com/watch?v=2W_WXRnzqqk) — Powering-Strategien

## Energie-Budget (aus Spiess #383 — für Panel-/Batterie-Dimensionierung)

- ESP32-Wake-up alle 10min, 100mA × 10s = 1000mAs/Zyklus
- 1.7mAh/Stunde → 14,600mAh/Jahr (≈5×18650 ohne Solar)
- 5–6V-Panel reicht für die meisten Standorte mit ähnlicher Last
- Kleine Batterie nur für Nächte/schlechtes Wetter

## Design-Entscheidungen (aus den Videos abgeleitet)

| Entscheidung | Option A | Option B | Empfehlung | Quelle |
|---|---|---|---|---|
| **Chemie** | Li-Ion (4.2V) | LiFePO4 (3.65V) | **Li-Ion** (Nutzer-Entscheidung) — breiter verfügbar, mehr Charger-ICs, aber LDO nötig | — |
| **Charger-Topologie** | Linear (BQ24074/L6924D) | Switching (BQ25628E/CN3791) | **Linear** bei 6V→3.7V (kleine Differenz); Switching nur bei >6V-Panel | #154 |
| **MPPT** | Near-MPPT (VIN-DPM) | Echt (CN3791) | **Near-MPPT reicht** — MPP-Tracker überbewertet bei kleinen Panels | #154 |
| **Power-Path** | Nein | Ja (MOSFET/Diode) | **Ja + Reverse-Blocking** — 3/6 Charger ohne Schutz entladen Batterie | #154 |
| **Regulator** | HT7333 LDO | Kein | **HT7333** nötig (Li-Ion max 4.2V > 3.6V MCU-Limit) | #400 |
| **Ladestrom** | Fest (Widerstand) | Einstellbar | Einstellbar — an Panel anpassen | #383 |
| **IC-Wahl** | BQ24074 (TI) | L6924D (ST) | **L6924D** — günstiger ($1.06), Quasi-Pulse (Solar), LiFePO4-Option (4.1V Pin) | ST + JLCPCB |

## Nicht relevant (große Off-Grid-Systeme — rausgefiltert)

12V/48V-Systeme, MPPT-Controller >50W, EV-Solar, ganze Haus-Off-Grid-Anlagen.

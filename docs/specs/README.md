# ESP32-C3 SuperMini — Solar + Battery Self-Sustainability

Research notes on powering an **ESP32-C3 SuperMini** self-sustainably from solar + battery.

## TL;DR

- The **chip** is frugal (~5 µA deep sleep), but the **board** is not (~1–2 mA deep sleep) — the onboard **LDO + red POW LED** are the problem, not the ESP32.
- Solar self-sustainability is **easily achievable** for a low-duty sensor node.
- **Ready-to-buy** modules exist: solar power managers (DFRobot/Waveshare/Adafruit) and even full "solar ESP32" boards (PowerFeather).

## Files

| File | Contents |
|------|----------|
| `README.md` | This overview / index |
| `prd.md` | **PRD für v2-Neubau** (klein, hochlevelig) |
| `goal.md` | Ziel + Erfolgskriterien des Projekts |
| `BACKLOG-ISSUES.md` | Offene Feature-Issues (z. B. Wetterforecast-Modus) |
| `power-budget.md` | Measured power draw, modes, energy budget math |
| `solar-batt-solutions.md` | Ready-to-buy components and recommendations |
| `solar-charger-lookup-2026-11-06.md` | **Solar-Lader-Lookup (2026-11-06)**: Waveshare/DFRobot/Adafruit/BerryBase live geprüft — ⭐ BerryBase 6–24V MPPT-Modul €8,80 (<2 mA Ruhe, lagernd); Waveshare (C) jetzt NICHT verfügbar; N39 braucht keinen Charger (nur Panel) |
| `sources.md` | All reference links |
| `companies.md` | Interesting electronics component companies |
| `case-study-vineyard.md` | Real-world build log (Hackaday vineyard node) — lessons |
| `ready-made-solutions.md` | Off-the-shelf low-power solar+battery options (SN1, PowerFeather, managers) |
| `opensource-projects.md` | Open-source solar node projects from PCBWay community (solarSens etc.) |
| `reference-st-steval-solar.md` | ST STEVAL-ISV012V1 — reference MPPT solar battery charger design (SPV1040 + L6924D) |
| `reference-rnt-solar.md` | Random Nerd Tutorials TP4056 solar build + comment-thread gotchas |
| `reference-heltec-solar.md` | Heltec solar/always-on modules (MeshSolar, WiFi LoRa 32 V4, CubeCell ASR650x, Solar Kit) |
| `sensor-liste.md` | Gewünschte Sensoren (pH, Wassertemperatur, Foto, Video) + ESP32-C3-Kamera-Limitierung |
| `pool-sensor-bom.md` | Pool-Sensor BOM (Module/Sensoren/Wasser) — eine Saison, ohne Solar, 18650 reicht |
| `wunschmodul-praesenz-temp.md` | Wunschmodul Präsenz+Temp, 1 Jahr Batterie — PIR statt mmWave, 18650 reicht ~1,4 Jahre |
| `wunschmodul-liste.md` | **Wunschmodul-Liste (Innenraum + Aussenpool)** — konkreter Supercheap-Build (Temp+Präsenz-Tagebuch, LD2410S vs. HC-SR04P), Matrizen: Präsenz/Lautstärke/Funk |
| `esp32-praesenz-survey.md` | **ESP32 + Präsenz — Capability-Survey**: alle 11 Methoden (mmWave, WiFi-CSI, PIR, Kamera/ESP-WHO, BLE-Scan, CO₂, Ultraschall, Vibration, kapazitiv, Mikro, Tür-Zustand) mit Strom & Preisen |
| `esp32-praesenz-projects.md` | **Die schlauesten ESP32-Presence-GitHub-Projekte** (ESPectre, TOMMY, esp-csi, LD2410-Configs, CSI-BERT2) + Passung Zimmervermietung |
| `phase1-wifi-csi-node.md` | **Phase 1 BUILD: WiFi-CSI Presence + Temp auf vorhandenem ESP32-C3 SuperMini** — Funktionsweise (Multipath-Feld, kein Beam-Reflection), ESPHome-Skeleton, Platzierung, Erfolgskriterien |
| `reference-reddit-247-solar.md` | Reddit 24/7 solar ESP32 discussion |
| `reference-sd05crma-mppt.md` | SD05CRMA MPPT solar charge controller (the AliExpress item you linked) |
| `5v-solar-panels.md` | 5V solar panel buy options (1W/2W) |
| `bedarf.md` | Requirements + avg power draw + solar/battery sizing (summer/winter) |
| `panel-groessen.md` | PV-Modul-Größen (real, mit Quellen) + „reicht 0,5 W?"-Rechnung |
| `formeln-web-abgleich.md` | Unsere Berechnungsformeln vs. Web-Quellen (WattSizing, IoTTools) |
| `optionen-diagramm.svg` | Diagramm: Erträge, Panel-Größen, Batterie-Puffer, 4 Bau-Optionen |
| `system-diagramm.html` | Systemdiagramm: Energiefluss, Box-Schnitt, Komponenten, Boxgrößen (visualize/blueprint) |
| `shop-check-2026-10-21.md` | Live-Shop-Check Waveshare/Adafruit/Alibaba/**Geizhals/BerryBase**: boxed 1×18650-Solarlader existiert nicht als Fertigprodukt; Waveshare Manager C in AT via BerryBase lagernd (€18,90) |
| `pv/` | **Datenbasis v2**: stündliche GHI — PVGIS v5.3 (TMY + reale Jahre, Wien) + Geosphere-Messung cross-validiert (`daten_holen.py`), **PV-Schätzmodul** (`schaetzung.py`: GHI → Ertrag, quell-agnostisch, selftest inkl. Cross-Check), **Standort-Registry** (`standorte.py`: Wien, Neusiedl am See; beliebig via `--lat/--lon`), **Hybrid-Solarleistungsabschätzung** Historie+Forecast aus Open-Meteo (`vorhersage.py --ort wien,neusiedl-am-see --stunden`: 14d Schätzwerte zurück + 7d Vorhersage, stündliche W/m²) mit Diagramm (`--html` → `pv/diagramm.html`, Chart.js) |

# ESP32 + Präsenz — Capability-Survey (was ist möglich?)

> **Umgekehrte Recherche:** nicht „welcher Sensor für unsere Anforderung“, sondern
> **was kann ein ESP32 bei der Präsenz-Erkennung grundsätzlich?** Stand 2026-10-27.
> Ziel: vollständige Methoden-Übersicht als Entscheidungsgrundlage für `wunschmodul-liste.md`.

## Die Methoden im Überblick (+ Preise bei unseren Distris)

| # | Methode | Hardware | Erkennt Still? | Strom | 1 Jahr Batt.? | Preis (unsere Distris) |
|---|---------|----------|----------------|-------|---------------|------------------------|
| 1 | **mmWave-Modul (LD24xx & Co.)** | externes Radar, UART | ✅ | 0,1 mA (LD2410S) – 120 mA | ⚠️ nur LD2410S | LD2410: **$3–6** (Ali); HMMD: **$2,99** (Wave); C4002: ~**$8–10**; Kit: **$26,99** (Seeed) |
| 2 | **WiFi-CSI (esp-csi)** | keine (nur ESP32) | ✅ | ~24 mA Dauer | ❌ | **€0** Zusatz-HW (2× Board nötig) |
| 3 | **PIR** | AM312 / HC-SR501 | ❌ | 0,1 mA / 65 µA | ✅ | HC-SR501: **€5,90** (BerryBase); AM312 ~€1–2 (Ali) — **⚠️ NOGO: hörbare Geräusche** |
| 4 | **Kamera + ESP-WHO** | ESP32-S3 + Kamera | ✅ (identifizierend) | hoch | ❌ | S3-CAM ~**$10–20** |
| 5 | **BLE-Scan (ESPresense)** | nur ESP32 | Geräte, nicht Personen | Dauer-Scan | ❌ | **€0** Zusatz-HW |
| 6 | **CO₂-Proxy (SCD41)** | SCD41, I²C | ✅ (verzögert) | 0,45 mA single-shot | ✅ | ~**€30–40** (BerryBase) |
| 7 | **Ultraschall** | HC-SR04 | ✅ (Distanz) | nur beim Messen | ✅ | Grove: **$4,50** (Seeed); ~€2 (Ali) |
| 8 | **Vibration** | SW420 | ⚠️ | µA | ✅ | ~€1–2 (Ali) |
| 9 | **Kapazitiv** | Folie + Touch-Pad | ✅ | µA | ✅ | ~€1 (Folie) |
| 10 | **Mikrofon** | INMP441 / analog | ⚠️ | 20–30 mA aktiv | ❌ | ~€2–5 |
| 11 | **Tür-Kontakt (Reed/Hall)** | Reed-Schalter + Magnet | Tür auf/zu → Präsenz-Indiz | ✅ (lautlos) | µA (passiv) | ✅ | ~€1–3 (Ali/BerryBase) |

## Fix-fertige Präsenz/Temp-Module bei unseren Distris (2026-10-27 Live-Check)

| Distro | Produkt | Was | Preis | Lager |
|--------|---------|-----|-------|-------|
| **Seeed** | **mmWave Human Detection Sensor Kit** (XIAO ESP32C3 + MR24HPC1 + Gehäuse) | **komplett fix-fertig**: WiFi/BLE, ESPHome, HA in 1–2 min, OTA | **$26,99** | ❌ out of stock |
| **Seeed** | 24GHz mmWave Human Static Presence Module **Lite** (MR24HPC1, XIAO-Form) | Radar-Modul,_UART, austauschbar | **$6,90** | ❌ out of stock |
| **Seeed** | XIAO ESP32-C3 | Board dafür | $4,90 | ✅ |
| **Waveshare** | **HMMD-mmWave-Sensor** (FMCW, motionless) | Radar-Modul, Plug-and-Play-Konfig | **$2,99** (eigener Shop) / **€3,95** (Eckstein DE) | ✅ |
| **DFRobot** | **Fermion C4002** (10×10 m, Mikro-Bewegung/Atmung) | **ESPHome/HA-nativ**, Occupancy/Distance/Energy-Entities | ~**$8–10** | ✅ |
| **DFRobot** | C4001 Long-Range (25 m) | UART, Präsenz 16 m / Bewegung 25 m | **€15,29** (RobotShop EU) | ✅ |
| **DFRobot** | Gravity C4001 (I2C+UART, 8 m) | I²C-fähig | ~$13 | ✅ |
| **DFRobot** | C1001 (60 GHz) | **Sturz + Schlaf + Atmung + Herzrate** | ~$30+ | ✅ |
| **DFRobot** | SEN0395 (9 m) | klassisches Radar | ~$26 | ✅ |
| **BerryBase** | HC-SR501 PIR | PIR, Ruhestrom **65 µA** | **€5,90** | ✅ (EU!) |
| **BerryBase** | **DS18B20 wasserdicht** (Temp) | 1-Wire, Edelstahl-Sonde | **€2,70** | ✅ (EU!) |
| **M5Stack** | PIR Motion Sensor Unit (AS312) | PIR, steckbar (Grove) | **$5,50** | ✅ |
| **M5Stack** | ENV III Unit (SHT30) | Temp + Feuchte + Druck | **$5,95** | ✅ |
| **M5Stack** | **CO2L Unit (SCD41)** | CO₂ + Temp + Feuchte, single-shot | **$45,90** | ✅ |
| **AliExpress** | HLK-LD2410/LD2410C | Radar, ESPHome-nativ | **$3–6** | ✅ (6–10 Tage) |
| **AliExpress** | LD2410S | **µA-Variante** (Batterie) | **$4–6** | ✅ |
| **Adafruit** | DS18B20 waterproof (#3846) | PTFE-Kabel | ~$10 | ✅ (US) |

> **Lesehilfe:** „Fix-fertig“ = Sensor + ggf. MCU + Gehäuse als konfektioniertes Produkt (Seeed Kit),
> sonst Rohmodule. BerryBase = schnellster Weg in EU (€5,95 Versand, gratis ab €150).
> Seeed-Kit ist das einzige komplett fix-fertige WiFi-Präsenz-Gerät in unserem Distro-Kreis —
> aktuell aber vergriffen (Notification-Liste sinnvoll).

---

## 1. mmWave-Radar (Hi-Link LD24xx-Familie) — der DIY-Standard

24-GHz-Radar-Module am UART; die Engine der gesamten DIY-Präsenz-Sensor-Welle (atomic14):

| Modell | Zweck | Reichweite | ESPHome | Preis | Strom |
|--------|------|-----------|---------|-------|-------|
| **LD2410** | Zonen-Präsenz (still + bewegt) | ~6 m | nativ | $3–6 | ~79 mA |
| LD2410B/C | Varianten (BT-App / Pin-Header) | ~6 m | nativ | $3–6 | ~79 mA |
| **LD2410S** | **Ultra-low-power** (µA-Standby) | ~6 m | Community | $4–6 | **~0,1 mA avg** |
| **LD2412** | bessere Still-Erkennung | ~9 m | nativ | $5–8 | ~90 mA |
| LD2420 | Budget | ~8 m | nativ | $2–3 | ~50 mA |
| **LD2450** | **Tracking bis 3 Ziele mit X/Y** | ~6 m | nativ | $6–10 | ~120 mA |

**Highlights:**
- **Dual-Radar-Rezept (2026er State of the Art):** LD2450 (wo?) + LD2412 (noch da?) fusionieren — so bauen es Apollo R PRO-1 & Co. Beide nativ in ESPHome → Fusion nur Template-Sensoren.
- **LD2410S** = einzige Batterie-Option: Community-Builds erreichen 2–3 Monate/18650 (mit PIR-Vorfilter & BLE sogar mehr).
- **Gotchas:** Firmware-Chargen-Roulette (LD2420 berüchtigt), 256000 Baud → Hardware-UART, Radar sieht durch dünne Wände (Nachbar-Haustür-Automatisierung!), jede Installation braucht Tuning-Abend (Ventilatoren/Vorhänge/Monitore).

## 2. WiFi-CSI (esp-csi) — die „smarte" ESP32-eigene Methode

**Kein Zusatz-Hardware** — der ESP32 analysiert, wie Körper die vorhandenen WiFi-Signale verändern (Channel State Information, feiner als RSSI). Offiziell von Espressif (`esp-csi`, `esp_wifi_sensing`).

**Was nachweislich möglich ist:**
- **Präsenz/Intrusion** (auch Non-Line-of-Sight, durch Wände — Springer-Paper: „Through-Wall Human Activity Recognition")
- **Aktivitätserkennung** (Gesten, Alltagsaktivitäten — MDPI: Deep-Learning-HAR direkt auf dem ESP32)
- **Atmung/Schlaf** (qqq-tech/esp-csi-human-detection: „breathing and other small movements")
- **Positionierung/Abstandsmessung** (Fingerprint/Modell-basiert)
- **esp-crab** (C5, 2 Chips, Gemeinsam-Takt-Phasensynchronisation): mm-präzise Störungs-Erkennung + großräumige Sensierung

**Chip-Ranking (Espressif):** **C5 > C6 > C3 ≈ S3 > ESP32**

**Ehrliche Grenzen (Hackster 01/2026, XIAO-Test):** „too finicky and power-hungry to replace radar" — braucht dauerhaft aktiven Chip (~24 mA), Referenz-Setup (Sender/Empfänger), kalibriertes Modell pro Raum, empfindlich auf Möbel-Veränderungen. Fürs 1-Jahres-Batteriemodul ungeeignet; als **Netz-betriebenes Experimentierfeld** sehr spannend.

## 3. PIR — der Low-Power-Klassiker

AM312 (~0,1 mA, 3–5 m) weckt den schlafenden ESP32 per Interrupt. Erkennt nur **Bewegung** (Wärmestrahlungs-Änderung), keine stillen Personen — aber das ist die einzige Methode, die praktisch **kostenlos** im Strombudget ist.

## 4. Kamera + ESP-WHO (ESP32-S3)

Espressifs `esp-who`: **Gesichts-Erkennung und -Identifizierung**, Personenzählung — läuft lokal auf dem S3 (z. B. ESP32-S3-EYE). Braucht Kamera-Interface + PSRAM → **nur S3/P4**, nicht C3. Strom: hoch (Kamera + CNN-Inferenz). Für Batterie irrelevant, für „wer ist im Raum?" (identifizierend!) die einzige Option. Datenschutz: Kamera im Raum.

## 5. BLE-Scan / ESPresense — Geräte- statt Personen-Präsenz

ESP32 scannt dauerhaft BLE-Advertisements (Handy, Watch, iBeacon) und lokalisiert per RSSI, in welchem Raum sich das Gerät befindet. Ökosystem: **ESPresense, room-assistant, Bermuda** (HA-Integration). Erkennt nicht „Person anwesend", sondern „Gerät in der Nähe" — Handy aufgeladen im Schlafzimmer = „nicht im Wohnzimmer". Dauer-Scan kostet ~20–80 mA → netzbetrieben (steckt typischerweise als „Bluetooth-Proxy" an USB-Dosen im ganzen Haus).

## 6. CO₂-Proxy (SCD41) — Präsenz als Chemie

Personen atmen → CO₂ steigt messbar. SCD41 single-shot (0,45 mA beim Messen, sonst Sleep) alle 5 min → Batterie-tauglich. **Verzögert** (Minuten), aber robust und liefert **echte Luftqualität** als Bonus (Lüftungs-Automatisierung!). Kann stillstehende Personen „sehen" (sie atmen ja).

## 7. Ultraschall (HC-SR04) — Distanz als Präsenz-Proxy

„Abstand zur Decke über dem Sessels untypisch klein → jemand sitzt dort." Duty-cycled messbar (Sensor zieht nur beim Messen). Robust, billig, aber indirekt und auf feste Plätze beschränkt.

## 8. Vibration (SW420/Piezo) — Belegungs-Spezialist

Unter Matratze/Sessel: Vibration = Bewegung im Bett. µA-Standby, Interrupt-fähig. Spezialfall „Bett belegt?" (Schlaf-Tracking-Einstieg), kein Raum-Präsenz-Ersatz.

## 9. Kapazitiv (Touch) — Belegung ohne Mechanik

ESP32-Touch-ADC + große Folie/Kupferfläche unter Matratze/Sitz: „belegt ja/nein" — auch bei völlig stiller Person (Körper verändert die Kapazität). µA. Wie Vibration ein Spezialist für Möbel-Belegung, kein Raum-Sensor.

## 10. Mikrofon — akustische Präsenz

INMP441 (I²S) oder analoges Mikro + Komparator: Sprach-/Geräusch-Erkennung, Pegel. Kontinuierlich = Chip aktiv = kein Batteriebetrieb. Binär-Variante („laut-Schwelle überschritten") per Komparator-Interrupt geht mit µA. Ethisch heikel (Mikro im Raum), als Lautstärke-Zeitreihe (unser `wunschmodul-liste.md`-Punkt) nur stichprobenartig batteriefähig.

---

## Die drei Architektur-Muster, die sich daraus ergeben

1. **Dauer-Sensor + Netz** (mmWave/LD24xx, CSI, BLE-Scan, Kamera): maximale Erkennungsqualität, braucht Steckdose — klassische Home-Assistant-Raumsensoren.
2. **Interrupt-Sensor + Deep-Sleep** (PIR, Vibration, Komparator-Mikro): µA-Basis, ESP32 schläft und wird geweckt — die 1-Jahres-Batterie-Architektur.
3. **Hybrid** (PIR weckt → mmWave/CSI verifiziert beim Verlassen; Community-Build: 2–3 Monate/18650 mit LD2410S sogar ohne PIR): bester Kompromiss aus „still erkannt" und „Batterie".

## 11. Tür-Zustand — kontaktlos messen/sehen (ohne Reed, ohne Montage am Türblatt)

Tür auf/zu ist ein **definitives Präsenzsignal** (bewegte Tür = Person da, zuverlässiger als jede
Bewegungserkennung). Ohne Magnetkontakt am Türblatt gibt es diese kontaktlosen Varianten:

| Variante | Prinzip | Hardware | Strom | 1 Jahr Batt.? | Preis | Zuverlässigkeit |
|----------|---------|----------|-------|---------------|-------|-----------------|
| **ToF-Distanz** | Abstand Rahmen→Türblatt ändert sich | VL53L0X/VL53L1X | ~20 mA beim Messen, duty-cycled ✅ | ✅ | ~$5–10 (M5Stack Unit $5) | ✅ hoch, einfach |
| **mmWave (LD2410S/12)** | Türblatt-Bewegung = Radar-Ziel | das eh vorhandene Raum-mmWave | **+0 mA** (sieht es mit) | ✅ | **€0 Zusatz** | ✅ gut (Bewegungs-Event; Endzustand via Distanz-Gates) |
| **Ultraschall** | wie ToF, akustisch | HC-SR04 | nur beim Messen ✅ | ✅ | ~€2 | ⚠️ ok, größer, Echo-Probleme möglich |
| **Magnetometer** | Metalltür verzerrt Erdmagnetfeld | QMC5883L am Rahmen | ~µA–mA beim Messen ✅ | ✅ | ~€2 | ⚠️ nur Stahltüren, Kalibrierung nötig |
| **IR-Lichtschranke** | Strahl Rahmen↔Rahmen unterbrochen | IR-LED + Empfänger | µA–mA ✅ | ✅ | ~€2–5 | ✅ gut, aber sichtbare Optik |
| **Kapazitiv** | Metalltür/Hand nähert sich Platte am Rahmen | ESP32 Touch-Pin + Folie | µA ✅ | ✅ | ~€1 | ⚠️ tür-abhängig, empfindlich |
| **WiFi-CSI** | Tür verändert Kanal massiv | 2× ESP32 (esp-csi) | ~24 mA Dauer ❌ | ❌ | €0 Zusatz-HW | ⚠️ experimentell |
| **Kamera** | visuell Tür-Zustand | ESP32-S3 + ESP-WHO | hoch ❌ | ❌ | ~$10–20 | ✅ aber Power+Datenschutz |

**ESP32-Integration (ToF-Beispiel):** VL53L0X per I²C, duty-cycle (z. B. 1×/s oder Interrupt
via GPIO bei Nähe-Change), Zustandswechsel → Event senden → Deep-Sleep. Batterie: trivial.

**Eleganteste Lösung fürs Indoor-Modul:** Das **LD2410S, das eh für Raum-Präsenz geplant ist,
sieht die Türbewegung gleich mit** — Radar reagiert auf jedes bewegte Objekt im Erfassungsbereich.
Tür-Event = Distanz-Gate-Spike; für den expliziten Zustand (offen/zu) zusätzlich ein ToF am Rahmen.
Kein separater Tür-Sensor nötig, wenn Präsenz-mmWave sowieso im Raum hängt.

## Quellen

- atomic14 — Hi-Link radar decoder (LD24xx-Familie, Preise, Dual-Radar): https://www.atomic14.com/esp32/sensors/hlk-radar-decoder/
- Espressif Techpedia — ESP-CSI Solution (Features, Szenarien, Chip-Ranking, esp-crab): https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/solution-introduction/esp-csi/esp-csi-solution.html
- espressif/esp-csi (GitHub): https://github.com/espressif/esp-csi
- Hackster — ESP-CSI DIY (XIAO, ehrliches Fazit „finicky, power-hungry"): https://www.hackster.io/limengdu0117/esp-csi-diy-wifi-human-presence-detection-f80508
- HA-Community — Battery-powered presence with LD2410S (Hybrid-Architektur, 2–3 Monate): https://community.home-assistant.io/t/battery-powered-presence-sensor-with-ld2410s/756296
- Springer — Through-Wall HAR mit ESP32-CSI: https://link.springer.com/chapter/10.1007/978-3-031-44137-0_4
- MDPI — Wi-Fi Sensing Tools/Methods (DL-HAR auf ESP32): https://www.mdpi.com/1424-8220/25/19/6220
- Espressif — esp-who (Gesichtserkennung): https://github.com/espressif/esp-who
- ESPresense (BLE-Raum-Präsenz): https://sensorpoweredhome.com/espresence-room-occupancy-tracking-ble-esp32/
- eMariete — SCD41 Low-Power-Zahlen: https://emariete.com/en/sensor-co2-sensirion-scd40-scd41/

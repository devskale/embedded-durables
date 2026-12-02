# Die schlauesten ESP32-Presence-Projekte auf GitHub

> Recherche 2026-10-27. Sortiert nach Reife/Intelligenz. Kontext: `wunschmodul-liste.md`,
> Anwendung **Zimmervermietung** („ist jemand in der Wohnung?“ — ohne Kamera).

## Tier 1 — Produktreife

### 1. francescopace/espectre — Wi-Fi Motion Sensing (CSI)
**https://github.com/francescopace/espectre**
- Wi-Fi-Präsenz/Motion-Bewegungserkennung per **CSI, auf dem ESP32 selbst** — als **offizielle ESPHome-Komponente** (esphome.io/components/espectre/).
- Explizit **privacy-first** (Manifesto: keine Bilder/Audio, aber Transparency über Sensing-Utilities) — perfekt für Miet-Kontext.
- Generiert selbst Traffic zum Gateway, verarbeitet CSI lokal. Chips: ESP32 classic/C3/S3/C5/C6.
- Forks: **PeterkoCZ91/esphome-wifi-csi** (Pairwise-Sensing, **Atemfrequenz-Erkennung**).

### 2. tommy-sense/homeassistant-addon — TOMMY
**https://github.com/tommy-sense/homeassistant-addon** · Produkt: https://www.tommysense.com
- **Through-Wall-Wi-Fi-Sensing**: ESP32-S3 fängt CSI, **Raspberry Pi 4 macht das DSP**, HA-Add-on, Live-Dashboard.
- **Stationary presence detection** (v1.2) — erkennt stillstehende Personen durch Wände.
- Startup aus Kopenhagen („privacy-focused Wi-Fi sensing“), Support für HA, Homey, **Matter**.
- Für „ist jemand in der Wohnung?“ architektonisch die *ehrlichste* Lösung (ganz Wohnung, ein System).

### 3. espressif/esp-csi — offizielle Espressif-Referenz
**https://github.com/espressif/esp-csi**
- Human-Activity-Detection, Intrusion, „breathing“-Demos, RainMaker-Integration.
- Dokumentation: Chip-Ranking C5 > C6 > C3 ≈ S3; Multi-Node-Modi (esp-crab für mm-Präzision).
- Die Grundlage, auf der ESPectre/TOMMY aufbauen.

## Tier 2 — Praktische mmWave-Arbeitspferde

### 4. tobsch/ld2410 — wiederverwendbare ESPHome-Config (ESP32-C3 + LD2410)
**https://github.com/tobsch/ld2410**
- Gemeinsame Base-Config + device-specific Substitutionen — sauberes Pattern für **mehrere Räume**.

### 5. adamb/esphome-presence-sensor — LD2410C + ESP32 + HA-API
**https://github.com/adamb/esphome-presence-sensor**
- Minimal-praktisch, dokumentiert die GPIO-Fallen (16/17 vs. 18/19 auf NodeMCU).

### 6. SmarthomeScene: DIY **Zigbee**-mmWave (ESP32-C6 + LD2410C)
**https://smarthomescene.com/guides/diy-zigbee-mmwave-presence-sensor-with-esp32-c6-and-ld2410/**
- Firmware, die Rohdaten glättet → stabile moving/still-Entitäten; Zigbee statt WiFi (spart Strom, HA ZHA).

### 7. GitHub Topic `ld2410c`
**https://github.com/topics/ld2410c** — u. a. WebSocket-Dashboard-Projekte; gut zum Stöbern.

## Tier 3 — Forschungsfront (ML auf CSI)

### 8. RS2002/CSI-BERT & CSI-BERT2 (IEEE TMC)
**https://github.com/RS2002/CSI-BERT2**
- **BERT-inspirierte Transformer auf CSI** — Pose-Estimation + Activity-Recognition device-free. Stand der Forschung.

### 9. NTUMARS/Awesome-WiFi-CSI-Sensing
**https://github.com/NTUMARS/Awesome-WiFi-CSI-Sensing**
- Die akademische Meta-Liste: Occupancy, HAR, Fall-Erkennung, Vital-Signs, Crowd-Counting.

### 10. vincenzo-afk/WIFI-based-human-presence-detection-system
**https://github.com/vincenzo-afk/WIFI-based-human-presence-detection-system**
- CSI-Dashboard mit **Zonen- + Aktivitäts-Erkennung** (Flask) — Ideenlieferant für Multi-Room.

---

## Passung zur Anwendung „Zimmervermietung“

| Ansatz | Warum für Miete geeignet/green |
|--------|-------------------------------|
| **ESPectre / TOMMY** (CSI) | marketing- & faktisch **privacy-freundlich** (kein Bild/Ton), ganze Wohnung, „durch Wände“ — aber **mains-powered + Referenz-Node + Tuning** |
| **mmWave DIY (LD2410S/12)** | still-Erkennung zuverlässig, lautlos, kein Bild/Ton; Batterie ok; 1 Sensor Flur/Eingang + Tür-Beam |
| **Meross MS605** (Fertig) | mmWave+IR, Matter/Thread lokal, 3 J Batterie — schnellste seriöse Route |
| Kamera/ESP-WHO | ❌ **NOGO in Mietwohnung** (rechtlich + Vertrauen) |

**Empfehlung für die Anwendung:** Flur/Entrée = **Tür-Beam (DIY, €22)** für Ein/Aus-Events +
**mmWave-Still-Sensor** (LD2410S-DIY oder MS605-Fertig) für „noch da (schläft)“. Beide zu einem
Occupancy-State-Machine in HA fusionieren. Wenn ganzwohnungs-durchwändig erwünscht: **TOMMY**
oder **ESPectre** mit einem ESP32-S3 + vorhandener RPi.

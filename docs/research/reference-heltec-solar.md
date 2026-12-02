# Heltec — Solar / Always-On Modules (Reference)

> Heltec Automation (https://heltec.org/) is an ESP32- und LoRa-Board-Hersteller. Für unser
> **solar self-sustaining ESP32-C3 SuperMini**-Projekt sind vor allem die **solar-fähigen LoRa-Nodes**
> und das **MeshSolar**-Power-Management relevant. Live-Recherche 2026-10-27.

## Warum Heltec hier relevant ist

Heltec ist der Hersteller, der **LoRa + Solar + Batterie-Management** am konsequentesten in
**fertige Boards** integriert. Statt selbst einen TP4056/MPPT-Lader zu bauen (unsere
`reference-rnt-solar.md`-Route), liefert Heltec Boards mit **dediziertem Solar-Eingangsport** und
teils **professionellem BMS**. Für ein "always-on"-Node das beste Off-the-shelf-Paket.

---

## 1. MeshSolar — das Herzstück (Solar + BMS + LoRa)

**https://heltec.org/project/meshsolar/**

Integriertes Power-Management + Kommunikation, aufgebaut aus:
- **BMS-Power-Management-Board** (BQ4050 + CN3795)
- **BLE+LoRa-Kommunikations-Mainboard** (kompatibel mit HT-n5262M = nRF52840 + SX1262)

| Parameter | Wert |
|-----------|------|
| Solar-Eingang | **18–24 V** (MPPT) |
| Weitere Ladequellen | USB PD3.0, 18–24 V DC |
| Batterien | **1–4 Zellen** (Li-Ion/LiPo 3.7 V, LiFePO₄ 3.2 V) |
| Lade-/Entlade-Schutz | Überladung 4.3 V, Unterspannung 2.5 V, Kurzschluss, Übertemperatur |
| Balanciertes Laden | Ja |
| Lade-Strom | ≤1.5 A |
| LoRa TX | 21±1 dBm, Reichweite bis 10 km |
| Stecker | XT30 (Solar/Pack), PH2.0-8P (Batterie) |
| Mesh | Volle Meshtastic-Unterstützung |

**Kernaussage (Hersteller):** "low-power design + high-efficiency solar charging allows devices to
operate continuously for months or even year-round without interruption" — ideal für off-grid
(Wildnis, Farm, Berg). Genau unser "always-on"-Anspruch.

**Warnung:** MeshSolar braucht einen **20-V-Lader zur Aktivierung**. Vor dem Anlegen von Strom
muss der **Batterie-DIP-Schalter** mit der Lötpad-Konfiguration übereinstimmen (sonst Board-Schaden).
Polung beachten.

---

## 2. WiFi LoRa 32 V4 — dedizierter Solar-Port

**https://heltec.org/project/wifi-lora-32-v4/**

ESP32-S3 + SX1262, die **direkteste "solar always-on"-Board-Option**:

| Parameter | Wert |
|-----------|------|
| Solar-Eingang | **1.25×2P Solar-Port, 4.7–6 V** |
| Batterie | 1.25×2P Li-Ion, 3.3–4.4 V |
| LoRa TX | High-Power 28±1 dBm / Low-Power 22 dBm |
| Stromverbrauch | **< 20 µA** (low power) |
| GNSS | 1.25×8P, separat schaltbar |
| BLE/WiFi | BT5/Mesh, 802.11 b/g/n |

**Wichtig:** V4 ist der Nachfolger des V3 und hat **neu** einen Solar-Eingang (V3 hatte keinen).
Aber: V4 ist **stromhungriger** als V3 — für kleine Solarzellen ggf. ungeeignet (Community-Hinweis).

---

## 3. WiFi LoRa 32 V3 — klassisch, ohne Solar-Port

**https://heltec.org/project/wifi-lora-32-v3/**

ESP32-S3 + SX1262, **kein** dedizierter Solar-Port (nur Li-Ion-Batterie-Port SH1.25-2P).
Batterie-Management an Bord (Laden/Entladen, Überladung, Power-Detection, USB/Batterie-Umschaltung).
Solar nur über **externen Lader** (TP4056 o. ä.) anschließbar.

---

## 4. CubeCell (ASR650x) — ultra-low-power LoRaWAN-Node

**https://docs.heltec.org/en/node/asr650x/**

ASR650x = PSoC4000 + SX1262 in einem Chip. Die **stromsparendste** Heltec-Familie:

| Parameter | Wert |
|-----------|------|
| Deep-Sleep | **3.5 µA** (mit laufendem RTC) |
| LoRa TX | 0–22 dBm |
| Solar | **Ja** — `VS`-Pin, **5.5–7 V** Solar-Panel direkt |
| Duty-Cycle-Beispiel | 10-min-Sendung → ~1 s aktiv, Rest Deep-Sleep |

**Ideale "always-on"-Node:** 3.5 µA Deep-Sleep + direkter Solar-Panel-Eingang. Für unseren
Low-Duty-Sensor-Node die beste Strom-Bilanz aller Heltec-Optionen.

---

## 5. Solar-Kits (fertige Outdoor-Lösungen)

### Solar Kit für Dev-Board (Waterproof Enclosure)
**https://heltec.org/project/solar-kit-for-dev-board-waterproof-enclosure-for-outdoor-meshtastic-meshcore/**

| Parameter | Wert |
|-----------|------|
| Solar | **5 W, 6 V** |
| Batterie | 1–4× 18650 (parallel) |
| Ausgang | 3.7 V, 1.25-2P |
| Kompatibel | Heltec V3, V4, Mesh Node T114, Wireless Tracker & mehr |
| Typ-C | 5 V/1 A, Überladung 4.25 V, Unterspannung 3.0 V |
| Solar-Ladezeit | 20–24 h @12000 mAh (bei 50.000 lux) |

**Fertiges Outdoor-Paket** — Gehäuse + Solar + Batterie + kompatibel mit allen Heltec-Boards.

### Solar Panel für IoT-Batterie (groß)
**https://heltec.org/project/solar-panel-for-iot-battery/**

| Parameter | Wert |
|-----------|------|
| Max. Power | 50 W |
| V@Pmax | 18 V |
| Voc | 21.6 V |
| Isc | 3.32 A |

Eher für größere Systeme (passt zu MeshSolar 18–24 V), nicht für ein kleines Sensor-Node.

---

## Fazit für unser Projekt

| Bedarf | Beste Heltec-Option |
|--------|---------------------|
| **Minimaler Stromverbrauch** (Sensor-Node) | **CubeCell ASR650x** — 3.5 µA Deep-Sleep, 5.5–7 V Solar direkt |
| **Fertige "always-on" LoRa-Node** | **WiFi LoRa 32 V4** — dedizierter Solar-Port, < 20 µA |
| **Professionelles Solar+BMS-Management** | **MeshSolar** — 18–24 V MPPT, 1–4 Zellen, Meshtastic |
| **Komplettes Outdoor-Paket** | **Solar Kit** (5 W, 18650, Gehäuse) |

**Hinweis:** Unser Projekt nutzt aktuell ein **ESP32-C3 SuperMini** (nicht Heltec). Heltec-Boards
sind eine **Alternative**, wenn wir auf ein integriertes Solar+BMS-Paket wechseln wollen. Die
**CubeCell**-Linie (3.5 µA) ist der stärkste Kandidat für ein Low-Duty-Sensor-Node — direkt
vergleichbar mit unserer `power-budget.md`-Rechnung.

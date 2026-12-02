# Sensor-Liste — Vineyard-Water-Node

> Gewünschte Sensoren für einen **solar-betriebenen Wasser-/Weinberg-Node** (ESP32-C3 SuperMini,
> siehe `bedarf.md`, `goal.md`). Stand 2026-10-27.
>
> **Wichtigste Erkenntnis vorab:** **Image + Video sind mit dem ESP32-C3 nicht möglich.**
> Details unter „Kritischer Punkt" weiter unten — das ändert die Board-Wahl, nicht nur die Sensorliste.

## Die vier gewünschten Sensoren

| # | Sensor | Typ | Schnittstelle | Power | Machbar auf C3? |
|---|--------|-----|---------------|-------|-----------------|
| 1 | **pH-Wasser** | Analog | ADC (analog) | ~mA, nur beim Messen | ✅ Ja |
| 2 | **Wassertemperatur** | Digital | 1-Wire | ~µA, nur beim Messen | ✅ Ja |
| 3 | **Image (Foto)** | Kamera | DVP/CSI-Parallel | hoch (Momentaufnahme) | ❌ **Nein** |
| 4 | **Video** | Kamera | DVP/CSI-Parallel | sehr hoch (kontinuierlich) | ❌ **Nein** |

---

## 1. pH-Wassersensor

**Empfehlung:** DFRobot Gravity Analog pH Sensor (SEN0169 / SEN0161-Pro) oder Atlas Scientific (teurer, präziser).

| Merkmal | Wert |
|---------|------|
| Typ | Analoger pH-Meter (Modul + Elektrode) |
| Ausgabe | Analog-Spannung → ESP32 ADC |
| Bereich | 0–14 pH |
| Genauigkeit | ±0.1 pH (Industrial), ±0.2 (Lab) |
| Power | ~mA nur während der Messung (Modul versorgt) |
| Kalibrierung | 2-Punkt (pH 4 + pH 7) nötig |
| Falle | Elektrode braucht **Feuchtigkeit** + hat begrenzte Lebensdauer; EMI-Filter nötig |

**Solar-Fit:** ✅ Gut — nur kurz beim Messen aktiv, dann Deep-Sleep. Kein Dauer-Strom.

**Wichtig:** pH-Elektroden sind **analog & störanfällig** — der ADC-Read braucht Mittelwertbildung/Filter. Für 2-Punkt-Kalibrierung den Wert in der Firmware hinterlegen.

## 2. Wassertemperatur-Sensor

**Empfehlung:** **DS18B20** (wasserfest, One-Wire). Der Standard für Wasser-/Außentemperatur.

| Merkmal | Wert |
|---------|------|
| Typ | Digital, One-Wire (1-Wire) |
| Ausgabe | Digital (kein ADC nötig) |
| Bereich | −55 °C bis +125 °C |
| Genauigkeit | ±0.5 °C |
| Power | ~1 mA beim Messen, ~µA sonst |
| Interface | 1 GPIO + 4.7 kΩ Pull-up |
| Variante | Wasserfester Edelstahl-Probe (für Wasser direkt) |

**Solar-Fit:** ✅ Hervorragend — minimaler Strom, digital (robust), wasserfeste Probe.

**Hinweis:** Mehrere DS18B20 an **einem** GPIO (One-Wire-Bus) möglich — falls du mehrere Messstellen willst.

## 3. Image (Foto)

**Empfehlung:** **nicht auf ESP32-C3** — braucht ESP32-S3/P4.

| Merkmal | Wert |
|---------|------|
| Sensor | OV2640 (Standard), OV5640 (höher) |
| Interface | **DVP**-Parallel (braucht LCD-CAM-Peripherie) |
| ESP32-C3 | ❌ **kein DVP/CSI-Interface** |
| ESP32-S3 | ✅ hat LCD-CAM-Interface + PSRAM |
| Power | hoch — Kamera + PSRAM + WiFi-Transfer |
| Board | ESP32-CAM (alt), ESP32-S3-CAM, XIAO ESP32-S3 Sense |

**Solar-Fit:** ⚠️ Problematisch. Eine Momentaufnahme ist machbar, aber der **Transfer über WiFi** kostet deutlich mehr als die Sensor-Messungen. Für unseren Low-Duty-Node (0,044 Wh/Tag) ist ein Foto ein **Vielfaches** des Tagesbudgets.

## 4. Video

**Empfehlung:** **nicht auf ESP32-C3**, und **nicht solar-tauglich** für unseren Node.

| Merkmal | Wert |
|---------|------|
| Interface | DVP/MIPI-CSI, braucht PSRAM + viel Rechenleistung |
| ESP32-C3 | ❌ **nein** |
| ESP32-S3 | ⚠️ möglich (720p MJPEG), aber stromhungrig |
| Power | Kontinuierlich hoch — **kollidiert mit Solar-Design** |

**Solar-Fit:** ❌ **Nein.** Kontinuierliches Video ist mit einem kleinen Solarpanel + Batterie nicht selbsttragend. Video heißt: großer Speicher (SD-Karte), hoher Dauerstrom, viel Übertragung. Das widerspricht dem „always-on, self-sustainable"-Ziel aus `goal.md`.

---

## Kritischer Punkt: ESP32-C3 kann keine Kamera

Das ist der **entscheidende Hardware-Fakt** für deine Anfrage:

- **ESP32-C3** (SuperMini) = RISC-V, **kein DVP/CSI-Kamera-Interface**, kein PSRAM.
  → **Kein OV2640, kein Bild, kein Video.**
- **ESP32-S3** hat das **LCD-CAM-Interface + PSRAM** → Kamera möglich.
- **ESP32-P4** hat sogar **MIPI-CSI** → beste Video-Option, aber größer/teurer.

**Konsequenz:** Du musst dich entscheiden:

| Option | Board | pH + Temp | Foto | Video |
|--------|-------|-----------|------|-------|
| **A — Nur Sensoren** | ESP32-C3 SuperMini | ✅ | ❌ | ❌ |
| **B — Sensoren + Foto** | ESP32-S3-CAM / XIAO S3 Sense | ✅ | ✅ (gelegentlich) | ❌ |
| **C — Sensoren + Video** | ESP32-S3 (groß) / P4 | ✅ | ✅ | ⚠️ (nicht solar-tauglich) |

**Empfehlung:** Für ein **solar-self-sustaining**-Node ist **Option A** die einzige, die das `goal.md`-Ziel („indefinitely, off-grid") wirklich erfüllt. Foto (**Option B**) ist ein Kompromiss: machbar, aber der Energie-/Übertragungsaufwand sprengt das Mini-Budget. Video (**Option C**) widerspricht dem Solar-Design grundsätzlich.

---

## Energie-Rechnung für die Sensoren (grober Check)

Aus `bedarf.md`: Node-Budget ~**0,044 Wh/Tag** (Wake alle 10 min, WiFi 2 s).

| Sensor | Zusatz-Energie pro Messung | Machbar? |
|--------|---------------------------|----------|
| pH | ~mW × Sekunden → vernachlässigbar | ✅ |
| Wassertemperatur | ~mW × Sekunden → vernachlässigbar | ✅ |
| Foto | **~100+ mWs** (Kamera + PSRAM + WiFi-Transfer) | ⚠️ sprengt Budget |
| Video | **kontinuierlich** | ❌ nicht solar |

**Fazit:** pH + Wassertemperatur passen perfekt in das Solar-Budget. Image/Video sind **nicht** mit dem ESP32-C3-Solar-Node vereinbar — entweder Board wechseln (S3) oder auf Foto/Video verzichten.

# Wunschmodul — Präsenz + Temperatur, 1 Jahr Batterie

> **Ideal-Modul:** Präsenz-Erkennung + Temperatur, **1 Jahr** auf Batterie. Stand 2026-10-27.
> **Entscheidender Punkt:** Für 1 Jahr ist der Präsenzsensor **PIR** (µA-Standby) — **kein mmWave-Radar.**
> mmWave (LD2410 & Co.) zieht **50–120 mA Dauerstrom** → nach Tagen leer, niemals 1 Jahr.

---

## Energie-Rechnung (der Kern)

Basisstrom (alles im Deep-Sleep/Standby): **PIR AM312 (0,1 mA) + ESP32-C3 ohne LED (0,043 mA) + DS18B20 (~0 mA)** ≈ **0,144 mA**.

| Wake/Tag (PIR-Interrupt oder Timer) | mAh/Tag | **mAh/Jahr** |
|-------------------------------------|---------|--------------|
| 0 (nur Standby) | 3,46 | 1261 |
| 4 | 3,72 | 1359 |
| 24 | 5,06 | **1845** |
| 96 | 9,86 | 3597 |

**Batterie vs. 1 Jahr** (bei 24 Wake/Tag, 1845 mAh/Jahr):

| Batterie | Jahre |
|----------|-------|
| 1000 mAh | 0,54 |
| **2500 mAh 18650** | **1,35** |
| 3000 mAh | 1,63 |
| 5000 mAh 21700 | 2,71 |

> **Fazit:** Eine **18650 (2500 mAh)** hält **~1,4 Jahre** — locker 1 Jahr. Selbst bei 96 Wake/Tag (alle 15 min) reicht eine 18650 für ~2 Jahre. **Kein Solar nötig.**

---

## BOM — Wunschmodul

### 1. Präsenz-Sensor — **PIR, nicht mmWave!**
| Teil | Empfehlung | Standby | Warum | Preis |
|------|-----------|---------|-------|-------|
| **PIR-Bewegungsmelder** | **AM312** (Mini-PIR) | **~0,1 mA** | µA-Standby, weckt ESP32 per Interrupt, 3–5 m Reichweite | ~€1–3 |
| *Alternativ* | HC-SR501 | ~50 µA–1 mA | billiger, aber größer + unzuverlässiger bei low-power | ~€1 |

> **⚠️ mmWave-Radar (LD2410/LD2412/LD2450) NICHT verwenden** für 1 Jahr:
> - LD2410: **~80 mA** Dauerstrom → 2500 mAh leer in **~31 h**
> - LD2412/LD2450: **90–120 mA** → noch schlimmer
> - Nur sinnvoll bei **Netzbetrieb** (Steckdose) oder **Solar + großer Batterie**.
> PIR erkennt **nur Bewegung**, mmWave erkennt **auch stillstehende Personen**. Für 1 Jahr Batterie: PIR.

### 2. Temperatur-Sensor
| Teil | Empfehlung | Interface | Preis |
|------|-----------|-----------|-------|
| **Temperatur** | **DS18B20** (wasserfest/normal) | 1-Wire | ~€3–5 |
| *Alternativ* | SHT30 (Temp + Luftfeuchte, I²C) | I²C | ~€5 |

> **DS18B20** = minimaler Strom, digital. **SHT30** liefert zusätzlich Luftfeuchtigkeit (falls gewünscht).

### 3. Mikrocontroller
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **MCU** | **ESP32-C3 SuperMini** | schon im Projekt, WiFi/BLE, low-power | ~€4–6 |
| **Kritisch:** POW-LED entfernen | Lötarbeit | spart **~1 mA** (sonst 30× mehr Standby) | — |

> **Alternative für noch besseren Sleep:** **Seeed XIAO ESP32-C3** (~2–5 µA Deep-Sleep, SGM6029-Buck) — deutlich besser als SuperMini. Für 1 Jahr aber nicht zwingend.

### 4. Stromversorgung
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **Batterie** | **18650 (2500 mAh)** | **~1,4 Jahre**, Standard | ~€4–6 |
| **Batteriehalter** | 18650-Klemme/-Box | einfacher Wechsel | ~€1–2 |
| **Lademodul** | TP4056 | zum Aufladen, kein Solar nötig | ~€1–3 |

### 5. Gehäuse
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **Gehäuse** | kleine IP-Box / 3D-Druck | Elektronik + Batterie | ~€5 |

---

## Gesamt-BOM (grob)

| Kategorie | Teile | Geschätzt |
|-----------|-------|-----------|
| Präsenz | AM312 PIR | €2 |
| Temperatur | DS18B20 | €4 |
| MCU | ESP32-C3 SuperMini | €5 |
| Strom | 18650 + Halter + TP4056 | €10 |
| Gehäuse | IP-Box | €5 |
| **Summe** | | **~€26** |

---

## Entscheidungstabelle

| Frage | Ja | Nein |
|-------|----|------|
| **Präsenz-Prinzip** | **PIR** (µA, 1 Jahr) | mmWave (50–120 mA, Tage) |
| **Solar?** | optional | ❌ nicht nötig für 1 Jahr |
| **Board** | ESP32-C3 SuperMini (LED fixen) | Seeed XIAO C3 (besserer Sleep) |
| **Batterie** | 18650 (2500 mAh) → 1,4 Jahre | LiPo 1000 mAh → 0,5 Jahr |
| **Temp-Sensor** | DS18B20 | SHT30 (mit Feuchte) |

**Meine Empfehlung:** **AM312 PIR + DS18B20 + ESP32-C3 SuperMini (LED entfernt) + 18650**. Hält **~1,4 Jahre** — eine Saison locker, meist zwei. Komplett ohne Solar, ~€26.

---

## Wichtige Einschränkung

**PIR erkennt nur Bewegung, keine stillstehende Person.** Wenn du "Präsenz" im Sinne von "jemand sitzt/steht still da" brauchst (z. B. Raumbelegung), ist **mmWave** die richtige Wahl — aber dann **nicht 1 Jahr auf Batterie**. Dann: **Netzbetrieb** oder **Solar + große Batterie**. Sag mir, was "Präsenz" für dich heißt, dann schärfe ich das Modul entsprechend.

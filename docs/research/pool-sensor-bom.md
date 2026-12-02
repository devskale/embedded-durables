# Pool-Sensor — BOM-Liste (Module / Sensoren / Wasser)

> **Pool-Sensor, soll EINE SAISON durchhalten** (Mai–Okt, ~180 Tage). Stand 2026-10-27.
> **Wichtigster Pivot:** Eine Saison ist VIEL lockerer als „für immer selbsttragend" (`goal.md`).
> → **Kein Solar nötig.** Eine einzige 18650 reicht für die Saison (sogar 3+ Saisons).

---

## Energie-Rechnung (die entscheidende Zahl)

Aus `power-budget.md`: SuperMini ohne POW-LED = **0,043 mA** Deep-Sleep; Wake = ~120 mA für 2 s (Messen + WiFi-Senden).

| Sende-Intervall | Ø-Strom | mAh/Tag | **mAh/Saison (180 d)** |
|-----------------|---------|---------|------------------------|
| alle 10 min | 0,44 mA | 10,6 | 1913 |
| **alle 30 min** | **0,18 mA** | **4,2** | **762** |
| alle 60 min | 0,11 mA | 2,6 | 474 |
| alle 2 h | 0,08 mA | 1,8 | 330 |
| alle 6 h | 0,05 mA | 1,3 | 234 |

**Batterie vs. Saison** (bei 30-min-Intervall, 762 mAh/Saison):

| Batterie | Saisons |
|----------|---------|
| 1000 mAh LiPo | 1,3 |
| **2500 mAh 18650** | **3,3** |
| 3000 mAh 18650 | 3,9 |
| 5000 mAh 21700 | 6,6 |

> **Fazit:** Eine **18650 (2500 mAh)** hält **3+ Saisons**. Selbst bei 10-min-Intervall (1913 mAh) reicht eine 18650 für eine ganze Saison. **Solar ist optional** — nur nötig, wenn du den Sensor nie wieder anfassen willst.

---

## BOM — Module / Sensoren / Wasser

### 1. Mikrocontroller (MCU)
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **MCU** | **ESP32-C3 SuperMini** | schon im Projekt (`bedarf.md`), WiFi, BLE, low-power | ~€4–6 |
| **Kritisch:** POW-LED entfernen | Lötarbeit | spart **~1 mA kontinuierlich** (größter Einzel-Win) | — |

> **Wichtig:** SuperMini ohne LED-Fix = ~1,5 mA Deep-Sleep → 30-min-Intervall = **~7000 mAh/Saison** (4× mehr). LED entfernen oder auf eine batteriefreundliche Alternative (Seeed XIAO C3, ~2–5 µA) wechseln.

### 2. Stromversorgung
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **Batterie** | **18650 (2500 mAh)** | 3+ Saisons, Standard, billig | ~€4–6 |
| **Batteriehalter** | 18650-Klemme oder -Box | einfacher Wechsel | ~€1–2 |
| **LDO/Regulator** | TP4056 (Lademodul) **oder** direkt an 3V3 | Für Saison-Betrieb reicht ein TP4056; LDO-Umgehung spart Leckage | ~€1–3 |

> **Hinweis:** Da **kein Solar** nötig ist, ist der **TP4056-Lader** (zum Aufladen vor der Saison) völlig ausreichend. Die MPPT-Manager aus `solar-batt-solutions.md` sind hier **overkill**.
> **Besser:** Batterie **direkt an den 3V3-Pin** speisen (LDO umgehen) → spart die Quiescent-Leckage des LDO.

### 3. Sensoren
| Teil | Empfehlung | Typ | Interface | Preis |
|------|-----------|-----|-----------|-------|
| **pH-Wasser** | **DFRobot Gravity Analog pH** (SEN0161-V2) | Analog | ADC | ~€25–35 |
| **Wassertemperatur** | **DS18B20** (wasserfest, Edelstahl-Probe) | Digital | 1-Wire | ~€3–6 |
| **Optional: Wasserstand** | kapazitiver/analoger Level-Sensor | Analog | ADC | ~€5 |

> **pH:** braucht **2-Punkt-Kalibrierung** (pH 4 + pH 7) + Mittelwertfilter (Analog ist störanfällig). Elektrode braucht **Feuchtigkeit** + hat begrenzte Lebensdauer.
> **DS18B20:** mehrere an **einem** GPIO (One-Wire-Bus) möglich — falls mehrere Messstellen.

### 4. Wasser / Gehäuse (der kritische Teil!)
| Teil | Empfehlung | Warum | Preis |
|------|-----------|-------|-------|
| **Wasserdichtes Gehäuse** | **IP68**-Box (ABS/PC) | Sensor-Elektronik trocken halten | ~€5–10 |
| **Kabeldurchführung** | PG7/PG9-Kabelverschraubung (IP68) | wasserdichtes Kabel in die Box | ~€1–2 |
| **Kabel** | wasserdichtes Kabel / Anschluss | pH-Probe + Temp-Probe in den Pool | ~€3–5 |
| **Befestigung** | Poolrand-Klemme / Schwimmhalter | Sensor positionieren | ~€2–5 |

> **⚠️ Der kritische Punkt:** Die **Elektronik (MCU + Batterie) bleibt TROCKEN** in der IP68-Box. Nur die **Sensoren (pH-Probe, DS18B20-Sonde)** gehen ins Wasser. Die **Kabeldurchführung** muss IP68-dicht sein — sonst dringt Feuchtigkeit ein und zerstört die Elektronik.
> **pH-Probe** ist die empfindlichste Komponente — sie ist für **kontinuierliches Eintauchen** gemacht (24/7), aber die Elektronik (Modul) gehört in die trockene Box.

---

## Gesamt-BOM (grob)

| Kategorie | Teile | Geschätzt |
|-----------|-------|-----------|
| MCU | ESP32-C3 SuperMini | €5 |
| Strom | 18650 + Halter + TP4056 | €10 |
| Sensoren | pH (DFRobot) + DS18B20 | €30 |
| Wasser | IP68-Box + Verschraubung + Kabel | €15 |
| **Summe** | | **~€60** |

---

## Optionen / Entscheidungen

| Frage | Option A | Option B |
|-------|----------|----------|
| **Solar?** | ❌ Nein — Batterie reicht für Saison | ✅ Ja — wenn "nie wieder anfassen" |
| **Board** | ESP32-C3 SuperMini (LED fixen) | Seeed XIAO C3 (besserer Sleep) |
| **Foto/Video?** | ❌ Nicht mit C3 möglich | ESP32-S3 (aber Stromhunger, s. `sensor-liste.md`) |
| **Sende-Intervall** | 30 min (762 mAh/Saison) | 10 min (1913 mAh/Saison) |

**Meine Empfehlung:** **Kein Solar**, eine **18650**, **30-min-Intervall**, ESP32-C3 SuperMini mit **entfernter POW-LED**. Das hält die ganze Saison mit **>3× Reserve** — und du musst nichts anfassen außer die Batterie im Herbst zu tauschen.

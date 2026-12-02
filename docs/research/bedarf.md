# Anforderungen + Verbrauchs-/Solar-Bedarf-Abschätzung

## Anforderungen

| Requirement | Typ | Wert / Anmerkung |
|-------------|-----|------------------|
| **MCU** | pflicht | ESP32-C3 SuperMini |
| **Stromversorgung** | pflicht | Solar + Batterie, selbsttragend |
| **Funk** | offen | WiFi / BLE / LoRa (entscheidet Verbrauch) |
| **Sensor** | offen | noch nicht festgelegt |
| **Duty Cycle** | offen | bestimmt Panel-/Batteriegröße |
| **Betrieb** | pflicht | ganzjährig, auch bewölkt |

## ESP32 Durchschnittsverbrauch (Wh/Tag)

Betriebsspannung 3,3 V. Der Verbrauch hängt fast nur vom **Duty Cycle** ab.

| Szenario | Ø-Strom | Ø-Leistung | Wh/Tag | mAh/Tag |
|----------|---------|-----------|--------|---------|
| **Immer an, kein WiFi** | 24 mA | 0,079 W | **1,90 Wh** | 576 mAh |
| **Wake alle 10 min, WiFi 2 s** | 0,55 mA | 0,0018 W | **0,044 Wh** | 13,2 mAh |
| **Wake alle 1 h, WiFi 2 s** | 0,13 mA | 0,0004 W | 0,011 Wh | 3,2 mAh |
| **Wake alle 10 min, BLE 2 s** | 0,32 mA | 0,0010 W | 0,025 Wh | 7,6 mAh |

**Realistischer Fall (Annahme):** Node wacht **alle 10 min**, sendet **2 s** via WiFi → **~0,044 Wh/Tag**.

> **Hinweis:** Der SuperMini im Deep-Sleep zieht ~1–2 mA (POW-LED + LDO). Ohne diese Fixes (LED entfernen, 3V3 direkt speisen) steigt der Grundverbrauch deutlich.

## Solar-Bedarf (Annahme: 0,044 Wh/Tag Node)

Panel-Nennleistung × Sonnenstunden × 60 % Wirkungsgrad = realer Tagesertrag.

### Sommer (Wien, ~8 h gute Sonne)
| Panel | Ertrag/Tag | Faktor über Bedarf |
|-------|-----------|-------------------|
| 0,5 W | 2,40 Wh | 54× |
| **1 W** | 4,80 Wh | **109×** |
| 2 W | 9,60 Wh | 218× |
| 5 W | 24,0 Wh | 545× |

### Winter (Wien, ~1,5 h gute Sonne)
| Panel | Ertrag/Tag | Faktor über Bedarf |
|-------|-----------|-------------------|
| 0,5 W | 0,45 Wh | 10× |
| **1 W** | 0,90 Wh | **20×** |
| 2 W | 1,80 Wh | 41× |
| 5 W | 4,50 Wh | 102× |

### Winter bewölkt (~0,5 h)
| Panel | Ertrag/Tag | Faktor über Bedarf |
|-------|-----------|-------------------|
| 0,5 W | 0,15 Wh | 3,4× |
| **1 W** | 0,30 Wh | **6,8×** |
| 2 W | 0,60 Wh | 13,6× |
| 5 W | 1,50 Wh | 34× |

**Ergebnis:** Selbst im **bewölkten Winter** liefert ein **1-W-Panel** noch ~7× den Tagesbedarf. Ein **0,5-W-Panel** reicht selbst dort. Die Batterie ist also der eigentliche Puffer für längere Schlechtwetter-Perioden.

## Batterie-Bedarf (Autonomie ohne Sonne)

Bei 13,2 mAh/Tag (10-min-Node):

| Batterie | Puffer ohne Sonne |
|----------|-------------------|
| 1000 mAh | ~76 Tage |
| 2000 mAh | ~152 Tage |
| 2500 mAh (18650) | ~189 Tage |
| 3000 mAh | ~227 Tage |
| 5000 mAh | ~379 Tage |

**Ergebnis:** Eine **18650 (2500 mAh)** hält ~190 Tage ohne Sonne — massiv überdimensioniert für den Low-Duty-Node. Die Batterie ist fast nur Nacht-/Wolkenpuffer.

## Fazit

| Größe | Empfehlung |
|-------|-----------|
| **Panel** | **0,5–1 W** reicht locker (auch Winter bewölkt) |
| **Batterie** | **18650 (2500 mAh)** — mehr als genug Puffer |
| **Kritisch** | SuperMini-LED + LDO fixen (sonst steigt Grundverbrauch) |

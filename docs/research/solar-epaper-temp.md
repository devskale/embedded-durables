# Indoor-Solar E-Paper Thermometer — Block-Skizze

(Stand: Nov 2026 · Ziel: ESP32-C3 + E-Paper + Temperatur, 15-min-Update,
indoor-solarbetrieben, ohne Netz)

## 1 | Block-Diagramm

```
                    ┌──────────────────────────────────────────────┐
                    │                ENERGIE (Solar)                │
                    │                                                │
                    │   ┌──────────────┐      ┌─────────────────┐   │
                    │   │  Solarmodul   │      │ Energy Harvest  │   │
                    │   │  ~6V / 5.5V   │─────▶│  BQ25570         │   │
                    │   │  (Indoor-opt.)│      │  MPPT + LiPo-Lade│   │
                    │   └──────────────┘      └────────┬────────┘   │
                    │                                   │ 3.3V       │
                    │                        ┌──────────▼────────┐  │
                    │                        │   LiPo-Akku 3.7V  │  │
                    │                        │   500 mAh (Puffer)│  │
                    │                        └──────────┬────────┘  │
                    │                                   │            │
                    │                        ┌──────────▼────────┐  │
                    │                        │    ESP32-C3        │  │
                    │                        │  Deep-Sleep-Modus  │  │
                    │                        │  RTC-Timer 15 min  │  │
                    │                        └───┬─────┬─────┬────┘  │
                    └────────────────────────────┼─────┼─────┼──────┘
                                                  │     │     │
                                         ┌────────▼┐ ┌──▼──┐ ┌▼──────────┐
                                         │  SHT30  │ │ SPI │ │  E-Paper  │
                                         │  (I2C)  │ │     │ │  2.9"     │
                                         │ Temp+RH │ │     │ │ (bistabil)│
                                         └─────────┘ └─────┘ └───────────┘
```

## 2 | Energiekette (die entscheidende Idee)

Zwei Eigenschaften, die sich perfekt ergänzen:

1. **E-Paper ist bistabil** → hält das Bild mit **0 Strom**, ohne dass der MCU läuft.
   Die Anzeige bleibt sichtbar, während alles schläft.
2. **Deep-Sleep ist das A und O** → ESP32-C3 schläft 15 min (~5–10 µA), wacht kurz
   auf, liest Temp, refresht Display, schläft wieder.

Der **Akku ist der Energiepuffer**: Solar lädt ihn über den Tag, der MCU zieht nur
winzige Portionen. So überlebt das System auch Dunkelphasen (Nacht, bewölkt).

> ⚠️ **Kein TP4056!** Der ist für USB/Hochstrom. Für Indoor-Solar brauchst du einen
> **Energy-Harvesting-Chip** (BQ25570), der auch bei wenigen mW noch effizient lädt
> und MPPT macht.

## 3 | Komponenten

| Teil | Empfehlung | Warum |
|---|---|---|
| **MCU** | ESP32-C3 (vorhanden) | Deep-Sleep ~5–10 µA, RTC-Timer-Wakeup, WiFi optional |
| **Display** | Waveshare 2.9" E-Paper (SPI) | Bistabil = kostenlos halten, 296×128, gut lesbar |
| **Sensor** | SHT30 (I2C) | Genau (±0.3 °C), niedriger Strom, auch Luftfeuchte |
| **Solar** | Indoor-Modul ~6V | Für Innenlicht dimensioniert |
| **Charger** | **BQ25570** (Energy Harvesting + MPPT) | Ultra-low-Iq, MPPT für schwaches Licht, sauberes LiPo-Laden |
| **Akku** | LiPo 3.7V ~500 mAh | Energiepuffer, ~150 Tage ohne Solar |

## 4 | Verdrahtung (Pin-Map)

| ESP32-C3 | → | Komponente |
|---|---|---|
| 3V3 | → | SHT30 VCC, E-Paper VCC |
| GND | → | alle GND |
| GPIO (I2C) SDA/SCL | → | SHT30 |
| GPIO SPI: SCK/MOSI/CS/DC/RST/BUSY | → | E-Paper |

## 5 | Power-Budget (pro 15-min-Zyklus)

| Phase | Strom | Dauer | Energie |
|---|---|---|---|
| Deep-Sleep | 10 µA | ~898 s | 9 mAs |
| Temp lesen (SHT30) | 5 mA | ~0.5 s | 2.5 mAs |
| E-Paper-Refresh | ~20 mA | ~3 s | 60 mAs |
| **Summe / Zyklus** | | | **~72 mAs = 0.02 mAh** |

**Pro Tag (96 Zyklen):** ~2 mAh + Sleep ~0.9 mAh ≈ **~3 mAh/Tag**

→ Ein **500-mAh-LiPo** reicht **~150 Tage** ohne Solar. Mit Indoor-Solar-Trickle wird
das System **selbsttragend** — vorausgesetzt, das Panel liefert im Schnitt mehr als
~3 mAh/Tag (bei Innenlicht machbar, aber **knapp**).

## 6 | Firmware-Ablauf (Deep-Sleep-Loop)

```
boot.py
  └─ deep_sleep vorbereiten (RTC-Timer 15 min)
       │
       ▼
  WAKE (RTC-Timer 15 min)
  ├─ I2C init → SHT30 lesen (Temp)
  ├─ E-Paper init → Refresh (Temp anzeigen)
  └─ E-Paper power down (Bild bleibt!)
       │
       ▼
  deep_sleep(15 min)   ← alles aus, nur RTC läuft
       │
       └─────▶ (wiederholt sich)
```

**Kernpunkte:**
- **E-Paper nach Refresh komplett power-downen** (`epd.sleep()` / `epd.power_off()`)
  — das Bild bleibt trotzdem stehen.
- **WiFi nur wenn nötig** (z. B. NTP-Zeit oder Remote-Temp). Für reine lokale Temp:
  **gar kein WiFi** → noch weniger Strom, robuster.
- **SHT30 nicht dauerhaft bestromen** — nur beim Wake kurz einschalten.

## 7 | Design-Hinweise

1. **Indoor-Solar ist marginal** — der kritischste Punkt. Bei typischem Innenlicht
   (~300–500 lux) liefert ein kleines Modul nur wenige mW. Deshalb: **maximaler
   Deep-Sleep-Anteil** (kein WiFi wenn möglich), Akku groß genug als Puffer.
2. **E-Paper-Refresh ist der größte Energiebrocken** — aber nur 3 s alle 15 min.
   Zum Sparen: **Partial-Refresh** nur bei Temp-Änderung.
3. **Akku als Puffer ist Pflicht** — Solar allein reicht nicht für die Refresh-Spitzen.
4. **Zeitquelle:** Wenn du Zeit/Datum anzeigen willst, brauchst du WiFi + NTP
   (kostet Strom). Für reine Temp: weglassen.

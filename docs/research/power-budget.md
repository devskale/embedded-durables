# Power Budget — ESP32-C3 SuperMini

## Measured / spec power draw

The **chip** is frugal; the **board** is not. The onboard LDO + red POW LED dominate deep sleep.

| Mode | Current | Notes |
|------|---------|-------|
| **Deep sleep (chip)** | ~5 µA | ESP32-C3 datasheet spec |
| **Deep sleep (bare module)** | 8,14 µA | ESP-IDF docs, Joulescope-measured bare module |
| **Deep sleep (board, LED removed)** | ~43 µA | mischianti spec; **bestätigt: XIAO C3 = 41,6 µA** (Qoitech Otii-Messung 08/2026) |
| **Deep sleep (board, LED on)** | ~1–2 mA | the red POW LED alone eats ~1 mA; Reddit 11/2025: LED entfernt → 1,3 mA |
| **Light sleep (radio off)** | 130 µA (chip) / **193 µA (XIAO-Board)** | Qoitech-Messung; Seeed-Spec 4 mA gilt nur MIT WiFi-Verbindung (DTIM) |
| **Light sleep (WiFi verbunden)** | ~2–4 mA | DTIM-Beacon-Wakeup |
| **Modem sleep (CPU idle)** | 20 mA @ 160 MHz / 15 mA @ 80 MHz | Datasheet; Qoitech XIAO C3: 17 mA |
| **Active, CPU on, no radio** | ~24 mA | ESP-IDF measured 23.88 mA |
| **Active, RX** | 87 mA | Datasheet Table 13 |
| **Active, WiFi TX burst** | **260–325 mA Peak** | Datasheet: 325 mA @ 802.11b/21 dBm, 272 mA @ 11g, 260 mA @ 11n; kurzzeitig |

### The gotcha
The SuperMini's onboard 3.3 V LDO + red power LED are what kill deep-sleep efficiency — not the ESP32-C3.
A **Seeed XIAO ESP32-C3** (SGM6029 buck, ~2.3 µA quiescent) reaches ~2–5 µA deep sleep because it has a proper low-quiescent regulator and no LED on the rail. The SuperMini is a ~10× worse sleeper for the same chip.

### Firmware-Falle (Qoitech 08/2026)
`gpio_deep_sleep_hold_en()` auf **non-RTC-Pins** (C3: nur GPIO0–5 sind RTC-fähig) verursacht **stille Leckage durch die LED-Schaltung**: 461 µA statt 41,6 µA auf dem XIAO C3 — kein Compiler-Warnung, kein Laufzeitfehler. Für die Serie: GPIO-Hold nur auf RTC-Domäne oder ganz weglassen.

### Quellen (Web-Abgleich 2026-10-24)
- Qoitech, „ESP32-S3 Deep Sleep Power: vs C3 vs C6, Measured" (Otii Ace Pro, XIAO-Boards): https://www.qoitech.com/blog/esp32-s3-c3-c6-sleep-power-consumption/
- ESP-IDF docs, Current Consumption Measurement of Modules (C3): https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-guides/current-consumption-measurement-modules.html
- ESP32-C3 Datasheet, Tables 13/14 (RF-/Work-Modes): https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf

## Energy budget example

Sensor node: wakes **every 10 min**, connects WiFi, sends, sleeps.
- 2 s active @ ~120 mA
- 598 s sleep @ ~50 µA

Average current ≈ 0.45 mA → **~10.8 mAh/day**

A 2500 mAh 18650 lasts **~230 days** on that alone. For solar, you only need to replace ~11 mAh/day — a tiny panel does that in minutes of sun.

## The 3 real fixes for self-sustainability

1. **Remove the POW LED** — biggest single win, saves ~1 mA continuously.
2. **Bypass the onboard LDO** — feed battery (3.0–4.2 V) **directly to the 3V3 pin** instead of 5V/VIN. The LDO always draws otherwise. (Or swap to a low-quiescent buck.)
3. **Use a low-quiescent charger** — a TP4056's own drain (incl. charge LED) can eat your whole sleep budget. Prefer a disable-able charger or an MPPT/harvesting one.

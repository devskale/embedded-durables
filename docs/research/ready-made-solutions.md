# Ready-Made Low-Power Solar + Battery Solutions

Curated off-the-shelf options for a self-sustainable ESP32 node. Ranked by how "done-for-you" they are.

## Tier A — Complete solar node (buy one, add a cell, done)

### SN1 Solar Node (~$50, Tindie) — ⭐ best match for "1× 18650 + solar"
The closest thing to exactly what you described: a **waterproof enclosure with a solar panel in the lid**, 18650 holder, and everything integrated.
- **ESP32-C3-WROOM-02U** (RISC-V, WiFi 4 + BLE 5) — replaces your SuperMini
- **IP67 enclosure** with solar panel on the lid
- **1× or 2× 18650** holder (button-top only)
- Solar charger **CN3163** + **TPS63802 buck-boost** (3.3 V) + battery protection (dual DW01A + FS8205A)
- USB-C for programming/charging
- ESPHome firmware pre-installed, GPIOs broken out, prototyping area
- **You add:** 1× button-top 18650 (not included)
- Caveats: only button-top cells; cheap panel per reviews; no IP-rated external connector; don't charge lithium above ~40 °C (hard in full sun).
- https://www.cnx-software.com/2026/04/07/sn1-solar-node-an-esp32-c3-based-board-with-ip67-enclosure-solar-charging-esphome-firmware/

### ESP32-S3 PowerFeather V2 (~$30)
A "solar ESP32" dev board — chip + charger + battery management on one board. More of a dev board than a sealed node.
- ESP32-S3, deep sleep ~20 µA (ship/shutdown ~1 µA)
- Li-ion/LiPo/**LiFePO4** charging, up to 2 A, firmware-configurable
- MAX17260 fuel gauge (state of charge, health, cycle count)
- **Solar input up to 18 V**, MPP voltage settable (near-MPPT)
- Load switches on two 3.3 V rails to cut peripherals in sleep
- Arduino + ESP-IDF SDK
- https://www.powerfeather.dev/

## Tier B — Solar power manager module (keep your SuperMini)

Buy the manager + panel + cell, wire panel→manager→SuperMini.
| Part | Why | ~Price |
|------|-----|--------|
| **Solar Power Manager 5V** (DFRobot) / **Waveshare (D)** | MPPT + charge + protection + regulated 5 V out | $15–20 |
| **6 V / 2 W solar panel** | massive headroom for a low-duty node | $8 |
| **1× 18650** (button-top, protected) | the buffer | $5 |

Feed the **5 V output → SuperMini 5V pin**, panel→manager, 18650→manager.

## Tier C — Cheap solar+battery circuit reference (NOT an ESP32 PSU)

### SOL-EXPERT "Solar-Nachtlicht" soldering kit (Reichelt, €6.85)
A solar garden-night-light kit. **Not** a power supply for an ESP32 — it drives a single LED. But it's a cheap, proven solar+battery charging circuit (QX5252) and a good learning/reference build.
- Solar cell + rechargeable AA/NiMH + QX5252 charge electronics
- Charges by day, runs a warm-white LED (~25 mA) at dusk, cuts off on low charge to prevent deep discharge
- https://www.reichelt.at/at/de/shop/produkt/loetbausatz_solar-nachtlicht_-337599
- Article: SOL-EXP 29550, EAN 4037373295500

## Not relevant here
- **LILYGO T-Solar Kit** — solar+battery, but only compatible with LILYGO boards (2.0 solar interface), NOT the SuperMini.

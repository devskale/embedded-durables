# Solar + Battery Solutions

## Tier 1 — Turnkey "solar power manager" boards (buy one, wire panel + battery, done)
Already contain MPPT/charger + low-quiescent regulator + battery management. Just add a panel and a Li-ion cell.

| Board | Input panel | Output | Why it's good | Price |
|-------|-------------|--------|---------------|-------|
| **DFRobot Solar Power Manager 5V (DFR0580)** | 5 V panel | **5 V / 1 A** | MPPT, Li-ion charging, battery protection, regulated 5 V | ~$15 |
| **Waveshare Solar Power Manager (D)** | **6–24 V panel** | **5 V/3 A** + 3.3 V | MPPT, Type-C input, multi-protection, very flexible panel choice | ~$20 |
| **Adafruit Universal USB/DC/Solar Li-Ion charger (#4755)** | **6–10 V solar** or USB | 3.7/4.2 V | Super simple, well documented, low quiescent | ~$20 |

**For the SuperMini:** DFRobot 5V or Waveshare (D) are cleanest — output **5 V** to feed the SuperMini's **5V/VIN pin** exactly like a USB cable. Zero wiring logic.

⚠️ Caveat: 5 V-output managers feed the SuperMini's **onboard LDO**, which still draws current in deep sleep. Feed the **3V3 pin** directly from the battery to bypass it.

## Tier 2 — "Solar ESP32 board" (chip + charger + battery management on ONE board)
- **ESP32-S3 PowerFeather V2** ([powerfeather.dev](https://www.powerfeather.dev/)) — ESP32-S3 + LiFePO4/Li-ion solar charger + MPPT + battery monitoring + load switch, with SDK. A "solar ESP32" dev board. ~$30.

## Tier 3 — Bare energy-harvesting charger ICs (custom electronics only)
- **BQ25570** nano-power harvester — harvests from as low as **100 mV**, perfect for tiny panels. Buy the breakout (CJMCU-2557 / PSM-BQ25570, ~$10–15). Best for "postage-stamp panel in weak light."

## Classic cheap build (prototype)
- **TP4056 module** (with protection) — but note ~1–2 mA quiescent current (incl. charge LED) can rival the whole sleep budget.
- Requires **≥5 V input**, no MPPT — must use a 5/6 V panel, loses efficiency in low light.

## Concrete recommendation

**Simplest self-sustainable path:**
> **DFRobot Solar Power Manager 5V** (~$15) + **6 V / 2 W solar panel** (~$8) + **18650 cell** → panel→manager, battery→manager, **5V out → SuperMini 5V pin**.

3 parts, all off-the-shelf, no soldering beyond a few wires. MPPT handles weak light, board handles protection, 2 W panel gives huge headroom for a low-duty node.

**If deep-sleep efficiency matters** (run in shade / tiny panel): use the **BQ25570 breakout**, feed the **3V3 pin** directly from the battery (bypass LDO), and remove the POW LED.

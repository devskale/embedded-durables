# Reference — SD05CRMA MPPT Solar Charge Controller

**The AliExpress product you linked** (`1005005984067122`) is the **SD05CRMA MPPT solar charge controller** — a small module for MPPT solar charging of a 3.7 V Li-ion / 18650 cell.

## What it is
A compact **MPPT solar charge controller module** for charging a single Li-ion / LiPo cell (18650) from a solar panel. It's the **cheap, proper alternative to the naive TP4056** because it does real MPPT.

## Key specs
- **Solar input:** DC **4.4–6 V** (from a solar panel)
- **Output:** **4.2 V** (single-cell Li-ion charge voltage), ~**1 A** max charge current
- **MPPT** built in — matches the panel to the load, avoiding the current-sag problem
- For **3.7 V Li-ion / LiPo / 18650** cells
- Thermal protection

## Why it's better than a bare TP4056
- **MPPT** → no current-sag collapse (the problem in `case-study-vineyard.md`).
- **Proper termination** → avoids the "charging never stops" issue (RNT comments).
- **Cheap** (a few dollars from AliExpress) vs. the ~$68 ST reference board.

## How it fits your build
- **Panel:** a **5 V or 6 V panel** (1–2 W) → **SD05CRMA** → **18650 cell** → **low-quiescent 3.3 V regulator** → **ESP32 3V3** (or 5 V output → SuperMini 5V pin).
- This is the **budget "do it right" path**: MPPT solar charging at TP4056-level cost.

## Sources
- https://www.485io.com/solar-charger-modules-c-1_27/sd05crma-1a-42v-37v-liion-lipo-lithium-battery-multifunction-charger-mppt-solar-controller-module-for-solar-panel-mobile-power-usb-p-948.html
- https://www.okystar.com/product-item/mppt-solar-charge-controller-18650-lipo-li-ion-lithium-battery-charger-module-sd05crma-okyn220910-5/
- https://www.hestore.eu/en/prod_10048530.html (EU source)
- https://www.bastelgarage.ch/mppt-sd05crma-solar-charge-controller-for-li-ion-lipo-batteries
- Datasheet PDF: https://ae01.alicdn.com/kf/S738c153701ee4d41bcff5d72c3a3dfb67.pdf

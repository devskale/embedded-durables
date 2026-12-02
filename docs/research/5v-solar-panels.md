# 5V Solar Panels — Buy Options

Right-sized panels for a solar-powered ESP32 node. For a **low-duty node** (mostly asleep), even a tiny 1 W panel is far more than enough — see `power-budget.md`.

## What size do you actually need?
- A low-duty ESP32 node needs ~0.04 Wh/day → **1 W panel is ~27× overkill**, **2 W is ~54×**.
- So **0.5–2 W is plenty**. Don't overthink it — a 1 W or 2 W 5 V panel is the sweet spot.
- **5 V** panels pair directly with a TP4056 (needs 4.5–5.5 V) or the **SD05CRMA MPPT** (input 4.4–6 V).

## Recommended 5V panels

| Panel | Specs | Source | Notes |
|-------|-------|--------|-------|
| **1 W / 5 V / 200 mA** | 130×60 mm, epoxy | AliExpress / Amazon / Walmart | cheapest, plenty for a low-duty node |
| **2 W / 5 V** polysilicon | waterproof resin | AliExpress / Amazon (Treedix) | good headroom, still small |
| **2 W / 5 V USB** | USB output | AliExpress / Walmart | plug-and-play, but adds a USB step — prefer bare wires for efficiency |
| **6 V / 5 W** (BerryBase) | DC barrel plug | BerryBase | right-size for the Waveshare Solar Power Manager D |

## Key point on voltage
- **5 V** panels → TP4056 (4.5–5.5 V) or SD05CRMA MPPT (4.4–6 V).
- **6 V** panels → also fine for TP4056 / SD05CRMA, and needed for some solar power managers.
- **18 V** panels (like the BerryBase one earlier) → only for the 6–24 V solar power managers; overkill for a small node.

## The AliExpress item you linked (SD05CRMA MPPT controller)
The product at `1005005984067122` is an **SD05CRMA MPPT solar charge controller** — a small module that does MPPT solar charging for a 3.7 V Li-ion/18650 cell. This is a **good, cheap alternative to the naive TP4056** because it does MPPT (avoids the current-sag problem). Details in `reference-sd05crma-mppt.md`.

## Where to buy
- **AliExpress** — cheapest, but CAPTCHA-blocks scraping; search "5V solar panel 1W 2W".
- **Amazon / Walmart** — fast, easy returns (Treedix 2W, 1W 5-pack).
- **BerryBase (AT/DE)** — local EU stock, 6V/5W panel with barrel plug.
- **BlueSolaria** — 5V small panels, IoT-focused.

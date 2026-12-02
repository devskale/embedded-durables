# Reference — ST STEVAL-ISV012V1: Solar Battery Charger (Reference Design)

**URL:** https://www.st.com/content/st_com/en/products/evaluation-tools/solution-evaluation-tools/power-supplies-and-converters/steval-isv012v1.html
**What it is:** An ST reference design / evaluation board for a **solar battery charger for single-cell Li-ion/Li-Pol**. This is the "do it right" MPPT solar charger — a proper alternative to the naive TP4056 + small panel.

## The two key chips (this is the valuable part)
The whole design rests on two ST ICs:

### SPV1040 — solar boost converter with embedded MPPT
- **Input voltage 0.3 V – 5.5 V** (works from a single solar cell!)
- **Embedded MPPT** — proprietary "perturb & observe" algorithm
- **Up to 95% efficiency**
- Input reverse-polarity protection, thermal shutdown, overcurrent protection, enable pin
- Self-protects: stops PWM switching if current >2 A or temp >155 °C

### L6924D — fully integrated single-cell Li-ion charger
- **Quasi-pulse charging mode** — designed specifically for current-limited sources like solar panels (the key feature!)
- 1% battery voltage regulation, up to 1 A charge current (7% accuracy)
- Selectable 4.1 V / 4.2 V output
- NTC/PTC thermistor interface for battery temperature monitoring
- Battery presence detection, status outputs to drive LEDs or host processor
- Programmable charge current, fast charge, pre-charge, termination current, timer

## Why this matters for our project
This is the **reference-grade solution** to the exact problem we've been circling (see `case-study-vineyard.md` and `reference-rnt-solar.md`):

- The **SPV1040's MPPT** solves the **current-sag** problem — it matches the panel to the load, so a small panel doesn't collapse under load.
- The **L6924D's quasi-pulse mode** is **built for solar** — it maximizes charge rate from a current-limited panel, and properly terminates charging (fixing the "charging never stops" issue from the RNT comments).
- The **NTC thermistor interface** addresses the **charge temperature** concern (don't charge Li-ion above ~40 °C).

So instead of TP4056 + LDO (which fights the panel), you use **SPV1040 (MPPT) + L6924D (solar charger)** — the reference-grade path.

## Availability / cost
- **Price:** ~$68 (budgetary) for the STEVAL-ISV012V1 board.
- **Buy:** ST eStore, or distributors (Mouser, DigiKey, Newark, Anglia).
- **Free resources:** datasheet (DB1299), **application note AN4050** (full design guide), schematics, **Gerber files**, and **BOM** all downloadable from the page — you can build your own.

## How to use this
- **Buy the board** (~$68) to prototype a proper solar charger for your ESP32 node.
- **Or copy the design** — the Gerber files, schematics, and BOM are free. For a DIY solar node, this is a much better foundation than a bare TP4056.
- **Pair with** a low-quiescent 3.3 V regulator (or the buck-boost on a PowerFeather) to feed the ESP32, since this charger outputs battery voltage (~4.2 V), not a regulated 3.3 V.

## Related
- **AN4050 application note** — https://www.st.com/resource/en/application_note/an4050-stevalisv012v1-lithiumion-solar-battery-charger-stmicroelectronics.pdf

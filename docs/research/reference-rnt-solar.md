# Reference — Random Nerd Tutorials: Power ESP32 with Solar + Battery

**URL:** https://randomnerdtutorials.com/power-esp32-esp8266-solar-panels-battery-level-monitoring/

The canonical, most-cited tutorial for powering an ESP32 (or ESP8266) from a solar panel + battery. This is the "classic cheap build" referenced throughout our notes.

## The standard circuit
- **Solar panel** (5–10 V) → **TP4056 charger module** → **18650 Li-ion battery** → **LDO regulator** (e.g. MCP1700-3302E) → **ESP32 3V3**
- TP4056 acts as the BMS (charge + protection).
- A **Schottky diode** between panel and TP4056 prevents reverse current at night.
- **Capacitors** (100 µF) smooth the output.

## Why this is the "naive" reference build
This is exactly the setup that fails on the **current-sag** problem (see `case-study-vineyard.md`): the TP4056 wants ~1 A charging current, but a small solar panel is current-limited and can only supply ~0.2 A → voltage sags → the regulator drops out.

## Key gotchas from the tutorial's comment section (real-world experience)
- **Battery voltage measurement while charging is pointless** — it tracks the ~4.2 V charge voltage, not real state of charge.
- **Check the regulator's INPUT range** — an MP1584 needs 4.75–23 V in, but a 18650 only gives 3.3–4.2 V → it shuts down. Use a regulator that works down to ~3.3 V.
- **The LDO's quiescent current matters** — the MCP1700-3302E (and similar) draw ~1 mA+ continuously, which can rival the whole sleep budget of a low-duty node. Use a low-quiescent regulator instead.
- **Don't power the 3V3 pin from a 4.2 V battery directly** — too high for the ESP32. Use a regulator, or wait for the cell to discharge below ~3.9 V.
- **Disconnect battery before USB programming** — otherwise you risk damaging the board.
- **Solar panel rating ≠ real output** — a "2 W" panel gave ~0.2 W in average sun. Size with a big margin.

## Detailed discussion insights (from the comment thread)

### The "charging never stops" problem (important!)
> "In theory, this should not work because the charger will never end charging. It should end charging when I_change is very low (e.g. 0.01 A). If your ESP needs more than this (and it will use between 0.25 and 0.01 A with my ESP32-C3 Mini), charging never stops."

This is a subtle and real issue: the TP4056 terminates charging when the current drops below a threshold (~1/10 of the set current). If the **load (ESP32) is always drawing current**, the charger **never sees the termination current** and keeps trying to charge indefinitely. The battery is being charged and discharged simultaneously.
- **Fix:** a battery **protection module** between charger and battery (so over-charge can't damage it), or accept the "dirty circuit" trade-off. This is why a proper **solar power manager** (which handles power-path and termination properly) is cleaner.

### Brown-out / boot failure after a flat battery
> "When the sun does eventually return the voltage slowly increases until the ESP32 red power LED flickers ON but the ESP fails to boot. Even when the battery is charged beyond 3.3 V the unit remains comatose until a manual restart via the EN button."

A solar node that runs flat can get stuck. Fixes people used:
- **Disable the brown-out detector** in code:
  `WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);`
- Add a **10 µF capacitor** to smooth the supply.
- Use a **watchdog / auto-reboot** mechanism.

### Regulator voltage collapse under load
> "My battery is outputting more than 3.7 V, and the MCP1700 output is 3.3 V, however when I attach to the 3.3 V ESP32 pin its voltage drops to around 2.8 V and my program is not running."

The LDO drops out under load — the ESP32 needs more current than the LDO can supply at that input voltage. A bigger input cap (10 µF) or a better regulator helps.

### Multiple panels need blocking diodes
> "If you use 2 solar panels you need to add diodes to the panel too. If there is a cloudy day, all your battery power goes to the back panel and the battery goes empty."

With multiple panels in parallel, a shaded one can sink current from the others/battery. Add a **blocking diode per panel**.

### Charge temperature / freezing
> "Don't charge Li-ion above ~40 °C. In full sun when ambient is 30 °C that's going to be impossible. Also don't charge below freezing."

Lithium cells shouldn't be charged when hot (full sun) or cold (freezing). For an outdoor solar node this is a real constraint — keep the battery in the shade, away from the hot panel.

### Powering peripherals in sleep
> "You'll need to switch on power to peripheral devices for them to operate, then turn off before sleeping. Even a DHT22 pulls 1–1.5 mA, it will need to be turned off for battery operation."

Use a **GPIO-controlled MOSFET** (or the load switches on a PowerFeather) to cut power to sensors between reads.

## Our verdict on this build
- **Good for:** learning the fundamentals, a quick prototype, or a node that's mostly asleep.
- **Not ideal for:** a truly self-sustainable, always-available node. The TP4056 + small panel current mismatch and the LDO quiescent drain both fight you.
- **Better:** use a **solar power manager with MPPT** (DFRobot 5V / Waveshare D) instead of a bare TP4056 + LDO. See `ready-made-solutions.md` and `solar-batt-solutions.md`.

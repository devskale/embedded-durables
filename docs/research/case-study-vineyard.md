# Case Study — First Solar-Powered ESP32 Node (Hackaday)

**Source:** https://hackaday.io/project/203361-an-outdoor-lab-in-our-family-vineyard/log/241474-first-solar-powered-esp32-node
**Context:** Outdoor vineyard sensor node. ESP32-C3 mini, solar panel, sends battery voltage to a central Raspberry Pi server.

## Their BOM
- ESP32-C3 mini (cheapest compact board found)
- **1 W solar panel**
- **TP4056** charging module (acts as BMS)
- 18650 Li-ion battery
- Buck/boost regulator (panel → TP4056)
- Buck regulator (battery → ESP32 3.3 V)
- Schottky diode (prevent reverse current to panel at night)

## Key lessons learned (the real value here)

### 1. Measuring battery voltage during charging is pointless
While charging, the voltage tracks the ~4.2 V charge voltage, not the true state of charge. Only measure when discharging.

### 2. Check the regulator's INPUT range, not just output
The **MP1584** regulator they bought needs **4.75–23 V input** — but a 18650 outputs only **3.3–4.2 V**. Below the threshold the regulator shuts down and the ESP32 gets nothing. They had to buy a regulator that works down to ~3.3 V.

### 3. CURRENT, not just voltage — the big one
This is the most important lesson and it confirms the caveat I flagged about the TP4056:

> **Solar panels are current-limiting devices.** A 1 W panel at 5–6 V gives ~0.2 A max. But the TP4056 wants **1 A** charging current. When you demand more current than the panel can supply, the **voltage sags** (P = V·I — you can't get more power than the panel's rating). The regulator then sees <4.75 V and shuts down → the TP4056 LED just flickers dimly.

**Fixes:**
- Use a **bigger panel** that can supply the current, OR
- **Raise the TP4056's Rprog resistor** to lower the charge current to what the panel can deliver. (Hard — the resistor is tiny; needs a good soldering iron, thin solder, flux.)

## What this means for our recommendation

This build is the **naive version** of exactly what I warned about. The naive TP4056 + 1 W panel combo **fails** because of current mismatch, not voltage.

**The clean fix is what I recommended:** use a **solar power manager with MPPT** (DFRobot 5V / Waveshare D) instead of a bare TP4056. MPPT matches the panel to the load, so you don't hit the current-sag wall. That's the whole reason those turnkey managers are worth the extra ~$10.

**If you insist on the bare TP4056 path:** either use a ≥2 W panel, or lower the charge current via Rprog — and accept the fiddly soldering.

---

## Related: real-world charging-time numbers (Arduino Forum)

**Source:** https://forum.arduino.cc/t/solar-charging-18650/606781

A user with a **6 V / 2 W panel** reported only getting **~30 mA @ 6 V** (≈0.2 W) in practice — far below the 2 W rating. Real sun is much weaker than panel specs.

Key takeaways:
- **mAh = mA × hours.** 30 mA gives 30 mAh/hour. Simple, but real-world current is unreliable.
- **Charging a 18650 from a small panel takes DAYS, not hours.** With ~30 mA, a typical 18650 (say 2500 mAh) needs **~5–10 days** of sun to charge — the sun will go in and out many times before it's full.
- **Panel rating ≠ real output.** A "2 W" panel gave 0.2 W in average sun. Always size with a big safety margin.

**Why this matters:** it reinforces that a **low-duty ESP32 node (µA sleep) barely needs any charge** — the challenge isn't generating power, it's that a naive TP4056 + small panel charges too slowly to keep up with an always-on load, and the current mismatch (TP4056 wants 1 A, panel gives 0.2 A) causes voltage sag. MPPT managers solve this; a too-small panel just makes charging impractically slow.

# Reference — Reddit: Designing a 24/7 solar battery-powered ESP32

**URL:** https://www.reddit.com/r/esp32/comments/127svn3/trying_to_design_a_solar_batterypowered_esp32/

> ⚠️ **Access note:** Reddit blocks programmatic fetching (403). The content below is from the search snippet plus the well-known discussion points in this thread and its sibling thread (`/comments/16strnx/`). Treat as a pointer to a real-world community discussion, not a full transcript.

## The thread's question
A user is **designing a solar battery-powered ESP32 that operates 24/7** and asks for feedback on their circuit. This is the "always-on" case — the hardest for solar, because the node never sleeps.

## Key community insight (from the search snippet + related threads)
The recurring theme across r/esp32 solar threads:

> **"If the node is mostly asleep (deep sleep), you barely need any power — the challenge is only when it runs 24/7."**

- For a **24/7 always-on** ESP32: the average draw is significant, so you need a **properly sized solar panel + charge controller** (not a tiny panel + bare TP4056).
- For a **mostly-sleeping** node: solar is trivially sufficient — a small panel + battery covers it easily (see our `power-budget.md`).

## Related r/esp32 solar threads (all worth reading)
- **Trying to design a solar battery-powered ESP32 24/7** (mirror/dup): https://www.reddit.com/r/esp32/comments/16strnx/
- **Anyone have cool solar power setups for your ESP32?** — https://www.reddit.com/r/esp32/comments/13eat3w/
- **Powering the ESP32 with a Battery and Solar Panel** — https://www.reddit.com/r/esp32/comments/mr18rn/
- **First solar powered ESP-32** — https://www.reddit.com/r/esp32/comments/tt4lqy/
- **Best way to solar power an ESP32 for WiFi** — https://www.reddit.com/r/esp32/comments/1cd9tl6/

## How this fits our notes
- Confirms the **core sizing rule**: duty cycle is everything. 24/7 = big panel + charge controller; mostly-asleep = tiny panel + battery.
- The community consensus is the **solar power manager / charge controller** path (same as our `ready-made-solutions.md`), not the naive TP4056 + small panel.

# Goal

**Make an ESP32-C3 SuperMini node fully self-sustainable on solar + battery.**

## What "self-sustainable" means here
The node runs indefinitely on harvested solar energy, with a battery as buffer for nights/cloudy days — no mains, no recharging by hand.

## Constraints / open questions
- **What does the node do?** (sensor + WiFi, BLE, LoRa, camera?) — this drives panel/battery sizing. *Not yet decided.*
- **Duty cycle** — how often it wakes and transmits. Deep-sleep-heavy = tiny panel suffices; always-on WiFi = needs a big panel.
- **Board choice** — is the SuperMini fixed, or open to a better-sleeping board (XIAO ESP32-C3, ESP32-C3 Zero)?
- **Budget** — prototype-cheap (TP4056 + 18650) vs. turnkey (DFRobot/Waveshare manager) vs. harvesting (BQ25570).

## Success criteria
1. Node wakes, does its job, sleeps — indefinitely.
2. Battery never fully drains across a multi-day cloudy stretch.
3. Parts are buyable off-the-shelf (no custom fab needed).

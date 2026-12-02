# Firmware — ESP32-C3 SuperMini

| Pfad | Inhalt |
|------|--------|
| `app/` | MicroPython-Anwendung (CSI-Presence-Dash, Config, Boot) |
| `scripts/` | Host-Seite: collector, traffic, solar_estimator (ertrag()-Port-Vorarbeit) |
| `bin/` | Referenz-Images (MicroPython v1.29.0 GENERIC_C3) |

## Regeln

- Power-Budget ist heilig: jede Zeile Firmware wird auf mA·s geprüft
  (`docs/research/power-budget.md` ist die Referenz).
- Deep-Sleep-Pfad enthält kein WiFi/BLE — Aufwachlogik zuerst, Connect danach.
- Flash: `esptool --port /dev/ttyACM0 write-flash 0x0 <image>` (Factory-Image)

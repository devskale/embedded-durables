# Application — Deployments & Use-Cases

## Deployments

| Ziel | Was | Wie |
|------|-----|-----|
| **pi5** | energie-api (FastAPI, Port 8008, LAN-only) | `sw/pv/deploy-pi5.sh` (`code\|daten\|systemd\|status`) |
| ESP32-C3 Node | Firmware (MicroPython) | siehe `fw/` |

## Use-Cases

| # | Use-Case | Board | Sensoren | Status |
|---|----------|-------|----------|--------|
| 1 | **Innenraum** (Zimmervermietung: Präsenz + Temp) | solar-charger-mini (Indoor) | mmWave/PIR + Temp | Design: `docs/research/wunschmodul-liste.md` |
| 2 | **Aussenpool** (pH + Wassertemperatur, 1 Saison) | solar-charger-1s (Outdoor) | pH + Temp | Design: `docs/research/pool-sensor-bom.md` |
| 3 | **E-Paper-Thermometer** (Solar, 8 cm²) | solar-8cm2-indoor | Temp | Design: `docs/research/solar-epaper-temp.md` |

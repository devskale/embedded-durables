# Sources

## Power consumption
- **Espressif — Current Consumption Measurement of Modules (ESP32-C3)** — https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-guides/current-consumption-measurement-modules.html
  (8.14 µA deep sleep, 23.88 mA active)
- **mischianti — ESP32-C3 Super Mini pinout, datasheet & specs** — https://mischianti.org/esp32-c3-super-mini-high-resolution-pinout-datasheet-and-specs/
  (~43 µA deep sleep with LED removed; 3.3 V regulator to 500 mA; 22.5×18 mm)
- **JLCPCB — ESP32 Power Consumption Explained** — https://jlcpcb.com/blog/esp32-power-consumption-explained
  (~240 mA WiFi TX, 0.8 mA light sleep, 10 µA deep sleep)
- **Random Nerd Tutorials — ESP32 Sleep Modes** — https://lastminuteengineers.com/esp32-sleep-modes-power-consumption/

## Solar + battery solutions
- **Random Nerd Tutorials — Power ESP32/ESP8266 with Solar Panels & Battery** — https://randomnerdtutorials.com/power-esp32-esp8266-solar-panels-battery-level-monitoring/
  (classic TP4056 + 18650 build; also source of the "LDO quiescent current" gotcha in comments)
- **DFRobot Solar Power Manager 5V** — https://www.dfrobot.com/product-1712.html
- **Waveshare Solar Power Manager (D)** — https://www.waveshare.com/solar-power-manager.htm
- **Waveshare Solar Power Manager (C)** (3× 18650) — https://www.waveshare.com/solar-power-manager-c.htm (Live-Check 2026-10-21: backorder)
- **Adafruit bq25185 Solar Charger + 5V Boost (#6106)** — https://www.adafruit.com/product/6106 (in stock)
- **Adafruit Snap-On Enclosure bq25185 (#6126)** — https://www.adafruit.com/product/6126 (in stock, $2.95)
- **Geizhals** — https://geizhals.at (Cloudflare-managed-Challenge; via Browser bedienbar) — Preisvergleich, fand die BerryBase-Lagerstand-Alternative
- **BerryBase: Waveshare Solar Power Manager C** — https://www.berrybase.at/waveshare-solar-power-manager-c-5v-3a-mppt-usb-c-fuer-6v-24v-solarpanels-3x-18650-batteriehalter (€18,90, lagernd)
- **BerryBase: Solar Panel 6V/5W** — https://www.berrybase.at/solar-panel-6v-5w-mit-3-5x1-35mm-hohlstecker (€12,90, lagernd)
- Live-Shop-Check 2026-10-21 (Waveshare/Adafruit/Alibaba/Geizhals/BerryBase, Preise + Lagerstand) — `shop-check-2026-10-21.md`
- **Adafruit Universal USB/DC/Solar Li-Ion charger (#4755)** — https://www.adafruit.com/product/4755
- **ESP32-S3 PowerFeather V2** — https://www.powerfeather.dev/
- **BQ25570 energy harvester** — https://abra-electronics.com/voltage-regulator-modules/dc-dc-step-up-converters/psm-bq25570.html
- **zbotic — Solar Power for ESP32: MPPT and Battery Charging Circuit** — https://zbotic.in/solar-power-for-esp32-mppt-and-battery-charging-circuit/

## Hardware / Boards
- **Heltec Automation** — https://heltec.org/ — ESP32- und LoRa-Boards (WiFi LoRa 32, CubeCell, LoRaWAN-Gateways)
  - **MeshSolar** (Solar + BMS + LoRa, 18–24 V MPPT, 1–4 Zellen) — https://heltec.org/project/meshsolar/ — Details: `reference-heltec-solar.md`
  - **WiFi LoRa 32 V4** (dedizierter Solar-Port 4.7–6 V, < 20 µA) — https://heltec.org/project/wifi-lora-32-v4/
  - **WiFi LoRa 32 V3** (kein Solar-Port, nur Li-Ion) — https://heltec.org/project/wifi-lora-32-v3/
  - **CubeCell ASR650x** (3.5 µA Deep-Sleep, 5.5–7 V Solar direkt) — https://docs.heltec.org/en/node/asr650x/
  - **Solar Kit for Dev-Board** (5 W/6 V, 1–4× 18650, Gehäuse) — https://heltec.org/project/solar-kit-for-dev-board-waterproof-enclosure-for-outdoor-meshtastic-meshcore/
- **OSHWLab Explore** — https://oshwlab.com/explore — Open-Source-Hardware-Plattform von EasyEDA/JLCPCB:
  Community-Schaltpläne + PCB-Layouts (ESP32-Nodes, Solar-Lader, Sensoren) zum Klonen/Bestellen;
  Referenz-Schaltungen statt eigenem Layout-Start

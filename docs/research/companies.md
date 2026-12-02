# Interesting Electronics Component Companies

Curated list of suppliers / makers worth knowing for this project (and general embedded builds).

> _In progress — more will follow._

## Alibaba
- **Site:** https://www.alibaba.com
- **What they're known for:** Global B2B wholesale marketplace connecting buyers directly with Chinese manufacturers. The place to buy components, panels, and modules in bulk at very low prices.
- **Relevant to this project:**
  - Solar panels, 18650/LiPo cells, TP4056/CN3791/BQ25570 charger modules — often 5–10× cheaper than resellers.
  - Direct-from-factory boards and modules; great for sourcing multiple units.
- **Why interesting:** Cheapest source for the bill of materials. Caveat: variable quality, long shipping, minimum order quantities, and no hand-holding on specs — you need to know exactly what you're buying.

## AliExpress
- **Site:** https://www.aliexpress.com
- **What they're known for:** Alibaba Group's **consumer (B2C) marketplace** — the retail sibling of Alibaba. Buy single items without bulk/MOQ. Huge catalog of the same cheap Chinese electronics, panels, and modules.
- **Relevant to this project:**
  - **SD05CRMA MPPT solar charge controller** (~few $) — the cheap MPPT alternative to a bare TP4056 (see `reference-sd05crma-mppt.md`).
  - **5V / 1–2 W solar panels** — the right-size panel for a low-duty node (see `5v-solar-panels.md`).
  - 18650 cells, TP4056/CN3791 modules, ESP32 boards — all cheap.
- **Why interesting:** Buy one-off at near-wholesale price — ideal for a single prototype node. Caveats: **blocks scraping/CAPTCHA** (can't easily read product pages programmatically), variable quality, slow shipping from China, and specs are often poorly documented.
- **Note:** For a single prototype, the SD05CRMA + a 5V panel + 18650 from AliExpress is the cheapest "do it right" MPPT build.

## Eletechsup
- **Site:** https://eletechsup.com
- **What they're known for:** Chinese factory store (Shopify, "ready stock, 6-10 days worldwide"). Primarily a **Schumann resonance generator** shop, but also carries a category of **ESP32 boards** and **power supply / battery / charger / converter modules**.
- **Relevant to this project:**
  - **Power supply & converter board** category — includes **18650 battery packs (2-6S, Type-C)**, **battery charger modules** (NiCd/NiMH 4.8-7.2V, 9V/12V), **BMS/CC-CV boards**, and DC-DC boost/buck converters.
  - **ESP32 board** category — a range of ESP32 dev boards.
- **Why interesting:** Direct-from-factory pricing, and the power/converter category has useful battery charger + DC-DC parts. Good if you want to source charger + converter + ESP32 from one shop.
- **Caveats:** Not solar-specific — mostly generic battery chargers and Schumann generators. For a *solar* node, the SD05CRMA MPPT (AliExpress) or a solar power manager (BerryBase/Waveshare) is still the better fit. Slow-ish shipping from China.

## Waveshare
- **Site:** https://www.waveshare.com
- **What they're known for:** Chinese electronics manufacturer of a very wide range of dev boards, displays, sensors, and power modules. Consistent quality, good documentation, and lots of ESP32-family hardware.
- **Relevant to this project:**
  - **Solar Power Manager (D)** — 6–24 V panel input, MPPT, 5 V/3 A + 3.3 V output, Type-C input, multi-protection.
  - **Solar Power Manager (C)** — **3× 18650**-Halter + Solar-Eingang + Multi-Protection, $18.63–19.99 — *Stand 2026-10-21: backorder im Waveshare-Shop* (Live-Check: `shop-check-2026-10-21.md`).
    **ABER: bei BerryBase (AT) lagernd — €18,90** (Geizhals-Finding 2026-10-21).
  - Solar-Panels 5.5 V/6 W (Glas), 6 V/5 W, 18 V/10 W separat.
  - ESP32-C3 / ESP32-S3 dev boards (incl. the ESP32-C3 Zero, a better-sleeping alternative to the SuperMini).
- **Why interesting:** Great price/performance ratio, broad ESP32 ecosystem, and well-documented power modules that pair naturally with their own boards.

## BerryBase
- **Site:** https://www.berrybase.at (AT) / https://www.berrybase.de (DE)
- **What they're known for:** Austrian/German electronics retailer (Berlin HQ). Fast EU shipping, good local stock of Waveshare, DFRobot, LILYGO, Seeed, and many maker modules. Practical alternative to ordering from China.
- **Relevant to this project:**
  - **Waveshare Solar Power Manager C / D** (6–24 V panels, MPPT, 5 V/3 A, USB-C, 18650 holders) — the turnkey solar manager for the SuperMini.
    **Geizhals-Live-Check 2026-10-21: BerryBase ist DER Lieferant dafür in AT** — Manager C €18,90, Manager D €14,80, 6V/5W-Panel €12,90, alles lagernd, €5,95 Versand (Gratis ab €150), Lieferung nur innerhalb Österreichs (→ `shop-check-2026-10-21.md`).
  - **6 V / 5 W solar panel** (with DC barrel plug) — the right-size panel for a small node (better than the 18 V panel below).
  - **18650 cells** (Panasonic NCR18650GA, Sony VTC6, Molicel) and holders.
  - **Elecrow PowerFeather solar panel** (12 V, 10 W) and **Seeed SenseCAP Solar Node** — ready-made solar nodes.
- **Why interesting:** Local EU stock + fast shipping means you can get the whole BOM (manager + panel + 18650) in one order from one shop.

### BerryBase: Waveshare 18 V / 10 W polysilicon panel — ⚠️ oversize for a low-duty node
- https://www.berrybase.at/waveshare-polysilizium-solarpanel-18v-10w-36-zellen-340x232x17-mm-20-umwandlungseffizienz-ip67
- **Specs:** 18 V nominal (17.6 V operating / 21.6 V open-circuit), **10 Wp**, 0.57 A operating, 36 cells, 340×232×17 mm, >20% efficiency, IP67, ~€11.50.
- **Not the right pick for a small ESP32 node.** It's a big 18 V panel meant for the 6–24 V solar power managers. 10 W is ~200× the daily need of a low-duty node — huge overkill and physically large.
- **Better BerryBase pick for this project:** the **6 V / 5 W panel** (with DC barrel plug) + **Waveshare Solar Power Manager D** + one 18650. That's the right-sized, in-stock, single-order combo.

## Seeed Studio
- **Site:** https://www.seeedstudio.com
- **What they're known for:** Chinese IoT hardware company. Massive catalog of dev boards, sensors, and the **XIAO** ultra-small series, **Grove** plug-and-play ecosystem, and **SenseCAP** industrial/outdoor IoT (incl. solar nodes). Also a PCBA/fusion service.
- **Relevant to this project:**
  - **XIAO ESP32-C3** — the better-sleeping alternative to the SuperMini (low-quiescent buck, ~2–5 µA deep sleep).
  - **SenseCAP Solar Node P1 / P1-Pro** — ready-made solar-powered LoRa nodes (5 W solar, battery, IP67) for Meshtastic/outdoor.
  - **Wio Tracker** series — ESP32-based tracker boards with battery support.
  - **Grove** sensors — plug-and-play, easy to add to a node.
- **Why interesting:** XIAO is a genuinely better low-power board than the SuperMini for deep-sleep duty; SenseCAP is a turnkey solar node. Two things you actually want for this project.
- **Note:** ships from China (or DE/US warehouse); BerryBase carries some Seeed (SenseCAP) locally.

## DFRobot
- **Site:** https://www.dfrobot.com
- **What they're known for:** Chinese open-source-hardware maker (Shanghai), Adafruit/Seeed's peer. Huge catalog of dev boards, sensors, and the **Gravity** plug-and-play ecosystem (3-pin analog/I²C/UART connectors, no soldering), plus **Fermion** sensors and the **DFRobot Solar Power Manager** line. Excellent documentation and tutorials.
- **Relevant to this project:**
  - **Solar Power Manager 5V (DFR0559)** — MPPT (fixed 5 V), 5 V/1 A out, 900 mA charge, battery protection, 1S Li-ion, **$7,90** (lagernd; EU-Versand prüfen) — the turnkey solar manager, see `solar-charger-lookup-2026-11-06.md` / `bauteile-lib/`.
  - **Gravity Analog pH Sensor (SEN0161-V2)** — analog pH for the pool sensor BOM (`pool-sensor-bom.md`), 2-point calibration needed.
  - **Fermion C4001 / C4002** — 24 GHz mmWave human-presence sensors (C4002: 10×10 m, micro-motion/breathing, **ESPHome/HA-native**; C4001: UART long-range 25 m) — see `esp32-praesenz-survey.md`.
  - **C1001 (60 GHz)** — fall + sleep + breathing + heart-rate; **SEN0395** — classic 9 m radar; **SEN0609** — presence for garage/25 m.
  - **Photonic Thin-Film (product-2858)** — 3.8 V, 147 mm², **0.418 W @500 Lux** (418 µW @50 Lux), flexible 0.2 mm — the **indoor-harvesting** pick (`mini-solar-cells-2026-11-06.md`).
- **Why interesting:** The Gravity/Fermion ecosystems make sensor+node prototyping fast and are the non-AliExpress route to the DFRobot parts (solar manager, mmWave, pH). Good docs; ships from China (EU-Reseller: BerryBase, RobotShop).

## M5Stack
- **Site:** https://m5stack.com (Shop: https://shop.m5stack.com, EU: Eckstein Shop DE)
- **What they're known for:** Chinese IoT-hardware maker built around the **M5Stack modular ecosystem** — stackable ESP32-based Core units (Core2, CoreS3) with snap-together **Unit modules** (Grove-style 4-pin), LCD, battery. Strong ESPHome/UIFlow/Home-Assistant community.
- **Relevant to this project (Live-Check 2026-10-27):**
  - **PIR Motion Sensor Unit (AS312)** — **$5,50** — Plug-and-Play-Bewegungsmelder, ohne Verkabelung (SKU U004).
  - **ENV III Unit** (SHT30 + QMP6988: Temp/Luftfeuchte/Luftdruck) — **$5,95**.
  - **ENV Pro Unit** (BME688: Temp/Feuchte/Druck/Gas) — **$19,95**.
  - **CO2L Unit** (SCD41: CO₂ + Temp + Feuchte, single-shot low-power-Modus!) — **$45,90** — direkter CO₂-Präsenz-Proxy aus der Survey (Methode 6).
  - **Time-of-Flight Unit (VL53L0X)** — Distanz-Präsenz-Proxy, Preis ~$5.
  - **Core2/CoreS3/M5StickC Plus2** — ESP32-Core mit Akku + Display als Node-Basis (Achtung: Idle-Strom höher als XIAO/SuperMini — vor Batterie-Auslegung Deep-Sleep-Specs prüfen).
- **Warum interessant:** Schnellster „Node aus Katalogteilen“-Weg — kein Löten, steckbar, dokumentiert. Teurer als Rohmodule, aber solide Qualität + HA/ESPHome-freundlich.
- **Lücken im Katalog:** KEIN mmWave-Präsenz-Unit (Stand 2026-10-27) — dafür Seeed/DFRobot/AliExpress nutzen. Kein SuperMini-ähnliches Billig-Board.
- **Note:** ships from China (EU-Reseller: Eckstein, RobotShop); Core-Units ziehen mehr Idle-Strom als ein nacktes Board — Deep-Sleep-Specs prüfen, bevor die Batterie gerechnet wird.

## Shelly (Allterco)
- **Site:** https://www.shelly.com (EU/DE, auch AT-Händler)
- **What they're known for:** Bulgarian smart-home maker (Allterco): WiFi/BLE/Zigbee Relais, Messsteckdosen, Sensoren. **Lokale APIs, offene Integration, Home-Assistant-first** — der de-facto-DIY-Smart-Home-Standard.
- **Relevant to this project:**
  - **BLU TRV** (ab ~€35,70) — Heizkörper-Thermostatventil, externer Sensor via BLU H&T, ±0,1 °C.
  - **H&T Gen3** (~€25–30) — WiFi Temp/Feuchte, **>1 Jahr Batterie**.
  - **BLU Door/Window, BLU Motion** (PIR!), BLU Gateway Gen3 — BLE BTHome, CR-Batterien, Jahre.
  - **BLU TRV Starter Kit** (TRV + Door/Window + Gateway, ~€90) — fertig Raum-Thermostat + Tür-Präsenz.
- **Why interesting:** Die offene Alternative zu Meross/eufy — beinahe-DIY mit Garantie und App. Akku-Bilanz erfüllt unser 1-Jahr-Ziel.

## Meross
- **Site:** https://www.meross.com
- **What they're known for:** Chinese smart-home brand (Steckdosen, Lampen, TRVs, Sensoren), stark im **Apple-HomeKit**-Umfeld; sonst eher Cloud-first.
- **Relevant to this project:** MTS100H/MTS150 Smart-Heizkörper-Thermostate (~€35–45), MS100/MS130 Temp-Sensoren, Motion nur in Kits.
- **Why interesting:** TRV-Alternative für HomeKit-Haushalte; für lokale/HA-first-Bauten ist Shelly die bessere Wahl.

## eufy (Anker)
- **Site:** https://www.eufy.com — **Smart-Home-/Security-Marke von Anker**
- **What they're known for:** Kameras, Video-Türklingeln, Alarmanlagen, Robotersauger. Motion/Door-Sensoren (PIR, ~2 J Batterie) **nur mit zwingender eufy HomeBase** (proprietärer Hub).
- **Relevant to this project:** ❌ **kein Thermostat/Heizungs-Produkt**, keine Standalone-Temp-Sensoren, Hub-Zwang + Cloud-Zentrik.
- **Why interesting:** Für „Raumthermostat + Präsenz“ nicht passend — nur falls ohnehin ein eufy-Security-System existiert.

## Tuya
- **Site:** https://www.tuya.com (Plattform) — Tuya-Geräte laufen unter hunderten White-Labels (Zemismart, Moes, Lonsonho, …)
- **What they're known for:** Kein klassischer Hersteller, sondern eine **IoT-Plattform** (Chips + Firmware + Cloud), auf der OEMs billigste Smart-Home-Geräte bauen. Größtes Billig-Katalog aller Smart-Home-Ökosysteme.
- **Relevant to this project:**
  - **Zigbee mmWave Presence Sensor** (24G, Abstand/Lux-Output, Zone) — **~€18–25** (Amazon.de/EU) — der **billigste fertig-mmWave-Präsenzsensor** überhaupt; volle Funktionen via **Zigbee2MQTT** in HA.
  - Tuya 5-in-1-Varianten (Präsenz + Licht + Temp + Feuchte) und PIR/Temp/TRV in Massen.
- **Why interesting:** Niedrigste Einstiegs-Preise für fertige mmWave-Sensoren; Zigbee2MQTT-Roadmap macht sie HA-tauglich.
- **⚠️ Ehrliche Caveats (2026-Live-Check):**
  - **Cloud-first-Plattform**: WiFi-Geräte wollen Tuya-Cloud; lokal nur via Community-Integrations **localtuya**/**tuya-local** (HA-Custom, funktioniert, aber Zitterspiel je nach Firmware).
  - **Qualitäts-Lotterie**: gleiche Produkt-ID, anderer OEM-Innenleben; Firmware-Updates können Features kaputtmachen.
  - **Bekanntes Problem**: Tuya-Human-Presence-Sensoren können das Zigbee-Netz spürbar verlangsamen (Reddit-Meldungen mit 3+ Sensoren; chatter im Mesh).
  - Die meisten Tuya-mmWave sind **USB/mains-powered** (mmWave braucht Strom) — für unser Superlowpower-Batterie-Ziel nicht geeignet.
- **Verdict für uns:** Als billigster Fertig-Präsenzsensor (Zigbee2MQTT-Route) interessant, aber Plattform-Risiken (Cloud, Lotterie, Zigbee-Load) machen Shelly/Meross/Aqara die solideren Fertig-Routen; DIY bleibt cheapest + sauberste.

## PCBWay
- **Site:** https://www.pcbway.com
- **Community / Projekt-Base:** https://www.pcbway.com/project/ — Open-Source-Projekt-Marktplatz (Share-Project, Kategorien wie ESP32 / IoT / Power Supply / Home Automation, Source-Files, Contests). Nützlich zum Stöbern nach fertigen Open-Source-Referenzdesigns (z.B. „DIY 1kW Open Source MPPT Solar Charge Controller", „Solar Powered WiFi Weather Station V2.0").
- **What they're known for:** Chinese PCB prototype & fabrication manufacturer. One-stop for PCB fabrication, PCB assembly (PCBA), SMD stencils, CNC machining, and 3D printing. Very cheap, fast prototyping.
- **Relevant to this project:**
  - **PCB fabrication** — if you want to make a clean custom board integrating the solar charger + regulator + ESP32 (e.g. your own version of an SN1-style node) instead of buying a ready-made one.
  - **PCB assembly** — turnkey, they source components too. Great for a small run of a custom solar node board.
  - **CNC / 3D printing** — for a custom waterproof enclosure to hold the panel + 18650 + board.
  - **Community-Projekte** — Open-Source-Referenzdesigns zum Lernen/Adaptieren (Solar-Manager-Nodes, ESP32-Boards).
- **Why interesting:** The path from "prototype on a breadboard" to "clean custom solar node" — cheap PCBs + assembly + enclosure in one place. Good if you outgrow the ready-made modules.
- **Note:** ships from China; longer lead time and shipping than local EU shops. $5/10pcs 2-layer prototype is the entry offer.

## Adafruit Industries
- **Site:** https://www.adafruit.com
- **What they're known for:** US-based open-source hardware company. Huge catalog of breakout boards, sensors, power modules, and educational kits. Excellent documentation, tutorials, and community.
- **Relevant to this project:**
  - **Universal USB/DC/Solar Li-Ion/Polymer charger (#4755)** — solar + battery charging, low quiescent.
  - **bq25185 USB/DC/Solar Charger + 5V Boost (#6106, $8.95)** + **Snap-On Enclosure (#6126, $2.95)** — Single-Cell-Li-Ion-Lader mit Gehäuse, beide in stock (Live-Check 2026-10-21: `shop-check-2026-10-21.md`).
  - Voltaic ETFE-Panels 2W/5W/10W ($20.95–64.95).
  - LiPo batteries, solar panels, and a broad "Power Products" category.
- **Why interesting:** First-class docs and learning resources; most products are open-source (design files released), so they're great reference designs even if you don't buy from them.

## SparkFun Electronics
- **Site:** https://www.sparkfun.com
- **What they're known for:** US-based (Boulder, CO) open-source-hardware retailer, Adafruit's klassischer Gegenpart. Riesiger Katalog an Breakouts, Dev-Boards, Sensoren und Power-Zubehör; bekannt für das **Qwiic-System** (JST-Stecker-I²C, steckbar statt löten) und exzellente Tutorials/Hookup-Guides mit Beispielcode.
- **Relevant to this project:**
  - **SparkFun Pulsed Coherent Radar Sensor — XM125 (Acconeer A121)** — Qwiic-Breakout des 60-GHz-Präzisionsradars (Präsenz-/Atmungs-Ref-Apps, µA-Sleep) — siehe `esp32s/components/components.jsonl` (id `xm125`, Supplier sparkfun).
  - **Qwiic-Ökosystem** — Sensoren/Boards kettenfähig ohne Löten; nützlich für schnelle Breadboard-Prototypen.
  - LiPo-Lader, Power-Boards, ESP32-/LoRa-Boards — Referenzdesigns meist open source.
- **Why interesting:** Qwiic macht Sensor-Prototyping extrem schnell; XM125-Breakout ist der offizielle europäisch-bestellbare Zugang zum Acconeer-Radar.
- **Note:** ships from USA (Zoll + teurer Versand in die EU; EU-Distributoren vorhanden) — für Einzelteile meist BerryBase/Mouser/DigiKey die bessere Route.

## LILYGO
- **Site:** https://lilygo.cc
- **What they're known for:** Chinese manufacturer of ESP32-family dev boards and IoT hardware (T-Beam, T-Display, T-Deck, T-Echo series, etc.). Very popular in the Meshtastic/MeshCore community. Lots of integrated radio + display + battery boards.
- **Relevant to this project:**
  - **T-Solar Kit** — solar charging expansion board with waterproof enclosure + 5.4 W / 6.9 V panel. ⚠️ Only directly compatible with LILYGO boards that have a 2.0 solar interface — NOT the SuperMini.
  - **T-Beam / T-Echo** — LoRa + GPS + battery boards, great for low-power solar nodes.
  - **T-BAT** — solar power supply / charging module.
- **Why interesting:** Strong ESP32 + LoRa + battery ecosystem, good for low-power solar mesh nodes. But the solar kit is board-specific (won't fit a generic ESP32-C3 SuperMini).

## Heypcb
- **Site:** https://heypcb.ai/store
- **What they're known for:** Niche maker of **trading-card-themed ESP32 dev boards** — the board IS a collectible card (Pokémon / Yu-Gi-Oh!-style), with the artwork in copper silkscreen and LEDs shining through the card face. Compact, well-documented, open-source design files.
- **Relevant to this project (Live-Check 2026-11-01):**
  - **Red Eyes Toon Dragon** — ESP32-C6 dev board (Wi-Fi 6, BLE 5, Thread, Zigbee), USB-C, STEMMA QT / Qwiic, 2 addressable RGB LEDs, 600 mA 3.3 V regulator, open source. No battery.
  - **Exodia the Forbidden One** — ESP32-S3 dev board the size of a trading card, **1S LiPo (JST-PH) + charger**, 1 A / 8 µA-idle regulator, 4 RGB LEDs, Qwiic, **microSD**, 12+12 pins. Card-sized.
  - **Charizard** — ESP32-S3 dev board (Pokémon-card size), same feature set as Exodia: 1S LiPo + charger, 8 µA idle, Qwiic, microSD, 4 RGB LEDs.
- **Why interesting:** Gorgeous, art-forward ESP32-S3 boards that are also genuinely useful — the Exodia/Charizard pair have **battery + charger + Qwiic + microSD + low-idle regulator**, making them a viable compact node base (though the S3 idle is higher than a C3/XIAO in deep sleep — check specs before battery sizing). The C6 board is a nice low-power option. Open-source design files are a good reference.
- **Caveats:** Small boutique shop, limited catalog (3 boards), likely ships from the maker (EU/China — check shipping). Niche/aesthetic-focused rather than a broad supplier.

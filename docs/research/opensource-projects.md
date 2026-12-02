# Open-Source PCB Designs & Projects

Curated resources for finding open-source PCB designs — from general platforms to solar-specific reference projects.

## Where to find open PCB designs

Offene PCB-Designs findest du hauptsächlich auf GitHub sowie auf spezialisierten Plattformen für Elektronikdesign und Open-Hardware-Communities.

### 🐙 GitHub (die größte Fundgrube)
GitHub ist die zentrale Anlaufstelle für Open-Source-Hardware. Viele Projekte stellen dort ihre KiCad- oder EasyEDA-Quelldateien bereit.
- **KiCad Official Examples** — offizielle Beispielprojekte von KiCad, von einfach bis komplex, ideal zum Lernen oder als Vorlage. https://gitlab.com/kicad/code/kicad/-/tree/master/demos (bzw. im KiCad-Repo)
- **awesome-kicad-projects** — kuratierte Liste von Open-Source-Hardware, deren Platinen mit KiCad entworfen wurden. Deckt IoT, Robotik, Drohnen und 3D-Drucker ab (z.B. Watchy Smartwatch, Crazyflie Nano-Quadrocopter). https://github.com/way2pramil/awesome-kicad-projects
- **awesome-electronics** (kitspace) — größere kuratierte Liste von Ressourcen für Elektronik-Ingenieure und Hobbyisten. https://github.com/kitspace/awesome-electronics
- **ExpressLRS Hardware** — Open-Source-PCB-Designs und Schaltpläne für ExpressLRS-Sender-/Empfängermodule, oft im FPV-Drohnenbereich. https://github.com/ExpressLRS/ExpressLRS-Hardware
- **Konkrete Projektbeispiele** — direkt nach bestimmten Projekten suchen, z.B. **ESP32-S3 WiFi Radio** (enthält KiCad-Quelldateien) oder **Omi Consumer Wearable** (MIT-Lizenz, enthält KiCad + Gerber).

### 🛠️ Spezialisierte Plattformen & Communities
- **kicadprojects.com** — eine von NextPCB unterstützte Gemeinschaftsplattform, auf der du KiCad-Designs durchsuchen, herunterladen und sogar online ansehen kannst. https://kicadprojects.com
- **EasyEDA / LCEDA (嘉立创EDA)** — in der „Open-Source-Bibliothek" der Plattform gibt es viele offene Projekte, die direkt für die Fertigung bei JLCPCB optimiert sind (z.B. Kunst-Platinen oder Spielzeugdesigns). https://easyeda.com
- **PCBWay Community** — Bereich, in dem viele Ingenieure ihre Projekte teilen; oft können Gerber-Dateien heruntergeladen werden. https://www.pcbway.com/project/
- **OSHWA (Open Source Hardware Association)** — zertifizierte Open-Source-Hardware-Projekte, bei denen die meisten PCB-Designs offengelegt sind. https://www.oshwa.org
- **Hackaday Projects** — große Sammlung von Maker-Projekten, viele enthalten PCB-Design-Dateien. https://hackaday.io/projects

### 💡 Kleiner Tipp zur Lizenz
Bevor du ein Design verwendest, achte auf die Lizenz. Viele Projekte erlauben nur nicht-kommerzielle Nutzung (z.B. CC BY-NC-SA), während einige wie Omi sehr offene MIT-Lizenzen verwenden. Für die private Fertigung oder Modifikation ist das meist kein Problem, aber für kommerzielle Zwecke musst du die entsprechenden Bedingungen prüfen.

---

## Open-Source Solar Projects (PCBWay Community)

Curated reference projects from the PCBWay community — useful as design references / starting points for a custom solar node (fab via PCBWay, or just to learn the circuit).

## solarSens — 3D-printable solar weather station (Nerdiy.de, Germany) ⭐
- **Project:** https://www.pcbway.com/project/shareproject/solarSens_A_3D_printable_solar_weatherstation_197bda9a.html
- **Code:** https://github.com/Nerdiyde/solarSens
- **What it is:** A modular 3D-printable weather station on a single PCB. The most relevant open-source reference for a self-sustainable solar node.
- **On the board:**
  - **Solar MPPT charger** (the key part — does proper MPPT, so no current-sag problem)
  - GSM **or** LoRa radio module (LoRa = very low power, ideal for solar)
  - Solar cell usable as a pyranometer (measures solar irradiance)
  - Stepper motor driver (to align the solar cell)
- **Why it matters:** It's the DIY version of the SN1 Solar Node — a complete solar + battery + radio node, but open-source and 3D-printable. LoRa + MPPT solar = the ideal low-power combo.
- **License:** CC BY-NC-SA (non-commercial).
- **Note:** German maker (Nerdiy.de) — build guide in German.

## Other PCBWay solar projects worth a look
- **Solar Powered WiFi Weather Station V2.0** — solar + WiFi ESP32 weather station (Gerber available).
  - https://www.pcbway.com/project/shareproject/W155288ASM1_Gerber_Solar_Powered_WiFi_Weather_Station_V2_0.html
- **DIY Solar Panel Monitoring System V2.0** — ESP32-based PV monitoring (voltage/current).
  - https://www.pcbway.com/project/shareproject/DIY_Solar_Panel_Monitoring_System_V2_0_08c396e5.html
- **MPPT Solar Controller and Power Supply Motherboard** — CN3795 MPPT module + regulators, part of a WiFi weather station.
  - https://www.pcbway.com/project/shareproject/MPPT_Solar_Controller_and_Power_Supply_Motherboard_11ebaf4f.html
- **Smart Solar Box Mini** — educational solar storage + monitoring box (ESP8266).
  - https://www.pcbway.com/project/shareproject/Smart_Solar_Box_Mini_9b44f9e0.html
- **DIY 1kW Open Source MPPT Solar Charge Controller** — big-scale MPPT (featured project, more power than you need but great MPPT reference).
  - https://www.pcbway.com/project/shareproject/DIY_1kW_Open_Source_MPPT_Solar_Charge_Controller.html
- **Solar Panel Charge Control** — simple battery charge-control circuit.
  - https://www.pcbway.com/project/shareproject/Solar_Panel_Charge_Control_276abd85.html

## How to use these
- **Learn the circuit** — the MPPT solar charger design in solarSens is exactly the "do it right" pattern (vs. the naive TP4056 + small panel that fails on current-sag).
- **Fab your own** — buy the Gerber from PCBWay, or fork the GitHub, order a PCB + assembly, and 3D-print the enclosure.
- **Search more** — https://www.pcbway.com/project/projectsearch?q=solar

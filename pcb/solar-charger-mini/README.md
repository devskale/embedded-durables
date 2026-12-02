# Solar-Charger-Mini v2 — FERTIG (DRC-clean, produktionsbereit)

Indoor-Solar-LiPo-Ladegerät nach **offizieller TI-Referenzschaltung** (SLUSBH2G Figure 24).
V2 vom 2026-11-12: kompletter Rework nach Web-Check — V1 hatte ein
Phantasie-Symbol ohne Induktor und ohne Überladungsschutz (Brandgefahr!).

## Signalfluss

J1 SOLAR_IN → L1 22µH+U1 BQ25570 (Boost/MPPT) → J2 LIPO
                              U2 MCP1700 → J3 3V3_OUT (externer ESP32)

## BOM (15 Teile, bom.csv)

| Ref | Wert | Funktion |
|-----|------|----------|
| U1 | BQ25570 (VQFN-20) | Harvester-Boost, MPPT 80%, OV-Schutz |
| U2 | MCP1700-330 | 3,3V LDO 250mA |
| L1 | 22µH 0805 | Boost-Induktor (zwingend!) |
| C1 | 4.7µF | CIN Solar-Eingang |
| C2 | 4.7µF | CSTOR VSTOR |
| C3 | 0.01µF | CBYP |
| C6 | 10nF | CREF (VREF_SAMP) |
| R1 | 5.62M | OV-Divider hi |
| R2 | 7.32M | OV-Divider lo → VBAT_OV=4.2V |
| R3 | 4.12M | OK-Divider |
| R4 | 2.21M | OK-Divider (VBAT_OK prog) |
| R5 | 6.67M | OK-Divider (hyst) |
| C4 | 10µF | 3V3-Out |
| C5 | 10µF | VBAT |
| J1-J3 | PinHeader 1x02 | Solar / LiPo / 3V3 |

## Board

- 76 × 31 mm, 2 Lagen, DRC **0 Verletzungen**
- Autoroutet mit Freerouting v1.9 (101 Tracks, 17 Vias)
- GND: Kupferfläche B.Cu
- Interne Buck (VOUT) ungenutzt → VOUT_EN=GND, spart L2

## Produktion (fertig exportiert)

- `solar-charger-mini/gerber/` — Gerber + Drill (.drl) + Job → JLCPCB-Upload
- `solar-charger-mini/solar-charger-mini.step` — 3D
- `solar-charger-mini/bom.csv` — Teileliste

## Einkauf ( zusätzlich zum Board )

Solar 5V/0.2W Mini (Amazon/eBay/AliExpress) · LiPo 3.7V 500mAh JST
(BerryBase/Eckstein) · Bauteile via JLCPCB/Mouser (LCSC-Nummern in bom.csv prüfen)

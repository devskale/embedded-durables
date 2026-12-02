# solar-charger-1s — 1-Cell Li-Ion Solar Charger (Schematic Only)

**IC: ST L6924D013TR** (VFQFPN-16, 3×3mm) — Quasi-Pulse mode, 2.5–12V in, 1A max, 4.1V/4.2V pin-select (Li-Ion + LiFePO4), Power-Path + Reverse-Blocking, NTC/PTC, thermal regulation.

## Design Spec
- **Panel:** 5–6V solar
- **Battery:** 1S Li-Ion (4.2V) — VOPRG tied to GND
- **Charge current:** 800mA (R5=21.5k)
- **Input limit:** 1.3A (OR-ing diodes SK34A)
- **Temperature:** 10k NTC (0–50°C window via R3=1k/R9=470R)
- **Status:** ST1 (charging, RED), ST2 (done/fault, GREEN)
- **Power-Path:** Internal MOSFET — load runs from solar, battery spared
- **Reverse-Blocking:** Integrated (no battery drain at night)

## Files
- `solar-charger-1s.kicad_pro` — Project
- `solar-charger-1s.kicad_sch` — Schematic (18 components placed)
- `solar-charger-1s.kicad_sym` — Local library (L6924D013TR symbol)
- `sym-lib-table` — Symbol library table
- `NETLIST.md` — Pin→Net mapping for manual label placement

## KiCad GUI Status
**Running (PID 28237)** — Bauteile platziert, Labels manuell nach `NETLIST.md` setzen.

## JLCPCB Sourcing (2026-12-01)
| Part | LCSC | Price | Stock | Notes |
|------|------|-------|-------|-------|
| L6924D013TR | C155635 | $1.06 | 2,434 | Extended |
| SK34A | C119529 | $0.12 | 15,000+ | SMA |
| 0603 R/C | diverse | <$0.01 | high | Standard |

## References
- ST L6924D Datasheet (DocID11908 Rev 12) — `docs/datasheets/l6924d.pdf`
- Andreas Spiess #154 comparison test — `transcripts/2017-08-20_andreas-spiess_154-solar-charger-for-microcontrollers.md`
- Design decisions — `lists/solar-charger-inspiration.md`
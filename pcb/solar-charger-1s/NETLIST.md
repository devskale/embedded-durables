# NETLIST.md — L6924D 1S Solar Charger (KiCad Pin→Net Mapping)

## L6924D013TR (U1) — VFQFPN-16 Pinout

| Pin | Name | Type | Net | Notes |
|-----|------|------|-----|-------|
| 1 | VIN | Power In | VIN | Input power stage (after OR-ing) |
| 2 | VINSNS | Input | VIN | Sense input (tie to VIN) |
| 3 | ST1 | Open Collector | ST1 | Status 1 → LED1 (RED) + R1 pullup |
| 4 | ST2 | Open Collector | ST2 | Status 2 → LED2 (GREEN) + R2 pullup |
| 5 | T | Passive | T | Max charge time cap (C2=10nF to GND) |
| 6 | GND | Power In | GND | Ground |
| 7 | SD | Input | GND | Shutdown: GND=enable, float=disable |
| 8 | TH | Input | TH | NTC thermistor divider (R3=1k to VREF, R9=470R to GND) |
| 9 | VOPRG | Input | GND | Output voltage: GND=4.2V (Li-Ion), float=4.1V (LiFePO4) |
| 10 | VOSNS | Input | VBAT | Output voltage sense (to battery) |
| 11 | VOUT | Power Out | VBAT | Battery output |
| 12 | VREF | Passive | VREF | 1.8V ref (C4=1µF to GND) |
| 13 | IEND | Passive | IEND | Charge termination (R4=2.2k to GND) |
| 14 | VPRE | Input | VPRE | Pre-charge threshold (float=2.8V default) |
| 15 | IPRG | Input | IPRG | Fast charge current (R5=21.5k → ~800mA) |
| 16 | IPRE | Input | IPRE | Pre-charge current (float=10% ICHG) |

## Passive Components

| Ref | Value | Net A | Net B | Function |
|-----|-------|-------|-------|----------|
| R1 | 1k | ST1 | VIN | ST1 LED pullup |
| R2 | 1k | ST2 | VIN | ST2 LED pullup |
| R3 | 1k | VREF | TH | NTC supply (to 1.8V ref) |
| R4 | 2.2k | IEND | GND | Termination current ~50mA |
| R5 | 21.5k | IPRG | GND | Fast charge 800mA (K=9500, VBG=1.8V) |
| R9 | 470R | TH | GND | NTC parallel (half R3 for temp window) |
| C1 | 1µF | VIN | GND | Input decoupling |
| C2 | 10nF | T | GND | Max charge timer (~2h) |
| C3 | 1µF | VBAT | GND | Battery output cap |
| C4 | 1µF | VREF | GND | VREF filter |

## Connectors & Power Path

| Ref | Pin 1 | Pin 2 | Function |
|-----|-------|-------|----------|
| J1 | VIN_SOLAR | GND | Solar panel input |
| J2 | VIN_USB | GND | USB input (5V) |
| J3 | VBAT | GND | Battery (JST-PH) |
| J4 | SYS | GND | System load output |
| D1 | VIN_SOLAR | VIN | OR-ing Schottky (SK34A) |
| D2 | VIN_USB | VIN | OR-ing Schottky (SK34A) |
| LED1 | VIN | ST1 | Status LED RED (charge) |
| LED2 | VIN | ST2 | Status LED GREEN (done/fault) |

## Net Summary

| Net | Connected Pins | Purpose |
|-----|----------------|---------|
| VIN_SOLAR | J1-1, D1-A | Solar input |
| VIN_USB | J2-1, D2-A | USB input |
| VIN | D1-K, D2-K, U1-1, U1-2, C1-1, R1-2, R2-2, LED1-A, LED2-A | Charger input rail |
| GND | J1-2, J2-2, J3-2, J4-2, U1-6, U1-7, U1-9, R4-2, R5-2, R9-2, C1-2, C2-2, C3-2, C4-2 | Ground |
| VBAT | J3-1, U1-10, U1-11, C3-1 | Battery |
| SYS | J4-1 | System load (from VBAT via internal MOSFET) |
| ST1 | U1-3, R1-1, LED1-K | Status 1 (charging) |
| ST2 | U1-4, R2-1, LED2-K | Status 2 (done/fault) |
| T | U1-5, C2-1 | Charge timer |
| TH | U1-8, R3-2, R9-1 | NTC thermistor |
| VREF | U1-12, R3-1, C4-1 | 1.8V reference |
| IEND | U1-13, R4-1 | Termination threshold |
| VPRE | U1-14 | Pre-charge threshold (float) |
| IPRG | U1-15, R5-1 | Fast charge current set |
| IPRE | U1-16 | Pre-charge current (float) |

## Resistor Calculations (Datasheet)

- **R5 (IPRG)**: R = VBG × KPRG / ICHG = 1.8V × 9500 / 0.8A = 21.4k → **21.5k** (E96)
- **R4 (IEND)**: R = VBG × KEND / IENDTH; KEND ≈ 1200 (from Table 7: 2.2k → ~50mA)
- **R3/R9**: NTC divider for 10k NTC @ 25°C; R3=1k to VREF, R9=470R to GND → TH voltage in window
- **C2 (T)**: 10nF → tMAX ≈ 48s × 10nF × 1M? Datasheet: 48s/kΩ → C=10nF gives ~2h timer

## ERC: Required PWR_FLAG

Add PWR_FLAG to: **GND, VBAT, VIN, VIN_SOLAR, VIN_USB**
# L6924D — Datasheet-Analyse & Design-Ableitung (2025-12-02)

> Quelle: ST L6924D Datasheet DocID11908 Rev 12 (`docs/datasheets/l6924d.pdf`,
> Markdown: `docs/datasheets/md/l6924d.pdf.md`). Ziel: jede Design-Entscheidung
> für `pcb/solar-charger-1s` aus dem Datasheet ableitbar machen — ADR-0001-Lektion:
> Referenzschaltung ist Pflicht, keine Agent-Fantasie-Schaltungen.

## 1. Der Chip in einem Satz

Monolithischer 1S Li-Ion/LiPo-Lader, 2,5–12 V Input, linear **oder**
quasi-pulse, alle Power-Elemente integriert (MOSFET, Reverse-Blocking-Diode,
Sense-R) in VFQFPN16 3×3 mm mit Exposed Pad.

## 2. Betriebsmodi: Linear vs. Quasi-Pulse (entscheidend für Solar!)

| Modus | Wann | Verhalten |
|-------|------|-----------|
| **Linear** | spannungsgeregelter Adapter (USB) | CC/CV, P = (V_IN − V_BAT) · I_CHG — **volle Verlustleistung im Chip** |
| **Quasi-Pulse** | strombegrenzter Adapter (**Solar-Panel!**) | I_CHG > I_LIM des Panels → Adapter kollabiert auf V_BAT + ΔV_MOS → **Verlustleistung nur R_DS(ON) · I_LIM²** |

**Kern-Erkenntnis für unser Solar-Design:** Ein 6-V-Panel mit ~170 mA
Isc verhält sich wie ein strombegrenzter Adapter. Im Quasi-Pulse-Modus lädt
der L6924D direkt am Panel-MPP vorbei — der Chip zieht das Panel auf
Batteriespannung runter und lädt mit I_LIM. **Kein echtes MPPT** — aber
geringe Verluste, weil ΔV klein ist (V_BAT + MOS-Drop statt V_OC).

> ⚠️ Das ist der Unterschied zum BQ25570 (mini-Board): Der BQ25570 macht
> echtes MPPT (80 %-VOC-Sampling), der L6924D nicht. Für 6-V-Panels mit
> Pufferakku ist Quasi-Pulse trotzdem effizient genug — ADR-0001 bleibt
> bestehen, aber diese Grenze ist dokumentiert.

## 3. Referenz-Design (Figure 25 + Table 7 — unsere Blaupause)

| Ref | Wert | Funktion | Formel/Quelle |
|-----|------|----------|---------------|
| R1, R2 | 1 kΩ | ST1/ST2 LED-Pullup (Open Collector) | Table 7 |
| C1 | 1 µF | VIN/VINSNS-Entkopplung | §9.1 |
| C2 | 10 nF | Max-Charge-Timer (~2 h) | Gl. 11 |
| R3 | 1 kΩ | NTC-Pullup an VREF | Gl. 16 (R_UP = R_NTC@0°C) |
| R9 | 470 Ω | NTC parallel (Temp-Fenster) | Gl. 19 |
| C3 | 1 µF | VOUT/VOSNS | §9.2 |
| C4 | 1 µF | VREF-Filter | Table 7 |
| R5 | 48,6 kΩ | I_FAST = 240 mA (Demo) | Gl. 9: R_PRG = V_BG · K_PRG / I_CHG |
| R4 | 2,2 kΩ | I_END = 10 % I_FAST | Gl. 10: R_END = V_MIN · K_END / I_END |
| R6, R7, R8, R10 | DNP | VPRE / I_PRE Programmierung (Defaults: 2,8 V / 10 %) | Table 7 |

**Abweichung unseres Designs (bewusst, dokumentiert):**
- **R5 = 21,5 kΩ → I_CHG ≈ 540 mA** (Gl. 9: 1,23 V · 9500 / 21500 Ω).
  README sagte 800 mA — **falsch**, 800 mA bräuchte R5 = 14,6 kΩ.
  Korrektur: R5 = 21,5 kΩ → 543 mA (siehe §5 Rechnung unten).
- DNP-Teile (R6/R7/R8/R10) **als Footprints aufs Board legen** —
  JLCPCB kostet DNP nichts, aber macht die Optionen später nutzbar.

## 4. Pin-Bindings aus dem Datasheet (vs. unser NETLIST.md)

| Pin | Datasheet-Empfehlung | Unser NETLIST | Status |
|-----|---------------------|---------------|--------|
| 1 VIN / 2 VINSNS | zusammen, C1 nahe | VIN | ✅ |
| 3 ST1 / 4 ST2 | Open Collector → LED+R oder MCU | LED1/LED2 + R1/R2 an VIN | ✅ |
| 5 T | C2 = 10 nF → GND | ✅ | ✅ |
| 6 GND (+ Pad!) | Exposed Pad **elektrisch an GND**, thermale Vias | prüfen im Layout | ⚠️ Layout |
| 7 SD | <0,4 V = enable, float = disable | GND | ✅ |
| 8 TH | R3 an VREF + NTC, R9 parallel | ✅ (ohne echtes NTC: R = ½ R_UP fix) | ✅ |
| 9 VOPRG | GND = 4,2 V (Li-Ion), float = 4,1 V (LFP) | GND | ✅ |
| 10 VOSNS | so nah wie möglich an der Batterie (Remote Sense!) | VBAT | ⚠️ Layout |
| 11 VOUT | Batterie + C3 | ✅ | ✅ |
| 12 VREF | C4 = 1 µF → GND | ✅ | ✅ |
| 13 IEND | R4 → GND | ✅ | ✅ |
| 14 VPRE | float = 2,8 V Default (oder R → GND) | float | ✅ |
| 15 IPRG | R5 → GND | ✅ | ✅ |
| 16 IPRE | float = 10 % Default (oder R-Netz) | float | ✅ |

## 5. Unsere Dimensionierungs-Rechnung (herleitbar, konservativ)

**Ziel:** 6-V-Panel 1 W (Isc ~200 mA), 18650 2500 mAh Puffer.

- **I_CHG (R5):** R_PRG = V_BG · K_PRG / I_CHG = 1,23 · 9500 / 543 mA
  = 21,5 kΩ. → **R5 = 21,5 kΩ (E96)**, I_CHG = 543 mA.
  Panel-limited: Quasi-Pulse lädt real mit ~I_LIM(Panel) ≈ 200 mA —
  I_CHG-Setting nur Obergrenze. ✅ konservativ.
- **I_END (R4):** R_END = V_MIN · K_END / I_END = 0,05 · 1050 / 0,024
  = 2,19 kΩ → **R4 = 2,2 kΩ** (I_END ≈ 24 mA ≈ 10 % von 240 mA-Referenz).
- **T_MAX (C2):** 2500 mAh @ 543 mA → theoretisch 4,6 h; Timer großzügig:
  **C2 = 10 nF** (Referenzwert, ~2 h — Panel-Laden ist eh intermittierend,
  Timer-Reset bei VPRE < 0,5 V Edge).
- **Thermik:** P_DISS worst = (6 V − 3,0 V) · 0,543 A = 1,6 W linear —
  **über 75 °C/W → 120 °C ΔT → Thermal-Loop regelt runter.** Im Quasi-Pulse
  (Panel): P ≈ R_DS(ON) · I_LIM² ≈ minimal. Akzeptiert, weil Solar.
  USB-Fall (D2, 5 V): P = 2 V · 0,543 = 1,1 W → Thermal-Loop dämpft —
  dokumentiertes Verhalten, kein Designfehler.

## 6. Offene Punkte → PRD

1. **VOSNS Remote-Sense** an J3-Batterieklemme führen (Layout-Aufgabe)
2. **Exposed Pad** an GND-Plane mit Thermal Vias (Layout-Aufgabe)
3. **NTC:** echtes 10k-NTC an J3 (am Zellenpack!) oder fixer R = 500 Ω
   (= ½ R_UP, lädt immer — Datasheet §8.1)? → PRD-Entscheidung
4. **Footprint:** VFQFPN16 3×3 EP — ERC warnt "not found in library"
   → Footprint in Projekt-Lib legen (Package_DFN_QFN hat ihn nicht unter
   diesem Namen)
5. **OR-ing-Dioden D1/D2 (SK34A):** Drop 0,3–0,4 V — bei 6-V-Panel ok,
   bei USB 5 V → 4,6 V am VIN (über 4-V-Startup ✅). Alternative:
   Ideal-Diode-Controller später (Backlog).

## Konsequenz für das Projekt

- NETLIST.md R5-Wert-Kommentar korrigieren (543 mA, nicht 800 mA)
- Schematic: ERC-Fixes (off-grid-Pins, ST-Pins, VPRE/IPRE-Konfiguration)
- PRD solar-charger-1s schreiben (docs/specs/) — dann erst Layout

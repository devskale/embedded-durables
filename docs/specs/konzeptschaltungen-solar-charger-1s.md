# Konzeptschaltungen — solar-charger-1s, Variante A (Li-Ion) & B (LFP)

Stand: 2025-12-02 · Basis: L6924D Datasheet DocID11908 Rev 12 (Figure 25/Table 7),
AN4050 (STEVAL-ISV012V1) · Architektur: 1-Stufe, Panel direkt (ADR-0004).
Jede Komponente mit Quelle; Abweichungen von Table 7 sind begründet.

---

## Variante A — Li-Ion 4,2 V (VOPRG = GND) — „Standard"

```
 J1 SOLAR 6V/1W      D1 SK34A        C1 1uF
 ┌──┤├──┐            K→│←A  …  ┌────┤├──── GND      VIN-Rail (5.3–7 V)
 │      │     │              │
 └──────┼─────┼──────────────┼──────────────────────────────┐
        │     │              │                              │
 (J2 USB 5V — D2 SK34A, identischer ORing-Zweig)            │
                                                             │
   ┌────────────────────────────────────────────────────┐    │
   │  U1 L6924D (VFQFPN16)                              │    │
   │                                                    │    │
   │  1 VIN ──────── VIN-Rail                            │    │
   │  2 VINSNS ───── VIN-Rail                           │    │
   │  3 ST1 ── LED1 (rot) ─ R1 1k ── VIN     [lädt]     │    │
   │  4 ST2 ── LED2 (grün) ─ R2 1k ── VIN   [fertig]    │    │
   │  5 T ── C2 10nF ── GND                   [Timer 2h] │    │
   │  6 GND + Exposed Pad ── GND-Plane                  │    │
   │  7 SD ── GND                              [enable]  │    │
   │  8 TH ── R3 1k ── VREF; R9 470R ── GND  [Temp]     │    │
   │  9 VOPRG ── GND                          [4.2V] ◄───┼────┤ A
   │ 10 VOSNS ── VBAT (Remote Sense an J3!)             │    │
   │ 11 VOUT ── VBAT + C3 1uF ── GND                    │    │
   │ 12 VREF ── C4 1uF ── GND                          │    │
   │ 13 IEND ── R4 2.2k ── GND              [I_END 24mA]│    │
   │ 14 VPRE ── float (DNP R6)              [2.8V def.] │    │
   │ 15 IPRG ── R5 21.5k ── GND             [I_CHG 543mA]   │
   │ 16 IPRE ── float (DNP R7/R8)           [10% def.]  │    │
   └────────────────────────────────────────────────────┘    │
                          │
   J3 BAT (18650 Li-Ion) ──┤ VBAT (4.2 V max)
   J4 SYS ─────────────────┤ VBAT → Node (extern LDO/Board)
```

**Besetzung A:** R5 = 21,5 k (543 mA) · R4 = 2,2 k (24 mA) · VOPRG = GND ·
alles andere wie Table 7. DNP: R6, R7, R8, R10 (Programmier-Optionen).

---

## Variante B — LiFePO₄-Modus (VOPRG = float → 4,1 V) — „LFP"

```
 identisch zu A, außer:

   │  9 VOPRG ── float (Jumper J5: 1-2 offen = 4.1V) ◄───┤ B
   │ 15 IPRG ── R5 21.5k ── GND              [543mA]      │
   │ 10 VOSNS ── VBAT + Rosns 7500R (V_FLOAT 4.346V) ◄────┤ B-Option

   J3 BAT (LiFePO4 1S) ── VBAT
   J4 SYS ──────────────── VBAT → 3.3V-MCU direkt (max 3.65V < 3.6V+Toleranz)
```

**Besetzung B:** VOPRG float → **4,1 V Ladespannung** · optional Rosns 7,5 k
zwischen VOUT und VOSNS → V_FLOAT = 4,346 V (Datasheet §9.3.1 — für
Li-Ion-Hochvolt; für LFP **nicht** bestücken).

> ⚠️ **Ehrlichkeits-Check (wichtig für die Entscheidung):**
> Der L6924D kennt nur 4,1 V / 4,2 V / >4,2 V — **echte LFP-Ladespannung
> (3,65 V) kann er nicht.** 4,1 V ist für LFP **zu hoch** (Überladung,
> Lebensdauer-Verlust; LFP-Abschaltspannung liegt bei 3,6–3,65 V).
> Der „4,1-V-Modus" ist laut Datasheet für Li-Ion mit reduzierter
> Ladeschlussspannung gedacht (Lebensdauer-Modus), **nicht für LFP**.
> → Variante B ist nur sauber mit einem **LFP-Charger** (TP5000/CN3058,
> Spiess #408) — oder sie bleibt ein **Jumper-Experimentierboard**:
> Li-Ion (4,2 V) als Default, 4,1-V-Modus als Lebensdauer-Option für
> Li-Ion, LFP nur mit Fremd-Charger.

---

## Vergleich

| | A (Li-Ion 4,2 V) | B (LFP-Modus) |
|---|---|---|
| Ladespannung | 4,2 V — Datasheet-Standard | 4,1 V — **zu hoch für echtes LFP** |
| Zelle | 18650 Li-Ion 2500 mAh (ausgelegt, bedarf.md) | LFP 18650 (1500–2000 mAh, teurer) |
| Node-Versorgung | LDO nötig (4,2 V > 3,6 V) | LFP: direkt an MCU möglich (3,65 V max) |
| Kälte/Winter | NTC-Fenster regelt ab (L3) | LFP chemisch robuster |
| BOM-Differenz | — | nur VOPRG-Jumper J5 (+ optional Rosns) |

**Board-Konsequenz:** Beide Varianten auf **einem Board** abbildbar —
der einzige Unterschied ist der VOPRG-Pin (GND vs. float) → **Jumper J5**.
Damit ist die Chemie-Frage eine Bestückungs-/Jumper-Entscheidung, keine
Layout-Entscheidung. (Echtes LFP-Laden braucht trotzdem einen anderen IC —
für LFP-Betrieb bleibt das ein Experimentierboard.)

## Nächster Schritt

Diese zwei Konzeptschaltungen sind der Input für den **pcb-skill** (Schematic-
Generierung aus Konzept-Netlist, dann KiCad). Entscheidung A/B (oder
„beide via J5") fließt in die PRD.

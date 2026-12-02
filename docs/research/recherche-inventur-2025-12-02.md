# Recherche-Inventur — solar-charger-1s (2025-12-02)

> Schritt 1 vor PRD: Was wissen wir schon, wo sind Lücken?
> Ziel: jede PRD-Entscheidung ist durch eine Quelle hier abgedeckt.

## 1. Datenblätter (lokal: `docs/datasheets/`)

| Doc | Inhalt | Status |
|-----|--------|--------|
| **L6924D** (DocID11908 Rev 12) | Charger-IC: 2,5–12 V in, CC/CV, quasi-pulse, Figure 25 Referenzschaltung + Table 7 Werte | ✅ voll analysiert → `l6924d-datasheet-analyse-2025-12-02.md` |
| **AN4050** (DocID022816 Rev 3) | STEVAL-ISV012V1 Design-Guide: SPV1040+L6924D, quasi-pulse in Solar-Anwendungen, BOM mit Hersteller-Bestellnummern | ✅ geholt & ausgewertet (unten) |
| bq24074 | TI-Linear-Charger (Vergleichsbasis) | ✅ vorhanden |
| SPV1040 (DB1299) | MPPT-Boost (nur falls 2-Stufen-Architektur) | ⏳ nicht geholt — nur nötig bei Option B unten |

## 2. AN4050-Kernauszüge (STEVAL-ISV012V1 — die ST-Referenz für unser Board)

- **Quasi-Pulse-Bestätigung** (§2.1): L6924D am strombegrenzten Panel: I_CHG (R14)
  > Panel-I_LIM setzen. VIN kollabiert auf V_BAT + ΔV_MOS, P_DISS = R_DS(on) · I_LIM².
- **LED-Flacker-Verhalten** dokumentiert: bei niedriger Bestrahlung lädt der
  L6924D in **Strompaketen** (D1 flackert) — kein Bug, sondern erwartetes Verhalten.
- **Referenz-BOM** (Figure 16-Sektion): R14 = **24 kΩ → 487 mA** („500 mA default"),
  R10 = 3,3 kΩ (I_END ≈ 16 mA), RF1/RF2 = 1 k (LED-Pullup), C7 = 10 nF (Timer),
  C9 = 4,7 µF (VBAT), R9 = 470 Ω (TH-parallel), R10 = 3,3 k — plus **NTC am J2**
  (default closed) und J3-VOPRG-Jumper (default open = 4,2 V).
- **Wirkungsgrad-Kette**: SPV1040 94 % × L6924D 90 % ≈ 85 % gesamt.
- **Testaufbau**: SAS mit Vmp = 2,0 V / Imp = 200 mA — unser 6-V-Panel × 1 W
  (Imp ≈ 170–200 mA) liegt exakt im validierten Strombereich.

## 3. YouTube-Transkripte (lokal: `docs/research/transcripts/`)

| Video | Kern-Erkenntnis für uns |
|-------|------------------------|
| Spiess #154 (Charger-Vergleichstest) | CN3791 gewinnt Sonne, TP4056 gewinnt Wolken; **3/6 Charger entladen Batterie nachts** → Reverse-Blocking Pflicht; MPP-Tracking bei Klein-Panels überbewertet |
| Spiess #383 (TP4056 + Power-Path) | TP4056+DW01/FS8205-Basisaufbau, Ladestrom-Poti, P-MOSFET-Power-Path |
| Spiess #400 (Best Power Source) | Entscheidungsbaum; LiFePO4 direkt an 3,3 V ohne LDO; HT7333 statt AMS1117 |
| Spiess #408 (LiFePO4) | LiFePO4-Chemie-Option: TP5000/CN3058-Charger, kein Regler nötig |
| Predictable Designs (Charger-Design) | Systematischer Charger-Design-Flow |
| Julian Ilett (BQ25504) | Harvesting-ICs: VOC-Sampling-MPPT, Cold-Start 600 mV — für µW-Indoor (mini-Board), nicht unser Outdoor-Fall |
| PowerFeather (BQ25628E) | Moderner Switching-Charger + Ship-Mode <2 µA — Vorbild-Feature-Set |

## 4. Web-Referenzen (lokal: `docs/research/`)

- `reference-st-steval-solar.md` — STEVAL-ISV012V1: SPV1040+L6924D, Gerber+BOM frei
- `reference-sd05crma-mppt.md` — SD05CRMA-Modul (AliExpress)
- `reference-rnt-solar.md` — TP4056-Solar-Gotchas (Kommentare)
- `case-study-vineyard.md` — Hackaday-Praxis: current-sag-Problem, MPPT-Manager-Lösung
- `solar-charger-lookup-2026-11-06.md` + `bauteile-lib/` — Fertigmodule-Markt
- `solar-charger-inspiration.md` (lists/) — **Entscheidungsmatrix** aus allen Videos
- `towatch.md` — Tooling: Freerouting, kicad-jlcpcb-tools, Copperpour, tscircuit

## 5. Dimensionierungs-Konsistenz (alle Quellen kreuzgeprüft)

| Größe | Wert | Quelle | Konsistent mit |
|-------|------|--------|----------------|
| I_CHG | 543 mA (R5 = 21,5 k) | Gl. 9 Datasheet | STEVAL: 487 mA @ 24 k — gleiche Größenordnung, Panel-getrieben |
| I_CHG-Regel | I_CHG > I_LIM(Panel) | AN4050 §2.1 | 543 mA > 200 mA ✅ quasi-pulse aktiv |
| I_END | 24 mA (R4 = 2,2 k) | Gl. 10 | STEVAL: 16 mA @ 3,3 k — gleiche Liga |
| Timer | C2 = 10 nF (~2 h) | Table 7 | STEVAL C7 = 10 nF ✅ |
| TH-Fenster | R3 = 1 k + R9 = 470 Ω | Gl. 16/19 | STEVAL identisch ✅ |
| Panel | 6 V / 1 W, Imp ≈ 200 mA | batterypack-spec | AN4050-Testaufbau: 200 mA ✅ |

## 6. Identifizierte Lücken (vor PRD zu klären)

| # | Frage | Optionen | Wo beantwortet |
|---|-------|----------|----------------|
| L1 | **Architektur: 1-Stufe (Panel → L6924D direkt) oder 2-Stufe (SPV1040-MPPT davor)?** | A: direkt (einfach, quasi-pulse, ~90 %) · B: SPV1040 (echtes MPPT, +94 %, aber +IC/+Spule/+Abgleich) | **PRD-Frage an dich** |
| L2 | **Chemie: Li-Ion 4,2 V oder LiFePO4 4,1 V (VOPRG float)?** | Li-Ion (Standard) · LFP (Frost-tauglicher, direkt an MCU) | **PRD-Frage** |
| L3 | NTC: echtes NTC am Zellenpack (STEVAL-Style J2) oder fixer R? | NTC (sicher) · R-fix (einfach, lädt immer) | **PRD-Frage** |
| L4 | USB-Input: ORing-Diode (Drop 0,3 V) oder weglassen? | mit (Bench-Laden) · ohne (nur Solar) | **PRD-Frage** |
| L5 | Ausgang: VBAT direkt (Node-LDO extern) oder 3,3-V-LDO auf dem Board? | VBAT (flexibel) · LDO (komplett) | **PRD-Frage** |
| L6 | Footprint VQFN-16-1EP_3x3mm_P0.5mm_EP1.45x1.45mm | in KiCad 10 vorhanden ✅ | erledigt |
| L7 | LCSC-Sourcing-Check (Live-Preise) | L6924D C155635 $1.06 (2026-12-01 geprüft) | vor Bestellung re-checken |

## Konsequenz

Recherche ist **vollständig für die PRD**. Fünf Design-Fragen (L1–L5) gehen
in die interaktive PRD-Session; alle übrigen Zahlen sind quellenabgedeckt.

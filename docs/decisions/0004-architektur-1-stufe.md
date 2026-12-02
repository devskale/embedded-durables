# ADRS-0004: Architektur solar-charger-1s — 1-Stufe (Panel direkt → L6924D), kein SPV1040

- **Status:** accepted (2025-12-02)
- **Kontext:** Recherche-Inventur L1 (`docs/research/recherche-inventur-2025-12-02.md`).
  STEVAL-ISV012V1 (AN4050) nutzt SPV1040 (MPPT-Boost) vor dem L6924D. Kopieren oder weglassen?

## Entscheidung

**Option A — 1-Stufe: Panel → L6924D direkt.** Kein SPV1040.

## Begründung

1. **Der SPV1040 ist ein Boost für Niedervolt-Panels** (0,5–5,5 V Input; das
   STEVAL-Panel hat Vmp 2,0 V). Unser Panel: 6 V / 1 W — der Boost ist nicht nötig.
2. **Wirkungsgrad:** 1-Stufe ~90 % (L6924D quasi-pulse) vs. 2-Stufen ~85 %
   (94 % × 90 %, AN4050 S.10) — die 2-Stufen-Kette ist schlechter.
3. **Quasi-Pulse ist der Datasheet-Modus für strombegrenzte Quellen**
   (Datasheet §6.2, AN4050 §2.1): I_CHG (543 mA) > Panel-I_LIM (~200 mA) →
   Panel arbeitet nahe Batteriespannung + MOS-Drop, Verluste minimal.
   Bei Schwachlicht lädt der L6924D in Strompaketen weiter (AN4050 Fig. 8/9).
4. **MPPT überbewertet bei Klein-Panels** (Spiess #154): Tracker braucht selbst
   Strom; ein etwas größeres Panel kostet weniger als der Tracker.
5. **Teilezahl/BOM:** 1 IC statt 2 + Power-Induktor + Shunt-Netz —
   JLCPCB-Kosten und Fehlerquellen sinken.

## Alternativen (bewusst verworfen)

- **B — SPV1040 + L6924D (STEVAL 1:1):** nur sinnvoll bei Niedervolt-Panels
  (VOC < V_BAT). Für 6-V-Panels ein teurer Umweg mit schlechterem Wirkungsgrad.
- **MPPT-Module (CN3791, SD05CRMA):** Fertigmodule — nicht das Ziel dieses
  Eigenbau-Referenzboards (ADR-0001: Fallback dokumentiert, Eigenbau gewählt).

## Konsequenzen

- Schematic: 1 IC + Peripherie nach Figure 25/Table 7 (Datasheet).
- Panel-Anforderung präzisiert: **VOC 5,5–7 V** (L6924D-Input max 12 V,
  Startup 4 V — 6-V-Panel ideal). Nicht für 2-V-Spezialpanels geeignet.
- Falls später ein Niedervolt-Panel-Projekt kommt: separates Board oder
  Rev B mit SPV1040-Option (Footprint-Platz ist nicht reserviert).

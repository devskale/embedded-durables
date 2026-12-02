# PRD — solar-charger-1s: Outdoor 1S Li-Ion Solar Charger Board

Stand: 2025-12-02 · Vorgänger: `solar-batterypack-spec-2026-11-06.md`
(Use-Case 1) · Datasheet-Analyse: `docs/research/l6924d-datasheet-analyse-2025-12-02.md`

## Vision

Ein **eigenes, produktionfertiges Charger-Board**, das einen ESP32-C3-Node
ganzjährig aus einem 6-V-Solarpanel + 18650 (1S Li-Ion) versorgt —
als Referenz-Design für agentic PCB-Entwicklung (Recherche → PRD →
Schematic → Layout → Produktion, jede Zahl herleitbar).

## Input (aus übergeordneten Specs)

| Parameter | Wert | Quelle |
|-----------|------|--------|
| Node-Bedarf | 0,044 Wh/Tag (gefixt) / 0,163 Wh (ungefixt) | `panel-groessen.md` |
| Panel | 6 V / 1 W, Isc ≈ 200 mA | `solar-batterypack-spec` §3.2 |
| Zelle | 18650, 2500 mAh, 1S Li-Ion 4,2 V | `bedarf.md` |
| Bemessungsort | Wien, Worst-Fortnight Dezember | `prd.md` (durables v2) |

## Muss-Anforderungen

1. **Datasheet-Konform:** Jedes Bauteil folgt Figure 25 / Table 7
   (DocID11908 Rev 12). Abweichungen nur mit Rechnung in der
   Datasheet-Analyse dokumentiert.
2. **Quasi-Pulse für Solar:** I_CHG (543 mA) > Panel-I_LIM (~200 mA) —
   der L6924D lädt im strombegrenzten Panel-Betrieb verlustarm
   (Datasheet §6.2). Kein MPPT — bewusste Grenze, dokumentiert.
3. **Dual-Input:** Solar (J1) **und** USB 5 V (J2) über OR-ing-Schottky
   (SK34A) — Bench-Laden ohne Panel möglich.
4. **Reverse-Blocking:** integriert (kein nächtlicher Zellendrain durch
   das Panel) — D1/D2 schützen zusätzlich.
5. **VOSNS als Remote-Sense** an der Batterieklemme J3 führen (§9.4).
6. **Thermik:** Exposed Pad an GND-Plane, Thermal-Vias (§9.4), Kupfer ≥ 70 µm
   empfohlen (JLCPCB 1 oz = 35 µm → 2 oz für die Power-Fläche oder
   Thermal-Loop-Derating akzeptieren — Entscheidung im Layout).
7. **Status:** ST1 (lädt, rot) + ST2 (fertig/Fehler, grün) als LEDs mit
   1-kΩ-Pullup an VIN; Open-Collector → alternativ MCU-lesbar (J4-Pin).
8. **DNP-Optionen:** R6/R7/R8/R10 (VPRE/I_PRE-Programmierung) als
   Footprints — Defaults 2,8 V / 10 % aktiv, später programmierbar.
9. **ERC/DRC-clean:** KiCad ERC 0 Errors, DRC 0 Verletzungen —
   Verify-Gate (AGENTS.md).
10. **JLCPCB-fertigbar:** Alle Teile mit LCSC-Nummer (Basic/Extended),
    2 Lagen, ≤ 100×50 mm.

## Soll-Anforderungen

- NTC-Option: Footprint für echtes 10k-NTC am Zellenpack (J3 3-polig
  belegt 2 Pins — NTC extern an TH via Klemme). Default bestückt:
  R_fix = 510 Ω (½ R_UP → lädt immer, Datasheet §8.1).
- Testpunkte: VIN, VBAT, TH, IEND (Spannung = Ladestrom-Anzeige, §7.5)
- Lochraster 2,54 mm am Rand für Steckbrücken/Erweiterung

## Nicht-Ziele

- MPPT-Regelung (BQ25570-Board deckt Harvesting ab — ADR-0001)
- Firmware-Steuerung des Ladeprozesses
- Mehrere Zellen (2S+), LFP-Variante (VOPRG-Jumper möglich, aber nicht beschafft)
- USB-C PD, Quick-Charge

## Abnahmekriterien

- [ ] ERC 0 Errors (off-grid-Pins gefixt, ST-Pin-Typen, VPRE/IPRE-Konfiguration)
- [ ] DRC 0 Verletzungen
- [ ] BOM komplett mit LCSC + Preis + Lagerstand (Live-Check, Datum)
- [ ] Gerber + STEP + BOM exportiert (wie solar-charger-mini)
- [ ] Rechen-Check: R5 = 21,5 kΩ → 543 mA (Gl. 9), R4 = 2,2 kΩ → 24 mA (Gl. 10)
- [ ] NETLIST.md korrigiert (800-mA-Fehler)

## Offene Entscheidungen (vor Layout klären)

1. **NTC:** fixer R (immer laden) vs. echtes NTC am Pack? → Default: fixer R
   510 Ω bestückt, NTC-Footprint DNP (beides board-fähig).
2. **Kupferdicke:** 1 oz + Thermal-Loop-Derating vs. 2 oz? → 1 oz,
   Derating ist dokumentiertes L6924D-Verhalten.
3. **I_CHG:** 543 mA fix oder R5-DNP + wählbar? → fix 21,5 kΩ (E96),
   Einfachheit schlägt Flexibilität (PRD-Prinzip "Antwort vor Daten").

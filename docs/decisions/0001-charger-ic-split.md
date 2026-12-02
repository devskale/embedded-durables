# ADR-0001: Charger-IC-Split — BQ25570 indoor, L6924D outdoor

- **Status:** accepted (2025-12-02)
- **Kontext:** Ein Charger-Board für alle Anwendungsfälle (Indoor-Zimmerlicht
  bis Outdoor-Panel) oder zwei spezialisierte Boards?

## Entscheidung

**Zwei Boards, zwei ICs:**

| Board | IC | Warum |
|-------|----|-------|
| `solar-charger-mini` | **BQ25570** (TI) | Indoor-Energy-Harvesting: Cold-Start ab 0,33 V, MPPT 80 %, VBAT_OV=4,2 V. Bei 8 cm² Zimmerlicht liefert das Panel oft nur 2–4 V — ein TP4056 startet dort nie. |
| `solar-charger-1s` | **L6924D** (ST) | Outdoor 5–6 V-Panel: Quasi-Pulse-Mode, Power-Path (Last läuft vom Panel, Akku geschont), integriertes Reverse-Blocking (kein Nacht-Drain), 800 mA Ladestrom. |

## Alternativen (bewusst verworfen)

- **TP4056:** braucht stabile 5 V, Ruhestrom 1–2 mA + LED frisst das
  Sleep-Budget → verworfen (siehe `docs/research/solar-charger-lookup-2026-11-06.md`)
- **Ein Board für alles:** BQ25570 limitiert auf 100 mA-Ladestrom (Outdoor
  verschwendet Panel-Leistung); L6924D startet nicht bei 2 V Indoor.
- **Fertigmodule (Waveshare/DFRobot):** Waveshare (C) nicht verfügbar,
  BerryBase MPPT €8,80 als Fallback, aber kein Custom-PCB-Lernen. → Fallback
  dokumentiert, Eigenbau als Referenzprojekt gewählt.

## Konsequenzen

- Zwei BOMs, zwei Layouts — akzeptiert, da beide DRC-clean sind/sein werden.
- Die L6924D-Schaltung folgt dem ST-Datasheet-Referenzdesign
  (DocID11908 Rev 12); Abweichungen müssen in ADRs begründet werden.
- V1 des mini-Boards hatte ein fehlerhaftes Symbol (kein Induktor, kein
  OV-Schutz) — **Lektion: Referenzschaltung aus dem Datasheet ist Pflicht,
  keine Agent-Fantasie-Schaltungen.** V2 komplett gereworkt.

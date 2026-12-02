---
name: hw-research
description: "Hardware-Recherche-Workflow für dieses Repo: Datasheet → App Notes → YouTube-Transkripte → Web → Referenz-PCBs. Nutzt die skale-skills (fetch-url, web-search, youtube, vtd, pdf2mark). Use when ein neues Bauteil/Board/IC recherchiert wird oder eine Design-Entscheidung Belege braucht, bevor sie in die PRD geht."
metadata:
  version: "1.0.0"
---

# HW-Research — der Recherche-Workflow dieses Repos

Recherche vor Entscheidung (AGENTS.md Prinzip 1). Dieser Skill strukturiert sie.
**Reihenfolge:** Datasheet → App Notes → Referenz-PCBs → YouTube → Web → Inventur.

## Ablauf

### 1. Datasheet (Primärquelle — immer zuerst)

```bash
fetch-url "<hersteller-pdf-url>"   # nein — PDFs direkt laden:
curl -sL -o docs/datasheets/<name>.pdf "<url>"
pdf2mark docs/datasheets/<name>.pdf   # → docs/datasheets/md/<name>.pdf.md
```

- Gesucht: **Referenzschaltung** (Figure "application schematic") + **Table mit
  externen Bauteilen** + alle Formeln (Gl. N) für die Dimensionierung.
- Jede Zahl, die später im PRD/Board steht, braucht eine Formel- oder
  Tabellen-Referenz.

### 2. Application Notes (Hersteller-Design-Guides)

```bash
web-search "<hersteller> <chip> application note"
fetch-url "<st.com/anXXXX-seite>"     # AN-Nummer aus Datasheet-Fußnoten
```

- App Notes enthalten die **validierte Referenz-BOM** (Hersteller-Teilenummern)
  und gemessene Werte — stärker als jede eigene Ableitung.
- Beispiel-Flow: L6924D-Datasheet → AN4050 (STEVAL-ISV012V1) → BOM kreuzgeprüft.

### 3. Referenz-PCBs (Eval-Boards, Open-Source)

```bash
web-search "<chip> evaluation board schematic gerber"
web-search "site:github.com <chip> kicad solar charger"
```

- Eval-Board-Gerber + Schematics sind meist gratis (ST, TI) — kopierbar.
- Open-Source-Boards (PCBWay, GitHub) für Praxis-Lektionen (case-study-Style).

### 4. YouTube (Praxis-Tests, Gotchas)

```bash
youtube "<thema>" --captions --preset deep    # → docs/research/lists/<slug>.md
vtd transcript --list <slug>                   # Picks transkribieren
                                               # → docs/research/transcripts/
```

- Kanal-Empfehlungen: Andreas Spiess (Vergleichstests!), Julian Ilett, EEVblog.
- Wert liegt in **Messungen und Vergleichstabellen**, die man selbst nicht macht.
- Nach dem Transkribieren: **Kernpunkte** als Liste in die zugehörige
  `lists/<name>.md` schreiben (wie `solar-charger-inspiration.md`).

### 5. Web (Blogs, Foren, Shop-Checks)

```bash
web-search "<chip> gotchas problems"
fetch-url "<blog/foren-url>"
```

- Foren-Kommentare (Reddit, RNT) enthalten die **Feld-Fehler**, die Datenblätter
  verschweigen.
- Shop-Checks (Preis/Lagerstand) **mit Datum** — nach 3 Monaten veraltet.

### 6. Inventur (der Abschluss-Schritt)

Eine Notiz `docs/research/recherche-inventur-YYYY-MM-DD.md` schreiben:

1. **Was liegt vor** (Tabelle: Quelle → Inhalt → Status)
2. **Konsistenz-Check**: Dieselbe Größe aus 2+ Quellen verglichen
   (z. B. I_CHG aus Formel vs. Referenz-BOM) — Abweichungen klären
3. **Lücken-Liste**: offene Design-Fragen als L1…Ln — das ist der Input für die PRD

## Regeln

- Jede Zahl hat eine Quelle; Shop-Preise haben ein Datum.
- Transkripte und Listen gehören ins Repo (`docs/research/transcripts/`, `lists/`).
- Kein PRD ohne Inventur — die Lücken-Liste ist die PRD-Agenda.
- Sekundärquellen (Blogs) nur für Kontext; für Zahlen gilt die Primärquelle.

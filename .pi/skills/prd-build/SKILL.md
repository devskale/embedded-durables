---
name: prd-build
description: "Interaktive PRD-Session für Hardware-Boards: nimmt die Lücken-Liste (L1..Ln) aus der letzten recherche-inventur als Agenda und baut Frage für Frage die PRD ab. Use when nach einer Recherche-Inventur eine PRD für ein Board/Modul geschrieben werden soll."
metadata:
  version: "1.0.0"
---

# PRD-Build — interaktive PRD-Session

Voraussetzung: `docs/research/recherche-inventur-*.md` mit Lücken-Liste
(L1…Ln). Die Inventur ist die Agenda; **nichts wird entschieden, was nicht
auf der Lücken-Liste steht oder eine Quelle hat.**

## Ablauf

1. **Agenda vorstellen:** Lücken L1…Ln als nummerierte Liste + alle
   bereits quellenabgedeckten Festlegungen als "fix" markiert.
2. **Frage für Frage** (eine pro Nachricht):
   - Frage stellen mit Optionen (A/B/C) und **Empfehlung aus der Recherche**
     inkl. Quellenverweis
   - Nutzer entscheidet → Entscheidung + Begründung + Quelle notieren
   - Bei Mehrdeutigkeit: Rückfragen erlauben, aber nicht selbst entscheiden
3. **PRD schreiben** (`docs/specs/prd-<board>.md`) mit Template unten.
4. **ADR je Architektur-Entscheidung** (`docs/decisions/NNNN-*.md`) —
   die PRD referenziert die ADRs, wiederholt sie nicht.
5. **Verify-Gate:** `make verify` + Commit `prd: <board> (ADR-NNNN, ADR-NNNN)`.

## PRD-Template

```markdown
# PRD — <board-name>: <Ein-Satz-Beschreibung>

Stand: YYYY-MM-DD · Vorgänger: <vorgänger-spec> · Recherche: <inventur-datei>

## Vision
<Ein Absatz: Was ist das Board, wofür, für wen.>

## Input (aus übergeordneten Specs)
<Tabelle: Parameter | Wert | Quelle — nur verweis, keine neuen Zahlen>

## Muss-Anforderungen
<Nummeriert, testbar. Jede Anforderung trägt ihre Quelle in Klammern.>

## Soll-Anforderungen
<Nummeriert.>

## Nicht-Ziele
<Explizit — was bauen wir bewusst NICHT.>

## Abnahmekriterien
- [ ] ERC 0 Errors / DRC 0 Verletzungen
- [ ] BOM komplett mit LCSC + Preis + Datum
- [ ] Gerber + STEP + BOM exportiert
- [ ] <Board-spezifisch: Messungen, Formel-Checks>

## Entscheidungen (aus der Session)
| # | Frage | Entscheidung | Quelle/ADR |
|---|-------|---------------|------------|
```

## Regeln

- **Eine Frage pro Nachricht** — der Nutzer entscheidet, nicht der Agent.
- Empfehlungen sind erlaubt und erwünscht, aber immer mit Quellenverweis.
- Entscheidungen, die Architektur betreffen (IC-Wahl, Topologie, Chemie),
  werden zusätzlich als ADR fixiert.
- Zahlen, die nicht in der Recherche stehen, kommen nicht in die PRD —
  erst recherchieren (Skill `hw-research`), dann entscheiden.

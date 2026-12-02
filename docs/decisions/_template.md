# ADR-Template

```markdown
# ADR-NNNN: <Titel>

- **Status:** proposed | accepted | superseded by ADR-XXXX (Datum)
- **Kontext:** Welche Fragestellung / welcher Zwang führt zur Entscheidung?

## Entscheidung

<Die Entscheidung in einem Satz, dann Details.>

## Alternativen (bewusst verworfen)

- **Option X:** warum verworfen (mit Quelle aus docs/research/, falls vorhanden)

## Konsequenzen

- Was wird einfacher / schwerer / teurer?
- Welche Folge-ADRs oder Backlog-Issues ergeben sich?
```

## Regeln

1. **Nummer fortlaufend** (`0001-`, `0002-`, …), Dateiname: `NNNN-kebab-case.md`
2. **Eine Entscheidung pro ADR** — keine Sammel-ADRs
3. **Superseding:** altes ADR behalten, Status setzen, neues ADR verlinkt
4. Agents **lesen** ADRs vor Design-Arbeiten und **schreiben** welche für
   neue Entscheidungen — eine Entscheidung ohne ADR ist ein Bug
5. Quellen auf `docs/research/` verweisen, nicht auf externe URLs allein
   (die Recherche-Notiz hält den Kontext fest)

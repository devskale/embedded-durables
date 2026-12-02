# AGENTS.md — Wie Agents in diesem Repo arbeiten

Dieses Repo ist eine **Referenz für agentic Hardware-Entwicklung**. Agents sind
hier Entwicklungs-Partner, nicht Code-Generatoren. Die Regeln:

## Grundprinzipien

1. **Recherche vor Entscheidung.** Bevor eine Design-Entscheidung fällt, steht
   in `docs/research/` eine Notiz mit Quellen. Keine Entscheidung ohne Beleg.
2. **Entscheidungen sind ADRs.** Jede nicht-triviale Entscheidung (IC-Wahl,
   Zellchemie, Architektur) wird als ADR in `docs/decisions/NNNN-*.md`
   festgehalten. Agents **erben** ADRs — sie raten nicht neu, was schon
   entschieden wurde. Ein ADR wird nur durch ein neues ADR ersetzt.
3. **Verify-Gates statt Vertrauen.** Jede Änderung läuft durch `make verify`.
   Ein Agent behauptet nie "DRC ist clean" — er *führt den Check aus* und
   postet das Ergebnis. Gilt für PCB (DRC/ERC), Software (Selftests) und
   Daten (Schema-Validierung).
4. **Maschinenlesbar zuerst.** Bauteile: `pcb/bauteile-lib/components.json`
   (mit `schema.json`), nicht Freitext-Tabellen. Backlog: `BACKLOG.md`
   mit Checkboxen. Status-Änderungen = Commit.
5. **Konservativ bei Energie.** Alle Dimensionierungen rechnen mit dem
   Worst-Case (Wiener Winter, Worst-Fortnight), nie mit Jahresmitteln.
   Glättung nur in der Anzeige, nie in der Bemessung (PRD-Prinzip).
6. **Deutsch für Docs, Englisch für Code-Identifier.**

## Domain-Scopes & Definition of Done

| Domain | Verzeichnis | DoD (Verify-Gate) |
|--------|-------------|------------------|
| Recherche | `docs/research/` | Jede Zahl hat eine Quelle; Datum im Titel; `make verify` Link-Check |
| Specs/ADRs | `docs/specs/`, `docs/decisions/` | ADR-Template eingehalten; Status accepted/superseded gesetzt |
| PCB | `pcb/` | KiCad DRC **0 Verletzungen**; BOM mit LCSC-Nummern; Bauteile in `bauteile-lib` eingetragen; STEP exportiert |
| Firmware | `fw/` | Flash-Befehl dokumentiert; Power-Budget aktualisiert; kein Debug-Code im Main-Pfad |
| Software | `sw/` | `schaetzung.py` Selftest grün; API-Endpoints in `sw/pv/api/README.md` dokumentiert |
| CAD | `cad/` | STEP + Mindestens eine Render-Ansicht; Toleranzen (0,2 mm) dokumentiert |
| Application | `application/` | Deploy-Skript idempotent; systemd-Unit im Repo |

## Verify-Gates

```bash
make verify    # alles, non-zero exit bei Fehlschlag
```

- **Bauteile-Lib:** `components.json` validiert gegen `schema.json`
- **PV-Modell:** `schaetzung.py --selftest` (inkl. PVGIS-2020-Cross-Check)
- **DRC:** `pcb/*/drc_violations.json` muss `{"violations": []}` sein
  (Ergebnis-Dateien werden committed — CI prüft sie ohne KiCad-Installation)

## Was Agents NICHT tun

- Keine Änderungen an `docs/specs/prd.md` (Produkt-Owner entscheidet)
- Keine neuen Bauteile ohne Live-Shop-Check (Preis/Lager verifiziert, Datum)
- Keine "Verbesserungen" an dimensionierten Werten ohne neue Rechnung in
  `docs/research/` (jede Zahl muss herleitbar bleiben)
- Kein Merge ohne grünes `make verify`

## Backlog-Workflow

1. Issue aus `BACKLOG.md` wählen (Status: `[ ]` offen)
2. Recherche-Notiz schreiben, falls nötig
3. ADR schreiben, falls eine Entscheidung ansteht
4. Umsetzen, Verify-Gate ausführen
5. Checkbox setzen, Commit mit `ref: BACKLOG#<n>`

## MCP-Integration

`.pi/mcp.json` registriert den **KiCad MCP Server** (250 Tools: pcbnew,
ERC/DRC, JLCPCB-Sourcing). Agents nutzen ihn für PCB-Arbeiten statt
manuelle KiCad-Skripte. Andere Harnesses: gleiche Server-Definition in
deren MCP-Config übernehmen.

## Historie / Herkunft

Dieses Repo konsolidiert (Stand 2025-12): `~/code/embeddings/durables/`
(Recherche, Specs, PV-Pipeline), `~/code/embeddings/esp32s/` (KiCad, Firmware)
und `~/code/embeddeds/` (Tooling-Evaluationen). Alte Pfade sind Quellen,
nicht mehr Arbeitsverzeichnis.

## Recherche-Workflow (Skills)

Das Repo definiert den HW-Entwicklungs-Flow als **Projekt-Skills** (`.pi/skills/`):

| Skill | Wann | Was |
|-------|------|-----|
| `hw-research` | Vor jeder Design-Entscheidung | Datasheet → App Notes → Referenz-PCBs → YouTube → Web → Inventur. Nutzt die skale-skills (`fetch-url`, `web-search`, `youtube`, `vtd`, `pdf2mark`) |
| `prd-build` | Nach der Inventur | Interaktive PRD-Session: Lücken-Liste L1…Ln als Agenda, eine Frage pro Nachricht, Entscheidungen → PRD + ADRs |

Der Flow: **hw-research → Inventur (Lücken) → prd-build → Schematic → Layout →
Produktion** — jeder Schritt hat sein Verify-Gate. Das ist der Referenz-Teil
des Repos: der Prozess ist so abgebildet, dass ein Agent ihm folgen kann.

# embedded-durables

**Solar-powered ESP32 sensor nodes — von der Recherche bis zum Gehäuse.**

Ein Referenz-Projekt, das zeigt, wie man **agentic** (mit Coding-Agents als
Entwicklungs-Partnern) ein Embedded-Projekt plant, designt und baut:
Recherche → Spec → PCB → Firmware → Software → CAD/Casing → Deployment.

> **Produkt:** ESP32-C3 SuperMini Low-Duty-Sensor-Node, ganzjährig solar-autark
> (Panel + 1S Li-Ion + Charger). Ort: Wien. Bemessungsfall: Wiener Winter.

## Repo-Map

| Pfad | Inhalt | Status |
|------|--------|--------|
| `docs/research/` | ① **Design/Recherche** — Marktsichtung, Referenz-Designs, Physik (Panel-Größen, Power-Budget), Shop-Checks | ✅ abgeschlossen |
| `docs/specs/` | **Specs** — PRD, Goal/Erfolgskriterien, Batteriepack-Spec | ✅ v2 steht |
| `docs/decisions/` | **ADRs** (Architecture Decision Records) — das Entscheidungs-Gedächtnis | 🟡 wird geführt |
| `pcb/` | ② **PCB** — KiCad-Projekte + maschinenlesbare Bauteile-Lib | 🟡 mini DRC-clean, 1s in Arbeit |
| `fw/` | ③ **Firmware** — ESP32-C3 (MicroPython), CSI/Presence, Solar-Estimator | 🟡 Prototypen |
| `sw/` | ④ **Software** — PV-Pipeline (PVGIS/Open-Meteo), energie-api (FastAPI auf pi5) | ✅ läuft |
| `cad/` | ⑤ **CAD/Casing** — STEP-Modelle, Gehäuse | 🔴 offen |
| `application/` | ⑥ **Application** — Deployments (pi5), Use-Cases (Innenraum, Pool) | 🟡 |
| `tools/` | Verify-Skripte, Templates, MCP-Server-Config | 🟡 |
| `BACKLOG.md` | Issue-Backlog — Agents arbeiten Issues ab | 🟡 |

## Die drei Boards

| Projekt | IC | Zweck | Status |
|---------|----|-------|--------|
| `pcb/solar-charger-mini` | **BQ25570** | Indoor-Energy-Harvesting (startet ab 0,33 V), LiPo-Ladung | ✅ DRC-clean, Gerber+STEP+BOM exportiert |
| `pcb/solar-charger-1s` | **L6924D** | Outdoor 1S Li-Ion Solar-Charger (Power-Path, 800 mA) | 🟡 Schematic |
| `pcb/solar-8cm2-indoor` | BQ25570 | Minimal-Variante 8 cm² Indoor | 🟡 Gerber |

## Quickstart

```bash
make verify          # alle Gates: Bauteile-Schema, PV-Selftest, Links
make pv-forecast     # Solar-Ertrag Wien: 14 d Historie + 7 d Vorhersage
make pv-typical      # TMY-Statistiktag pro Monat
```

## Für Agents: `AGENTS.md` lesen

Agents (Claude Code, pi, Cursor, …) starten hier: **[AGENTS.md](AGENTS.md)** —
Regeln, Verify-Gates, ADR-Prozess, Domain-Scopes.

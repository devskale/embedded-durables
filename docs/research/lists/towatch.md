# To Watch / To Try

> Verifiziert 2026-12-01 via GitHub API (Stars, Sprache, letzter Push, Lizenz, archived).
> Relevanz-Filter: ☀️ = direkt relevant für solar-charger-1s · ★ = Stars.

## Tier 1 — Etabliert & gepflegt (hohe Relevanz)

- [**tscircuit**](https://github.com/tscircuit/tscircuit) — ★3104 · TS · MIT · push 2026-12-02
  Electronics als React-Code. Der etabliertste Player im "Code-as-PCB"-Space.
  ☀️ Alternative zu KiCad-Schematics für einfache Boards.

- [**Freerouting**](https://github.com/freerouting/freerouting) — ★2304 · Java · GPL-3.0 · push 2026-12-01
  Der Autorouter. Dient als Executor in fast jedem Agent-Stack (auch PCBRouteAgent vergleicht dagegen).
  ☀️ Für solar-charger-1s, wenn wir doch routen wollen.

- [**kicad-jlcpcb-tools**](https://github.com/Bouni/kicad-jlcpcb-tools) — ★2168 · Python · MIT · push 2026-11-27
  KiCad-Plugin: BOM + CPL für JLCPCB, LCSC-Part-Nummern direkt zuweisen, JLCPCB-Bestand abfragen.
  ☀️ Der letzte Schritt nach unserem Schematic — Bestellung vorbereiten.

## Tier 2 — Agentic KiCad-Stacks (aktiv, klein aber lebendig)

- [**Copperpour**](https://github.com/Copperpour/Copperpour) — ★57 · Rust · AGPL-3.0 · push 2026-12-01
  Open-Source AI-assisted PCB design für KiCad 10: Schematic, Layout, Routing, DRC.
  ☀️ Könnte unseren KiCad-MCP-Label-Bug umgehen — 297 Tools, KiCad 10 nativ.

- [**pcba-design-skills**](https://github.com/Keitark/pcba-design-skills) — ★69 · Python · MIT · push 2026-09-22
  Modular Skills für Claude Code/Codex: Produktplanung, Circuit-Review, Schematic-Humanisierung, PCB-Layout.
  ☀️ Skills-Ansatz wie bei uns — gut als Vorlage für eigene Skills.

- [**copper-kicad-mcp**](https://github.com/claynicholson/copper-kicad-mcp) — ★127 · Python · MIT · push 2026-11-17
  MCP-Server: schematic, LCSC-Parts, PCB-Routing, ERC/DRC, JLCPCB-Export — "real, orderable boards".
  ☀️ Der relevanteste MCP-Kandidat: deckt genau unsere Pipeline (Schematic→Parts→DRC→JLCPCB).

- [**kicad-copilot**](https://github.com/biosshot/kicad-copilot) — ★43 · TS · MIT · push 2026-11-25
  MCP-Server für KiCad: Schematic-Generierung, PCB-Placement, lokales Routing, Projekt-Automation.
  ☀️ Direkter Konkurrent zu unserem kicad-MCP — Testen, ob Labels sauber setzen kann.

- [**ltspice-llm**](https://github.com/antares-io-C/ltspice-llm) — ★23 · Python · GPL-3.0 · push 2026-11-20
  LTspice headless aus Python/LLMs: Simulation, .meas als JSON, Spec-Checks.
  ☀️ Simulation unseres Solar-Chargers (Ladekurve, Quasi-Pulse) vor dem Bestellen.

## Tier 3 — Neu & klein (beobachten)

- [**hardware-design-toolkit**](https://github.com/ctresb/hardware-design-toolkit) — ★19 · Python · MIT · push 2026-11-08
  Claude-Code-Skills: Idee → baubares Design mit echten Parts.

- [**claude-pcb-designer**](https://github.com/SPREsxm/claude-pcb-designer) — ★20 · Python · MIT · push 2026-09-13
  Agent Skill: PCB-Design, Review, deterministische Berechnungen, DFM, Fab-Release.

- [**KiSkill**](https://github.com/AvatarSD/KiSkill) — ★14 · Python · MIT · push 2026-10-18
  Headless Python-Engine + Agent-Skills: KiCad vollständig steuern, jeder Edit verifiziert.

- [**viaduct**](https://github.com/virajrungta/viaduct) — ★14 · Python · MIT · push 2026-11-23
  "Describe a circuit board, get a KiCad project ready to order" — Claude-Code-Plugin.

- [**claude-KiCad-pcb-designer-skill**](https://github.com/Novin3dp/claude-KiCad-pcb-designer-skill) — ★10 · Python · MIT · push 2026-11-06
  Python-Schematics, intelligentes Placement, Negotiated-Congestion-Autorouting.

- [**CircuitPilot**](https://github.com/Abdelhayali/CircuitPilot) — ★10 · JS · push 2026-12-02
  AI-assisted: Schematic, Placement/Routing, 3D-Gehäuse, Fab-Export.

- [**lamina**](https://github.com/meraworks/lamina) — ★8 · Rust · Apache-2.0 · push 2026-11-19
  PCB-Layout-Engine für AI-Agents: MCP-Tools, Live-2D/3D-Viewer, Autorouter.

## Kontext

- Original-Tweet: [Hoodie on X](https://x.com/HoodieFade_/status/2127857221048434820) — "17 repos, 100% free"
- SOTA-Dossier: `docs/md/agentic-pcb-design-sota-2026.md`
- Auffällig: Alle 17 Repos sind aktiv (keins archiviert, alle 2026 gepusht), aber Sterne verteilt —
  die etablierten Tools (tscircuit, Freerouting, jlcpcb-tools) haben Tausende, die Agent-Stacks 8–127.
  Der Stack ist jung (Median-Push: Nov 2026).

## Nächste Schritte (☀️-Kandidaten für solar-charger-1s)

1. **copper-kicad-mcp** klonen + testen: Schematic-Labels sauber? → umgeht unser MCP-Label-Problem?
2. **kicad-jlcpcb-tools**: nach Schematic-Fertigstellung BOM+CPL generieren
3. **ltspice-llm**: Ladekurve simulieren (Quasi-Pulse bei schwachem Panel verifizieren)
4. **Copperpour**: als Alternative zu unserem kicad-MCP evaluieren (KiCad 10, Rust, AGPL)

# CAD — Casing

| Modell | Für Board | Format | Status |
|--------|-----------|--------|--------|
| `casing/solar-charger-mini.step` | solar-charger-mini (76×31 mm) | STEP | Board-Export, Gehäuse offen (BACKLOG #2) |
| `casing/solar-8cm2-indoor.step` | solar-8cm2-indoor | STEP | Board-Export |

## Regeln (agentic)

- Gehäuse **parametrisch** in FreeCAD (Python-Script), damit Agents sie
  ändern können — keine Blackbox-STEP-Dateien als Quelle.
- STEP-Exporte der Boards sind Referenz-Geometrie; Gehäuse-Source liegt
  neben dem Export.
- Toleranz 0,2 mm (JLC-PCB-Standard) einrechnen; Steckerhöhen gegen
  `pcb/*/bom.csv` prüfen.

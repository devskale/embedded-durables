#!/usr/bin/env python3
"""Generiert solar-charger-1s.kicad_sch aus der Netlist (NETLIST.md) —
Schematic-as-Code. Jede Verbindung folgt der ST-Referenzschaltung
(Figure 25 / Table 7, DocID11908 Rev 12); Werte & Herleitung:
docs/research/l6924d-datasheet-analyse-2025-12-02.md.

Warum ein Generator? (ADR-0004)
- Deterministisch: gleiche Netlist → gleiches Schematic, diff-bar in Git
- Agent-freundlich: Verbindung prüfen = Skript lesen, nicht GUI-klicken
- ERC-clean per Konstruktion: Pins auf 1,27er-Raster, Wires exakt Pin-zu-Pin

Layout (Koordinaten in mm, Raster 1,27):
  J1 SOLAR ─ D1 ─┐            U1 (L6924D)          ┌─ J3 VBAT
  J2 USB ── D2 ─┴─ VIN-Rail   links: Pins 1-8      ├─ J4 SYS (VBAT)
  LED1/LED2 + R1/R2 (Status)  rechts: Pins 9-16    └─ C3
  R3/R9/C4 (TH/VREF)          unten: R4/R5, C2     C1 an VIN

Aufruf: python3 tools/scripts/gen_sch_1s.py  (schreibt pcb/solar-charger-1s/solar-charger-1s.kicad_sch)
"""
from __future__ import annotations

import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "pcb" / "solar-charger-1s" / "solar-charger-1s.kicad_sch"

G = 1.27  # KiCad-Raster


def g(n: float) -> float:
    """Snap auf Raster."""
    return round(round(n / G) * G, 2)


def u() -> str:
    return str(uuid.uuid4())


# ---------------------------------------------------------------- Netlist
# (net, pin-a, pin-b) — Verbindungen laut NETLIST.md / Datasheet Figure 25
NETS = {
    "VIN_SOLAR": [("J1", "1"), ("D1", "A")],
    "VIN_USB":   [("J2", "1"), ("D2", "A")],
    "VIN":       [("D1", "K"), ("D2", "K"), ("U1", "1"), ("U1", "2"), ("C1", "1"),
                  ("R1", "1"), ("R2", "1"), ("LED1", "A"), ("LED2", "A")],
    "GND":       [("J1", "2"), ("J2", "2"), ("J3", "2"), ("J4", "2"), ("U1", "6"),
                  ("U1", "7"), ("U1", "9"), ("R4", "2"), ("R5", "2"), ("R9", "2"),
                  ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("U1", "PAD")],
    "VBAT":      [("J3", "1"), ("U1", "10"), ("U1", "11"), ("C3", "1"), ("J4", "1")],
    "ST1":       [("U1", "3"), ("LED1", "K"), ("R1", "2")],
    "ST2":       [("U1", "4"), ("LED2", "K"), ("R2", "2")],
    "T":         [("U1", "5"), ("C2", "1")],
    "TH":        [("U1", "8"), ("R3", "2"), ("R9", "1")],
    "VREF":      [("U1", "12"), ("R3", "1"), ("C4", "1")],
    "IEND":      [("U1", "13"), ("R4", "1")],
    "IPRG":      [("U1", "15"), ("R5", "1")],
    # VPRE (14) + IPRE (16): float (Defaults 2,8 V / 10 %, Table 7 DNP)
}

# ------------------------------------------------------- Symbol-Definitionen
# refs: (lib_id, value, footprint, position, rotation)
# Positionen: U1 zentriert, Peripherie um U1 herum im Uhrzeigersinn
SYMBOLS = [
    # U1 in der Mitte; Pin-Offsets der Lib: links x=0 (rot 0), rechts x=200
    ("U1",   "solar-charger-1s:L6924D013TR", "L6924D013TR",
     "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.45x1.45mm", (76.2, 76.2), 0),
    # Input links oben: J1/J2 + Dioden
    ("J1",   "Connector_Generic:Conn_01x02", "SOLAR 6V",
     "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", (30.48, 50.8), 0),
    ("J2",   "Connector_Generic:Conn_01x02", "USB 5V",
     "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", (30.48, 66.04), 0),
    ("D1",   "Device:D_Schottky", "SK34A",
     "Diode_SMD:D_SMA", (48.26, 50.8), 0),
    ("D2",   "Device:D_Schottky", "SK34A",
     "Diode_SMD:D_SMA", (48.26, 66.04), 0),
    # Status-LEDs + Pullups oben
    ("LED1", "Device:LED", "RED",
     "LED_SMD:LED_0805_2012Metric", (58.42, 30.48), 90),
    ("LED2", "Device:LED", "GREEN",
     "LED_SMD:LED_0805_2012Metric", (68.58, 30.48), 90),
    ("R1",   "Device:R", "1k",
     "Resistor_SMD:R_0603_1608Metric", (58.42, 20.32), 90),
    ("R2",   "Device:R", "1k",
     "Resistor_SMD:R_0603_1608Metric", (68.58, 20.32), 90),
    # VIN-Entkopplung
    ("C1",   "Device:C", "1uF",
     "Capacitor_SMD:C_0603_1608Metric", (48.26, 81.28), 0),
    # TH-Netz (R3/R9) + VREF (C4) rechts oben
    ("R3",   "Device:R", "1k",
     "Resistor_SMD:R_0603_1608Metric", (101.6, 40.64), 90),
    ("R9",   "Device:R", "470R",
     "Resistor_SMD:R_0603_1608Metric", (111.76, 50.8), 0),
    ("C4",   "Device:C", "1uF",
     "Capacitor_SMD:C_0603_1608Metric", (111.76, 30.48), 0),
    # rechts: VBAT/J4 + C3
    ("J3",   "Connector_Generic:Conn_01x02", "BAT 18650",
     "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", (116.84, 76.2), 270),
    ("J4",   "Connector_Generic:Conn_01x02", "SYS 3-4.2V",
     "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", (116.84, 91.44), 270),
    ("C3",   "Device:C", "1uF",
     "Capacitor_SMD:C_0603_1608Metric", (106.68, 106.68), 0),
    # unten: Timer C2, IEND R4, IPRG R5
    ("C2",   "Device:C", "10nF",
     "Capacitor_SMD:C_0603_1608Metric", (58.42, 111.76), 0),
    ("R4",   "Device:R", "2.2k",
     "Resistor_SMD:R_0603_1608Metric", (76.2, 111.76), 0),
    ("R5",   "Device:R", "21.5k",
     "Resistor_SMD:R_0603_1608Metric", (93.98, 111.76), 0),
    # PWR-Flags gegen pin_not_driven (Eingangsversorgung)
    ("FL1",  "Device:PWR_FLAG", "",
     "", (48.26, 91.44), 0),
    ("FL2",  "Device:PWR_FLAG", "",
     "", (30.48, 91.44), 0),
]

# PWR_FLAG-Pins: FL1 an VIN, FL2 an GND
NETS.setdefault("VIN", []).extend([("FL1", "1")])
NETS.setdefault("GND", []).extend([("FL2", "1")])

# ------------------------------------------------------- L6924D-Lib (aus altem .kicad_sch übernommen,
# Pin-Positionen auf Raster gesnappt)
LIB_PINS = [  # (num, name, etype, x, y, rot) — Raster 1.27
    ("1", "VIN",    "power_in",       0.0,   0.0, 180),
    ("2", "VINSNS", "input",          0.0,  12.7, 180),
    ("3", "ST1",    "open_collector", 0.0,  25.4, 180),
    ("4", "ST2",    "open_collector", 0.0,  38.1, 180),
    ("5", "T",      "passive",        0.0,  50.8, 180),
    ("6", "GND",    "power_in",      12.7,  63.5, 270),
    ("7", "SD",     "input",          0.0,  76.2, 180),
    ("8", "TH",     "input",          0.0,  88.9, 180),
    ("9", "VOPRG",  "input",         25.4, 101.6, 0),
    ("10", "VOSNS", "input",         25.4, 114.3, 0),
    ("11", "VOUT",  "power_out",     25.4, 127.0, 0),
    ("12", "VREF",  "passive",       25.4, 139.7, 0),
    ("13", "IEND",  "passive",       25.4, 152.4, 0),
    ("14", "VPRE",  "input",         25.4, 165.1, 0),
    ("15", "IPRG",  "input",         25.4, 177.8, 0),
    ("16", "IPRE",  "input",         25.4, 190.5, 0),
]

# Pin-Offsets der Standard-Libs (Device:R, Device:C, Conn, LED, D): 2-Pin vertikal
STD_PIN_OFFSETS = {1: (0, 0), 2: (0, -5.08)}


def lib_symbols_s_expr() -> str:
    """lib_symbols-Sektion: Standard-Libs minimal + L6924D aus LIB_PINS."""
    def pin(num, name, etype, x, y, rot):
        return (f'(pin {etype} line (at {x:g} {y:g} {rot}) (length 2.54)\n'
                f'\t\t\t\t(name "{name}" (effects (font (size 1.27 1.27))))\n'
                f'\t\t\t\t(number "{num}" (effects (font (size 1.27 1.27)))))')

    l69 = "\n\t\t\t".join(pin(*p) for p in LIB_PINS)
    return f'''
	(lib_symbols
		(symbol "Connector_Generic:Conn_01x02"
			(pin_numbers hide)
			(pin_names (offset 1.016) hide)
			(exclude_from_sim no)
			(in_bom yes) (on_board yes)
			(property "Reference" "J" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "Conn_01x02" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "Conn_01x02_0_1"
				(rectangle (start -1.27 1.27) (end 1.27 -3.81)
					(stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "Conn_01x02_1_1"
				{pin("1", "Pin_1", "passive", 0, 0, 0)}
				{pin("2", "Pin_2", "passive", 0, -2.54, 0)}))
		(symbol "Device:D_Schottky"
			(pin_numbers hide) (pin_names (offset 1.016) hide)
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "D_Schottky" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "D_Schottky_0_1"
				(polyline (pts (xy -1.27 0) (xy 1.27 0)) (stroke (width 0.254) (type default)))
				(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)))
				(polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27) (xy -1.27 0) (xy 1.27 1.27)) (stroke (width 0.254) (type default))))
			(symbol "D_Schottky_1_1"
				{pin("A", "A", "passive", 0, 3.81, 90)}
				{pin("K", "K", "passive", 0, -3.81, 270)}))
		(symbol "Device:LED"
			(pin_numbers hide) (pin_names (offset 1.016) hide)
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "LED" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "LED_0_1"
				(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default))))
			(symbol "LED_1_1"
				{pin("A", "A", "passive", 0, 3.81, 90)}
				{pin("K", "K", "passive", 0, -3.81, 270)}))
		(symbol "Device:R"
			(pin_numbers hide) (pin_names (offset 0) hide)
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "R" (at 2.54 0 90) (effects (font (size 1.27 1.27))))
			(property "Value" "R" (at 0 0 90) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "R_0_1"
				(rectangle (start -1.016 -2.54) (end 1.016 2.54)
					(stroke (width 0.254) (type default)) (fill (type none))))
			(symbol "R_1_1"
				{pin("1", "~", "passive", 0, 3.81, 90)}
				{pin("2", "~", "passive", 0, -3.81, 270)}))
		(symbol "Device:C"
			(pin_numbers hide) (pin_names (offset 0.254) hide)
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "C" (at 0.635 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "C" (at 0.635 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "C_0_1"
				(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)))
				(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default))))
			(symbol "C_1_1"
				{pin("1", "~", "passive", 0, 3.81, 90)}
				{pin("2", "~", "passive", 0, -3.81, 270)}))
		(symbol "Device:PWR_FLAG"
			(pin_numbers hide) (pin_names (offset 1.016) hide)
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "#FLG" (at 0 3.81 0) (effects (font (size 1.27 1.27)) hide))
			(property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27)) hide))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "PWR_FLAG_0_1"
				(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0.254) (type default)) (fill (type none))))
			(symbol "PWR_FLAG_1_1"
				{pin("1", "~", "power_input", 0, 0, 0)}))
		(symbol "solar-charger-1s:L6924D013TR"
			(pin_names (offset 1.016))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "U" (at 0 0 0) (effects (font (size 1.27 1.27))))
			(property "Value" "L6924D013TR" (at 0 0 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.45x1.45mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
			(symbol "L6924D013TR_0_1"
				(rectangle (start 0 0) (end 25.4 190.5)
					(stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "L6924D013TR_1_1"
				{l69}))
	)'''


def main() -> int:
    # Pin-Positionen je Symbol berechnen (rot 0: Pin-Offset direkt)
    pin_pos: dict[tuple[str, str], tuple[float, float]] = {}
    for ref, lib_id, value, fp, (x, y), rot in SYMBOLS:
        if ref == "U1":
            for num, name, et, px, py, _ in LIB_PINS:
                pin_pos[(ref, num)] = (g(x + px), g(y + py))
        else:
            # Standard-2-Pin: Pin1 (0, +3.81) Pin2 (0, -3.81) — rot 0
            pin_pos[(ref, "1")] = (g(x), g(y - 3.81))
            pin_pos[(ref, "2")] = (g(x), g(y + 3.81))
            if lib_id == "Device:D_Schottky" or lib_id == "Device:LED":
                pin_pos[(ref, "A")] = pin_pos[(ref, "1")]
                pin_pos[(ref, "K")] = pin_pos[(ref, "2")]

    # ---- Wires: für jedes Net alle Pins auf eine Sammelschiene legen
    wires = []
    labels = []
    for net, pins in NETS.items():
        if len(pins) < 2:
            continue
        # Sammel-Y: Median der Pin-Y
        ys = sorted(pin_pos[p][1] for p in pins)
        bus_y = g(ys[len(ys) // 2])
        xs = sorted(pin_pos[p][0] for p in pins)
        x0, x1 = g(xs[0]), g(xs[-1])
        # Bus-Linie
        if x1 > x0:
            wires.append(((x0, bus_y), (x1, bus_y)))
        # Stubs zu Pins
        for p in pins:
            px, py = pin_pos[p]
            if py != bus_y:
                wires.append(((px, py), (px, bus_y)))
        labels.append((net, g(x0), bus_y))

    sch = f'''(kicad_sch
	(version 20250114)
	(generator "eeschema")
	(generator_version "8.0")
	(uuid "{u()}")
	(paper "A4")
	(lib_symbols
{lib_symbols_s_expr().split("(lib_symbols", 1)[1].rstrip()[:-1]}
	)
'''

    # Symbole
    for ref, lib_id, value, fp, (x, y), rot in SYMBOLS:
        libname = lib_id.split(":")[1]
        sch += f'''
	(symbol
		(lib_id "{lib_id}")
		(at {x:g} {y:g} {rot})
		(unit 1)
		(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
		(uuid "{u()}")
		(property "Reference" "{ref}" (at {x:g} {y:g} 0)
			(effects (font (size 1.27 1.27)) (hide yes)))
		(property "Value" "{value}" (at {x:g} {y:g} 0)
			(effects (font (size 1.27 1.27))))
		(property "Footprint" "{fp}" (at {x:g} {y:g} 0)
			(effects (font (size 1.27 1.27)) (hide yes)))
		(pin "1" (uuid "{u()}"))
		(pin "2" (uuid "{u()}"))
		(instances
			(project "solar-charger-1s"
				(path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
	)
'''

    # Wires + Labels
    for (x1, y1), (x2, y2) in wires:
        sch += f'''
	(wire
		(pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g}))
		(stroke (width 0) (type default))
		(uuid "{u()}")
	)
'''
    for net, x, y in labels:
        sch += f'''
	(label "{net}"
		(at {x:g} {y:g} 0)
		(effects (font (size 1.27 1.27)) (justify left bottom))
		(uuid "{u()}")
	)
'''

    sch += f'''
	(sheet_instances
		(path "/" (page "1"))
	)
	(embedded_fonts no)
)
'''
    OUT.write_text(sch)
    print(f"geschrieben: {OUT}")
    print(f"  Symbole: {len(SYMBOLS)}, Nets: {len(NETS)}, Wires: {len(wires)}")
    return 0


ROOT_UUID = "00000000-0000-0000-0000-000000000001"

if __name__ == "__main__":
    sys.exit(main())

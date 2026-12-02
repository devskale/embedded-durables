#!/usr/bin/env python3
"""Standort-Registry — definierte Orte für die Solarleistungsabschätzung.

Koordinaten in Dezimalgrad (N/E). Beliebige weitere Standorte gehen ohne
Eintrag direkt via `vorhersage.py --lat <breite> --lon <länge>` — die
Registry ist nur für feste, benannte Orte da.

CLI:
  python3 standorte.py          # Tabelle der definierten Standorte
"""
from __future__ import annotations

import argparse

STANDORTE: dict[str, tuple[float, float]] = {
    "wien":            (48.208, 16.373),
    "neusiedl-am-see": (47.947, 16.845),
}


def resolve(name: str) -> tuple[str, float, float]:
    """Name → (label, lat, lon). KeyError mit Hinweis auf definierte Namen."""
    try:
        lat, lon = STANDORTE[name.lower().strip()]
        return name.lower().strip(), lat, lon
    except KeyError:
        bekannt = ", ".join(sorted(STANDORTE))
        raise KeyError(f"unbekannter Standort '{name}' — definiert: {bekannt} "
                       f"(beliebig: --lat/--lon)") from None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="als JSON")
    args = ap.parse_args()
    if args.json:
        import json
        print(json.dumps(STANDORTE, indent=2))
        return
    print(f"{'Standort':<18} {'Breite':>8} {'Länge':>8}")
    print("-" * 36)
    for name, (lat, lon) in STANDORTE.items():
        print(f"{name:<18} {lat:>8.3f} {lon:>8.3f}")
    print("\nbeliebige Standorte: vorhersage.py --lat <breite> --lon <länge>")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Solar-Abschätzung für Low-Power-Projekte (ESP32, E-Paper, Akku-Puffer).

Berechnet:
  - Fläche pro Wp (moderne Mono/Poly)
  - Erwartete Leistung bei verschiedenen Lichttypen
  - Ladezeit / Akku-Puffer für Outdoor & Indoor
  - Betriebszeit für Deep-Sleep-Geräte (ESP32-C3 etc.)

Usage:
  python3 scripts/solar_estimator.py --wp 1.0 --scenario indoor_office
  python3 scripts/solar_estimator.py --wp 0.5 --scenario outdoor --battery 500
  python3 scripts/solar_estimator.py --area 100 --scenario calculator_cell
"""

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from typing import Optional


# ---------------------------------------------------------------------------
# Konstanten
# ---------------------------------------------------------------------------

STC_IRRADIANCE = 1000.0  # W/m² — Standard Test Conditions für Wp
LUX_TO_WPM2_APPROX = 0.0079  # sehr grobe Faustformel: 1 Lux ≈ 0.0079 W/m² (Sonnenlicht-Spektrum)
# Für Indoor-Licht (Leuchtstoff/LED) ist das Spektrum anders, daher nur Trend.

# Moderne Solarzellen: ca. 200–250 Wp/m² → 40–50 cm² pro Wp
CM2_PER_WP_MODERN = 45.0  # cm² pro Wp (Mittelwert moderne Module)
CM2_PER_WP_OLD = 80.0     # cm² pro Wp (ältere/niedrigereffiziente)

# ---------------------------------------------------------------------------
# Licht-Szenarien
# ---------------------------------------------------------------------------

@dataclass
class LightScenario:
    name: str
    irradiance_wpm2: float   # W/m²
    lux: Optional[float]
    description: str
    usable_fraction: float   # wie viel davon das Modul verwerten kann (0..1)

SCENARIOS = {
    "outdoor_direct": LightScenario(
        name="Outdoor direkte Sonne",
        irradiance_wpm2=1000.0,
        lux=None,
        description="Direkte Sonne, senkrecht, klarer Himmel",
        usable_fraction=0.85,
    ),
    "outdoor_cloudy": LightScenario(
        name="Outdoor bewölkt",
        irradiance_wpm2=150.0,
        lux=None,
        description="Bewölkter Tag, diffus",
        usable_fraction=0.75,
    ),
    "indoor_office": LightScenario(
        name="Indoor Büro",
        irradiance_wpm2=500.0 * LUX_TO_WPM2_APPROX,
        lux=500.0,
        description="Bürobeleuchtung ca. 500 Lux",
        usable_fraction=0.60,
    ),
    "indoor_living": LightScenario(
        name="Indoor Wohnzimmer",
        irradiance_wpm2=100.0 * LUX_TO_WPM2_APPROX,
        lux=100.0,
        description="Wohnzimmer ca. 100 Lux",
        usable_fraction=0.50,
    ),
    "indoor_dim": LightScenario(
        name="Indoor dunkel",
        irradiance_wpm2=30.0 * LUX_TO_WPM2_APPROX,
        lux=30.0,
        description="Flur / schlecht beleuchtet ca. 30 Lux",
        usable_fraction=0.40,
    ),
    "calculator_cell": LightScenario(
        name="Taschenrechner-Zelle (amorphous)",
        irradiance_wpm2=100.0 * LUX_TO_WPM2_APPROX,
        lux=100.0,
        description="Kleine Amorphzelle bei Zimmerlicht, nur µW-Bereich",
        usable_fraction=0.30,
    ),
}

# ---------------------------------------------------------------------------
# Laderegler / Harvesting-ICs
# ---------------------------------------------------------------------------

@dataclass
class Charger:
    name: str
    min_start_voltage: float  # V, ab wann der IC überhaupt startet
    efficiency: float         # 0..1, Wirkungsgrad Panel → Akku
    quiescent_uA: float       # Eigenverbrauch des Reglers im Sleep
    comment: str

CHARGERS = {
    "tp4056": Charger(
        name="TP4056 (klassisch)",
        min_start_voltage=4.5,
        efficiency=0.70,
        quiescent_uA=500.0,
        comment="Braucht stabile ~5V Input. Gut für Outdoor, schlecht für Indoor.",
    ),
    "bq25570": Charger(
        name="BQ25570 (Energy Harvesting)",
        min_start_voltage=0.33,
        efficiency=0.80,
        quiescent_uA=0.36,
        comment="Startet bei extrem niedriger Spannung. Ideal für Indoor.",
    ),
    "cn3791": Charger(
        name="CN3791 (Harvesting)",
        min_start_voltage=1.0,
        efficiency=0.75,
        quiescent_uA=5.0,
        comment="Mittelweg zwischen TP4056 und BQ25570.",
    ),
}

# ---------------------------------------------------------------------------
# Geräte-Profile (ESP32-C3 etc.)
# ---------------------------------------------------------------------------

@dataclass
class DeviceProfile:
    name: str
    sleep_uA: float           # Deep Sleep Strom
    active_mA: float          # Strom im Betrieb (Messung/Senden)
    active_s_per_day: float   # Sekunden pro Tag im Betrieb
    comment: str

DEVICE_PROFILES = {
    "esp32c3_deep_sleep": DeviceProfile(
        name="ESP32-C3 Deep Sleep",
        sleep_uA=10.0,
        active_mA=80.0,
        active_s_per_day=10.0,
        comment="10 µA Sleep, 80 mA aktiv, 10 s/Tag",
    ),
    "esp32c3_wifi_hourly": DeviceProfile(
        name="ESP32-C3 WiFi stündlich",
        sleep_uA=100.0,
        active_mA=120.0,
        active_s_per_day=60.0,
        comment="100 µA Sleep (WiFi an), 120 mA aktiv, 1 min/Tag",
    ),
    "epaper_thermometer": DeviceProfile(
        name="E-Paper Thermometer (15 min)",
        sleep_uA=10.0,
        active_mA=60.0,
        active_s_per_day=96 * 5.0,  # 96× alle 15 min, je 5 s Refresh
        comment="ESP32-C3 + SHT30 + E-Paper, alle 15 Min Refresh",
    ),
}

# ---------------------------------------------------------------------------
# Berechnungen
# ---------------------------------------------------------------------------

def wp_to_area(wp: float, cm2_per_wp: float = CM2_PER_WP_MODERN) -> float:
    """Wp → Fläche in cm²."""
    return wp * cm2_per_wp


def area_to_wp(area_cm2: float, cm2_per_wp: float = CM2_PER_WP_MODERN) -> float:
    """Fläche cm² → Wp."""
    return area_cm2 / cm2_per_wp


def module_power_w(wp: float, scenario: LightScenario, charger: Charger) -> float:
    """Erwartete elektrische Leistung am Akku in Watt."""
    # Brutto-Leistung des Moduls unter diesen Lichtbedingungen
    irradiance = scenario.irradiance_wpm2
    area_m2 = wp_to_area(wp) / 10000.0  # cm² → m²
    brute_w = irradiance * area_m2 * scenario.usable_fraction
    # Nach Laderegler
    net_w = brute_w * charger.efficiency
    return max(0.0, net_w)


def can_charge(charger: Charger, scenario: LightScenario, wp: float) -> bool:
    """Prüft grob, ob das Panel unter diesen Bedingungen genug Spannung liefert."""
    # Sehr vereinfacht: bei Outdoor fast immer, bei Indoor hängt es vom Modul ab.
    # Wir nutzen die irradiance als Proxy: unter ~0.1 W/m² ist es kritisch.
    if charger.name.startswith("TP4056"):
        return scenario.irradiance_wpm2 > 50.0  # braucht stabile 5V
    return True  # Harvesting-ICs starten auch bei sehr wenig Licht


def daily_wh(w_power: float, hours_per_day: float = 8.0) -> float:
    """Wh pro Tag bei gegebener Leistung und Lichtdauer."""
    return w_power * hours_per_day


def device_daily_mah(profile: DeviceProfile) -> float:
    """Täglicher Verbrauch des Geräts in mAh."""
    sleep_h = 24.0 - (profile.active_s_per_day / 3600.0)
    sleep_mah = (profile.sleep_uA / 1000.0) * sleep_h  # µA → mA
    active_mah = profile.active_mA * (profile.active_s_per_day / 3600.0)
    return sleep_mah + active_mah


def estimate(battery_mah: float, charge_ma: float, consumption_ma: float) -> dict:
    """Puffer-Berechnung."""
    net_ma = charge_ma - consumption_ma
    if net_ma > 0:
        days_to_full = battery_mah / net_ma
        sustainable = True
    else:
        days_to_full = float("inf")
        sustainable = False
    days_running_on_battery = battery_mah / consumption_ma if consumption_ma > 0 else float("inf")
    return {
        "net_charge_ma": round(net_ma, 3),
        "sustainable": sustainable,
        "days_to_full_from_empty": round(days_to_full, 2) if days_to_full != float("inf") else None,
        "days_on_battery_alone": round(days_running_on_battery, 2),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Solar-Abschätzung für Low-Power-Projekte")
    p.add_argument("--wp", type=float, default=1.0, help="Modul-Nennleistung in Wp (0.5–2.0)")
    p.add_argument("--area", type=float, default=None, help="Fläche in cm² (alternativ zu --wp)")
    p.add_argument("--scenario", choices=list(SCENARIOS.keys()), default="indoor_office",
                   help="Lichttyp")
    p.add_argument("--charger", choices=list(CHARGERS.keys()), default="bq25570",
                   help="Laderegler / Harvesting-IC")
    p.add_argument("--battery", type=float, default=500.0, help="Akku-Kapazität in mAh")
    p.add_argument("--device", choices=list(DEVICE_PROFILES.keys()), default="epaper_thermometer",
                   help="Geräte-Profil für Verbrauch")
    p.add_argument("--light-hours", type=float, default=8.0, help="Lichtstunden pro Tag")
    p.add_argument("--json", action="store_true", help="JSON-Output")
    return p


def run(args) -> dict:
    scenario = SCENARIOS[args.scenario]
    charger = CHARGERS[args.charger]
    device = DEVICE_PROFILES[args.device]

    # Fläche bestimmen
    if args.area is not None:
        area_cm2 = args.area
        wp = area_to_wp(area_cm2)
    else:
        wp = args.wp
        area_cm2 = wp_to_area(wp)

    # Leistung
    power_w = module_power_w(wp, scenario, charger)
    power_ma = power_w * 1000.0
    charge_ma_over_light_hours = daily_wh(power_w, args.light_hours) * 1000.0 / args.light_hours  # mA im Schnitt über Lichtzeit

    # Geräteverbrauch
    dev_mah_day = device_daily_mah(device)
    dev_ma_avg = dev_mah_day / 24.0

    # Puffer
    buffer = estimate(args.battery, charge_ma_over_light_hours, dev_ma_avg)

    # Kann geladen werden?
    charge_possible = can_charge(charger, scenario, wp)

    result = {
        "module": {
            "wp": round(wp, 3),
            "area_cm2": round(area_cm2, 1),
            "scenario": scenario.name,
            "irradiance_wpm2": round(scenario.irradiance_wpm2, 4),
            "usable_fraction": scenario.usable_fraction,
        },
        "charger": asdict(charger),
        "power": {
            "expected_w": round(power_w, 4),
            "expected_ma": round(power_ma, 3),
            "charge_possible": charge_possible,
            "charge_ma_avg_over_light_hours": round(charge_ma_over_light_hours, 3),
            "daily_wh": round(daily_wh(power_w, args.light_hours), 4),
            "daily_mah": round(daily_wh(power_w, args.light_hours) * 1000.0 / 3.7, 2),  # Wh → mAh bei 3,7V
        },
        "device": {
            "name": device.name,
            "consumption_mah_day": round(dev_mah_day, 3),
            "avg_ma": round(dev_ma_avg, 3),
            "comment": device.comment,
        },
        "battery": {
            "capacity_mah": args.battery,
            "buffer": buffer,
        },
        "light_hours_per_day": args.light_hours,
    }
    return result


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    result = run(args)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("=" * 60)
        print("SOLAR-ABSCHÄTZUNG")
        print("=" * 60)
        m = result["module"]
        print(f"\nModul: {m['wp']} Wp ≈ {m['area_cm2']} cm²")
        print(f"Szenario: {m['scenario']} ({m['irradiance_wpm2']} W/m²)")
        c = result["charger"]
        print(f"Laderegler: {c['name']} (Start ab {c['min_start_voltage']} V, η={c['efficiency']:.0%})")
        p = result["power"]
        print(f"\nErwartete Leistung: {p['expected_w']} W = {p['expected_ma']} mA")
        print(f"Laden möglich: {'JA' if p['charge_possible'] else 'NEIN'}")
        print(f"Ø Ladestrom über {args.light_hours} h Licht: {p['charge_ma_avg_over_light_hours']} mA")
        print(f"Energie pro Tag: {p['daily_wh']} Wh ≈ {p['daily_mah']} mAh (bei 3,7 V)")
        d = result["device"]
        print(f"\nGerät: {d['name']}")
        print(f"Verbrauch: {d['consumption_mah_day']} mAh/Tag (Ø {d['avg_ma']} mA)")
        b = result["battery"]
        buf = b["buffer"]
        print(f"\nAkku: {b['capacity_mah']} mAh")
        print(f"Netto-Ladestrom: {buf['net_charge_ma']} mA")
        print(f"Nachhaltig: {'JA' if buf['sustainable'] else 'NEIN'}")
        if buf["days_to_full_from_empty"] is not None:
            print(f"Tage bis voll (von leer): {buf['days_to_full_from_empty']}")
        print(f"Tage auf Akku allein: {buf['days_on_battery_alone']}")
        print("\n" + "=" * 60)


if __name__ == "__main__":
    main()

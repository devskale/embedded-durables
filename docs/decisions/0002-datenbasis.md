# ADR-0002: Datenbasis — PVGIS primär, Geosphere als Gegenprobe, Open-Meteo für Forecast

- **Status:** accepted (2025-12-02)
- **Kontext:** Die Solar-Dimensionierung braucht stündliche GHI-Daten.
  Welche Quelle(n) sind bemessungsrelevant, welche nur für die Anzeige?

## Entscheidung

| Zweck | Quelle | Rolle |
|-------|--------|-------|
| **Bemessung** (Worst-Fortnight, Winter) | **PVGIS v5.3** (SARAH2/3-Satellit), TMY + reale Jahre | Primär — Referenzstandard für Mitteleuropa |
| **Gegenprobe** | **Geosphere Station 5904** (Hohe Warte, echte Messung) | Plausibilitäts-Check, nicht Bemessung |
| **Betrieb/Forecast** | **Open-Meteo** (ERA5 + Forecast, past_days+forecast_days in einem Call) | Live-Betrieb, `vorhersage.py` |

## Begründung

- Cross-Validierung 2020: PVGIS vs. Hohe Warte = **−0,2 % Jahresabweichung**
  → PVGIS ist konsistent.
- Dezember: Station misst +41 % zu wenig (Sensorvereisung) → Station taugt
  nicht als Bemessungsgrundlage, nur als Grob-Check.
- TMY-Artefakt (Monate aus verschiedenen Jahren → physikalisch unmögliche
  Monats-Sprünge): für die **Anzeige** normalisiert, die **Rechnung** bleibt
  roh (PRD-Prinzip "Rauschen normalisieren, Auslegung roh").

## Konsequenzen

- `sw/pv/daten/` enthält TMY + 2019/2020/2023 als JSON mit dokumentiertem
  Schema (UTC-Stempel auf :0010 → beim Vergleich auf Datum+Stunde normalisieren).
- Die Ertragsfunktion `ertrag()` in `schaetzung.py` ist das **eine**
  Physik-Modell (η-Kette), quell-agnostisch — Firmware und API erben sie,
  keine Zweit-Implementierung.
- Neue Standorte über `standorte.py` (Registry), nicht hardcoded.

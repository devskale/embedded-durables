# ADR-0003: Forecast-Architektur — Gateway fetched, Nodes lauschen (Variante B)

- **Status:** accepted (2025-12-02)
- **Kontext:** Lastmodus „smart" soll proaktiv auf den Wetterforecast
  reagieren. Wer holt den Forecast — jeder Node selbst (A) oder ein
  Gateway broadcastet (B)?

## Entscheidung

**Variante B — Gateway fetched, broadcastet.**

```
Gateway (mains/L-Klasse) ── 1×/Tag Open-Meteo ──► "heute: X Wh erwartet"
                                    │
                                    └── ESP-NOW-Broadcast ins Lausch-Fenster aller Nodes
                                        (Payload ≤ 20 B: Wh-Erwartung + Konfidenz)
```

## Begründung

- Nodes bleiben beim Mini-Verbrauch: kein eigener HTTP-Connect
  (+0,5–1 s WiFi-Kosten pro Tag und Node).
- Ein Open-Meteo-Call für alle Nodes statt N Calls.
- Degrade-Pfad eingebaut: ohne Forecast fällt der Lastmodus auf das alte
  reaktive SoC-Staffel-Verhalten zurück (kein Regress).

## Konsequenzen

- Firmware braucht ein Lausch-Fenster-Handling im Wake-Zyklus.
- Abnahmekriterium: smart-v2 mit Forecast < Blackout-h als reaktiv-smart
  bei gleichem Setup, getestet am Dezember-Worstblock (TMY).
- Offen: Node-Integration (siehe `BACKLOG.md` #1).

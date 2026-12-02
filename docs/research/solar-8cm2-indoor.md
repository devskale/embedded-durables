# Solar 8 cm² Indoor — Akku-Ladestation (nur laden, nichts else)

Ziel: Ein kleines Solarmodul (8 cm² ≈ 0,18 Wp) lädt einen LiPo-Akku bei Zimmerlicht.
Kein ESP32, kein E-Paper, kein Code — nur Energie.

## Einkaufsliste

| # | Bauteil | Beispiel / Spezifikation | Preis ca. |
|---|---------|--------------------------|-----------|
| 1 | Solarmodul | 5 V, ~0,2 W, ca. 8 cm² (monokristallin oder amorp) | 3–5 € |
| 2 | Laderegler | **BQ25570** Energy-Harvesting-Board (Start ab 0,33 V) | 4–8 € |
| 3 | Akku | LiPo 3,7 V, 200–500 mAh, JST-Stecker | 3–5 € |
| 4 | Diode | Schottky 1N5819 (Rückstromschutz nachts) | 0,10 € |
| 5 | Kabel/Stecker | JST-PH 2-polig, Dupont-Kabel | 1–2 € |
| | **Gesamt** | | **~12–20 €** |

> **Warum BQ25570 und nicht TP4056?**  
> TP4056 braucht stabile ~5 V Input. Bei Zimmerlicht liefert ein 8-cm²-Modul oft nur 2–4 V — TP4056 startet nicht. BQ25570 startet bereits ab 0,33 V und ist für genau diesen Fall (Indoor, Mikrowatt) gemacht.

## Verdrahtung

```
   ☀️  SOLARMODUL 8 cm² (5 V)
        │
        ├─ (+) ───────────────┐
        │                     │
        │                   [1N5819]  ← Schottky-Diode (Richtungsweisend: Solar → BQ25570)
        │                     │
        ▼                     ▼
   VIN+ ─────────────────▶ BQ25570 ─────────────▶ BAT+ ────────▶ (+) LiPo-Akku
   VIN- ─────────────────▶ BQ25570 ─────────────▶ BAT- ────────▶ (-) LiPo-Akku
```

| Verbindung | Bedeutung |
|------------|-----------|
| Solar **+** → Diode → **BQ25570 VIN+** | Energieeingang |
| Solar **–** → **BQ25570 VIN–** / **GND** | Masse |
| **BQ25570 BAT+** → Akku **(+)** | Akku laden / puffer |
| **BQ25570 BAT–** → Akku **(–)** | Masse |

**Wichtig:** Nie das Solarmodul direkt an den Akku löten (Überladung, Brandgefahr). Immer über den Laderegler.

## Inbetriebnahme

1. **Erst Akku anschließen**, dann Solarmodul anschließen.  
   Der BQ25570 braucht manchmal einen „Cold Start“: Wenn nichts passiert, kurz Akku trennen und wieder anschließen.
2. **LED prüfen:** Viele BQ25570-Boards haben eine Charge-LED. Sie leuchtet, wenn geladen wird.
3. **Licht testen:** Modul unter eine Lampe oder ans Fenster halten. Bei 500 Lux (Büro) fließen ca. 1–2 mA — das reicht für Trickle-Ladung.

## Erwartung (8 cm², Indoor)

| Ort | Tagesertrag (ca.) | Was das bedeutet |
|-----|-------------------|------------------|
| Büro (500 Lux) | ~3 mAh | E-Paper-Thermometer (15 Min) ist knapp nachhaltig |
| Wohnzimmer (100 Lux) | ~0,5 mAh | Nur Puffer für extrem sparsame Geräte |
| Dunkel (30 Lux) | ~0,2 mAh | Akku hält Wochen, lädt kaum nach |

**Fazit:** 8 cm² indoor ist die **Untergrenze**. Es reicht für einen Akku-Puffer und sehr sparsame Verbraucher (Deep Sleep, kein WiFi). Für mehr brauchst du 20–50 cm².

## Nächster Schritt

Wenn der Akku geladen ist, kannst du den **ESP32-C3** direkt an **BAT+/BAT-** des BQ25570 hängen (3,7 V → ESP32 3,3V-Regler). Dann läuft dein Gerät autark.

Soll ich dir das ESP32-C3 + Deep-Sleep + E-Paper-Code-Gerüst dazu schreiben?

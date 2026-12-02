# Spec — Solar-Batteriepack für ESP32-C3 SuperMini Node

Stand: 2026-11-06 · Quelle der Zahlen: `power-budget.md`, `bedarf.md`, `panel-groessen.md`,
`solar-charger-lookup-2026-11-06.md`. Diese Spec beschreibt **das Batteriepack** (Panel + Lader +
Zelle + Box) für den **Use-Case 1** (externer Solar-Lader).

> **Use-Case 2 (Meshnology N39 / Heltec V4)** braucht **kein** eigenes Pack — integrierter Lader
> (1.25-2Pin, 4,7–6 V, ≤540 mA), nur ein 5–6 V-Panel. Hier nur Use-Case 1.

---

## 1. Zweck & Abgrenzung

Das Pack versorgt einen **ESP32-C3 SuperMini**-Low-Duty-Sensor-Node **ganzjährig selbsttragend**
aus Solar + Batterie — ohne Netz, ohne Nachladen von Hand. Es ist die **Energie-Schnittstelle**:
Panel rein, geregelte Spannung raus, Zelle als Puffer für Nacht/Schlechtwetter.

**Nicht-Ziele:** keine Custom-Fertigung, keine Firmware-Laststeuerung, kein MPPT-Regelungseingriff.
Das Pack ist ein fertiges, kaufbares Modul (Kriterium 3 in `goal.md`).

---

## 2. Lastprofil (Input, die treibende Zahl)

| Parameter | Wert | Quelle |
|---|---|---|
| MCU | ESP32-C3 SuperMini | `bedarf.md` |
| Betriebsspannung | 3,3 V | `power-budget.md` |
| Duty Cycle | Wake alle **10 min**, sendet **2 s** (WiFi) | `bedarf.md` |
| Ø-Strom | ~0,44–0,55 mA | `power-budget.md` |
| **Tagesbedarf** | **~0,044 Wh/Tag** (≈ 13,2 mAh/Tag) | `bedarf.md` |

> **Annahme:** Low-Duty-Node. Bei Always-on (24 mA) steigt der Bedarf auf 1,90 Wh/Tag — dann
> ändert sich die Panel-Größe massiv (siehe §5). Die Spec ist für den Low-Duty-Fall ausgelegt.

---

## 3. Komponenten (Kaufteile)

### 3.1 Solar-Lader (Charger) — Kern der Auswahl

| Kriterium | Soll | Warum |
|---|---|---|
| **Ruhestrom (Quiescent)** | **<2 mA** (ideal) | Frisst das Sleep-Budget. TP4056 mit ~1–2 mA + Charge-LED kann die gesamte Sleep-Bilanz ruinieren. |
| **MPPT** | ja | Holt im Schwachlicht (bewölkter Winter) deutlich mehr aus dem Panel. |
| **Zellentyp** | 1S Li-Ion/LiPo (3,7 V) bzw. 18650 | Der Waveshare (C) ist **3× 18650** → passt nicht für 1-Zellen-Node. |
| **Panel-Input** | 6–24 V (flexibel) oder 5 V (fixed MPPT) | Muss zum Panel passen (unsere Panels 5–6 V). |
| **Ausgang** | 5 V/1 A (reicht) oder 5 V/3 A (Reserve) | Für den SuperMini-5V-Pin. |
| **Battery-Protection** | Überladung/Entladung | Sicherheit, v. a. bei 18650 ohne eigene Schutzschaltung. |

**Empfohlene Charger (aus Lookup 2026-11-06, lagernd):**

| Rang | Charger | Preis | Lagerstand | Ruhestrom |
|---|---|---|---|---|
| **⭐ 1** | **BerryBase „Solar Power Mgmt 6V~24V"** | **€8,80** | ✅ lagernd (14 Stück) | **<2 mA** |
| **⭐ 2** | **Waveshare Solar Power Manager (D)** | **€12,90** | ✅ lagernd (100+ Stück) | **<2 mA** |
| 3 | DFRobot Solar Power Manager 5V (DFR0559) | $7,90 | ✅ lagernd (EU-Versand prüfen) | nicht angegeben |

> **Nicht wählen:** Waveshare (C) — 3× 18650 **und** Ruhestrom **<80 mA** (frisst Zelle im Sleep).
> TP4056 nur für Prototyp (kein MPPT, ~1–2 mA).

### 3.2 Solar-Panel

| Kriterium | Soll | Quelle |
|---|---|---|
| **Leistung** | **0,5–1 W** | `bedarf.md` / `panel-groessen.md` |
| Nennspannung | 5–6 V | passend zum Charger-Input |
| Abmessung | 0,5 W ≈ 55×70 mm · 1 W ≈ 90×90 mm | `panel-groessen.md` |

> **Empfehlung:** **1 W** (Handflächengröße) als Sicherheitsreserve. 0,5 W reicht für den gefixten
> Node auch im bewölkten Winter; 1 W deckt auch ungefixten Node + Reserve. Preis-Differenz minimal.

### 3.3 Batterie (Puffer)

| Kriterium | Soll | Quelle |
|---|---|---|
| **Zelltyp** | **18650 (2500 mAh)** oder LiPo 1S | `bedarf.md` |
| Kapazität | 2500 mAh | `bedarf.md` |
| **Autonomie ohne Sonne** | ~190 Tage | `bedarf.md` |

> **Batterie ist fast nur Nacht-/Wolkenpuffer** — massiv überdimensioniert für den Low-Duty-Node.
> Eine 18650 (2500 mAh) hält ~190 Tage ohne Sonne.

### 3.4 Box / Gehäuse

| Kriterium | Soll | Quelle |
|---|---|---|
| Dichtung | **IP65–IP68** | `system-diagramm.html` |
| Aufbau | **Panel außen auf Deckel**, Batterie + Lader innen | `system-diagramm.html` |
| Kabeldurchführung | Kabeltülle / PG-Verschraubung durch den Deckel | `system-diagramm.html` |
| Größe | ~85×58×33 bis 120×80×40 mm (je Option) | `system-diagramm.html` |

---

## 4. Verkabelung & Schnittstellen

```
[Solar-Panel 5–6V / 0,5–1W]  ──►  [Solar-Lader (MPPT)]  ──►  [Batterie 18650/LiPo 1S]
        (außen, Deckel)               (innen)                    (innen)
                                          │
                                          └──►  [ESP32-C3 SuperMini]
                                                 - 5V-Pin (über LDO) ODER
                                                 - 3V3-Pin direkt (LDO umgehen)
```

| Schnittstelle | Anschluss | Hinweis |
|---|---|---|
| **Panel → Lader** | DC-002-Buchse oder Schraubklemme | Waveshare D / BerryBase 6-24V |
| **Batterie → Lader** | Schraubklemme oder PH2.0-4P | 1S |
| **Lader → Node** | 5 V (USB-A / Pinheader) oder 3,3 V | siehe §5 LDO-Fix |
| **Panel → Box** | Kabeltülle/Verschraubung durch Deckel | IP65–68 |

---

## 5. Kritische Designentscheidungen (Gotchas)

1. **LDO-Fix (größter Einzel-Win):** Den SuperMini-**3V3-Pin direkt von der Zelle** speisen
   (3,0–4,2 V), statt 5V/VIN über den LDO. Der LDO zieht sonst auch im Deep-Sleep. Alternativ
   POW-LED **entfernen** (spart ~1 mA kontinuierlich).
   → Ohne diese Fixes: Board-Sleep ~1,5 mA statt ~43 µA → **4× mehr Verbrauch**.
2. **Ruhestrom des Chargers:** MPPT-Manager mit `<2 mA` wählen. Ein TP4056 (inkl. Charge-LED)
   kann das **gesamte Sleep-Budget** auffressen.
3. **Panel-Spannung:** 5 V-Panel droppt unter Last zu stark (v. a. bei Linear-Ladern wie bq24074). 
   6–7 V-Panel ist sicherer für den Charger. MPPT-Manager mit 6–24 V-Eingang sind hier am flexibelsten.
4. **Temperatur:** Li-Ion verliert unter Frost Ladeakzeptanz und Kapazität, lädt nicht unter 0 °C
   (relevant für `prd.md`-Auslegung). Für Außenbox: Froststunden mitbedenken.
5. **Batterie-Schutz:** Bei 18650 ohne eigene Schutzschaltung → Charger mit Battery-Protection
   (DFRobot V1.1, Waveshare D) verwenden.

---

## 6. Auslegungs-Check (Sommer/Winter, Wien)

Node-Bedarf 0,044 Wh/Tag. Panel-Ertrag = Nennleistung × Sonnenstunden × 60 %.

| Szenario | 0,5-W-Ertrag | 1-W-Ertrag | Bedarf | Bilanz |
|---|---|---|---|---|
| Sommer (8 h) | 2,40 Wh | 4,80 Wh | 0,044 Wh | ✅ 54×/109× |
| Winter (1,5 h) | 0,45 Wh | 0,90 Wh | 0,044 Wh | ✅ 10×/20× |
| Winter bewölkt (0,5 h) | 0,15 Wh | 0,30 Wh | 0,044 Wh | ✅ 3,4×/6,8× |

> **Selbst im bewölkten Winter** liefert ein 0,5-W-Panel noch ~3,4× den Tagesbedarf, ein 1-W-Panel
> ~6,8×. Die **Batterie ist der eigentliche Puffer** für längere Schlechtwetter-Perioden.

---

## 7. Empfohlene Konfiguration (TL;DR)

| Teil | Empfehlung | Preis |
|---|---|---|
| **Lader** | BerryBase „Solar Power Mgmt 6V~24V" (MPPT, <2 mA) | €8,80 |
| **Panel** | 1 W / 5–6 V (90×90 mm) | ~€3–6 |
| **Batterie** | 18650 (2500 mAh) + Halter | ~€5–7 |
| **Box** | IP65/68, Panel auf Deckel | ~€5–10 |
| **Node-Fix** | 3V3 direkt + POW-LED entfernen | — |
| **Gesamt** | | **~€22–31** |

> **Alternativ (mehr Panel-Flexibilität):** Waveshare Solar Power Manager (D), €12,90 (statt €8,80).
> **Prototyp-Budget:** TP4056 + 18650 (nicht MPPT) — nur zum Testen, nicht für Dauerbetrieb.

---

## 8. Quellen

- `durables/power-budget.md` — Stromverbrauch, LDO-Fix, Energy-Budget
- `durables/bedarf.md` — Verbrauchs-/Solar-Bedarf-Abschätzung, Batterie-Autonomie
- `durables/panel-groessen.md` — Panel-Abmessungen, „reicht 0,5 W?"
- `durables/solar-charger-lookup-2026-11-06.md` — Live-Preise/Lagerstand der Charger (2026-11-06)
- `durables/system-diagramm.html` — Box-Aufbau (Schnitt), Schnittstellen
- `durables/goal.md` — Erfolgskriterien (kaufbar, selbsttragend)

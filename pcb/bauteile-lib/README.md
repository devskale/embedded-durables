# Bauteile-Lib — Solar-Batteriepack

Strukturierte Bauteile-Bibliothek für das **Solar-Batteriepack** (Use-Case 1, ESP32-C3 SuperMini).
Daten live gefetcht am **2026-11-06** (Quelle: `solar-charger-lookup-2026-11-06.md`).

## Dateien

| Datei | Inhalt |
|---|---|
| `components.json` | **Maschinenlesbare** Bauteile-Daten (JSON, 36 Komponenten) |
| `schema.json` | JSON-Schema für `components.json` (Validierung) |
| `README.md` | Dieser Index (menschenlesbare Übersicht) |
| `../mini-solar-cells-2026-11-06.md` | **Technologie-Notiz** Mini-Solarzellen (Outdoor vs Indoor, was man bauen kann) |

## Kategorien

| Kategorie | Beschreibung |
|---|---|
| `solar_charger` | MPPT/Charger-Modul, das Panel + 1S-Zelle managt und geregelte Spannung ausgibt |
| `solar_panel` | 5–6 V Photovoltaik-Panel für kleine Nodes |
| `battery` | 1S Li-Ion/LiPo oder 18650 Pufferzelle |
| `enclosure` | IP65/68-Box für den Node (Panel auf Deckel) — noch nicht befüllt |
| `charger_ic` | Der eigentliche Lade-/MPPT-Chip (SMD) — verifiziert über JLCPCB/Mouser/DigiKey |

## Komponenten-Übersicht

### Solar-Lader (`solar_charger`)

| ID | Produkt | Zelle | MPPT | Out | Ruhestrom | Preis | Shop | Lagerstand | ⭐ |
|---|---|---|---|---|---|---|---|---|---|
| `berrybase-solar-mgmt-6-24v` | BerryBase Solar Power Mgmt 6V~24V | 1S Li | ✅ | 5V/1A | **<2 mA** | **€8,80** | BerryBase AT | lagernd (14) | ⭐ |
| `waveshare-solar-power-manager-d` | Waveshare Solar Power Manager (D) | 1S Li | ✅ | 5V/3A | **<2 mA** | **€12,90** | BerryBase AT | lagernd (100+) | ⭐ |
| `waveshare-solar-power-manager-c` | Waveshare Solar Power Manager (C) | **3×18650** | ✅ | 5V/3A | **<80 mA** | €18,90 | BerryBase AT | ❌ nicht verfügbar | ⚠️ |
| `dfrobot-solar-power-manager-5v` | DFRobot Solar Power Manager 5V | 1S Li | ✅ (fixed 5V) | 5V/1A | nicht geprüft | $7,90 | DFRobot | lagernd | |
| `adafruit-bq25185-5v-boost-6106` | Adafruit bq25185 + 5V Boost | 1S Li | ❌ | 5V/1A | nicht geprüft | $8,95 | Adafruit | In stock | |
| `adafruit-bq25185-5v-boost-eu` | Adafruit bq25185 + 5V Boost (EU) | 1S Li | ❌ | 5V/1A | nicht geprüft | €8,90 | BerryBase AT | ❌ nicht verfügbar | |
| `adafruit-bq25185-3v3-buck-eu` | Adafruit bq25185 + 3.3V Buck (EU) | 1S Li | ❌ | 3,3V | nicht geprüft | €9,60 | BerryBase AT | lagernd (84) | |
| `adafruit-universal-bq24074-4755` | Adafruit Universal bq24074 | 1S Li | ❌ (near-MPPT) | 4,4V | nicht geprüft | $14,95 | Adafruit | In stock | |
| `icstation-cn3791-mppt` | ICStation CN3791 MPPT | 1S Li | ✅ | — | nicht geprüft | $4,49 | ICStation | lagernd (Sale) | |

### Solar-Panel (`solar_panel`)

**Kleine Panels (superklein bis klein, 0,5–1,5 W) — neu 2026-11-06:**

| ID | Produkt | Größe | Leistung | V | Preis | Shop | Lagerstand |
|---|---|---|---|---|---|---|---|
| `berrybase-solarzelle-5v-150ma` | BerryBase Solarzelle 5V/150mA | 60×90mm | 0,75W | 5V | **€2,80** | BerryBase AT | lagernd (100+) |
| `seeed-0-5w-55x70` | Seeed 0.5W 55×70 | 70×55×3mm | 0,5W | 5,5V | $1,95 | Seeed | — |
| `reichelt-seeed-solar-0-5w` | Reichelt SEEED 0,5W | 70×55×3mm | 0,55W | 5,5V | **€3,13** | Reichelt AT | — |
| `reichelt-seeed-solar-1-0w` | Reichelt SEEED 1,0W | 100×80×2,5mm | 0,94W | 5,5V | **€6,25** | Reichelt AT | — |
| `seeed-1w-80x100` | Seeed 1W 80×100 | 100×80×2,5mm | 1W | 5,5V | $3,95 | Seeed | — |
| `seeed-1-5w-81x137` | Seeed 1.5W 81×137 | 137×81×2,5mm | 1,5W | 5,5V | $5,95 | Seeed | — |
| `amazon-mini-solarpanel-80x45` | Amazon Mini 80×45 (5 Stk) | 80×45mm | 0,5W | 5V | €7,04 (€1,41/Stk) | Amazon | — |
| `berrybase-solar-panel-165x135-usb` | BerryBase 165×135 USB | 165×135mm | ~1W | 5V | **€8,90** | BerryBase AT | lagernd (47) |
| `adafruit-voltaic-p124-1-2w` | Adafruit Voltaic P124 | 113×66×2,6mm | 1,2W | 5V | **€23,90** | BerryBase AT | lagernd (10) |

**Größere Panels (Referenz):**

| ID | Produkt | Spannung | Leistung | Preis | Shop | Lagerstand |
|---|---|---|---|---|---|---|
| `berrybase-6v-5w-panel` | Waveshare Solar Panel 6V/5W | 6V | 5W | €12,90 | BerryBase AT | lagernd |
| `berrybase-5v5v-6w-panel` | Waveshare Monocrystalline 5.5V/6W | 5,5V | 6W | €19,90 | BerryBase AT | lagernd |
| `adafruit-6v-2w-panel-5366` | Adafruit 6V 2W ETFE | 6V | 2W | $20,95 | Adafruit | In stock |
| `adafruit-5v-5w-panel-5367` | Adafruit 5V 5W ETFE | 5V | 5W | $34,95 | Adafruit | In stock |

### Batterie (`battery`)

| ID | Produkt | Zelle | Preis | Shop | Lagerstand |
|---|---|---|---|---|---|
| `adafruit-lipo-2200mah-1781` | Adafruit Li-Ion 3.7V 2200mAh | 1S | $9,95 | Adafruit | In stock |
| `berrybase-18650-holder-67594` | 18650-Halter mit Kabel | 1×18650 | — | BerryBase AT | lagernd |

### Gehäuse (`enclosure`)

> Noch nicht befüllt. Empfehlung aus `system-diagramm.html`: IP65/68-Box, Panel auf Deckel,
> Kabeltülle/PG-Verschraubung. Größe ~85×58×33 bis 120×80×40 mm.

---

## Wichtige Auswahlregeln (Gotchas)

1. **Ruhestrom <2 mA** ist das K.O.-Kriterium für einen Sleep-Node. Der Waveshare (C) mit `<80 mA`
   ist **ungeeignet** — er frisst die Zelle im Deep-Sleep.
2. **MPPT** holt im Schwachlicht (bewölkter Winter) deutlich mehr aus dem Panel. TP4056/TC4056 = nein.
3. **1S-Zelle** (LiPo/18650). Der Waveshare (C) ist **3× 18650** → passt nicht für 1-Zellen-Node.
4. **Panel-Spannung:** 6–24 V-Eingang (Manager) ist am flexibelsten. 5 V-Panel droppt unter Last
   (v. a. bei Linear-Ladern wie bq24074 → 6–7 V Panel empfohlen).
5. **LDO-Fix:** 3V3-Pin direkt von der Zelle speisen + POW-LED entfernen (spart ~1 mA kontinuierlich).

## Empfohlene Konfiguration (aus `solar-batterypack-spec-2026-11-06.md`)

| Teil | Empfehlung | Preis |
|---|---|---|
| Lader | **BerryBase „Solar Power Mgmt 6V~24V"** (MPPT, <2 mA) | €8,80 |
| Panel | 1 W / 5–6 V (90×90 mm) | ~€3–6 |
| Batterie | 18650 (2500 mAh) + Halter | ~€5–7 |
| Box | IP65/68 | ~€5–10 |
| **Gesamt** | | **~€22–31** |

---

## Validierung

```bash
python3 -c "import json; d=json.load(open('durables/bauteile-lib/components.json')); print(len(d['components']), 'Komponenten')"
```

> Die JSON-Daten sind maschinenlesbar und können später von der `modell/`-Simulation
> (Panel × Zelle × Charger) eingelesen werden.

## Quellen

- `solar-charger-lookup-2026-11-06.md` — Live-Preise/Lagerstand (2026-11-06)
- `solar-batterypack-spec-2026-11-06.md` — Spec des Solar-Batteriepacks
- `system-diagramm.html` — Box-Aufbau, Schnittstellen
- `panel-groessen.md` — Panel-Abmessungen
- **Kleine Panels (2026-11-06):** BerryBase Solarzelle 5V/150mA; Seeed 0.5W/1W/1.5W; Reichelt SEEED 0.5W/1W; Amazon Mini 80×45; Adafruit Voltaic P124

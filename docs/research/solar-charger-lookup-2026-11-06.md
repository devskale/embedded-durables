# Solar-Lader / Solar-Power-Manager Lookup (2026-11-06)

Live-Recherche (fetch-url/web-search) am **2026-11-06**. Preise + Lagerstand nur, was wirklich
geholt wurde; sonst „nicht geprüft". Zwei Use-Cases:

1. **ESP32-C3 SuperMini** (3,3 V, LiPo 1S / 18650) → braucht **externen** Solar-Lader (Panel 5–6 V).
2. **Meshnology N39 / Heltec V4** → hat **integrierten** Solar-Lader (1.25-2Pin Port, 4,7–6 V, ≤540 mA)
   → braucht **NUR ein Panel**, kein Charger.

---

## 1. TL;DR-Empfehlung

### Use-Case 1 — ESP32-C3 SuperMini (externer Lader nötig)

| Empfehlung | Warum | Preis (2026-11-06) |
|---|---|---|
| **⭐ BerryBase „Solar Power Management Modul 6V~24V"** | MPPT, **Ruhestrom <2 mA** (wichtig für Sleep-Budget!), 5 V/1 A out, **lagernd** | **€8,80** (Sofort verfügbar, 14 Stück) |
| **⭐ Waveshare Solar Power Manager (D)** | MPPT, 5 V/3 A, sehr flexibler Panel-Eingang (6–24 V), **lagernd** | **€12,90** (BerryBase, 100+ Stück) |
| **DFRobot Solar Power Manager 5V (DFR0559)** | MPPT (fixed 5 V), 5 V/1 A, Single-Cell, günstig | **$7,90** (DFRobot, lagernd; EU-Versand zu prüfen) |

> **Empfehlung:** Für einen C3-Node mit 1× 18650/LiPo ist das **BerryBase 6–24V-Modul (€8,80)** der
> beste Kompromiss — MPPT + **<2 mA Ruhestrom** + lagernd in AT. Wer mehr Panel-Flexibilität und
> 5 V/3 A will, nimmt den **Waveshare (D) (€12,90)**. Beide liefern 5 V → SuperMini **5V-Pin**
> (bzw. 3V3 direkt von der Zelle, um den LDO zu umgehen — siehe Gotchas).

### Use-Case 2 — Meshnology N39 / Heltec V4 (kein Charger nötig)

> **Kein externer Lader kaufen.** Der integrierte Solar-Port (1.25-2Pin, 4,7–6 V, ≤540 mA) lädt die
> Zelle direkt. **Nur ein 5–6 V Panel** anschließen. Panel-Größenverweis: `durables/panel-groessen.md`
> (0,5 W reicht für gefixten Node, 1 W als Sicherheitsreserve). Achtung: V4 ist stromhungriger als V3 —
> für kleine Zellen ggf. ungeeignet (Community-Hinweis, siehe `reference-heltec-solar.md`).

---

## 2. Vergleichstabelle

| Produkt | Zelle | Panel-Input | MPPT | Zusatz-Features | Preis € | Shop | Lagerstand (2026-11-06) | URL |
|---|---|---|---|---|---|---|---|---|
| **BerryBase Solar Power Mgmt 6V~24V** | 3,7 V Li (1S) | 6–24 V | ✅ | 5 V/1 A out, USB-A, **Ruhestrom <2 mA** | **€8,80** | BerryBase AT | ✅ lagernd (14 Stück) | [Link](https://www.berrybase.at/solar-power-management-modul-fuer-6v~24v-solar-panel) |
| **Waveshare Solar Power Manager (D)** | 3,7 V Li (1S) | 6–24 V | ✅ | 5 V/3 A out, Type-C, Multi-Protection, **Ruhestrom <2 mA** | **€12,90** | BerryBase AT | ✅ lagernd (100+ Stück) | [Link](https://www.berrybase.at/en/waveshare-solar-power-manager-module-d-5v-3a-output-mppt-usb-type-c-for-6v-24v-solar-panels) |
| **Waveshare Solar Power Manager (C)** | **3× 18650** | 6–24 V | ✅ | 5 V/3 A out, Type-C, MPPT-SET-Schalter, **Ruhestrom <80 mA** | **€18,90** | BerryBase AT | ❌ **Currently not available** (war 10-21 lagernd) | [Link](https://www.berrybase.at/en/waveshare-solar-power-manager-c-5v-3a-mppt-usb-c-fuer-6v-24v-solarpanels-3x-18650-batteriehalter) |
| **DFRobot Solar Power Manager 5V (DFR0559)** | 3,7 V Li (1S) | 5 V (fixed MPPT) | ✅ (fixed 5 V) | 5 V/1 A out, 900 mA charge, Battery-Protection | **$7,90** | DFRobot | ✅ lagernd (Add to Cart) | [Link](https://www.dfrobot.com/product-1712.html) |
| **Adafruit bq25185 + 5V Boost (#6106)** | Li-Ion 1S (≥500 mAh) | 5–18 V (DC/Solar) | ❌ (kein MPPT, Power-Path) | 5 V/1 A Boost (TPS61023), 1 A charge | **$8,95** | Adafruit | ✅ In stock | [Link](https://www.adafruit.com/product/6106) |
| **Adafruit bq25185 + 5V Boost (#6106, EU)** | Li-Ion 1S (≥500 mAh) | 5–18 V | ❌ | wie oben | **€8,90** | BerryBase AT | ❌ **Currently not available** | [Link](https://www.berrybase.at/en/adafruit-bq25185-ladegeraet-spannungswandler-fuer-akkus-ab-500mah-jst-ph-2-pin-usb-dc-solar-5v-1a) |
| **Adafruit bq25185 + 3.3V Buck (EU)** | Li-Ion 1S | 5–18 V | ❌ | 3,3 V Buck out, 1 A charge | **€9,60** | BerryBase AT | ✅ lagernd (84 Stück) | [Link](https://www.berrybase.at/en/adafruit-bq25185-usb-dc-solar-charging-board-3.3v-buck-board-5-18v-input-1a-charging-current) |
| **Adafruit Universal USB/DC/Solar (bq24074, #4755)** | Li-Ion/LiPo 1S (3,7/4,2 V) | 6–10 V | ❌ (near-MPPT, Auto-Current-Tracking) | Load-Sharing, bis 1,5 A, 3,7/4,2 V out | **$14,95** | Adafruit | ✅ In stock | [Link](https://www.adafruit.com/product/4755) |

### Neue Kandidaten (nicht vorher im Repo)

| Produkt | Zelle | Panel-Input | MPPT | Zusatz-Features | Preis € | Shop | Lagerstand | URL |
|---|---|---|---|---|---|---|---|---|
| **BerryBase Solar Power Mgmt 6V~24V** | 3,7 V Li (1S) | 6–24 V | ✅ | 5 V/1 A, Ruhestrom <2 mA | **€8,80** | BerryBase AT | ✅ lagernd | [Link](https://www.berrybase.at/solar-power-management-modul-fuer-6v~24v-solar-panel) |
| **ICStation CN3791 MPPT Solar Charger** | Single-Cell Li-Ion | 6 V | ✅ (CN3791) | 4× JST/PH2.0 Ports | **$4,49** | ICStation | ✅ (Sale) | [Link](https://www.icstation.com/cn3791-charging-mppt-solar-power-panels-lithium-battery-charging-module-p-15791.html) |

> **Reichelt:** Die Reichelt-Solar-Laderegler-Kategorie ist für **12/24 V Blei-Akkus** (PWM/MPPT),
> nicht für kleine Li-Ion/LiPo-Nodes — **nicht geeignet** (geprüft, keine passende 3,7-V-Lösung).
> Reichelt führt aber Adafruit-Entwicklerboards (z. B. Adafruit 390, USB/DC/Solar).

---

## 3. Gotchas (Ruhestrom = K.O.-Kriterium für Sleep-Budget)

- **TP4056/TC4056 (Klassiker):** **kein MPPT**, braucht ≥5 V Input (verliert Effizienz im Schwachlicht).
  Ruhestrom ~1–2 mA (inkl. Charge-LED) kann das **gesamte Sleep-Budget** fressen. Nur für Prototyp.
- **Waveshare Solar Power Manager (C):** BerryBase nennt **Ruhestrom <80 mA** (!) — deutlich höher als
  die <8 mA auf der Waveshare-Seite. **Für einen Low-Duty-Sleep-Node ungeeignet** (frisst die Zelle).
- **Waveshare Solar Power Manager (D):** **Ruhestrom <2 mA** (Waveshare-Spec) — gut für Sleep.
- **BerryBase 6V~24V Modul:** **Max. Ruhestrom <2 mA** — gut für Sleep-Budget.
- **Adafruit bq25185 (#6106):** Power-Path (kein echtes MPPT), **6h-Sicherheits-Timeout** auf dem Chip
  (Laden stoppt nach 6h ohne Unterbrechung). Ruhestrom nicht auf Produktseite angegeben → **nicht geprüft**.
- **Adafruit bq24074 (#4755):** Linear-Lader (nicht schaltend) → **Spannung >6 V wird als Wärme verloren**;
  **6–7 V Panel empfohlen**, 5 V-Panel droppt zu stark. Kein echtes MPPT (aber Auto-Current-Tracking).
- **5 V-Output-Manager füttern den SuperMini-LDO**, der auch im Deep-Sleep Strom zieht → für maximale
  Effizienz **3V3-Pin direkt von der Zelle** speisen (LDO umgehen) und POW-LED entfernen (siehe
  `solar-batt-solutions.md`, `panel-groessen.md`).
- **Waveshare direkt:** „Add to Cart" auf der Produktseite, aber der shop-check (2026-10-21) meldete
  **backorder** für die ganze Familie → Waveshare-Direktverfügbarkeit **nicht eindeutig geprüft**;
  BerryBase (AT) ist der verlässliche Weg.

---

## 4. Quellen (jede Behauptung → Link)

**Waveshare**
- Solar Power Manager (D): https://www.waveshare.com/solar-power-manager-d.htm — Specs (MPPT, 5 V/3 A, `<2 mA`), Preis `$11.99–12.99`
- Solar Power Manager (C): https://www.waveshare.com/solar-power-manager-c.htm — Preis `$19.99` (Staffel `$18.63` ab 4+)

**BerryBase (AT) — Live-Preise/Lagerstand**
- 6V~24V Modul (€8,80, 14 Stück): https://www.berrybase.at/solar-power-management-modul-fuer-6v~24v-solar-panel
- Manager D (€12,90, 100+ Stück): https://www.berrybase.at/en/waveshare-solar-power-manager-module-d-5v-3a-output-mppt-usb-type-c-for-6v-24v-solar-panels
- Manager C (€18,90, **Currently not available**): https://www.berrybase.at/en/waveshare-solar-power-manager-c-5v-3a-mppt-usb-c-fuer-6v-24v-solarpanels-3x-18650-batteriehalter
- Adafruit bq25185 5V Boost (€8,90, **not available**): https://www.berrybase.at/en/adafruit-bq25185-ladegeraet-spannungswandler-fuer-akkus-ab-500mah-jst-ph-2-pin-usb-dc-solar-5v-1a
- Adafruit bq25185 3.3V Buck (€9,60, 84 Stück): https://www.berrybase.at/en/adafruit-bq25185-usb-dc-solar-charging-board-3.3v-buck-board-5-18v-input-1a-charging-current

**DFRobot**
- Solar Power Manager 5V (DFR0559, $7,90): https://www.dfrobot.com/product-1712.html

**Adafruit**
- bq25185 + 5V Boost (#6106, $8,95, In stock): https://www.adafruit.com/product/6106
- Universal USB/DC/Solar bq24074 (#4755, $14,95, In stock): https://www.adafruit.com/product/4755
- bq25185 Tutorial: https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board/overview

**ICStation (neuer Kandidat)**
- CN3791 MPPT Solar Charger ($4,49): https://www.icstation.com/cn3791-charging-mppt-solar-power-panels-lithium-battery-charging-module-p-15791.html

**AliExpress (generische CN-Module — Such-URLs, Preise nicht geprüft)**
- TP4056+Boost: https://www.aliexpress.com/w/wholesale-tp4056-boost-solar.html
- CN3791 MPPT: https://www.aliexpress.com/w/wholesale-cn3791-mppt-solar-charger.html
- BQ25895: https://www.aliexpress.com/w/wholesale-bq25895-solar-charger.html
- BQ25185-Board: https://www.aliexpress.com/w/wholesale-bq25185.html

**Reichelt (nicht geeignet für Li-Ion-Nodes)**
- Solar-Laderegler-Kategorie (12/24 V Blei): https://www.reichelt.at/at/de/shop/kategorie/solartechnik-9465
- Adafruit 390 (USB/DC/Solar): https://www.reichelt.at/at/de/shop/produkt/entwicklerboards_-_ladegeraet_fuer_li-ion_lipo_akkus_usb_dc_sol-235495

**Heltec (Use-Case 2 / Infrastruktur)**
- MeshSolar (Preis nicht auf Produktseite): https://heltec.org/project/meshsolar/
- WiFi LoRa 32 V4 (integrierter Solar-Port 4,7–6 V): https://heltec.org/project/wifi-lora-32-v4/
- Referenz-Datei im Repo: `durables/reference-heltec-solar.md`

---

## Hinweis auf bestehende Repo-Notizen
- `durables/solar-batt-solutions.md` — Tier 1/2/3-Kategorisierung, BQ25570 als Nano-Harvester
- `durables/ready-made-solutions.md` — SN1 Solar Node, PowerFeather V2
- `durables/shop-check-2026-10-21.md` — früherer Shop-Check (Waveshare C €18,90 lagernd → **jetzt nicht verfügbar**)
- `durables/panel-groessen.md` — Panel-Größen für Use-Case 2 (N39/V4)
- `durables/reference-heltec-solar.md` — Heltec MeshSolar/V4/CubeCell-Details

# Mini-Solarzellen — Technologien & was man bauen kann (2026-11-06)

Recherche zu **superkleinen Solarzellen** (Taschenrechner-/Mini-Größe) für ESP32-Nodes.
Fokus: **welche Technologie gibt es** und **was kann man damit letztendlich bauen**.
Preise spielen hier keine Rolle (Alibaba hat die besten) — es geht um die Physik.

---

## 1. Die Zell-Technologien im Überblick

| Technologie | Effizienz | Flexibel? | Indoor/Schwachlicht | Typische Anwendung |
|---|---|---|---|---|
| **Monokristallin** (mono-Si) | 15–22 % (bis 24 %) | nein (rigid) | schlecht | Outdoor, beste Effizienz pro cm² |
| **Polykristallin** (poly-Si) | 14–17 % (neu >20 %) | nein | schlecht | Outdoor, günstig |
| **Dünnschicht amorph** (a-Si) | 7–15 % | **ja** | **gut** (beste Indoor-Leistung) | Taschenrechner, Indoor-Harvesting |
| **CIGS** (Kupfer-Indium-Gallium-Selenid) | bis 22,4 % (Lab) | **ja** | gut | Flexible Panels, Space |
| **CdTe** | bis 22,1 % (Lab) | teils | mittel | Dünnschicht-Module |
| **Organisch / OPV** (Dye-Sensitized, DSSC) | 38 % (Indoor-Lux!) | **ja** | **hervorragend** (bei 1000/500/200 Lux) | Indoor-IoT, Sensorik |
| **Perovskit** | hoch (steil steigend) | ja | gut | Forschung, Zukunft |

### Kern-Erkenntnis: Outdoor vs. Indoor ist der entscheidende Split

- **Outdoor (Sonne):** Monokristallin > Polykristallin > Dünnschicht. Beste Effizienz pro cm².
- **Indoor (Raumlicht, 200–500 Lux):** **Amorph / OPV / Dye-Sensitized sind deutlich besser** —
  sie sind genau dafür optimiert. Poly-Si verliert im Raumlicht stark.
  → Für **Innenraum-Nodes** (Zimmer, Schuppen) ist eine **Dünnschicht/OPV-Zelle** die richtige Wahl,
  nicht die klassische Outdoor-Zelle.

---

## 2. Konkrete Zellen, die es zu kaufen gibt (Technologie + Nutzen)

| Zelle | Tech | V | mA | W | Größe | Wozu gut |
|---|---|---|---|---|---|---|
| **Gikfun 5V/80mA Kit** | Mono | **5V** | 80 | 0,4 | 56×56 | **5V direkt → kein Boost nötig**, direkt an TP4056/MPPT. Kit mit Ladern. |
| **SUNYIMA 2V/160mA** | Mono | 2V | 160 | 0,32 | 50×50 | Taschenrechner-Größe, braucht Boost für 3,3/5V |
| **sourcing map 2V/60mA** | Poly | 2V | 60 | 0,12 | 30×36 | Winzig (Taschenrechner), nur Mini-Last |
| **sourcing map 2V/150mA** | Poly | 2V | 150 | 0,3 | 60×60 | Postkarten-Größe, braucht Boost |
| **MECCANIXITY 2V/150mA** | Poly | 2V | 150 | 0,3 | 60×60 | Postkarten-Größe, braucht Boost |
| **DFRobot Photonic Thin-Film** | Dünnschicht | **3,8V** | 147 | **0,418 @500 Lux** | 71,5×60×0,2 | **Indoor-Harvesting!** 35 µW @50 Lux, flexibel, 0,2mm |

---

## 3. Was kann man damit letztendlich bauen?

### Die entscheidende Zahl: Leistung bei realem Licht

Eine Mini-Zelle liefert **nicht** ihre Nennleistung, sondern nur bei **voller Sonne**.
Real (bei 500 Lux Raumlicht oder bewölkt) fällt die Leistung dramatisch:

| Zelle | Nennleistung (volle Sonne) | Real im Raum (500 Lux) | Real bewölkt |
|---|---|---|---|
| 0,3 W (2V/150mA) | 0,3 W | ~0,02–0,05 W | ~0,05 W |
| 0,4 W (5V/80mA) | 0,4 W | ~0,03–0,06 W | ~0,06 W |
| **DFRobot Photonic (Indoor)** | — | **0,418 W @500 Lux** | — |

### Was du damit treiben kannst (3 Stufen)

**Stufe 1 — Direktversorgung (ohne Batterie):** Nur sehr kleine, kontinuierliche Lasten.
- LCD/OLED-Display (µA-Bereich), ein Sensor, ein LED.
- **Nicht:** ESP32 im WLAN-Senden (braucht 260–325 mA Peak).

**Stufe 2 — Ladung einer Pufferzelle (das realistische Szenario):**
Mini-Zelle lädt tagsüber eine kleine Batterie, der ESP32 läuft aus der Batterie.
- **0,3–0,4 W Zelle + 18650/LiPo** → Low-Duty-Node (Wake alle 10 min, sendet 2 s).
- Rechnung aus `bedarf.md`: 0,044 Wh/Tag Bedarf. Eine 0,3 W Zelle liefert im Winter
  (1,5 h Sonne) ~0,45 Wh → **>10× Reserve**. Selbst 0,5 W reicht im bewölkten Winter.
- **Das ist der Use-Case 1** (externer Lader) — die Mini-Zelle ersetzt das große Panel.

**Stufe 3 — Indoor-Harvesting (Raumlicht, kein Fenster):**
Nur mit **Dünnschicht/OPV** sinnvoll. Die DFRobot Photonic liefert 418 µW @500 Lux.
- Reicht für einen **sehr niedrigen Duty-Cycle** (Wake alle 1 h, nur BLE, kein WLAN).
- Braucht einen **Nano-Harvester** (BQ25570, Iq 488 nA) + Supercap/LiPo.
- **Nicht:** WLAN-Senden, hohe Duty-Cycles.

### Konkrete Bau-Varianten

| Variante | Zelle | Lader | Batterie | Was läuft |
|---|---|---|---|---|
| **A: Outdoor Mini-Node** | 0,4 W 5V (Gikfun) | TP4056/MPPT | 18650 | Low-Duty-Sensor, WLAN, ganzjährig |
| **B: Outdoor Mini, 5V direkt** | 0,4 W 5V (Gikfun) | MPPT | 18650 | Wie A, kein Boost nötig |
| **C: Indoor-Harvesting** | DFRobot Photonic (Dünnschicht) | BQ25570 | LiPo/Supercap | Sehr niedriger Duty-Cycle, BLE |
| **D: Taschenrechner-Größe** | 2V/60mA | Boost+TP4056 | kleine LiPo | Mini-Last, Prototyp |

---

## 4. Gotchas

1. **Nennleistung ≠ reale Leistung.** Mini-Zellen liefern ihre Watt-Zahl nur bei voller Sonne.
   Bei Raumlicht (500 Lux) sind es ~10–15 % davon.
2. **2V-Zellen brauchen einen Boost** (auf 3,3 V/5 V). Das kostet Effizienz und Quiescent-Strom.
   → **5V-Zellen (Gikfun 0,4 W) sind einfacher**, direkt an TP4056/MPPT.
3. **Indoor ≠ Outdoor.** Für Innenraum: Dünnschicht/OPV (DFRobot Photonic). Für Draußen: Mono/Poly.
4. **Iq der Zelle ist kein Thema** (Zellen haben keinen Ruhestrom), aber **der Lader** hat einen —
   bei Indoor-Harvesting ist der BQ25570 (Iq 488 nA) Pflicht, sonst frisst der Lader die Ernte.
5. **Mini-Zelle + WLAN-Senden geht nicht direkt** — der Peak (260–325 mA) übersteigt jede Mini-Zelle.
   Immer über eine Pufferzelle laufen.

---

## 6. Alibaba-Such-URLs (Live-verifiziert 2026-11-06)

> Alibaba hat die besten Preise (Preis hier egal). Diese Such-URLs sind **live geprüft** —
> sie öffnen die Showroom-/Kategorie-Seiten mit den passenden Zellen. Preise/Lagerstand dort
> **nicht verifiziert** (AliExpress/Alibaba-Scraper werden captcha-blockiert, siehe `shop-check-2026-10-21.md`).

### Outdoor-Mini (Mono, 5V direkt — Use-Case 1)

| Suchbegriff | Alibaba-URL | Wofür |
|---|---|---|
| **mini-solar-panel-monocrystalline-5v** | https://www.alibaba.com/showroom/mini-solar-panel-monocrystalline-5v.html | Mono, 5V, klein — direkt an TP4056/MPPT |
| **small-solar-panel-5v-1w** | https://www.alibaba.com/showroom/small-solar-panel-5v-1w.html | 1W, 5V — Handflächengröße, Reserve |
| **mini-solar-cell-5v** | https://www.alibaba.com/showroom/mini-solar-cell-5v.html | 5V-Zellen allgemein |

### Indoor-Harvesting (Dünnschicht/amorph — Use-Case 3)

| Suchbegriff | Alibaba-URL | Wofür |
|---|---|---|
| **indoor-amorphous-solar-cells** | https://www.alibaba.com/showroom/indoor-amorphous-solar-cells.html | Amorphe Indoor-Zellen (Raumlicht) |
| **5v-thin-solar-cell** | https://www.alibaba.com/showroom/5v-thin-solar-cell.html | Dünnschicht, 5V, flexibel |

### Generisch (Breite Auswahl)

| Suchbegriff | Alibaba-URL | Wofür |
|---|---|---|
| **solar-panels** (Kategorie) | https://www.alibaba.com/category/solar-panels_201272588.html | Alle Solarpanels |

> **Tipp:** Für die beste Auswahl die Suchbegriffe kombinieren, z. B.
> `https://www.alibaba.com/showroom/mini-solar-panel-monocrystalline-5v.html`
> und dann nach **Abmessung** (kleinste zuerst) und **V** (5V) filtern.

---

## 7. Quellen

- Mono/Poly/Thin-Film-Vergleich: https://www.anernstore.com/blogs/diy-solar-guides/solar-mono-poly-thin-film-efficiency
- Indoor-Photovoltaik (amorph, OPV, DSSC): https://www.sciencedirect.com/science/article/pii/S2211285524006803
- DFRobot Photonic Thin-Film (Indoor, 418 µW @500 Lux): https://www.dfrobot.com/product-2858.html
- Gikfun 5V/80mA Kit (mono, 0,4 W): https://www.amazon.com/-/de/dp/B0GWQJHSY9
- SUNYIMA 2V/160mA (mono): https://www.amazon.com/-/de/dp/B087TK7T7T
- Bauteile-Lib: `durables/bauteile-lib/components.json` (Mini-Zellen als `solar_panel`)
- `durables/bedarf.md` (Energie-Budget), `durables/panel-groessen.md` (Panel-Größen)

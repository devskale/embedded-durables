# PV-Modul-Größen — reicht 0,5 W?

## Reale Panel-Abmessungen (5V)

| Leistung | Abmessung | Quelle |
|----------|-----------|--------|
| **0,5 W** (100 mA) | **55×70 mm** | Seeed Studio (0.5W 55×70) |
| 0,5 W | 100×50 mm | custom-solar-panel WSL-C003 |
| **1 W** (200 mA) | **90×90 mm** | WSL Solar (90×90×4,5 mm) |
| 1 W | **107×61 mm** | hopesunsolar / Amazon.de |
| 1 W | 100×80 mm | custom-solar-panel WSL-C004 |
| 2 W | 176×86 mm | custom-solar-panel WSL-C006 |
| 5 W | ~200×130 mm | typisch |

**Größenvergleich:** 0,5 W ≈ Kreditkarte (85×55), 1 W ≈ Handfläche, 2 W ≈ Smartphone.

## Reicht 0,5 W? — Rechnung (gefixter Node, 0,044 Wh/Tag)

Ertrag = 0,5 W × Sonnenstunden × 60 % Wirkungsgrad.

| Szenario | Ertrag/Tag | Bedarf | Bilanz |
|----------|-----------|--------|--------|
| Sommer (8 h) | 2,400 Wh | 0,044 Wh | **+2,36 Wh ✅** |
| Winter (1,5 h) | 0,450 Wh | 0,044 Wh | **+0,41 Wh ✅** |
| Winter bewölkt (0,5 h) | 0,150 Wh | 0,044 Wh | **+0,11 Wh ✅** |
| Extrem Dauergrau (0,2 h) | 0,060 Wh | 0,044 Wh | **+0,02 Wh ✅** |

**Antwort: Ja — 0,5 W reicht**, selbst im bewölkten Winter und sogar bei extremem Dauergrau, **wenn der Node fixiert ist**.

## ⚠️ Der Haken: ungefixter SuperMini

Ohne LED/LDO-Fix zieht das Board ~1,5 mA im Sleep → **0,163 Wh/Tag** statt 0,044:

| Szenario | 0,5-W-Ertrag | Bedarf (ungefixt) | Bilanz |
|----------|-------------|-------------------|--------|
| Sommer | 2,400 Wh | 0,163 Wh | ✅ |
| Winter | 0,450 Wh | 0,163 Wh | ✅ |
| **Winter bewölkt** | 0,150 Wh | 0,163 Wh | **❌ Defizit** |

**Ohne Fix reicht 0,5 W im bewölkten Winter nicht.** Dann: 1-W-Panel nehmen (0,3 Wh bei 0,5 h → +0,14 Wh ✅).

## Fazit

| Situation | Empfehlung |
|-----------|-----------|
| Node gefixt (LED weg, 3V3 direkt) | **0,5 W (55×70 mm) reicht** — kreditkartengroß |
| Node ungefixt / Sicherheitsreserve | **1 W (90×90 oder 107×61 mm)** — handflächengroß |

**Preis-Differenz:** 0,5 W ≈ 2–4 €, 1 W ≈ 3–6 € — der Aufpreis für 1 W ist minimal. Bei Unsicherheit: **1 W nehmen**.

## Quellen
- Seeed Studio 0.5W 55×70: https://wiki.seeedstudio.com/0.5w_Solar_Panel_55x70/
- WSL Solar 5V 1W (90×90): https://www.wsl-solar.com/5v-1w-solar-panel.html
- custom-solar-panel 5V-Übersicht: https://custom-solar-panel.com/tag/5v-solar-panel/
- hopesunsolar 1W 107×61: https://hopesunsolar.en.made-in-china.com/

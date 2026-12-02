# Live-Shop-Check: Waveshare / Adafruit / Alibaba (2026-10-21)

Live abgegriffen (curl_cffi, siehe `apisniffer/experiments/spisniff/2026-10-21-hw-shops/`).
Frage: **"Gibt es einen fertig verpackten (boxed) 1×-18650-Solarlader?"**

**Kurzantwort: Nein — als fertiges boxed Produkt existiert das bei keinem der drei.**
Die engsten Treffer sind Bare-Boards (Adafruit, mit Snap-On-Gehäuse) bzw.
3×-18650-Manager (Waveshare, alles backorder).

## Waveshare — Solar Power Manager Familie (Stand 2026-10-21)

| Produkt | Batterie | Preis | Verfügbarkeit |
|---|---|---|---|
| **Solar Power Manager (C)** | **3× 18650** (nicht inkl.) | $18.63–19.99 | ❌ out of stock / backorder |
| Solar Power Manager (B) | fest verlöteter 10.000 mAh Li-Po | $22.63–23.99 | ❌ backorder |
| Solar Power Manager (D) | keine (nur Manager, 6–24 V Panel) | $11.99–12.99 | ❌ backorder |

- Der **(C)** ist die genaue Kategorie (18650-Halter + Solar-Eingang + Multi-Protection),
  aber **3 Zellen** statt 1 und aktuell **nicht lieferbar**.
- Panels separat: 5.5V/6W (Glas), 6V/5W, 18V/10W.
- Suchpfad: `https://www.waveshare.com/catalogsearch/result/?q=...` (Magento).
  ⚠️ `/search?q=` ist ein 404-Trap; "0 item(s)" im Header ist der **Warenkorb**, nicht das Suchergebnis.

## Adafruit — bq25185-Familie (Stand 2026-10-21)

| Produkt | ID | Preis | Verfügbarkeit |
|---|---|---|---|
| **bq25185 USB/DC/Solar Charger + 5V Boost** | 6106 | $8.95 | ✅ in stock |
| bq25185 USB/DC/Solar Charger + 3.3V Buck | 6092 | $8.95 | ✅ in stock |
| bq25185 Charger (nackt) | 6091 | $6.95 | ❌ out |
| Universal USB/DC/Solar Charger bq24074 | 4755 | $14.95 | ✅ in stock |
| **Snap-On Enclosure für bq25185** | 6126 / 6114 | $2.95 | ✅ in stock |
| Voltaic ETFE-Panels 2W / 5W / 10W | 5366/5367/5369 | $20.95–64.95 | ✅ in stock |

- Die bq25185-Boards laden **Single-Cell Li-Ion** — ein 18650-Halter dran = 1-Zellen-Solarlader.
- Mit Snap-On-Gehäuse ($2.95) ist das **fast "boxed"** — aber kein 18650-Holder on board,
  nichts Komplettes. ~$12 für Charger+Boost+Enclosure + Panel.
- USB/DC/Solar Charger Rev C (#390, $17.50) — der Klassiker, out of stock.

## Alibaba — geparkt

- Homepage offen (Tengine), aber **Suche → AliCaptcha Slider-Punish-Page**
  (`/sd/punish/`, Element `nc_1_n1z`).
- Rodney-Drag (synthetische Maus) wurde zurückgesetzt — Slider will echte
  Bewegungstrajektorie oder Session-Cookies.
- Genau die Nische (boxed 1×18650-Solarlader, ~$5–10) füllen sonst AliExpress/Alibaba-Anbieter.
- Nächster Versuch: echte eingeloggte Session (`surf`) oder Browser-Kontext fetch.

## Geizhals — der Twist (2026-10-21)

- **Transport:** Cloudflare **managed challenge** — curl/curl_cffi → 403 ("Sichere Verbindung
  wird überprüft"), rodney (System-Chrome) kommt durch. Suchpfad: `https://geizhals.at/?fs=<query>`.
  Rodney-Chrome stirbt allerdings bei jedem Reload (CF killt die Session) → pro Navigation
  neu starten.
- **Befund:** Waveshare direkt hat alles backorder, **aber BerryBase (AT) führt die
  Solar-Manager lagernd** — alles von einem Händler:

| Produkt | Geizhals-Preis | Händler | Status |
|---|---|---|---|
| **Solar Power Manager (C)** (3× 18650) | **€18,90** | berrybase.at | ✅ ab Lager |
| Solar Power Manager (D) (ohne Halter) | €14,80 | berrybase.at | ✅ |
| Solar Panel 6V/5W (3,5×1,35-Stecker) | €12,90 | berrybase.at | ✅ |
| Solar Panel 5.5V/6W (Glas, Ständer) | €19,90 | — | ✅ |
| Solar Panel 18V/10W (IP67) | €11,50–36,00 | — | ✅ |

- BerryBase: €5,95 Versand (Vorkasse/Kreditkarte/PayPal/EPS), Gratis ab €150,
  Lieferung nur innerhalb Österreichs, Firmensitz DE (Bewertung 2.7/5, 11 Reviews).
- **Komplett-Bestellung für den (C)-Pfad:** Manager C + 6V/5W-Panel = **€31,80 + €5,95 Versand**
  (dazu noch 3× 18650 Zellen, nicht inklusive).
- Bilder: `images/` (Manager C ×3, Manager D, 6V/5W-Panel).

## Einordnung in die Optionen

- **Tier B** (Manager-Modul + eigene Zelle): Waveshare (C) wäre der beste Fit, ist aber
  3× 18650 und backorder. Adafruit bq25185 + Boost + Enclosure ist die aktuell **kaufbare**
  Variante (~$12 + Panel + Zelle).
  **Update (Geizhals-Check):** Der (C) ist in Österreich über **BerryBase lagernd** (€18,90) —
  zusammen mit dem 6V/5W-Panel (€12,90) als Eine-Bestellung-Lösung: €31,80 + €5,95 Versand.
- **Tier A** (komplett boxed) bleibt bei SN1 Solar Node (Tindie) — die Lücke
  "boxed 1×18650 bei Waveshare/Adafruit/Alibaba" ist bestätigt offen.

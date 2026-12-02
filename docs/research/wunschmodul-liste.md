# Wunschmodul-Liste

> **Übersicht aller Wunschmodule.** Stand 2026-10-27.
> **Nichts festgelegt** — Präsenz-Technologie und Funk sind offene Entscheidungen (Entscheidungsmatrizen unten).
> Details in den Einzel-Dateien.

| # | Modul | Sensoren | Laufzeit | Status |
|---|-------|----------|----------|--------|
| 1 | **Innenraum** | Präsenz (mmWave) + Temperatur | ≥6 Mo Batterie (sonst USB) | ✅ **FINAL — Build unten** |
| 2 | **Aussenpool** | pH + Wassertemperatur | 1 Saison – 1 Jahr | Optionen offen |

---

## Anwendung Innenraum: **Zimmervermietung — „ist gerade jemand in der Wohnung?“**

> Kontext-Klärung 2026-10-27. Das ändert die Anforderungen:

| Konsequenz | Was das bedeutet |
|-----------|------------------|
| **Echtzeit statt Tagebuch** | Occupancy-State (jetzt besetzt/frei), nicht nur 1 Bit/Tag |
| **Kamera = NOGO** | In einer (Unter-)Miete rechtlich heikel + Vertrauens-killer. CSI/mmWave sind privacy-freundlich (kein Bild/Ton) |
| **Still-Erkennung nötig** | „Noch drin“ heißt: schläft/liest → PIR allein reicht nicht; mmWave-Still oder Ein/Aus-Zählen |
| **Platzierung** | Flur/Entrée = Flaschenhals: jeder Durchgang passiert dort |

**Empfohlene Architektur (Fusion in Home-Assistant):**
1. **Tür-Beam am Entrée** (DIY €22, €1,2 mAh/Tag) → Ein/Aus-Events
2. **mmWave-Still-Sensor** Flur/Wohnbereich (LD2410S-DIY oder **Meross MS605** fertig, €32, 3 J Batterie) → „noch da (schläft)“
3. HA-Occupancy-Logik: Tür-Event + Still-Bit → **„besetzt/frei“-State** → Heizung/Licht/Meldung

Ganzwohnung-Alternative (durch Wände, mains-powered): **TOMMY** oder **ESPectre** —
siehe `esp32-praesenz-projects.md`.

---

## Modul 1 — Innenraum

### ✅ FINALER BUILD — „Raum-Sensor“ (entschieden 2026-10-27)

> **Spez:** ESP32-DIY · Präsenz + Temp · **WiFi** · Batterie ≥6 Monate, sonst USB-Netzbetrieb.
> Präsenz = „ist gerade jemand im Raum?“ (Zimmervermietung, still-Erkennung nötig, PIR = NOGO).

| Teil | Wahl | Preis | Anmerkung |
|------|------|-------|-----------|
| **MCU** | **ESP32-C3 SuperMini** (POW-LED entfernen!) | ~€4–5 | WiFi 2,4 GHz; XIAO C3 als Upgrade (2–5 µA Sleep) |
| **Präsenz** | **LD2410S** (24-GHz-mmWave, **lautlos**) | ~€4–6 (Ali) | still + Bewegung + Mikro-Bewegung (Atmung); 6 m; UART **256000 Baud → Hardware-UART**; intern duty-gecycelt → nur **~0,1 mA Ø** |
| **Temp** | **DS18B20** (Wasserfest-Option für Außeneinsatz) | €2–2,70 | 1-Wire, 4,7-kΩ-Pull-up; SHT30/40 (~€5) falls Luftfeuchte gewünscht |
| **Batterie** | **18650 (2500 mAh)** + Halter | ~€5–7 | 2500/3,5 = **~2 Jahre** Laufzeit (Anforderung 180 Tage = 4× Reserve) |
| **Laden/Power** | TP4056, Batterie **direkt an 3V3** (LDO umgehen) | ~€1–3 | USB-C des SuperMini = Netz-Fallback: einstecken läuft es direkt |
| **Gehäuse** | kleine Box / 3D-Druck | ~€5 | mmWave braucht Kunststoff/Wandabstand — Metall abschirmend! |
| **Summe** | | **~€21–26** | |

**Verbrauch (LED entfernt):** LD2410S 0,1 mA + ESP32-Sleep 0,043 mA + Temp/WiFi ≈ **3,5 mAh/Tag** →
**1279 mAh/Jahr** → 18650: **~2,0 Jahre** ✅ (6-Mo-Ziel 4× übererfüllt; schon ein 500-mAh-LiPo hätte 8+ Mo).

**FW-Optionen:** **ESPHome** (HA-nativ, `ld2410`-Komponente existiert — schnellster Weg) oder Arduino/ESP-IDF.
Vorlage: `tobsch/ld2410` (wiederverwendbare C3-Config) — siehe `esp32-praesenz-projects.md`.

**Präsenz-Detektion — die 3 Ebenen (das fehlende Stück):**

1. **Sensor-Ebene (LD2410S):** sieht **einen Raum** (5–6 m Keil), still + bewegt + Mikro-Bewegung (Atmung).
   Outputs: moving-target-flag, static-target-flag, Distanz-Gates. Tuning nötig (Ventilator/Vorhänge = Bewegung).
2. **Raum-Zustand:** Sensor-Bit + **Hold-Timeout** (z. B. 15 min ohne „static present“ → frei).
   → „Besetzt“ hält auch, wenn Person kurz ins Bad (Keil verlässt) — der Timeout überbrückt.
3. **Wohnungs-Zustand („ist jemand da?“):** vier Architekturen, von einfach nach vollständig:

| Architektur | Wie | Abdeckung | Kosten | Risiko |
|-------------|-----|-----------|--------|--------|
| **A — 1 Sensor + Hold-Timeout** | ein LD2410S im Haupt-Aufenthaltsraum; Timeout hält Zustand über Bad-Gänge | Wohnraum + Zeitpuffer | 1× BOM (€21) | Person stundenlang nur in Nebenräumen → falsch „frei“ (Timeout abgelaufen) |
| **B — + Tür-Beam (Fusion)** | A + Ein/Aus-Zählung am Entrée; Ausgang + Timeout → frei, Eingang → besetzt | ganze Wohnung | +€10 (ToF/US-Burst) | Balkon-Türen ignorieren das Zählen; Doppeln-Zählen möglich |
| **C — mmWave pro Raum** | LD2410S je Raum, HA macht OR | vollständig | ~€21 × Räume | je Node Tuning; Batterie je Node 2 J ✅ |
| **D — WiFi-CSI ganze Wohnung** | ESPectre/TOMMY (ESP32-S3 + RPi/HA) | durch Wände, 1 System | ~€15–30 HW, mains | Tuning je Wohnung, mains nötig, „finicky“ |
| **E — Infrastruktur-Sensing (Strom + WC-Wasser)** | Puls-Wasserzähler (GSD8, 1 L/Impuls) + Strom-Clamp/PZEM-004T; Flush = Gold-Standard-Event | **ganze Wohnung, 0 Geräte im Wohnraum** | ~€25–50 DIY, mains am Kasten | Schlaf-Lücke (nichtstoß 8 h) → Hold; kein Raum-Bezug; Installations-Zugang nötig |
| **E2 — Technikraum-Wasserflow** | **YF-B1/FS400A-Turbine** (€8–15) am Wohnung-Hauptzweig + ESP32 (mains!) → **L/min + Dauer live** | ganze Wohnung, 0 Geräte im Wohnraum, **kein Batterie-Thema** (mains im Technikraum) | ~€15–20 DIY | Plumbing (T-Stück) ODER Zero-Plumbing: Puls-Ausgang des bestehenden GSD8 (1 Puls/L → Flow-Rate grob berechenbar); muss Wohnungszweig sein, nicht Gebäude-Hauptzweig (sonst Nachbarn mit drin) |

#### Flowmeter-Einkaufsliste (2026-10-27 Live-Check)

| Sensor | Wo | Preis | Specs | Bewertung |
|--------|----|-------|-------|-----------|
| **Seeed YF-B1** (G1/2″, 1–25 L/min) | **BerryBase** | **€6,90** | Hall, F≈7,5×Q(L/min) — hohe Pulsrate | ✅ **Empfehlung: eine Bestellung mit SuperMini + DS18B20** |
| **Seeed YF-B2** (G1/2″, Kupfergehäuse) | BerryBase | **€5,50** | 1–25 L/min, robuster | ✅ Alternative, gleiches Team |
| YF-B1 brass | TinyTronics (NL) | €6,00 | EU-Shop | ok, aber BerryBase deckt alles ab |
| YF-B1/B5 Varianten | Amazon.de | ~€10–15 | dritte Auflage | teurer als BerryBase |
| **FS400A G1″ DN25** (1–60 L/min) | AliExpress | **~€6–9** | 1-Zoll-DN25 — **für die Haus-Hauptleitung** | wenn Hauptleitung 1″ hat; 6–10 Tage aus CN |
| Puls-Wasserzähler (GSD8-I/MTKD-N, 1 L/Impuls) | energie-zaehler.com/Spewa/idealo | ~€25–98 EU (zertifiziert), Ali ~€12–20 | reed/induktiv, passiv | Zero-Plumbing, wenn schon verbaut → nur ESP32 anklemmen; EU-zertifizierte sind teuer |
| Ultrasonic strap-on (Flume-Stil) | US-import | €150–250 | non-invasive, klemmt außen | overkill für uns |

**E2-Einkaufs-Fazit:** alles aus **einer BerryBase-Bestellung** (AT, €5,95 Versand, frei ab €150):
ESP32-C3 SuperMini ~€5 + **YF-B1 €6,90** + USB-Netzteil ~€3 + Kleinkram → **~€18**, Lieferung in Tagen.
Achtung Gewinde: YF-B1/B2 sind **G1/2″** (Wohnungs-Zweig meist passend); bei 1″-Hauptleitung →
FS400A DN25 aus CN oder Adapter/Reduzierung.

**Empfehlung (stufenweise wachsen):** Start mit **A** (einfach, läuft), **B** wenn falsch-frei auffällt,
**C** für jede weitere Miet-Zimmer-Genauigkeit. **B + A kombiniert** ist die sweet spot für die
Vermietungs-Anwendung: Tür-Events als „Ereignis-Doppelsicher“ + mmWave-Hold als Grundtruth.

### WC-Sensor — Architektur E fokussiert, ≥3 Jahre Batterie (2026-10-27)

> Die Frage verfeinert: Nur der WC-Sensor, Batterie ≥3 Jahre. Alle Detektions-Punkte an der Toilette
> durchgedacht — vom Flush-Knopf bis zum Zulaufrohr:

| Detektions-Punkt | Methode | Signal-Qualität | Batterie | Invisible? | Preis | Verdict |
|------------------|---------|-----------------|----------|------------|-------|---------|
| **Zulaufrohr-Vibration** 🥇 | Piezo-Scheibe (€0,50) + GPIO-Interrupt-Wake, 3-min-Refill-Fenster klassifizieren | ✅ stark: Flush = 2-Phasen-Signatur (Abfluss-Gurgeln + 1–3 min kontinuierliches Refill-Hissen) — von Hahn-Wasser (nur 1 Phase) unterscheidbar | µA ✅ | ✅ unsichtbar | ~€2 | **Front-Runner** |
| **Spülkasten-Wasserstand (kapazitiv durch Wand!)** | FDC1004 / ESP32-Touch-Elektrode AUSSSEN am Kasten → Level-Drop + Refill-Rampe direkt lesbar | ✅✅ sauberstes Signal (direkt der Zyklus) | µA ✅ (1 Hz-Sampling) | ✅ | €3–8 | sauberste, etwas Tuning (Elektroden-Geometrie vs. Kastenmaterial) |
| **Puls-Wasserzähler inline** (GSD8-I o. ä., 1 L/Impuls, reed) | Reed = passiv → GPIO-Zähler | ✅✅ rock-solid | µA ✅ | ✅ (im Schacht) | €15–30 + **Installation** | nur wenn Sanitär-Zugang trivial |
| **Magnet + Reed im Kasten** (auf Schwimmer/Ventilarm, Reed außen an der Wand) | Level/Refill-Bewegung | ✅ gut | passiv ✅ | ✅ | €2 | hacky (Kasten öffnen), aber funktioniert |
| **Flush-Platte kapazitiv** (Folie hinter Kunststoff-Platte) | Drücken = Kapazitäts-Sprung | ⚠️ gut bei Kunststoff; Keramik/Glas dämpft | µA ✅ | ✅ | €0,50 | einfachste Monteage, platten-abhängig |
| **Durchfluss-Turbine (YF-B1, Hall)** | kontinuierlicher Hall-Strom 10–15 mA | ✅ | ❌ Wochen | — | €5 | **NOGO Batterie** (nur mit Power-Gating = verpasst Events) |
| **Drucksensor Zulauf** | Druck-Dips beim Nachfüllen | ⚠️ | ❌ mA-Dauer | — | €8 | NOGO Batterie |
| **LD2410S auf WC-Bereich** | Person-am-WC statt Flush selbst | ⚠️ indirekt | 0,1 mA Ø → ~2 J auf 18650 | ✅ | €4–6 | nur mit größerer Batterie ≥3 J; Bad-Feuchte = IP-Thema |

**Batterie-Rechnung (XIAO C3/SuperMini ohne LED: ~42 µA Sleep + 6 WiFi-Sends/Tag à 0,07 mAh):**
≈ **1,43 mAh/Tag → 521 mAh/Jahr**:

| Batterie | Laufzeit |
|----------|----------|
| CR123A (1500 mAh) | 2,9 Jahre (knapp) |
| **18650 (2500 mAh)** | **4,8 Jahre** ✅ |
| 2× CR123A / AA-Lithium | 6,5 Jahre |

→ **3-Jahres-Ziel: erfüllt mit 18650 knapp 5 Jahren.** Piezo ist passiv (0 mA Zusatz); ein MPU6050
(Low-Power-Interrupt statt Piezo) kostet nur ~0,5 Jahr, gibt aber besser klassifizierbare Daten
(Amplitude/Frequenz statt nur „wackelt“).

**FW-Logik (Piezo-Variante):** GPIO-Wake bei Vibration → 3-min-Fenster sampeln (MPU oder Piezo-Envelope)
→ Muster „2 Phasen + Dauer-Refill“? → Flush-Event → BLE-Advertise/WiFi-Send → Deep-Sleep.
Fehlalarm-Filter: Hahn/ Dusche = 1 Phase ohne Refill-Nachlauf.

**Montage:** Piezo-Scheibe mit Epoxy/Kabelbinder an Zulaufrohr oder Kastenwand — unsichtbar,
kein Sanitär-Eingriff, keine Sichtlinie nötig. Gehäuse: Bad-Feuchte → kleiner gedichteter Beutel/Box.

**Verdict:** **Piezo-Vibration + Refill-Fenster** (€2 Sensor, 18650, ~5 Jahre) — unsichtbar,
plombenfrei, sanfteste Monteage, 3-Jahres-Ziel locker erfüllt. Kapazitiv-durch-Wand als Upgrade,
wenn die Piezo-Klassifikation zu viele Fehlalarme liefert.

#### Variation: Wasserhahn statt WC (und Hauptleitung) — schwächeres Signal, gleiche Technik

| Signal | Signatur | Sicherkeit | Events/Tag | False-Positives |
|--------|----------|------------|------------|-----------------|
| **WC** (Primär) | 2-Phasen (Abfluss + Refill) | **100 %** — Flush kann kein Remote/System auslösen | 5–8 | fast keine |
| **Wasserhahn** (z. B. Küche) | 1-Phase (nur Flow-Vibration) | ~90 % | 5–15 | **Geschirrspueler/Waschmaschine**: deren Ventile ziehen ohne Mensch — auf geteilter Leitung false events |
| **Hauptleitung** (alles an einem Punkt) | aggregiert | ~90 % | 10–20 | Maschinen-Zyklen (lang, kontinuierlich — **nach Dauer filterbar**: Spülgang 30–90 min vs. Hahn <2 min) |
| Heisswasserleitung (Exot) | Rohr-Temp-Anstieg (Thermistor 1×/min, ~20 µA) | nur heisses Wasser, langsam | wenige | sekundäres Korrelations-Signal |

**Bewertung:** Gleiche Hardware (Piezo €2 + GPIO-Wake), gleiche Batterie-Rechnung (~5 Jahre/18650) —
aber der Hahn ist das **schwächere Signal**: keine 2-Phasen-Signatur, Maschinen-Ventile als False-Positives
(besonders Küche: Spueler sitzt oft auf derselben Leitung). WC bleibt **Primär-Signal**.

**Die kluge Variante: Hauptleitung** — ein einziger Piezo am Eingangs-Wasserzweig sieht ALLES
(WC + Küche + Bad). Maschinen-Zyklen rausfiltern per Dauer-Heuristik (lang-kontinuierlich = Maschine,
ignorieren; kurz-bursty = Mensch). Ein Node, €2, ganze Wohnung Wasser-Wahrheit — ohne puls-meter-
Installation.

**Kombinations-Empfehlung:** **WC-Piezo (100%-Sicher) + Hauptleitung-Piezo (Ereignis-Dichte)** —
zwei €2-Sensoren, zwei Rooms-Unabhängige Wahrheiten; in HA: Flush → Presence-Hold 10–12 h,
Hauptleitungs-Bursts → +2 h je Event. Maschinen-Rauschen fällt durch die Dauer-Heuristik weg.

> **Idee:** Nicht im Raum messen, sondern an der Infrastruktur: Jeder Mensch nutzt WC, Wasser und
> Strom. Flush = **bewiesenes Präsenz-Event** (kann niemand remote auslösen). Forschung:
> „Non-intrusive hourly occupancy detection“ (2026, 2.600+ Haushalte) — Wasser+Strom schlägt
> Strom-only; ETH-Studien zu zero-training occupancy aus Smart-Meter-Daten.

| Signal | Event | Aussagekraft | Sensor (DIY) | Preis |
|--------|-------|--------------|--------------|-------|
| **WC-Spülung** 🥇 | 6–9 L Burst, ~30–60 s, dann Cisternen-Nachfüll-Phase | **definitiv Presence** (bestes Einzel-Signal) | Puls-Wasserzähler am Wohnungszähler (GSD8-I/Spewa, 1 L/Impuls, induktiv/reed) ODER Piezo/Vibration an Zulaufrohr | €15–30 / €2 |
| **Strom** | Nicht-Fridge-Aktivität (>200 W-Spitzen: Kessel, TV, Herd) | stark, aber nachts schwach | **PZEM-004T** (CT-Clamp, UART, ~€10) oder SCT-013 + Burden am Phasen-Zweig; fertig: Shelly EM/Plug S | €8–25 |
| **Küche** | Wasser-Puls + Strom decken Küche automatisch mit ab (spülen/kochen = Events) | mittel | (in Wasser+Strom integriert) | — |

**Logik (einfach und robust):** Flush-Puls → besetzt für 10–12 h Hold; Strom-Spitze → +2–4 h Hold;
keine Events über Hold → frei. Die Nacht-Lücke klafft nicht: Menschen spülen **vor** dem Schlafen
und **nach** dem Aufwachen — die Hold-Zeit überbrückt exakt das Intervall.

**Warum stark für Vermietung:**
- **0 Geräte im Wohnraum** — Mieter sieht nichts, kein Funk im Zimmer, maximal unaufdringlich
- Flush = **kein False-Negative** (vs. Keil/Blindwinkel-Probleme von Beam/mmWave)
- Kasten/Steckdose = **mains verfügbar** → kein Batterie-Thema (Reed-Puls-Variante wäre sogar µA/Batterie-Jahre)
- WC+Küche+Strom in einem System — alles was ein Mieter täglich nutzt

**Ehrliche Schwächen:**
- Kein **Raum-Bezug** (nur „Wohnung besetzt“ — für Heizung pro Raum reicht das nicht)
- Installations-Zugang: Wohnungswasserzähler (Kasten/Keller) + Strom-Abzweig nötig
- Putzfrau/Besuch = false positive (wie bei jedem Presence-System)
- Grundlast-Fridge: periodische Zyklen müssen rausgefiltert werden (Baseline-Lernen, eine Woche Daten)

**Hybrid-Tipp:** **E (besetzt/frei Wohnung, Infrastruktur) + A (mmWave-Hold für den Miet-Raum)**
= doppelt abgedeckt: Wohnung-Truth aus Strom/Wasser, Raum-Truth aus einem €21-Node. Zusammen:
sehr robust, beide Quellen bestätigen sich gegenseitig.

**Noch offen (Entscheidung vor FW):**
- [ ] Hold-Timeout-Länge (15 min? 30 min? — leere Wohnung darf nicht falsch heizen)
- [ ] Montagehöhe/-winkel LD2410S (1,5–2 m, Keil auf Sitz-/Schlafzone, keine Ventilator-Sichtlinie)
- [ ] „Frei“-Konsequenz: nur Anzeige/Log, oder steuert es Heizung/TRV?

---

**Ausgeschlossene Alternativen (bewusst, dokumentiert):** PIR (Geräusche ❌), Kamera (Miete ❌),
mmWave LD2410/2412 vol (48–79 mA → nur mit USB-Dauerbetrieb, = die „anstecken“-Variante falls
die Still-Erkennung des S nicht reicht).

## Fertiggeräte-Vergleich: Raumthermostat + Präsenz (eufy/Anker/Shelly/Meross)

> Frage: Gibt es fertige „Raumthermostat + Präsenz“-Produkte? Live-Check 2026-10-27.

| Marke | Thermostat | Präsenz | Temp-Sensor | Ökosystem | Urteil |
|-------|-----------|---------|-------------|-----------|--------|
| **Shelly** ✅ | **BLU TRV** (Heizkörper-Ventil, ab **€35,70**, externer Sensor via BLU H&T, ±0,1 °C, Boost) | **BLU Door/Window** (Tür-Kontakt, BLE) + BLU Motion (PIR!) | **H&T Gen3** (WiFi, **>1 Jahr Batterie**), BLU H&T (BLE/Zigbee, Jahre) | **offen**: lokale APIs, BTHome, Home-Assistant-first | **bester Fit** — es gibt ein offizielles **BLU TRV Starter Kit** (TRV + Door/Window + Gateway Gen3, ~€90) = fertig „Thermostat + Tür-Präsenz“ |
| **Meross** ✅ (korrigiert) | **MTS100H/MTS150** TRV (~€35–45, HomeKit) | **MS605 Thread Presence Sensor** ($33,99): **24-GHz-mmWave + IR + Licht (3-in-1)**, erkennt STILL sitzende Personen (Atmung!) bis 4 m, Bewegung bis 6 m, **3 Jahre CR123A-Batterie**, IP67, −20…+60 °C, 3 Zonen — **Matter over Thread, hub-frei, lokal (HA-kompatibel!)** | **MS120** 5-in-1 Temp/Feuchte/Display (Matter), MS130 (braucht MS450-Hub), MS100F (WiFi, USB/Batterie) | Matter/Thread-first, lokal | **aufgeholt**: MS605 ist technisch das, was wir DIY bauen wollten (mmWave-Präsenz) — als Fertiggerät, 3 Jahre Batterie, für ~€32 |
| **eufy** ❌ | **gibt es nicht** — kein Heizungs-Produkt | Motion Sensor E20 (~€40, PIR, 2 J Batterie) + Tür/Kontakt-Sensoren — **brauchen zwingend eufy HomeBase** (proprietär) | ❌ keine Standalone-Temp-Sensoren | proprietär, Cloud-zentriert (Kameras/Security) | passt nicht: kein Thermostat, Hub-Zwang |
| **Anker** ❌ | nein | — (SOLIX = Solar/Power, eufy = Smart Home) | nein | — | eufy ist Ankers Smart-Home-Marke; separat nichts relevantes |

**Einordnung:**
- **Meross MS605 = das DIY-Ziel als Fertiggerät:** mmWave-Präsenz (still + Bewegung, Atmung), 3 J Batterie, Matter/Thread lokal — für **€32**. Damit ist die Frage „DIY oder Fertig“ fast zugunsten Fertig entschieden — außer bei **Supercheap** (unser Tür-Beam: €22 gesamt vs. nur der MS605 €32) und Batterie-Dauer (6 J vs. 3 J).
- **ACHTUNG PIR:** Shelly BLU Motion ist ein PIR-Sensor. Falls dein PIR-NOGO (Geräusche) für ALLE PIRs gilt → Präsenz beim Shelly-Weg nur via **Door/Window-Kontakt** oder externen DIY-Sensor (unser Tür-Beam!) der in Home-Assistant einspeist. Der Meross MS605 nutzt **mmWave als Primärsensor** (IR nur zum Filtern) — sollte lautlos sein, im Zweifel einen Test bestellen.
- **Thread-Border-Router nötig:** MS605/MS120 brauchen einen Matter/Thread-Border-Router (Home Assistant mit Thread-Stick, Apple TV 4K, HomePod) — kein Meross-Hub, aber dieser Router muss existieren.
- **Shelly BLU TRV ist komplementär zum DIY-Node:** DIY Tür-Beam (~€22) = Supercheap-Sensing; BLU TRV = der **Aktuator**, der das Ventil regelt. Beide treffen sich in Home-Assistant.
- **Kosten Realität Fertig vs. DIY:** Ein Raum fertig (Meross MS605 + MS120) ≈ **€55** — vs. unser DIY-Sensor-Node €22. Mit TRV dazu ≈ €90–100.
- **Akku-Bilanz:** Meross MS605 3 J (CR123A), MS120 (Batterie), Shelly BLU Jahre, H&T Gen3 >1 J — alle erfüllen das 1-Jahr-Ziel.

**Urteil (korrigiert):**
- **Präsenz + Temp nur sensing:** Meross **MS605 + MS120** (~€55) = fertige Variante unseres Wunschmoduls — lokal, 3 J Batterie, mmWave-still. DIY-Tür-Beam bleibt die Supercheap-/Maximal-Akku-Option (€22, 6 J).
- **Mit Heizungs-Regelung:** Meross **MS605 + TRV** (~€70–75) oder Shelly **BLU TRV + H&T** (~€65) — beide Matter/HomeKit-fähig, open genug für HA.

---

### Präsenz: Entscheidungsmatrix (Referenz — PIR = NOGO)

> **PIR ist NOGO** (hörbare Geräusche beim Schalten — Piezo-/Relais-Effekt). Rest: lautlose Alternativen.
> Präsenz-Anforderung geklärt: **1 Bit/Tag** („hat sich heute jemand bewegt?“) — siehe Builds oben.

| Technologie | Strom | Bewegung | Still | 1 Jahr auf 18650 | Bemerkung |
|-------------|-------|----------|-------|------------------|-----------|
| ~~PIR~~ | — | — | — | — | ❌ **NOGO: Geräusche** |
| **mmWave LD2410S** | **~0,1 mA avg** (1-Hz-Rate) | ✅ | **✅** | ✅ ~1,2 J | **lautlos, batterie-optimiert** — Front-Runner |
| **Tür-Kontakt (Reed/Hall)** | µA (passiv, GPIO-Wake) | Tür-Events | — | ✅ trivial | **lautlos**, €1–3; „Tür bewegt = Person da“ — bestes Preis/Signal-Verhältnis |
| mmWave LD2410/11S | 48–79 mA Dauer | ✅ | ✅ | ❌ (Tage) | nur Netzbetrieb/Solar |
| **Hybrid: Tür + mmWave** | Tür µA + LD2410S bei Bedarf | ✅ | ✅ | ✅ | Tür weckt/aktiviert, mmWave verifiziert; eleganteste Architektur |
| WiFi-CSI (esp-csi) | ~24 mA Dauer (ESP32 aktiv) | ✅ | ✅ | ❌ | braucht aktiven Chip + Referenz-Node; „finicky“ |
| CO₂ (SCD41 single-shot) | 0,45 mA beim Messen | indirekt | ✅ (verzögert) | ✅ | lautlos; Präsenz-Proxy + echte Luftqualität |
| ToF-Distanz (VL53L0X) | nur beim Messen | Position | ✅ (sitzend) | ✅ | lautlos; für feste Plätze (Schreibtisch, Sofa) |

> **Front-Runner nach PIR-Nogo:** **LD2410S** (lautlos + still-Erkennung + 1 Jahr) und
> **Tür-Kontakt** (lautlos, µA, €1–3 — als Ergänzung/Trigger). Hybrid = rundum-Lösung.

### Innenlautstärke: ehrliche Einschätzung (OFFEN)

| Ansatz | Strom | Was liefert er | 1 Jahr? |
|--------|-------|----------------|---------|
| I2S-Mikro (INMP441), ESP32 sampled | ~20–30 mA Dauer | echter Pegel (dB), Zeitreihe | ❌ |
| Analog-Mikro + Komparator → Interrupt | µA Standby | **binär** „laut/leise" + Zeitstempel | ✅ |
| Periodisch aufwachen, 2 s sample | ~0,05 mAh/Wake | Stichproben-Pegel (verpasst Ereignisse) | ✅ |

> **Konflikt:** Kontinuierliche Pegel-Messung braucht aktiven MCU → kein 1-Jahr-Betrieb. Realistisch: **binär per Interrupt** (laut-Schwelle auslösen) oder **Stichproben**. Wenn echter dB-Verlauf wichtig ist → dieses Modul ans Netz oder großes Solar.

### Funk: Entscheidungsmatrix (OFFEN)

Kosten pro Sende-Vorgang (Messen ~0,5 s + Senden):

| Funk | Dauer/Strom | mAh/Send | Jahresverbrauch* | 18650 hält | Bemerkung |
|------|-------------|----------|------------------|------------|-----------|
| **BLE** (Advertise) | ~2 s @ ~80 mA | 0,049 | ~1690 mAh | ~1,5 J | billigste Übertragung; Empfänger nötig (2. ESP32/Gateway) |
| **WiFi + MQTT** | ~2 s @ ~120 mA | 0,071 | ~1880 mAh | ~1,3 J | direkt ins Heimnetz/Home Assistant; Connect-Kosten dominant |
| **LoRa P2P** | ~0,3 s @ ~120 mA | 0,014 | ~1390 mAh | ~1,8 J | sparsamste Übertragung; brauch Gateway; Überkill für Innenraum |

\* bei 24 Sende/Tag + 0,144 mA Basis (PIR-Fall); beim Pool (30-min-Intervall) ähnlich.

> **Alle drei schaffen 1 Jahr** auf einer 18650. Entscheidung ist eher eine Frage der Infrastruktur (Home Assistant? Gateway vorhanden?) als der Energie. BLE/LoRa brauchen einen Empfänger; WiFi braucht nur den Router.

### Temperatur: Kandidaten (OFFEN)

| Sensor | Interface | Zusatz | Preis |
|--------|-----------|--------|-------|
| DS18B20 | 1-Wire | — | €4 |
| SHT30/SHT40 | I²C | **Luftfeuchte** | €5 |
| SCD41 | I²C | **CO₂ (Präsenz-Proxy!)** | ~€35 |

---

## Modul 2 — Aussenpool

### Sensoren: Kandidaten (OFFEN)

| Sensor | Empfehlung | Bemerkung |
|--------|-----------|-----------|
| **pH** | DFRobot Gravity SEN0161-V2 (Analog) | 2-Punkt-Kalibrierung nötig; Elektrode begrenzte Lebensdauer, feucht lagern |
| *Alternative pH* | Atlas Scientific (precise, teuer) | falls Genauigkeit kritisch |
| **Wassertemp** | DS18B20 wasserfest (Edelstahl) | Standard, µA |
| *Optional* | ORP/Chlor/Trübung | falls Pool-Chemie tiefer |

### Energie-Budget (LED entfernt, 0,043 mA Sleep)

| Sende-Intervall | mAh/Jahr | 18650 (2500) |
|-----------------|----------|--------------|
| 10 min | 3879 | 0,6 J ❌ (nur Saison) |
| **30 min** | **1544** | **1,6 J ✅** |
| 60 min | 960 | 2,6 J ✅ |

> Bei 10-min-Intervall: 2× 18650 oder 21700 (5000 mAh) → 1,3 J.

### Funk: gleiche Matrix wie Innenraum (OFFEN)

WiFi direkt nach Hause ist hier die einfachste Option (Pool in Router-Reichweite?); LoRa falls weit weg/Hinterhof. BLE braucht ein Gateway am Fenster.

### Wasser/Gehäuse

- **IP68-Box** für Elektronik (trocken!), PG7/PG9-Kabelverschraubungen
- Nur Sensor-Sonden ins Wasser; pH-Elektrode über Winter feucht lagern

---

## Offene Entscheidungen (vor Bestellung klären)

1. **Innenraum-Präsenz:** lautlos ist Pflicht (PIR = NOGO). Kandidaten: LD2410S (still+Bewegung), Tür-Kontakt (Tür-Events), CO₂-Proxy, ToF. Kombination Tür+mmWave = vollständig.
2. **Tür-Kontakte:** Welche Türen (Eingang? Zimmer?) — Reed-Sensor pro Tür (~€1–3).
3. **Innenlautstärke:** Binär-Interrupt genug, oder echter Pegel (→ dann kein 1-Jahr-Batterie)? Mikrofon-Methode ebenfalls auf Geräusch-Emission prüfen (Elektret-Mikro selbst ist lautlos, aber GPIO-Wake-Logik anpassen).
4. **Funk beide Module:** WiFi (Router vorhanden) vs. BLE/LoRa (Gateway nötig)? Home Assistant im Spiel?
5. **Pool:** Sende-Intervall (30 min empfohlen für 1-Jahres-Ziel)?
6. **Board:** SuperMini (LED entfernen!) vs. XIAO C3 (besserer Sleep, ~2–5 µA)?

## Gemeinsame Basis (steht schon relativ fest)

- **MCU:** ESP32-C3-Klasse; **POW-LED entfernen** (sonst ~1 mA → killt jedes 1-Jahres-Budget) — oder XIAO C3
- **Batterie:** 18650 (2500 mAh) — reicht in allen realistischen Kombinationen für >1 Jahr
- **Solar:** ❌ nicht nötig — alle Budgets < 2000 mAh/Jahr
- **Laden:** TP4056 (vor Saison / jährlich)

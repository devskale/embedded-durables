# Phase 1 — WiFi-CSI Presence-Node (ESP32-C3 SuperMini + Temp)

> **Entscheidung 2026-10-27:** Phase 1 baut auf dem vorhandenen ESP32-C3 SuperMini auf:
> **WiFi-Antennen-basierte Präsenzerkennung (CSI) + Temperatur.** Mains/USB (kein Batterie-Betrieb).
> Hardware-Vorlage: `wunschmodul-liste.md` · Projekt: `esp32-praesenz-projects.md` (ESPectre).

## ⚠️ Zuerst die Physik richtig verstehen — es ist KEIN Beam-Reflection

**Nicht-radar-artig, keine Bündel, keine Echo-Laufzeitmessung.** So funktioniert es wirklich:

1. **Multipath-Feld:** In einem Raum überlagern sich Dutzende WiFi-Wege (Direktstrahl + Reflexionen
   an Wand/Boden/Möbel) zu einem stehenden Interferenzfeld.
2. **CSI = Channel State Information:** WiFi-OFDM (2,4 GHz) teilt den Kanal in ~52 Subcarrier.
   **Jedes empfangene Paket** trägt Amplitude + Phase pro Subcarrier = Momentaufnahme des
   Kanal-Übertragungsverhaltens.
3. **Der Mensch als Störkörper:** Ein bewegter Körper absorbiert/streut einen Teil der 2,4-GHz-Energie
   und verändert *seine* Multipath-Anteile → die Subcarrier-Amplituden fluktuieren in charakteristischen
   Mustern. Still = CSI statisch.
4. **Algorithmus (esp-csi/ESPectre):** Gleitender Baseline-Mittelwert pro Subcarrier → Abweichungs-Verhältnis
   → über Subcarrier aggregieren → Motion-Score → Schwelle → Motion/Presence-Bit.
   **Keine Echo-Ortung, kein gerichteter Beam** — statistische Feldstörungs-Messung.

**Das eigentliche „Radar mit Beam-Reflection" ist der mmWave-Chip (LD2410S)** — der sendet 24-GHz-Chirps
und wertet echte Echos (Doppler/Mikro-Doppler) aus. Beide Ansätze, zwei Physiken — nicht verwechseln.

**Der „Antennen"-Irrtum:** Die WiFi-Antenne sendet/empfängt rund (omni) — es gibt keinen Ziel-Beam.
Die **Empfindlichkeits-Achse** ergibt sich aus der Geometrie ESP32 ↔ Router (der Peer des Verkehrs):
Personen, die diese Verbindungslinie kreuzen, stören am stärksten.

## ✅ Kann dein ESP32-C3 das? Ja.

- **CSI ist auf ESP32-C3 offiziell unterstützt** (esp_wifi CSI-API). Chip-Ranking Espressif:
  **C5 > C6 > C3 ≈ S3 > ESP32** — C3 ist voll tauglich, nicht die beste, aber gut.
- **ESPectre ist jetzt offizielle ESPHome-Komponente** (`esphome.io/components/espectre/`) —
  unterstützt C3/C5/C6/S3/classic. Kein Custom-Fork nötig für Phase 1.
- ESPectre **generiert selbst Traffic** (Pings zum Gateway) und verarbeitet die CSI der Antworten —
  keine Abhängigkeit von Router-Fremdtraffic.
- Fork `PeterkoCZ91/esphome-wifi-csi` (Pairwise-Sensing, **Atemrate**) als Phase-2-Upgrade.

## ⚡ Power-Realität: USB/Mains ist Pflicht

Kontinuierlich empfangsbereites WiFi ≈ **20–30 mA** → 18650 (2500 mAh) hält **~3–4 Tage**, nicht Monate.
→ **Anstecken (USB-C am SuperMini).** Deine Regel „≥6 Mo Batterie, sonst anstecken" = hier der
Ansteck-Fall. (Der mmWave-Node aus `wunschmodul-liste.md` bleibt die Batterie-Route.)

## BOM Phase 1

| Teil | Wahl | Preis | Status |
|------|------|-------|--------|
| **ESP32-C3 SuperMini** | vorhanden | — | ✅ hast du |
| *Phase 1b: 2. SuperMini als In-Room-Peer* | bestellen | ~€5 | Broadcast/Pairwise-Modus → Router-Entfernung irrelevant, laut Espressif die akkurateste Konfiguration |
| **Temp** | **DS18B20** (TO-92 oder wasserfest) + 4,7 kΩ Pull-up | €2–2,70 (BerryBase) | bestellen |
| *Alternativ Temp+Feuchte* | SHT30 (I²C) | ~€5 | falls Luftfeuchte gewollt |
| **USB-Netzteil** | 5 V ≥ 500 mA | vorhanden/€3 | |
| Gehäuse/Position | Regalboden, stationär | — | siehe Platzierung |
| **Summe neu** | | **~€4–8** | |

## ESPHome-Skeleton

```yaml
# Phase 1: WiFi-CSI Motion + DS18B20 Temperatur
# Exakte Optionen: esphome.io/components/espectre/
esphome:
  name: raum-csi-01

esp32:
  board: esp32-c3-devkitm-1   # SuperMini-Variante
  framework:
    type: esp-idf             # CSI braucht IDF-Framework (nicht Arduino!)

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_pass
  # ESPectre pingt das Gateway → Gateway-IP muss erreichbar sein

api:            # Home Assistant
ota:
logger:

# --- Präsenz/Motion über WiFi-CSI ---
espectre:
  motion_binary_sensor:
    name: "Motion (CSI)"
  # WICHTIG: nach dem Flashen: Gerät stationär, Raum möglichst ruhig,
  # damit die Baseline sauber einpendelt (Kalibrier-Phase).

# --- Temperatur ---
one_wire:
  - platform: gpio
    pin: GPIO4                # C3: beliebiger GPIO, 4,7kΩ Pull-up an 3V3

sensor:
  - platform: dallas_temp
    name: "Temperatur"
    update_interval: 60s
```

> **Hinweis:** Optionennamen des `espectre:`-Blocks vor dem Flash gegen die offizielle
> Doku prüfen (Komponente ist neu; Schema kann sich je ESPHome-Version leicht unterscheiden).
> ESP-IDF-Framework ist Pflicht (CSI-API existiert nur dort, nicht im Arduino-Framework).

## Platzierung & Tuning

### ⚠️ Realität: Router 2 Wände weiter (anderer Raum) — Anpassung der Strategie

Der Link funktioniert weiter (2,4 GHz durch Wände), aber:
- **CSI-Daten werden noisier** (schwächerer Durchgang → weniger nutzbare Subcarrier) → Empfindlichkeit sinkt.
- Die **lokalen Multipath-Pfade** (ESP32 ↔ eigene Wände/Möbel ↔ durchtretender Reststrahl) bleiben —
  Bewegung im Zielraum stört weiterhin messbar, nur leiser.

**Stufenplan (von billig nach vollständig):**
1. **Trotzdem testen (€0):** Flash + Walk-Test an späterem Montageort. Türen offen = Pfade durch
   den Türrahmen statt durch Mauerwerk → deutlich besser. Höhe 1,5–2 m. Wenn Motion zuverlässig
   feuert: fertig.
2. **2. ESP32 als In-Room-Peer (€5, empfohlen):** esp-csi **Broadcast-Modus** (ein Node sendet
   Broadcast-Pings, der andere liest CSI) oder **Pairwise-Sensing** im PeterkoCZ91-Fork —
   Espressif nennt das explizit **„highest detection accuracy and reliability“**.
   → Router bleibt nur fürs Datenauslesen; das Sensing wird komplett lokal im Raum —
   **die Router-Entfernung wird damit irrelevant.** Beide Nodes mains/USB.
3. **Antennen-Hilfe:** SuperMini hat PCB-Antenne; Variante mit IPEX + externer Antenne verbessert
   den Router-Link. Hilft dem WiFi, aber das Sensing wird mit Option 2 ohnehin lokal.

> **Konsequenz für den BOM:** Option 2 = +1× ESP32-C3 SuperMini (~€5). Das ist kein Kompromiss —
> die In-Room-Paar-Konfiguration ist laut Espressif die akkurateste. Phase 1a = Einzel-Node-Test,
> Phase 1b = Pairwise-Ausbau.

1. **Geometrie zuerst denken:** Die Empfindlichkeits-Achse ist **ESP32 ↔ Router** (bzw. Gateway).
   Platziere das Modul so, dass diese Linie durch den Bereich läuft, den du überwachen willst
   (z. B. Modul im Regal gegenüber der Couch — Couchlinie kreuzt den Router-Strahl).
2. **Stationär montieren** — jede Verschiebung ändert das Interferenzfeld → Baseline neu.
3. **Kalibrierphase:** Raum ruhig, keine Ventilatoren, nach dem Flashen einige Minuten Baseline
   einpendeln lassen.
4. **Walk-Test:** Eintreten/Durchqueren → Motion-Bit muss zuverlässig feuern; ruhig sitzen →
   Motion geht nach Timeout auf frei (Motion ≠ Presence!).
5. **Fehlalarm-Quellen:** Ventilator, Robotersauger, Vorhänge bei offenem Fenster, Haustiere.
   Schwelle in der ESPectre-Config nachziehen.
6. **Grenzen dokumentiert:** Möbel-Umstellen → Baseline-Drift; mehrere Personen = schwieriger;
   Reichweite raumskalig, durch Wände abgeschwächt. Ehrliches Urteil der Community: „finicky,
   aber faszinierend“ — Erwartungen als Experiment managen.

## Erfolgs-Kriterien Phase 1 (vor einem Ausbau)

- [ ] Motion-Entity feuert zuverlässig bei Betreten/Durchqueren (≥90 % der Durchgänge)
- [ ] Keine False-Positives bei leerem, ruhigem Raum über 24 h
- [ ] Ruhig sitzen (lesen) → nach Hold-Timeout „frei" (bekanntes CSI-Manko) ODER
      PeterkoCZ91-Fork (Atemrate) rettet Still-Erkennung
- [ ] Temp plausibel ±1 °C
- [ ] 7 Tage Dauerbetrieb ohne Reboot/WLAN-Abbruch

## Phase 1 → Phase 2 (Entscheidungsbaum)

| Phase-1-Ergebnis | Phase 2 |
|------------------|---------|
| Motion gut, Still-Erkennung fehlt | PeterkoCZ91-Fork testen (Atemrate) ODER Hold-Timeout in HA (Motion als Trigger, Timeout als Presence) |
| Zu unzuverlässig/finicky | mmWave-Node (LD2410S, `wunschmodul-liste.md`) als robuste Route — Sensor-Physik konserviert (Beam-Reflection, echtes Radar) |
| Gut, aber nur 1 Achse | 2. SuperMini als Pairwise-Peer (esp-csi Broadcast-Modus / Fork) |
| Begeistert | TOMMY-Setup (RPi-DSP) für Through-Wall-Ganzwohnung |

## Quellen

- ESPectre (offizielle ESPHome-Komponente): https://esphome.io/components/espectre/
- Repo: https://github.com/francescopace/espectre · Fork (Atemrate): https://github.com/PeterkoCZ91/esphome-wifi-csi
- Espressif esp-csi (CSI-API, Chip-Ranking): https://github.com/espressif/esp-csi
- Hackster Praxis-Test XIAO C3 („finicky but incredible"): https://www.hackster.io/limengdu0117/esp-csi-diy-wifi-human-presence-detection-f80508

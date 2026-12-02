# PRD — durables v2: Solar-Auslegung für ESP32-Nodes

Stand: 2026-10-26 · ersetzt v1 (Forschungsnotizen + zwei Parallel-Tools)

## Vision

Ein Werkzeug, das eine Frage beantwortet:

> **Welche Solarpanel × Batterie-Kombination trägt meine Last zuverlässig
> übers ganze Jahr in Wien — bei kleinstmöglicher Größe?**

Klein schlägt groß: Fläche in cm² und Bauvolumen sind das Optimierungsziel,
nicht Watt oder Wh. Reserve ist nur so viel, wie der Winter verlangt.

## Nutzer & Kontext

Ich selbst (Entwickler, Hobby-Projekt). Ort: Wien (PVGIS TMY, SARAH2).
Die Hardware soll käuflich sein — keine Custom-Fertigung (goal.md, Kriterium 3).

## Die drei Kernfragen (in dieser Reihenfolge)

1. **Was braucht der Node?** Lastprofil wählen (Deep-Sleep-Sensor bis
   Always-on) oder Wh/Tag eintippen. Der Duty-Cycle ist Input, keine
   Vorentscheidung.
2. **Was trägt es?** Kombinationen aus Panel-Größe × Zellzahl, bewertet als
   Verfügbarkeit über das Jahr (100 / 80 / 50 %) — inkl. Brownout mit
   Selbst-Erwachen, nicht nur „geht oder stirbt".
3. **Was ist die kleinste akzeptable?** Eine klare Empfehlung: kleinste
   Fläche + kleinster Batterie-Puffer, die das Verfügbarkeitsziel erreichen —
   plus 2–3 naheliegende Alternativen und die konkreten Kaufteile
   (Panel-Abmessung, Charger, Zelltyp mit Quelle).

## Muss-Anforderungen

- **Ein Physik-Modell, eine Quelle der Wahrheit.** Stündliche Kette
  GHI → Panel → Charger → Zelle → Last. Alle Zahlen auf der Seite
  stammen daraus — zwei Angaben widersprechen sich nie.
- **Temperatur gehört zur Auslegung.** T-Min/Max je Monat wirken aufs
  Modell: LFP lädt nicht unter 0 °C, Li-Ion verliert unter Frost Lade-
  akzeptanz und Kapazität. Froststunden sind eine sichtbare Kennzahl.
- **Verfügbarkeit ist die zentrale Stellschraube** (100/80/50 %), der
  Bemessungsfall ist der Wiener Winter (Worst-Fortnight), nicht der
  Jahresmittelwert.
- **Ehrlich konservativ:** Schlechtwetter-/Extremtage fließen immer in die
  Simulation ein. Glättung/Normalisierung darf es nur in der Anzeige geben,
  klar gekennzeichnet.
- **Datenbasis mit bekanntem Fehlerbild:** PVGIS TMY mischt 12 reale Jahre —
  daraus folgen Monats-Sprünge, die physikalisch unmöglich sind (TMY-Mai 2010
  erntet weniger als TMY-April 2019; Temperatur-Monate können springen).
  v2 muss sich bewusst entscheiden: TMY mit Monats-Normalisierung, oder ein
  einziges reales Jahr als Referenz — die Wahl ist dokumentiert, nicht
  implizit.
- **Kaufbar:** Jede Empfehlung mündet in reale Komponenten (Panel-Abmessung,
  Charger-IC, Zelltyp) mit Bezugsquelle.

## Prinzipien (aus v1 gelernt)

1. **Eine Seite, eine Frage pro Abschnitt.** Keine zweiten Parallel-Tools,
   kein Steuer-Deck über 6 Diagrammen.
2. **Antwort vor Daten.** Die Empfehlung steht oben; Diagramme sind
   Belege im Anhang. Wer nur die Empfehlung will, scrollt nie.
3. **Rauschen normalisieren, Auslegung roh.** TMY-Artefakte (Monatsmix,
   Extremtage wie der 0,98-PSH-Junitag 2010) werden für die Anzeige
   normalisiert — die Rechnung bleibt konservativ.
4. **Statisch & klein.** Kein Build-Step, keine Libs, läuft aus einem
   Ordner mit `python3 -m http.server`.
5. **Deutsch.**

## Nicht-Ziele (v2)

- Wetterforecast / „Wieviel kommt heute?" (später, Backlog #1)
- Firmware-Laststeuerung, MPPT-Regelung
- Mehrere Standorte, Netzbezug-Hybrid, Mehr-Node-Systeme

## Offene Entscheidungen (vor dem ersten Commit klären)

1. **Datenbasis:** TMY + Monats-Normalisierung — oder ein reales Jahr
   (2010 = schwach, 2020 = stark) als ehrlicher Bemessungsfall?
2. **Haupt-UI:** Kombinations-Matrix (Panel × Zellen, war v1s stärkstes
   Teil) als prima vista Antwort — oder Slider-Setup mit Matrix daneben?
3. **Modellort:** JS im Browser (sofort, keine Infrastruktur) mit
   Python-Gegenprobe als Test — oder Python als alleinige Wahrheit?
4. **Lastprofil-Umfang:** die ~20 v1-Modi kürzen auf die 6–8, die echte
   Produktklassen unterscheiden?

## Erfolgskriterien

1. Ich tippe eine Last (oder wähle ein Profil) und sehe in unter 10 Sekunden
   die kleinste akzeptable Kombination mit Fläche, Batterie und Kaufteilen.
2. „100 % verfügbar" bedeutet: trägt auch den kältesten, dunkelsten
   Wiener Winter — inklusive Temperatur-Effekten.
3. Jede Zahl auf der Seite ist aus dem einen Modell reproduzierbar und
   gegen ein Python-Skript prüfbar.
4. Die Seite ist an einem Abend von einem ahnbaren Stand aus neu gebaut
   (deshalb ist dieses Dokument kurz).

# Web-Abgleich: Berechnungsformeln

Unsere Rechnung gegen unabhängige Web-Quellen geprüft (2026-10-21).

## Die Formeln im Vergleich

| Quelle | Formel | Sicherheitsfaktor |
|--------|--------|-------------------|
| **Uns** | Panel W = Bedarf / (Sonnenstunden × 0,6) | 1,67 (konservativ) |
| **WattSizing** | Panel W = Bedarf × 1,25 / PSH | 1,25 |
| **IoTTools** | Panel W = Bedarf × 1,3 / PSH | 1,30 |

**PSH** = Peak Sun Hours (Volsonnenstunden, äquivalent 1000 W/m²).

- WattSizing: 1,25 deckt Kabelverlust, Temperatur-Derating, Verschmutzung, MPPT- und Batterie-Round-Trip ab.
- IoTTools nutzt 1,3 als Safety Factor für Realbedingungen.
- Unser 0,6-Faktor (= ×1,67) ist **konservativer** als beide — unsere Ergebnisse sind also auf der sicheren Seite.

## Was braucht der Node laut Web-Formeln?

| Szenario | PSH | WattSizing | IoTTools | Uns |
|----------|-----|-----------|----------|-----|
| gefixt (0,044 Wh) | 1,5 h | 0,037 W | 0,038 W | 0,049 W |
| gefixt | 0,5 h | 0,110 W | 0,114 W | 0,147 W |
| ungefixt (0,163 Wh) | 1,5 h | 0,136 W | 0,141 W | 0,181 W |
| **ungefixt** | **0,5 h** | **0,408 W** | **0,424 W** | 0,543 W |

## Kernergebnis des Abgleichs

**„Reicht 0,5 W?" — laut Web-Formeln: JA, sogar ungefixt.**

- WattSizing-Bedarf (ungefixt, bewölkt 0,5 h): **0,41 W** → 0,5-W-Panel reicht (1,2×)
- IoTTools-Bedarf (gleicher Fall): **0,42 W** → 0,5-W-Panel reicht (1,2×)
- Unsere konservativere Rechnung sagte: ohne Fix reicht 0,5 W im bewölkten Winter nicht (Defizit)

**Unterschied erklärt sich so:** Die Web-Formeln rechnen den Wirkungsgrad nur als pauschalen Verlustfaktor (1,25/1,3) ein. Unser 0,6-Faktor beinhaltet zusätzlich, dass kleine Panels (0,5 W) unter Teilbelastung/Schwachlicht deutlich unter Nennleistung liegen und Ladeverluste (Lader-IC ~85–90 %) mit drin sind. Für Mini-Panels ist unser Faktor realistischer; für große Arrays sind 1,25–1,30 Standard.

**Praktische Konsequenz:** Die Wahrheit liegt dazwischen. 0,5 W + Fix ist sicher; 0,5 W ungefixt ist Grenzfall (Web-Formeln: knapp ja, unsere Rechnung: nein) → bei 1-W-Panel (Preis +1–2 €) ist die Frage müßig.

## Batterie-Formeln (Bestätigung)

IoTTools: `C_batt (Wh) = E_daily × Autonomie-Tage` — entspricht unserer Rechnung (mAh/Tag × Tage). Unstrittig.

## Quellen
- IoTTools Solar Sizing Calculator (mit Formel-Herleitung + Referenztabellen): https://iottools.dev/solar-sizing-calculator
- WattSizing Solar Panel Sizing Calculator (1,25-Faktor, PSH-Erklärung, Worked Examples): https://www.wattsizing.com/en/calculators/solar-panel-sizing/

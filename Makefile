# embedded-durables — Verify & Run
.PHONY: verify pv-forecast pv-typical pv-daten api-local

verify:            ## alle Verify-Gates (Bauteile-Schema, PV-Selftest, DRC, BOM, ADRs)
	bash tools/scripts/verify.sh

pv-forecast:       ## Solar-Ertrag: 14 d Historie + 7 d Vorhersage (Wien)
	python3 sw/pv/vorhersage.py --ort wien

pv-forecast-html:  ## dito, mit Diagramm (sw/pv/diagramm.html)
	python3 sw/pv/vorhersage.py --ort wien --html

pv-typical:       ## TMY-Statistiktag je Monat (Wien)
	python3 sw/pv/vorhersage.py --typisch

pv-daten:          ## PVGIS/Geosphere-Daten nachziehen
	python3 sw/pv/daten_holen.py

api-local:         ## energie-api lokal starten (pi5: systemd, siehe sw/pv/api)
	cd sw/pv/api && ./start.sh

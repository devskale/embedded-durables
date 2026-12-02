#!/bin/bash
# energie-api Deploy auf pi5 — Code, Daten, Restart, Smoke-Test.
#
#   deploy-pi5.sh              # Code syncen + Restart + Smoke (Standard)
#   deploy-pi5.sh daten        # + Lastprofil-CSVs/TMY syncen & in Postgres importieren
#   deploy-pi5.sh systemd      # + systemd-Unit installieren (Dauerbetrieb)
#   deploy-pi5.sh status       # nur Smoke/Status, kein Deploy
#
# Host: ssh pi5 (LAN). Ziel: ~/apps/energie-api — Code-Quelle: durables/pv/api/
set -e
HIER="$(cd "$(dirname "$0")" && pwd)"
API="$HIER/api"
HOST=${HOST:-pi5}
ZIEL="apps/energie-api"
MODUS=${1:-code}

rsync_code() {
  rsync -q "$API/main.py" "$API/start.sh" "$API/ansichten.html" "$API/zoom.html" \
        "$HIER/schaetzung.py" "$HIER/standorte.py" "$HIER/vorhersage.py" \
        "$HOST:$ZIEL/"
  ssh "$HOST" 'chmod +x ~/apps/energie-api/start.sh'
  echo "code sync ok"
}

restart() {
  ssh "$HOST" 'pkill -f "venv/bin/[u]vicorn main:app" 2>/dev/null; sleep 1' || true
  ssh "$HOST" "$ZIEL/start.sh"
  sleep 4
}

smoke() {
  echo "--- smoke (auf pi5) ---"
  ssh "$HOST" 'curl -s -m 5 localhost:8008/api/categories | head -c 60; echo
    curl -s -m 8 "localhost:8008/api/pd?date=2026-01-15&kategorie=H0" \
      | python3 -c "import json,sys; d=json.load(sys.stdin); print(\"pd:\", d[\"tages_kwh\"], \"kWh\")"
    curl -s -m 8 "localhost:8008/api/solar/typisch?monat=11" \
      | python3 -c "import json,sys; d=json.load(sys.stdin); print(\"typisch:\", d[\"wh_tag\"], \"Wh/Tag (1 W, Nov)\")"'
}

daten() {
  echo "--- daten sync (CSVs ~56 MB) ---"
  rsync -q /Users/johannwaldherr/code/embeddings/.links/pvapp/data/synthload2026.csv \
        /Users/johannwaldherr/code/embeddings/.links/pvapp/data/synthload2027.csv \
        /Users/johannwaldherr/code/embeddings/.links/pvapp/data/Kategorien.csv \
        "$HIER/daten/pvgis-tmy.json" "$HOST:$ZIEL/daten/"
  echo "--- import ---"
  ssh "$HOST" 'bash -s' <<'EOF'
set -e
sudo -u postgres psql -d energie -c "TRUNCATE lastprofil; TRUNCATE kategorien"
sudo -u postgres psql -d energie -c "\copy kategorien FROM '/tmp/kategorien-utf8.csv' (FORMAT csv, HEADER true, DELIMITER ';')" 2>/dev/null \
  || { iconv -f ISO-8859-1 -t UTF-8 ~/apps/energie-api/daten/Kategorien.csv > /tmp/kategorien-utf8.csv
       sudo -u postgres psql -d energie -c "\copy kategorien FROM '/tmp/kategorien-utf8.csv' (FORMAT csv, HEADER true, DELIMITER ';')"; }
for jahr in 2026 2027; do
  src=$HOME/apps/energie-api/daten/synthload$jahr.csv
  awk -F";" -v J=$jahr 'NR>1{gsub(",",".",$3); print J"\t"$1"\t"$2"\t"$3}' "$src" > /tmp/lp.tsv
  sudo -u postgres psql -d energie -c "\copy lastprofil (jahr, typ, ts, kwh) FROM '/tmp/lp.tsv' (FORMAT text)"
  echo "$jahr: importiert"
done
EOF
  ssh "$HOST" 'sudo -u postgres psql -d energie -t -c "SELECT jahr, count(*) FROM lastprofil GROUP BY jahr ORDER BY jahr"'
}

systemd_install() {
  rsync -q "$API/energie-api.service" "$HOST:/tmp/"
  ssh "$HOST" 'sudo mv /tmp/energie-api.service /etc/systemd/system/ \
    && sudo systemctl daemon-reload \
    && sudo systemctl enable --now energie-api \
    && systemctl is-active energie-api'
}

case "$MODUS" in
  code)   rsync_code; restart; smoke ;;
  daten)  daten; rsync_code; restart; smoke ;;
  systemd) rsync_code; systemd_install ;;
  status) smoke; ssh "$HOST" 'pgrep -af "[u]vicorn main:app" | head -2' ;;
  *) echo "usage: deploy-pi5.sh [code|daten|systemd|status]"; exit 1 ;;
esac

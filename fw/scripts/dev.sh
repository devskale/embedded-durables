#!/usr/bin/env bash
# ESP32-C3 dev helper — wraps uv-managed esptool/mpremote.
# Usage: scripts/dev.sh <flash|erase|sync|console|info|reset|ota-serve|ota-push|ota-status>
set -euo pipefail

PORT="${PORT:-/dev/cu.usbmodem101}"
FW="${FW:-firmware/ESP32_GENERIC_C3-v1.29.0.bin}"
OTA_HOST="${OTA_HOST:-$(ifconfig | grep 'inet 192.168' | awk '{print $2}' | head -1)}"
OTA_FILE="${OTA_FILE:-ESP32_GENERIC_C3-v1.29.0.app-bin}"
OTA_PORT="${OTA_PORT:-8000}"

cmd="${1:-info}"
case "$cmd" in
  flash)
    [[ -f "$FW" ]] || { echo "firmware missing: $FW (see README)"; exit 1; }
    uv run esptool --port "$PORT" --chip esp32c3 write_flash 0x0 "$FW"
    ;;
  erase)
    uv run esptool --port "$PORT" --chip esp32c3 erase_flash
    ;;
  sync)
    uv run mpremote connect "port:$PORT" cp app/boot.py app/main.py app/config.py app/csi_dash.py app/dashboard.html :
    ;;
  console)
    exec uv run mpremote connect "port:$PORT"
    ;;
  status)
    # NUR HTTP — kein mpremote exec (exec macht Soft-Reset und stoppt main.py!)
    curl -s --max-time 6 "http://${DEV_IP:-192.168.0.209}/data" | python3 -c "
import json,sys
try:
    d=json.load(sys.stdin)
    print('OK  uptime',d['uptime_s'],'s | errors',d['errors'],'| mem',d['mem_free'],'B | pps',d['pts'][-1][3],'| label-idx',d['label'])
except Exception as e:
    print('DOWN:',e); sys.exit(1)"
    ;;
  info)
    # ACHTUNG: exec stoppt danach main.py — danach 'reset' ausführen!
    uv run mpremote connect "port:$PORT" exec \
      "import sys; print(sys.implementation); import network, bluetooth; print('wifi+ble stacks OK')"
    uv run mpremote connect "port:$PORT" reset >/dev/null 2>&1
    ;;
  reset)
    uv run mpremote connect "port:$PORT" reset
    ;;
  ota-serve)
    # Serve firmware/ over HTTP for on-device OTA pulls
    (cd firmware && exec python3 -m http.server "$OTA_PORT")
    ;;
  ota-push)
    # Trigger OTA on device (needs ota-serve running in another terminal)
    uv run mpremote connect "port:$PORT" exec \
      "import ota.update; ota.update.from_file('http://$OTA_HOST:$OTA_PORT/$OTA_FILE', reboot=True)"
    ;;
  ota-status)
    uv run mpremote connect "port:$PORT" exec "import ota.status; ota.status.status()"
    ;;
  dash)
    # Mac-Seite des CSI-Setups: Echo-Server starten + Device-Dashboard-URL
    lsof -ti :"$OTA_PORT" >/dev/null 2>&1 || echo "(echo_server auf $OTA_PORT fehlt — starte)"
    if ! lsof -ti :8124 >/dev/null 2>&1; then
      (/usr/bin/python3 scripts/echo_server.py --port 8124 --rate 100 > /tmp/echo_server.log 2>&1 &)
      sleep 1
    fi
    IP=$(uv run mpremote connect "port:$PORT" exec "import network; print(network.WLAN(network.STA_IF).ifconfig()[0])" 2>/dev/null | tail -1)
    echo "Dashboard: http://${IP:-?}/   (echo_server läuft auf :8124)"
    ;;
  *)
    echo "unknown: $cmd (flash|erase|sync|console|info|reset|ota-serve|ota-push|ota-status)" >&2; exit 2
    ;;
esac

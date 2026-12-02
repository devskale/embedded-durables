# Main application — runs after boot.py.
# Connects WiFi, reports IP, starts WebREPL (wireless REPL on ws://<ip>:8266).
import time

import network

from config import WIFI_SSID, WIFI_PASS, WEBREPL_PASS


def connect_wifi(ssid: str, pw: str, timeout_s: int = 20):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    try:
        wlan.config(dhcp_hostname="csi")  # im LAN als 'csi' anmelden (Router-abhängig)
    except (ValueError, OSError):
        pass
    if wlan.isconnected():
        return wlan
    print(f"[wifi] connecting to {ssid!r} ...")
    wlan.connect(ssid, pw)
    t0 = time.ticks_ms()
    while not wlan.isconnected():
        if time.ticks_diff(time.ticks_ms(), t0) > timeout_s * 1000:
            raise RuntimeError(f"wifi connect timeout after {timeout_s}s")
        time.sleep_ms(200)
    return wlan


try:
    # WiFi endlos retryen — nach WDT-Reboot muss das System immer wieder hochkommen
    while True:
        try:
            wlan = connect_wifi(WIFI_SSID, WIFI_PASS)
            break
        except RuntimeError as e:
            print(f"[main] wifi retry: {e}")
            time.sleep(5)
    ip = wlan.ifconfig()[0]
    print(f"[main] wifi connected, IP: {ip}")

    # Mark this firmware boot as good (disables IDF OTA rollback to previous slot)
    import ota.rollback

    ota.rollback.cancel()
    print("[main] ota rollback cancelled — boot marked good")

    import webrepl

    webrepl.start(password=WEBREPL_PASS)
    print(f"[main] webrepl: ws://{ip}:8266 (password in app/config.py)")

    # CSI-Dashboard (HTTP :80) — Traffic kommt vom Mac (echo_server)
    import csi_dash

    print(f"[main] dashboard: http://{ip}/")
    csi_dash.serve()
except RuntimeError as e:
    print(f"[main] ERROR: {e}")

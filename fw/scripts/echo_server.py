#!/usr/bin/env python3
"""TCP-Flood-Server für CSI-Level-1-Sensing.

Das ESP32 verbindet sich ZU diesem Server (device-initiiert — die bewiesen
funktionierende Richtung, vgl. OTA-Download) und der Server flutet den
Client mit Daten. Jedes beim Device ankommende Frame liefert einen
CSI-Sample (csi_read).

Usage:
    /usr/bin/python3 scripts/echo_server.py --port 8124 --rate 100
"""
import argparse
import socket
import threading
import time


def handle(conn: socket.socket, addr, rate: float, chunk: int) -> None:
    print(f"client {addr} connected — flooding at {rate} msg/s")
    interval = 1.0 / rate
    payload = b"f" * chunk
    sent = 0
    t0 = time.monotonic()
    t_next = t0
    try:
        while True:
            now = time.monotonic()
            if now >= t_next:
                conn.sendall(payload)
                sent += 1
                t_next += interval
                if t_next < now - 1:  # Drift-Korrektur
                    t_next = now
            else:
                time.sleep(min(0.002, max(0, t_next - now)))
    except (BrokenPipeError, ConnectionResetError, OSError):
        pass
    finally:
        dt = time.monotonic() - t0
        print(f"client {addr} gone — sent {sent} msgs ({sent / dt:.1f}/s)")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8124)
    p.add_argument("--rate", type=float, default=100.0, help="Nachrichten/s pro Client")
    p.add_argument("--chunk", type=int, default=64, help="Bytes pro Nachricht")
    args = p.parse_args()

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", args.port))
    srv.listen(2)
    print(f"listening on :{args.port}, flooding {args.rate} msg/s x {args.chunk} B")
    while True:
        conn, addr = srv.accept()
        threading.Thread(
            target=handle, args=(conn, addr, args.rate, args.chunk), daemon=True
        ).start()


if __name__ == "__main__":
    main()

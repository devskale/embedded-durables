#!/usr/bin/env python3
"""UDP-Traffic-Generator für CSI-Level-1-Sensing.

Sendet kleine UDP-Datagramme an das ESP32-Target. Jedes ankommende Frame
liefert am Device einen CSI-Sample (csi_read). Ohne eingehenden Traffic
keine CSI-Frames (MicroPython-Doku).

Usage:
    uv run scripts/traffic.py --target 192.168.0.209 --rate 50 --duration 10
"""
import argparse
import socket
import time


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--target", default=None, help="Device-IP (Unicast). Ohne --target: Directed Broadcast (ARP-frei, weckt CSI zuverlässig)")
    p.add_argument("--broadcast", action="store_true", help="Erzwingt Directed Broadcast statt Unicast")
    p.add_argument("--port", type=int, default=8123)
    p.add_argument("--rate", type=float, default=50.0, help="Pakete/s")
    p.add_argument("--duration", type=float, default=10.0, help="Sekunden")
    p.add_argument("--payload-size", type=int, default=64)
    args = p.parse_args()

    if args.target is None or args.broadcast:
        # Directed Broadcast des lokalen /16-Subnetzes — kein ARP nötig (L2-Broadcast),
        # erreicht das Device auch aus dem Modem-Sleep heraus zuverlässiger.
        target = ("255.255.255.255", args.port)  # limited broadcast — macOS-sicher
    else:
        target = (args.target, args.port)
    payload = b"x" * args.payload_size
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    interval = 1.0 / args.rate
    payload = b"x" * args.payload_size
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sent = 0
    t_end = time.monotonic() + args.duration
    t_next = time.monotonic()
    while time.monotonic() < t_end:
        now = time.monotonic()
        if now >= t_next:
            sock.sendto(payload, target)
            sent += 1
            t_next += interval
        else:
            time.sleep(min(0.001, t_next - now))
    print(f"sent {sent} packets to {target[0]}:{target[1]} "
          f"({sent / args.duration:.1f} pps effective)")


if __name__ == "__main__":
    main()

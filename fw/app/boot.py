# This file is executed on every boot (including wake from deep sleep).
import sys

print(f"[boot] {sys.implementation.name} {sys.implementation.version} on {sys.platform}")

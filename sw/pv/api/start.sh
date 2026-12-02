#!/bin/bash
# energie-api Start (auf pi5) — Prototyp-Betrieb per nohup
cd ~/apps/energie-api
nohup venv/bin/uvicorn main:app --host 0.0.0.0 --port 8008 > /tmp/energie-api.log 2>&1 &
echo "gestartet PID $!"

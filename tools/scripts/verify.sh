#!/usr/bin/env bash
# verify.sh — alle Verify-Gates, non-zero exit bei Fehlschlag
# Wird von `make verify` und CI aufgerufen. Agent-Regel: nie behaupten, immer ausführen.
set -u
cd "$(dirname "$0")/../.."
ROOT="$PWD"
FAIL=0

pass() { echo "✅ $1"; }
fail() { echo "❌ $1"; FAIL=1; }

# --- Gate 1: Bauteile-Lib Schema-Validierung ---
if python3 "$ROOT/tools/scripts/validate_components.py"; then
  pass "Bauteile-Lib: components.json valid gegen schema.json"
else
  fail "Bauteile-Lib: Schema-Validierung fehlgeschlagen"
fi

# --- Gate 2: PV-Modell Selftest (inkl. PVGIS-2020-Cross-Check) ---
if python3 "$ROOT/sw/pv/schaetzung.py" --selftest >/dev/null 2>&1; then
  pass "PV-Modell: schaetzung.py selftest"
else
  fail "PV-Modell: selftest fehlgeschlagen (läuft: python3 sw/pv/schaetzung.py --selftest)"
fi

# --- Gate 2b: Firmware-ertrag()-Port (identisch zur CPython-Referenz) ---
if python3 "$ROOT/fw/app/ertrag_mp.py" >/dev/null 2>&1; then
  pass "FW-Modul: ertrag_mp.py selftest (MicroPython-Port)"
else
  fail "FW-Modul: ertrag_mp.py selftest fehlgeschlagen"
fi

# --- Gate 3: DRC-Ergebnisse der Boards ---
for drc in pcb/*/drc_violations.json; do
  [ -e "$drc" ] || continue
  n=$(python3 -c "import json,sys; d=json.load(open('$drc')); v=d.get('violations', d if isinstance(d,list) else []); print(len(v))" 2>/dev/null || echo "?")
  board=$(dirname "$drc")
  if [ "$n" = "0" ]; then
    pass "DRC: $drc — 0 Verletzungen"
  elif [ -f "$board/.drc-wip" ]; then
    echo "⏳ DRC: $drc — $n Verletzungen (WIP-Board, als .drc-wip markiert — kein Gate)"
  else
    fail "DRC: $drc — $n Verletzungen (Board-Owner fixen, dann neu committen)"
  fi
done

# --- Gate 4: BOMs haben LCSC-Nummern ---
for bom in pcb/*/bom.csv; do
  [ -e "$bom" ] || continue
  if grep -qi "lcsc\|C[0-9]\{6,\}" "$bom"; then
    pass "BOM: $bom hat LCSC-Nummern"
  else
    fail "BOM: $bom — keine LCSC-Nummern gefunden"
  fi
done

# --- Gate 5: ADR-Struktur ---
for adr in docs/decisions/[0-9]*.md; do
  [ -e "$adr" ] || continue
  grep -q "^\*\*Status" "$adr" 2>/dev/null || grep -q "\*\*Status" "$adr" || { fail "ADR ohne Status: $adr"; continue; }
done
pass "ADRs: Struktur ok"

echo
[ $FAIL = 0 ] && echo "🎉 alle Gates grün" || echo "🚨 Gates fehlgeschlagen — siehe oben"
exit $FAIL

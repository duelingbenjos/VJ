#!/bin/bash
# usage: flash.sh [name filter] [track start seconds, default 56] [seconds per preset, default 20]
# Counts big full-screen flashes per second for each matching preset, from the brightness of every frame the
# real projectM renders. Prints FAIL after any preset over 2 a second.
source "$(dirname "$0")/common.sh"
FILTER="${1:-}"; START="${2:-56}"; SECS="${3:-20}"
for f in "$PRESETS/"*"$FILTER"*.milk; do
  [ -f "$f" ] || continue
  name=$(basename "$f" .milk | sed 's/Bog Couture - //')
  one "$f"; play "$START"; pm "luma fastlocale" "$T/one" 960 540 --fps=60
  sleep "$SECS"; kill $PID $AP 2>/dev/null; wait $PID $AP 2>/dev/null
  res=$(python3 "$HERE/flashcount.py" "$T/run.log") && tag="" || tag="  FAIL"
  printf "%-32s %s%s\n" "$name" "$res" "$tag"
done

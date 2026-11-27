#!/bin/bash
# usage: flash.sh [name filter] [track start seconds, default 56] [seconds per preset, default 20]
# Counts big full-screen flashes per second for each matching preset, from the brightness of every frame the
# real projectM renders, from 2.5 s after the preset's first frame until <seconds> after it (so 15 measures 12.5 s,
# whatever the app's load time). Prints FAIL after any preset over 2 a second.
source "$(dirname "$0")/common.sh"
FILTER="${1:-}"; START="${2:-56}"; SECS="${3:-20}"
for f in "$PRESETS/"*"$FILTER"*.milk; do
  [ -f "$f" ] || continue
  name=$(basename "$f" .milk | sed 's/Bog Couture - //')
  one "$f"; start "luma fastlocale" "$T/one" 960 540 "$START" --fps=60
  if [ $? -eq 1 ]; then stop; printf "%-32s %s\n" "$name" "NO FRAME (projectM quit, or no display)  FAIL"; continue; fi
  sleep "$SECS"; stop
  res=$(python3 "$HERE/flashcount.py" "$T/run.log") && tag="" || tag="  FAIL"
  printf "%-32s %s%s\n" "$name" "$res" "$tag"
done

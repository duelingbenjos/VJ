#!/bin/bash
# usage: scope.sh <track start seconds> <out.png>
# A 16-second timeline of what the beat engine hears. Rows, top to bottom: kick, snare, hat, capped strobe,
# energy, drop, rush, tops, mid level, treble level.
source "$(dirname "$0")/common.sh"
mkdir -p "$T/scope"; python3 "$HERE/gen_scope.py" "$T/scope" >/dev/null
play "$1"; pm "glcheck fastlocale" "$T/scope" 960 400 --fps=60; window
sleep 16.3; screencapture -x -o -l "$WID" "$2"; kill $PID $AP 2>/dev/null; wait $PID $AP 2>/dev/null; echo "wrote $2"

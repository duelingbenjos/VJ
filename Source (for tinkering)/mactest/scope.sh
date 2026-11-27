#!/bin/bash
# usage: scope.sh <track start seconds> <out.png>
# A 16-second timeline of what the beat engine hears. Rows, top to bottom: kick, snare, hat, capped strobe,
# energy, drop, rush, tops, mid level, treble level.
source "$(dirname "$0")/common.sh"
mkdir -p "$T/scope"; python3 "$HERE/gen_scope.py" "$T/scope" >/dev/null
start "glcheck fastlocale" "$T/scope" 960 400 "$1" --fps=60
[ $? -ne 1 ] || { stop; echo "NO FRAME (projectM quit, or no display)"; exit 1; }
sleep 16.0; shot "$2"; stop; echo "wrote $2"

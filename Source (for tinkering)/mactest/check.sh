#!/bin/bash
# usage: check.sh [name filter] [track start seconds, default 56] [output folder]
# For each matching preset: runs it in the real projectM with the test track, reports whether both shaders
# translated and compiled (projectM itself hides such failures), and saves a 2x2 sheet of four moments.
source "$(dirname "$0")/common.sh"
FILTER="${1:-}"; START="${2:-56}"; OUT="${3:-$T/review}"; mkdir -p "$OUT"
for f in "$PRESETS/"*"$FILTER"*.milk; do
  [ -f "$f" ] || continue
  num=$(basename "$f" | sed -E 's/Bog Couture - ([0-9]+) .*/\1/'); name=$(basename "$f" .milk | sed 's/Bog Couture - //')
  one "$f"; play "$START"; pm "glcheck fastlocale" "$T/one" 960 540 --fps=60; window
  for k in 2.0 3.0 2.2 2.5; do sleep $k; screencapture -x -o -l "$WID" "$OUT/_$k.png" 2>/dev/null; done
  kill $PID $AP 2>/dev/null; wait $PID $AP 2>/dev/null
  w=$(grep -c "^SRC [0-9]* w" "$T/run.log"); c=$(grep -c "^SRC [0-9]* c" "$T/run.log"); fails=$(grep "^COMPILEFAIL" "$T/run.log" | cut -c1-400)
  status="OK"; [ "$w" -ge 1 ] || status="WARP NOT TRANSLATED"; [ "$c" -ge 1 ] || status="$status COMP NOT TRANSLATED"; [ -z "$fails" ] || status="COMPILE FAILED"
  printf "%-34s %s\n" "$name" "$status"; [ -z "$fails" ] || echo "    $fails"
  ffmpeg -y -loglevel error -i "$OUT/_2.0.png" -i "$OUT/_3.0.png" -i "$OUT/_2.2.png" -i "$OUT/_2.5.png" -filter_complex \
    "[0]scale=640:-1[a];[1]scale=640:-1[b];[2]scale=640:-1[c];[3]scale=640:-1[d];[a][b]hstack[t];[c][d]hstack[u];[t][u]vstack" "$OUT/$num.jpg" 2>/dev/null
  rm -f "$OUT"/_*.png
done

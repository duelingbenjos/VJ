#!/bin/bash
# usage: modes.sh <out.jpg> "<part of a preset name>:<number of scenes>" [more...]
# BOG_BUILDER=build_presets7a.py picks another builder (default build_presets6.py; mixer.py for "Mix Grid - ..." and
# "Mix Test - ..."). One frame of every scene of a multi-scene preset, tiled into one picture, so each scene can
# be looked at without waiting for it to come round. Each scene is pinned with BOG_MODE and captured in the
# steady groove of the test track, BOG_SHOT seconds (default 4) after its first frame. Several presets are
# stacked one above the other.
source "$(dirname "$0")/common.sh"
SRC="$HERE/.."; W="$T/modes"; OUT="$1"; shift; rm -rf "$W"; mkdir -p "$W"; parts=(); pfc=""; plab=""; j=0
for spec in "$@"; do
  FRAG="${spec%%:*}"; N="${spec##*:}"; ins=(); fc=""
  for ((k = 0; k < N; k++)); do
    mkdir -p "$W/p$j-$k"
    (cd "$SRC" && BOG_MODE=$k BOG_OUT="$W/p$j-$k" python3 -B "${BOG_BUILDER:-build_presets6.py}" "$FRAG" > /dev/null)
    start "glcheck fastlocale" "$W/p$j-$k" 960 540 100 --fps=60
    [ $? -ne 1 ] || { stop; echo "$FRAG scene $k: NO FRAME (projectM quit, or no display)"; exit 1; }
    sleep "${BOG_SHOT:-4}"; shot "$W/$j-$k.png"; stop
    ins+=(-i "$W/$j-$k.png"); fc="$fc[$k]scale=640:-1[s$k];"
  done
  case "$N" in
    1) lay="[s0]null" ;;
    2) lay="[s0][s1]hstack" ;;
    3) lay="[s0][s1][s2]hstack=3" ;;
    4) lay="[s0][s1]hstack[t];[s2][s3]hstack[u];[t][u]vstack" ;;
    5) lay="[s0][s1][s2]hstack=3[t];[s3][s4]hstack[u0];[u0]pad=1920:ih[u];[t][u]vstack" ;;
    6) lay="[s0][s1][s2]hstack=3[t];[s3][s4][s5]hstack=3[u];[t][u]vstack" ;;
    8) lay="[s0][s1][s2][s3]hstack=4[t];[s4][s5][s6][s7]hstack=4[u];[t][u]vstack" ;;
    9) lay="[s0][s1][s2]hstack=3[t];[s3][s4][s5]hstack=3[u];[s6][s7][s8]hstack=3[v];[t][u][v]vstack=3" ;;
    *) echo "no layout for $N scenes (1-6, 8 or 9)"; exit 1 ;;
  esac
  ffmpeg -y -loglevel error "${ins[@]}" -filter_complex "$fc$lay" -frames:v 1 "$W/part$j.jpg" || exit 1
  parts+=(-i "$W/part$j.jpg"); pfc="$pfc[$j]scale=1100:-1[v$j];"; plab="$plab[v$j]"; j=$((j + 1))
done
if [ "$j" -eq 1 ]; then cp "$W/part0.jpg" "$OUT"; else ffmpeg -y -loglevel error "${parts[@]}" -filter_complex "$pfc${plab}vstack=$j" -frames:v 1 "$OUT"; fi
ls "$OUT"

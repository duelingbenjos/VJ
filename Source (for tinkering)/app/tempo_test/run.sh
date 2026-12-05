#!/bin/bash
# The beat tracker's offline test (frontend/BeatTracker.cpp, the code Bog Couture.app runs), no app and no rig needed.
#   run.sh synth                      synthetic tunes at 160-200 BPM (drum and bass, half-time, gabba), scored against
#                                     their known beats, bars and phrases
#   run.sh <audio file> [seconds] [-v] [--timeline]
#                                     a real track or set (anything ffmpeg reads), scored against an offline reference
# Builds into ~/Library/Caches/BogCoutureXmasApp/tempo_test (needs Xcode's clang and, for real audio, ffmpeg).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
W="${BOG_APP_WORK:-$HOME/Library/Caches/BogCoutureXmasApp}/tempo_test"
mkdir -p "$W"
clang++ -O2 -std=c++17 -o "$W/tempo_test" "$HERE/tempo_test.cpp" "$HERE/../frontend/BeatTracker.cpp"
if [ "${1:-}" = synth ]; then
  shift
  for spec in "160 dnb 5" "172 dnb 3" "174 dnb 0" "174.5 halftime 7" "185 gabba 2" "200 dnb 11" "165 halftime 13"; do
    set -- $spec
    "$W/tempo_test" --synth "$1" --style "$2" --start-bar "$3" --seconds 200
  done
  exit 0
fi
F="$1"; shift
SECS=""; EXTRA=()
for a in "$@"; do case "$a" in -*) EXTRA+=("$a") ;; *) SECS="$a" ;; esac; done
ffmpeg -hide_banner -loglevel error ${SECS:+-t "$SECS"} -i "$F" -ac 2 -ar 44100 -f f32le - |
  "$W/tempo_test" --raw --name "$(basename "$F")" "${EXTRA[@]+"${EXTRA[@]}"}"

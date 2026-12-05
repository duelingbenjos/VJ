#!/bin/bash
# The mood detector's offline test (frontend/MoodDetector.cpp with frontend/BeatTracker.cpp, the code Bog Couture.app
# runs), no app and no rig needed.
#   run.sh <audio file> [seconds] [options]     a real track or set (anything ffmpeg reads): the reads every 10 s,
#                                               changeovers, breakdowns, chapters (and where each landed on the beat
#                                               clock), a letter-a-minute timeline and a summary
# options: --window 40 --hold 40 --min 270 --max 600 --sparse 90 (seconds; the app's settings), --features (CSV, every
# 10 s), --quiet (only the chapters and the summary)
# Builds into ~/Library/Caches/BogCoutureXmasApp/mood_test (needs Xcode's clang and ffmpeg).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
W="${BOG_APP_WORK:-$HOME/Library/Caches/BogCoutureXmasApp}/mood_test"
mkdir -p "$W"
clang++ -O2 -std=c++17 -o "$W/mood_test" "$HERE/mood_test.cpp" "$HERE/../frontend/MoodDetector.cpp" "$HERE/../frontend/BeatTracker.cpp"
F="$1"; shift
SECS=""; EXTRA=()
while [ $# -gt 0 ]; do
  case "$1" in
    --features|--quiet) EXTRA+=("$1") ;;
    --*) EXTRA+=("$1" "$2"); shift ;;
    *) SECS="$1" ;;
  esac
  shift
done
ffmpeg -hide_banner -loglevel error ${SECS:+-t "$SECS"} -i "$F" -ac 2 -ar 44100 -f f32le - |
  "$W/mood_test" --raw --name "$(basename "$F")" "${EXTRA[@]+"${EXTRA[@]}"}"

#!/bin/bash
# One-off setup for the Mac test tools. Makes a private, re-signed copy of the Steam projectM app (the
# original refuses injected libraries), builds the small libraries the tools inject, and converts a
# test track. usage: setup.sh [track.mp3 or .wav]   (default: the first .mp3 in the pack's root folder)
# To test our own build instead (Source (for tinkering)/app), keep it in its own test folder:
#   BOG_TEST_DIR=~/Library/Caches/BogCoutureTestOwn PROJECTM_APP=~/Applications/"Bog Couture.app" ./setup.sh
# and run any tool with the same BOG_TEST_DIR.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
T="${BOG_TEST_DIR:-$HOME/Library/Caches/BogCoutureTest}"; mkdir -p "$T"
SRC="${PROJECTM_APP:-$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app}"
rm -rf "$T/projectM.app"; cp -R "$SRC" "$T/projectM.app"; codesign --force --deep -s - "$T/projectM.app" 2>/dev/null
SDL="$T/projectM.app/Contents/PlugIns/libSDL2-2.0.0.dylib"
for n in glcheck luma fpscount; do
  clang -O2 -Wno-deprecated-declarations -dynamiclib -o "$T/$n.dylib" "$HERE/$n.c" "$SDL" -framework OpenGL
done
clang++ -O2 -std=c++17 -dynamiclib -o "$T/fastlocale.dylib" "$HERE/../launcher/fastlocale.cpp"
swiftc -O -o "$T/winid" "$HERE/winid.swift" 2>/dev/null
TRACK="${1:-$(ls "$ROOT"/*.mp3 2>/dev/null | head -1)}"
[ -n "$TRACK" ] && ffmpeg -hide_banner -loglevel error -y -i "$TRACK" -ac 2 -ar 44100 "$T/track.wav" && echo "test track: $TRACK"
echo "ready: $T"

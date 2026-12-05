#!/bin/bash
# Setup for the Mac test tools: once, and again after each rebuild of our app (Source (for tinkering)/app). Makes the
# rig's own copy of the app (re-signed, so it accepts injected libraries), builds the small libraries the tools
# inject, and converts a test track. usage: setup.sh [track.mp3 or .wav]   (default: the first .mp3 in the pack's
# root folder; only the first time, or when one is given)
# Default (the Xmas fork): ~/Applications/Bog Couture Xmas.app into ~/Library/Caches/BogCoutureTestXmas. The old Steam copy:
#   BOG_TEST_DIR=~/Library/Caches/BogCoutureTest ./setup.sh          (PROJECTM_APP=<an .app> copies another app)
# It queues for the rig like the tools, so it never swaps the app under a test that is running.
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
BOG_RIG_SETUP=1; source "$HERE/common.sh"; unset BOG_RIG_SETUP
set -euo pipefail
case "$T" in
  */BogCoutureTest) SRC_APP="$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app" ;;
  *) SRC_APP="$HOME/Applications/Bog Couture Xmas.app" ;;
esac
SRC_APP="${PROJECTM_APP:-$SRC_APP}"
[ -d "$SRC_APP" ] || { echo "no app at $SRC_APP"; exit 1; }
rm -rf "$T/projectM.app"; cp -R "$SRC_APP" "$T/projectM.app"
# a background-only app can never become the active app, so a test window never takes the keyboard (SDL_MAC_BACKGROUND_APP
# alone did not stop it: once macOS had let one test copy come to the front, every new one did)
/usr/libexec/PlistBuddy -c "Add :LSBackgroundOnly bool true" "$T/projectM.app/Contents/Info.plist" 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Set :LSBackgroundOnly true" "$T/projectM.app/Contents/Info.plist"
# test copies draw at full Retina, like Steam's (the installed app already does; common.sh's pm passes --renderWidth=0
# so the picture is full size too)
/usr/libexec/PlistBuddy -c "Set :NSHighResolutionCapable true" "$T/projectM.app/Contents/Info.plist" 2>/dev/null
codesign --force --deep -s - "$T/projectM.app" 2>/dev/null
SDL="$T/projectM.app/Contents/PlugIns/libSDL2-2.0.0.dylib"
for n in glcheck luma fpscount ftlog; do
  clang -O2 -Wno-deprecated-declarations -dynamiclib -o "$T/$n.dylib" "$HERE/$n.c" "$SDL" -framework OpenGL
done
clang++ -O2 -std=c++17 -dynamiclib -o "$T/fastlocale.dylib" "$HERE/../launcher/fastlocale.cpp"
swiftc -O -o "$T/winid" "$HERE/winid.swift" 2>/dev/null
mkdir -p "$T/settings"
if [ $# -gt 0 ] || [ ! -f "$T/track.wav" ]; then
  TRACK="${1:-$(ls "$ROOT"/*.mp3 2>/dev/null | head -1)}"
  [ -n "$TRACK" ] && ffmpeg -hide_banner -loglevel error -y -i "$TRACK" -ac 2 -ar 44100 "$T/track.wav" && echo "test track: $TRACK"
fi
echo "ready: $T (a copy of $SRC_APP)"

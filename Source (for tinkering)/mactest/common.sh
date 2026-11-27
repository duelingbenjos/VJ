# Shared settings for the Mac test tools. Source this; do not run it.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"                       # the folder holding "Bog Couture" and README.txt
PACK="$ROOT/Bog Couture"
PRESETS="${BOG_PRESETS:-$PACK/presets}"                 # BOG_PRESETS=<folder> tests presets from somewhere else
T="${BOG_TEST_DIR:-$HOME/Library/Caches/BogCoutureTest}"  # private projectM copy, built tools, test audio
APP="$T/projectM.app/Contents/MacOS/projectM"
[ -x "$APP" ] || APP="$T/projectM.app/Contents/MacOS/Bog Couture"     # our own build (setup.sh with PROJECTM_APP=~/Applications/Bog Couture.app)
TRACK_WAV="$T/track.wav"
[ -x "$APP" ] || { echo "Run setup.sh first (nothing built in $T)"; exit 1; }
# One rig, many callers: each tool holds this lock for its whole run, so several sessions can queue for the rig
# safely. A tool started by another tool (stage.sh runs check.sh) inherits the lock. A lock whose holder has
# died is taken over, and anything a killed run left playing is stopped first.
if [ -z "${BOG_RIG_LOCKED:-}" ]; then
  while ! mkdir "$T/rig.lock" 2>/dev/null; do
    lp=$(cat "$T/rig.lock/pid" 2>/dev/null)
    if [ -n "$lp" ] && ! kill -0 "$lp" 2>/dev/null; then rm -rf "$T/rig.lock"; continue; fi
    sleep 2
  done
  echo $$ > "$T/rig.lock/pid"; export BOG_RIG_LOCKED=1
  trap 'rm -rf "$T/rig.lock"' EXIT; trap 'exit 143' TERM INT
  pkill -f "$T/projectM.app" 2>/dev/null; pkill -f "$TRACK_WAV" 2>/dev/null
fi
# pm <libs separated by spaces> <preset dir> <width> <height> [extra projectM flags] : start projectM in the background, PID in $PID
pm() {
  local libs="" l; for l in $1; do libs="$libs:$T/$l.dylib"; done; local dir="$2" w="$3" h="$4"; shift 4
  DYLD_INSERT_LIBRARIES="${libs#:}" "$APP" --audioDevice="BlackHole 2ch" --presetPath="$dir" --texturePath="$PACK/textures" \
    --shuffleEnabled=0 --presetDuration=600 --transitionDuration=1 --hardCutsEnabled=0 --fullscreen=0 \
    --width="$w" --height="$h" ${BOG_MONITOR:+--monitor="$BOG_MONITOR"} "$@" > "$T/run.log" 2>&1 &
  PID=$!
}
# play <start seconds> : play the test track into BlackHole only (silent on the speakers), PID in $AP
play() {
  if [ -n "${BOG_NO_PLAY:-}" ]; then sleep 600 & AP=$!; return; fi     # BOG_NO_PLAY=1: use whatever is already playing
  local idx; idx=$(ffmpeg -hide_banner -f lavfi -i "sine=d=0.1" -f audiotoolbox -list_devices true - 2>&1 | grep "BlackHole 2ch" | sed -E 's/.*\[([0-9]+)\] +BlackHole.*/\1/')
  ffmpeg -hide_banner -loglevel error -re -ss "$1" -i "$TRACK_WAV" -f audiotoolbox -audio_device_index "$idx" - &
  AP=$!
}
one() { rm -rf "$T/one"; mkdir -p "$T/one"; cp "$1" "$T/one/"; }   # a preset folder holding just this preset
window() { WID=""; local i; for i in $(seq 1 40); do WID=$("$T/winid" "$PID"); [ -n "$WID" ] && break; sleep 0.25; done; }

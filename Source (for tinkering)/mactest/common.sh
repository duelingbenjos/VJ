# Shared settings and helpers for the Mac test tools. Source this; do not run it. Sourcing it also takes the rig
# for the rest of the script (the lock, below), unless BOG_RIG_NOLOCK=1.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"                       # the folder holding "Bog Couture" and README.txt
PACK="$ROOT/Bog Couture"
PRESETS="${BOG_PRESETS:-$PACK/presets}"                 # BOG_PRESETS=<folder> tests presets from somewhere else
T="${BOG_TEST_DIR:-$HOME/Library/Caches/BogCoutureTestXmas}"  # the rig's copy of the Xmas app, built tools, test audio
                                                        # (the party pack's rig uses BogCoutureTestOwn; the queue below is shared)
                                                        # (BOG_TEST_DIR=~/Library/Caches/BogCoutureTest: the old Steam copy)
APP="$T/projectM.app/Contents/MacOS/Bog Couture Xmas"   # our app (setup.sh copies ~/Applications/Bog Couture Xmas.app)
[ -x "$APP" ] || APP="$T/projectM.app/Contents/MacOS/Bog Couture"     # a party pack copy (PROJECTM_APP)
[ -x "$APP" ] || APP="$T/projectM.app/Contents/MacOS/projectM"     # the Steam one
TRACK_WAV="$T/track.wav"
RIG="${BOG_RIG_DIR:-$HOME/Library/Caches/BogCoutureRig}"   # the queue, shared by every test folder (one BlackHole, one screen)
CACHES="$(dirname "$T")"                                # where the test folders are (BogCoutureTest*)
export SDL_MAC_BACKGROUND_APP=1                         # with the copy marked background-only (setup.sh), test windows never
                                                        # take the keyboard focus from whoever is at the Mac
export BOG_SETTINGS_DIR="${BOG_SETTINGS_DIR:-$T/settings}"   # our app keeps its settings, keys, log and lab here, not in Benji's
case "${BOG_SETTINGS_DIR%/}" in
  "$HOME/Library/Application Support/Bog Couture"|"$HOME/Library/Application Support/Bog Couture Xmas") echo "BOG_SETTINGS_DIR must not be the real settings folder"; exit 1 ;;
esac
[ -n "${BOG_RIG_SETUP:-}" ] || [ -x "$APP" ] || { echo "Run setup.sh first (nothing built in $T)"; exit 1; }

# ---------------------------------------------------------------------------------------------------- the lock
# One rig, many callers, first come first served. Each tool takes a numbered ticket in $RIG/queue and runs when its
# ticket is the oldest one whose owner is still alive, so nobody can take the rig out of turn. Tickets of processes
# that have died are thrown away by whoever sees them first, so a holder that dies frees the rig; whatever a killed
# run left playing is stopped when the next one starts. Waiting costs nothing: a check every 0.2 s.
# A tool started by a tool (stage.sh runs check.sh), or by anything holding the rig, inherits it. To hold the rig
# across several steps:  ./rig.sh run <command>  (or source this file at the top of your own script), and across
# separate shell calls:  ./rig.sh hold, then BOG_RIG_HOLD=<pid> ./tool.sh ..., then ./rig.sh release <pid>.
# The old lock (rig.lock in a test folder) is still taken and respected, for anything that uses it.

_rig_ancestor() {      # <pid>: is it this process or one of its parents?
  [ -n "$1" ] || return 1
  ps -axo pid=,ppid= | awk -v me=$$ -v want="$1" '{ pp[$1] = $2 } END { for (p = me; p > 1; p = pp[p]) if (p == want) exit 0; exit 1 }'
}
_rig_head() {          # prints the oldest live ticket, throwing away the dead ones in front of it
  local f p
  for f in "$RIG/queue/"[0-9]*; do
    [ -f "$f" ] || continue
    p=${f##*.}
    if kill -0 "$p" 2>/dev/null && [ "$(ps -o lstart= -p "$p" 2>/dev/null)" = "$(head -1 "$f" 2>/dev/null)" ]; then
      echo "$f"; return 0
    fi
    rm -f "$f"
  done
  return 1
}
_rig_ticket() {        # <owner pid> <what>: a new ticket at the back of the queue; prints its path
  local n top i=0
  mkdir -p "$RIG/queue" || return 1
  until mkdir "$RIG/queue/.mutex" 2>/dev/null; do      # held for a few milliseconds while the number goes up
    i=$((i + 1)); [ "$i" -lt 150 ] || { rm -rf "$RIG/queue/.mutex"; i=0; }   # 3 s: its owner died inside it
    sleep 0.02
  done
  n=$(cat "$RIG/queue/.last" 2>/dev/null); case "$n" in ''|*[!0-9]*) n=0 ;; esac
  top=$(ls "$RIG/queue" | grep '^[0-9]' | tail -1); top=${top%%.*}; top=$((10#${top:-0}))
  [ "$top" -le "$n" ] || n=$top; n=$((n + 1))           # never lower than a ticket already out
  echo "$n" > "$RIG/queue/.last"
  { ps -o lstart= -p "$1"; echo "$2"; date +%s; } > "$RIG/queue/.t$1"
  mv "$RIG/queue/.t$1" "$(printf '%s/queue/%09d.%s' "$RIG" "$n" "$1")"
  rmdir "$RIG/queue/.mutex"
  printf '%s/queue/%09d.%s\n' "$RIG" "$n" "$1"
}
_rig_old_locks() {     # prints "<lock> <pid>" for every old-style rig.lock held by a live process
  local l p seen=
  for l in "$CACHES/"BogCoutureTest*/rig.lock "$T/rig.lock"; do
    [ -d "$l" ] || continue
    case "$l" in "$T/rig.lock") [ -z "${seen:-}" ] || continue; seen=1 ;; esac     # listed once
    p=$(cat "$l/pid" 2>/dev/null)
    if [ -n "$p" ] && kill -0 "$p" 2>/dev/null; then echo "$l $p"
    elif [ -n "$p" ] || [ $(( $(date +%s) - $(stat -f %m "$l" 2>/dev/null || date +%s) )) -gt 5 ]; then rm -rf "$l"   # dead
    else echo "$l ?"; fi                                 # just made: its pid is about to be written
  done
}
_rig_wait() {          # <my ticket>: returns once it is the oldest ticket and no old-style lock is held
  local me="$1" head old msg said="" n
  while [ -f "$me" ]; do
    head=$(_rig_head)
    if [ "$head" = "$me" ]; then
      old=$(_rig_old_locks)
      if [ -z "$old" ] && mkdir "$T/rig.lock" 2>/dev/null; then echo "${me##*.}" > "$T/rig.lock/pid"; return 0; fi
      msg="waiting for an old-style lock: ${old:-$T/rig.lock}"
    else
      n=$(ls "$RIG/queue" | awk -v me="${me##*/}" '/^[0-9]/ && $0 < me' | wc -l | tr -d ' ')
      msg="waiting, $n ahead; running now: $(sed -n 2p "$head" 2>/dev/null)"
      [ -f "$head" ] || msg="$said"                    # it has just finished: nothing to say
    fi
    [ "$msg" = "$said" ] || { echo "rig: $msg" >&2; said=$msg; }
    sleep 0.2
  done
  return 1
}
_rig_release() {
  [ -z "${PID:-}" ] || kill $PID 2>/dev/null; [ -z "${AP:-}" ] || kill $AP 2>/dev/null     # this tool's projectM and track
  [ "$(cat "$T/rig.lock/pid" 2>/dev/null)" = "${_RIG_TICKET##*.}" ] && rm -rf "$T/rig.lock"
  rm -f "$_RIG_TICKET"
  [ -z "${_RIG_USE:-}" ] || rm -f "$_RIG_USE"
}
# rig_lock [what]: take the rig for this process (or inherit it); it is let go when the process exits
rig_lock() {
  local head hp l p t0=$SECONDS
  mkdir -p "$T" "$RIG/queue"
  head=$(_rig_head); hp=${head##*.}
  _rig_ancestor "$hp" && return 0                                    # a parent holds it
  while read -r l p; do _rig_ancestor "$p" && return 0; done < <(_rig_old_locks)   # a parent holds it the old way
  if [ -n "${BOG_RIG_HOLD:-}" ]; then
    if [ "$BOG_RIG_HOLD" = "$hp" ] && [ -f "$RIG/hold.$hp/held" ]; then           # rig.sh hold: in use while this runs
      mkdir -p "$RIG/hold.$hp/users"; _RIG_USE="$RIG/hold.$hp/users/$$"; : > "$_RIG_USE"
      trap 'rm -f "$_RIG_USE"' EXIT; trap 'exit 143' TERM INT HUP
      return 0
    fi
    echo "rig: BOG_RIG_HOLD=$BOG_RIG_HOLD does not hold the rig (released, or idle too long): queueing" >&2
  fi
  _RIG_TICKET=$(_rig_ticket $$ "${1:-$(basename "$0")} [$(basename "$T")] since $(date +%H:%M:%S)") || exit 1
  trap '_rig_release' EXIT; trap 'exit 143' TERM INT HUP
  _rig_wait "$_RIG_TICKET" || { echo "rig: my ticket was thrown away"; exit 1; }
  [ $((SECONDS - t0)) -lt 2 ] || echo "rig: got the rig after $((SECONDS - t0)) s" >&2
  export BOG_RIG_LOCKED=$$
  # whatever a killed run left behind, in any test folder
  pkill -f "^$CACHES/BogCoutureTest[^/]*/projectM.app/Contents/MacOS/" 2>/dev/null
  pkill -f "^ffmpeg .*$CACHES/BogCoutureTest[^/]*/track.wav" 2>/dev/null
  return 0
}
[ -n "${BOG_RIG_NOLOCK:-}" ] || rig_lock "$(basename "$0") $*"

# ---------------------------------------------------------------------------------------------------- running projectM
# pm <libs separated by spaces> <preset dir> <width> <height> [extra projectM flags] : start projectM in the background,
# PID in $PID. Our app starts from its default settings every time (in $T/settings; the lab presets there are kept).
pm() {
  local libs="" l; for l in $1; do libs="$libs:$T/$l.dylib"; done; local dir="$2" w="$3" h="$4"; shift 4
  if [ "${BOG_SETTINGS_DIR%/}" = "$T/settings" ]; then
    mkdir -p "$T/settings"; rm -f "$T/settings/"*.properties "$T/settings/"*.ini "$T/settings/keys.txt"*
  fi
  rm -f "$T/shot.req"
  # our app draws the picture smaller and scales it up (bogCouture.renderWidth, 1400 by default): full size here, to
  # compare with Steam's. BOG_RENDER_WIDTH=<n> tests another size.
  local own=(); case "$APP" in */"Bog Couture"|*/"Bog Couture Xmas") own=(--renderWidth="${BOG_RENDER_WIDTH:-0}") ;; esac
  BOG_SHOT_REQ="$T/shot.req" DYLD_INSERT_LIBRARIES="${libs#:}" "$APP" --audioDevice="BlackHole 2ch" --presetPath="$dir" --texturePath="$PACK/textures" \
    --shuffleEnabled=0 --presetDuration=600 --transitionDuration=1 --hardCutsEnabled=0 --fullscreen=0 \
    --width="$w" --height="$h" ${BOG_MONITOR:+--monitor="$BOG_MONITOR"} ${own[@]+"${own[@]}"} "$@" > "$T/run.log" 2>&1 &
  PID=$!
}
# play <start seconds> : play the test track into BlackHole only (silent on the speakers), PID in $AP
play() {
  if [ -n "${BOG_NO_PLAY:-}" ]; then sleep 600 & AP=$!; return; fi     # BOG_NO_PLAY=1: use whatever is already playing
  [ -n "${_BH:-}" ] || _BH=$(ffmpeg -hide_banner -f lavfi -i "sine=d=0.1" -f audiotoolbox -list_devices true - 2>&1 | grep "BlackHole 2ch" | sed -E 's/.*\[([0-9]+)\] +BlackHole.*/\1/')
  ffmpeg -hide_banner -loglevel error -re -ss "$1" -i "$TRACK_WAV" -f audiotoolbox -audio_device_index "$_BH" - &
  AP=$!
}
# wait_log <pattern> <seconds>: until run.log has a line matching it; 1 if it never comes or projectM has quit
wait_log() {
  local i
  for ((i = 0; i < ${2:-30} * 10; i++)); do
    grep -q "$1" "$T/run.log" 2>/dev/null && return 0
    kill -0 "$PID" 2>/dev/null || return 1
    sleep 0.1
  done
  return 1
}
# start <libs> <preset dir> <width> <height> <track start seconds> [extra projectM flags]: projectM on that preset, the
# test track starting as the preset loads; returns once the preset's first frame is on screen, with WID = its window.
# Times are counted from there, not from the launch: our app takes 3-5 s to get there (texture preload, then the
# shaders), the Steam one under 1 s. The first frame is the FRAME1 line glcheck.dylib and luma.dylib write.
# Returns 1 if projectM showed no preset (it has quit, or the display is asleep), 2 if it never logged FRAME1
# (the preset's shaders never reached the driver; check.sh says why), with the time taken from then on.
start() {
  local at="$5"; pm "$1" "$2" "$3" "$4" "${@:6}"; AP=""
  wait_log "Displaying preset: " 60 || { echo "projectM showed no preset in 60 s (quit, or no display?)" >&2; return 1; }
  play "$at"
  if ! wait_log "^FRAME1 " 20; then
    kill -0 "$PID" 2>/dev/null || return 1
    echo "no FRAME1 from projectM: timing from now" >&2; window; return 2
  fi
  window
}
# shot <out.png>: the frame on screen now. glcheck.dylib and luma.dylib read it back at the next buffer swap: exact to
# the frame, and no window server (screencapture of a test window in the background took 1-10 s, sometimes failing).
# Returns as soon as the frame is saved; the PNG is made in the background and is there once stop has returned.
# Falls back on screencapture of the window if the library does not answer within 2 s.
shot() {
  local ppm="$1.ppm" i
  rm -f "$ppm"; echo "$ppm" > "$T/shot.req.tmp"; mv "$T/shot.req.tmp" "$T/shot.req"
  for ((i = 0; i < 100; i++)); do [ -f "$ppm" ] && break; sleep 0.02; done
  if [ -f "$ppm" ]; then (ffmpeg -v error -y -i "$ppm" "$1"; rm -f "$ppm") & _SHOTS="${_SHOTS:-} $!"
  else rm -f "$T/shot.req"; screencapture -x -o -l "$WID" "$1" 2>/dev/null; fi
}
stop() { kill $PID $AP 2>/dev/null; wait $PID $AP ${_SHOTS:-} 2>/dev/null; PID=""; AP=""; _SHOTS=""; }
one() { rm -rf "$T/one"; mkdir -p "$T/one"; cp "$1" "$T/one/"; }   # a preset folder holding just this preset
window() { WID=""; local i; for i in $(seq 1 40); do WID=$("$T/winid" "$PID"); [ -n "$WID" ] && break; sleep 0.25; done; }

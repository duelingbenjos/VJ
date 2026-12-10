#!/bin/bash
# Records Bog Couture playing a track, on Linux, with no screen: the app draws on the GPU in an offscreen window,
# swapgrab.so (LD_PRELOAD) hands each frame to ffmpeg, a PipeWire virtual microphone ("BogVideo") carries the track
# into the app, and the phone remote's API steps through looks. The HUD (with FPS) is on. The track is muxed in last.
#
#   record.sh <track> [seconds] [out.mp4] [look name ...]
#
# Looks: the names in mixer_groups.txt (the look browser's). None given: eight of them, spread through the file.
# Needs the app (app/build_linux.sh), ffmpeg, PipeWire (pw-loopback, pw-play) and a C compiler.
# The app runs with BOG_SETTINGS_DIR, so its settings, keys and lab are its own and Benji's are never touched.
# Env: BOG_REC_W / BOG_REC_H (1280x720), BOG_REC_WARMUP (seconds each look plays before the take, default 4: every
#      look is played once first, so its lab presets are made and compiled before the take and not during it),
#      BOG_REC_FROM (where in the track the take starts, in seconds; default 0),
#      BOG_REC_CAP (the app's frame cap, projectM.fps; default 60; 0 = uncapped, with vertical sync off as it is here),
#      BOG_REC_GRABFPS (the recording's clock: frames a second, default 60; each is the first frame the app drew in
#      its 1/GRABFPS s, so an uncapped app is not held down), BOG_REC_OUTFPS (the video's frame rate, default 60),
#      BOG_REC_FINISH=1 (wait for the GPU at each frame: use it uncapped, or frames come in bursts; see swapgrab.c),
#      BOG_REC_MEASURE=1 (no video: the same run with only the frame times logged, to see the FPS without the
#      recording's own cost: the read-back and the encoder),
#      BOG_SDL_DRIVER (offscreen; x11 to use an X display such as Xvfb), BOG_SDL_AUDIO (pipewire)
#      BOG_REC_CMDS (phone-remote commands sent just before the take, ';' between them: a name, e.g. 'gate.toggle',
#      or a whole command as JSON, e.g. '{"cmd":"combo","combo":{"source":"reticle"}}'),
#      BOG_REC_NOLOOKS=1 (no looks played: the take shows what BOG_REC_CMDS set up; it still warms up for WARMUP s)
#      BOG_REC_PROPS (more lines for the run's settings file, e.g. $'bogCouture.encounters = false')
# (SDL2's names, SDL_VIDEODRIVER and SDL_AUDIODRIVER: the app is SDL2 code on sdl2-compat, which ignores SDL3's)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$SRC/.." && pwd)"
APP="${BOG_APP:-$HOME/.local/opt/bog-couture/Bog Couture}"
TRACK="${1:?usage: record.sh <track> [seconds] [out.mp4] [look name ...]}"
SECS="${2:-50}"
OUT="${3:-$PWD/bog-couture-recording.mp4}"
shift $(( $# < 3 ? $# : 3 ))
W="${BOG_REC_W:-1280}"; H="${BOG_REC_H:-720}"
WARMUP="${BOG_REC_WARMUP:-4}"
# BOG_REC_LANE=N (1..9) runs a separate rig beside the default one: its own folder (and lab), remote port and
# virtual microphone, so takes can be recorded in parallel. BOG_REC_HUD=0 records without the HUD.
LANE="${BOG_REC_LANE:-0}"; case "$LANE" in [0-9]) ;; *) echo "BOG_REC_LANE must be 0-9"; exit 1;; esac
SFX=""; [ "$LANE" = 0 ] || SFX="$LANE"
T0DIR="${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test"
T="${BOG_TEST_DIR:-$T0DIR${SFX:+/lane$SFX}}"
PORT=$((8767 + LANE)); PIN=246810
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export BOG_SETTINGS_DIR="$T/settings"
[ -x "$APP" ] || { echo "No app at $APP: run app/build_linux.sh"; exit 1; }
[ -f "$TRACK" ] || { echo "No track at $TRACK"; exit 1; }
mkdir -p "$T/run" "$BOG_SETTINGS_DIR"
RUN="$T/run"; rm -f "$RUN"/*

# the looks: given, or eight spread through mixer_groups.txt
LOOKS=("$@")
if [ "${BOG_REC_NOLOOKS:-0}" = 1 ]; then
  LOOKS=()
elif [ ${#LOOKS[@]} -eq 0 ]; then
  mapfile -t ALL < <(grep -vE '^\s*(#|$)' "$SRC/mixer_groups.txt" | sed -n 's/^\([^:=]*\):.*/\1/p' | sed 's/[[:space:]]*$//')
  n=${#ALL[@]}
  for i in 0 1 2 3 4 5 6 7; do LOOKS+=("${ALL[$(( (i * n) / 8 + n / 16 ))]}"); done
fi
echo "looks: ${LOOKS[*]}"

# the grabber
SO="$T/swapgrab.so"
[ "$SO" -nt "$HERE/swapgrab.c" ] || cc -O2 -shared -fPIC -o "$SO" "$HERE/swapgrab.c" -ldl -lGL -lpthread -lm

# the app's settings for this run (written fresh; the rest come from Bog Couture.properties next to the app)
cat > "$BOG_SETTINGS_DIR/Bog Couture.properties" <<EOF
projectM.presetPath = $ROOT/Bog Couture/presets
projectM.texturePath = $ROOT/Bog Couture/textures
projectM.enableSplash = false
projectM.fps = ${BOG_REC_CAP:-60}
audio.device = BogVideo$SFX
window.fullscreen = false
window.width = $W
window.height = $H
window.waitForVerticalSync = false
window.adaptiveVerticalSync = false
bogCouture.mixer = $SRC/mixer.py
bogCouture.python = /usr/bin/python3
bogCouture.renderWidth = $W
bogCouture.hudOnStart = $([ "${BOG_REC_HUD:-1}" = 0 ] && echo false || echo true)
bogCouture.hudCompact = true
bogCouture.hudLines = preset fps tempo
bogCouture.labOnStart = true
bogCouture.remote = true
bogCouture.remotePort = $PORT
bogCouture.remotePin = $PIN
bogCouture.remoteToasts = false
EOF
# BOG_REC_PROPS: more settings lines for this run (newlines between them), after the ones above (a later line wins)
[ -z "${BOG_REC_PROPS:-}" ] || printf '%s\n' "$BOG_REC_PROPS" >> "$BOG_SETTINGS_DIR/Bog Couture.properties"

# the app saves a look's thumbnail into look_thumbs/ the first time it plays: a test run must not add any
ls "$SRC/look_thumbs" > "$RUN/thumbs.before" 2>/dev/null || true
PIDS=()
cleanup() {
  for p in "${PIDS[@]}"; do kill "$p" 2>/dev/null || true; done; wait 2>/dev/null || true
  { ls "$SRC/look_thumbs" 2>/dev/null | grep -vxFf "$RUN/thumbs.before" || true; } | while read -r f; do rm -f "$SRC/look_thumbs/$f"; done
}
trap cleanup EXIT

# the virtual microphone: a sink to play into, a source ("BogVideo") the app records from
pw-loopback -m '[ FL FR ]' \
  --capture-props="media.class=Audio/Sink node.name=bog_video_in$SFX node.description=BogVideoIn$SFX" \
  --playback-props="media.class=Audio/Source node.name=bog_video$SFX node.description=BogVideo$SFX" &
PIDS+=($!)
sleep 1

# the track, decoded once (a little longer than the recording)
ffmpeg -hide_banner -loglevel error -y -ss "${BOG_REC_FROM:-0}" -t $((SECS + 5)) -i "$TRACK" -ac 2 -ar 48000 "$RUN/track.wav"

# frames: the app -> fifo -> ffmpeg, one frame per 1/GRABFPS s of wall clock (swapgrab.c), so constant-rate video
MEASURE="${BOG_REC_MEASURE:-}"
GRAB_OUT="$RUN/frames.fifo"; [ -n "$MEASURE" ] && GRAB_OUT=""
[ -n "$MEASURE" ] || mkfifo "$RUN/frames.fifo"
[ -n "$MEASURE" ] || ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgba -s "${W}x${H}" -framerate "${BOG_REC_GRABFPS:-60}" \
  -i "$RUN/frames.fifo" -vf vflip -c:v libx264 -preset ultrafast -crf 14 "$RUN/frames.mkv" &
FF=$!; [ -n "$MEASURE" ] && FF=""

echo "starting the app (log: $RUN/app.log)"
BOG_PERFLOG=1 BOG_GRAB_FINISH="${BOG_REC_FINISH:-0}" BOG_GRAB_FPS="${BOG_REC_GRABFPS:-60}" BOG_GRAB_SWAPLOG="$RUN/swaps.log" \
  LD_PRELOAD="$SO" BOG_GRAB_OUT="$GRAB_OUT" BOG_GRAB_W="$W" BOG_GRAB_H="$H" BOG_GRAB_LOG="$RUN/frames.log" \
  SDL_VIDEODRIVER="${BOG_SDL_DRIVER:-offscreen}" SDL_AUDIODRIVER="${BOG_SDL_AUDIO:-pipewire}" \
  "$APP" > "$RUN/app.log" 2>&1 &
APID=$!; PIDS+=($APID)

api() { curl -s --max-time 5 -H "X-Bog-Pin: $PIN" "$@"; }
cmd() { api -X POST -H 'Content-Type: application/json' --data-binary "$1" "http://127.0.0.1:$PORT/api/cmd"; echo; }
for _ in $(seq 120); do
  api "http://127.0.0.1:$PORT/api/hello" 2>/dev/null | grep -q '"ok"' && break
  kill -0 $APID 2>/dev/null || { echo "the app stopped:"; tail -30 "$RUN/app.log"; exit 1; }
  sleep 0.5
done
api "http://127.0.0.1:$PORT/api/hello" | grep -q '"ok"' || { echo "the remote never answered"; tail -30 "$RUN/app.log"; exit 1; }
echo "remote up; warming up: each look for ${WARMUP}s, so its presets are compiled before the take"
jname() { printf '%s' "$1" | python3 -I -c 'import json,sys;print(json.dumps(sys.stdin.read()))'; }
[ ${#LOOKS[@]} -gt 0 ] || sleep "$WARMUP"
for name in ${LOOKS[0]+"${LOOKS[@]}" "${LOOKS[0]}"}; do
  cmd "{\"cmd\":\"look.play\",\"name\":$(jname "$name")}" >/dev/null
  sleep "$WARMUP"
done

# commands for the take (BOG_REC_CMDS), sent after the warm-up so the looks are already compiled
IFS=';' read -r -a RECCMDS <<< "${BOG_REC_CMDS:-}"
for c in "${RECCMDS[@]}"; do
  [ -n "$c" ] || continue
  if [[ $c == \{* ]]; then payload=$c; else payload="{\"cmd\":$(jname "$c")}"; fi
  echo "command $c -> $(cmd "$payload" | head -c 200)"
done
# the take: the track starts, a new look every SECS/N seconds
STEP=$(python3 -I -c "print($SECS/max(1,${#LOOKS[@]}))")
T0=$(date +%s.%N)
echo "take starts at unix $T0"     # tearcount.py lines the app's log (drops, phrase starts) up with the video by this
pw-play --target "bog_video_in$SFX" "$RUN/track.wav" &
PIDS+=($!)
[ ${#LOOKS[@]} -gt 0 ] || sleep "$SECS"
for name in ${LOOKS[0]+"${LOOKS[@]}"}; do
  j=$(jname "$name")
  echo "$(python3 -I -c "import time;print(f'{time.time()-$T0:5.1f}')")s  look: $name  -> $(cmd "{\"cmd\":\"look.play\",\"name\":$j}" | head -c 160)"
  sleep "$STEP"
done
kill $APID 2>/dev/null || true
wait $APID 2>/dev/null || true
[ -n "$FF" ] && { wait $FF 2>/dev/null || true; }

# where the take starts in the frames: frame 1's wall clock is the video's 0
V0=$(head -1 "$RUN/frames.log" | awk '{print $2}')
OFF=$(python3 -I -c "print(max(0.0, $T0 - $V0))")
python3 -I - "$RUN/swaps.log" "$T0" "$SECS" <<'PY'
import sys
rows = [float(l) for l in open(sys.argv[1]) if l.strip()]
t0, secs = float(sys.argv[2]), float(sys.argv[3])
ts = [t for t in rows if t0 <= t <= t0 + secs]
per = {}
for t in ts:
    per[int(t - t0)] = per.get(int(t - t0), 0) + 1
full = [per[s] for s in sorted(per) if 0 < s < int(secs)]
if full:
    print(f"frames drawn per second over the take (the app FPS): min {min(full)}, max {max(full)}, mean {sum(full)/len(full):.1f}")
PY
[ -n "$MEASURE" ] && { echo "measured only (no video)"; exit 0; }
python3 -I - "$RUN/frames.log" <<'PY'
import sys
rows = [l.split() for l in open(sys.argv[1]) if l.strip()]
slots = sum(int(r[3]) for r in rows); late = [float(r[2]) - float(r[1]) for r in rows]
rep = sum(int(r[3]) - 1 for r in rows if int(r[3]) > 1)
print(f"recording: {slots} slots from {len(rows)} frames drawn; {rep} slots repeated a frame (the app drew nothing new in"
      f" them); a frame is drawn at most {max(late)*1000:.1f} ms after its slot starts")
PY
ffmpeg -hide_banner -loglevel error -y -ss "$OFF" -i "$RUN/frames.mkv" -i "$RUN/track.wav" -t "$SECS" \
  -map 0:v -map 1:a -c:v libx264 -preset medium -crf 21 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -r "${BOG_REC_OUTFPS:-60}" \
  -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "recorded: $OUT ($(du -h "$OUT" | cut -f1))"

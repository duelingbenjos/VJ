#!/bin/bash
# live.sh: VJ on this Linux desktop's screen (Wayland), fullscreen, hearing whatever plays on the default speakers,
# with a playlist of 90 s around each test track's main drop. Its own settings folder: the real settings are untouched.
# Switch combos with "VJ combos.command" pointed at it:  VJ_PORT=8770 VJ_PIN=246810 "../../VJ combos.command"
#
#   live.sh start [minutes, default 50]      live.sh stop
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; SRC="$(cd "$HERE/.." && pwd)"; ROOT="$(cd "$SRC/.." && pwd)"
L="${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/live"; export BOG_SETTINGS_DIR="$L/settings"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
APP="${BOG_APP:-$HOME/.local/opt/bog-couture/Bog Couture}"
stop() {
  [ -f "$L/run/pids" ] && while read -r p; do kill "$p" 2>/dev/null; done < "$L/run/pids"
  pkill -f "pw-play $L/run/drops.wav" 2>/dev/null; rm -f "$L/run/pids"; echo "live VJ stopped"; }
[ "${1:-}" = stop ] && { stop; exit 0; }
[ "${1:-}" = start ] || { sed -n 2,6p "$0"; exit 2; }
MIN="${2:-50}"; stop > /dev/null; mkdir -p "$BOG_SETTINGS_DIR" "$L/run"
cat > "$BOG_SETTINGS_DIR/Bog Couture.properties" <<EOP
projectM.presetPath = $ROOT/Bog Couture/presets
projectM.texturePath = $ROOT/Bog Couture/textures
projectM.enableSplash = false
projectM.fps = 60
audio.device = BogLive
window.fullscreen = true
bogCouture.mixer = $SRC/mixer.py
bogCouture.python = /usr/bin/python3
bogCouture.hudOnStart = true
bogCouture.hudCompact = true
bogCouture.hudLines = preset fps tempo
bogCouture.labOnStart = true
bogCouture.remote = true
bogCouture.remotePort = 8770
bogCouture.remotePin = 246810
bogCouture.remoteToasts = false
EOP
(cd "$SRC" && python3 mixer.py --lab-all "$BOG_SETTINGS_DIR/Mixer Lab" | tail -1)
if [ ! -f "$L/run/drops.wav" ]; then   # 90 s around the main drop of up to 4 test tracks (manifest.json)
  T="${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/testset"
  python3 -I - "$T" "$L/run/drops.wav" <<'PY'
import json, subprocess, sys
T, out = sys.argv[1], sys.argv[2]
m = [t for t in json.load(open(T + "/manifest.json")) if t.get("main_drop")]
pick = [t for t in m if t["n"] in (15, 19, 10, 6)] or m[:4]
args, f = ["ffmpeg", "-v", "error", "-y"], []
for i, t in enumerate(pick):
    args += ["-ss", str(max(0, t["main_drop"] - 45)), "-t", "90", "-i", T + "/" + t["file"]]
    f.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
f.append("".join(f"[a{i}]" for i in range(len(pick))) + f"concat=n={len(pick)}:v=0:a=1[o]")
subprocess.run(args + ["-filter_complex", ";".join(f), "-map", "[o]", out], check=True)
PY
fi
# the app hears the speakers: a loopback from the default sink's monitor to a source "BogLive"
pw-loopback --capture-props='stream.capture.sink=true node.name=bog_live_cap' \
  --playback-props='media.class=Audio/Source node.name=bog_live node.description=BogLive' > "$L/run/loop.log" 2>&1 &
echo $! >> "$L/run/pids"; sleep 1
WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}" SDL_VIDEODRIVER="${BOG_SDL_DRIVER:-wayland}" "$APP" > "$L/run/app.log" 2>&1 &
echo $! >> "$L/run/pids"
timeout $((MIN * 60)) bash -c "while true; do pw-play '$L/run/drops.wav' || sleep 5; done" > "$L/run/play.log" 2>&1 &
echo $! >> "$L/run/pids"
echo "live VJ on screen for $MIN min (live.sh stop ends it); remote: port 8770, PIN 246810"

#!/bin/bash
# Fills Mesa's shader cache with every Mixer Lab preset, so the app loads them in under 0.3 s instead of 1.5-17 s the
# first time each comes up (Linux only: Mesa keeps compiled shaders in ~/.cache/mesa_shader_cache; run it again after
# the lab presets change, i.e. after mixer.py or its parts change, or after a Mesa update). About 2 min on 2 jobs (BOG_JOBS=N for more).
#
#   precompile.sh [lab folder ...]    default: the app's lab (~/.cache/bog-couture/Mixer Lab) and the test rig's
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
W="${BOG_APP_WORK:-${XDG_CACHE_HOME:-$HOME/.cache}/BogCoutureApp}"
BIN="$W/precompile"
[ -f "$W/install/lib/libprojectM-4.a" ] || { echo "Build the app first: app/build_linux.sh"; exit 1; }
[ "$BIN" -nt "$HERE/precompile.c" ] && [ "$BIN" -nt "$W/install/lib/libprojectM-4.a" ] || \
  g++ -O2 -o "$BIN" -x c "$HERE/precompile.c" -x none -I"$W/install/include" $(pkg-config --cflags sdl2) \
    "$W/install/lib/libprojectM-4.a" $(pkg-config --libs sdl2) -lGLEW -lGL -lstdc++ -lm
DIRS=("$@")
[ ${#DIRS[@]} -gt 0 ] || DIRS=("${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture/Mixer Lab" "${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/settings/Mixer Lab")
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
for d in "${DIRS[@]}"; do [ -d "$d" ] && ls "$d"/*.milk; done > "$TMP/list" 2>/dev/null || true
[ -s "$TMP/list" ] || { echo "No lab presets found (start the app once with the lab on, so it makes them)"; exit 1; }
JOBS="${BOG_JOBS:-2}"   # 2: each job holds up to ~1 GB, and bmax is shared (8 ran it out of memory on 9 Dec)
split -n "r/$JOBS" "$TMP/list" "$TMP/part_"
echo "compiling $(wc -l < "$TMP/list") presets on $JOBS jobs"
for p in "$TMP"/part_*; do
  (mapfile -t F < "$p"; SDL_VIDEODRIVER=offscreen "$BIN" "$ROOT/Bog Couture/textures" "${F[@]}" > "$p.out" 2>&1) &
done
wait
echo "done; slowest:"; cat "$TMP"/part_*.out | sort -n | tail -3

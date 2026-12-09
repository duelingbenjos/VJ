#!/bin/bash
# glcheck.sh: compiles lab presets on this machine's projectM with GL errors reported, one process at a time (at most
# 40 presets each: its memory grows with every preset; bmax is shared). Exit 1 on any GL or translator error.
#
#   glcheck.sh [lab folder or .milk files ...]    default: the test rig's lab
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
W="${BOG_APP_WORK:-${XDG_CACHE_HOME:-$HOME/.cache}/BogCoutureApp}"
BIN="$W/glcheck"
[ -f "$W/install/lib/libprojectM-4.a" ] || { echo "Build the app first: app/build_linux.sh"; exit 1; }
[ "$BIN" -nt "$HERE/glcheck.c" ] && [ "$BIN" -nt "$W/install/lib/libprojectM-4.a" ] || \
  g++ -O2 -o "$BIN" -x c "$HERE/glcheck.c" -x none -I"$W/install/include" $(pkg-config --cflags sdl2) \
    "$W/install/lib/libprojectM-4.a" $(pkg-config --libs sdl2) -lGLEW -lGL -lstdc++ -lm || exit 1
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
[ $# -gt 0 ] || set -- "${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/settings/Mixer Lab"
for a in "$@"; do if [ -d "$a" ]; then ls "$a"/*.milk; else echo "$a"; fi; done > "$TMP/list" 2>/dev/null
n=$(wc -l < "$TMP/list"); [ "$n" -gt 0 ] || { echo "no presets"; exit 1; }
split -l 40 "$TMP/list" "$TMP/b_"
for b in "$TMP"/b_*; do mapfile -t F < "$b"; SDL_VIDEODRIVER=offscreen timeout 300 "$BIN" "$ROOT/Bog Couture/textures" "${F[@]}" >> "$TMP/out" 2>&1; done
loaded=$(grep -c " GL errors " "$TMP/out"); gl=$(grep -c "^GLERROR" "$TMP/out")
tr=$(grep -ciE "undeclared identifier|syntax error|failed to compile|error [A-Z]?[0-9]+:" "$TMP/out")
grep -q "failed to open /dev/dri" "$TMP/out" && echo "note: no GPU access, this ran on Mesa's software GL (the GLSL front end is the same)"
echo "glcheck: $loaded of $n presets loaded, GL errors $gl, translator errors $tr"
[ "$gl" = 0 ] && [ "$tr" = 0 ] && [ "$loaded" = "$n" ] || { grep -iE -B1 "^GLERROR|undeclared identifier|syntax error|failed to compile" "$TMP/out" | head -12; exit 1; }

#!/bin/bash
# usage: compilecheck.sh <builder.py> [part of a preset name ...]
# The check that works with no display (lid closed, monitor off, Mac in a dark wake), when projectM cannot draw a
# frame and check.sh, flash.sh and modes.sh all hang. Builds the named presets (default: all in the builder) into
# a scratch folder, lints them, then loads each in the real projectM just far enough to see whether both shaders
# translate and compile: given no audio device to open, projectM gives up on audio after about 7 s and loads
# the preset before its first frame. Every preset gets its own copy of projectM, all at once.
# No pictures and no flash counts come out of this: a preset that passes here still has to be looked at and
# measured with stage.sh, modes.sh and modeflash.sh once there is a display.
source "$(dirname "$0")/common.sh"
B="$1"; shift; SRC="$HERE/.."; W="$T/compilecheck"; rm -rf "$W"; mkdir -p "$W/build"; cd "$SRC" || exit 1
BOG_OUT="$W/build" python3 "$B" "$@" > /dev/null || { echo "BUILD FAILED"; exit 1; }
python3 - "$W/build" <<'PY'
import re, glob, os, sys
src = open('render.py').read(); ns = {'re': re}
exec(src[src.index('BANNED = ['):src.index('class GLW')], ns)      # the lint rules live in render.py
n = 0
for f in sorted(glob.glob(sys.argv[1] + "/*.milk")):
    L = open(f, newline='').read().split('\r\n')
    for w in ('warp', 'comp'):
        code = "\n".join(l.split('=`', 1)[1] for l in L if l.startswith(w + '_'))
        for p in set(ns['lint_hlsl'](os.path.basename(f), code)): n += 1; print("LINT", p)
    for l in L:
        if l.startswith("per_frame") and re.search(r"\b(frac|step|lerp|saturate|clamp|fmod)\(", l): n += 1; print("LINT per-frame shader-only function:", l[:70])
print("lint problems:", n)
PY
find . -name __pycache__ -prune -exec rm -rf {} \;
pids=(); k=0
for f in "$W/build/"*.milk; do
  [ -f "$f" ] || continue
  mkdir -p "$W/$k"; cp "$f" "$W/$k/"
  DYLD_INSERT_LIBRARIES="$T/glcheck.dylib:$T/fastlocale.dylib" "$APP" --audioDevice="no such device" --presetPath="$W/$k" --texturePath="$PACK/textures" \
    --shuffleEnabled=0 --presetDuration=600 --transitionDuration=1 --hardCutsEnabled=0 --fullscreen=0 --width=960 --height=540 --fps=60 > "$W/$k.log" 2>&1 &
  pids+=($!); k=$((k + 1))
done
for i in $(seq 1 45); do
  sleep 1; n=0
  for ((j = 0; j < k; j++)); do grep -q "^SRC [0-9]* c\|^COMPILEFAIL" "$W/$j.log" && n=$((n + 1)); done
  [ "$n" -eq "$k" ] && break
done
sleep 3; kill -9 "${pids[@]}" 2>/dev/null; wait 2>/dev/null
for ((j = 0; j < k; j++)); do
  name=$(basename "$W/$j/"*.milk .milk | sed 's/Bog Couture - //')
  w=$(grep -c "^SRC [0-9]* w" "$W/$j.log"); c=$(grep -c "^SRC [0-9]* c" "$W/$j.log"); fails=$(grep "^COMPILEFAIL" "$W/$j.log" | cut -c1-900)
  status="OK"; [ "$w" -ge 1 ] || status="WARP NOT TRANSLATED"; [ "$c" -ge 1 ] || status="$status COMP NOT TRANSLATED"; [ -z "$fails" ] || status="COMPILE FAILED"
  printf "%-34s %s\n" "$name" "$status"; [ -z "$fails" ] || echo "    $fails"
done

#!/bin/bash
# usage: compilecheck.sh <builder.py> [part of a preset name ...]
# The check that works with no display (lid closed, monitor off, Mac in a dark wake), when projectM cannot draw a
# frame and check.sh, flash.sh and modes.sh all fail. Builds the named presets (default: all in the builder) into
# a scratch folder, lints them, then loads each in the real projectM just far enough to see whether both shaders
# translate and compile: given no audio device to open, projectM gives up on audio after about 7 s and loads
# the preset before its first frame. Every preset gets its own copy of projectM (and of our app's settings), all at once.
# No pictures and no flash counts come out of this: a preset that passes here still has to be looked at and
# measured with stage.sh, modes.sh and modeflash.sh once there is a display.
source "$(dirname "$0")/common.sh"
B="$1"; shift; SRC="$HERE/.."; W="$T/compilecheck"; rm -rf "$W"; mkdir -p "$W/build"
(cd "$SRC" && BOG_OUT="$W/build" python3 -B "$B" "$@" > /dev/null) || { echo "BUILD FAILED"; exit 1; }
python3 "$HERE/lint.py" "$W/build"
extra=(); [ "${APP##*/}" = "Bog Couture" ] && extra=(--preloadTextures=0)     # our app: no 600 MB texture preload per copy
pids=(); k=0
for f in "$W/build/"*.milk; do
  [ -f "$f" ] || continue
  mkdir -p "$W/$k"; cp "$f" "$W/$k/"
  BOG_SETTINGS_DIR="$W/s$k" DYLD_INSERT_LIBRARIES="$T/glcheck.dylib:$T/fastlocale.dylib" "$APP" --audioDevice="no such device" \
    --presetPath="$W/$k" --texturePath="$PACK/textures" --shuffleEnabled=0 --presetDuration=600 --transitionDuration=1 \
    --hardCutsEnabled=0 --fullscreen=0 --width=960 --height=540 --fps=60 "${extra[@]}" > "$W/$k.log" 2>&1 &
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

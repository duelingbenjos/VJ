#!/bin/bash
# usage: stage.sh <builder.py> <part of a preset name> [more names...]
# Try out new or changed presets without touching the pack: builds the named presets into a staging folder,
# lints them, checks them in the real projectM and measures their flashes. When they pass, run the builder
# itself with the same names to put them in the pack. (Multi-scene presets: modes.sh and modeflash.sh as well.)
source "$(dirname "$0")/common.sh"
B="$1"; shift; SRC="$HERE/.."; STAGE="$T/stage"; REV="${BOG_REVIEW:-$T/review_stage}"     # BOG_REVIEW=<folder> keeps the screenshots there
rm -rf "$STAGE" "$REV"; mkdir -p "$STAGE"
(cd "$SRC" && BOG_OUT="$STAGE" python3 -B "$B" "$@" > /dev/null) || exit 1
python3 "$HERE/lint.py" "$STAGE"
cd "$HERE" && BOG_PRESETS="$STAGE" ./check.sh "" 56 "$REV" && BOG_PRESETS="$STAGE" ./flash.sh "" 58 15
echo "screenshots: $REV"

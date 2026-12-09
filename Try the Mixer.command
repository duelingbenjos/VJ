#!/bin/bash
# Double-click to try the Mixer (Source (for tinkering)/mixer.py): one preset per source, each cycling through every
# treatment (trails, tunnel, melt, LED wall, teletext, night vision, kaleidoscope, tape), a new one every few
# flashes and on every drop. Rebuilt fresh each time, so new sources and treatments show up here straight away.
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/Mixer test"
rm -rf "$OUT"; mkdir -p "$OUT"
(cd "$HERE/Source (for tinkering)" && BOG_OUT="$OUT" python3 mixer.py "Mix Test") || { echo "Build failed"; read -r; exit 1; }
APP="$HOME/Applications/VJ.app"
[ -d "$APP" ] || APP="$HOME/Applications/Bog Couture.app"
[ -d "$APP" ] || APP="$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app"
open -n -a "$APP" --args --presetPath="$OUT" --texturePath="$HERE/Bog Couture/textures"

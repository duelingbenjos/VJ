#!/bin/bash
# Linux twin of "Try the Mixer.command": one preset per source (Source (for tinkering)/mixer.py), each cycling through
# every treatment, a new one every few flashes and on every drop. Rebuilt fresh each time.
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/Mixer test"
rm -rf "$OUT"; mkdir -p "$OUT"
(cd "$HERE/Source (for tinkering)" && BOG_OUT="$OUT" python3 mixer.py "Mix Test") || { echo "Build failed"; read -r; exit 1; }
APP="$HOME/.local/opt/bog-couture/Bog Couture"
[ -x "$APP" ] || { echo "No Bog Couture yet: run \"Source (for tinkering)/app/build_linux.sh\""; exit 1; }
exec "$APP" --presetPath="$OUT" --texturePath="$HERE/Bog Couture/textures"

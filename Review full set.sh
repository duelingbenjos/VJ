#!/bin/bash
# Linux twin of "Review full set.command": opens Bog Couture on the whole set as it stands (Bog Couture/presets), for
# review. Uses the pack's own textures; your normal settings are untouched. Build the app first:
# "Source (for tinkering)/app/build_linux.sh".
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/.local/opt/bog-couture/Bog Couture"
[ -x "$APP" ] || { echo "No Bog Couture yet: run \"Source (for tinkering)/app/build_linux.sh\""; exit 1; }
exec "$APP" --presetPath="$HERE/Bog Couture/presets" --texturePath="$HERE/Bog Couture/textures"

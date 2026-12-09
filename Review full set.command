#!/bin/bash
# Double-click to open the Bog Couture app on the whole set as it stands (Bog Couture/presets), for review.
# Uses the pack's own textures; your normal settings are untouched.
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/VJ.app"
[ -d "$APP" ] || APP="$HOME/Applications/Bog Couture.app"
[ -d "$APP" ] || APP="$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app"
open -n -a "$APP" --args --presetPath="$HERE/Bog Couture/presets" --texturePath="$HERE/Bog Couture/textures"

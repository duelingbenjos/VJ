#!/bin/bash
# Double-click to open the Bog Couture app on the 32 presets added in the 26 Nov evening review only.
# Uses the pack's own textures; your normal settings (and the full pack) are untouched.
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/Bog Couture.app"
[ -d "$APP" ] || APP="$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app"
open -n -a "$APP" --args --presetPath="$HERE/Review - new presets only" --texturePath="$HERE/Bog Couture/textures"

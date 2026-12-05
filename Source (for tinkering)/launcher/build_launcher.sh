#!/bin/bash
# Builds "Bog Couture.app": a private copy of the Steam projectM app with one fix loaded at launch.
#
# Why: projectM 2.0.0 from Steam ships libprojectM 4.1.0, whose shader translator constructs
# std::locale("C") for every token (fixed upstream in 4.1.8). Each preset change froze the picture for
# 0.4-0.9 s. fastlocale.cpp makes that construction instant; measured freezes drop to 0.11-0.21 s.
# The Steam copy refuses injected libraries (hardened runtime), so this makes a re-signed copy instead.
# The copy reads the same settings as the Steam app: ~/Library/Preferences/projectM/projectM.properties
#
# Re-run this after Steam updates projectM, or to rebuild the app. macOS will ask for microphone
# access again after every rebuild, because the copy's signature changes.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="${PROJECTM_APP:-$HOME/Library/Application Support/Steam/steamapps/common/projectM/projectM.app}"
DEST="${1:-$HOME/Applications/Bog Couture Xmas (old).app}"   # the Xmas fork: never the party pack's app
TEX="$HERE/../../Bog Couture/textures/bc_celtic.png"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

[ -d "$SRC" ] || { echo "projectM not found at: $SRC"; exit 1; }
rm -rf "$DEST"; mkdir -p "$(dirname "$DEST")"; cp -R "$SRC" "$DEST"

# the fix, built for Intel and Apple Silicon
mkdir -p "$DEST/Contents/Frameworks"
clang++ -O2 -std=c++17 -arch x86_64 -arch arm64 -mmacosx-version-min=11.0 -dynamiclib \
  -o "$DEST/Contents/Frameworks/fastlocale.dylib" "$HERE/fastlocale.cpp"

# icon
swiftc -O -o "$TMP/make_icon" "$HERE/make_icon.swift" 2>/dev/null
"$TMP/make_icon" "$TEX" "$TMP/icon.png"
mkdir "$TMP/BogCouture.iconset"
for s in 16 32 128 256 512; do
  sips -z $s $s "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}.png" >/dev/null
  sips -z $((s * 2)) $((s * 2)) "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns -o "$DEST/Contents/Resources/BogCouture.icns" "$TMP/BogCouture.iconset"

# identity, icon, and the environment that loads the fix when started from the Dock or Finder
PL="$DEST/Contents/Info.plist"; pb() { /usr/libexec/PlistBuddy -c "$1" "$PL"; }
pb "Set :CFBundleName Bog Couture"
pb "Add :CFBundleDisplayName string Bog Couture"
pb "Set :CFBundleIdentifier org.projectm.frontend.sdl2.bogcouture.xmas"
pb "Set :CFBundleIconFile BogCouture.icns"
pb "Add :LSEnvironment dict"
pb "Add :LSEnvironment:DYLD_INSERT_LIBRARIES string $DEST/Contents/Frameworks/fastlocale.dylib"

# re-sign without the hardened runtime so the library is allowed to load
rm -f "$DEST/Contents/CodeResources"
codesign --force --deep -s - "$DEST" 2>/dev/null
touch "$DEST"
echo "built: $DEST"

#!/bin/bash
# Builds "Bog Couture.app" from source: libprojectM 4.1.8 (with our small patch, patches/libprojectm-bcx.patch) and
# our own player (player/main.cpp: SDL2 window and audio, the HUD and the Mixer Lab). Nothing from Steam.
#
# usage: build_app.sh [destination app]        (default ~/Applications/Bog Couture.app)
# Needs: Xcode, SDL2 (Homebrew's sdl2-compat + sdl3 in /usr/local), and a CMake 3.21+ (CMAKE=/path/to/cmake, else the
# one on PATH, else the Android SDK's). The sources and the build live in ~/Library/Caches/BogCoutureApp (a plain path:
# projectM's build breaks on the brackets in "Source (for tinkering)").
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PACKROOT="$(cd "$HERE/../.." && pwd)"
DEST="${1:-$HOME/Applications/Bog Couture.app}"
W="${BOG_APP_WORK:-$HOME/Library/Caches/BogCoutureApp}"
PM_TAG=v4.1.8
SDLDIR="${SDL_PREFIX:-/usr/local}"
mkdir -p "$W"

CMAKE="${CMAKE:-$(command -v cmake || true)}"
[ -x "$CMAKE" ] || CMAKE="$(ls -d "$HOME"/Library/Android/sdk/cmake/*/bin/cmake 2>/dev/null | tail -1)"
[ -x "$CMAKE" ] || { echo "No cmake found: set CMAKE=/path/to/cmake"; exit 1; }
CMBIN="$(dirname "$CMAKE")"
GEN=(); [ -x "$CMBIN/ninja" ] && GEN=(-G Ninja -DCMAKE_MAKE_PROGRAM="$CMBIN/ninja")

# 1. libprojectM, pinned, patched
if [ ! -d "$W/projectm" ]; then
  git clone -q --depth 1 --branch "$PM_TAG" --recurse-submodules --shallow-submodules \
    https://github.com/projectM-visualizer/projectm.git "$W/projectm"
fi
if git -C "$W/projectm" apply --check "$HERE/patches/libprojectm-bcx.patch" 2>/dev/null; then
  git -C "$W/projectm" apply "$HERE/patches/libprojectm-bcx.patch"
fi
grep -q projectm_bc_set_external "$W/projectm/src/libprojectM/MilkdropPreset/PerFrameContext.cpp" || { echo "patch not applied"; exit 1; }
PATH="$CMBIN:$PATH" "$CMAKE" -S "$W/projectm" -B "$W/build-projectm" "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF -DENABLE_PLAYLIST=ON -DBUILD_TESTING=OFF -DENABLE_SDL_UI=OFF \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 -DCMAKE_INSTALL_PREFIX="$W/install" > "$W/cmake.log"
PATH="$CMBIN:$PATH" "$CMAKE" --build "$W/build-projectm" -j 16 > "$W/build.log" 2>&1 || { tail -20 "$W/build.log"; exit 1; }
PATH="$CMBIN:$PATH" "$CMAKE" --install "$W/build-projectm" > /dev/null

# 2. the player
mkdir -p "$W/player"
clang++ -O2 -std=c++17 -Wno-deprecated-declarations -mmacosx-version-min=11.0 \
  -DBC_PACK_ROOT="\"$PACKROOT\"" -DGL_SILENCE_DEPRECATION \
  -I"$W/install/include" -I"$SDLDIR/include/SDL2" -o "$W/player/Bog Couture" "$HERE/player/main.cpp" \
  "$W/install/lib/libprojectM-4-playlist.a" "$W/install/lib/libprojectM-4.a" \
  "$SDLDIR/lib/libSDL2-2.0.0.dylib" -framework OpenGL -framework ApplicationServices -framework CoreFoundation \
  -Wl,-rpath,@executable_path/../PlugIns

# 3. the app bundle
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
APP="$TMP/Bog Couture.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/PlugIns" "$APP/Contents/Resources"
cp "$W/player/Bog Couture" "$APP/Contents/MacOS/"
SDL2="$(readlink -f "$SDLDIR/lib/libSDL2-2.0.0.dylib")"; SDL3="$(readlink -f "$SDLDIR/lib/libSDL3.0.dylib")"
cp "$SDL2" "$APP/Contents/PlugIns/libSDL2-2.0.0.dylib"; cp "$SDL3" "$APP/Contents/PlugIns/libSDL3.dylib"   # sdl2-compat looks for @loader_path/libSDL3.dylib
chmod u+w "$APP/Contents/PlugIns/"*.dylib
install_name_tool -id @rpath/libSDL2-2.0.0.dylib "$APP/Contents/PlugIns/libSDL2-2.0.0.dylib" 2>/dev/null
install_name_tool -id @rpath/libSDL3.dylib "$APP/Contents/PlugIns/libSDL3.dylib" 2>/dev/null
for old in $(otool -L "$APP/Contents/MacOS/Bog Couture" | awk '/libSDL2/{print $1}'); do
  install_name_tool -change "$old" @rpath/libSDL2-2.0.0.dylib "$APP/Contents/MacOS/Bog Couture"
done
swiftc -O -o "$TMP/make_icon" "$HERE/../launcher/make_icon.swift" 2>/dev/null
"$TMP/make_icon" "$PACKROOT/Bog Couture/textures/bc_celtic.png" "$TMP/icon.png"
mkdir "$TMP/BogCouture.iconset"
for s in 16 32 128 256 512; do
  sips -z $s $s "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}.png" >/dev/null
  sips -z $((s * 2)) $((s * 2)) "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns -o "$APP/Contents/Resources/BogCouture.icns" "$TMP/BogCouture.iconset"
cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Bog Couture</string>
  <key>CFBundleDisplayName</key><string>Bog Couture</string>
  <key>CFBundleIdentifier</key><string>ie.bogcouture.player</string>
  <key>CFBundleExecutable</key><string>Bog Couture</string>
  <key>CFBundleIconFile</key><string>BogCouture</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0 (libprojectM ${PM_TAG#v})</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSMicrophoneUsageDescription</key><string>Bog Couture listens to the mixer to move the visuals with the music.</string>
</dict></plist>
EOF
codesign --force --deep -s - "$APP"

# 4. install, keeping the last Steam-based build as the fallback the first time
if [ -d "$DEST" ] && [ -e "$DEST/Contents/Frameworks/fastlocale.dylib" ] && [ ! -d "${DEST%.app} (old).app" ]; then
  mv "$DEST" "${DEST%.app} (old).app"
fi
rm -rf "$DEST"; mkdir -p "$(dirname "$DEST")"; cp -R "$APP" "$DEST"
echo "built: $DEST"

#!/bin/bash
# Builds "VJ.app" (formerly Bog Couture.app) from source: projectM's own SDL frontend (projectMSDL, pinned to the 2.0.0 release the Steam
# build has: Esc menu, settings window, original keys) with our additions (frontend/MixerLab.cpp and
# patches/frontend-bc.patch: the Mixer Lab, its HUD and keys, the texture preload, our own settings file), on
# libprojectM 4.1.8 with our patch (patches/libprojectm-bcx.patch). Nothing from Steam.
#
# Renamed VJ on 9 Dec 2026. Only what you see changed (the app's name, icon, menu bar, window title). The settings
# folder (~/Library/Application Support/Bog Couture), the settings file, the presets folder, the bundle id and the
# executable inside the app keep their old names, so the settings and looks carry over. The old Bog Couture.app is
# left where it is, as a fallback.
#
# Also keeps two fallbacks next to it in ~/Applications:
#   Bog Couture (player).app   our own small player (player/main.cpp), the app before this one
#   Bog Couture (old).app      the Steam-based app (projectMSDL 2.0.0 + libprojectM 4.1.0 + fastlocale)
#
# usage: build_app.sh [destination app]        (default ~/Applications/VJ.app)
# Needs: Xcode, Homebrew's cmake (3.25+), poco, freetype, sdl2-compat and sdl3 in /usr/local. CMAKE=/path/to/cmake
# picks another cmake. The sources and the builds live in ~/Library/Caches/BogCoutureApp (a plain path: projectM's
# build breaks on the brackets in "Source (for tinkering)").
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PACKROOT="$(cd "$HERE/../.." && pwd)"
DEST="${1:-$HOME/Applications/VJ.app}"
PLAYER_DEST="$(dirname "$DEST")/Bog Couture (player).app"   # the fallbacks keep the names they were installed under
OLD_DEST="$(dirname "$DEST")/Bog Couture (old).app"
W="${BOG_APP_WORK:-$HOME/Library/Caches/BogCoutureApp}"
PM_TAG=v4.1.8
FE_COMMIT=86885bef2e2d7b7b0a6f13180309cf893b5bb5b0   # projectMSDL tag 2.0.0-pre1 = the Steam 2.0.0 build's code
SDLDIR="${SDL_PREFIX:-/usr/local}"
mkdir -p "$W"

CMAKE="${CMAKE:-$(command -v cmake || true)}"
[ -x "$CMAKE" ] || CMAKE=/usr/local/bin/cmake
[ -x "$CMAKE" ] || { echo "No cmake found: brew install cmake, or set CMAKE=/path/to/cmake (3.25 or newer)"; exit 1; }
NINJA="$(command -v ninja || ls "$HOME"/Library/Android/sdk/cmake/*/bin/ninja 2>/dev/null | tail -1 || true)"
GEN=(); [ -n "$NINJA" ] && [ -x "$NINJA" ] && GEN=(-G Ninja -DCMAKE_MAKE_PROGRAM="$NINJA")
# a build folder made with another generator (or another cmake's ninja) cannot be reused: start it again
fresh() {
  local cache="$1/CMakeCache.txt"
  [ -f "$cache" ] || return 0
  local want="Unix Makefiles"; [ ${#GEN[@]} -gt 0 ] && want=Ninja
  grep -q "^CMAKE_GENERATOR:INTERNAL=$want\$" "$cache" || rm -rf "$1"
}

# 1. libprojectM, pinned, patched
if [ ! -d "$W/projectm" ]; then
  git clone -q --depth 1 --branch "$PM_TAG" --recurse-submodules --shallow-submodules \
    https://github.com/projectM-visualizer/projectm.git "$W/projectm"
fi
if git -C "$W/projectm" apply --check "$HERE/patches/libprojectm-bcx.patch" 2>/dev/null; then
  git -C "$W/projectm" apply "$HERE/patches/libprojectm-bcx.patch"
elif ! git -C "$W/projectm" apply --reverse --check "$HERE/patches/libprojectm-bcx.patch" 2>/dev/null; then
  # an older version of our patch is in there: back to the tag's own files, then this one
  git -C "$W/projectm" checkout -q -- src vendor/hlslparser vendor/SOIL2
  git -C "$W/projectm" apply "$HERE/patches/libprojectm-bcx.patch"
fi
grep -q projectm_bc_set_external "$W/projectm/src/libprojectM/MilkdropPreset/PerFrameContext.cpp" || { echo "patch not applied"; exit 1; }
fresh "$W/build-projectm"
"$CMAKE" -S "$W/projectm" -B "$W/build-projectm" "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF -DENABLE_PLAYLIST=ON -DBUILD_TESTING=OFF -DENABLE_SDL_UI=OFF \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 -DCMAKE_INSTALL_PREFIX="$W/install" > "$W/cmake.log"
"$CMAKE" --build "$W/build-projectm" -j 16 > "$W/build.log" 2>&1 || { tail -20 "$W/build.log"; exit 1; }
"$CMAKE" --install "$W/build-projectm" > /dev/null

# 2. the frontend (projectMSDL), pinned, reset to that commit every time, then our patch and files on top
FE="$W/frontend-sdl2"
if [ ! -d "$FE/.git" ]; then
  git clone -q https://github.com/projectM-visualizer/frontend-sdl2.git "$FE"
fi
git -C "$FE" cat-file -e "$FE_COMMIT^{commit}" 2>/dev/null || git -C "$FE" fetch -q origin
git -C "$FE" checkout -q -f "$FE_COMMIT"
git -C "$FE" clean -qfd
git -C "$FE" submodule update -q --init --recursive
git -C "$FE" apply "$HERE/patches/frontend-bc.patch"
cp "$HERE/frontend/MixerLab.cpp" "$HERE/frontend/MixerLab.h" "$HERE/frontend/BeatTracker.cpp" "$HERE/frontend/BeatTracker.h" \
   "$HERE/frontend/MoodDetector.cpp" "$HERE/frontend/MoodDetector.h" \
   "$HERE/frontend/RemoteServer.cpp" "$HERE/frontend/RemoteServer.h" "$HERE/frontend/MixerLabRemote.inc" \
   "$HERE/frontend/MixerLabDesigner.inc" "$HERE/frontend/BogPlatform.h" "$FE/src/"
# the phone remote's web server (RemoteServer.cpp, app/REMOTE.txt): Poco's Net library (already one of the app's
# libraries' family, Boost Software License 1.0), added here so the frontend patch stays as it was
cat >> "$FE/src/CMakeLists.txt" <<'CMAKE'

# Bog Couture: the phone remote (RemoteServer.cpp; MixerLabRemote.inc is included by MixerLab.cpp)
find_package(Poco REQUIRED COMPONENTS Net)
target_sources(projectMSDL PRIVATE RemoteServer.cpp RemoteServer.h)
target_link_libraries(projectMSDL PRIVATE Poco::Net)
CMAKE
printf '#define BC_PACK_ROOT "%s"\n' "$(printf '%s' "$PACKROOT" | sed 's/[\\"]/\\&/g')" > "$FE/src/BogCouturePack.h"
fresh "$W/build-frontend"
"$CMAKE" -S "$FE" -B "$W/build-frontend" "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$W/install;$SDLDIR" -DSDL2_DIR="$SDLDIR/lib/cmake/SDL2" -DENABLE_FREETYPE=ON \
  -DCMAKE_OSX_ARCHITECTURES=x86_64 -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 > "$W/cmake-frontend.log"
"$CMAKE" --build "$W/build-frontend" -j 16 > "$W/build-frontend.log" 2>&1 || { grep -B2 -A8 "error" "$W/build-frontend.log" | head -60; exit 1; }
FE_EXE="$W/build-frontend/src/projectM.app/Contents/MacOS/projectM"

# 3. the fallback player
mkdir -p "$W/player"
clang++ -O2 -std=c++17 -Wno-deprecated-declarations -mmacosx-version-min=11.0 \
  -DBC_PACK_ROOT="\"$PACKROOT\"" -DGL_SILENCE_DEPRECATION \
  -I"$W/install/include" -I"$SDLDIR/include/SDL2" -o "$W/player/Bog Couture" "$HERE/player/main.cpp" \
  "$W/install/lib/libprojectM-4-playlist.a" "$W/install/lib/libprojectM-4.a" \
  "$SDLDIR/lib/libSDL2-2.0.0.dylib" -framework OpenGL -framework ApplicationServices -framework CoreFoundation \
  -Wl,-rpath,@executable_path/../PlugIns

# 4. app bundles
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cp "$HERE/icon/vj-icon-1024.png" "$TMP/icon.png"         # the flat VJ icon (icon/), drawn once at 1024
mkdir "$TMP/BogCouture.iconset"
for s in 16 32 128 256 512; do
  sips -z $s $s "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}.png" >/dev/null
  sips -z $((s * 2)) $((s * 2)) "$TMP/icon.png" --out "$TMP/BogCouture.iconset/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns -o "$TMP/BogCouture.icns" "$TMP/BogCouture.iconset" 2>/dev/null \
  || cp "$HERE/icon/VJ.icns" "$TMP/BogCouture.icns"            # the same icon, made ahead (icon/VJ.icns)

# copy_libs <app>: copies every library the executable needs that macOS does not have (SDL, Poco, FreeType...) into
# Contents/PlugIns and points everything at them there
copy_libs() {
  local exe="$1/Contents/MacOS/Bog Couture" plug="$1/Contents/PlugIns"
  local queue=("$exe") f dep name src
  while [ ${#queue[@]} -gt 0 ]; do
    f="${queue[0]}"; queue=("${queue[@]:1}")
    for dep in $(otool -L "$f" | tail -n +2 | awk '{print $1}'); do
      case "$dep" in /usr/lib/*|/System/*) continue ;; esac
      name="$(basename "$dep")"
      if [ ! -e "$plug/$name" ]; then
        case "$dep" in
          @rpath/*|@loader_path/*|@executable_path/*) src="$SDLDIR/lib/$name" ;;
          *) src="$dep" ;;
        esac
        [ -e "$src" ] || { echo "cannot find $dep (needed by $f)"; exit 1; }
        cp "$(readlink -f "$src")" "$plug/$name"; chmod u+w "$plug/$name"
        install_name_tool -id "@rpath/$name" "$plug/$name" 2>/dev/null
        queue+=("$plug/$name")
      fi
      [ "$dep" = "@rpath/$name" ] || install_name_tool -change "$dep" "@rpath/$name" "$f" 2>/dev/null
    done
  done
  # sdl2-compat finds SDL3 at run time, as @loader_path/libSDL3.dylib
  cp "$(readlink -f "$SDLDIR/lib/libSDL3.0.dylib")" "$plug/libSDL3.dylib"; chmod u+w "$plug/libSDL3.dylib"
  install_name_tool -id @rpath/libSDL3.dylib "$plug/libSDL3.dylib" 2>/dev/null
  # only the bundle's own PlugIns, so nothing is picked up from Homebrew's folders at run time
  for f in $(otool -l "$exe" | awk '/cmd LC_RPATH/{getline; getline; print $2}'); do
    [ "$f" = "@executable_path/../PlugIns" ] || install_name_tool -delete_rpath "$f" "$exe"
  done
  otool -l "$exe" | grep -q "path @executable_path/../PlugIns" || install_name_tool -add_rpath @executable_path/../PlugIns "$exe"
  for f in "$plug"/*.dylib; do codesign --force -s - "$f" 2>/dev/null; done
}

# plist <app> <bundle id> <version> <oldest macOS> (Homebrew builds its libraries for the macOS it is on)
# NSHighResolutionCapable is true again (28 Nov): the menu, panel and toasts are drawn at full Retina. Only the picture
# is drawn smaller, bogCouture.renderWidth pixels across (1400 by default), and scaled up (RenderLoop in the patch).
plist() {
  cat > "$1/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>VJ</string>
  <key>CFBundleDisplayName</key><string>VJ</string>
  <key>CFBundleIdentifier</key><string>$2</string>
  <key>CFBundleExecutable</key><string>Bog Couture</string>
  <key>CFBundleIconFile</key><string>BogCouture</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$3</string>
  <key>CFBundleVersion</key><string>$3</string>
  <key>LSMinimumSystemVersion</key><string>$4</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSMicrophoneUsageDescription</key><string>VJ listens to the mixer to move the visuals with the music.</string>
  <key>NSLocalNetworkUsageDescription</key><string>The phone remote: phones and tablets on this network control the visuals.</string>
  <key>NSBonjourServices</key><array><string>_http._tcp</string></array>
</dict></plist>
EOF
}

# the main app: the frontend
APP="$TMP/main/VJ.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/PlugIns" "$APP/Contents/Resources"
cp "$FE_EXE" "$APP/Contents/MacOS/Bog Couture"
copy_libs "$APP"
cp "$TMP/BogCouture.icns" "$APP/Contents/Resources/"
cp "$FE/src/resources/gpl-3.0.txt" "$APP/Contents/Resources/"
# the phone remote's page (served by the app itself: no internet needed) and its API notes
mkdir -p "$APP/Contents/Resources/remote"
cp "$HERE/remote/"* "$APP/Contents/Resources/remote/"
cp "$HERE/REMOTE.txt" "$APP/Contents/Resources/remote/REMOTE.txt"
sed "s|@PACK@|$PACKROOT|g" "$HERE/frontend/Bog Couture.properties.in" > "$APP/Contents/Resources/Bog Couture.properties"
plist "$APP" ie.bogcouture.projectm "2.0.0 (projectMSDL 2.0.0, libprojectM ${PM_TAG#v})" 15.0
codesign --force --deep -s - "$APP"

# the fallback player
PAPP="$TMP/player/Bog Couture (player).app"
mkdir -p "$PAPP/Contents/MacOS" "$PAPP/Contents/PlugIns" "$PAPP/Contents/Resources"
cp "$W/player/Bog Couture" "$PAPP/Contents/MacOS/"
copy_libs "$PAPP"
cp "$TMP/BogCouture.icns" "$PAPP/Contents/Resources/"
plist "$PAPP" ie.bogcouture.player "1.0 (libprojectM ${PM_TAG#v})" 14.0
codesign --force --deep -s - "$PAPP"

# 5. install. What is in DEST now becomes a fallback if it is one of the older apps (the first time only).
mkdir -p "$(dirname "$DEST")"
if [ -d "$DEST" ] && [ -e "$DEST/Contents/Frameworks/fastlocale.dylib" ] && [ ! -d "$OLD_DEST" ]; then
  mv "$DEST" "$OLD_DEST"                                     # the Steam-based app
fi
if [ -d "$DEST" ] && [ -x "$DEST/Contents/MacOS/Bog Couture" ] && [ ! -e "$DEST/Contents/Frameworks/fastlocale.dylib" ] \
   && [ ! -e "$DEST/Contents/Resources/Bog Couture.properties" ] && [ ! -d "$PLAYER_DEST" ]; then
  mv "$DEST" "$PLAYER_DEST"                                  # our own player, as it was installed
fi
# the Steam-based fallback loads its locale fix from its own folder (it pointed at "Bog Couture.app" before the rename)
if [ -d "$OLD_DEST" ] && [ -e "$OLD_DEST/Contents/Frameworks/fastlocale.dylib" ]; then
  want="$OLD_DEST/Contents/Frameworks/fastlocale.dylib"
  if [ "$(/usr/libexec/PlistBuddy -c 'Print :LSEnvironment:DYLD_INSERT_LIBRARIES' "$OLD_DEST/Contents/Info.plist" 2>/dev/null)" != "$want" ]; then
    /usr/libexec/PlistBuddy -c "Set :LSEnvironment:DYLD_INSERT_LIBRARIES $want" "$OLD_DEST/Contents/Info.plist" 2>/dev/null \
      || /usr/libexec/PlistBuddy -c "Add :LSEnvironment:DYLD_INSERT_LIBRARIES string $want" "$OLD_DEST/Contents/Info.plist"
    codesign --force --deep -s - "$OLD_DEST"
  fi
fi
if [ ! -d "$PLAYER_DEST" ] || [ "$HERE/player/main.cpp" -nt "$PLAYER_DEST/Contents/MacOS/Bog Couture" ]; then
  rm -rf "$PLAYER_DEST"; cp -R "$PAPP" "$PLAYER_DEST"; echo "built: $PLAYER_DEST"
fi
rm -rf "$DEST"; cp -R "$APP" "$DEST"
echo "built: $DEST"

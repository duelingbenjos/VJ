#!/bin/bash
# Builds VJ (formerly Bog Couture) on Linux: the same app as build_app.sh makes on the Mac (projectMSDL pinned to the Steam 2.0.0
# build's code, our patch and files on top, on libprojectM 4.1.8 with our patch), from the same sources, installed as a
# folder instead of an .app bundle. The Mac's build_app.sh is untouched by this script and the other way round.
#
# usage: build_linux.sh [install folder]        (default ~/.local/opt/bog-couture)
#        BOG_BUILD_JOBS=N                       compile jobs (default: every core; 2 on a shared machine)
# Any other install folder is a side install: the app only, the vj launcher and the menu entry are left alone.
#
# Installs:
#   ~/.local/opt/bog-couture/Bog Couture              the app (named so its settings, log and window match the Mac's)
#   ~/.local/opt/bog-couture/Bog Couture.properties   every setting with notes (the Mac's Contents/Resources copy)
#   ~/.local/opt/bog-couture/remote/                  the phone remote's page
#   ~/.local/bin/vj                                   starts it (takes the same options: --presetPath= ...)
#   ~/.local/bin/bog-couture                          the same, under the old name
# The folder, the executable and the settings keep the old name (bog-couture, "Bog Couture"), as on the Mac, so the
# settings carry over; only what you see is called VJ.
#   ~/.local/share/applications/bog-couture.desktop   the app in the desktop's menu
# Keeps: settings, keys.txt and the logs in ~/.config/bog-couture/, the Mixer Lab's presets in ~/.cache/bog-couture/.
#
# Needs (Ubuntu 26.04): sudo apt install build-essential cmake ninja-build pkg-config libsdl2-dev libsdl3-dev \
#   libpoco-dev libfreetype-dev libgl-dev libegl-dev libglew-dev libavahi-compat-libdnssd-dev
# (libavahi-compat-libdnssd-dev is optional: without it the phone remote works by IP address only.)
# The sources and the builds live in ~/.cache/BogCoutureApp (a plain path: projectM's build breaks on the brackets
# in "Source (for tinkering)").
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PACKROOT="$(cd "$HERE/../.." && pwd)"
DEFAULT_DEST="$HOME/.local/opt/bog-couture"
DEST="${1:-$DEFAULT_DEST}"; DEST="${DEST%/}"
W="${BOG_APP_WORK:-${XDG_CACHE_HOME:-$HOME/.cache}/BogCoutureApp}"
PM_TAG=v4.1.8
FE_COMMIT=86885bef2e2d7b7b0a6f13180309cf893b5bb5b0   # projectMSDL tag 2.0.0-pre1 = the Steam 2.0.0 build's code (as build_app.sh)
JOBS="${BOG_BUILD_JOBS:-$(nproc 2>/dev/null || echo 4)}"   # BOG_BUILD_JOBS=2 on a shared machine (a compile job holds 1-2 GB)
mkdir -p "$W"

CMAKE="${CMAKE:-$(command -v cmake || true)}"
[ -n "$CMAKE" ] && [ -x "$CMAKE" ] || { echo "No cmake: sudo apt install cmake (see the top of this script)"; exit 1; }
GEN=(); command -v ninja >/dev/null && GEN=(-G Ninja)
fresh() {
  local cache="$1/CMakeCache.txt"
  [ -f "$cache" ] || return 0
  local want="Unix Makefiles"; [ ${#GEN[@]} -gt 0 ] && want=Ninja
  grep -q "^CMAKE_GENERATOR:INTERNAL=$want\$" "$cache" || rm -rf "$1"
}

# 1. libprojectM, pinned, patched (as build_app.sh)
if [ ! -d "$W/projectm" ]; then
  git clone -q --depth 1 --branch "$PM_TAG" --recurse-submodules --shallow-submodules \
    https://github.com/projectM-visualizer/projectm.git "$W/projectm"
fi
if git -C "$W/projectm" apply --check "$HERE/patches/libprojectm-bcx.patch" 2>/dev/null; then
  git -C "$W/projectm" apply "$HERE/patches/libprojectm-bcx.patch"
elif ! git -C "$W/projectm" apply --reverse --check "$HERE/patches/libprojectm-bcx.patch" 2>/dev/null; then
  git -C "$W/projectm" checkout -q -- src vendor/hlslparser vendor/SOIL2
  git -C "$W/projectm" apply "$HERE/patches/libprojectm-bcx.patch"
fi
grep -q projectm_bc_set_external "$W/projectm/src/libprojectM/MilkdropPreset/PerFrameContext.cpp" || { echo "patch not applied"; exit 1; }
fresh "$W/build-projectm"
echo "building libprojectM $PM_TAG (log: $W/build.log)"
"$CMAKE" -S "$W/projectm" -B "$W/build-projectm" "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF -DENABLE_PLAYLIST=ON -DBUILD_TESTING=OFF -DENABLE_SDL_UI=OFF \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_INSTALL_PREFIX="$W/install" > "$W/cmake.log"
"$CMAKE" --build "$W/build-projectm" -j "$JOBS" > "$W/build.log" 2>&1 || { tail -30 "$W/build.log"; exit 1; }
"$CMAKE" --install "$W/build-projectm" > /dev/null

# 2. the frontend (projectMSDL), pinned, reset to that commit every time, then our patch and files on top (as build_app.sh)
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
# the phone remote (as build_app.sh), plus Bonjour from Avahi's dns_sd compatibility library when it is installed
cat >> "$FE/src/CMakeLists.txt" <<'CMAKE'

# Bog Couture: the phone remote (RemoteServer.cpp; MixerLabRemote.inc is included by MixerLab.cpp)
find_package(Poco REQUIRED COMPONENTS Net)
target_sources(projectMSDL PRIVATE RemoteServer.cpp RemoteServer.h)
target_link_libraries(projectMSDL PRIVATE Poco::Net)
# Bog Couture, Linux: Bonjour through Avahi (libavahi-compat-libdnssd-dev), if it is there
find_path(BOG_DNSSD_INCLUDE dns_sd.h PATH_SUFFIXES avahi-compat-libdns_sd)
find_library(BOG_DNSSD_LIB dns_sd)
if(BOG_DNSSD_INCLUDE AND BOG_DNSSD_LIB)
    target_include_directories(projectMSDL PRIVATE ${BOG_DNSSD_INCLUDE})
    target_link_libraries(projectMSDL PRIVATE ${BOG_DNSSD_LIB})
    target_compile_definitions(projectMSDL PRIVATE BOG_HAVE_DNSSD)
    message(STATUS "Bog Couture: Bonjour via ${BOG_DNSSD_LIB}")
else()
    message(STATUS "Bog Couture: no dns_sd, the phone remote works by IP address only")
endif()
CMAKE
printf '#define BC_PACK_ROOT "%s"\n' "$(printf '%s' "$PACKROOT" | sed 's/[\\"]/\\&/g')" > "$FE/src/BogCouturePack.h"
fresh "$W/build-frontend"
echo "building the app (log: $W/build-frontend.log)"
"$CMAKE" -S "$FE" -B "$W/build-frontend" "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$W/install" -DENABLE_FREETYPE=ON > "$W/cmake-frontend.log"
"$CMAKE" --build "$W/build-frontend" -j "$JOBS" > "$W/build-frontend.log" 2>&1 \
  || { grep -B2 -A8 "error" "$W/build-frontend.log" | head -80; exit 1; }
FE_EXE="$W/build-frontend/src/projectMSDL"
[ -x "$FE_EXE" ] || { echo "no app at $FE_EXE"; exit 1; }

# 3. install: a folder with the app, its settings notes and the remote's page side by side. Poco finds
# "Bog Couture.properties" next to "Bog Couture", and SDL_GetBasePath() (the remote's page) is that folder.
STAGE="$(mktemp -d)"; trap 'rm -rf "$STAGE"' EXIT
cp "$FE_EXE" "$STAGE/Bog Couture"
mkdir -p "$STAGE/remote"
cp "$HERE/remote/"* "$STAGE/remote/"
cp "$HERE/REMOTE.txt" "$STAGE/remote/REMOTE.txt"
cp "$FE/src/resources/gpl-3.0.txt" "$STAGE/"
cp "$HERE/icon/vj-icon-256.png" "$STAGE/icon.png"
# the settings notes, with the Mac's folders swapped for Linux's (the code's own defaults match: MixerLab.cpp)
sed -e "s|@PACK@|$PACKROOT|g" \
    -e 's|~/Library/Application Support/Bog Couture/|~/.config/bog-couture/|g' \
    -e 's|~/Library/Caches/Bog Couture/|~/.cache/bog-couture/|g' \
    -e 's|\${system.homeDir}Library/Logs/|${system.homeDir}.config/bog-couture/|g' \
    -e 's|in ~/Library/Logs)|in ~/.config/bog-couture)|g' \
    "$HERE/frontend/Bog Couture.properties.in" > "$STAGE/Bog Couture.properties"
if grep -n "Library/" "$STAGE/Bog Couture.properties"; then
  echo "warning: Mac folders left in Bog Couture.properties (above): add them to build_linux.sh's sed"
fi

mkdir -p "$(dirname "$DEST")"
rm -rf "$DEST"; cp -R "$STAGE" "$DEST"; chmod 755 "$DEST"
# a side install (any folder but the default: a test build next to the real one) stops here: the vj launcher and the
# desktop's menu entry keep pointing at the default folder's app
if [ "$(realpath -m "$DEST")" != "$(realpath -m "$DEFAULT_DEST")" ]; then
  echo "built: $DEST/Bog Couture  (a side install: vj and the menu entry still start $DEFAULT_DEST)"
  exit 0
fi
mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
# a wrapper, not a link: the app finds its settings notes and the remote's page next to its own path
for w in vj bog-couture; do
cat > "$HOME/.local/bin/$w" <<EOF
#!/bin/sh
# Starts VJ (built by "$HERE/build_linux.sh").
exec "$DEST/Bog Couture" "\$@"
EOF
chmod +x "$HOME/.local/bin/$w"
done
cat > "$HOME/.local/share/applications/bog-couture.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=VJ
Comment=Live visuals that follow the music
Exec="$DEST/Bog Couture"
Icon=$DEST/icon.png
Categories=AudioVideo;Audio;Video;
Terminal=false
EOF
echo "built: $DEST/Bog Couture  (start it with: vj)"

BOG COUTURE.APP: OUR OWN PROJECTM, BUILT FROM SOURCE (27 Nov 2026)
=================================================================
From now on the pack runs in our own player, not the Steam projectM. It is libprojectM 4.1.8 (the engine,
from github.com/projectM-visualizer/projectm, pinned to tag v4.1.8) with a small patch, and our own player
around it (player/main.cpp: the window, the audio input, the playlist, the HUD and the Mixer Lab).

BUILD
    "Source (for tinkering)/app/build_app.sh"
Makes ~/Applications/Bog Couture.app. The first build keeps the old Steam-based app as
~/Applications/Bog Couture (old).app, as a fallback. Needs Xcode, SDL2 from Homebrew (sdl2-compat and sdl3 in
/usr/local) and CMake 3.21 or newer: the script uses the one on PATH, or the Android SDK's
(~/Library/Android/sdk/cmake/3.22.1); CMAKE=/path/to/cmake picks another. The projectM source and the build go
in ~/Library/Caches/BogCoutureApp (projectM's build breaks on the brackets in "Source (for tinkering)").
The app is Intel-only (this Mac and Homebrew's SDL are Intel) and signed ad hoc. macOS asks for microphone access
the first time, and again after each rebuild.

OUR PATCH (patches/libprojectm-bcx.patch, applied by the script)
  - bcx1..bcx8: eight values the player sets from outside (projectm_bc_set_external), which preset per-frame code
    can read. The Mixer Lab uses them to switch parts instantly and to fire the drop.
  - projectm_bc_preload_textures: loads every texture at start (about 2 s of black; about 580 MB of graphics
    memory), so changing preset never stops to decode a picture file. Loaded textures are kept until they pass
    1.5 GB, instead of one being thrown away on every preset change.
  - The shader translator built a "C" locale for every number it wrote out (slow on macOS); it uses the built-in one.
Preset changes measured on the test track, a change every 4 s (worst frame each second, ms):
    old app (Steam 4.1.0 + fastlocale):  typically 80-250, worst 400-830
    this app:                            typically 130-280, worst 450-900 (texture preload takes 2.1 s at start)
What is left is the graphics driver compiling each preset's shaders, which has to happen on the main thread.

SETTINGS AND KEYS
    ~/Library/Application Support/Bog Couture/settings.txt    (written with the defaults on first run)
    ~/Library/Application Support/Bog Couture/keys.txt        (the same)
    ~/Library/Logs/Bog Couture.log                            (what it found: presets, audio device, the lab)
Delete either file to get the defaults back. Settings (same meanings as projectM's): presetPath, texturePath
(default: this pack), audioDevice (part of the name, default X1800; empty = the Mac's default input),
presetDuration 30, transitionDuration 2, hardCutsEnabled 1, hardCutDuration 15, hardCutSensitivity,
beatSensitivity, shuffleEnabled 1, fps 60, fullscreen 1, monitor (0 = the main screen; 1 = the projector),
width/height, meshX/meshY, preloadTextures 1. The HUD: hudX, hudY (0..1 from the top left), hudScale,
hudOpacity, hudLines (which lines: preset source motion geoms look posts auto lock audio fps keys), hudOnStart.
The lab: labOnStart, autoSeconds (how often auto-cycle picks a new combination). Any setting can also be given
on the command line as --name=value (the test rig does this).

THE KEYS (defaults; change them in keys.txt)
    H        HUD on/off                      Tab      Mixer Lab on/off (out of it the pack plays as usual)
    F        fullscreen on/off               L        lock the preset (not in the lab)
    Right    next preset                     Left     previous preset
    D        next audio input                Cmd+Q    quit
  In the Mixer Lab:
    Q / W    source back / on                A / S    motion back / on
    Z / X    look back / on                  1-6      fold or tear on/off (kaleido, mirror, tape, ...)
    7-9      post on/off (tape, night, ...)  R        random combination
    C        auto-cycle on/off               Return   save this combination
    Space    fire the drop (the preset's own drop, still at most 2 flashes a second)
The keypad's digits and Enter work too.

THE MIXER LAB
Tab switches to one preset holding every part in mixer.py (sources, motions, geoms, looks, posts); the keys pick
which are on, instantly, with no reload. The parts come from mixer.py itself (python3 mixer.py --list), so a part
added there shows up in the lab next time the app starts. Return appends the combination to
"Source (for tinkering)/saved_mixes.txt"; turn the saved ones into presets with
    python3 mixer.py --saved          (into "Mixer saved" at the pack root, or BOG_OUT=<folder>)
and copy the keepers into the pack. One combination as a preset, printed: python3 mixer.py --emit source=puca
motion=tunnel geoms=kaleido,tape look=hexled posts=tape. The lab preset itself: python3 mixer.py --lab.

TESTING WITH THE MAC TEST RIG (Source (for tinkering)/mactest)
Give our build its own rig folder, then run any tool with the same BOG_TEST_DIR:
    BOG_TEST_DIR=~/Library/Caches/BogCoutureTestOwn PROJECTM_APP=~/Applications/"Bog Couture.app" ./setup.sh
    BOG_TEST_DIR=~/Library/Caches/BogCoutureTestOwn ./compilecheck.sh build_presets6.py
Without BOG_TEST_DIR the rig still uses its old copy of the Steam app, for comparisons.

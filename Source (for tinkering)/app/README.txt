BOG COUTURE.APP: PROJECTM'S OWN APP AGAIN, BUILT FROM SOURCE, WITH THE MIXER LAB (27 Nov 2026)
================================================================================================
Bog Couture.app is projectM's own window and menu again: the same app as the Steam build (projectMSDL 2.0.0).
Esc shows and hides the menu. The settings window, the preset controls and the keys are where they were.
On top of that it has our additions: the Mixer Lab, its HUD and keys, and the texture preload.
Underneath is libprojectM 4.1.8 (the engine) with our small patch. Nothing comes from Steam.

It is built from:
  - projectMSDL (github.com/projectM-visualizer/frontend-sdl2), pinned to tag 2.0.0-pre1 (commit 86885be). This is
    the code of the Steam 2.0.0 build: same menus, same settings window, same keys.
  - frontend/MixerLab.cpp and .h (ours: the Mixer Lab, the HUD, our keys, the settings file).
  - patches/frontend-bc.patch (ours: hooks those into projectMSDL, plus three small upstream bug fixes, below).
  - libprojectM 4.1.8 with patches/libprojectm-bcx.patch (as before).

BUILD
    "Source (for tinkering)/app/build_app.sh"
Makes ~/Applications/Bog Couture.app. Needs Xcode and, from Homebrew: cmake, poco, freetype, sdl2-compat and sdl3.
The sources and the build go in ~/Library/Caches/BogCoutureApp (projectM's build breaks on the brackets in
"Source (for tinkering)"). Each build resets projectMSDL to the pinned commit and applies our patch again.
The app is Intel-only and signed ad hoc. macOS asks for microphone access the first time, and again after each
rebuild.

THE FALLBACKS (both stay in ~/Applications)
    Bog Couture (player).app   our own small player from this morning (player/main.cpp). Same Mixer Lab and keys,
                               no Esc menu. Uses settings.txt and keys.txt. The script rebuilds it only if
                               player/main.cpp changes.
    Bog Couture (old).app      the Steam-based app (projectMSDL 2.0.0 + libprojectM 4.1.0 + the locale fix). Its
                               settings are the Steam projectM's (~/Library/Preferences/projectM).

SETTINGS
    ~/Library/Application Support/Bog Couture/Bog Couture.properties   the settings (projectM's own file format)
    ~/Library/Application Support/Bog Couture/keys.txt                 our keys (shared with the (player) app)
    ~/Library/Logs/Bog Couture.log                                      the log (the (player) app writes here too)
    ~/Library/Application Support/Bog Couture/Bog Couture.UI.ini        where the menu's windows were left
The Steam projectM's settings are never touched.
The first start made Bog Couture.properties from the old player's settings.txt: this pack, the X1800, 30 s per
preset, 2 s transitions, hard cuts on after 15 s, shuffle on, 60 fps, fullscreen, mesh 48x32.
Change settings in the app: Esc, File > Settings..., then "Save Settings". Or edit the file. Delete it to start again.
Every setting, with notes, is in Bog Couture.app/Contents/Resources/Bog Couture.properties. "Reset" in the
settings window goes back to the value there.
Our own settings are on the "Mixer Lab & HUD" tab: the HUD (on at start, position, size, opacity, which lines),
start in the lab, auto-cycle seconds, preload textures. HUD changes show at once.
Audio input: the first input with "X1800" in its name. If there is none, the Mac's default input.
"Monitor" now counts like projectM: 0 = wherever macOS puts the window, 1 = the first screen, 2 = the second.
Settings can also be given on the command line, as before: --presetPath= --texturePath= --width= --height=
--fullscreen= --audioDevice= --fps= and the rest (Help > Quick Help > Command Line Arguments lists them all).
Ours: --preloadTextures=0/1 --hudOnStart=0/1 --labOnStart=0/1 --meshX= --meshY=

THE KEYS
projectM's own keys, unchanged:
    Esc               show / hide the menu (and the mouse pointer)
    N / Shift+N       next preset (cut / smooth)          P / Shift+P   previous preset
    Backspace         back to the last preset played      R / Shift+R   random preset
    Space             lock the preset                     Y             shuffle on/off
    A                 aspect correction on/off            Up / Down     beat sensitivity up / down
    Cmd+F             fullscreen (right click too)        Cmd+I         next audio input
    Cmd+M             move to the next screen             Cmd+C         copy the preset's file path
    Cmd+Q             quit
    Mouse wheel: next / previous preset. Shift+click: add a waveform. Middle click: clear them.
    Drop a preset or a folder on the window to add it to the playlist.
Ours, on keys projectM does not use (none had to move):
    H                 HUD on/off (works with the menu shown or hidden)
    Tab               Mixer Lab on/off
    F                 fullscreen on/off
    L                 lock the preset (not in the lab)
    Right / Left      next / previous preset (not in the lab)
    D                 next audio input
In the Mixer Lab:
    Q / W    source back / on                A / S    motion back / on
    Z / X    look back / on                  1-6      fold or tear on/off (kaleido, mirror, tape, ...)
    7-9      post on/off (tape, night, ...)  R        random combination
    C        auto-cycle on/off               Return   save this combination
    Space    fire the drop (the preset's own drop, still at most 2 flashes a second)
  In the lab A, R and Space do the lab's thing instead of projectM's. Everything else keeps projectM's meaning.
  N, P, Backspace, the mouse wheel and the menu's preset items leave the lab and go back to the playlist.
The rules: Esc always shows and hides the menu. Cmd keys are always projectM's. None of our keys work while you
are typing in a box in the menu. Change our keys in keys.txt. A key there that is one of projectM's own keeps
projectM's meaning outside the lab (the log says so). Help > Quick Help lists all the keys, ours at the end.

THE MIXER LAB
Tab switches to one preset holding every part in mixer.py (sources, motions, geoms, looks, posts). The keys pick
which are on, instantly, with no reload. The HUD (H) shows which. The menu has a "Mixer" entry too: the lab, the
HUD, each part, random, auto-cycle, save and the drop. The parts come from mixer.py itself (python3 mixer.py --list),
so a part added there shows up in the lab next time the app starts. Return appends the combination to
"Source (for tinkering)/saved_mixes.txt"; turn the saved ones into presets with
    python3 mixer.py --saved          (into "Mixer saved" at the pack root, or BOG_OUT=<folder>)
and copy the keepers into the pack. One combination as a preset, printed: python3 mixer.py --emit source=puca
motion=tunnel geoms=kaleido,tape look=hexled posts=tape. The lab preset itself: python3 mixer.py --lab.

OUR PATCH TO LIBPROJECTM (patches/libprojectm-bcx.patch)
  - bcx1..bcx8: eight values the app sets from outside (projectm_bc_set_external), which preset per-frame code
    can read. The Mixer Lab uses them to switch parts instantly and to fire the drop.
  - projectm_bc_preload_textures: loads every texture at start (about 2 s of black; about 580 MB of graphics
    memory), so changing preset never stops to decode a picture file.
  - The shader translator built a "C" locale for every number it wrote out (slow on macOS); it uses the built-in one.

THREE UPSTREAM BUGS FIXED (they are in the Steam build too)
  - Playback > "Play Next Preset" went back one preset instead. It goes to the next one now.
  - The "Enable Hard Cuts" box in the settings window switched aspect correction instead of hard cuts.
  - The "Exclusive Fullscreen Mode" box saved a setting nothing read (fixed upstream later, in 14e532e).

PRESET CHANGES
Measured on the test track, a change every 4 s (worst frame each second, ms):
    old app (Steam 4.1.0 + fastlocale):  typically 80-250, worst 400-830
    (player) app:                        typically 130-280, worst 450-900
    this app (27 Nov, 960x540):          typically 150-280, worst 500-930  (the (player) app in the same test:
                                         typically 130-280, worst 420-820)
The same, within the noise: both use the same engine. What is left is the graphics driver compiling each preset's
shaders, which has to happen on the main thread.

TESTING WITH THE MAC TEST RIG (Source (for tinkering)/mactest)
Give our build its own rig folder, then run any tool with the same BOG_TEST_DIR:
    BOG_TEST_DIR=~/Library/Caches/BogCoutureTestOwn PROJECTM_APP=~/Applications/"Bog Couture.app" ./setup.sh
    BOG_TEST_DIR=~/Library/Caches/BogCoutureTestOwn ./compilecheck.sh build_presets6.py
Run setup.sh again after each rebuild. Without BOG_TEST_DIR the rig still uses its old copy of the Steam app.

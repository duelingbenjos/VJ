BOG COUTURE.APP: PROJECTM'S OWN APP AGAIN, BUILT FROM SOURCE, WITH THE MIXER LAB (27 Nov 2026, panel, groups, playlists)
================================================================================================
Bog Couture.app is projectM's own window and menu again: the same app as the Steam build (projectMSDL 2.0.0).
Esc shows and hides the menu. The settings window, the preset controls and the keys are where they were.
On top of that it has our additions: the Mixer Lab, its panel, toasts, groups and keys, and the texture preload.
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
BOG_SETTINGS_DIR=<folder> (the test rig sets it) moves all of these, and the lab presets (below), into that folder,
made from the defaults if it is empty: the settings, keys.txt, UI.ini, the log, and <folder>/Mixer Lab.
The first start made Bog Couture.properties from the old player's settings.txt: this pack, the X1800, 30 s per
preset, 2 s transitions, hard cuts on after 15 s, shuffle on, 60 fps, fullscreen, mesh 48x32.
Change settings in the app: Esc, File > Settings..., then "Save Settings". Or edit the file. Delete it to start again.
Every setting, with notes, is in Bog Couture.app/Contents/Resources/Bog Couture.properties. "Reset" in the
settings window goes back to the value there.
Our own settings are on the "Mixer Lab & HUD" tab: the panel (on at start, position, size, opacity; or the compact
HUD of a few text lines instead, and which lines), the toasts (on, position, size, opacity, how long they stay),
start in the lab, auto-cycle seconds or drops, whether auto-cycle uses only the set, preload textures. Changes show at once.
RENDER SIZE (28 Nov): the picture is drawn 1400 pixels across (the height follows the window's shape: 1400 x 875 on
the 16" MBP) and scaled up to fill the window or the screen. The Esc menu, the panel and the toasts are drawn on top
at full Retina, so they stay sharp. macOS's display settings are not touched. Setting: "Render Width (pixels)" at the
top of the "Mixer Lab & HUD" tab (bogCouture.renderWidth; 0, or wider than the window, = full size, 3072 across;
--renderWidth= on the command line). A change shows half a second after the slider stops. Measured in a 3072 x 1920
window, 71 Kells Wormhole, no frame cap: full size about 57-79 frames a second, 1400 about 100-125.
(How: our libprojectM patch lets the app give projectM the framebuffer to draw its finished frame into,
projectm_bc_set_output_fbo; RenderLoop draws into its own one at the render size and blits it up, smoothed.)
The test rig passes --renderWidth=0, so its pictures and flash counts stay full size like Steam's.
Audio input: the first input with "X1800" in its name. If there is none, the Mac's default input.
"Monitor" now counts like projectM: 0 = wherever macOS puts the window, 1 = the first screen, 2 = the second.
Settings can also be given on the command line, as before: --presetPath= --texturePath= --width= --height=
--fullscreen= --audioDevice= --fps= and the rest (Help > Quick Help > Command Line Arguments lists them all).
Ours: --preloadTextures=0/1 --hudOnStart=0/1 --labOnStart=0/1 --warmLab=0/1 --meshX= --meshY=
The lab presets are made into bogCouture.labDir (~/Library/Caches/Bog Couture/Mixer Lab); delete it to start again.

THE KEYS
The whole Mixer Lab works from the keyboard, with the panel hidden (the screen is mirrored to the projector, so the
crowd sees whatever is on it). The mouse is an extra. Help > Quick Help > "Bog Couture Key Card" shows this card.

  EVERYWHERE                                    THE LAB: ONE ROW PER SLOT (left hand)
    Tab        Mixer Lab on/off                   Q  W      SOURCE  back / on
    H          panel on/off (hold H: peek)        A  S      MOTION  back / on      D  F   PALETTE back / on
    T          toasts on/off                      Z  X      LOOK    back / on
    Cmd+F      fullscreen (F too, outside lab)    Shift + any of those: jump past this family (parts
    I          next audio input                              from one preset), or 5 on
    Esc        projectM's menu                    1-6       FOLDS 1-6 on/off       7-9  POSTS 1-3 on/off
                                                  E         switch cursor on (Shift+E back), through every
  PLAYING                                                   fold and post;  0  flips the one under it
    R          random pick (from the set)
    C          auto-cycle on/off                GROUPS AND SETS
    Shift+C    auto-cycle every few seconds,      Shift+1..9  group 1-9 in / out of the set
               every drop, every 2 or 4 drops     Shift+0     clear the set (everything again)
    Space      fire the drop                      [  ]        solo the group before / after
    Return     save the combination               G           save this combination as a new group
               (saved_mixes.txt)                  Shift+G     add the part changed last to the group picked last
                                                  V  B        named set back / on
                                                  Shift+B     save the groups that are on as a named set
  PLAYLIST (everywhere, in the lab or not)
    /          playlist on/off                    Shift+/     add the set on screen to the end of the playlist
    ,  .       previous / next entry              Shift+M     this entry's rule: until next, 1 2 4 8 drops, 30 s, 1 2 4 min
    M          restart this entry                 ;  '        move this entry earlier / later
    Shift+, .  previous / next playlist           Shift+;     take this entry out (it plays on)

Outside the lab: L locks the preset, Left / Right go to the previous / next preset, F is fullscreen.
projectM's own keys are unchanged: N, P, Backspace, R, Y, Space, A, Up, Down, Cmd+F, Cmd+I, Cmd+M, Cmd+C, Cmd+Q, the
mouse wheel, right click, Shift+click, middle click. In the lab our keys win over A, R and Space; N, P, Backspace, the
wheel and the menu's preset items leave the lab for the playlist. Esc and every Cmd key are always projectM's.
None of our keys work while you type in a box. No F-keys (the Touch Bar has none).
The keys live in ~/Library/Application Support/Bog Couture/keys.txt: one "action = key" a line, Shift+X for a shifted
key, several keys separated by spaces. The app replaces an old default keys.txt with this map (the old one is kept
as keys.txt.v1 or keys.txt.v2); a keys.txt you had changed is kept, and the new keys get their defaults (its old
queue keys become the playlist keys). The log names any clash.

THE MIXER LAB
Tab switches to the lab. Every part in mixer.py is in it (sources, motions, folds, looks, palettes, posts); the keys
and the panel pick which are on.
- What happens underneath. One preset cannot hold every part any more: a shader may use 16 textures at most (this
  Mac's Radeon, and Apple silicon), and every part makes the shader longer to compile. So "mixer.py --lab-all" makes
  the lab as several presets, into ~/Library/Caches/Bog Couture/Mixer Lab, with lab.json listing what each holds.
  Each holds a run of up to 8 sources (as many as fit in 16 textures) and every motion, fold, look, palette and post.
  If the folds, looks and posts ever need more than 16 textures between them, they are split in two the same way.
  Changing a motion, fold, look, palette or post is instant. Changing to a source in another lab preset loads that
  preset, then the picture carries on from the last frame. How long that takes (27 Nov, this Mac, 31 real sources):
      the first Tab after starting the app        about 4.5 s  (the graphics driver compiles the big shared shader)
      a lab preset not used yet since starting    about 1 s
      a lab preset used before                    about 0.1 s  (our libprojectM patch keeps the compiled shaders)
  "Warm Up the Lab at Start" (settings tab) does all of that while the app starts instead (about 1 s more black at
  start for each lab preset), so no source change in the lab waits after that. It is off by default.
- The app makes the lab presets again by itself when mixer.py or any mixer_parts/*.py file changes: when you press
  Tab, and every few seconds while the lab is on (in the background; one preset load when it is done).
- "python3 mixer.py --lab-check" counts every lab preset's textures and fails if one is over 16.
- The panel (H). One column per slot: SOURCE, MOTION, FOLDS, LOOK, PALETTE (each with its colours drawn small),
  POSTS, and GROUPS. What is on is yellow; the
  switch cursor (E) has a yellow outline. Click a part to pick it, or switch it on or off. Hover over a part for what it
  is and which preset it came from. Long lists wrap into a second column, or scroll. The strip at the bottom: auto,
  random, save, drop, save as a group, the audio input (all clickable). The panel is off at start. Hold H to peek.
- The toasts: one line near the bottom left for each key, gone after 1.5 s, e.g. "MOTION  tunnel" or
  "SET  1 Night tape + 2 Beasts". T turns them off. Where, how big and how see-through: the settings tab.
- Return appends the combination to "Source (for tinkering)/saved_mixes.txt"; "python3 mixer.py --saved" makes those
  into presets (into "Mixer saved" at the pack root). One combination as a preset, printed: python3 mixer.py --emit
  source=puca motion=tunnel geoms=kaleido,tape look=hexled posts=tape palette=amber.

PALETTES
A palette recolours the picture after the look and before the posts (so tape noise stays grey): it maps brightness,
dark to bright, through a few colours. The twenty-five: original (no change, the default), mono, Causeway, tape blue,
night green, amber CRT, hypercolour, teletext (hard steps), acid, Kilkenny, closedown, blood, and (28 Nov) Ceefax,
Spectrum loader, test card, VHS bleed, lipstick, gold & black, pearl, heather, gorse, lichen, holly, UV, laser. In mixer.py they are
data (PALETTES: the colours, and steps / keep / mix); a parts file can add more. No palette makes any part of the
picture brighter, so none can add a flash: mixer.py checks every one when it loads, and refuses a palette whose
colours are too bright for their place. R and C leave the palette alone unless a group in the set names palettes.

GROUPS AND NAMED SETS
A group is a handful of parts that work together: "Source (for tinkering)/mixer_groups.txt", one a line, e.g.
    Night tape: motion=trails,melt look=nightvis folds=+tape posts=tape
    Beasts: source=puca,owl*,stampede*
    Dark anything: source=* motion=tunnel,melt look=*,!teletext
- source, motion, look, palette: one of the listed is picked. folds, posts: each listed one may be on; +name is always on; an
  unlisted one is off; "folds=" is none at all. * is every part, gabba* every part whose name starts gabba, !name
  leaves one out. Wildcards are matched against the parts there are now, so new parts join by themselves.
- The set is the groups that are on (Shift+1..9, or the boxes in the panel). R and C pick like this: one group of the
  set at random; every slot it names comes from it; a slot it leaves out comes from the other groups in the set that
  name it; a slot nobody names stays as it is. Never the same combination twice running. With the set on, Q/W, A/S,
  Z/X and E step only through what the set allows. No groups on: everything, as before.
- The tape post needs the tape fold: switching the post on switches the fold on too (in picks and by hand).
- In the panel: tick the box to put a group in the set; click its name to see its parts marked in teal; "< " marks the
  group the current combination came from. "+ new group" (or double click / right click a group to edit it): click
  parts to tick them (folds and posts: once = may be on, twice = always on), set a column's header to "out", "any"
  or "these", type a name, save. A new group is added to the file; an edited one has its line rewritten.
- G saves the current combination as a group (named after its parts; rename it in the panel). Shift+G adds the part
  you changed last to the group you picked last.
- The app reads the file again when it changes, so you can edit it in a text editor while the app runs.
Named sets: "Source (for tinkering)/mixer_sets.txt", e.g.  Beasts at night: Beasts + Night tape  auto=8
A set's auto= time is used for auto-cycle while that set is on (auto=off turns auto-cycle off). V and B step through
the named sets; Shift+B saves the groups that are on as a new one ("Set 2"; double click it in the panel to rename).
One preset per group (up to 8 scenes drawn from it, changing like the Mix presets; seeded, so the same every time):
    python3 mixer.py --group-presets [names]        (into "Mixer groups" at the pack root, or BOG_OUT=<folder>)
Both files are read by mixer.py (python3 mixer.py --groups-json shows what it makes of them), and the app uses that.


PLAYLISTS
A playlist is a list of entries played one after another. They are in "Source (for tinkering)/mixer_playlists.txt",
which can hold several. The app reads it again when you save it. It comes with one example, "Warm-up":
    Warm-up:
        Beasts at night                  2 drops or 3 min
        Night tape + Dark anything       2 min    auto=drop
        84 Rewind                        1 drop or 2 min
        Beasts + Dark anything           4 drops or 4 min
        17 Giants Causeway Soundsystem   2 min
- A name line ends in a colon and is not indented. The entries go under it, one a line.
- An entry is a named set (mixer_sets.txt), some groups mixed there and then (A + B, or one group), or a pack preset:
  its name, part of its name, or a pattern like 8?* (then one of the matches, at random).
- At the end of the line, how the entry moves on by itself: 4 min, 90 s, 1:30, 8 drops, 1 drop, "2 drops or 3 min"
  (whichever comes first), or "until next" (only the keys). The keys always work, whatever the rule.
- The name line may give a rule for the entries that give none ("Warm-up:  2 drops"), and what happens after the last
  entry: from the top again (the default), "then stop", or "then <another playlist>".
- An entry may say how auto-cycle picks while it plays: auto=8, auto=drop, auto=2drops, auto=off. A named set brings
  its own auto=. If a name could be two things, put set=, groups= or preset= in front of it.
- mixer.py reads the file for the app: "python3 mixer.py --playlists-json" shows what it makes of it. A name it cannot
  find is reported (a toast, the log, and in red in the panel), and the app skips that entry.
How it plays:
- A set entry turns the Mixer Lab on with those groups as the set and picks a combination from them at once. Its
  auto-cycle carries on inside the entry.
- A pack-preset entry leaves the lab and plays that preset through projectM's own playlist, with the normal
  transition. The preset is locked while the entry plays, so the timer, shuffle and hard cuts leave it alone. The
  next set entry goes back into the lab. N, P and the menu still change the preset by hand; the entry carries on.
- An entry that counts drops moves on at the drop: the next set is pushed on the frame after the drop frame.
  A set whose source is in another lab preset loads it then (0.1 s if it was used before, about 1 s if not).
- Toasts say what starts, e.g. "SET 2/5  Night tape + Dark anything · 2 min". In the lab the panel (H) has a PLAYLIST
  column: the playlist, its entries with their rules (* = the playlist's rule), the one playing in yellow with a bar
  for how far through it is, and what is left ("1 drop left or 1:20 left"). Outside the lab the compact HUD shows one
  playlist line. The Esc menu has Mixer > Playlist.
- In the panel: ON/off, < > for the playlist, click an entry to pick it for the buttons (teal outline), double click
  to play it. The buttons are "+ this set", "rule", "up", "down", "out"; each has its key (above).
- The edit keys act on the entry playing (or the one picked in the panel). Shift+/ adds the set on screen: if the
  groups that are on are not a named set yet, they are saved as one first ("Set 2" in mixer_sets.txt). Outside the
  lab it adds the preset on screen. With no playlist yet, it starts one ("Playlist 1").
- Shift+M changes the rule of the entry playing and counts it from then, so going round never jumps on by surprise.
- Shift+; takes the entry out of the file. If it is the one playing, it plays on until you move on.
Drops:
- The presets already know when a drop happens: the shared engine (FRAME in build_presets.py, in every pack preset
  and lab preset) counts them in q24. The app reads q24 after every frame (our libprojectM patch) and counts a drop
  each time it goes up by one. The log has a line for each, with the time.
- On the test track (the Taktix bootleg, drop at 1:04) it logged the drop at 1:04.3, about a third of a second after
  it lands (that includes getting the audio in). The other drops it logged were the tune coming back after the breaks
  at 0:12 and 2:40 (2:40.3). It does not count the short gaps at 1:27, 3:23, 3:47 and 4:10. It also calls a drop
  when the music starts from silence, and now and then in long silence (two after the track had ended).
- A preset that has just loaded cannot see a drop for its first 1.5 s, and the detector starts again with each
  preset (it compares the level with the last few seconds). So a drop that lands right on a preset change can be missed.
- Space (fire the drop) in the lab counts as a drop too.
Auto-cycle on the drop:
- Shift+C goes round: every few seconds, every drop, every 2 drops, every 4 drops (and turns auto-cycle on).
- The settings tab has "Auto-Cycle On Drops" (0 = seconds). A named set may say auto=drop or auto=2drops.

OUR PATCH TO LIBPROJECTM (patches/libprojectm-bcx.patch)
  - bcx1..bcx16: sixteen values the app sets from outside (projectm_bc_set_external), which preset per-frame code
    can read. The Mixer Lab uses them to switch parts instantly and to fire the drop (bcx9 and bcx10 carry folds and
    posts 25-48).
  - projectm_bc_preload_textures: loads every texture at start (about 2 s of black; about 580 MB of graphics
    memory), so changing preset never stops to decode a picture file.
  - projectm_bc_set_output_fbo(handle, framebuffer): where projectM draws the finished frame (0, the window, unless
    set). The render size above uses it.
  - projectm_bc_get_q(handle, n): q1..q32 of the preset on screen, as its per-frame code left them on the last frame.
    During a soft transition it is the preset being faded in. It reads a copy projectM keeps in the preset, so it is
    safe at any time on the render thread, also during loads (0 if there is no preset). The playlists use q24.
  - The shader translator built a "C" locale for every number it wrote out (slow on macOS); it uses the built-in one.
  - Pictures whose sides are not powers of two (bc_ttx, bc_ttx2, bc_slogans, bc_trace2) load at their own size
    (27 Nov). libprojectM 4.1.8's picture loader (SOIL2, vendor/SOIL2/SOIL2.c) asks the graphics driver whether it can
    show such pictures; macOS does not list the extension it looks for, so it stretched every one to a power of two
    as it loaded it (bc_ttx: 960 x 750 became 1024 x 1024). That smeared their pixels: the Errortext pages broke into
    fragments on the FLASH beat (their test, "dimmer than 0.9 = flashing text", caught the smeared edges of all the
    text), and slogans and traced lines went soft. The Steam build never did this.
  - Pictures keep the colours in the file, as in MilkDrop and the Steam build (4.1.8 darkened half-transparent edges:
    bc_cards, bc_signs).
  - The plasma transition between presets has projectM's later fix (its noise overflowed), as the Steam build has.

THE STEAM BUILD'S ENGINE
It says libprojectM 4.1.0, but it is a snapshot of projectM's development branch from spring 2026 (it has the GL
loader from February and the shader-comment fix from March, not the sprite variables from May). So it already had
most of what changed between 4.1.0 and 4.1.8 (no half-pixel drift in the warp, blur made from the previous frame,
full-scale bass/mid/treb in shaders, no decay cap), and it loads pictures with stb_image instead of SOIL2. To find
why something looks different in Steam, compare with projectM's master branch of that time, not the 4.1.0 tag.

THREE UPSTREAM BUGS FIXED (they are in the Steam build too)
  - Playback > "Play Next Preset" went back one preset instead. It goes to the next one now.
  - The "Enable Hard Cuts" box in the settings window switched aspect correction instead of hard cuts.
  - The "Exclusive Fullscreen Mode" box saved a setting nothing read (fixed upstream later, in 14e532e).

PLAYLIST TESTS (27 Nov, the test track through BlackHole, the app driven by BOG_CONTROL)
  - Drops: whole track on one lab set, nothing loading: drops at 0:00.5 (the music starting), 0:12.4, 1:04.4,
    2:40.3 and 4:33.8 (the end).
  - "Beasts at night  2 drops  auto=drop": the first drop (1:04.3) made an auto-cycle pick, the second (2:40.6)
    moved the playlist on.
  - "84 Rewind  1 drop or 50 s" with the app set to change preset every 6 s, shuffle and hard cuts on: it stayed
    for the whole 50 s, then the next set entry took the lab back. Played again, it moved on at a drop.
  - 20 s and 8 s entries moved on on time; "then loop", "then stop" and "then <playlist>" did what they say; an
    entry naming nothing was skipped with a toast.
  - , . M, Shift , . (which playlist), Shift / (it saved "Set 4" in the sets file first), Shift M, ; ' and Shift ;
    changed the file as they should; so did the panel's buttons and a double click on an entry.

PRESET CHANGES
Measured on the test track, a change every 4 s (worst frame each second, ms):
    old app (Steam 4.1.0 + fastlocale):  typically 80-250, worst 400-830
    (player) app:                        typically 130-280, worst 450-900
    this app (27 Nov, 960x540):          typically 150-280, worst 500-930  (the (player) app in the same test:
                                         typically 130-280, worst 420-820)
The same, within the noise: both use the same engine. What is left is the graphics driver compiling each preset's
shaders, which has to happen on the main thread.

TESTING WITH THE MAC TEST RIG (Source (for tinkering)/mactest)
The rig tests this app by default (its copy is in ~/Library/Caches/BogCoutureTestOwn). After each rebuild:
    "Source (for tinkering)/mactest/setup.sh"
then any tool, e.g. mactest/compilecheck.sh build_presets6.py (mactest/README.txt has the rest). Rig runs never take
the keyboard focus and keep their own settings (BOG_SETTINGS_DIR=~/Library/Caches/BogCoutureTestOwn/settings).
Testing the lab without taking the keyboard from whoever is at the Mac: start the app with BOG_CONTROL=<a file> and
append lines to that file: "key W", "key 1 shift", "keyup H", "action random", "mouse 300 140", "click 300 140"
(points, inside the window). The app does them as if pressed or clicked. Nothing reads the file without BOG_CONTROL.
SDL_MAC_BACKGROUND_APP=1 starts it without taking the keyboard focus. BOG_GROUPS_FILE, BOG_SETS_FILE and
BOG_PLAYLISTS_FILE point the app (and the mixer.py it runs) at test copies of those files.

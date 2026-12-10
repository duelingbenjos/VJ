THE PHONE REMOTE (5 Dec 2026, phase 1): a web control surface the app serves on the local network, for a phone now and
a designer view later. Esc > Mixer > Phone Remote has the address and the PIN (never a toast). Everything about it, the
API included: app/REMOTE.txt.

BOG COUTURE.APP: PROJECTM'S OWN APP AGAIN, BUILT FROM SOURCE, WITH THE MIXER LAB (27 Nov 2026, panel, groups, playlists)
================================================================================================
Bog Couture.app is projectM's own window and menu again: the same app as the Steam build (projectMSDL 2.0.0).
Esc shows and hides the menu. The settings window, the preset controls and the keys are where they were.
On top of that it has our additions: the Mixer Lab, its panel, toasts, groups and keys, and the texture preload.
Underneath is libprojectM 4.1.8 (the engine) with our small patch. Nothing comes from Steam.

It is built from:
  - projectMSDL (github.com/projectM-visualizer/frontend-sdl2), pinned to tag 2.0.0-pre1 (commit 86885be). This is
    the code of the Steam 2.0.0 build: same menus, same settings window, same keys.
  - frontend/MixerLab.cpp and .h (ours: the Mixer Lab, the HUD, our keys, the settings file), BeatTracker.cpp and .h
    (tempo, beat and phrase), MoodDetector.cpp and .h (the mood, changeovers, breakdowns and chapters).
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

  TEMPO AND PHRASE (everywhere, in the lab or not; 28 Nov)
    J          tap the beat: 4 taps set the tempo   K          bar 1 of the phrase: the beat nearest the press
               (the first tap is beat 1 of its bar)  Shift+K    beat 1 of the bar now (the bar keeps its number)
    Shift+J    forget the taps (and U / O): the     -  =       the beats 10 ms earlier / later (if the picture lags)
               audio's own tempo again               Shift+- =  the count: this beat one earlier / later in the bar
    U  O       half / double the tempo (174 -> 87 and back)

  MOOD AND CHAPTERS (everywhere, in the lab or not; 28 Nov)
    Shift+[ ]  fewer / more folds and posts: one off  \          hold the look (no auto-cycle, chapter or playlist
               / on now, and lighter / fuller picks               change): tap to hold, tap to let go; or keep it
               from here on                                       held down, and it lets go when you release it
    Shift+\    the next chapter now (on the next bar) `          what the mood detector hears now (a toast)
                                                     Shift+`    forget tonight's memory (no repeats): all fresh

  THE BACK LAYER (in the lab; 29 Nov): the arrows are the back
    Left Right       BACK back / on (the first is none: the scene as it always was)
    Shift+Left Right jump: none / the slogan boards / the next family of sources
    L  (Shift+L)     BACK STYLE on (back): depth, window, tv in the room, silhouette, wallpaper, double exposure,
                     peek, giant
    Shift+Up         SWAP, round: still / on the drop / on bar 1 / both
    Shift+Down       BACK COLOUR, round: same / darker / complementary / faded

  CAST AND ENCOUNTERS (in the lab; 29 Nov): mixer_encounters.txt
    Shift+R    an encounter now: somebody from the cast in one of the places, to suit the mood
    Shift+T    a callback now: a cast member from earlier tonight comes back, somewhere it has not been

  LOOKS AND THE WALK (in the lab; 30 Nov; LOOKS, below)
    Shift+H          the look editor and browser (on the look playing, else on what is on screen); again: closes
    G                the look editor, ticked with what is on screen (all "may be": nothing forced on)
    Shift+Backspace  PREVIOUS: the combination before this one; again: further back (20). It holds (\ lets go)
    Shift+Return     LOVE: what is on screen into the look playing (or into a look called "Loved tonight")
    Shift+N          NEVER: this source with this look, never again (mixer_never.txt)
    Shift+O  P  U    the walk between looks on / off, the next look now, stay here 3 minutes more
    Shift+I          the key card on screen (everywhere)

  RANDOM ROWS (in the lab; 29 Nov): which rows a random pick changes
    Y          the highlight to the next row (SOURCE, MOTION, FOLDS, LOOK, PALETTE, POSTS, BACK, BACK STYLE, SWAP,
               BACK COLOUR, round); the toast says which and whether it is on, e.g. "RANDOM  BACK on"
    Shift+Y    that row: on (random picks change it) / locked (it keeps its part): "RANDOM  SOURCE locked"

Outside the lab: L locks the preset, Left / Right go to the previous / next preset, F is fullscreen (in the lab they
are the back layer's and the palette's). Up and Down stay projectM's everywhere; Shift+Up and Shift+Down are ours in the lab.
projectM's own keys are unchanged: N, P, Backspace, R, Y, Space, A, Up, Down, Cmd+F, Cmd+I, Cmd+M, Cmd+C, Cmd+Q, the
mouse wheel, right click, Shift+click, middle click. In the lab our keys win over A, R, Y and Space; N, P, Backspace, the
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
  Each holds a run of up to 8 sources (as many as fit in 16 textures) and every motion, fold, look, palette and post,
  and (29 Nov) a bank of up to 11 backs with every back style (THE BACK LAYER, below).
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
  POSTS, BACK, BACK STYLE (with SWAP and BACK COLOUR under it), and GROUPS. What is on is yellow; the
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
Spectrum loader, test card, VHS bleed, lipstick, gold & black, pearl, heather, gorse, lichen, holly, UV, laser, and
(1 Dec, the dreamy side: THE DREAMY SIDE below) pastel, golden hour, dawn, Kodak fade, candy (hard steps). In mixer.py they are
data (PALETTES: the colours, and steps / keep / mix); a parts file can add more. No palette makes any part of the
picture brighter, so none can add a flash: mixer.py checks every one when it loads, and refuses a palette whose
colours are too bright for their place. R and C leave the palette alone unless a group in the set names palettes.

THE BACK LAYER (29 Nov; mixer_parts/backdrop.py)
Benji: "a little bit flat... we need another layer behind, which would allow us to bring in source images, source
slogans in another way... allowing more room for humor in the composition". So a scene can hold a second picture
behind the first, in four more slots (all pick one; the panel shows BACK, and BACK STYLE with SWAP and BACK COLOUR
under it; the compact HUD gets a BACK line whenever a back is on):
- BACK: none (the scene exactly as before; the default), a slogan board, or any source. The heavy ones (hopf, gimbal,
  tesseract, julia: loops of 16-52 steps a pixel) are not offered as backs.
  The SLOGAN BOARDS set only the approved lines of SLOGANS.txt (one per visit, moved on by a drop, as everywhere; no
  new words, never "bog"), typeset in the world's styles:
      board_ttx     big teletext double-height blocks on a blue band, a new teletext colour on each drop
      board_neon    bent neon tube (white-hot core, coloured glass, halo) on a dark brick wall, humming with the hats
      board_knit    knitted into a bottle-green jumper in cream stitches, with bands of red diamonds
      board_enamel  a chipped enamel sign with rivets and a white inset line (blue, green or red; new on each drop)
      board_chalk   grainy chalk on a smudged blackboard, the ghost of an old line rubbed out above it
- BACK STYLE, how the two go together:
      depth         the back smaller, slower, softened and dimmed, pulling away on the kick as the front punches in
      window        the front keyed out where it is dark, the back through its gaps, a dark rim round the cut
      tv            the back on an old telly in a lower corner of the scene (scanlines, glare, the red standby light);
                    only the bright parts of the front pass in front of it
      silhouette    the front as a dark cut-out with a thin rim of light, over the back lit bright
      wallpaper     the back tiled small, a half-drop repeat crawling slowly, woven like fabric
      double        double exposure: the two screened together, the back drifting and turning on its own
      peek          the back only through tears on the snare, glitch cells on the hats, a ring running out on each
                    capped flash and a slash on the drop
      giant         the back huge, dim and turning slowly, a colossus over the scene
- SWAP: still, drop, phrase (bar 1 of the phrase, while the beat is heard) or both. Front and back trade places in an
  iris wipe from the middle over 1.6 s (never a cut): the back source comes to the front at full size, and the front,
  with its motion, folds and look, goes into the back's place (into the telly, the wallpaper...).
  Never twice within 2 s (the app puts bar 1 on every drop). Set it back to still and they trade back.
- BACK COLOUR: the palette colours both layers together. same; dark (the back at half brightness); complement (the
  back's colours turned round the grey axis: the opposite hue at the same brightness); faded (washed out, nearly grey).
- The intensity ramp brings the back in as a chapter builds: faint (about 70%) at a chapter's start, full once the
  ramp is up ("The Ramp Brings the Back In", backRamp, on by default; off = always full).
- R, auto-cycle, chapters and playlists change the back like any other row (RANDOM ROWS, below): from the backs the
  set's groups name, or, where none names one, from every back, none included: about two picks in five have no back
  ("Random Back None Share", randomBackNoneShare 0.4). BACK STYLE, SWAP and BACK COLOUR only change when there is a
  back. Lock BACK (Y to it, Shift+Y) to keep the back as it is, as before 29 Nov. The night's memory covers the back
  too (a back rests like a source does, a little less), and a pick avoids putting a source behind itself.
- In groups (mixer_groups.txt), the same syntax as the other slots: lists, globs, !, and back=none for "no back":
      back=  backstyle=  backswap=  backpal=     (also backs=, backstyles=, backcolour=)
  Lines to paste:
      Saint before the weather: source=saints motion=none look=clean back=ttxweather backstyle=tv,depth
      Heels over the Causeway: source=heels look=clean,causeway back=landmarks backstyle=depth,giant backswap=drop
      Handbag in the Clarke window: source=bags motion=none back=clarkewin backstyle=window,depth backpal=same,dark
      Owl over teletext: source=owls look=crt,clean back=ttx* backstyle=depth,double
      Brooch and a slogan: source=tara motion=none back=board_* backstyle=depth,giant,tv
      Slogan peeks: source=* back=board_* backstyle=peek,double backswap=both mood=chaotic
      Ceefax wallpaper: back=ttx*,errortext backstyle=wallpaper backpal=faded,complement
      Harry Clarke's glass: source=clarkewin,clarkepan motion=none look=clean back=clarkefig,saints backstyle=depth,window backswap=drop
      Clarke figures before his windows: source=clarkefig motion=none look=clean,crt back=clarkewin,clarkepan backstyle=depth,giant backpal=same,dark
      The six o'clock news (mixer_parts/tvnews.py; an overlay only since 1 Dec): source=* posts=+tvnews
  A group with only back slots (the last one) puts a back under whatever the other groups in the set pick.
  G (save as group) writes the back slots only when a back is on; Return writes back=... into saved_mixes.txt, and
  python3 mixer.py --emit / --saved / --group-presets understand them.
- How it runs: the back is a source run a second time, in the comp shader, at the place the style gives it (no
  feedback), and only where the style shows it (inside the telly, in the other pane, in peek's tears). Its sheets share
  the comp shader's 16 textures with the folds, looks and posts, so the lab is now the runs of front sources x the
  banks of backs (up to 11 backs a bank, the boards in every bank): 35 lab presets. Changing to a back in another
  bank is one lab preset load, like a source in another run. bcx12-16 carry the back's choices; every q was taken, so
  backdrop.py packs them into q13 and q16 with the look and the palette (exact in 24 bits).
- What it costs (29 Nov, this Mac, the rig, front = tara, 60 fps cap): at the app's own 1400-wide render every back
  held the full rate, the same as the front alone (front 58.7 fps, worst frame 22 ms; with a back 58.1-59.1 fps, worst
  21.9-22.9 ms: Ceefax depth, saints depth, neon board, Ceefax telly, landmarks giant, Good Room window). As a stress
  test at full Retina size (3840 wide, the Mac throttled to a CPU limit of 20 within seconds) the front alone did 24-34
  fps and the same backs 15-19: a back adds about a third to a half to the frame's shader time there. So keep Render
  Width at 1400 (or lower it if a hot night drags). The back's source only runs where it shows (the telly, the other
  pane, peek's tears, and nowhere the front is too bright to see through); the heavy sources are left out. Uncapped
  fps could not be measured: the Mac throttles within seconds of it.
- Compiling: a lab preset whose back bank has not been used yet since the app started waits for the driver to
  compile its bigger comp shader: about 10 s to the first frame on this Mac (a lab preset of before: about 5 s; both
  with the texture preload). After that it is cached (0.1 s). There are 5 back banks, so before a gig turn on
  "Warm Up the Lab at Start": everything is compiled while the app starts (about a minute more at start) and no
  back change waits after that. Backs in the bank already loaded, and "none", never wait.
- Flashes (mactest flash measurement, 2 a second allowed): the brooch over a Ceefax page in all nine styles 0 (peek
  was 2 with a hole on each capped flash; it is now a thin ring running out, 0); the pairings (saint and Ceefax in the
  telly and the window, heels over the Causeway, handbags over the Good Room, the owl over teletext, every slogan
  board, the complementary colour) 0-1; the swaps on the drop (silhouette, window) 0; kells under double exposure 2,
  which kells already is on its own (mixer.py's flash notes). In the app, 2 minutes of lab with backs, swaps and
  lab preset loads: at most 2. The swap is a 1.6 s iris wipe, never a cut.

RANDOM ROWS (29 Nov)
Every row of the lab can be on or locked. A random pick (R, auto-cycle, a playlist's set entries, a chapter's picks,
the set's fill-ins around an encounter) changes the rows that are on and leaves a locked row as it is.
- The rows: SOURCE, MOTION, FOLDS, LOOK, PALETTE, POSTS, BACK, BACK STYLE, SWAP, BACK COLOUR. All on by default.
- Groups and sets still decide what each row may be; the rows only decide which rows change. A row that is on but that
  no group in the set names (or every row, with no groups on) is picked from all its parts. So with every row on and
  no groups, R changes the palette and the back too; lock PALETTE and BACK for R as it was before 29 Nov.
- BACK: none about randomBackNoneShare of the time (0.4, "Random Back None Share" in the settings tab, or the slider in
  the menu), whenever none is allowed (a group that names backs without none always gives one).
- Encounters still set who, where and how when they name them (a locked SOURCE can be a cast member for one pick);
  a locked row the encounter does not name stays, and a locked LOOK is not swapped for a readable one. After an
  encounter, the next plain pick puts the back as it was before it, as always.
- Locking every row: R says "every row is locked" and nothing changes.
- Keys: Y moves the highlight through the rows, Shift+Y flips the highlighted one; each says so in a toast
  ("RANDOM  BACK on", "RANDOM  SOURCE locked"). Both are in keys.txt (random_row_next, random_row_toggle); a keys.txt
  without them gets them added at its end (keys version 8). Y is projectM's shuffle key outside the lab.
- The panel: click a column's title to lock it or put it back on. A locked title is dim with [L] in front; the
  highlighted row's title is underlined. The compact HUD has a LOCKED line naming the locked rows, and [L] after each
  locked row's line.
- The Esc menu: Mixer > Random Rows, a box per row (ticked = on), All On, and the back's none share.
- Saved at once in the settings file: bogCouture.randomLocked = the locked rows (source motion folds look palette posts
  back backstyle backswap backpal; empty = all on). The log says "random rows: ..." and every pick's line ends with
  "locked: ..." while any row is.
- Tested on the rig (29 Nov, control file, own settings folder): with every row on and no groups, 40 R presses gave
  25 different backs and 16 with none (0.40); with SOURCE locked by the keys, 20 R presses kept the source, and with
  SOURCE and PALETTE locked from the settings file, 60 kept both and 25 had no back (0.42); auto-cycle (every 2 s, 13
  picks) kept the locked rows; a click on SOURCE's title flipped it; a keys.txt of version 7 got the two keys added.
  Flashes stayed at 2 a second or under, except where a pick put the teletext look with the pressure or Chladni
  motion (4-6 a second in mixtest.sh, whatever the palette or the rows): a pairing of parts, not of this.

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
  name it; a slot nobody names comes from all its parts (a locked row, RANDOM ROWS below, stays as it is). Never the
  same combination twice running. With the set on, Q/W, A/S,
  Z/X and E step only through what the set allows. No groups on: everything, as before.
- The tape post needs the tape fold: switching the post on switches the fold on too (in picks and by hand).
- In the panel: tick the box to put a group in the set; click its name to see its parts marked in teal; "< " marks the
  group the current combination came from. "+ new group" (or double click / right click a group to edit it): click
  parts to tick them (folds and posts: once = may be on, twice = always on), set a column's header to "out", "any"
  or "these", type a name, save. A new group is added to the file; an edited one has its line rewritten.
- G opens the look editor ticked with the current combination (30 Nov; before, it wrote the exact combination as a
  line at once, folds and posts as "+", always on: that is why ffbars, closedown, osd and tube seemed always on in
  the groups saved that way). Shift+G adds the part
  you changed last to the group you picked last.
- The app reads the file again when it changes, so you can edit it in a text editor while the app runs.
Named sets: "Source (for tinkering)/mixer_sets.txt", e.g.  Beasts at night: Beasts + Night tape  auto=8
A set's auto= time is used for auto-cycle while that set is on (auto=off turns auto-cycle off). V and B step through
the named sets; Shift+B saves the groups that are on as a new one ("Set 2"; double click it in the panel to rename).
One preset per group (up to 8 scenes drawn from it, changing like the Mix presets; seeded, so the same every time):
    python3 mixer.py --group-presets [names]        (into "Mixer groups" at the pack root, or BOG_OUT=<folder>)
Both files are read by mixer.py (python3 mixer.py --groups-json shows what it makes of them), and the app uses that.

LOOKS: THE LOOK EDITOR, THE BROWSER, RHYTHM AND THE WALK (30 Nov)
Benji: "not intuitive at all ... I just need a better interface for toggling on and off looks - saving those as
groups". A LOOK is a group: the same line in mixer_groups.txt, the same syntax. The app calls them looks.
THE LOOK EDITOR AND BROWSER (Shift+H, or LOOK EDITOR in the panel's strip, or Mixer > Looks; the mouse and the keys
both work). A window over the lower two thirds of the screen ("Editor Top", editorTop 0.30); the picture shows above
and through it.
  - Left: the BROWSER, every look with its picture (a thumbnail), its mood and its rhythm. The filter box keeps the
    looks whose name, line or parts have every word typed (gilt, heels). Click a look: it opens in the editor and the
    preview rolls through it. Double click (or Return in the browser): PLAY it (it becomes the set, alone). Under the
    list: PLAY, DUPLICATE, RENAME (named sets that name it follow), DELETE (it asks, in the window), MERGE (mark two
    or more with their boxes or Space, then MERGE and a name: one new look with the union of their parts and of their
    always; a row any of them leaves open stays open; the old ones stay), + NEW (from the screen). Then the look's
    NEIGHBOURS (the walk, below) with pin (near=) and x (near=!), and the NEVER list (below) with a button per pair.
  - Right: a column per row: SOURCE, MOTION, LOOK, PALETTE, FOLDS, POSTS, BACK, BACK STYLE (with SWAP and BACK COLOUR
    under it). Every part has a box: tick any number. Folds and posts ticked are "may be on" (yellow tick); a second,
    deliberate action makes one ALWAYS on (teal box with a plus, and the word ALWAYS): Shift-click, Option-click or a
    right click (two-finger click on the trackpad), or Shift+Space. Each column: all, none, invert. A row with nothing
    ticked is left open (any part, from the set); folds or posts with none ticked: none of them. The yellow dot is what
    is on screen now.
  - LIVE PREVIEW: while the editor is open the picture keeps rolling through combinations of the ticked parts at the
    look's rhythm (no rhythm: two rows every 2 bars), and a tick that rules out what is on screen changes it at once.
    PIN (P) holds the combination still, to tick around it.
  - The top line: the name, the mood tags (mood=), SAVE (Return: writes or rewrites the look's line), SAVE AS NEW
    (Shift+Return), UNDO (Z, the last 30 ticks), PIN, CANCEL (closes; what was on screen comes back), CLOSE (keeps what
    is on screen; asks first if something is unsaved). The rhythm row is under the columns (below), then near=.
  - Keys in the editor (keys.txt, ed_*): arrows move (Up / Down the part, Left / Right the column), Space ticks,
    Shift+Space ALWAYS, A / N / I all / none / invert, P pin, Z undo, Return save, Shift+Return save as new, Tab to the
    browser and back. In the browser: Up / Down the look (shown in the editor), Return play, Space mark, D duplicate,
    R rename, Backspace delete (Return says yes), M merge, F the filter box; Shift+N the name box. A question on
    screen: Return is yes, any other editor key no. Typing in a box: the keys are the box's.
  - Saving takes the look's THUMBNAIL from the picture (not the HUD): "Source (for tinkering)/look_thumbs/<name>.png"
    (256 pixels across). A look with none gets one about 4 s after it first plays.
  - BACKUPS: every write of mixer_groups.txt (and mixer_sets.txt, mixer_playlists.txt, mixer_never.txt), by the
    editor, G, Shift+G, Shift+B, LOVE, the playlist keys, copies the file first into "Source (for tinkering)/backups/"
    as <file>.<date_time_ms>; the last 50 of each are kept.
  - Untouched rows of an edited look keep their text as written (wildcards like gabba* stay); a row you changed is
    written out as its ticks (all ticked: *).
RHYTHM: how a look moves while it plays. On its line (mixer_looks.py reads it; python3 mixer.py --groups-json shows
it), or in the editor's rhythm row:
    rhythm=slowburn | pulse | punchy | hold | float   a preset; the fields after it change it:
    pace=none | beat | bar | 2bars | 4bars | 8bars | phrase     a step every so often, on the beat clock (2bars and
                                                 longer on the phrase grid: 8bars on bars 1 and 9, phrase on bar 1)
    size=1 | 2 | 3 | all                         rows changed at each step
    movers=folds,palette ...                     the rows it may change (source motion folds look palette posts back
                                                 backstyle backswap backpal; left out: all)
    accent=drop:all | drop:2 | drop:swap | drop:palette (any row), drop:swell, bar1:fold, last:stutter
                                                 on the drop: a new pick from the look (all), N rows, a new back
                                                 (swap) or one row; bar 1 of the phrase: a fold flips; the phrase's last
                                                 bar: a fold comes on at beat 3 and goes off on bar 1
    energy=off                                   not following the music's energy (on unless off)
  The presets:
    slowburn  pace=8bars size=1 accent=drop:palette          one row every 8 bars, the palette changes on the drop
    pulse     pace=bar size=1 movers=folds accent=drop:2     the source holds, a fold flips every bar, 2 rows on the drop
    punchy    pace=bar size=2 accent=drop:all                2 rows every bar, everything on the drop
    hold      pace=none accent=drop:all                      it changes only on the drop
    float     pace=4bars size=1 accent=drop:swell            (1 Dec, for the dreamy looks) a row every 4 bars, and
              nothing cuts: a soft haze rises over the bar's last beat, the change lands under it on the bar, and it
              clears over a second (the picture under it holds its last frame, so a new source fades in rather than
              appears). drop:swell (any rhythm may use it): the haze rises for 0.8 s and clears over 2.6 s with one
              row changing at its top - a swell of light instead of a hit. With float every drop accent goes through
              the haze (drop:all a new pick inside it). The haze reaches the lab as bcx1 = 1 + the haze (mixer.py
              LAB_VEIL); a specialised preset carries it too. The log: "rhythm: <look> float every 4bars x1: ...
              (under the veil)". walkRhythm may be float.
  e.g.  Heels pulse: source=heels,bags look=clean,crt folds=mirror,kaleido,twins rhythm=pulse
        Ceefax burn: source=ttx* palette=ceefax,teletext rhythm=slowburn accent=drop:palette,bar1:fold
  - A step changes rows within the look's pool: a pick row to another of its parts, folds and posts one part flipped
    (on while fewer are on than the intensity allows, else one off). Locked rows (RANDOM ROWS) stay; the night's
    memory weighs the choices (a whole combination already shown is all but never chosen); NEVER pairs are never made;
    never two changes within 1 s ("rhythmMinGap"; a drop that comes inside it waits for it), so a fold flipping on the beat stays under the flash cap.
  - ENERGY FOLLOWING (on: "Rhythm Follows the Energy" in Mixer > Looks, rhythmEnergy): for the 8 bars after a drop
    (the presets' drop, or the beat tracker's when it puts bar 1 on it, not a fill) and over the phrase's last bar, a step faster (8bars -> 4bars -> 2bars -> bar; never past one step a bar unless the look says pace=beat) and a row more; in a breakdown (and
    a sparse stretch) a step slower, holding past 8 bars. The log says each change ("rhythm: energy 0 -> 1").
  - Shift+] / Shift+[ (more / less) also push the look's pace and rows a step up or down (up to 2), until another look.
  - The hold key (\) holds the rhythm too; so does a breakdown's calm look (moodDrives).
  - WHICH WINS: while a look with a rhythm plays (the look the combination came from, or the only one on), the rhythm
    moves the picture and auto-cycle waits, a named set's auto= too. A look without a rhythm plays by auto-cycle exactly
    as before (and a set of several looks without rhythms too). A playlist entry still moves on by its own rule.
  - The log: "rhythm: T Pulse heels step every bar x1: + FOLD mirror (bar 5/16, beat 1, energy 0, push 0)".
SMART AUTO-CYCLE (10 Dec; on by default; SMART in the panel's strip, "smart" in the look editor's rhythm row, Mixer >
Looks > Smart Auto-Cycle, Smart on the phone's Control page; scoreDrives in the settings file). Benji: "it stays with
good combos for longer but skips off the bad ones quick or never selects them. Bad combos are usually too dark or
boring, where the look source / back is not pulling its weight." Off: none of it runs, and a look's rhythm and
auto-cycle are exactly as before.
  - THE SCORE: 20 times a second the app looks at a 64 x 36 average of the picture (before the HUD; the same at any
    window size; read back through a pixel buffer once the GPU is done with it, so no frame waits). light: how much
    of it is lit and how bright its brightest tenth is. life: how much it changes from one beat to the same place in
    the next and within a tenth of a second, its contrast, and how much of the screen has something in it. The score
    is the lower of the two, 0 to 1, smoothed over about 3 s: under 0.25 (scoreDud) is dark or boring, 0.65
    (scoreGood) and up is good. Breakdowns and silence are not scored (the lab dims on purpose there), nor the float
    haze, nor the first 1.5 s of a lab preset.
  - THE STAY, in bars since the source, look or back last changed: a dark or boring one goes on the next bar line
    once 2 bars old (stayMinBars), never more than twice in a row (the third stays 8 bars, then goes if it is still
    low); a poor one (to 0.45) stays 4 bars; a fine one 16 (a quarter of stayMaxBars); a good one 32; the best (0.8
    and up) 64 bars, about 90 s at 170 BPM. Inside its stay a drop or a paced step changes light rows only (palette,
    folds, posts, back colour, swap), so drop:all does not throw a good one away; a light step that costs more than
    0.2 of the score is undone on the next bar. After its stay it goes on the next drop as before, or on bar 1 when
    no drop came for 16 bars; never past stayMaxBars (the best goes on the first bar 1 after its 64 bars, drop or
    not). Auto-cycle (seconds, drops or bars) waits for the stay the same way, and a drop inside it changes one light
    row. The hold key, a breakdown's calm look, a playlist entry's own rule and the pinned look editor are as before:
    smart auto-cycle only acts where a rhythm or auto-cycle already moves the picture.
  - PACE WITH ACCENTS: with bar1:fold or last:stutter ticked, a pace of phrase (or any step that falls on bar 1) was
    lost to the accent on that bar. With smart on it comes too (after the accent, on the same bar); off, as before.
  - THE PICKS (scorePicks): each source, back, and pair (source + look, source + palette, look + palette, back +
    style, back + colour) keeps a running mean of the scores it was on screen for, in mixer_scores.txt in the
    settings folder (BOG_SCORES_FILE moves it; delete a line or the file to forget; mixer_scores_seed.txt next to
    mixer_groups.txt is read too if it is there). A pick's weight is multiplied by what its worst known part or pair
    says: 0.03 under scoreDud, else (mean / 0.5) squared between 0.2 and 2.5. A combination that scored good, or
    that he held, loved or brought back, may return after noRepeatMinutes instead of all but never.
  - HIS KEYS: R (or the phone's Random) within 20 s of an automatic change, and NEVER, count against what was on
    screen; hold, LOVE and PREVIOUS count for it (three sightings each).
  - The log: "smart: score 0.71 (light 0.74, life 0.71; dark 0%, boring 0%) on 45.2 s, 32 bars, scored 41.0 s; left:
    drop: all | <the combination> | look <name> | unix <from> to <to>" at every change of source, look or back;
    "smart: skip: too dark (score 0.12: light 0.12, life 0.55)"; "rhythm: <look> drop: held (0.71 good, stays 20 more
    bars), one light row: PALETTE ceefax ...". BOG_SCORE_LOG=1 (tests): scored and logged ("smart now: ...", once a
    second) even with the switch off, changing nothing. BOG_SEED=n (tests): the same random picks on every run.
TEARS AND CUTS (10 Dec; Mixer > Tears and Cuts, the phone's Control page; tearAmount in the settings file). Since
stage 6 the lab tears the picture and cuts its framing only on the drop's first beat and in the phrase's last bar; this
says how much: Off (0), A little (0.15), Some (0.35, the default), A lot (0.65), Full (1). mixer.py gets it as
BOG_TEAR_AMOUNT (its TEAR_AMOUNT) and lab.json says which amount the lab presets were made with, so a change makes them
again in the background (the menu and the phone say so while it runs; about a minute), and a start with another
amount makes them again too. The specialiser makes its presets with the same amount.
PREVIOUS (Shift+Backspace): the last 20 combinations on screen, one step back at a time; it holds the look (\ lets
go) so it can be loved. LOVE (Shift+Return): the parts on screen that the look playing does not have yet go into its
line (only rows it names: a row it leaves open takes anything already); with no look playing, into "Loved tonight"
(made the first time). The walk counts loves (favourites come back). NEVER (Shift+N): the source and look on screen
never together again: "Source (for tinkering)/mixer_never.txt", one pair a line (source=heels look=teletext; any two
rows), read again when it changes; the browser lists them with an x each, and has buttons for source + look, source +
back, motion + look, look + palette. KEY CARD (Shift+I): the dozen keys that matter live, big, then all of them.
THE WALK BETWEEN LOOKS (Shift+O; Mixer > Walk Between Looks; walk = true in the settings file to start with it on;
off by default). Benji: "turn it on, DJs play all night, it reliably plays visuals that look good and evolve slowly".
  - The looks are the stops. Two looks are NEIGHBOURS when they name the same parts: source, palette, look, back, each
    shared part counted by how rare it is among the looks, over the shorter list; near=A,B on a look's line adds a
    strong link, near=!C blocks one. The browser shows a look's neighbours ("near:"), with pin and x.
  - A look plays by its rhythm (a look without one: walkRhythm, slowburn). After its dwell (walkDwellMin to
    walkDwellMax minutes, 3-6; passing faster in builds and after drops, slower in breakdowns) the walk moves on, on
    bar 1 of the phrase (if it does not come within 17 bars, on a bar), to a neighbour, by closeness and freshness.
  - THE BRIDGE: the first pick in the new look keeps at least one thing of the one going out: its source, palette or
    back (where the new look allows it; else the palette, for the crossing). Then its rhythm takes over.
  - THROWBACKS: now and then (walkThrowbackShare 0.25) a look from earlier tonight comes back, once it has rested
    walkThrowbackMinutes (20), favourites first (loved, played long). It carries the back or the palette of what is on
    screen across, so it reads as a callback. Exact combinations still never repeat (the night's memory).
  - MOOD: with Mood Drives Chapters on, looks whose mood= fits the music come first (3x; a tagged look that does not
    fit 0.15x). A DJ changeover moves on at the next bar, with a longer jump (two steps away, or a throwback).
  - While it walks, named sets and chapters do not switch (chapters are only logged: "[the walk is on]"); encounters
    still come at their share on drops; a playlist that plays wins (the walk waits); \ holds it; locks and NEVER apply.
  - Keys: Shift+O on / off, Shift+P the next look now (on the next bar), Shift+U stay here 3 minutes more. HUD: the
    panel's top line and the compact HUD say "WALK <look> -> next: <look> in 2:10", with the last few looks under it.
  - The log, a line a move: "walk: neighbour (closeness 0.84): A -> B (bar 1/16, beat 1); bridge: kept the palette gilt;
    heels / none / clean / gilt; dwell 4:12; next: C (neighbour)", also "throwback (last on 21:40 ago, loved 2, played
    6:10)", "changeover: a longer jump", "start".
  - Settings (the settings file; the Esc menu has sliders): walk, walkRhythm, walkDwellMin, walkDwellMax,
    walkThrowbackMinutes, walkThrowbackShare.
TESTS (the control file also takes: play <look>, uidump (the editor's widgets' places into the log), type <text>,
click x y shift|right|double, walkdue): see LOOK TESTS at the end.

THE DREAMY SIDE (1 Dec; mixer_parts/dreamy.py). Benji asked for a second aesthetic, "more dreamy & upbeat", and
left the choice open. It is the same night from dusk to dawn, with the same places and cast:
  - SOURCES: goldnore (golden hour on the Nore: Grennan Castle against a low sun, the river in gold, dust and midges),
    glowmoor (the moor at night, cottongrass glowing mint and violet, glow-worms, a pine marten's eyes),
    cardleaves (the old court cards falling like leaves through dappled light) and dawnflock (first light over the
    venue's lane, a murmuration of starlings turning over the trees, the diamond still lit); chairsky (the floating
    garden chairs) was cut on 2 Dec with the rest of the garden furniture. One new sheet,
    bc_dream.png (cottongrass and cumulus photographs, "ARTWORK SOURCES.txt"); the rest reuses bc_town, bc_bmd
    and bc_courts.
  - LOOKS, the soft counterparts to crt and teletext: bloom (soft focus, warm halos), film haze (a faded print:
    lifted blacks, halation, a light leak, grain), sunbeams (light shafts and dust motes from a drifting sun) and
    pastel Ceefax (round candy cells that swell and shrink with the picture instead of snapping). Each takes the
    reaction layer's capped pop down to 8% and swells on the drop instead, so a soft bright picture stays well under
    the flash rule.
  - PALETTES: pastel, golden hour, dawn, Kodak fade, candy.  RHYTHM: float (above).
  - LOOKS in mixer_groups.txt under "# Dreamy (1 Dec)", all mood=bright, near= each other and a few dark looks (Owl
    cam, Ceefax after midnight, Postcards from Kilkenny, Puca and the starlings), so the walk drifts in and back out;
    the named set "Dreamy" (mood=bright) is them as a chapter. Encounters cross the two worlds (owls in golden hour,
    invaders over a pastel sky, saints in the morning light, the marten in the glowing moor...).
  - To try it: Tab (the lab), Shift+H and pick a dreamy look in the browser (Return plays it), or V / B to the set
    "Dreamy"; with the walk on (Shift+O) it wanders in through the near= links.

CAST AND ENCOUNTERS (29 Nov; "Source (for tinkering)/mixer_encounters.txt")
Benji: things feel flat, with little cross-referencing between the pictures; he wants "world and humour building",
automatic as far as possible. So the pictures become a CAST (the saints, the heels, the handbags, the lipstick, the
owls, the puca, the teapots, the Tara Brooch, the ogham, the gabba cube...) and the backs become PLACES (the Ceefax
pages, the landmarks and the postcard, the fields, the moon lake, the fireworks, the slogan boards...),
and an ENCOUNTER is somebody from the cast in front, in one of the places behind, put together a certain way. The
cast keeps turning up: a cast member seen in one place comes back 10-25 minutes later in another (a CALLBACK).
- The file, one encounter a line (the file's own header has all of this):
      Saint on the weather: who=saints where=ttxweather how=tv,depth mood=dark,sparse
      Heels on the Causeway: who=heels where=landmarks how=depth,giant look=causeway mood=driving,bright
      Couture on Ceefax: who=@couture where=@ceefax how=tv,depth,double weight=2
  who    the front: sources (python3 mixer.py --list), wildcards (owl*), or a cast tag (@couture). One is picked.
  where  the back: any back (sources, the slogan boards board_ttx ... board_chalk), or a place tag (@ceefax).
  how    back styles (depth window tv silhouette wallpaper double peek giant), and if wanted a swap (still
         drop phrase both; left out: still) and a back colour (same dark complement faded; left out: same), in any
         order: how=tv,depth,drop. Left out: any style.
  mood   the moods it suits (as in the groups). weight  how often it comes up against the others (1; 0 = never).
  Any group slot may follow and wins over the set for that encounter: motion= look= palette= folds= posts=.
  TAGS, a name for a list, on lines of their own:   cast @couture = heels, bags, lipstick, silage
                                                     place @ceefax = ttxweather, ttxnews, ttxtravel
  (cast / place in front is only for reading; a tag may hold tags and wildcards: @sacred has clarke*, so the Harry
  Clarke sources join it by themselves once they are in mixer_parts, if they are named clarke-something.)
  The starter list (29 Nov, about 30 lines) is marked as such in the file: for Benji to cut and rewrite. The names are
  the only words of an encounter that can reach the screen (the HUD and the toasts), so keep them plain; a name with
  "bog" in it is refused. python3 mixer.py --encounters shows how the file reads (who, where, how) and its problems;
  they also go into --groups-json (the app's log shows them).
- The app reads the file again whenever it is saved, like the groups and sets.
- THE DIRECTOR. With "Encounters" on (the default), about one pick in three ("Encounter Share", encounterShare 0.33) of
  R, auto-cycle, a playlist's set entry and a chapter (after its first pick, which keeps its bridge) is an encounter:
    - only encounters that suit the mood: the chapter's when Mood Drives Chapters is on, else the named set's (its own
      mood= or its groups'), else the moods of the groups that are on. No moods there, or none on the encounter: any.
    - the set fills what the encounter leaves out (motion, folds, posts...), the same way a group's pick does, with
      the intensity ramp but fewer folds and posts (0.6 of it), and the encounter's own slots win. The look is one of
      the set's readable ones (clean, CRT, night vision, hologram, teletext), else clean, unless the encounter names
      its own (look=causeway): on the rig the LED and knit looks turned most pairings to mush.
    - the night's memory: an encounter rests like a combination does (it comes back, spaced out; the exact
      combination never twice while there is anything else), a cast member rests 20 minutes after it was on screen
      ("A Cast Member Rests (min)", castRestMinutes; its callback excepted), the place rests a little. When everything
      that fits is resting, it is a plain pick instead. The front never goes behind itself.
    - it lands on the beat clock like any other pick (auto-cycle's bars, drops or seconds; a chapter's line).
  The next pick that is not an encounter puts the back back as it was before (none, for sets that never name one) and
  then rolls the back rows that are on (RANDOM ROWS), so a locked back comes back as you left it. Changing the back by
  hand keeps your back.
- CALLBACKS. A cast member's encounter books its callback 10-25 minutes on ("Callback After (min)" 10, "Callback At
  Most (min)" 25): at the first pick after that, it comes back in a place it has not been tonight (an encounter of
  its that suits the mood; else any of its encounters; else its own self dropped into a mood-suiting encounter, in a
  place new to it). A callback that finds nowhere new is dropped. The log says where it was:
      callback (due): Owl reads the news: Owl eyes / none / CRT  over Errortext news (tv)  ; last seen in The good
      room, Creatures on the telly, 14:02 ago [cast owls, place ttxnews, ...]
- HAND-OVERS. Now and then ("Hand-Over Share", handoverShare 0.2 of the encounters) the picture going out stays on,
  behind, as the encounter's place: one image flows into the next.
- Keys (in the lab): Shift+R an encounter now, Shift+T a callback now (the one waiting longest, else the last cast
  member seen in an encounter). Their toasts name the encounter ("ENCOUNTER  Saint on the weather", "CALLBACK  Owl
  reads the news   (Owl eyes again, now Errortext news)"); auto-cycle's encounters are only logged, like its picks.
  The HUD names the encounter on screen: the panel's top line ("ENCOUNTER Saint on the weather" where "from <group>"
  goes) and the compact HUD's second line. Shift+` (forget tonight's memory) forgets where the cast has been too.
- Esc menu: Mixer > Cast and Encounters: Encounters on/off and the share (this run; Save Settings in the settings
  window keeps them), Encounter Now, Callback Now, tonight's tally, and "Open mixer_encounters.txt". Settings ("Mixer
  Lab & HUD" tab): Encounters (encounters, on), Encounter Share (0.33), Hand-Over Share (0.2), A Cast Member Rests
  (min) (20), Callback After (min) (10), Callback At Most (min) (25). Encounters off: every pick exactly as before.
- In the log: "encounter (auto): <name>: <what> [cast ..., place ..., intensity, N fresh choices, mood ...]", and the
  same for callbacks, with where the cast member was last seen.
- BOG_ENCOUNTERS_FILE=<file> points the app and mixer.py at another file (the tests).
- Tested on the rig (29 Nov, three runs of about 3.5 min, picks driven through the control file, callbacks set to
  0.4-0.9 min so they happen in the run): 48 R presses each gave 12-15 encounters out of the 38-40 picks that were
  not callbacks (32-39%, share 0.33) plus 8-10 callbacks; every callback put its cast member in a place it had not
  been; no combination repeated; with the dark named set on (Behind glass) all 14 Shift+R encounters were dark or
  untagged ones; with Encounters off, 10 of 10 picks were plain. Flashes worst 2 a second in each run (the cap).
  Contact sheets of the encounters led to three fixes: ogham out of the cast (its rain buries every place), the
  herd and owlflight left out (muddy or black), and readable looks for encounters (above).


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
- Shift+C goes round: every few seconds, every drop, every 2 drops, every 4 drops, every 8 bars, every phrase (and
  turns auto-cycle on).
- The settings tab has "Auto-Cycle On Drops" (0 = seconds). A named set may say auto=drop or auto=2drops.

TEMPO, BEAT AND PHRASE (28 Nov)
The app hears the tempo itself, from the same audio input as projectM (frontend/BeatTracker.cpp: our own code, no
libraries). It keeps a beat clock - the tempo, where in the beat it is, the beat in the bar (4) and the bar in the
phrase (16) - and hands every preset the same values, so the count carries on across preset changes and the lab.
How it hears:
  - Onsets: the rise in a short spectrum (1024 samples, every 256: 172 a second) in three bands, lows, mids and highs.
  - Tempo: a comb over 10 s of their autocorrelation (the beat and 2, 3 and 4 beats on), folded into one octave
    (120-240 BPM, setting "Tempo: Lowest BPM"), leaning a little towards 177: a half-time 87 counts as 174, and the
    usual traps (4:3 or 3:2 of the tempo, in a riser or a dotted riff) lose. Another tempo takes over only after it has
    been clearly better for 3 s (8 s for 4:3 / 3:2 / 3:4 / 2:3; 2 s in the first 20 s of a tune), never in a breakdown.
  - Beat: where in the beat the onsets of the last 8 s pile up; the clock is steered towards it (a tenth of the
    difference every 0.1 s, faster if it stays out by more than a sixth of a beat for a second). It never runs back.
  - Breakdowns: with no beat heard (pads, a riser) the clock counts on at the tempo of the last steady 10 s.
  - Drops and the phrase: bar 1 of the phrase is put on the first bass hit after a breakdown (the bass at least 10 dB
    down for 3.5 bars or more, then back), and on music starting after a second or more of silence. The clock is put
    back exactly on that hit. Shorter gaps (a fill, the DJ's bass swap: 1.75-3.5 bars) count as drops in the log but
    leave the phrase alone. This is the tracker's own drop, separate from the presets' (q24), which the playlists count.
  - From cold it finds the beat in about 5 s of drums (6-10 s if the music starts in a breakdown).
The keys (above; in keys.txt as tempo_tap, tempo_auto, bar_one, beat_one, nudge_earlier, nudge_later, beat_back, beat_on,
tempo_halve, tempo_double, so they can be changed like the others; a keys.txt without them gets them added at its end):
  - J four times or more, on the beat: the tempo from the taps (a straight line through them), the beat on the last
    one, beat 1 of the bar on the first. The audio still steers the phase, but the tempo stays within 3% of the taps
    until Shift+J. U / O halve and double; Shift+J undoes those too.
  - K on the downbeat you hear: that beat is bar 1 of the phrase (the next drop may move it again). Shift+K: beat 1 of
    the bar, the bar number stays. Shift+- / Shift+= fix a count that is a beat out.
  - - and = move the beats 10 ms earlier / later on screen (setting "Beat Offset (ms)" is where they start from).
  - Each key gives a toast: what it did, the tempo, "bar 3/16" and four dots (the beat in the bar, lit; the first a
    little bigger on bar 1 of the phrase).
The readout: the panel's top line (tempo, bar of the phrase, the beat dots; dim while counting on), the compact HUD's
"tempo" line (hudLines; on by default for new settings files: add "tempo" to an old one in the settings window), the
Esc menu's Mixer > Tempo and Phrase (every key is there too).
Settings ("Mixer Lab & HUD" tab): Tempo: Lowest BPM (tempoLow, 120), Beat Offset (ms) (tempoOffsetMs, 0), Phrase
Accents in the Lab (phraseAccents, on), Auto-Cycle Every N Bars (autoBars, 0).
The log (~/Library/Logs/Bog Couture.log): "tempo: locked at 165.0 BPM", "tempo: lost the beat (counting on ...)",
"tempo: 157.8 -> 164.9 BPM", "drop 3, after 8.0 s (5.5 bars) without the bass", "phrase: bar 1 on the drop at 203.688 s,
beat 512 (... the count was +3 beats off)", "phrase starts (bar 1) at 48.707 s", "phrase accent: fired on bar 1".

What every preset gets (our libprojectM patch, projectm_bc_set_tempo; the same names in per-frame code and shaders):
    bt_bpm      the tempo (174 until the first beat is found)    bt_lock   0 = no tempo yet, 0.25 = counting on
    bt_phase    0..1 through the beat                                      through a breakdown, 0.5-1 = heard now
    bt_beat     1..4, the beat in the bar                         bt_bar    1..16, the bar in the phrase
    bt_barpos   0..4, beats into the bar                          bt_phrasepos  0..16, bars into the phrase
    bt_beats    beats since the app started                       bt_bars   bars since bar 1 of the phrase
    bt_beatpulse, bt_barpulse, bt_phrasepulse   1 on the one frame a beat, a bar, a phrase starts
In the shaders they are #defines of three new uniforms (_bct, _bcu, _bcv: PresetShaderHeaderGlsl330.inc), like q1-q32,
so no preset may use these names for its own variables (render.py's lint knows them). Other projectM builds do not have
them: a preset that reads one only works in this app.
In the Mixer Lab (mixer.py LAB_FRAME / TEMPO_FRAME, and THE BEAT CLOCK in its contract):
  - Bar 1 of every phrase hits harder: the capped flash fires on it with half a drop's surge (q23), or joins a kick's
    flash that lands within 0.08 s of it. To keep the channel free for it, kicks and snares do not take the capped
    flash in the 0.55 s before bar 1 (they still punch). So it never adds a flash: on the rig (kells / trails / clean,
    the test track's drop section, 55 s) 88 swings with the accents and 96 without, worst 2 a second both (the limit).
    The log says "phrase accent: fired on bar 1" (or "joined the kick's flash").
  - The last bar of the phrase builds: q25 (rush: what shakes and tears) rises over its beats 2-4.
  - Only while the beat is heard (bt_lock above 0.4), and only with "Phrase Accents in the Lab" on (bcx11).
  - A new fold, "bar flip" (mixer_parts/tempo.py): the picture mirrored on every other bar and on every beat of the
    phrase's last bar, the right way round on bar 1. A mirror changes no brightness.
  - Helpers for parts: mx_beat() (the beat count, stepping on over the first quarter of each beat; the kick count
    with no tempo), mx_bar() (0..1 through the bar), mx_phrase() (0..1 through the phrase).
How the pack's 95 presets could use it (not done: they are not rebuilt): their per-frame code could add bt_ terms, e.g.
move their phrase engine (fx_frame's "newph", every 8 s on a capped flash) onto bt_phrasepulse or bt_barpulse, step
their scenes (build_presets6.modes) on bar 1 instead of every N flashes, and take the TEMPO_FRAME accent; FRAME's
isstrobe already has the (1 - btres) hold, which is 0 in every preset that does not set it.

Auto-cycle and playlists on the beat clock:
  - A named set: auto=8bars, auto=4bars, auto=bar, auto=phrase (= 16 bars), auto=2phrases (32). For example
        Ceefax night: Ceefax + Closedown globes  auto=phrase
    N bars pick on the phrase grid, counted from bar 1 of the phrase (which the drops and K set): 16 on bar 1 of every
    phrase, 8 on bars 1 and 9, 4 on bars 1, 5, 9 and 13, 32 on bar 1 of every other phrase. Shift+C goes round to
    them too; the settings tab's "Auto-Cycle Every N Bars" is the same for no named set.
  - A playlist entry (or the playlist's own rule, on its name line): "8 bars", "1 bar", "4 phrases", "1 phrase",
    "on the phrase" (= 1 phrase), with "or" like the others ("1 drop or 4 phrases"). They move on on the phrase grid
    too: "N phrases" at the N-th bar 1 after the entry started (an entry that started on bar 1 plays N whole phrases;
    one started by hand mid-phrase moves on at its N-th bar 1), "8 bars" at bar 1 or 9, a number that does not divide
    16 (3 bars) at any bar. A time can wait for bar 1: "2 min on the phrase" moves on at the first bar 1 after 2 min.
    An entry's auto= takes the same values as a set's (auto=4bars). Shift+M goes round 8 bars, 1, 2 and 4 phrases too.
        Night show:  2 phrases
            Ceefax night                  4 phrases
            Night tape + Dark anything    3 min on the phrase    auto=8bars
            84 Rewind                     1 drop or 4 phrases
  - mixer.py reads them (python3 mixer.py --groups-json / --playlists-json: auto_bars, and rule bars / phrase).
  - With no tempo found yet the clock still runs (at 174), so bar rules still move on.
  - A source in another lab preset takes a preset load (0.1 s if used before), so that change lands that much after bar 1.

Tests (28 Nov; app/tempo_test/run.sh, the tracker's own code offline, fed in 735-sample blocks like the app):
  - Synthetic tunes with known beats (drum and bass, half-time, gabba; 160, 165, 172, 174, 174.5, 185, 200 BPM; each
    starting mid-phrase, with two 16-bar breakdowns): tempo within 0.5 BPM every second from 5 s on; beats within
    0.3-1.5 ms (median); after the first drop every beat's beat-in-bar and bar-in-phrase right (2,901 of 2,901).
  - Real audio, against an offline reference (each 30 s of the whole recording at once, its own onsets, the tempo
    whose bars repeat best), where the reference is clear:
        DJ Taktix - The Way (the rig's track, 165 BPM)   within 1 BPM 100%, within 0.5 BPM 91%
        Benji_Set.aiff (2 h 16 min, 150-168 BPM)          within 1 BPM 93%, within 2% 95%, no half / double / 3:2
        culture-nite (1 h 39 min, about 167 BPM)          within 1 BPM 94%, within 2% 96%, no half / double / 3:2
    The misses are mostly long blends and filtered sections where it counts on at the old tempo while the DJ moves it.
    The counted beats sit on the onsets: averaged around every counted beat, the onsets peak 10 ms before it (the
    reference's own 10 ms frames), 2.6-2.9 times their mean.
  - The phrase on real sets: it re-anchors at every real breakdown's drop (68 in the 2 h set, 49 in the other), but
    two drops in a row rarely agree on where bar 1 is (a fifth to two fifths of them on a bar boundary): the tunes
    are mixed at other offsets, and a blend can slip the count by a beat. Inside one tune it holds. So K (bar 1 now)
    is the key to keep handy; the next real drop moves it again.
  - In the app on the rig: the tempo found in 6-8 s of the test track, auto=phrase picks landing on "bar 1/16, beat 1"
    (the log line "auto: ... (bar 1/16, beat 1)"), every tempo key doing what it says, flash counts as above.

MOOD AND CHAPTERS (28 Nov)
For open decks: a night of DJs, an hour each, mostly 160-200 BPM. The app hears what the music is like, the visuals
follow it in chapters, and nothing comes round twice. frontend/MoodDetector.cpp (our own code, no libraries) hears the
same audio as projectM and the beat tracker.
THE NIGHT'S MEMORY (on by default: "No Repeats Tonight", noRepeat, and "A Source Rests (min)", noRepeatMinutes 20)
  - Every random pick remembers the night: R, auto-cycle, a playlist's set entry, a chapter's first pick, a pack-preset
    entry given as a pattern (8?*), a chapter's set. It draws up to 16 different combinations by the set rule (as
    before), then picks one of them by freshness: a source shown in the last 20 minutes counts for 0.03 just after it
    left the screen, rising to 1 at 20 minutes (squared, so it stays low for most of that time); a group the same at
    half the time (and half the effect); a whole combination already shown tonight 0.002 (so never, while there is
    anything else). Favourites come back, spaced out. A set with one source still plays it (there is nothing else).
  - What is on screen stays "just seen" while it stays. Starting the app forgets; so does Shift+`.
  - The log says how many fresh choices each pick had: "auto: ... [intensity 0.61, 9 fresh choices]".
THE INTENSITY RAMP (on by default: "Intensity Ramp", intensityRamp, and "Ramp Time (min)", rampMinutes 4)
  - A chapter starts lighter and fills in: each optional fold and post (not the + ones a group always wants) is that
    much less likely, and at most so many are on: 0.35 (the start: at most one of each), rising to 1 after 4 min (at
    most two of each; the chance as it was before). Shift+] and Shift+[ move it 0.25 up or down from the ramp (up to
    1.5: at most four of each, half as likely again), and switch one fold or post on or off at once, from what the set
    allows (Shift+[ never takes off a + one).
  - A chapter starts whenever the set changes: V / B, Shift+1..9, [ ], Shift+0, a playlist's set entry, a mood chapter.
  - Flashes: folds and posts never take the flash past its cap (FRAME's capped flash is shared). Measured on the rig
    (below), the fullest look Shift+] can make stays within 2 a second.
THE MOOD (always on; its read shows in the HUD and the mood log)
  - Every 11.6 ms a short spectrum (2048 samples): five band levels (30-150 Hz, 150-500, 500-2.5k, 2.5-8k, 8-16k),
    kicks (40-130 Hz), snares (0.8-4 kHz) and hats (7-16 kHz) as jumps in their band's level (6, 9 and 6 dB), how
    noise-like 3-12 kHz is (spectral flatness). Once a second those go into a window (40 s, "Mood Window (s)").
  - Levels are against the night: the window's level against the loudest tenth of the last ten minutes. The other
    values are also judged against the last twenty minutes of windows (their median, and the spread of the middle two
    thirds), so a night that is all bass still has its darker and brighter stretches. With the beat tracker's tempo:
    how much of the window it held the beat, how far its tempo wandered, how badly the kicks and snares sit on a
    sixteenth-note grid.
  - Five moods, each scored 0..1, the highest wins (another has to lead for 8 s to take over the read):
        dark      bass heavier than the night's usual, more kicks (and a strong low end anyway)
        bright    the top end up: hats, noise, distortion
        sparse    quiet against the night, or few hits: a breakdown, an intro, an ambient stretch
        chaotic   hits off the grid, more snares than usual, or the tempo will not hold (breakcore, a messy blend)
        driving   loud and steady, the beat held, leaning no way in particular (what full music is by default)
  - Breakdowns, over the last 4 s: the bass 10 dB under the night's, hardly any kicks; over when it is back within 6.
  - DJ changeovers: (1) a gap: 1.5 s or more of near silence (under -55 dB), then music; (2) a tempo jump that holds:
    the last 20 s against the two minutes before the last 30 s, both steady, more than 3.5% apart and not a half,
    double or 3:2 (a DJ riding the pitch bit by bit is not one); (3) the sound changing and holding: the last 90 s
    against the 4 minutes before, in the bands' shares, the level and the noise, far apart for 40 s. After one, three
    minutes before another can be heard.
CHAPTERS ("Mood Drives Chapters", moodDrives: OFF by default, see LOG ONLY FIRST)
  - A chapter is a named set (or a group) tagged with a mood. When the music's mood changes, the next chapter comes
    from the sets tagged with the new mood (else the groups tagged with it, else any named set), by freshness (a set
    played in the last 20 minutes counts for less), never the one playing if there is another.
  - The brakes: a new mood must hold 40 s ("A New Mood Holds (s)"; a few seconds of something else in between do not
    start the count again; sparse needs 90 s); a chapter stays at least 4.5 min ("Shortest Chapter (min)"), unless a
    changeover is heard, which starts a new one at once; after 10 min ("Longest Chapter (min)", 0 = never) a new
    chapter of the same mood.
  - Where it lands, on the beat clock: on bar 1 of the phrase when the grid has been agreeing with the drops (half or
    more of the last six drops came where the count already had bar 1); else on a 4-bar line (bars 1, 5, 9, 13) when
    they at least landed on bar lines, or before there are two drops to judge; else on the next bar. Counting on
    through a breakdown: the next beat; no tempo yet: at once. A changeover lands on the next bar, the next-chapter key
    too. If the wanted line does not come in its own length (16.5 bars for bar 1, 4.5 for a 4-bar line, 1.5 for a
    bar), the next finer one will do. Real mixes rarely agree with the grid (a fifth to two fifths of drops, TEMPO
    above), so most switches land on a 4-bar line or a bar; the log says which: "landed on bar 9/16, beat 1 (4 bars,
    after 1.4 s)".
  - A breakdown inside a chapter is a calm stretch, not a new chapter: the optional folds and posts go off and
    auto-cycle waits; on the drop, a new pick from the chapter.
  - The first pick of a new chapter keeps one thing of the look going out: its source if the new set allows it, else
    its palette (a bridge).
  - Turning it on (the Esc menu, the settings window, or moodDrives = true in the settings file at launch) plays a
    chapter for the mood straight away, on the next bar as Shift+\ does, with a toast: "CHAPTER dark: Oxblood". At
    launch that is as soon as the mood is heard (one window, 40 s of music). The shortest-chapter time counts from
    that chapter: time spent log only never counts (28 Nov: Benji turned it on 23 s after a log-only first chapter,
    and the 4.5 min from that one kept the owls on screen for good).
  - The playlist wins: while it plays, chapters are only logged. Turning chapters on while one plays says so ("MOOD
    a playlist is playing, it wins (/ to stop it)"); when it stops (/, or its end), a chapter for the mood comes on the
    next bar ("PLAYLIST off (the mood's chapter comes next)"), so a stopped playlist leaves nothing on screen that
    blocks chapters. With chapters off, stopping a playlist leaves what is on screen, as before.
  - The hold key (\): a chapter that comes while the look is held plays when it is let go.
  - Not in the lab (a pack preset on screen): logged only; the chapter comes when you go back into the lab (Tab).
  - The HUD's mood line names the chapter on screen and how long it has played: "mood dark · Oxblood 1:20" (with the
    read's own mood first when it is another: "mood chaotic 72% · driving: Catwalk at Closing 0:13"). Before one is on
    screen it says why: "(log only)", "(the playlist wins)", "(chapters in the lab)".
THE TAG: mood= on a group (mixer_groups.txt) or a named set (mixer_sets.txt), anywhere on its line, the moods it suits
with commas between them (also heavy = dark, harsh = bright, breakdown or calm = sparse, breakcore = chaotic,
steady = driving):
    Ogham CRT: source=ogham,gabbacube motion=none look=crt palette=teletext,original mood=dark,driving
    Ceefax night: Ceefax + Closedown globes  auto=8  mood=sparse
A set without its own mood= has its groups' moods. python3 mixer.py --groups-json shows them ("moods"); a word that is
not a mood is reported like the other problems. With no tags anywhere, a chapter is any named set, by freshness.
LOG ONLY FIRST
"Mood Drives Chapters" is off by default. Then nothing changes on screen: the read shows in the HUD (the panel's top
line, dim, before the tempo; in the compact HUD a MOOD line under TEMPO, or "mood" in hudLines), ` shows it as a
toast, and everything goes into the mood log, to compare with your ears after a night:
    ~/Library/Logs/Bog Couture mood.log     (next to the app's log; with BOG_SETTINGS_DIR, in that folder)
One "session" line each start (the settings), a "read" line every 10 s (the mood and its confidence, every score, the
level, bass and top, kicks / snares / hats a second, noise, tempo and how much of the window it held, irregularity,
the chapter), and a line for each changeover, breakdown, calm stretch and chapter (with "[log only]" when it only
would have switched, and where it would have landed). Kept across starts; past 5 MB the old one becomes .1.
The Esc menu's Mixer > Mood and Chapters has the read, every key, and "Mood Drives Chapters". Its right-hand side
says whether what it shows is saved ("on (saved)", "off (saved)") or for this run only ("this run only"); "Save as
Default: On at Launch" (or Off) under it writes that one line, bogCouture.moodDrives, into the settings file
(~/Library/Application Support/Bog Couture/Bog Couture.properties) and leaves the rest of the file as it is. The
settings window's own Save Settings keeps it too. The default stays off.
Settings ("Mixer Lab & HUD" tab): Mood Drives Chapters (moodDrives, off), Mood Window (s) (moodWindow, 40), A New Mood
Holds (s) (moodHoldSeconds, 40), Shortest Chapter (min) (chapterMinMinutes, 4.5), Longest Chapter (min)
(chapterMaxMinutes, 10), No Repeats Tonight (noRepeat, on), A Source Rests (min) (noRepeatMinutes, 20), Intensity
Ramp (intensityRamp, on), Ramp Time (min) (rampMinutes, 4).
TESTS: see MOOD TESTS below.

OUR PATCH TO LIBPROJECTM (patches/libprojectm-bcx.patch)
  - bcx1..bcx16: sixteen values the app sets from outside (projectm_bc_set_external), which preset per-frame code
    can read. The Mixer Lab uses them to switch parts instantly and to fire the drop (bcx9 and bcx10 carry folds and
    posts 25-48; bcx11 is 1 while "Phrase Accents in the Lab" is on).
  - projectm_bc_preload_textures: loads every texture at start (about 2 s of black; about 580 MB of graphics
    memory), so changing preset never stops to decode a picture file.
  - projectm_bc_set_output_fbo(handle, framebuffer): where projectM draws the finished frame (0, the window, unless
    set). The render size above uses it.
  - projectm_bc_set_tempo(index, value): the beat clock, bt_bpm .. bt_phrasepulse (TEMPO, BEAT AND PHRASE above), per-frame
    variables and shader defines (uniforms _bct, _bcu, _bcv) in every preset.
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

MOOD TESTS (28 Nov; app/mood_test/run.sh <audio file> [options]: the detector and the director offline, with the beat
tracker, fed 735 samples at a time like the app; --quiet for the chapters and the summary, --features for a CSV)
  - Benji_Set.aiff (2 h 16 min) and culture-nite (1 h 39 min) are largely the same night: culture-nite starts about
    17.5 min into Benji_Set, and the reads there line up minute for minute (the detector gives the same answer for the
    same music). The test track (DJ Taktix, 4.5 min) is one tune.
  - The read, a letter a minute (d dark, b bright, s sparse, c chaotic, v driving), Benji_Set:
        0  bvvvcddcccccssvcscsvvvvvvbvvdddbbbddddsbvbdvvsssvdvvvdvvsccd
       60  dddvvvvvvvvbdvvbvbbvvvssvssvvbvvvsdddvvcdbcccbddbvbvvsssddsd
      120  ddvvvvvvvbvvbsbs
    Reads over the set: driving 40%, dark 21%, sparse 14%, bright 13%, chaotic 13%.
  - The brakes: the read itself changes about 52 times an hour (after its 8 s steadying); chapters 11.5 an hour on
    Benji_Set (26 changes; length 1:07 to 8:23, median 5:08) and 10.9 on culture-nite (18; 3:05 to 7:34, median 5:09).
    With no brakes (a mood holding 5 s, no shortest or longest chapter) the same music makes 54 chapters an hour,
    median 46 s. Chapter time: driving 32%, dark 21%, chaotic 19%, bright 17%, sparse 11%.
  - Changeovers heard in Benji_Set: tempo jumps 159.8 -> 152.3 (6:45), 150.7 -> 156.0 (21:24), 157.1 -> 169.1
    (29:02), 164.8 -> 158.5 (41:32), 166.2 -> 149.9 (1:58:37); in culture-nite the same ones 17.5 min earlier, and the
    sound changing at 1:16:41 (2.0). No gaps (the recordings are mixed through). Whether these were DJs changing is for
    Benji's ears; the tempo plot of the set (160, 150, 157, 165-167, then 140) has those steps.
  - Landings: Benji_Set 3 on bar 1 of the phrase, 8 on a 4-bar line, 14 on a bar, 2 on a beat (the grid rarely agrees
    with the drops in these mixes, so most degrade to a 4-bar line or a bar); culture-nite 2 / 7 / 6 / 3, 1 at once
    (before the first tempo).
  - The test track: driving 60%, bright 23%, chaotic 13%, one chapter (it is shorter than a chapter).
  - Onsets on the test track (165 BPM): about 2.3 kicks, 4.3 snares, 7 hats a second.
On the rig (the app, the test track through BlackHole, BOG_CONTROL, groups and sets copied with mood= tags):
  - "Mood Drives Chapters" on, with 15 s / 1 min / 1.5 min brakes: the first read (dark) came while the look was held,
    and played as the hold was let go ("set Dark tape", the first pick kept the palette); the next-chapter key landed
    on the next bar ("set Behind glass", kept the source); "driving held 15 s" landed on bar 1 of the phrase ("set
    Machine room", kept the palette); "bright held 44 s" on a 4-bar line. The ramp went 0.35 -> 1.00 over its minute
    (each auto pick logs its intensity). Flashes over the 198 s: worst 1 a second.
  - Shift+] four times: + twin wormholes, + combination lock, + night grade, + HUD (intensity 0.61, 0.86, 1.11, 1.11);
    Shift+[ twice took one off each. \ tap / tap, and held down 1.5 s then let go, did what they say; Shift+` cleared
    the memory; ` showed the read. Flashes: worst 0.
  - The fullest looks Shift+] can make (mixtest.sh, four folds and four posts): heels / clean / teletext with tape,
    rewind, ribbons, block shift + tape, closedown, glitch, OSD: worst 0 a second (the same without them: 1); ogham /
    CRT with turbine, lock, tape, marquee + glitch, news strap, night, tube: 0; gabba / tunnel / Causeway with marquee,
    turbine, rewind, shockwave + glitch, FF bars, HUD, camcorder: 1. Limit 2.
  - The panel's top line shows the mood before the tempo (only the mood's name when the line is short of room); the
    compact HUD's MOOD line sits under TEMPO.
  - Turning it on (28 Nov, after Benji's 14:33 test). Benji's case: the lab, the Warm-up playlist on then off (Beasts
    at night stayed), the first chapter logged "[log only]" at 0:42 of music, moodDrives on 19 s later: "CHAPTER
    driving: mood drives chapters came on" at once (no beat yet, so at once rather than on a bar), "set Catwalk at
    Closing", toast "CHAPTER driving: Catwalk at Closing"; the compact HUD read "MOOD chaotic 72% · driving: Catwalk
    at Closing 0:13". Then the playlist on, chapters off and on again: toast "MOOD a playlist is playing, it wins (/ to
    stop it)", nothing changed; / stopped it and "set Bag Storm" (chaotic) came 1.2 s later on bar 1 of the phrase.
    Flashes over the 96 s: worst 2 a second (the limit).
  - moodDrives = true in the settings file at launch (its own settings folder; moodWindow 20 to be quick): the lab came
    up, and the first chapter ("set Fireworks on the Nore", bright) landed on a bar 0.9 s after the mood was first
    heard, 20 s into the music, with its toast. Save as Default (BOG_CONTROL savemood) rewrote only that line of the
    file. Flashes: worst 0.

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

THE COST BUDGET (2 Dec; Benji: "some of the combinations are extremely heavy and kill the performance")
Every part has a weight: roughly the ms a frame it adds at 1400x875 on the 2019 MacBook Pro ("Source (for
tinkering)/mixer_costs.py", from mactest/perf.sh; PERF.txt, 2 DECEMBER, has the measurements). mixer.py puts them in
lab.json with the budget (BUDGET, 9.0), and the app adds a combination's parts up (a look such as offair, homevideo or
hologram makes every fold dearer: LOOK_FOLD_MULT). The budget is what the Mac can carry at about 60 frames a second
on top of the lab's own cost.
  - Random picks (R), auto-cycle, playlists and chapters: a combination over the budget is slimmed first - its optional
    posts go (heaviest first), then the back (where the look allows none), then its optional folds. The source, motion,
    look and palette, and whatever the look always wants (+), stay. If it is still over, it is only picked when the look
    has nothing lighter. The log's pick lines end "cost x/9.0 ms".
  - Encounters: the same, but the back stays (it is the point); an encounter still over is passed over.
  - Rhythm steps never make a combination heavier past the budget; the bar-16 stutter fold is skipped if it would.
  - The walk: its bridge picks prefer combinations that fit, and a carried part that would go over is not carried.
  - A look played by hand (the browser, Return, double click) plays as asked; if nothing in it fits, a HEAVY toast says
    so ("8.2 ms over a 9.0 ms budget, it may stutter"). The editor's live preview is never slimmed.
  - bogCouture.costBudget (settings file): -1 = the budget in mixer_costs.py, 0 = no budget, or a number of ms (about 5
    for a weaker machine such as an Iris Xe box).
  - python3 mixer.py --costs lists every look: how many of its picks fit, and its heaviest combination.
  - mixer.py --group-presets keeps the group presets under the budget the same way.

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
(points, inside the window), "set moodDrives true" (a setting for this run), "savemood true" (the menu's Save as
Default: writes bogCouture.moodDrives into the settings file, so only with BOG_SETTINGS_DIR). The app does them as if
pressed or clicked. Nothing reads the file without BOG_CONTROL.
SDL_MAC_BACKGROUND_APP=1 starts it without taking the keyboard focus. BOG_GROUPS_FILE, BOG_SETS_FILE and
BOG_PLAYLISTS_FILE point the app (and the mixer.py it runs) at test copies of those files.

LOOK TESTS (30 Nov night; the rig, the control file, copies of Benji's files in a test folder: BOG_GROUPS_FILE and the
others pointing at them, BOG_SETTINGS_DIR its own, his keys.txt copied in. His own files were never opened for
writing.) Test looks were put in front of the copy of his groups (T Pulse heels, T Punchy owls, T Slowburn, T Hold,
T Stutter, W Heels gilt ... with rhythm= and mood=).
  - The editor: Shift+H opened on the look playing; ticks by click, ALWAYS by Shift-click and by right click, the arrows
    and Space, Z undo, the palette's "all", punchy, the dark tag; Return rewrote line 1 of the copy, and mixer.py
    --groups-json read it back as ticked (sources lipstick, bags, heels; folds +tvwall; posts +osd; mood dark; rhythm
    punchy). G opened on the screen and saved a new look with nothing forced on (folds=fourway,tvwall,barflip). A
    backup was made before every write (backups/mixer_groups.txt.<date_time_ms>), the thumbnail on every save and 4 s
    after a look first played (look_thumbs/, 256 x 160). Duplicate, rename (the named sets follow), delete (asked in
    the window, Return = yes), NEVER (mixer_never.txt got "source=heels look=hexmarquee"), LOVE (+ tape into T Hold),
    PREVIOUS (three steps back, held), the key card: all as the log and the files show.
  - Rhythm, one app run a look, 75 s of the test track each, the log's "rhythm:" lines: pulse changed only folds, one a
    bar, every step on beat 1 (43 of 44; the other was the drop's 2 rows); punchy 2 rows a bar (3 after a drop), all 38
    on beat 1; slowburn every 8 bars on bars 1 and 9, the palette on the drop; hold only on the drop ("drop: all").
    Energy: "rhythm: energy 0 -> 1" after each drop and on the phrase's last bar, the rows going from 1 to 2 (pulse)
    and 2 to 3 (punchy), and back to 0.
  - Flashes (mactest flashcount.py, from 8 s after the first frame): first round, with the 0.55 s gap and the energy
    taking pulse to every other beat, T Pulse heels measured 3 a second; after the fix (1 s gap, never past a step a
    bar, real drops only): T Pulse heels 1, T Pulse saints 2, T Punchy heels 0, T Punchy owls 0, T Slowburn 0, T Stutter
    1; first round also T Pulse owls 0, T Punchy saints 1, T Hold 0.
  - The walk (dwell 0.3-0.4 min, throwbacks after 1 min at 0.5, his groups plus the test looks): every move on bar
    1/16, beat 1 (the next-look key: the next bar); every bridge kept or carried something ("kept the source Heel
    storm", "kept the palette gold & black", "carried the back Herd at you", once "carried the palette ... outside the
    look"); throwbacks came back 1:05-1:33 after a look was last on, each carrying the back or the palette; with Mood
    Drives Chapters on, the chapter was only logged ("[the walk is on]"), no look tagged with another mood was chosen
    while the music read driving, and the next pick after it read dark was a dark one. Flashes 0 and 1 a second.

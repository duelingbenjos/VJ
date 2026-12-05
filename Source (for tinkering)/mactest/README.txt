Mac test tools: check presets in the real app on this Mac, since projectM hides shader failures and the Linux
harness (render.py) cannot run here. They run our own app (Bog Couture Xmas.app in this fork, Source (for tinkering)/app) on one
preset at a time, play the test track into BlackHole, take pictures of what it draws and measure flashes.
Needs BlackHole 2ch, ffmpeg and Xcode's command-line tools.

  ./setup.sh [track]     once, and again after every rebuild of the app (app/build_app.sh). Copies
                         ~/Applications/Bog Couture Xmas.app into ~/Library/Caches/BogCoutureTestXmas, builds the libraries
                         the tools inject, converts a test track (default: the .mp3 in the pack's root folder).
  ./check.sh "36 "       do the shaders of preset 36 translate and compile? Also saves a sheet of four moments across a
                         breakdown and drop. No filter = every preset (about 15 s each).
  ./flash.sh "36 "       full-screen flashes per second, measured from every rendered frame. Limit: 2.
  ./modes.sh out.jpg "Teapots:4"
                         one frame of each of a multi-scene preset's scenes (here four), tiled into one picture.
  ./modeflash.sh "Teapots:4"
                         flash.sh for each scene separately. A preset starts in a random scene, so plain flash.sh only
                         measures the scenes that come up. No arguments = every scene of every Vol. 7 preset.
  ./stage.sh build_presets6.py Teapots
                         try a new or changed preset without touching the pack: builds it into a staging folder, lints
                         it, then runs check.sh and flash.sh on it.
  ./compilecheck.sh build_presets7a.py
                         the only check that works with no display (lid closed and monitor off): lint, then do both
                         shaders translate and compile. No pictures, no flash counts.
  ./mixtest.sh source=puca motion=tunnel geoms=kaleido look=hexled posts=tape palette=amber [out.jpg]
                         one combination of mixer parts (as mixer.py --emit makes it) in one go: lint, shaders, a sheet
                         of four moments, flashes. The way to try a new part; no test builder of your own needed.
  ./scope.sh 54 out.png  timeline of the beat engine's signals over 16 s of the track.
  ./perf.sh list.txt [out.tsv]
                         what each combination costs a frame: one launch, uncapped, 1400x875, every test between plays
                         of a cheap reference (the list's first line), two or three passes. Lines: <label> TAB <combo>
                         (as mixer.py --emit takes it) or <label> TAB @<file.milk>. See app/PERF.txt for the method.
  ./rig.sh status        who has the rig, who is waiting.

Another builder for modes.sh and modeflash.sh: BOG_BUILDER=build_presets7a.py in front. The mixer's grid and test
presets work the same way: BOG_BUILDER=mixer.py ./modes.sh grid.jpg "Mix Grid - puca 1:6" ("Mix Grid - <source> 2:3",
"Mix Test - <source>:9"; modeflash.sh needs the names too). stage.sh takes the builder as its first argument.

ONE RIG, MANY CALLERS
Every tool queues for the rig: a numbered ticket each, first come first served. Sessions can call tools at once; they
run one at a time in the order they asked. A tool started by a tool (stage.sh runs check.sh)
inherits the rig. A session that dies or is killed frees the rig at once.
Several steps with nobody in between:
  ./rig.sh run <command>        e.g.  ./rig.sh run bash -c './modes.sh a.jpg "Teapots:4" && ./modeflash.sh "Teapots:4"'
                                Or source common.sh at the top of your own script: it holds the rig for the whole script
                                and gives you pm, start, shot, stop and play (see common.sh).
Across separate shell calls (look at a picture, change the builder, look again):
  ./rig.sh hold                 waits its turn, prints a pid and returns. Then  BOG_RIG_HOLD=<pid> ./modes.sh ...  as
                                often as needed, and  ./rig.sh release <pid>  when done. A hold also ends by itself after
                                2 minutes with none of its tools running, or after 15 minutes, never in the middle of a
                                tool. ./rig.sh hold <idle s> <max min> changes those (30 min at most).
Do not write your own lock taker or holder, and do not touch ~/Library/Caches/BogCoutureRig by hand.

TIMING
Every time is counted from the preset's first frame, not from the launch: our app takes 3-10 s to show it (texture
preload, then the shaders; longer when the Mac is busy), the Steam app 1-4 s. The injected glcheck.dylib and luma.dylib write FRAME1 in
the log at the first frame after the preset's own shaders reached the driver; the test track starts as the preset
loads. modes.sh shoots 4 s after it (BOG_SHOT=<s> changes that); flash.sh measures from 2.5 s after it until 20 s
after it (modeflash.sh and stage.sh: 15 s, so 12.5 s are measured). "NO FRAME" means the app showed nothing.

THE TEST RUNS
- The test window never takes the keyboard focus, so the tools can run while someone types: setup.sh marks the rig's
  copy of the app background-only (LSBackgroundOnly), and the tools start it with SDL_MAC_BACKGROUND_APP=1. The hint
  alone was not enough: once macOS had let one test copy come to the front, every new one did.
- Our app keeps its settings, keys, log and lab presets in ~/Library/Caches/BogCoutureTestXmas/settings
  (BOG_SETTINGS_DIR), starting from its defaults on every run. Benji's settings are never read or written.
  For a test of your own (BOG_CONTROL, the lab), start the app with pm or start from common.sh, never by hand:
  they set its settings folder and the focus hint.
- Each run plays the track into BlackHole only, so nothing comes out of the speakers. Stop any other music going into
  BlackHole first, or the two get mixed. BOG_NO_PLAY=1: listen to whatever is already playing instead.
- BOG_MONITOR=2 (or 3) opens the test window on another screen. Screenshots are the frame the app drew, read back
  by the injected library (shot in common.sh), so they never include other windows and never wait on the window server.
- The Mac needs a working display for everything except compilecheck.sh: with the lid closed and the monitor off it
  sleeps, or sits in a dark wake in which projectM cannot draw a frame.
- The old Steam copy still works: BOG_TEST_DIR=~/Library/Caches/BogCoutureTest in front of setup.sh and every tool.

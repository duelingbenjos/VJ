Mac test tools: check presets in the real projectM, since projectM hides shader failures and the Linux
harness (render.py) cannot run here. Needs the Steam projectM app, BlackHole 2ch, ffmpeg and Xcode's
command-line tools.

  ./setup.sh [track]     once, and again after Steam updates projectM. Builds everything into
                         ~/Library/Caches/BogCoutureTest and converts a test track (default: the .mp3
                         in the pack's root folder).
  ./check.sh "36 "       do the shaders of preset 36 translate and compile? Also saves four screenshots
                         across a breakdown and drop. No filter = every preset (about 13 s each).
  ./flash.sh "36 "       full-screen flashes per second, measured from every rendered frame. Limit: 2.
  ./scope.sh 54 out.png  timeline of the beat engine's signals over 16 s of the track.
  ./stage.sh build_presets6.py Teapots
                         try a new or changed preset without touching the pack: builds it into a staging
                         folder, lints it, then runs check.sh and flash.sh on it.
  ./modes.sh out.jpg "Teapots:4"
                         one frame of each of a Vol. 7 preset's scenes (here four), tiled into one picture.
  ./modeflash.sh "Teapots:4"
                         flash.sh for each scene of a Vol. 7 preset separately. Needed because a preset starts
                         in a random scene, so plain flash.sh only measures the scenes that happen to come up
                         (that is how scenes over the limit in four presets got past it). No arguments = every scene
                         of every Vol. 7 preset, about half an hour.
  ./compilecheck.sh build_presets7a.py
                         the only check that works with no display (lid closed and monitor off): lint, then
                         do both shaders translate and compile. No pictures, no flash counts.

Every tool takes a lock for its whole run, so two sessions can call them at once and they queue.
The Mac needs a working display for everything except compilecheck.sh: with the lid closed and the monitor
off it sleeps, or sits in a dark wake in which projectM cannot draw and the tools hang.

Each run opens a projectM window and plays the track into BlackHole only, so nothing comes out of the
speakers. Do not run two at once, and stop any other music first or the two get mixed. Screenshots
capture only the projectM window.

If you are watching projectM yourself while tests run: BOG_NO_PLAY=1 makes the tools listen to whatever
you are playing instead of starting the test track, and BOG_MONITOR=2 (or 3) opens the test window on
another screen.

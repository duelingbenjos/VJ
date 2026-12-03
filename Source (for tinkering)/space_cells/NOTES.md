# Space flight: hyperspace, nebula, lightspeed (3 Dec 2026)

Worker notes. Benji asked for "another kind of space / star field, flying through space ... we don't have cosmos
represented". Approved from the brainstorm: hyperspace (source), nebula (source), lightspeed (motion).

## What was built

`Source (for tinkering)/mixer_parts/space.py` (developed in a scratch copy of the tree, renamed into place once, after
`--lab-check` and the rig passed).

### hyperspace (SOURCE)
A dense coloured star field rushing at you through real gas (Hubble's dark clouds of Carina, two copies a zoom apart
crossfading = an endless zoom), tinted to the place's colours, on deep violet / teal instead of black.
- kick: thrust, a lurch forward (the travel steps on with mx_kicks), stars stretch a little, the near layer brightens
- snare: the near stars (real Webb and Hubble star sprites with their diffraction spikes) whip past, a step out per
  snare, stretched while they move
- hats: a new random scatter of stars twinkles on each hat
- energy: cruising speed (bass travel q4 x energy)
- bar: the camera banks (rolls) one sway a bar
- phrase: a new place every 64 beats: Jupiter's curve (Cassini) sliding past lower left, NGC 1300, the Orion Nebula,
  Neptune (Voyager 2) upper right, the Sombrero, the Tarantula (Webb), Saturn edge-on below, the Earth's limb at sunset
  (ISS). Each grows as you near it and fades into the next; planet night sides are deep blue, never black.
- drop: the jump to light speed. The drop envelope shaped as 4 q23 (1 - q23): nothing at the drop frame, peak at 0.8 s,
  gone by ~4 s. Stars stretch into streaks, an extra layer of long thin streaks appears, the gas dims as they come,
  the travel jumps 3 e-folds and the place index advances by one (so you come out somewhere new; the change is hidden
  in the jump).

### nebula (SOURCE)
A real nebula photograph cut into depths: far glow (the photo blurred wide), gas (the photo where the dust key is clear),
dust (the photo where it is solid: pillars, cliff, mountain, near clouds), and near stars (the two real star sprites,
in polar cells coming at you). The dust zooms faster than the gas (parallax), so they part as you fly in; where the
gas's own dust was, the far glow shows. The window pans up the pillars / the mountain over a visit.
- kick: the bright gas glows up 10%, the dust's rim lights (small areas)
- snare: a shock ring runs out through the gas (a displacement, plus a faint thin ring of light)
- hats: the near stars twinkle (a new scatter each hat)
- bar: the camera banks, one sway a bar
- phrase: a new nebula every 128 beats (two phrases): the Pillars of Creation (Hubble 2014), the Cosmic Cliffs (Webb),
  Mystic Mountain (Hubble), the Lagoon (Hubble); in the last seventh of a visit the dust blows past you and the next
  nebula takes over through it
- drop: the punch: the visit clock jumps one nebula, eased over the drop envelope, so the dust layer rushes past and you
  come out in the next nebula (always passes a handover)

### lightspeed (MOTION)
The last frame read from nearer the middle (everything moves out, faster further out), along 420 thin rays: on lit rays
the trail holds (0.95 a frame), between them it dies (0.70), so bright things leave bundles of thin radial streaks, not a
smear. Tails cool towards blue each frame. Trails capped at 0.45 (0.34 at the jump peak). No rotation, nothing comes back
in from outside, the centre stays sharp. Different from tunnel (pours inward, turning, colour-shifting copies) and
wormhole (a fold).
- energy: speed; kick: a nudge; bar: a new set of rays each bar; phrase: the centre drifts a little round the screen
- drop: the jump (same envelope as hyperspace): more rays lit, much faster, capped at 0.065 of the distance a frame

## Images (all NASA, public domain; recorded in ARTWORK SOURCES.txt)
Every file's Commons page checked through the API: LicenseShortName "Public domain", Copyrighted False, templates
PD-Hubble / PD-Webb / PD-USGov-NASA. All downloaded at Commons' 1920 px thumbnail width.
- Pillars of Creation, Hubble 2014 (nebula 0 + the Hubble star sprite) - PD - File:Pillars_of_creation_2014_HST_WFC3-UVIS_full-res_denoised.jpg
- Cosmic Cliffs, Webb 2022 (nebula 1) - PD-Webb - File:NASA's_Webb_Reveals_Cosmic_Cliffs,_Glittering_Landscape_of_Star_Birth.jpg
- Mystic Mountain (HH 901/902), Hubble 2010 (nebula 2) - PD-Hubble - File:HH_901_and_HH_902_in_the_Carina_nebula_(captured_by_the_Hubble_Space_Telescope).jpg
- Lagoon Nebula visible, Hubble 2018 (nebula 3) - PD-Hubble - File:Lagoon_Nebula_(Visible-light_View)_(2018-21-4150).png
- Orion Nebula, Hubble 2006 (hyperspace place) - PD-Hubble - File:Orion_Nebula_-_Hubble_2006_mosaic.jpg
- Tarantula Nebula, Webb 2022 (hyperspace place) - PD-Webb - File:Tarantula_Nebula_by_JWST.jpg
- Dark Clouds of the Carina Nebula, Hubble 2007 (hyperspace gas) - PD-Hubble - File:Dark_Clouds_of_the_Carina_Nebula.jpg
- Portrait of Jupiter from Cassini, PIA04866 - PD-USGov-NASA - File:Portrait_of_Jupiter_from_Cassini.jpg
- Neptune, Voyager 2, PIA01492 - PD (NASA/JPL) - File:Neptune_Full_(original).jpg
- Saturn during Equinox, Cassini, PIA11141 - PD (NASA/JPL/SSI) - File:Saturn_during_Equinox.jpg
- Sunset from the ISS, Expedition 23 - PD (NASA) - File:Sunset_from_the_ISS.JPG
- NGC 1300, Hubble 2005 - PD-Hubble - File:Hubble2005-01-barred-spiral-galaxy-NGC1300.jpg
- Sombrero galaxy M104, Hubble 2003 - PD-Hubble - File:M104_ngc4594_sombrero_galaxy_hi-res.jpg
- JWST telescope alignment evaluation image (the star only; the caption is outside the crop) - PD (NASA/STScI) - File:JWST_Telescope_alignment_evaluation_image_labeled.jpg
(Andromeda, GALEX, was downloaded and not used.)

## Rig numbers (flashes/s, limit 2; mactest/flashcount.py over 12.5 s of the test track's breakdown and drop)
Each run emitted from a scratch copy of the tree with space.py live, run on the rig like mixtest.sh (scratchpad
space/tools/spacetest.sh: eight shots 1.45 s apart, the flash count, means of each shot in linear light).

| combination | flashes/s | swings | biggest | mean lum |
|---|---|---|---|---|
| hyperspace (clean, final code) | 1 | 3 | 11% | 8% |
| hyperspace hologram (final code) | 0 | 0 | 0% | 4% |
| hyperspace crt | 0 | 0 | 0% | 10% |
| hyperspace hologram | 0 | 0 | 0% | 4% |
| hyperspace teletext + closedown | 0 | 0 | 0% | 3% |
| hyperspace teletext (final gas) | 0 | 0 | 0% | 4% |
| hyperspace causeway + glitch | 0 | 0 | 0% | 6% |
| hyperspace + lightspeed + ffbars | 0 | 0 | 0% | 9% |
| hyperspace + lightspeed, crt + closedown | 1 | 4 | 17% | 9% |
| hyperspace, the eight places held in turn (test build) | 1 | 5 | 12% | 9% |
| nebula (clean; final code) | 0-1 (final: 0) | 2-5 (final: 2) | 12-14% | 8-9% |
| nebula crt | 0 | 2 | 12% | 10% |
| nebula hologram | 0 | 0 | 0% | 3% |
| nebula teletext + closedown | 1 | 3 | 13% | 5% |
| nebula causeway + glitch | 1 | 2 | 12% | 6% |
| nebula clean + glitch, closedown | 1 | 4 | 12% | 7% |
| nebula + lightspeed | 0 | 2 | 12% | 8% |
| lightspeed on ttxnews | 0 | 0 | 0% | 5% |
| lightspeed on ttxtv | 0 | 0 | 0% | 7% |
| lightspeed on ttxtv, crt + glitch | 0 | 0 | 0% | 6% |
| lightspeed on ttxnews, teletext look | 0 | 0 | 0% | 6% |
| lightspeed on errortext, crt | 0 | 0 | 0% | 11% |
| lightspeed on kells | 2 | 22 | 12% | 12% |
| owls over a nebula BACK (depth) | 0 | 0 | 0% | 1% |
| heels over a hyperspace BACK (giant) | 1 | 4 | 14% | 5% |
| errortext over a hyperspace BACK (tv) | 0 | 1 | 18% | 16% |

kells: lightspeed takes it to 2 (inside the limit, as trails and tunnel do on kells per mixer.py's notes); kells
alone measured 0 today (2 swings, mean 10%). The streaks lift its mean to 12%, over the reaction layer's threshold,
so every capped pop becomes a swing (+11/-10 every half second). A lower streak cap (0.45 -> 0.38) was tried on the
rig for the caller to choose (kells cap test, run back to back): cap 0.45 (as placed) worst 2, 22 swings; cap 0.38
worst 1, 11 swings. Not applied to the live file (the brief said rename into place once). The one-line change, in
lightspeed: `(0.45 - 0.11 * lj)` -> `(0.38 - 0.08 * lj)` (streaks a little dimmer).
Early versions measured worst 2 (nebula, 26 swings, mean 19%): the photographs at full brightness put the mean over
the reaction layer's 12%, so every capped pop was a swing. Fixed by easing the highlights off by brightness (colour
kept) and lifting the black with saturated deep colours instead (blue and violet are cheap in luminance).

## Cost (mactest/perf.sh, extra ms a frame over ttxtv at 1400x875; three runs, Mac throttled to CPU limit 20-31)
| part | run 1 | run 2 | run 3 | weight given |
|---|---|---|---|---|
| hyperspace | 2.23 | 2.16 | 1.67 / 1.91 (before / after slimming) | 2.0 |
| nebula | 0.85 | -0.13 | 0.70 | 0.8 |
| lightspeed (on ttxtv) | 0.45 | - | 0.05 | 0.3 (tunnel measured 0.25) |
| back=hyperspace (depth) | 2.87 | 1.71 | 3.33 | 3.0 (source + 1.0, automatic) |
| back=nebula (depth) | 1.32 | - | - | 1.8 (automatic) |
| grennan (table 0.8), for scale | 0.68 | 2.53 | -1.02 | |
| lady (table 2.5), for scale | 3.03 | 1.32 | 2.52 | |
Noisy (the Mac was throttled the whole afternoon, other workers on the rig). hyperspace is mid-heavy, about lady.
Slimmed once: two hashes a star layer instead of four, the jump's streak layer only computed during a jump, the star
sprites read only inside them (no measurable change). The next slimming, if needed: drop the finest star layer (230
cells round) or read the gas once instead of twice (the endless zoom would then need another trick).

## Files
- new: `Source (for tinkering)/mixer_parts/space.py` (hyperspace, nebula, lightspeed)
- new: `Bog Couture/textures/bc_spaceneb.png` (2048 x 2304, 12.7 MB), `bc_spacehyp.png` (2048 x 2048, 7.4 MB)
- new: `Source (for tinkering)/space_cells/make_sheet.py` and `photo_tools/space_cut.swift` (rebuild the sheets from
  the downloads; checked: they reproduce both PNGs byte for byte). Downloads kept outside the repo, in
  scratchpad/space/dl/raw (1920 px thumbnails; metadata in dl/meta/chosen.json)
- edited (appended, 3 Dec sections): `ARTWORK SOURCES.txt`, `Source (for tinkering)/mixer_costs.py`,
  `Source (for tinkering)/mixer_encounters.txt` (place @deepspace and six encounters)

## Preview frames (scratchpad/notes/space-flight/)
contact.jpg and contact_litroom.jpg (all fourteen in a grid), and each frame as <name>.png and <name>_litroom.png
(the lit-room wash: 0.15 + 0.85 x the picture). hyperspace_3/4/5 come from a test build that held each place in turn
(the places otherwise change every 64 beats).

## Open questions
- The places change every 64 beats of the app's beat clock (a phrase long), not on bar 1 of the phrase: the clock
  that is never re-anchored was used so a place never jumps in size when the app puts bar 1 on a drop. Each drop
  carries you one place further, inside the jump.
- Under the teletext look hyperspace is mostly black with coloured mosaic gas and stars (the look's threshold follows
  the picture's own brightness, so an even midtone background never passes it); nebula reads strongly there. Benji
  may want to keep hyperspace away from teletext in the groups.
- Under hologram both are dark (3-4% mean): the look's own monochrome cyan; they read, but dimly.
- The dust masks were keyed by colour inside hand-traced polygons; the Lagoon's "dust" is its orange clouds (it has no
  pillars). Worth Benji's eye: whether the parallax parting reads as depth or as a double image on the Cosmic Cliffs.
- Encounter names show in the HUD (as all encounters do): plain English, no slogans, no "bog".
- Not done: no hit (_hit) variants, no groups/sets/playlists (Benji's files), no palettes.

## Follow-up (3 Dec, after review): one atomic update of the live space.py
- lightspeed streak cap 0.45 -> 0.30 (0.24 at the jump). kells + lightspeed: 0.45 gave 2 (22 swings), 0.38 gave 1 then 2
  (11, 14 swings), 0.38 with a shorter lit-ray fade gave 2, 0.30 gave 1, 1, 1 (10, 11, 6 swings). Final code:
  kells+lightspeed 1, ttxnews+lightspeed 0, nebula+lightspeed 0.
- hyperspace places now change on bar 1 of the phrase: the place clock is the phrase count
  floor((bt_beats - 4 bt_phrasepos) / 64 + 0.5) plus bt_phrasepos / 16 (the invaders' and critters' way), plus the
  drop's eased step. When the app moves bar 1 onto a drop the place jumps on the drop itself. Rig with it: hyperspace
  clean 1 (3 swings, as before), crt 0.
- --lab-check: OK, 130 lab presets, lint clean.

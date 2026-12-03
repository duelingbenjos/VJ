# Irish sky: three cosmos SOURCES for the Mixer (3 Dec 2026)

File: `Source (for tinkering)/mixer_parts/irishsky.py` (one file, three sources). One sheet each, one texture unit
each (front or back): `Bog Couture/textures/bc_skyrosse.png`, `bc_skyorbit.png`, `bc_skystars.png`.
Developed in a symlinked copy of the tree (scratchpad/rigtree) and tested there on the rig; copied into
mixer_parts once, at the end, after `--lab-check` passed.

## The three parts

### whirlpool (Rosse's Whirlpool)
Lord Rosse's April 1845 drawing of M51 (the Leviathan, Birr Castle), the engraving's stipple as graphite on warm paper
(mottled, darker at the edges, a slight 8 fps "hand-drawn boil"). Registered onto Hubble's 2005 M51 nucleus to nucleus
and NGC 5195 to NGC 5195 (similarity: scale 2.148, turn -4.9 deg), so the two line up.
- **bar**: the whole galaxy turns a 32nd of a turn about its nucleus, eased over the first fifth of the bar.
- **drop** (bars since the app's anchor, bt_bars: the app puts bar 1 on each drop): the drawing melts into the
  photograph over the first bar, from the nucleus outwards along the spiral, the paper sagging and dripping at the
  front; the photograph holds to bar 5.
- **phrase**: bars 5-15 the pencil comes back, from the outside in along the arms; the picture breathes 6% over the phrase.
- **kick**: a warm glow at the core. **snare**: NGC 5195 flares blue-white. **hats**: glints in the arms (more with the tops up).
- With no tempo: the drop's own envelope times the melt.

### orbit (Orbit to the Brown Mountain)
NASA Black Marble 2016 (VIIRS) on a real sphere: each pixel's ray meets the Earth (lat/lon read from the night-lights
crops) or misses it (space: the Cygnus Milky Way on deep indigo, a deep-blue atmosphere round the limb, the airglow's
thin green line). The camera always looks at the venue.
- **phrase**: bars 1-1.5 landed (32 -> 45 km over the venue, north up); bars 1.5-4 back up to orbit; bars 4-16 the fall:
  3500 km -> 45 km (log), from 24 deg above the horizon over the Atlantic to straight down, heading north-east -> north.
  Lands on bar 1 (where the app puts the drop).
- **bar**: the fall lurches on each bar (55% of the move in the bar's first half).
- **landing**: the venue's diamond of lights (its own photograph, from bc_bmd.png) grows at the centre, its lights
  chasing round each bar; LIVE FROM THE BROWN MOUNTAIN under it for a bar, on a dark strap.
- **kick**: a ring runs out from one County Kilkenny town per kick (eight in turn). **snare**: the diamond flares and
  rings. **hats**: city lights twinkle. **drop**: the diamond swells and a ring of light runs out across the county.
- Town names (Futura Bold, as Weather Board): KILKENNY CASTLECOMER BALLYRAGGET GOWRAN PAULSTOWN FRESHFORD THOMASTOWN CALLAN,
  from 110 km down; they clear away as the landing line comes in.

### constellations (Constellations over the Brown Mountain)
The real sky over the venue at 00:00 GMT going into 24 Dec 2026: NASA's Deep Star Map resampled into the venue's
alt-az sky that night (stereographic from the zenith), the figure stars drawn crisp in their real B-V colours (saturated),
on a deep blue-violet sky, lighter and warmer towards the south-west horizon (Kilkenny's towns), the Milky Way lifted.
A camera tours nine figures, one per phrase, round the sky:
1. **The Plough**: the real seven stars, drawn as a horse plough traced from a photograph: Alkaid at the grips, Mizar
   and Alioth along the handles, Megrez where they meet the body, Phecda and Merak on the mouldboard and share, Dubhe on
   the beam (the view is turned so the plough lies level).
2. **Club** on Leo (Eps, Mu, Zeta, Algieba, Regulus, Chertan, ...).
3. **Owl** on Gemini: Castor and Pollux are its eyes; brow lines to them from Iota Gem at the top of the face.
4. **Spade** on Orion: point on Meissa, lobes round Betelgeuse and Pi Orionis, stem down the sword.
5. **Heel** (stiletto) on Taurus: the heel tip on Aldebaran, the toe on Elnath.
6. **Heart** on Auriga: Capella and Menkalinan on the lobes, Elnath at the point (affine fit).
7. **Hurl** along Perseus: the grip on Eta Persei, the bas at Zeta/Omicron.
8. **Diamond**: Pegasus's Great Square, which stands on its point in the west that night.
9. **The Queen** down Cassiopeia's W (Cassiopeia was a queen): the crown on Segin, the hem on Caph.
- **phrase**: lines draw from bar 2; the traced picture fades in over bars 4-13; a slow push-in through the phrase;
  over the last 1.6 bars the camera glides to the next station (widening a little mid-move), arriving on bar 1.
  (The glide sits at the end so the app re-anchoring bar 1 on a drop can never throw the camera backwards.)
- **kick**: lines draw one every two beats, each growing on the kick with a bright pen point; the figure's stars pulse.
- **snare**: an Ursid meteor streaks across, moving away from the shower's real radiant (RA 14h28m, Dec +75.8; the
  Ursids peak about 22 Dec). **hats**: the background stars twinkle.
- **drop**: the whole figure flashes into view (lines not yet drawn shown with the drop's envelope), the picture and
  the stars flare; then the drawing carries on from the beat clock. **bar**: a 1% nudge in.
- Station = the phrase count (beats at the phrase start / 64) + this visit's seed. With no tempo: 22 s a phrase.

## Images and licences (all also in ARTWORK SOURCES.txt, "3 December" section)
| What | Licence | Source |
|---|---|---|
| Rosse's drawing of M51 (Apr 1845, pub. c. 1850), star numbers painted out | PD (PD-Art) | commons: File:Whirlpool by lord rosse.jpg |
| Hubble M51 (NASA, ESA, 2005) | PD | commons: File:Messier51 sRGB.jpg |
| Black Marble 2016 night lights, two crops | PD (NASA) | NASA GIBS, layer VIIRS_Black_Marble (TIME=2016-01-01), WMS EPSG:4326 |
| Deep Star Maps 2020, 8k (sky + Cygnus strip) | PD (NASA SVS: "all of our content is in the public domain"; credit: NASA/Goddard SVS, Gaia DR2: ESA/Gaia/DPAC) | svs.gsfc.nasa.gov/4851 |
| Yale Bright Star Catalogue 5th ed. (positions, magnitudes, B-V) | PD data | tdc-www.harvard.edu/catalogs/bsc5.dat.gz |
| Horse plough (Missouri History Museum, before 1910), traced by hand | PD | commons: File:Moldboard Plow Used on Farm Near the Meramec River.jpg |
| Hurley on the grass, traced by hand (handle drawn on along its line) | CC0 | commons: File:Junior Hurling Sevens Squad 2014.jpg |
| Queen of Nooses (Cloisters cards), traced by hand | CC0 (The Met) | already in the pack (bc_courts.jpg) |
| Barn owl's face, traced by hand | CC0 | already in the pack (bc_trace2.png, File:Barn owl 2550068.jpg) |
| Stiletto outline | CC0 | already in the pack (bc_fashion.png, Dior shoes) |
| The four pips' outlines | PD | already in the pack (bc_cardroom.jpg, BM playing cards) |
| The venue's diamond of lights | the venue's own photo | already in the pack (bc_bmd.png) |

Not used on purpose: the pack's existing hurl cut-out is from a CC BY-SA photo, so the hurl was re-traced from a CC0 one.

## How geography was checked (orbit)
- GIBS WMS returns exactly the requested bbox (EPSG:4326, pixel-is-area). Checked with the brightness centroids of
  city lights against their coordinates (`tools/geocheck.py`): in the Ireland crop (500 m) Kilkenny 0.2 km, Dublin 0.3,
  Waterford 1.1, Cork 1.1, Limerick 0.9, Galway 1.1, Carlow 0.8, Belfast 0.3 km off; Callan 0.04, Castlecomer 0.6,
  Freshford 0.1, Paulstown 0.2, Gowran 0.6 km. Ballyragget's lights centroid sits 1.6 km NW of the town (the big lit
  creamery outside it), so labels anchor on the towns' own coordinates, never on centroids. Europe crop (5 km px):
  London, Paris, Madrid, Lisbon within a pixel.
- The venue: 52.7275 N, 7.1228 W (Reevanagh, Coolcullen; the pack's own KK_TOWNS[12], from townlands.ie). It is the
  point the camera always looks at, so the diamond sits exactly on it. Not Kilmogue.
- Town coordinates (Wikipedia/OSM): Kilkenny 52.6519/-7.2525, Castlecomer 52.8040/-7.2110, Ballyragget 52.7885/-7.3328,
  Gowran 52.6283/-7.0650, Paulstown 52.6814/-7.0242, Freshford 52.7317/-7.3983, Thomastown 52.5264/-7.1372,
  Callan 52.5446/-7.3906. Turned into km on the sphere in the venue's frame (east, north) for the shader.
- On the rig the labels sit on their own lights (frames in irish-sky/).

## How the stars were checked (constellations)
- Time and place: 2026-12-24 00:00 UT (JD 2461398.5; GMT in winter), the venue. GMST 6.169 h, LST 5.694 h.
- BSC5 J2000 positions with proper motion to 2026.98, precessed to the date (IAU 1976), then alt/az. Checks: Polaris at
  alt 53.2 (= latitude + its 0.6 deg offset), Betelgeuse on the meridian (az 174.8 at LST 5.69 h, RA 5.94 h), Capella near
  the zenith (alt 82.3), the Plough standing on its handle in the NE (Dubhe alt 48, Alkaid alt 23), Vega just above the
  north horizon (alt 2.3), Pegasus setting in the W.
- One rotation matrix J2000 -> local (precession, LST, latitude) agrees with the per-star calculation to 0.00000 deg.
- The Deep Star Map resampled with that matrix: the map's own stars land within 1-2 px (0.1 deg) of the catalogue
  positions (Betelgeuse, Rigel, Capella, Sirius, Aldebaran, Pollux, Regulus, Dubhe, Schedar, Alpheratz, Mirfak, Polaris).
- Nutation, aberration and refraction left out (under half a pixel at these sizes).

## Rig numbers (flash.sh over 12.5-15 s each, our app, the test track; limit 2 flashes/s)
Each source alone and in combinations, palette original. "worst" = flashes/s in the busiest second; mean = mean linear
luminance of the whole screen.

| source | combination | worst | biggest swing | mean |
|---|---|---|---|---|
| whirlpool | clean | 0 | 0% | 7% |
| whirlpool | crt + closedown | 1 | 10% | 8% |
| whirlpool | hologram + glitch | 1 | 13% | 3% |
| whirlpool | teletext | 0 | 0% | 6% |
| whirlpool | causeway + ffbars | 0 | 0% | 6% |
| whirlpool | trails + clean | 1 | 12% | 7% |
| whirlpool (drawing held) | clean | 0 | 12% | 7% |
| whirlpool (drawing held) | crt + closedown | 1 | 14% | 9% |
| whirlpool (drawing held) | hologram + glitch | 0 | 0% | 3% |
| whirlpool (drawing held) | teletext | 0 | 0% | 4% |
| whirlpool (melt swept back and forth) | clean | 1 | 11% | 8% |
| orbit | clean | 0 | 0% | 4% |
| orbit | crt + closedown | 0 | 0% | 4% |
| orbit | hologram + glitch | 0 | 0% | 2% |
| orbit | teletext (after the blue lift) | 0 | 0% | 2% |
| orbit | causeway + ffbars | 0 | 0% | 4% |
| orbit | trails + clean | 0 | 0% | 4% |
| orbit (whole cycle in 13 s) | clean | 0 | 0% | 4% |
| constellations | clean | 0 | 0% | 4% |
| constellations | crt + closedown | 0 | 0% | 5% |
| constellations | hologram + glitch | 0 | 0% | 3% |
| constellations | teletext (after the blue lift) | 0 | 0% | 3% |
| constellations | causeway + ffbars | 0 | 0% | 5% |
| constellations | trails + clean | 0 | 0% | 5% |
| constellations (tour, a phrase in 7 s) | clean | 0 | 0% | 4% |
| constellations (each station, all drawn) | clean | 0 | 0% | 5% |
| grennan front, constellations back | window | 0 | 0% | 2% |
| railcar front, orbit back | depth | 0 | 0% | 2% |
| courts front, whirlpool back | giant | 0 | 0% | 3% |
| constellations front, ttxnews back | tv | 0 | 0% | 4% |

Bugs the rig found and fixed: the meteor's zero-length arc on a snare's first frame gave NaN, which the look's blur spread
into big white blobs (2 flashes/s on the fast tour); guarded, now 0. The first whirlpool was 12% mean (photo too bright),
brought to 7-8%. Under teletext the deep blue sat below the cell threshold (mostly black); the night's blue channel
was lifted (blue weighs 7% of luminance, so the mean barely moved) and now fills teletext cells blue.

Rig frames (each with its lit-room version beside it): `notes/irish-sky/*.jpg` and `_overview.jpg`.

## Performance (mactest/perf.sh, 1400x875, extra ms a frame over the ttxtv reference)
The Mac throttled from CPU limit ~80 to 20 inside every run (other workers' jobs too), so the passes disagree; the
weights are read against parts measured in the same run (lady 2.5, fogherd 1.2, hurl 1.5 in mixer_costs.py).
| run | whirlpool | orbit | constellations | alongside |
|---|---|---|---|---|
| 1 (2 passes) | +0.16 | +1.62 | +3.92 | grennan -0.04 |
| 2 (split test) | | | +0.41 (lines off +0.55, stars off +0.65) | |
| 3 (3 passes) | +0.06 | +0.84 | +2.55 | bmdiamond -0.16 |
| 4 (after the rework, 3 passes) | | +2.72 | +5.20 (cool first play +1.8) | bmdiamond -0.12 |
| 5 (calibration, 3 passes) | +0.07 | +2.27 | +6.20 (cool first play +1.8; +8 in two hot plays) | lady +2.26, fogherd +1.74, hurl +0.51 |
Weights entered (mixer_costs.py, 3 Dec section): **whirlpool 0.3, orbit 1.8, constellations 2.5** (backs: source + 1.0).
`python3 mixer.py --costs` runs; the budget (9.0) handles them like lady/botanica.
Constellations was reworked after run 3: one if-chain that only assigns the current station's data (12 line slots,
12 star slots, its picture plane), then one evaluation; line normals and end tangents from dot products; the drop-flash
lines folded into the same pass; the meteor only while a snare is up. It still measures the heaviest of the three when
hot. Further saving, if wanted: fewer slots (most figures use 5-9), or drawing the background stars only from the map.

## Installed (3 Dec, after the checks)
- `--lab-check` (with space.py, installed by the other worker meanwhile): OK, 154 lab presets, at most 11 (warp) and
  16 (comp) of 16 texture units, lint clean. (Comp was already 16 before these parts.) `--lab-all` builds; each sky
  sheet is in 24 lab presets. `--encounters`: the eight new ones resolve. `--costs` runs.
- Files: `Source (for tinkering)/mixer_parts/irishsky.py` (new; copied in once with an atomic rename);
  `Bog Couture/textures/bc_skyrosse.png` (2048 x 2914), `bc_skyorbit.png` (2048 x 2048), `bc_skystars.png` (3072 x 4096);
  `ARTWORK SOURCES.txt` (a "cosmos with an Irish angle" section before the closing paragraph);
  `mixer_costs.py` (3 Dec section after space's); `mixer_encounters.txt` (cast @sky, place @cosmos, 8 encounters after
  space's). Nothing else in the tree; the test tree, test-only variants and scripts are in the scratchpad.

## Open questions / suggestions
- Wording ideas (not on screen): none needed beyond LIVE FROM THE BROWN MOUNTAIN.
- The town labels are opt-out-able by removing the label block in orbit if Benji finds them too "clean".
- The club on Leo is the loosest fit; the picture carries it more than the lines.
- Whirlpool's melt follows the app's anchor (bars since the last drop or K press): the photograph shows for bars 1-5
  after any drop and also just after the app starts counting, the drawing the rest of the time.
- Four views are turned so the figure reads upright (the Plough lying level, the owl, the heel, the club); the others
  keep the real orientation from the venue (zenith up). The sky itself is always the real sky; only the camera rolls.
- Time chosen: midnight going into 24 Dec. A day either side moves the sky about 1 degree (a few pixels).
- The pack's existing hurl cut-out comes from a CC BY-SA photograph, so it was not reused here; the hurl was traced
  from a CC0 one instead.
- Test-only parts (forced timings: t_whirl_*, t_orbit_*, t_stars_*) and the symlinked test tree live in the scratchpad
  (rigtree/), never in the real mixer_parts.

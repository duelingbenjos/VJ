# viewport (3 Dec 2026) - worker notes

Brief: TNG-style side-window warp streaks + weird geometric shapes / formations flying past. New file
SRC/mixer_parts/viewport.py, source `viewport`. Cost target <= 2.0, flashes <= 1 aim (2 hard).

## Setup
- Dev tree: scratchpad/viewport/dev/src (symlinks to the real Source tree; mixer_parts is a real dir of symlinks plus
  my live viewport.py). dev/ also symlinks the pack root (couture.py reads ../SLOGANS.txt). NEVER run plain
  `python3 mixer.py` there (dev/Bog Couture is a symlink to the real pack): --emit / --lab-check / --list only.
- tools/vptest.sh <label> <combo>: emit from dev, lint, rig run, NSHOT shots every SHOTDT s, flash count, sheet +
  lit-room sheet, linear mean per shot. VP_SED='re=>repl@@re=>repl' edits the emitted preset (force a family).
  (First try used ';;' as separator: broke on replacements ending in ';'. Now '@@'.)
- tools/famtour.sh <prefix> [fams]: forces each family (fam, famp) in turn.

## Design (as built)
- Stars: log-polar cells about a vanishing point 2.6 off the side (VP x = -dir*2.6), 4 depths (rows/rad 230,110,52,24),
  streak = head + (1-t)^2 tail, length in log units x sl (energy, kick, drop). Travel trv = q11 - vp_lag(ts) - 1.2(q24-1)
  + 0.08 kicks: vp_lag = integral of (1 - wf), so the drop's stop/restart never jumps (q23 halves every 0.8 s; FRAME
  allows at most one drop per 3 s, longer than the 1.6 s the lag takes).
- Gas: two noise_hq reads (low frequency), deep blue/violet base, teal/magenta patches; linear mean ~2%.
- Shapes: vp_shape(q, kind, X, Y, Z, an4, pk, ew, cA, cB) one call site (in the slot loop, inside the Mysterium layer
  loop). 22 kinds; icosa/SSD and dodeca/GSD share one loop (verified edge sets in Python: 30 edges each, lengths 2,
  2phi, 1.236, 2phi). 4D via pic_t4r (pictures.py, the tesseract's helper); quaternions via org_qrand/org_slerp/
  org_qrot (originals.py).
- Slots per pixel: 0 far drifter (log-polar cell riding the far stars), 1-2 two nearest formation members, 3-4 middle
  heroes (4-bar passes on bars 1 and 3 mod 4), 5 near hero (2-bar passes on even bars) -> a new shape every bar.
- Timing: hb = bars from bt_beats aligned to the bar line; phr = phrases from the anchor; fam = phr + 2 q24 + seed
  (q24 counted 0.25 s late so the shapes are gone first). Heroes that began before the phrase keep the old family.

## Log
- t1: compiles. 19% linear mean (too bright: SSD members white blobs, Mysterium centre white, teal gas). worst 1.
- t2: per-kind brightness (dense kinds 0.5-0.8), Mysterium inner layers dimmer, gas mostly blue/violet at low
  frequency, longer sparser streaks: 9% mean, worst 1, biggest swing 12%.
- af tour (forced families): all compile, worst 1 flash/s, means 5-13%. Looks: Platonic, Kepler, 4D, fractal good;
  knots/Hopf scribbly (fixed: knots now keep the nearest strand = over/under diagram; Hopf 2 tori x 6, face-on);
  impossible: beams only -> added shaded faces in the impossible painter's order (beam 0 split, its first half last).
- COMPILE TIME PROBLEM: first frame 11-40 s after the preset is shown (hyperspace 0.9 s). Formula shapes = one block
  per kind inside loops. Dynamic loop bounds (iz from q9) did not help (15.7 s). Bisect (CPU limit 35-52):
  full 20.9, no vp_shape 4.7, no slot loop 1.0, poly block only 8.1, all but poly 16.3 -> additive per block.
- Rewrote: edges and rings as data (bc_vpgeo.png 256x32, viewport_geo.py; point sampled: projectM pc_ = GL_NEAREST
  min+mag, no mipmaps; our app loads PNGs raw, no premultiply). Edge loop + ring loop + 3 face blocks. Still 7.5-8.5 s.
  Bisect 2: no vp_shape 2.2, no faces 8.7, no rings 10.6, no edges 9.7 -> no single block is the cause.
- FOUND IT: vpdump.dylib (gl/: interposes glShaderSource/glCompileShader/glLinkProgram, dumps the GLSL) showed
  glCompileShader 66 ms, link 36 ms; gl/glslc (offline CGL context, compile + link + one draw) showed the driver
  compiles at the FIRST DRAW: 8.8 s for viewport, 0.19 s for tesseract. Cause: hlslparser's
  Flag_AlternateNanPropagation (MilkdropShader.cpp) turns every binary `*` into mult0(a, b) = per-component
  `if (x == 0.0 || y == 0.0) return 0.0; else return x * y;`. Redefining mult0 as a plain multiply in the dumped GLSL:
  7.5 s -> 0.4 s. mul(a, b) (HLSL intrinsic) is emitted as a plain `*` when a side is scalar (as dot() when both
  are vectors!); `*=` is not wrapped either.
- Fix: viewport.py writes `*` and rewrites its own HLSL at import (_mul_rewrite: a small expression parser with
  types from the declarations) into mul() wherever a side is a scalar; vec*vec keeps `*`. 443 products converted.
  Result: offline first draw 0.9 s; rig "compile about 1.5 s" (was 7.5-21 s). 58 mult0 left (shared helpers).
  (Useful for the whole pack: any big source pays for every `*` it has.)
- Family-forcing regex broke after the rewrite (fam line now has mul()): tools now use `float fam = [^;]*;`.
- bc_vpgeo.png copied into the pack's textures at 16:36 (inert until viewport.py is live; perf.sh needs it there).
- Tour b (forced families, new code, 960x540, alone): worst flashes/s f0 0, f1 0, f2 0, f3 0, f4 0, f5 0, f6 1
  (f6 geodesic shells 14% mean, swings to 17%: dimmed kind 12 kb 0.60 -> 0.36 in the sheet). Means 2-8% otherwise.
  Looks: impossible tribars read as real Penrose triangles (faces in the impossible painter's order); knots read as
  over/under diagrams; drop = points + formation big and close (bf1 s3, t5 s5). Faces of impossible objects brightened.
- Contact sheet draft: notes/viewport/contact_draft.jpg (rows f0..f6 then the drop; cols 2 shots, then lit-room).
- PERF 1 (perf.sh, CPU limit 20 throughout, extra ms over ttxtv): viewport (natural) +3.3, forced f2 4D +9.4,
  f3 knots +8.2, f0 +5.8, f1 +5.8, f6 +4.5, f4 +3.9, f5 +1.7; slerp +2.8 (table 6.1), hyperspace -0.0 (table 2.0).
  Far over target. Cost = edge evaluations: members (12 x 30-60 edges) and the big near hero (32% of the screen inside
  its bound x 30 edges).
- Cost cuts: formations of <= 8, members only light kinds (tetra/cube/octa, stella, 5-cell [new, 10 edges], 16-cell,
  24-seg trefoil [new], one Hopf torus [new, 6 rings], tribar, Sierpinski/Menger faces, cubocta/octa); knots 36/48
  segs (were 42/60); 24-cell and icosidodecahedron middle only; edge loop: 4D and 3D turns folded into 4 columns per
  shape, a bounding-circle skip before the costly part of each edge, glow 5.5 ew (was 7), fill reach 0.25; drifters
  14% of cells (was 20%); member size 0.10.
- PERF 2 (perf.sh, lim 20): meaningless spread (ref 3.9-19.8 ms; slerp -0.2, tesseract +2.4). perf.sh on a hot Mac
  cannot rank GPU cost. Built an offline GPU bench instead: gl/glbench.c (CGL offscreen 1400x875, the dumped warp
  GLSL, uniforms moving like a tune, textures bound: noise, the sheet raw) + tools/xb.py (interleaves the ttxtv
  reference, reports the extra). First bench run was wrong (render targets created after binding samplers overwrote
  the sheet's unit: garbage edges, dark discs) - fixed; the bench image now matches the rig.
- Bench (extra over ttxtv, ms/frame, same run): hyperspace +0.57, tesseract +1.26 (slerp about the same).
  Before cuts: viewport +2.0..+3.4 by family. Found: (1) the formation's tilt (3 slerps + 2 qrands per pixel) about
  1 ms -> two eased angles; (2) member scan 12 -> 6 members; (3) hero parameters only inside the hero's bound;
  (4) far drifters dropped; (5) cheaper hashes. After: natural +1.36, f0 +1.37, f1 +1.51, f2 +1.47, f3 +1.79,
  f4 +1.17, f5 +0.97, f6 +2.34 (then geodesic 16 -> 10 circles, fewer cubocta members).
  I.e. about tesseract's GPU cost, 2-3x hyperspace: the <= 2.0 target is NOT met.
- Flash combos (rig, 960x540, 12.5 s incl. the test track's drop, worst flashes/s): alone 0, lightspeed 0,
  teletext 0, crt+closedown 0, hologram+glitch 0 (more below). Teletext turns the deep gas mostly black with blue
  blocks (its 8 colours); crt and hologram read well (hologram suits the wireframes).
- More combos: causeway+ffbars 0, hexled+lightspeed 0, f5 (fractal) + lightspeed 0, f4 (impossible) + trails 0.
- Open questions for the main thread: viewport is not in backdrop.BACK_HEAVY (can't touch backdrop.py): it can be a
  back (source + 1.0 in the cost table). With its cost near tesseract's, the budget keeps it out mostly; adding it
  to BACK_HEAVY would be cleaner.
- Previews: pv_f6 (geodesic family alone) worst 1 (3 swings, 12%); backs (saints over viewport window, globes over
  viewport depth) 0. Kepler's nested solids were a white blob in the middle (inner solids too small for their line
  width): inner radii 0.34/0.27/0.21 -> 0.42/0.33/0.25 and dimmer (checked offline: gl/myst2.png). 24-cell at middle
  size was a blob too: now near only (bench: a near 24-cell costs +2.7 ms over a near tesseract, 1 in 4 near passes
  in the 4D family).
- Bench of a members-only variant: about half -> second source viewportlite (streaks + formation, no heroes).
- INSTALLED 17:40: Source/mixer_parts/viewport.py (atomic tmp+mv), Source/viewport_geo.py, Bog Couture/textures/
  bc_vpgeo.png; real-tree --lab-check OK (154 lab presets, warp <= 11, comp <= 16 units). mixer_costs.py: 3 Dec
  viewport section, viewport=5.5, viewportlite=2.0 (backs 6.5, 3.0). mixer_encounters.txt: 4 lines under a 3 Dec
  viewport header (python3 mixer.py --encounters parses them).
- Contact sheet: notes/viewport/contact.jpg (rows: families 0-6, then the drop; cols: 2 shots, then the same through
  the lit-room wash). Per-family sheets in notes/viewport/tour/, combos in notes/viewport/combo_*.jpg.
- FINAL (installed tree, mixtest.sh): viewport 0 flashes/s, viewportlite 0, viewport+lightspeed+teletext 0; shaders OK.
- Left open: cost above the 2.0 target (5.5 in the table; viewportlite 2.0); viewport could go in backdrop.BACK_HEAVY;
  the 24-cell near pass is the single most expensive moment (+2.7 ms bench over a near tesseract); a rig look at
  Kepler's nested solids after the resize (checked offline only); the window frame was not added (not needed).
- Pack-wide finding worth passing on: every `*` in a part's HLSL becomes mult0() (projectM's NaN rule), and big
  shaders pay for it in first-frame compile time (viewport 7.5 s -> 0.4 s offline); mul() avoids it.

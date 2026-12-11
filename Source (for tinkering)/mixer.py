"""The Mixer: Bog Couture presets put together from interchangeable parts (27 Nov 2026, after the second test:
"lets start with 2" - pictures and treatments as separate pieces, so the winners can be cross-pollinated
without hand-building every combination).

A preset made here is a list of SCENES. A scene is one part from each slot:

    SOURCE   what is drawn: the Puca animals, an Errortext page, a Celtic symbol, the slogan, ...
    MOTION   what happens to the last frame underneath it: nothing, trails, a tunnel, a melt, ...
    FOLDS    (GEOMS in the code) how the finished picture is folded or torn on the way to the screen: kaleidoscope,
             mirror, tape, ... (any number, applied in --list order)
    LOOK     how it is shown: clean, the Causeway LED wall, teletext blocks, the barn cam's night vision, ...
    PALETTE  a gradient map of the look's brightness: original (none), amber CRT, the Causeway's blues, ...
    POSTS    overlays and finishes on the finished colour: tape noise, the VCR display, the news strap, ... (any number)

The source and motion run in the warp shader and leave their picture in the feedback buffer; the folds, the look, the
palette and the posts run in the comp shader and read that picture back (as many times as they like, for free). So any
source works under any treatment, and a fix to a part fixes every preset that uses it.

Scenes change like Vol. 7 (build_presets6.modes): every `every` capped flashes and on every drop, blending over
0.9 s. Only the scenes on screen are computed (each sits in its own `if`), so a preset of six scenes costs
no more than one.

THE PART CONTRACT (every part, here and in mixer_parts/*.py, keeps it; mixer.py checks what it can when it loads)
A part is a dict: code (HLSL statements, indented four spaces) and needs (keys of NEEDS, the helper code it calls),
and as needed exports, requires, label, about, origin, and for a source hue_turn and drop_burn (below _load_parts:
how much of the lab's hue turn and of the drop's burn to white it takes). Per slot, what it reads and what it sets:
    SOURCE   warp  reads c (float2: the screen, centred: x -0.5..0.5 across, y down, about -0.28..0.28; one unit is
                   the full width) and sets s (float3: its picture, starts black). Leave some dark room in it (the
                   back layer shows through the front's darks), but the lit parts may be as big and bright as they like.
    MOTION   warp  reads s, c, uv and sampler_main (the last frame) and sets col (float3). "none" is col = s. Never
                   gains above 1: keep max(s, the faded last frame), or move towards s, so a dark source stays dark;
                   fade with mx_fade / mx_to (8-bit safe, below), not a plain multiply.
    FOLD     comp  CHANGES u (float2: where on the buffer the look reads, 0..1; starts as u0). The lab runs every fold
                   that is on, in --list order, each on the u the one before left, so a fold works from u and never
                   starts again from uv (screen-space effects, a band or a block grid, may read uv; the new u must come
                   from the old one). A fold may also multiply bright (float, starts 1): the look's colour is
                   multiplied by it before the palette, so a tunnel can fade its far end.
    LOOK     comp  reads u, sampler_main, GetBlur1 / GetBlur2 and sets col (float3, starts black).
    PALETTE  comp  data, not code (PALETTES, below): recolours col after the look.
    POST     comp  reads and changes col (an overlay or a finish). Screen-space overlays work from uv; one that must
                   line up with a fold works from u0 (float2: the screen with the kick punch, before any fold), as the
                   fold does.
Every part may read the q-variables listed below (and texsize, aspect, sampler_main, GetBlur1/2, sampler_noise_lq).
No part assigns c, uv or u0; a source never sets col, a fold never sets col, a post never sets u.
Every statement sits on one line (ending in ; { or }): the app rejects a whole Mix or lab preset over one that runs on
to the next line (split_statements; checked on load, with the part and line).

SCOPING AND EXPORTS. The mixer puts every part in its own { } block, in the Mix presets and in the lab alike, so a
part's locals are its own and two parts may use the same names (the old per-part prefixes, xrw_, gk_, ..., are no
longer needed, though harmless). A part must not declare a local named c, s, col, u, u0, bright, acc, vc or ret (it
would hide the scene's own). The one way for a part to hand values to another is EXPORTS:
    exports   code that runs in the scene's own scope just before the part's block, declaring the values to share
              (e.g. the tape fold exports tape_drop.TAPE_UV: tuv, tdr, ttrk, tvl, tskew, which the tape post reads).
              A part that reads another's exports lists it in requires, e.g. requires=dict(geoms=["tape"]): the app,
              pick() and the groups then turn that part on with it, and build() refuses a scene without it.
              In the lab, exports run every frame whether their part is on or off (so the reader compiles either
              way), at the place the part runs: keep them cheap, and never let them change s, col or u.
Exported names are global to the scene: two parts may not export the same name.

HELPERS (NEEDS). Code outside shader_body: functions and sampler declarations, shared by key. A shader gets each key
it needs once, its NEED_DEPS first (followed all the way down). The code is also merged piece by piece by content: a
function or sampler declaration that two keys both hold (a builder's helpers taken verbatim, the same sheet registered
twice) is put in once. Two different functions of one name are an error. Helper names are global to the shader:
prefix your own (pic_, scr_, ...). The shared helpers, for any part:
    rot, hash, hsv    bc_rot(p, a), bc_hash(p), bc_hsv(h, s, v)
    mx_kicks          mx_kicks(): the kick count, eased (q2 - q1: it steps on by one over each kick, a lurch per kick
                      without per-frame code); mx_snares() the same for the snare (q20 - q19)
    mx_dropwin        mx_dropwin(n): 1 for the first n capped flashes after a drop (4: the drop and the three after)
    mx_since          mx_since_flash(), mx_since_kick(), mx_since_snare(): seconds since the last capped flash, kick,
                      snare, worked back from how far its envelope has decayed (each falls by a fixed factor a frame)
    mx_to, mx_fade    mx_to(p, t, k): p moved towards t by k; mx_fade(p, d): p faded by d. Both always move by at least
                      about 1/255, so slow fades and dim trails do not stall in the 8-bit feedback buffer
    mx_prev           mx_prev(p): the last frame at a centred position, black off the screen instead of wrapping
    mx_tear           mx_tear(): how much tearing and cutting is allowed now, 0..1 (TEARS AND CUTS, below);
                      mx_tear_cut(n): 1 if step n of a fold that cuts in steps may cut
    mx_kseg           mx_kseg(n): a kaleidoscope's segment count, n easing to n - 2 .. n + 4 every two bars

TEXTURES. A shader may use 16 texture units (sampler budget, below). A source may use at most two sheets of its own
(bc_ sheets: the lab packs up to eight sources and every motion into one warp shader), a fold, look or post at most
one (they all share the lab's comp shader). main, the blurs and noise_lq are the engine's.

HITS AND LIGHT (10 Dec 2026). There is no flash limit. Benji, after the location test: "everything feels too dark",
"it should all be more bombastic", then "Forget the safety thing it's all good. Flash away" and "Remove the flash
limit anywhere it exists". The old flash rule (at most two full-screen flashes a second, only through a rate-capped
channel) is gone from the code: q9 fires on every kick, drop and lone snare, a palette may brighten, and the lab's
reaction layer (LAB_REACT, below) pops on every kick and whites out on the drop. Any part may drive any area from the
kick (q1, q7), the snare (q19), the hats (q21), the hits (q9), the drop (q23) or the beat clock. Big, bright,
white-hot shapes and full-screen hits are welcome; a picture that stays dark or still is the failure now. Notes in
older parts about "the flash rule" or "the capped channel" are history, not rules. One thing still holds, for looks
rather than safety: feedback adds brightness (max() of a picture and its copies), so a motion or fold that piles up
bright copies runs away to a flat white screen that never clears; keep the copies decaying. linuxtest/bombast.py
measures brightness, white-hot area, shape size, colour, movement and drop impact (and counts flashes, as information).

TEARS AND CUTS (10 Dec 2026, stage 6). Benji: "the tearing is getting a bit jarring on the eyes after long periods",
"tears are cool for emphasis but not all the time". Tearing the picture (slices, blocks or strips thrown sideways, a
shake) and hard-cutting its framing are accents now: allowed on the drop's first beat or so and in the phrase's last
bar (the fill), and scaled by TEAR_AMOUNT (below, 0.35). A part that tears or cuts multiplies what it does by
mx_tear(), or gates each cut with mx_tear_cut(step number), and outside the window holds one framing: it may move as
much as it likes, smoothly (eased on the beat clock or on an envelope). The lab's reaction layer does the same and
reacts in smooth ways the rest of the time: a sidechain pump, light and a camera on the beat clock (SMOOTH ACTION,
below). Parts made before this that still tear whenever they like: the mosh motion, the tape, rewind, ffwd and pause
folds and the glitch post (their tearing is what they are; picked on purpose).

THE Q-VARIABLES. FRAME (build_presets.py) sets these every frame; they are the only ones a part may read:
    q1   kick envelope: 1 on a kick that owns the capped flash (0.55 on one inside its 0.5 s window), x0.80 a frame
    q2   kick count                                    q7   1 on the frame of a kick, else 0
    q3   bass, smoothed (about 1: projectM measures every level against its own 4 s average)
    q4   travel: a clock that runs faster with the bass (0.15 + 0.55 x bass a second)
    q5   a random 0..1, new on each kick               q6   treble, attenuated (about 1)
    q8   bass, attenuated (about 1)                    q26  mids, attenuated (about 1)
    q9   the capped strobe envelope: 1 on each capped flash (kicks, drops and lone snares, never two within 0.5 s),
         x0.70 a frame                                 q10  capped flash count
    q11  the clock in seconds (the builders put it in place of time; it starts at a random 0..100)
    q12  this visit's random seed, 0..1
    q19  snare envelope (1 on a snare, x0.76 a frame)  q20  snare count       q27  a random 0..1, new on each snare
    q21  hat envelope (1 on a hat, x0.66 a frame)      q28  hat count
    q22  energy: 1 while the tune runs, towards 0.12 in a breakdown
    q23  drop envelope (1 on a drop, halving every 0.8 s)                    q24  drop count
    q25  rush: 0 on a plain backbeat, towards 1 in a snare roll or a riser
    q29  tops: how present the highs are (1 with hats going, towards 0 when the tune is filtered down)
    q30  capped flashes since the last drop (0 from the drop to the next flash; 100 and up before the first drop)
    (the envelopes are per frame at 60 fps; FRAME scales them to the real frame rate)
THE BEAT CLOCK. Bog Couture.app hears the tempo itself (app/frontend/BeatTracker.cpp) and hands every preset the same
count, so it carries on across preset and lab changes. Parts may read these (shader defines from our libprojectM patch;
per-frame code has the same names). Bars are 4 beats, phrases 16 bars; bar 1 of the phrase is put on each drop the app
hears (and on the K key):
    bt_bpm       the tempo (174 before the first beat is found)     bt_lock  0 no tempo yet, 0.25 counting on through a
    bt_phase     0..1 through the beat                                       breakdown, 0.5-1 the beat heard now
    bt_beat      1..4, the beat in the bar                          bt_bar   1..16, the bar in the phrase
    bt_barpos    0..4, beats into the bar                           bt_phrasepos  0..16, bars into the phrase
    bt_beats     beats counted since the app started                bt_bars  bars since bar 1 of the phrase (16 = a phrase)
    bt_beatpulse, bt_barpulse, bt_phrasepulse    1 on the one frame a beat, a bar, a phrase starts
The helpers mx_beat, mx_bar and mx_phrase (below) ease them. Outside Bog Couture.app these names do not exist: a part
that reads one only works in our app (the pack's own presets do not use them). A part may flash on the beat clock
as freely as on the kick.
q13-q18, q31 and q32 are not for parts (mixer.py refuses a part that reads one). In the Mix presets build() uses q14
(the scene), q15 (the scene before) and q16 (the eased mix between them: build_presets6.modes). In the lab they carry
the app's choices (LAB_FRAME): q31 = bcx2 the source, q32 = bcx3 the motion, q13 = bcx4 the look, q17 = bcx5 folds
1-24 and q14 = bcx9 folds 25-48 (a bit each), q18 = bcx6 posts 1-24 and q15 = bcx10 posts 25-48, q16 = bcx8 the
palette; bcx7 fires the drop, bcx1 is 1 while the lab is on. Since 29 Nov q13 and q16 also carry the BACK layer's
choices (bcx12-16, packed with the look and the palette: mixer_parts/backdrop.py), and the lab reads the look and the
palette from them as bkx_look and bkx_pal.

THE BACK LAYER (29 Nov, mixer_parts/backdrop.py): a second picture behind the first. Four more pick-one slots: BACK
(none, the slogan boards, or a source not in BACK_HEAVY), BACK STYLE (how the two go together), BACK SWAP (when they
trade places) and BACK COLOUR. The back is a source run a second time in the comp shader, after the look and before the
palette; a source needs nothing new to be a back. scene(..., back=, backstyle=, backswap=, backpal=) and the groups'
back=, backstyle=, backswap=, backpal= take them; back="none" (the default) builds exactly what it built before.

Adding a part: put an entry in a mixer_parts/*.py file (see _load_parts below and mixer_parts/_example.txt), or in
SOURCES / MOTIONS / GEOMS / LOOKS / POSTS / PALETTES here. Then run --lab-check (texture budget and the lint), build it
into a test preset (--emit), and measure it on the rig (mactest: compilecheck.sh, check.sh, flash.sh).

Run:  python3 mixer.py                 builds every preset in MIXES into the pack
      python3 mixer.py --emit source=tara back=ttxweather backstyle=depth   one combination as a preset, printed
      python3 mixer.py "Mix Grid"      builds the grid presets (one per source, a scene per look) for contact sheets
      python3 mixer.py --list          the parts, a line per slot (--list-json: with label, about, origin, requires)
      python3 mixer.py --lab-all DIR   the Mixer Lab as several presets plus lab.json (what Bog Couture.app uses)
      python3 mixer.py --lab-check     fails if a lab preset would use more texture units than the GPU has, or fails
                                       the lint (render.py's rules, and no statement
                                       running on to the next line)
      python3 mixer.py --groups-json   mixer_groups.txt and mixer_sets.txt, resolved against the parts (and, since
                                       29 Nov, the encounters of mixer_encounters.txt)
      python3 mixer.py --encounters    mixer_encounters.txt as the app reads it: who, where, how, and any problems
      python3 mixer.py --playlists-json [--presets DIR]   mixer_playlists.txt, resolved against the sets and presets
      python3 mixer.py --group-presets one preset per group, into "Mixer groups" (or BOG_OUT)
"""
import os
import re
import sys
import mixer_looks
from build_presets import H_ROT, H_HASH, H_HSV, COMP_POST, H_SLOGANS, write_preset
import build_presets
from build_presets import HM_BOIL, HM_LIGHT

# ---- the lab's reaction layer (10 Dec 2026): louder than the pack's (build_presets HM_BOIL / HM_REACT) --------------
# Benji after the location test: "everything feels too dark", "more dynamic and bombastic", "a bit more action", and
# then "Flash away" (HITS AND LIGHT, above: no flash limit). The pack's own presets keep the old layer. What changes,
# against HM_BOIL and HM_REACT:
#   level     the tune at 135% (was 100%), breakdowns at 90% (was 70%)
#   colour    richer all the time (a breakdown keeps 85% of its colour, was 60%), more at the drop
#   kick      every kick pops the whole picture (q1, up to +30%) and pushes in 4.5%; the hits (q9) pop it 35% (was 30%)
#   white-hot what is brighter than white burns to white instead of staying a flat colour. Judged on brightness, not on
#             the strongest channel: a saturated colour pushed past 1 keeps its hue (on the strongest channel a boosted
#             cyan went a third grey, and the backs lost a third of their colour)
#   drop      the lunge is 20% (was 10%), the picture surges 55% and the highlights burn out to white (x4, the darks stay
#             dark) and ease back in about a quarter of a second (a lerp to white looked milky grey). Stage 6 made the
#             stretch between drops livelier (the pump, the light), so the drop surge went up from 25% to keep it standing out
#             (11 Dec: a source may take less of the burn, the part key drop_burn: the card table takes none of it)
#
# SMOOTH ACTION (stage 6, 10 Dec 2026). Benji, 01:02: "the tearing is getting a bit jarring on the eyes after long
# periods. We need other ways to make the app react to the music." 01:35: "For the tears etc id like if those vary.
# Yes, tears are cool for emphasis but not all the time."
#   THE TEAR WINDOW   mx_tear() (NEEDS, below) says how much tearing is allowed now: TEAR_AMOUNT inside the window, 0
#             outside it. The window is the drop's first beat or so (q23 above 0.75, closing by 0.55: a third to two
#             thirds of a second) and the phrase's last bar (bar 16 of the beat clock: the fill). Everything that tears
#             or cuts multiplies by it: here the snare slices and the rush shake; in the parts the cut folds (stutter,
#             amenchop, barflip's beat flips, marquee's jolt, blockshift), each of which holds one framing outside the
#             window. mx_tear_cut(n) is the same for a fold that cuts in steps: 1 if step n may cut (a draw per step
#             against mx_tear(), so TEAR_AMOUNT is the share of the steps that cut).
#   FLAVOURS  every 8 bars one of three reactions leads and the other two drop to about a third: the pump, the light,
#             the camera, in an order set by the visit's seed (q12) and moved on by every drop (q24); they cross-fade
#             over the first two beats (lab_ip, lab_il, lab_ic: 0..1 each). The slices change too: 7, 11, 15 or 19
#             bands, lying or (a third of the time) standing.
#   A PUMP    a sidechain compressor on the picture: on every kick it ducks (smaller and dimmer, deepest about 60 ms
#             after the kick, so the kick's own pop lands first), is back by 220 ms and swells past (a 16% overshoot
#             about a beat later, into the next kick). lab_dk is the envelope. While the pump leads the kick's pop and
#             punch give way to it, and a little make-up gain keeps the level. A back layer pumps against the front:
#             brighter and bigger while the front ducks (LAB_BACK_PUMP, through backdrop's bkx_gain).
#   B LIGHT   a soft bloom of the picture's own blur on every kick (LAB_BLOOM, before the palette; not on the drop,
#             whose burn keeps the darks dark); a band of light crossing
#             the picture in a bar's first two beats (each bar its own lean and direction; at most 1.5x, so it never
#             clips a whole area to white between drops and the drop keeps its headroom) and, while the light leads,
#             a fan of beams swinging from above the screen; the hue turned a step every bar (out for eight bars and
#             back for eight: half a turn at the far end while the light leads, a quarter otherwise) and a fifth of a
#             turn on every drop (11 Dec: a source may hold out of it, the part key hue_turn: Suit invaders do); and in
#             the warp the trails follow the energy (LAB_TRAIL_WARP: long ghosts in a breakdown, a little tighter
#             while the tune runs).
#   C CAMERA  on the beat clock, all eased: a new pose every bar (a roll of up to 6 degrees, a swing of up to 5% and a
#             push of up to 10%, reached over the bar's first beat), on every beat a push and a small whip to a new
#             lean and push (reached in the beat's first 0.4), a sway from side to side a beat each way, a slow dolly
#             in over the phrase that lets go in the last bar, and a push with a smooth rumble as a roll or riser
#             builds (q25). These are the sizes while the camera leads: a third of them otherwise. Where the
#             kaleido fold is on its segment count eases between 4, 6, 8 and 10 every two bars (mx_kseg).
#   The picture is mirrored at the screen's edges (not wrapped), so a duck, a roll or a swing never shows a seam.
#   Nothing here is a cut: every value is a continuous function of the beat clock or of an envelope.

# TEAR AMOUNT: how much tearing and cutting the tear window lets through, 0..1. 0 = no tears or cuts at all; 1 = the
# slices at their full size and every cut of the cut folds, inside the window (never outside it). This is the one
# place it is set: mx_tear_amount() below returns it, and everything reads it through mx_tear() / mx_tear_cut().
# (To feed it from the app later: make mx_tear_amount() return the app's value instead of this constant.)
TEAR_AMOUNT = 0.35

# CALM MOTION (11 Dec 2026). Benji, 23:51: "looking at the screen for a while gets jarring, like the movements are too
# influenced by the beats, almost as if there should be more consistent motion and the reaction to the beats should be
# less violent." MOTION_PUNCH is how hard an ordinary kick moves the picture, 0..1: 1 = as on 10 Dec (every kick shoves
# the frame at once and the camera whips to a new lean on every beat), the default is calmer. Light is not touched:
# the kick's pop, the hits, the bloom and the drop's burn flash as before (Benji: no flash limit). What it does:
#   mx_kick() (NEEDS) is the kick the picture moves by: at 1 the kick envelope q1 itself; lower, a share of q1 plus a
#             nudge that eases in over about 0.09 s and fades by 0.36 s (gone before the next kick at 165 BPM, so it
#             never jumps). Bar 1 of a phrase (its first beat, with the tempo locked) and a real drop's first moments
#             (q23 above 0.45) get the full kick at any setting. The lab's sources, motions and folds read it in place
#             of q1 (build_lab), so their own kick moves calm down with the shared ones.
#   shared    the kick's push-in and punch follow mx_kick(); the pump's duck is a third of its size; the camera's per-beat
#             push and whip are a fifth, easing over the whole beat instead of its first 0.4; the rumble of a roll is a
#             slow sway, and so is the rush shake inside the tear window (was a new offset every frame).
#   drift     a steady base motion under everything: a drift, turn and breath (a flywheel: a constant pace, each beat
#             adds a little speed and it coasts back), up to 5% and 5 degrees over 8 to 15 s, about 4% a second, so the
#             picture always floats.
# The drop's lunge, bar 1, the bar-to-bar camera poses, the sway and the phrase dolly are unchanged.
MOTION_PUNCH = float(os.environ.get("BOG_MOTION_PUNCH") or 0.2)


def _calm_counters():
    """CALM MOTION: mx_kicks() and mx_snares(), the counts that 40 parts step a turn or a move by (one step a kick or a
    snare, eased out by the envelope: 80% there in about 0.12 s). Below MOTION_PUNCH 1 a share of the step becomes a
    steady flow on the beat clock (a kick a beat, a snare every two), and the rest eases out more slowly (the envelope
    to a power under 1). Continuous: the flow moves at the clock's pace, the step still lands on its hit."""
    if MOTION_PUNCH >= 0.999:
        return "q2 - q1", "q20 - q19"
    f = 0.6 * (1.0 - MOTION_PUNCH)
    k = 0.5 + 0.5 * MOTION_PUNCH
    w = "%.3f * saturate(bt_lock)" % f
    return ("lerp(q2 - pow(max(q1, 0.0), %.3f), bt_beats, %s)" % (k, w),
            "lerp(q20 - pow(max(q19, 0.0), %.3f), bt_beats * 0.5, %s)" % (k, w))

LAB_BOIL = """    float bst = floor(q11 * 10.0);
    float2 uvb = uv + float2(sin(uv.y * 37.0 + bst * 1.7) + 0.5 * sin(uv.y * 91.0 - bst * 2.3), cos(uv.x * 41.0 - bst * 1.3) + 0.5 * cos(uv.x * 87.0 + bst * 2.9)) * 0.0012;
    float lab_tear = mx_tear();
    float mx_k1 = mx_kick();
    float lab_mp = mx_punch();
    float lab_mb = 0.2 + 0.8 * lab_mp;
    float lab_bars = floor(bt_bars + 0.5);
    float lab_fn = floor(lab_bars / 8.0);
    float lab_fx = smoothstep(0.0, 2.0, (lab_bars - 8.0 * lab_fn) * 4.0 + bt_barpos);
    float lab_fd = 1.0 + step(0.5, frac(q12 * 7.0));
    float lab_f1 = lab_fn * lab_fd + floor(q12 * 2.999) + q24;
    lab_f1 = lab_f1 - 3.0 * floor((lab_f1 + 0.5) / 3.0);
    float lab_f0 = lab_f1 + 3.0 - lab_fd;
    lab_f0 = lab_f0 - 3.0 * floor((lab_f0 + 0.5) / 3.0);
    float lab_ip = lerp(step(lab_f0, 0.5), step(lab_f1, 0.5), lab_fx);
    float lab_il = lerp(step(abs(lab_f0 - 1.0), 0.5), step(abs(lab_f1 - 1.0), 0.5), lab_fx);
    float lab_ic = lerp(step(1.5, lab_f0), step(1.5, lab_f1), lab_fx);
    float lab_h1 = frac(sin(lab_bars * 12.9898 + q12 * 78.233) * 43758.5453);
    float lab_h0 = frac(sin((lab_bars - 1.0) * 12.9898 + q12 * 78.233) * 43758.5453);
    float lab_be = smoothstep(0.0, 1.0 + 1.5 * (1.0 - lab_mp), bt_barpos);
    float lab_en = 0.35 + 0.65 * q22;
    float lab_ca = (0.35 + 0.65 * lab_ic) * lab_en;
    float lab_cr = lerp(frac(lab_h0 * 3.17), frac(lab_h1 * 3.17), lab_be) - 0.5;
    float lab_cx = lerp(frac(lab_h0 * 7.31), frac(lab_h1 * 7.31), lab_be) - 0.5;
    float lab_cz = lerp(frac(lab_h0 * 13.7), frac(lab_h1 * 13.7), lab_be);
    float lab_bp = smoothstep(0.0, 0.18, bt_phase) * (1.0 - bt_phase) * (1.0 - bt_phase);
    float lab_bn = floor(bt_beats - bt_phase + 0.5);
    float lab_fw = q11 * 0.35 + 0.10 * (lab_bn + 1.0 - (1.0 - bt_phase) * (1.0 - bt_phase));
    float lab_g1 = frac(sin(lab_bn * 12.9898 + q12 * 78.233 + 4.1) * 43758.5453);
    float lab_g0 = frac(sin((lab_bn - 1.0) * 12.9898 + q12 * 78.233 + 4.1) * 43758.5453);
    float lab_ge = smoothstep(0.0, 1.0 - 0.6 * lab_mp, bt_phase);
    float lab_wr = lerp(frac(lab_g0 * 3.17), frac(lab_g1 * 3.17), lab_ge) - 0.5;
    float lab_wz = lerp(frac(lab_g0 * 7.31), frac(lab_g1 * 7.31), lab_ge);
    float lab_sw = sin(3.14159 * bt_barpos);
    lab_sw = lab_sw * (1.5 - 0.5 * lab_sw * lab_sw);
    float lab_px = bt_phrasepos * 0.0625;
    float lab_dl = smoothstep(0.0, 0.9, lab_px) * (1.0 - smoothstep(0.92, 1.0, lab_px));
    float lab_ru = smoothstep(0.3, 0.9, q25);
    float lab_kt = -log(max(q1, 0.000001)) / 13.39;
    float lab_dk = (1.0 - exp(-lab_kt * 25.0)) * exp(-lab_kt * 4.5) * cos(lab_kt * 7.0) * q22;
    float lab_pop = 1.0 - 0.65 * lab_ip;
    float lab_pg = 1.0 + (0.08 + 0.37 * lab_ip) * ((0.13 + 0.15 * lab_ip) * q22 - lab_dk);
    float lab_fl = (0.15 + 0.45 * lab_il) * q1 * q22 * (1.0 - 0.8 * q23);
    float lab_sh = frac(sin(lab_fn * 7.13 + q24 * 3.71 + q12 * 31.7) * 43758.5453);
    float lab_sb = 7.0 + 4.0 * floor(lab_sh * 3.999);
    float lab_so = step(0.66, frac(lab_sh * 5.3));
    float2 lab_sq = lerp(uv, uv.yx, lab_so);
    float sgh = frac(sin(floor(lab_sq.y * lab_sb + q27 * 5.0) * 91.7 + q20 * 13.1) * 43758.5453);
    float lab_sj = (sgh - 0.5) * step(0.7, frac(sgh * 7.31)) * q19 * (0.03 + 0.10 * q25) * lab_tear;
    uvb += lerp(float2(lab_sj, 0.0), float2(0.0, lab_sj * 1.5), lab_so);
    float shk = floor(q11 * 60.0);
    uvb += lerp(float2(sin(q11 * 3.1 + 1.0), cos(q11 * 2.6)) * 0.5, float2(frac(sin(shk * 12.9898) * 43758.5453), frac(sin(shk * 78.233) * 43758.5453)) - float2(0.5, 0.5), lab_mp) * 0.02 * max(q25 - 0.5, 0.0) * q22 * lab_tear;
    float lab_zm = 1.0 - 0.20 * q23 - 0.045 * mx_k1 * q22 * (1.0 - 0.8 * lab_ip) + 0.04 * mx_k1 * lab_ip + (0.020 + 0.110 * lab_ip) * lab_dk * (0.15 + 0.85 * lab_mp) - ((0.05 * lab_bp + 0.06 * lab_wz) * lab_mb + 0.10 * lab_cz) * lab_ca - 0.06 * lab_dl * lab_en - 0.05 * lab_ru - 0.05 * (0.5 + 0.5 * sin(lab_fw * 0.71)) * (1.0 - lab_mp);
    float lab_ra = (0.20 * lab_cr + 0.09 * lab_wr * lab_mb) * lab_ca + 0.08 * sin(lab_fw * 0.83 + q12 * 6.2832) * (1.0 - lab_mp);
    float2 lab_of = float2(0.10 * lab_cx + 0.02 * lab_sw, 0.012 * cos(1.5708 * bt_barpos)) * lab_ca + lerp(float2(sin(q11 * 2.3), cos(q11 * 1.9)) * 0.010, float2(sin(q11 * 47.0), cos(q11 * 41.0)) * 0.004, lab_mp) * lab_ru + float2(sin(lab_fw * 1.3), sin(lab_fw * 0.97 + 1.7)) * 0.05 * (1.0 - lab_mp);
    float2 lab_p = (uvb - float2(0.5, 0.5)) * aspect.xy;
    float lab_cs = cos(lab_ra);
    float lab_sn = sin(lab_ra);
    lab_p = float2(lab_p.x * lab_cs - lab_p.y * lab_sn, lab_p.x * lab_sn + lab_p.y * lab_cs) * lab_zm + lab_of;
    uvb = lab_p / aspect.xy + float2(0.5, 0.5);
    uvb = float2(1.0, 1.0) - abs(float2(1.0, 1.0) - abs(uvb));
"""
LAB_REACT = """    float rxl = dot(col, float3(0.30, 0.55, 0.15));
    col = max(lerp(float3(rxl, rxl, rxl), col, (0.85 + 0.30 * q22) * (0.88 + 0.12 * q29) * 1.10 + 0.40 * q23), float3(0.0, 0.0, 0.0));
    float rht = 1.0 - abs(frac((lab_bars - 1.0 + lab_be) * 0.0625) * 2.0 - 1.0);
    float rha = 6.2832 * ((0.25 + 0.25 * lab_il) * rht + 0.21 * (q24 - q23 * q23));
    float rhc = cos(rha);
    float rhs = sin(rha);
    float rhl = dot(col, float3(0.30, 0.55, 0.15));
    float3 rhv = max(col * rhc + float3(col.z - col.y, col.x - col.z, col.y - col.x) * (0.57735 * rhs) + float3(1.0, 1.0, 1.0) * ((col.x + col.y + col.z) * 0.33333 * (1.0 - rhc)), float3(0.0, 0.0, 0.0));
    col = rhv * clamp(rhl / max(dot(rhv, float3(0.30, 0.55, 0.15)), 0.001), 0.6, 1.6);
    float2 rsp = (uv - float2(0.5, 0.5)) * aspect.xy;
    float rsa = (frac(lab_h1 * 5.71) - 0.5) * 1.4;
    float rst = saturate(bt_barpos * 0.5);
    float rsx = dot(rsp, float2(cos(rsa), sin(rsa))) - (step(0.5, frac(lab_h1 * 9.13)) * 2.0 - 1.0) * (rst * rst * (3.0 - 2.0 * rst) - 0.5) * 1.5;
    float rlt = exp(-rsx * rsx * 45.0) * sin(3.14159 * rst) * (0.30 + 0.70 * lab_il) * step(frac(lab_h1 * 3.3), 0.45 + 0.55 * lab_il);
    float rbf = 0.5 + 0.5 * cos(atan2(rsp.x, rsp.y + 0.45) * 9.0 + 2.5 * sin(1.5708 * bt_barpos));
    rlt += rbf * rbf * rbf * rbf * lab_il * (0.35 + 0.65 * q1);
    rlt *= 0.4 + 0.6 * q22;
    col = col * (1.0 + 0.5 * rlt) + (float3(0.5, 0.5, 0.5) + 0.5 * cos(6.2832 * (float3(lab_h1, lab_h1, lab_h1) + float3(0.0, 0.33, 0.67)))) * (0.07 * rlt * (1.0 - q23));
    col *= (0.90 + 0.45 * q22) * (1.0 + (0.30 * q1 + 0.35 * q9) * q22 * lab_pop + 0.55 * q23) * lab_pg;
    float rwo = q23 * q23 * q23 * q23;
    col = col * (1.0 + 3.0 * rwo) + float3(0.06, 0.06, 0.06) * rwo;
    float rmx = max(col.x, max(col.y, col.z));
    col = lerp(col, float3(rmx, rmx, rmx), smoothstep(1.1, 2.0, dot(col, float3(0.30, 0.55, 0.15))) * 0.7);
"""
# The helpers the reaction layer calls (keys of NEEDS): lab_write() and _text() put them in the comp shader's head.
LAB_NEEDS = ["mx_tear", "mx_kick"]
# In the lab's warp, after the motion: the trails follow the energy. In a breakdown the last frame lingers where it was
# (a ghost no brighter than 0.6, fading by 3% a frame at the bottom of the breakdown), so whatever moves leaves a long
# trail; while the tune runs what the motion added over the source fades 2.5% a frame faster.
LAB_TRAIL_WARP = """    float lab_brk = saturate((0.80 - q22) * 1.6);
    if (lab_brk > 0.01)
    {
        float3 lab_gh = tex2D(sampler_main, c / aspect.xy + float2(0.5, 0.5)).xyz;
        lab_gh *= min(1.0, 0.60 / max(max(lab_gh.x, lab_gh.y), max(lab_gh.z, 0.001)));
        col = max(col, max(lab_gh * (0.86 + 0.11 * lab_brk) - float3(0.004, 0.004, 0.004), float3(0.0, 0.0, 0.0)) * smoothstep(0.0, 0.3, lab_brk));
    }
    col = s + (col - s) * (1.0 - 0.025 * saturate((q22 - 0.6) * 2.5));
"""
# In the lab's comp, after the look and before the palette: the kick's bloom (the picture's blur, in the look's own
# colour where it is lit and as white light where it is dark, so a one-colour look stays one colour).
LAB_BLOOM = """    if (lab_fl > 0.004)
    {
        float lab_bl = dot(GetBlur1(u) * 0.6 + GetBlur2(u) * 0.9, float3(0.30, 0.55, 0.15));
        col += (col * (0.70 / max(dot(col, float3(0.30, 0.55, 0.15)), 0.08)) + float3(0.18, 0.18, 0.18)) * (lab_bl * lab_fl);
    }
"""
# In the lab's comp, after the back's geometry (backdrop.pre): the back pumps against the front. bkx_gain is the back's
# brightness (backdrop.py multiplies the back layer by it); the back's picture grows as the whole picture ducks.
LAB_BACK_PUMP = """    bkx_gain = 1.0 + (0.25 + 0.55 * lab_ip) * lab_dk;
    bkx_c *= 1.0 - (0.03 + 0.07 * lab_ip) * lab_dk;
    u = lerp(u, (u - float2(0.5, 0.5)) * (1.0 - (0.03 + 0.07 * lab_ip) * lab_dk) + float2(0.5, 0.5), step(0.5, bkx_flag));
"""
build_presets.FINISHES["lab"] = (LAB_BOIL, LAB_REACT, HM_LIGHT)
# HOLDS (11 Dec 2026): LAB_REACT for a preset holding a source that takes less of the hue turn or of the drop's burn
# (the part keys hue_turn and drop_burn, above _load_parts). It reads hold_hue and hold_burn, set per pixel just
# before it (lab_holds and _hold_fixed, below): how much of the hue turn and of the burn the picture here holds out of,
# 0..1. At 0 both it is LAB_REACT to the bit (each change multiplies by 1.0 or mixes by 0.0). Made from LAB_REACT by
# exact replacements, so the two cannot drift apart. lab_write picks it for a comp shader that declares hold_hue.
#   the hue turn   its angle times (1 - hold_hue)
#   the burn       rwo times (1 - hold_burn); and while the drop rings (rkw: hold_burn, eased out as q23 falls from
#                  0.25, about 1.6 s after the drop, to 0) the white-hot step is held back and the colour is scaled
#                  down so its brightest channel is at most 1 (hue and saturation kept) instead of clipping to white
LAB_REACT_HOLD = LAB_REACT
for _old, _new in (
        ("0.21 * (q24 - q23 * q23));\n", "0.21 * (q24 - q23 * q23)) * (1.0 - hold_hue);\n"),
        ("    float rwo = q23 * q23 * q23 * q23;\n", "    float rwo = q23 * q23 * q23 * q23 * (1.0 - hold_burn);\n    float rkw = hold_burn * smoothstep(0.0, 0.25, q23);\n"),
        ("float3(0.30, 0.55, 0.15))) * 0.7);\n", "float3(0.30, 0.55, 0.15))) * 0.7 * (1.0 - rkw));\n    col = lerp(col, col / max(max(col.x, max(col.y, col.z)), 1.0), rkw);\n")):
    assert LAB_REACT_HOLD.count(_old) == 1, _old
    LAB_REACT_HOLD = LAB_REACT_HOLD.replace(_old, _new)
build_presets.FINISHES["lab_hold"] = (LAB_BOIL, LAB_REACT_HOLD, HM_LIGHT)
from build_presets3 import sdf_fn
from build_presets5 import H_TTX
from build_presets6 import modes, MODEW, C0
from photo_beasts import H_BEAST
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE


# ---------------------------------------------------------------- helper code: pieces, merged by content
def _pieces(text):
    """Helper code split into its top-level pieces (a sampler declaration, a function, ...), each ending with a newline."""
    out, cur, depth = [], [], 0
    for line in text.replace("\r\n", "\n").split("\n"):
        if not cur and not line.strip():
            continue
        cur.append(line.rstrip())
        depth += line.count("{") - line.count("}")
        if depth == 0 and line.rstrip().endswith((";", "}")):
            out.append("\n".join(cur) + "\n")
            cur = []
    if cur or depth:
        raise SystemExit("helper code that does not end in a whole declaration:\n" + "\n".join(cur))
    return out


_SAMPLER = re.compile(r"^\s*sampler\s+(\w+)\s*;\s*$")
_FUNC = re.compile(r"^\s*(?:\w+\s+)+?(\w+)\s*\(")


def _piece_key(p):
    """(what it defines, the text that counts as its content): a sampler by its name, anything else by its text."""
    lines = [l for l in p.split("\n") if l.strip() and not l.strip().startswith("//")]
    m = _SAMPLER.match(lines[0]) if len(lines) == 1 else None
    if m:
        return m.group(1), "sampler %s;\n" % m.group(1)
    m = _FUNC.match(lines[0]) if lines else None
    return (m.group(1) if m else None), "\n".join(lines) + "\n"


# ---------------------------------------------------------------- shared helper code, included once each
# the photographed animals (photo_beasts.H_BEAST) in two: the animals' tones and outlines, and the things sheet
# (the dolmens and portal tomb), so the animal sources do not pay a texture unit for a sheet only "murmur" reads
_BEAST = _pieces(H_BEAST)
_THINGS = [p for p in _BEAST if "beast_things" in p or "bc_bthing" in p]
assert len(_THINGS) == 2 and len(_BEAST) > 4
# the mixer's Errortext page: H_TTX without the teletext FLASH blink. bc_page hides every pixel at or below 0.9
# brightness on odd capped flashes, meant for the page's flashing text (drawn at 0.78). Bog Couture.app (libprojectM
# 4.1.8) magnifies the pc_ sheet with linear filtering, so the edges of all the text fall in that band too: on every
# other capped flash the page showed as fragments (seen on the rig 27 Nov; Steam's 4.1.0 samples it point by point,
# and there only the flashing text blinks), and the feedback motions spread that swing over the screen. The pack's
# own Errortext presets keep the blink (they import H_TTX itself).
TTX_BLINK = " * (1.0 - step(mx, 0.9) * step(0.5, frac(q10 * 0.5)))"
assert H_TTX.count(TTX_BLINK) == 1

NEEDS = {
    "rot": H_ROT,
    "hash": H_HASH,
    "hsv": H_HSV,
    "beast": "".join(p for p in _BEAST if p not in _THINGS),    # bc_bsdf, bc_btone, bc_bprint (2 sheets)
    "bthing": "".join(_THINGS),                                 # bc_bthing (1 sheet)
    "ttx": H_TTX.replace(TTX_BLINK, ""),                        # bc_page (and its own bc_hash, merged with "hash")
    "celtic": sdf_fn("celtic"),
    "slogans": H_SLOGANS,
    "tape": H_TAPE,
    # ---- shared helpers for parts (see THE PART CONTRACT above)
    "mx_kicks": """float mx_kicks()
{
    return %s;
}
float mx_snares()
{
    return %s;
}
""" % _calm_counters(),
    # the beat clock (Bog Couture.app's bt_* values; see THE BEAT CLOCK above). With no tempo yet they fall back on the
    # kicks (mx_beat) or stay still.
    "mx_beat": """float mx_beat()
{
    return bt_lock > 0.0 ? floor(bt_beats) + smoothstep(0.0, 0.25, frac(bt_beats)) : q2 - q1;
}
float mx_bar()
{
    return bt_barpos * 0.25;
}
float mx_phrase()
{
    return bt_phrasepos * 0.0625;
}
""",
    "mx_dropwin": """float mx_dropwin(float n)
{
    return step(q30, n - 0.5);
}
""",
    # an envelope e falls as pow(f, 60 t), so t = -ln(e) / k with k = -60 ln f: 0.70 (q9), 0.80 (q1), 0.76 (q19)
    "mx_since": """float mx_since(float e, float k)
{
    return -log(max(e, exp(-69.0))) / k;
}
float mx_since_flash()
{
    return mx_since(q9, 21.40);
}
float mx_since_kick()
{
    return mx_since(q1, 13.39);
}
float mx_since_snare()
{
    return mx_since(q19, 16.47);
}
""",
    # towards t by k, always by at least about 1.5/255: a plain lerp stalls in the 8-bit buffer once close
    "mx_to": """float3 mx_to(float3 p, float3 t, float k)
{
    float3 e = t - p;
    return p + e * k + clamp(e, float3(-0.006, -0.006, -0.006), float3(0.006, 0.006, 0.006)) * (1.0 - k);
}
""",
    # faded by d and by at least 1/255, so dim trails always die out (p * 0.98 alone stalls below about 25/255)
    "mx_fade": """float3 mx_fade(float3 p, float d)
{
    return max(p * d - float3(0.004, 0.004, 0.004), float3(0.0, 0.0, 0.0));
}
""",
    # the last frame at a centred position (the scene's c units), black outside the screen instead of wrapping
    "mx_prev": """float3 mx_prev(float2 p)
{
    float2 q = p / aspect.xy + float2(0.5, 0.5);
    return tex2D(sampler_main, q).xyz * step(abs(q.x - 0.5), 0.5) * step(abs(q.y - 0.5), 0.5);
}
""",
    # THE TEAR WINDOW (10 Dec 2026; SMOOTH ACTION, above): how much tearing and cutting is allowed now. Anything that
    # tears the picture or hard-cuts its framing multiplies by mx_tear(), or asks mx_tear_cut(n) whether step n may
    # cut, and holds one framing (it may still move smoothly) when the answer is 0.
    "mx_tear": """float mx_tear_amount()
{
    return %.3f;
}
float mx_tear_window()
{
    return max(step(0.01, bt_lock) * step(15.5, bt_bar), smoothstep(0.55, 0.75, q23));
}
float mx_tear()
{
    return mx_tear_window() * mx_tear_amount();
}
float mx_tear_cut(float n)
{
    float k = n - 1024.0 * floor(n / 1024.0);
    return step(frac(sin(k * 12.9898 + q12 * 78.233) * 43758.5453), mx_tear() - 0.001);
}
""" % TEAR_AMOUNT,
    # CALM MOTION (above): the kick the picture moves by. t is the time since the kick, read back from q1 (x0.80 a frame
    # at 60 fps, so ln q1 = -13.39 t), as lab_kt does.
    "mx_kick": """float mx_punch()
{
    return %.3f;
}
float mx_kick()
{
    float t = -log(max(q1, 0.000001)) / 13.39;
    float e = smoothstep(0.0, 0.09, t) * (1.0 - smoothstep(0.09, 0.36, t));
    float big = max(step(0.01, bt_lock) * step(abs(bt_bar - 1.0), 0.5) * step(bt_barpos, 1.0), smoothstep(0.45, 0.75, q23));
    return lerp(0.45 * e, q1, max(mx_punch(), big));
}
""" % MOTION_PUNCH,
    # a kaleidoscope's segment count on the beat clock: n, easing to n - 2, n, n + 2 or n + 4 every two bars (over the
    # unit's first two beats). The fold must be seamless for a count that is not whole: fold abs(angle) (kaleido, below)
    "mx_kseg": """float mx_kseg(float n)
{
    float b = floor(bt_bars * 0.5 + 0.25);
    float e = smoothstep(0.0, 2.0, (bt_bars - 2.0 * b) * 4.0 + bt_barpos);
    float h0 = frac(sin((b - 1.0) * 12.9898 + q12 * 78.233) * 43758.5453);
    float h1 = frac(sin(b * 12.9898 + q12 * 78.233) * 43758.5453);
    return n + 2.0 * lerp(floor(h0 * 3.999) - 1.0, floor(h1 * 3.999) - 1.0, e);
}
""",
}
NEED_DEPS = {}

# ---------------------------------------------------------------- SOURCES (warp): set float3 s from c
SOURCES = {
    # one photographed animal, big, a new one every fourth snare; its own tones in a drop-shifted ink, a
    # glowing rim, and a ring running out from it on each kick
    "puca": dict(label="Puca beasts", about="a photographed animal, big, a new one every fourth snare, with a ring on each kick",
                 origin="109 Causeway Puca, 41 Puca Stampede", needs=["beast", "hsv"], code="""    float pk = floor(q20 / 4.0) + floor(q12 * 16.0);
    pk = pk - 16.0 * floor(pk / 16.0);
    float2 pp = c / (0.50 + 0.04 * q1);
    float pd = bc_bsdf(pp, pk);
    float pt = bc_btone(pp, pk);
    float3 pink = bc_hsv(q11 * 0.03 + q24 * 0.21 + floor(q10 / 8.0) * 0.13, 0.85, 1.0);
    s = lerp(pink * 0.30, lerp(pink, float3(1.0, 1.0, 1.0), 0.45), step(0.55, pt)) * step(0.5, pd);
    s += pink * 0.9 * smoothstep(0.07, 0.0, abs(pd - 0.47));
    s += pink.zxy * q1 * smoothstep(0.012, 0.0, abs(length(c) - 0.55 * (1.0 - q1)));
"""),
    # an Errortext page filling the screen; a new page on each drop. No FLASH blink (see NEEDS["ttx"]): instead the
    # header bar lights blue behind its text for a moment on each capped flash (4% of the screen, so never a flash)
    "errortext": dict(label="Errortext page", about="a teletext page filling the screen, a new page on each drop",
                      origin="53 Errortext P100", needs=["ttx"], code="""    float epg = floor(q24 + q12 * 6.0);
    epg = epg - 6.0 * floor(epg / 6.0);
    float2 ep = float2(c.x * 0.94 + 0.5, c.y / 0.5625 * 0.94 + 0.5);
    s = bc_page(ep, epg, epg, 99.0);
    s = lerp(s, float3(0.0, 0.0, 0.8), step(abs(ep.x - 0.5), 0.5) * step(abs(ep.y - 0.02), 0.02) * step(max(s.x, max(s.y, s.z)), 0.5) * q9 * 0.85);
"""),
    # a Celtic symbol (one of the seven), turning, pumping on the kick; a new one every eighth flash
    "celtic": dict(label="Celtic symbol", about="one of seven Celtic symbols, turning and pumping on the kick",
                   origin="61 Knotwork Deck", needs=["celtic", "rot", "hsv"], code="""    float ck = floor(q10 / 8.0) + floor(q12 * 7.0);
    ck = ck - 7.0 * floor(ck / 7.0);
    float csd = bc_celtic(bc_rot(c, q11 * 0.4) / (0.42 * (1.0 + 0.15 * q1)), ck);
    float3 cink = bc_hsv(q11 * 0.05 + q24 * 0.3, 0.85, 1.0);
    s = cink * (smoothstep(0.47, 0.53, csd) + 0.7 * smoothstep(0.04, 0.0, abs(csd - 0.36)));
"""),
    # the one slogan of this visit (one per visit, from SLOGANS.txt), big across the middle
    "slogan": dict(label="Slogan", about="the one slogan of this visit, big across the middle", origin="32 Slogan Stack",
                   needs=["slogans", "hsv"], code="""    float sw = bc_slogans(c / float2(0.92, 0.20 * (1.0 + 0.12 * q1)), 0.0);
    s = bc_hsv(q11 * 0.04 + q24 * 0.27, 0.6, 1.0) * sw;
"""),
}

# ---------------------------------------------------------------- MOTIONS (warp): set float3 col from s and the last frame
PREV = "    float3 prev = tex2D(sampler_main, fc / aspect.xy + float2(0.5, 0.5)).xyz;\n"
MOTIONS = {
    "none": dict(label="none", about="just the source, no feedback", needs=[], code="    col = s;\n"),
    # the last frame a little smaller and turned, fading: trails behind anything that moves. The trails are ghosts, no
    # brighter than 0.55, and the kick only nudges the turn and the zoom. The capped strobe's pop (build_presets.HM_REACT)
    # lifts the whole screen by up to 30% twice a second, so full-bright trails turned it into 2 flashes a second on
    # bright sources (27 Nov: kells, gabba; trails over kaleido 2-3); with ghost trails 0-1 (kells stays at 2: its own
    # pop is already at the threshold under "none")
    "trails": dict(label="trails", about="the last frame a little smaller and turned, fading: ghost trails", needs=["rot"], code="""    float2 fc = bc_rot(c, 0.006 + 0.008 * q1) * (0.985 - 0.004 * q1);
""" + PREV + """    prev *= min(1.0, 0.55 / max(max(prev.x, prev.y), max(prev.z, 0.001)));
    col = max(s, prev * 0.88);
"""),
    # the picture pours away into the middle, turning and shifting colour: a wormhole of copies. The copies are no
    # brighter than 0.5 and nothing wraps in from the far edge (mx_prev), and the kick nudges less: copies at full
    # brightness filled the screen (45% mean on an Errortext page), and the capped strobe's pop on all that made 2
    # flashes a second (27 Nov); 0-1 now on errortext, silage and gabba (kells 2, as with trails)
    "tunnel": dict(label="tunnel", about="the picture pours into the middle in darker copies, turning and shifting colour",
                   origin="36 Slogan Wormhole", needs=["rot", "mx_prev"], code="""    float2 fc = bc_rot(c, 0.03 + 0.012 * q1) * (1.06 + 0.015 * q1 + 0.05 * q23);
    float3 prev = mx_prev(fc);
    prev *= min(1.0, 0.50 / max(max(prev.x, prev.y), max(prev.z, 0.001)));
    prev = lerp(prev, prev.yzx, 0.08) * 0.94;
    col = max(s, prev);
"""),
    # the last frame dripping down and wobbling: the picture melts. The drips are ghosts no brighter than 0.55 and
    # lurch on the capped flash, not the kick (29 Nov: full-bright drips on dancefloor measured 3 flashes a second)
    "melt": dict(label="melt", about="the last frame drips down and wobbles", origin="27 Everything Melts", needs=["hash"], code="""    float mw = sin(c.x * 23.0 + q11 * 1.3) * 0.5 + sin(c.x * 51.0 - q11 * 2.1) * 0.5;
    float2 fc = c + float2(0.004 * sin(c.y * 17.0 + q11), -0.004 - 0.006 * mw * mw - 0.006 * q9);
""" + PREV + """    prev *= min(1.0, 0.55 / max(max(prev.x, prev.y), max(prev.z, 0.001)));
    col = max(s, prev * 0.95);
"""),
}


def _u(code):
    """A shared snippet written for uv, made to read the scene's own u instead."""
    return re.sub(r"\buv\b", "u", code)


def _indent(code, n=4):
    """Code indented n spaces more (blank lines stay blank)."""
    pad = " " * n
    return "".join(pad + l + "\n" if l.strip() else "\n" for l in code.rstrip("\n").split("\n"))


# ---------------------------------------------------------------- GEOMS (comp): change u, the place the look reads from
GEOMS = {
    # folded six ways, the folds turning a little on the kick and drifting slowly across the picture (so a picture in
    # the middle fills the screen rather than shrinking to a rosette). It reads the picture at 0.8 of the screen's
    # size: at 0.42 it magnified a bright middle over the whole screen, and the gabba triskele (yellow for four
    # flashes after a drop), turning on every kick, changed the whole folded screen at every kick: 4 flashes a second
    # measured (27 Nov). At 0.6 still 1-3 a run; at 0.8 0-1, trails over it 1
    # 10 Dec 2026 (smooth action): the count of folds eases between 4, 6, 8 and 10 every two bars (mx_kseg). The angle
    # is brought into -pi..pi about the fold's own turning axis and folded on its absolute value, so the pattern is
    # mirrored about that axis and a count that is not whole (in the middle of an ease) leaves no seam.
    "kaleido": dict(label="kaleido", about="folded six ways (easing to four, eight or ten every two bars), turning on the kick", origin="09 Handbag Kaleidoscope", needs=["mx_kseg"], code="""    float2 kc = (u - float2(0.5, 0.5)) * aspect.xy;
    float kr = length(kc);
    float ka = atan2(kc.y, kc.x) + q11 * 0.1 + q1 * 0.06;
    ka = abs(ka - 6.2831853 * floor(ka / 6.2831853 + 0.5));
    float kseg = 6.2831853 / mx_kseg(6.0);
    ka = abs(ka - kseg * floor(ka / kseg) - kseg * 0.5);
    u = (float2(cos(ka), sin(ka)) * kr * 0.80 + float2(0.16 * sin(q11 * 0.21), 0.09 * cos(q11 * 0.27))) / aspect.xy + float2(0.5, 0.5);
"""),
    # left half mirrored onto the right
    "mirror": dict(label="mirror", about="the left half mirrored onto the right", origin="31 Mirror Beasts", needs=[],
                   code="    u.x = 0.5 - abs(u.x - 0.5);\n"),
    # Rewind's worn tape: tracking noise on the snare, the tear on the drop (tape_drop.py). Pair with the "tape" post,
    # which reads what this exports (tuv, tdr, ttrk, tvl: tape_drop.TAPE_UV, worked out from u where this fold runs).
    "tape": dict(label="tape tear", about="worn tape: tracking noise on the snare, the tear on the drop", origin="84 Rewind",
                 needs=["tape"], exports=_u(TAPE_UV), code="    u = tuv;\n"),
}

# ---------------------------------------------------------------- LOOKS (comp): set float3 col from the buffer at u
LOOKS = {
    # the picture as it is: colour split on the kick and a glow
    "clean": dict(label="clean", about="the picture as it is, colour split on the kick and a glow", needs=[], code=_u(COMP_POST.replace("GLOW", "0.5")).replace("    float3 col;\n", "")),
    # the Causeway LED wall: a hexagon grid of round LEDs, each showing the picture at its centre
    "hexled": dict(label="hex LED wall", about="the Causeway LED wall: round LEDs on a hexagon grid",
                   origin="17 Giants Causeway Soundsystem", needs=[], code="""    float2 hp = (u - float2(0.5, 0.5)) * aspect.xy * 78.0;
    float2 hr = float2(1.0, 1.7320508);
    float2 ha = hp - hr * floor(hp / hr) - hr * 0.5;
    float2 hb = hp - hr * 0.5 - hr * floor((hp - hr * 0.5) / hr) - hr * 0.5;
    float2 hg = lerp(hb, ha, step(dot(ha, ha), dot(hb, hb)));
    float2 hcu = (hp - hg) / 78.0 / aspect.xy + float2(0.5, 0.5);
    float3 led = tex2D(sampler_main, hcu).xyz;
    col = led * smoothstep(0.46, 0.30, length(hg)) * (1.25 + 0.3 * q1) + GetBlur2(u) * 0.25;
"""),
    # teletext blocks: the picture in chunky mosaic cells, eight colours, with the gaps showing.
    # 30 Nov flash fix: with one threshold for every cell (0.35), a small swing of a large area flipped all its cells
    # at once, and bright pictures lit nearly the whole screen (fields 32% mean, so the capped pop alone was a flash):
    # fields with no motion measured 2-4 flashes a second, dancefloor under pressure 5-6. Now each cell's threshold
    # steps through a 4 x 4 ordered pattern (0.23-0.47), so a swing lights cells in proportion and the shapes keep
    # their hard edges, and the whole threshold rises with the screen's brightness (nine taps of the wide blur), so
    # a bright picture or a kick's surge cannot light much more of the screen; lit cells at 0.85. Swept with every
    # motion on dancefloor, fields, fireworks, ttxtv and gabba: 2 at most (dancefloor and fields give 2 with no motion,
    # their own capped pulses); dancefloor under pressure 6 before, 2 now.
    "teletext": dict(label="teletext", about="chunky mosaic cells in eight colours, gaps showing", origin="54 Errortext Wall",
                     needs=[], code="""    float2 tg = u * float2(80.0, 75.0);
    float2 tcu = (floor(tg) + float2(0.5, 0.5)) / float2(80.0, 75.0);
    float3 tsrc = tex2D(sampler_main, tcu).xyz + GetBlur1(tcu) * 0.3;
    float2 tbq = floor(tg) - 4.0 * floor(floor(tg) / 4.0);
    float2 tbr = tbq - 2.0 * floor(tbq / 2.0);
    float2 tbh = floor(tbq / 2.0);
    float tby = (2.0 * abs(tbr.x - tbr.y) + tbr.y) * 4.0 + 2.0 * abs(tbh.x - tbh.y) + tbh.y;
    float3 tgm = float3(0.0, 0.0, 0.0);
    for (int ti = 0; ti < 3; ti++)
    {
        float ty = 0.2 + 0.3 * float(ti);
        tgm += GetBlur2(float2(0.2, ty)) + GetBlur2(float2(0.5, ty)) + GetBlur2(float2(0.8, ty));
    }
    float tth = 0.23 + 0.24 * (tby + 0.5) / 16.0 + 0.8 * max(max(tgm.x, max(tgm.y, tgm.z)) / 9.0 - 0.12, 0.0);
    float2 tf = frac(tg);
    col = step(float3(tth, tth, tth), tsrc) * 0.85 * step(0.08, tf.x) * step(0.06, tf.y);
"""),
    # the barn cam: green phosphor night vision, grain, scanlines, blooming on the kick
    "nightvis": dict(label="night vision", about="the barn cam: green phosphor, grain, scanlines", origin="90 Owl Cam",
                     needs=["hash"], code="""    float3 nsrc = tex2D(sampler_main, u).xyz + GetBlur1(u) * 0.4;
    float nl = dot(nsrc, float3(0.35, 0.5, 0.15)) * (1.0 + 0.5 * q1);
    float nn = bc_hash(floor(u * texsize.xy * 0.5) + float2(floor(q11 * 30.0), 0.0));
    nl = nl * (0.82 + 0.3 * nn) * (0.9 + 0.1 * sin(u.y * texsize.y * 1.5));
    col = float3(0.25, 1.0, 0.35) * nl + float3(0.04, 0.10, 0.04) * GetBlur2(u).y;
"""),
}

# ---------------------------------------------------------------- POSTS (comp): after the look, on col
POSTS = {
    # reads the tape fold's exports (requires: turned on with it in the lab, groups and saved mixes)
    "tape": dict(label="tape", about="tape colour slip, tracking noise and dropouts, night grade", origin="84 Rewind",
                 requires=dict(geoms=["tape"]), needs=["tape"], code=_u(TAPE_POST) + NIGHT_GRADE),
    "night": dict(label="night grade", about="crushes the blacks", origin="84 Rewind", needs=[], code=NIGHT_GRADE),
}

# ---------------------------------------------------------------- PALETTES (comp): after the look, before the posts
# A palette is data: colour stops (dark to bright) for a gradient map of the look's brightness, so the posts' tape
# noise and dropouts stay neutral. stops: 3-8 RGB triples, evenly spaced from black (0) to white (1); steps=True for
# hard bands instead of a blend; keep: how much of the look's own colour is kept on top (0 none); mix: how much of the
# mapped picture is used (1 all). Since 10 Dec 2026 a palette may brighten (bright colours low on the scale, a light
# darkest stop): check_palette only checks the shape. "original" (first, and the default) changes nothing and adds no
# code.
PALETTES = {
    "original": dict(label="original", about="the look's own colours", stops=None),
    "mono": dict(label="mono", about="black to white", keep=0.0, stops=[(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)]),
    "causeway": dict(label="Causeway", about="deep blue, cyan and magenta, the LED wall at night", origin="17 Giants Causeway Soundsystem",
                     stops=[(0.0, 0.0, 0.03), (0.04, 0.08, 0.50), (0.0, 0.62, 0.85), (1.0, 0.42, 0.92)]),
    "tapeblue": dict(label="tape blue", about="Rewind's cool VHS blue", origin="84 Rewind",
                     stops=[(0.0, 0.002, 0.02), (0.07, 0.15, 0.34), (0.42, 0.60, 0.84), (0.88, 0.94, 1.0)]),
    "nightgreen": dict(label="night green", about="the owl cam's green phosphor", origin="90 Owl Cam",
                       stops=[(0.0, 0.006, 0.0), (0.03, 0.33, 0.07), (0.55, 1.0, 0.58)]),
    "amber": dict(label="amber CRT", about="an old amber monitor", origin="30 HUD Ceili",
                  stops=[(0.006, 0.002, 0.0), (0.44, 0.19, 0.0), (1.0, 0.78, 0.34)]),
    "hypercolour": dict(label="hypercolour", about="heat map: black, purple, red, orange, yellow", origin="102 Aran Hypercolour",
                        stops=[(0.0, 0.0, 0.0), (0.34, 0.0, 0.55), (0.85, 0.04, 0.10), (1.0, 0.50, 0.0), (1.0, 0.95, 0.40)]),
    "teletext": dict(label="teletext", about="hard steps through the eight teletext colours", origin="54 Errortext Wall", steps=True,
                     keep=0.0, stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.8, 0.0, 0.0), (0.75, 0.0, 0.75), (0.0, 0.8, 0.0),
                                      (0.0, 0.8, 0.8), (0.85, 0.85, 0.0), (0.87, 0.87, 0.87)]),
    "acid": dict(label="acid", about="black, hot pink and acid green", origin="26 Neo-Rave Ceili",
                 stops=[(0.0, 0.0, 0.0), (0.50, 0.0, 0.30), (1.0, 0.14, 0.60), (0.70, 1.0, 0.14)]),
    "kilkenny": dict(label="Kilkenny", about="black and amber, the county colours", origin="44 N17 Night Drive",
                     stops=[(0.0, 0.0, 0.0), (0.06, 0.03, 0.0), (0.62, 0.38, 0.0), (1.0, 0.70, 0.08)]),
    "closedown": dict(label="closedown", about="washed-out grey-blue, the end of the night's telly", origin="80 Closedown",
                      stops=[(0.003, 0.003, 0.008), (0.24, 0.27, 0.33), (0.60, 0.64, 0.70)]),
    "blood": dict(label="blood", about="black, deep red, white", origin="28 Saint of the Bog",
                  stops=[(0.0, 0.0, 0.0), (0.44, 0.0, 0.02), (0.90, 0.07, 0.06), (1.0, 0.95, 0.92)]),
    # 28 Nov: thirteen more, in his world (late-night broadcast, couture, the hedgerow, the rave). Stepped ones keep
    # nothing of the look's colour, like teletext; a stepped stop may be no brighter than the bottom of its band.
    "ceefax": dict(label="Ceefax", about="hard steps: the blue page, cyan headings, yellow and white text", steps=True,
                   keep=0.0, stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 0.78), (0.0, 0.40, 0.72), (0.0, 0.68, 0.80),
                                    (0.78, 0.72, 0.0), (0.82, 0.82, 0.82)]),
    "loader": dict(label="Spectrum loader", about="hard steps: the ZX Spectrum's loading stripes, blue, red, cyan, yellow",
                   steps=True, keep=0.0, stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 0.84), (0.84, 0.0, 0.0), (0.0, 0.84, 0.84),
                                                (0.84, 0.84, 0.0)]),
    "testcard": dict(label="test card", about="hard steps: the grey wedge, the girl's red, the clown's green", steps=True,
                     keep=0.0, stops=[(0.0, 0.0, 0.0), (0.15, 0.15, 0.15), (0.80, 0.04, 0.05), (0.45, 0.45, 0.45),
                                      (0.18, 0.85, 0.24), (0.80, 0.80, 0.78)]),
    "vhsbleed": dict(label="VHS bleed", about="chroma bleed: magenta shadows smearing into cyan highlights",
                     stops=[(0.0, 0.0, 0.02), (0.30, 0.0, 0.32), (0.85, 0.08, 0.70), (0.15, 0.85, 0.95), (0.95, 0.92, 1.0)]),
    "lipstick": dict(label="lipstick", about="oxblood, lipstick red, rose and blush",
                     stops=[(0.0, 0.0, 0.0), (0.30, 0.0, 0.03), (0.88, 0.02, 0.12), (1.0, 0.40, 0.50), (1.0, 0.88, 0.86)]),
    "gilt": dict(label="gold & black", about="black most of the way, then gold and pale gold",
                 stops=[(0.0, 0.0, 0.0), (0.03, 0.02, 0.0), (0.40, 0.26, 0.03), (0.90, 0.66, 0.18), (1.0, 0.92, 0.62)]),
    "pearl": dict(label="pearl", about="slate, lilac-grey, pink ivory and cream: a pearl's lustre",
                  stops=[(0.0, 0.0, 0.01), (0.10, 0.10, 0.14), (0.42, 0.40, 0.50), (0.76, 0.71, 0.78), (0.98, 0.96, 0.92)]),
    "heather": dict(label="heather", about="heather and foxglove: dark purple, magenta-purple, pale lilac",
                    stops=[(0.0, 0.0, 0.0), (0.18, 0.03, 0.25), (0.62, 0.22, 0.70), (0.95, 0.55, 0.90), (1.0, 0.90, 0.98)]),
    "gorse": dict(label="gorse", about="gorse yellow on dark moss",
                  stops=[(0.0, 0.0, 0.0), (0.03, 0.10, 0.03), (0.18, 0.30, 0.08), (0.95, 0.75, 0.05), (1.0, 0.95, 0.45)]),
    "lichen": dict(label="lichen", about="rust in the shadows, sage and pale lichen in the light",
                   stops=[(0.0, 0.005, 0.0), (0.22, 0.10, 0.04), (0.62, 0.30, 0.10), (0.55, 0.68, 0.50), (0.86, 0.90, 0.76)]),
    "holly": dict(label="holly", about="hard steps: dark leaf, berry red, holly green, frost", steps=True, keep=0.0,
                  stops=[(0.0, 0.0, 0.0), (0.0, 0.22, 0.08), (0.80, 0.02, 0.05), (0.10, 0.62, 0.22), (0.78, 0.80, 0.76)]),
    "uv": dict(label="UV", about="blacklight: deep violet, UV purple, fluoro pink, white glowing blue",
               stops=[(0.0, 0.0, 0.01), (0.12, 0.0, 0.30), (0.42, 0.08, 0.95), (0.85, 0.30, 1.0), (0.80, 0.85, 1.0)]),
    "laser": dict(label="laser", about="black, then laser green burning to white",
                  stops=[(0.0, 0.0, 0.0), (0.0, 0.06, 0.0), (0.0, 0.45, 0.05), (0.25, 1.0, 0.15), (0.85, 1.0, 0.80)]),
}
PALETTE_KEEP = 0.15      # a little of the look's own colour on top of the gradient (judged on screenshots)


def _luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def palette_code(name):
    """The comp code of a palette: maps col's brightness through its stops. "" for original."""
    pal = PALETTES[name]
    st = pal.get("stops")
    if not st:
        return ""
    f3 = lambda c: "float3(%.3f, %.3f, %.3f)" % tuple(c)
    n = len(st)
    keep, mix = pal.get("keep", PALETTE_KEEP), pal.get("mix", 1.0)
    out = "    float bcpl = dot(col, float3(0.299, 0.587, 0.114));\n"
    if pal.get("steps"):
        out += "    float bcpt = min(floor(saturate(bcpl) * %d.0), %d.0);\n    float3 bcpg = %s;\n" % (n, n - 1, f3(st[0]))
        for k in range(1, n):
            out += "    bcpg = lerp(bcpg, %s, step(%d.5, bcpt));\n" % (f3(st[k]), k - 1)
    else:
        out += "    float bcpt = saturate(bcpl) * %d.0;\n    float3 bcpg = lerp(%s, %s, saturate(bcpt));\n" % (n - 1, f3(st[0]), f3(st[1]))
        for k in range(2, n):
            out += "    bcpg = lerp(bcpg, %s, saturate(bcpt - %d.0));\n" % (f3(st[k]), k - 1)
    out += "    col = lerp(col, bcpg + (col - float3(bcpl, bcpl, bcpl)) * %.2f, %.2f);\n" % (keep, mix)
    return out


def check_palette(name):
    """Fails if a palette's stops are malformed. (Until 10 Dec 2026 it also failed a palette that made anything brighter
    or whose darkest stop was not near black: the flash rule, lifted.)"""
    pal = PALETTES[name]
    st = pal.get("stops")
    if not st:
        return
    n = len(st)
    if not 2 <= n <= 8:
        raise SystemExit("palette %r: 2 to 8 stops" % name)
    for stop in st:
        if len(stop) != 3 or not all(0.0 <= v <= 1.0 for v in stop):
            raise SystemExit("palette %r: every stop is three values 0..1" % name)


# ---------------------------------------------------------------- more parts: every mixer_parts/*.py, in name order
# A parts file defines any of SOURCES, MOTIONS, GEOMS, LOOKS, POSTS, PALETTES, NEEDS, NEED_DEPS (dicts, same shapes as above).
# Its entries are added after the ones in this file. A name may only be used once per slot, across all the files
# (the same name in two slots is fine: everything that names a part names its slot too). Besides needs/code/exports
# (THE PART CONTRACT, above), a part may carry:
#   requires  dict(slot=[names]): parts that must be on with it (because it reads their exports)
#   label     the short name shown in the app (default: the key)
#   about     one line: what it looks like
#   origin    the pack preset(s) it was taken from
# and a SOURCE may take less of two of the lab's reactions (LAB_REACT; both 0..1, 1 the default: all of it, as every
# other part). The generator does the rest: in the lab (and the group, saved and specialised presets) whichever source
# is chosen, as the front or as the back, carries its own values, pixel by pixel where the two layers mix; a preset
# that holds no such source is made exactly as before (LAB_REACT_HOLD).
#   hue_turn  how much of the lab's hue turn it takes (the colours turned a step every bar, out and back over the
#             phrase, and a fifth of a turn more on every drop). 0: its colours hold all night, while the drop, the
#             pump, the light and the camera still react. For colours that mean something (Suit invaders: the four
#             suits' colours). Its own colours only: under a palette other than original, which replaces them, the
#             hue turns as usual.
#   drop_burn how much of the drop's burn to white it takes (the highlights x4 as the drop lands, easing back over
#             about a second; the white-hot step after it). Below 1 the burn is cut to that share, and for the few
#             seconds the drop rings (q23) the rest of the picture keeps its colour as it brightens: the white-hot step
#             held back and the brightest channel kept at white with the others in proportion, instead of every
#             channel clipping to white. The lunge, the colour surge and the source's own drop moments land as before;
#             the kicks between drops still go white-hot. For pictures that are bright and lit edge to edge already
#             (the card table).
PART_KEYS = {"code", "needs", "exports", "requires", "label", "about", "origin", "hue_turn", "drop_burn"}
HOLD_KEYS = ("hue_turn", "drop_burn")
# The BACK layer (mixer_parts/backdrop.py, 29 Nov 2026): its slogan boards, styles, swaps and colours, and the code that
# puts it into the lab and the Mix presets. Filled by the parts files like the tables above.
BOARDS, BACKSTYLES, BACKSWAPS, BACKPALS, BACKDROP = {}, {}, {}, {}, {}
PARTS_LOADED = []       # the parts files read (their mtimes go into lab.json, so the app sees an edit to one)


def _load_parts():
    """A parts file may `from mixer import PREV, _u, ...` (everything defined above this point)."""
    import importlib.util, sys
    sys.modules.setdefault("mixer", sys.modules[__name__])
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mixer_parts")
    if not os.path.isdir(d):
        return
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("mixer_parts_" + fn[:-3], os.path.join(d, fn))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        PARTS_LOADED.append(os.path.join(d, fn))
        for tname, table in (("NEEDS", NEEDS), ("NEED_DEPS", NEED_DEPS), ("SOURCES", SOURCES), ("MOTIONS", MOTIONS),
                             ("GEOMS", GEOMS), ("LOOKS", LOOKS), ("POSTS", POSTS), ("PALETTES", PALETTES),
                             ("BOARDS", BOARDS), ("BACKSTYLES", BACKSTYLES), ("BACKSWAPS", BACKSWAPS),
                             ("BACKPALS", BACKPALS), ("BACKDROP", BACKDROP)):
            for k, v in getattr(mod, tname, {}).items():
                if k in table and table[k] is not v and table[k] != v:
                    raise SystemExit("mixer_parts/%s: %s %r is already defined" % (fn, tname, k))
                table[k] = v


_load_parts()
assert list(PALETTES)[0] == "original"
for _p in PALETTES:
    check_palette(_p)
# BACK: none, the slogan boards, then the sources light enough to run twice a frame (mixer_parts/backdrop.py)
BACKS = BACKDROP["back_table"]()
BACK_SLOTS = ("backs", "backstyles", "backswaps", "backpals")

CODE_SLOTS = (("sources", SOURCES), ("motions", MOTIONS), ("geoms", GEOMS), ("looks", LOOKS), ("posts", POSTS))
# the scene's own names (declared by build() and build_lab()), which no part may declare again
SCENE_NAMES = {"warp": {"c", "s", "col", "acc", "ret", "uv"}, "comp": {"u", "u0", "col", "bright", "acc", "vc", "ret", "uv"}}
LAB_QS = ("q13", "q14", "q15", "q16", "q17", "q18", "q31", "q32")
ENGINE_SAMPLERS = {"main", "noise_lq", "noise_mq", "noise_hq", "noise_lq_lite", "noisevol_lq", "noisevol_hq"}
MAX_OWN_SHEETS = {"sources": 2, "motions": 1, "geoms": 1, "looks": 1, "posts": 1}
_DECL = re.compile(r"\b(?:float[234]?|int|bool)\s+(\w+)")


def _assigns(code, name):
    """Does the code assign to name (or one of its components)?"""
    return re.search(r"(?<![\w.])%s(?:\.[xyzw]{1,4})?\s*(?:[-+*/]?=)(?!=)" % re.escape(name), code) is not None


# A line that ends with none of ; { } (a statement running on to the next line). In the Mix and lab presets the app's
# shader translator silently rejects the whole preset over one (a worker found it 28 Nov, a lab preset blank); the pack's
# own presets survive it (93 Wake.exe has one), but the Mixer keeps every statement on one line. Allowed without an
# ending: blank and comment lines, #-lines, shader_body, else, if/for/while (...) headers and function headers.
_OPEN_LINE_OK = re.compile(r"(?:shader_body|else|(?:else\s+)?(?:if|for|while)\s*\(.*\)|(?!return\b)(?:\w+\s+)+\w+\s*\(.*\))$")


def split_statements(code):
    """[(line number, line)] for each line of HLSL whose statement runs on to the next line."""
    code = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), code, flags=re.S)
    out = []
    for i, line in enumerate(code.split("\n"), 1):
        x = re.sub(r"//.*", "", line).strip()
        if x and not x.endswith((";", "{", "}")) and not x.startswith("#") and not _OPEN_LINE_OK.match(x):
            out.append((i, line.strip()))
    return out


def _exported(p):
    return [m.group(1) for m in _DECL.finditer(p.get("exports", ""))]


def _need_order(keys):
    """The helper keys, each after its NEED_DEPS (followed all the way down)."""
    order = []

    def visit(k, path):
        if k in order:
            return
        if k in path:
            raise SystemExit("NEED_DEPS go round in a circle: " + " -> ".join(path + [k]))
        if k not in NEEDS:
            raise SystemExit("no helper %r in NEEDS%s" % (k, " (needed by %r)" % path[-1] if path else ""))
        for d in NEED_DEPS.get(k, []):
            visit(d, path + [k])
        order.append(k)
    for k in keys:
        visit(k, [])
    return order


def _needs(parts):
    """The helper code of some parts: every key they need, once, after its dependencies, merged piece by piece by
    content (the same function or sampler under two keys goes in once)."""
    out, have, names = [], set(), {}
    for k in _need_order([n for p in parts for n in p.get("needs", [])]):
        for piece in _pieces(NEEDS[k]):
            name, content = _piece_key(piece)
            if content in have:
                continue
            if name in names:
                raise SystemExit("helper %s is defined twice, differently: in NEEDS %r and %r" % (name, names[name], k))
            have.add(content)
            if name:
                names[name] = k
            out.append(content)
    return "".join(out)


def _check_parts():
    """THE PART CONTRACT, as far as it can be checked from the text. Fails with what is wrong."""
    problems = []
    _needs([dict(needs=list(NEEDS))])                     # every helper together: no two different functions of one name
    for k, v in NEED_DEPS.items():
        for d in [k] + list(v):
            if d not in NEEDS:
                problems.append("NEED_DEPS: no helper %r in NEEDS" % d)
    exporters = {}
    for slot, table in CODE_SLOTS:
        for n, p in table.items():
            for name in _exported(p):
                if name in exporters:
                    problems.append("%s %r and %s %r both export %r" % (exporters[name] + (slot, n, name)))
                exporters[name] = (slot, n)
    helper_text = "".join(NEEDS.values())
    helper_fns = {}                                       # function name -> the first key that defines it
    for k in NEEDS:
        for x in _pieces(NEEDS[k]):
            name = _piece_key(x)[0]
            if name and not name.startswith("sampler_"):
                helper_fns.setdefault(name, k)
    for k in NEEDS:
        for ln, line in split_statements(NEEDS[k]):
            problems.append("helper %r, line %d: the statement runs on to the next line (keep it on one line): %s" % (k, ln, line[:80]))
    for q in LAB_QS:
        if re.search(r"\b%s\b" % q, helper_text):
            problems.append("a helper in NEEDS reads %s, which belongs to the lab" % q)
    for slot, table in CODE_SLOTS:
        side = "warp" if slot in ("sources", "motions") else "comp"
        for n, p in table.items():
            what = "%s %r" % (slot[:-1], n)
            for key in set(p) - PART_KEYS:
                problems.append("%s: unknown key %r%s" % (what, key, " (use exports)" if key == "lab" else ""))
            for key in HOLD_KEYS:
                if key in p and slot != "sources":
                    problems.append("%s: %s is for sources only" % (what, key))
                elif key in p and (isinstance(p[key], bool) or not isinstance(p[key], (int, float)) or not 0.0 <= p[key] <= 1.0):
                    problems.append("%s: %s must be a number from 0 to 1, not %r" % (what, key, p[key]))
            code, ex = p.get("code", ""), p.get("exports", "")
            missing = [need for need in p.get("needs", []) if need not in NEEDS]
            for need in missing:
                problems.append("%s needs %r, which is not in NEEDS" % (what, need))
            for key in ("exports", "code"):
                for ln, line in split_statements(p.get(key, "")):
                    problems.append("%s, %s line %d: the statement runs on to the next line (the app rejects the whole "
                                    "preset; keep it on one line): %s" % (what, key, ln, line[:80]))
            for q in LAB_QS:
                if re.search(r"\b%s\b" % q, code + ex):
                    problems.append("%s reads %s, which belongs to the lab (see THE Q-VARIABLES)" % (what, q))
            for m in _DECL.finditer(code + ex):
                if m.group(1) in SCENE_NAMES[side]:
                    problems.append("%s declares %r, the scene's own" % (what, m.group(1)))
            for name in ("uv", "u0") + (("c",) if side == "warp" else ()) + (("col",) if slot in ("sources", "geoms") else ()) + \
                    (("u",) if slot == "posts" else ()):
                if _assigns(code + ex, name):
                    problems.append("%s assigns %s" % (what, name))
            for name in ("s", "col", "u"):
                if _assigns(ex, name):
                    problems.append("%s: its exports assign %s" % (what, name))
            for name, (eslot, en) in exporters.items():
                if (eslot, en) != (slot, n) and re.search(r"\b%s\b" % name, code + ex) and en not in p.get("requires", {}).get(eslot, []):
                    problems.append("%s reads %r, exported by %s %r: add requires=dict(%s=[%r])" % (what, name, eslot[:-1], en, eslot, en))
            for rslot, rnames in p.get("requires", {}).items():
                for r in rnames:
                    if r not in dict(SLOTS).get(rslot, {}):
                        problems.append("%s requires %s %r, which does not exist" % (what, rslot, r))
            if missing:
                continue
            defined = {_piece_key(x)[0] for x in _pieces(_needs([p]))}
            for fn, key in helper_fns.items():
                if fn not in defined and re.search(r"\b%s\s*\(" % fn, code + ex):
                    problems.append("%s calls %s but does not need %r" % (what, fn, key))
            own = samplers(_needs([p]) + ex + code)[0] - ENGINE_SAMPLERS
            if len(own) > MAX_OWN_SHEETS[slot]:
                problems.append("%s uses %d textures of its own (%s); a %s may use %d" % (what, len(own), ", ".join(sorted(own)), slot[:-1], MAX_OWN_SHEETS[slot]))
    if problems:
        raise SystemExit("mixer parts break the contract:\n  " + "\n  ".join(problems))
    BACKDROP["check"]()


# ---------------------------------------------------------------- putting a preset together
def scene(source, motion="none", geoms=(), look="clean", posts=(), palette="original", back="none", backstyle=None,
          backswap=None, backpal=None):
    return dict(source=source, motion=motion, geoms=list(geoms), look=look, posts=list(posts), palette=palette, back=back,
                backstyle=backstyle or list(BACKSTYLES)[0], backswap=backswap or list(BACKSWAPS)[0],
                backpal=backpal or list(BACKPALS)[0])


def _has_back(sc):
    return sc.get("back", "none") != "none"


def back_frame(scenes):
    """(init, per-frame lines) a list of scenes needs for its back layers' swaps (none without a swap)."""
    if any(_has_back(sc) and sc.get("backswap", "still") != "still" for sc in scenes):
        return list(BACKDROP["mix_init"]), list(BACKDROP["mix_frame"])
    return [], []


def _scope(code):
    """A part's code in its own block (its locals stay its own), one level deeper."""
    return "    {\n" + _indent(code) + "    }\n"


def _part(p):
    """A part as a scene runs it: its exports in the scene's scope, then its code in its own block."""
    return p.get("exports", "") + _scope(p["code"])


def _uses_bright(geoms):
    return any(re.search(r"\bbright\b", GEOMS[g]["code"]) for g in geoms)


def _check_scene(sc):
    for slot, key in (("geoms", "geoms"), ("posts", "posts")):
        for n in sc[key]:
            for rslot, rnames in dict(SLOTS)[slot][n].get("requires", {}).items():
                skey = {"sources": "source", "motions": "motion", "looks": "look", "palettes": "palette"}.get(rslot, rslot)
                for r in rnames:
                    if r not in (sc[skey] if isinstance(sc[skey], list) else [sc[skey]]):
                        raise SystemExit("%s %r needs %s %r in the same scene" % (slot[:-1], n, rslot[:-1], r))


def build(scenes, punch=0.05, vig=0.5, holds=False):
    """Warp and comp shader for a list of scenes (see scene()). holds: for the lab's reaction layer (lab_write), the
    scenes' holds (hue_turn, drop_burn) summed by the scenes' weights into hold_hue and hold_burn."""
    n = len(scenes)
    for sc in scenes:
        _check_scene(sc)
    wparts = [p for sc in scenes for p in (SOURCES[sc["source"]], MOTIONS[sc["motion"]])]
    cparts = [p for sc in scenes for p in [GEOMS[g] for g in sc["geoms"]] + [LOOKS[sc["look"]]] + [POSTS[q] for q in sc["posts"]]]
    cparts += [p for sc in scenes if _has_back(sc) for p in BACKDROP["parts_for"]([sc["back"]], [sc["backstyle"]])]
    weight = (lambda k: "m%d" % k) if n > 1 else (lambda k: "1.0")
    warp = _needs(wparts) + "shader_body\n{\n" + C0 + (MODEW(n) if n > 1 else "") + "    float3 acc = float3(0.0, 0.0, 0.0);\n"
    for k, sc in enumerate(scenes):
        body = "    float3 s = float3(0.0, 0.0, 0.0);\n    float3 col = s;\n" + _part(SOURCES[sc["source"]]) + _part(MOTIONS[sc["motion"]])
        warp += _block(weight(k), body, n)
    warp += "    ret = acc;\n}\n"
    comp = _needs(cparts) + "shader_body\n{\n" + (MODEW(n) if n > 1 else "") + \
        "    float2 u0 = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);\n" % punch + \
        "    float3 acc = float3(0.0, 0.0, 0.0);\n"
    hold = [_hold_fixed(sc) if holds else "" for sc in scenes]
    if any(hold):
        comp += "    float hold_hue = 0.0;\n    float hold_burn = 0.0;\n"
    for k, sc in enumerate(scenes):
        bright = _uses_bright(sc["geoms"])
        pal = palette_code(sc.get("palette", "original"))
        bk = _has_back(sc)
        body = "    float2 u = u0;\n    float3 col = float3(0.0, 0.0, 0.0);\n" + ("    float bright = 1.0;\n" if bright else "") + \
            (BACKDROP["mix_decode"](sc) + BACKDROP["pre"]([sc["backstyle"]]) if bk else "") + \
            "".join(_part(GEOMS[g]) for g in sc["geoms"]) + _part(LOOKS[sc["look"]]) + ("    col *= bright;\n" if bright else "") + \
            (BACKDROP["mix"]([sc["back"]], [sc["backstyle"]]) if bk else "") + \
            (_scope(pal) if pal else "") + (BACKDROP["post"] if bk else "") + "".join(_part(POSTS[q]) for q in sc["posts"])
        if hold[k]:
            body += hold[k] + "    hold_hue += %s * hold_hf;\n    hold_burn += %s * hold_bf;\n" % (weight(k), weight(k))
        comp += _block(weight(k), body, n)
    comp += """    float2 vc = (uv - float2(0.5, 0.5)) * aspect.xy;
    float3 col = acc * (1.0 - %.2f * dot(vc, vc));
    ret = col;
}
""" % vig
    return warp, comp


def _block(w, body, n):
    body = _indent(body)
    if n == 1:
        return "    {\n" + body + "        acc += col;\n    }\n"
    return "    if (%s > 0.001)\n    {\n%s        acc += %s * col;\n    }\n" % (w, body, w)


# ---------------------------------------------------------------- the presets
MIXES = []      # (name, scenes, every)


def mix(name, scenes, every=12):
    MIXES.append((name, scenes, every))


# The grid: one preset per source, one scene per treatment, for contact sheets to choose from.
# Not for the pack (BOG_OUT is set by the test tools; built only when asked for by name).
GRID = [("clean", "none", [], []), ("clean", "trails", [], []), ("clean", "tunnel", [], []), ("clean", "melt", [], []),
        ("hexled", "none", [], []), ("teletext", "none", [], []), ("nightvis", "trails", [], []), ("clean", "none", ["kaleido"], []),
        ("clean", "trails", ["tape"], ["tape"])]
for _s in SOURCES:
    for _a in range(0, len(GRID), 6):      # modes.sh tiles up to 6 scenes, so the grid comes in pages
        _page = GRID[_a:_a + 6]
        mix("Mix Grid - %s %d" % (_s, _a // 6 + 1), [scene(_s, m, g, lk, po) for lk, m, g, po in _page])

# The tester: one preset per source holding every treatment in GRID as a scene, changing every six flashes (about
# every 3-6 s) and on every drop. "Try the Mixer.command" at the pack root builds these into "Mixer test" and opens them.
for _s in SOURCES:
    mix("Mix Test - %s" % _s, [scene(_s, m, g, lk, po) for lk, m, g, po in GRID], every=6)

PRESETS = []     # the shape the mactest tools expect: (name, fn, finish, nmodes, every, init, frame)
for _name, _scenes, _every in MIXES:
    PRESETS.append((_name, (lambda sc=_scenes: build(sc)), "light", len(_scenes), _every, [], []))


def main(only=None):
    paths = []
    for name, fn, finish, nmodes, every, init, frame in PRESETS:
        if only and not any(o in name for o in only):
            continue
        if not only and name.startswith(("Mix Grid", "Mix Test")):
            continue
        warp, comp = fn()
        mi, mf = modes(nmodes, every) if nmodes > 1 else ([], [])
        paths.append(write_preset(name, warp, comp, frame_extra=mf + frame, init_extra=mi + init, finish=finish))
    return paths


# ---------------------------------------------------------------- the Mixer Lab (Bog Couture.app, "Source (for tinkering)/app")
# One preset holding every part, each in its own `if`, with the choice made by the app through the patched libprojectM's
# external inputs bcx1..bcx16 (per-frame variables): bcx2 source, bcx3 motion, bcx4 look (indices in --list order),
# bcx5 geoms and bcx6 posts (bit k = the k-th in --list order, for the first 24), bcx9 and bcx10 the same for geoms and
# posts 25-48 (in q14 and q15, which only multi-scene presets use), bcx8 the palette (in q16, likewise), bcx7 = 1 for
# a frame fires the drop. Every lab preset holds every palette (they are a few lines of maths each). Nothing reloads
# when a slot changes, so changes are instant and the motion's trails carry over. bcx1 is 1 while the lab is on.
# (A shader's q-variables are 32-bit floats: 24 bits each is all they hold exactly.)
LAB_FRAME = ["q31=bcx2; q32=bcx3+64*floor(min(1,max(0,bcx1-1))*255+0.5); q13=bcx4; q17=bcx5; q18=bcx6; q14=bcx9; q15=bcx10; q16=bcx8; dpend=max(dpend,above(bcx7,0.5));"]
# THE VEIL (1 Dec, the float rhythm: mixer_looks.py): bcx1 is 1 + the veil (0..1) while the app dissolves a change,
# packed into q32 above the motion (q32 = motion + 64 x veil x 255). While it is up, the warp holds the last frame
# (a new source fades in under it, at 5% a frame at the top) and the comp lays a soft glow of the picture's blur over
# everything (92% at the top), so a change of look, palette or folds lands unseen and clears into view. 0 otherwise:
# nothing changes for any other rhythm. mixer_special.py runs the same two pieces.
LAB_VEIL_WARP = """    float lab_veil = floor(q32 / 64.0 + 0.001) / 255.0;
    if (lab_veil > 0.002)
    {
        float3 lab_prev = tex2D(sampler_main, c / aspect.xy + float2(0.5, 0.5)).xyz;
        float lab_k = 1.0 - 0.95 * lab_veil;
        col = lab_prev + (col - lab_prev) * lab_k + clamp(col - lab_prev, float3(-0.006, -0.006, -0.006), float3(0.006, 0.006, 0.006)) * (1.0 - lab_k);
    }
"""
LAB_VEIL_COMP = """    float lab_veil = floor(q32 / 64.0 + 0.001) / 255.0;
    if (lab_veil > 0.002)
    {
        float3 lab_haze = (GetBlur2(u0) * 0.70 + GetBlur1(u0) * 0.45) * float3(1.05, 0.98, 0.94);
        col = lerp(col, lab_haze, 0.92 * lab_veil * lab_veil * (3.0 - 2.0 * lab_veil));
    }
"""
# The phrase in the lab (Bog Couture.app's beat clock, bt_*; bcx11 = 1 while the "Phrase Accents in the Lab" setting is
# on, and only while the beat is heard, bt_lock above 0.4):
#   bar 1 of each phrase hits harder: the hit channel (q9) fires on it with half a drop's surge (q23 = 0.45); q24
#   (the drop count) is not touched. (Until 10 Dec 2026 it waited for a free slot in the rate-capped channel.)
#   the last bar of the phrase builds: q25 (rush, what shakes and tears) rises over its beats 2-4 to 0.8 (the parts
#   read q25 for movement only, never brightness).
TEMPO_INIT = ["btpend=-100; btdone=-99;"]
TEMPO_FRAME = [
    "btacc=above(bcx11,0.5)*above(bt_lock,0.4); btpend=if(bt_phrasepulse*btacc,time,btpend); btwin=below(time-btpend,0.15)*below(btdone,btpend);",
    "btfire=btwin;",
    "laststrobe=if(btfire,time,laststrobe); strobe=max(strobe,btfire); scount=scount+btfire; drop=max(drop,0.45*btfire); btdone=if(btfire,btpend,btdone);",
    "btfill=btacc*equal(bt_bar,16)*min(1,max(0,(bt_barpos-1)/3)); q9=strobe; q10=scount; q23=drop; q30=scount-sdrop; q25=max(q25,0.8*btfill);"]
# everything a lab preset runs per frame: the slot choices, the phrase, and the back layer's swap (backdrop.LAB_FRAME,
# which also packs the back's choices into q13 and q16 after LAB_FRAME set them)
LAB_FRAME_ALL = LAB_FRAME + TEMPO_FRAME + BACKDROP["lab_frame"]
LAB_INIT_ALL = TEMPO_INIT + BACKDROP["lab_init"]
LAB_HIGH = {"q17": "q14", "q18": "q15"}
LAB_MAX_TOGGLES = 48


def _bit(q, k):
    if k >= 24:
        q, k = LAB_HIGH[q], k - 24
    return "frac(floor(%s / %d.0 + 0.001) * 0.5) > 0.25" % (q, 2 ** k)


def _chain(q, names, table):
    """An if-chain over the parts `names` of `table`, each tested against its index in the whole table (--list order),
    so a lab preset holding only some of the parts still answers to the same bcx values. Each part's code is in the
    block of its own `if`; their exports go before the chain (run whichever part is on)."""
    idx = list(table)
    out = "".join(table[n].get("exports", "") for n in names)
    for k, n in enumerate(names):
        out += "    %sif (abs(%s - %d.0) < 0.5)\n    {\n%s    }\n" % ("" if k == 0 else "else ", q, idx.index(n), _indent(table[n]["code"]))
    return out


def _toggle(q, k, p):
    """A fold or post of the lab: its exports, then its code under its bit."""
    return p.get("exports", "") + "    if (%s)\n    {\n%s    }\n" % (_bit(q, k), _indent(p["code"]))


# ---- HOLDS (the part keys hue_turn and drop_burn; LAB_REACT_HOLD): the comp code that sets hold_hue and hold_burn
# before the vignette. hold_hf/hold_bf are the front source's holds and hold_hb/hold_bb the back's; where a back layer
# is shown the two are mixed by how much of the pixel is the back SOURCE (bkx_w is how much is the layer behind, which
# under a swap is the front's picture). The names start hold_: lab_ ones are the reaction layer's (lab_sh is a slice).
def _holds(p):
    """(hue hold, burn hold) of a source: how much of the hue turn and of the drop's burn it holds out of."""
    return 1.0 - p.get("hue_turn", 1.0), 1.0 - p.get("drop_burn", 1.0)


def _hold_set(p, side):
    """A source's holds as the code of its branch in lab_holds' if-chain (side f: the front's, b: the back's)."""
    return "    hold_h%s = %.3f;\n    hold_b%s = %.3f;\n" % (side, _holds(p)[0], side, _holds(p)[1])


HOLD_BACK = """    float hold_sh = saturate(lerp(bkx_w, 1.0 - bkx_w, bkx_flag));
    hold_hf += (hold_hb - hold_hf) * hold_sh;
    hold_bf += (hold_bb - hold_bf) * hold_sh;
"""


def lab_holds(S, B):
    """For build_lab: the holds of whichever source (q31) and back (bkx_src) are on, or "" if none of S and B holds
    out of anything (that preset is then made exactly as before). The hue hold counts only under the original
    palette."""
    fr = [n for n in S if any(_holds(SOURCES[n]))]
    bk = [n for n in B if n != "none" and any(_holds(BACKS[n]))]
    if not fr and not bk:
        return ""
    out = "    float hold_hf = 0.0;\n    float hold_bf = 0.0;\n"
    if fr:
        out += _chain("q31", fr, {n: dict(code=_hold_set(p, "f")) for n, p in SOURCES.items()})
    if len(B) > 1:
        out += "    float hold_hb = 0.0;\n    float hold_bb = 0.0;\n"
        if bk:
            out += _chain("bkx_src", bk, {n: dict(code=_hold_set(p, "b")) for n, p in BACKS.items()})
        out += HOLD_BACK
    return out + "    float hold_hue = hold_hf * step(bkx_pal, 0.5);\n    float hold_burn = hold_bf;\n"


def _hold_fixed(sc):
    """The holds of one scene whose choices are made (a Mix scene, a specialised preset): code that sets hold_hf and
    hold_bf for the scene, the back mixed in; "" if neither its source nor its back holds out of anything."""
    hf, bf = _holds(SOURCES[sc["source"]])
    hb, bb = _holds(BACKS[sc["back"]]) if _has_back(sc) else (0.0, 0.0)
    if sc.get("palette", "original") != "original":
        hf = hb = 0.0
    if not any((hf, bf, hb, bb)):
        return ""
    out = "    float hold_hf = %.3f;\n    float hold_bf = %.3f;\n" % (hf, bf)
    if _has_back(sc):
        out += "    float hold_hb = %.3f;\n    float hold_bb = %.3f;\n" % (hb, bb) + HOLD_BACK
    return out


def _calm(table):
    """CALM MOTION: a parts table whose code and exports read the lab's kick, mx_k1 (mx_kick(), set at the top of
    both shaders), in place of q1, and whose quick eased steps on the beat clock (smoothstep(0.0, x, bt_phase or
    bt_barpos), x under 0.4 of a beat or a bar's first beats) take longer below MOTION_PUNCH 1 (up to 2.5 times, at most a
    beat or two beats). Their helpers (needs) keep q1."""
    def ease(m):
        x = float(m.group(1))
        cap = 1.0 if m.group(2) == "phase" else 2.0
        return "smoothstep(0.0, %.3f, bt_%s)" % (x + (min(cap, x * 2.5) - x) * (1.0 - MOTION_PUNCH), m.group(2))

    def calm(t):
        t = re.sub(r"\bq1\b", "mx_k1", t)
        return re.sub(r"smoothstep\(0\.0, ([0-9.]+), bt_(phase|barpos)\)", ease, t) if MOTION_PUNCH < 0.999 else t
    return {n: dict(p, code=calm(p["code"]), exports=calm(p.get("exports", ""))) for n, p in table.items()}


def build_lab(punch=0.05, vig=0.5, S=None, M=None, G=None, L=None, P=None, B=None):
    """The lab preset's shaders. With no lists: every part (--lab). Otherwise only the named parts (--lab-all).
    B: the backs it holds (mixer_parts/backdrop.py; "none" is always there): every style, swap and colour comes with
    them. q13 and q16 carry the back's choices packed with the look and the palette (backdrop.LAB_DECODE)."""
    S, M, G, L, P = [list(t) if x is None else list(x) for x, t in
                     ((S, SOURCES), (M, MOTIONS), (G, GEOMS), (L, LOOKS), (P, POSTS))]
    B = [n for n in BACKS if n == "none" or B is None or n in B]
    ST = list(BACKSTYLES)
    gi, pi = list(GEOMS), list(POSTS)
    CS, CM, CG = _calm(SOURCES), _calm(MOTIONS), _calm(GEOMS)
    warp = _needs([SOURCES[n] for n in S] + [MOTIONS[n] for n in M] + [dict(needs=["mx_kick"])]) + "shader_body\n{\n" + C0 + \
        "    float mx_k1 = mx_kick();\n    float3 s = float3(0.0, 0.0, 0.0);\n" + _chain("q31", S, CS) + \
        "    float3 col = s;\n    float lab_mo = q32 - 64.0 * floor(q32 / 64.0 + 0.001);\n" + _chain("lab_mo", M, CM) + \
        LAB_TRAIL_WARP + LAB_VEIL_WARP + "    ret = col;\n}\n"
    bright = _uses_bright(G)
    back = len(B) > 1
    comp = _needs([GEOMS[n] for n in G] + [LOOKS[n] for n in L] + [POSTS[n] for n in P] +
                  (BACKDROP["parts_for"](B, ST) if back else [])) + "shader_body\n{\n" + BACKDROP["lab_decode"] + \
        "    float2 u0 = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * mx_k1) + float2(0.5, 0.5);\n    float2 u = u0;\n" % punch + \
        ("    float bright = 1.0;\n" if bright else "") + (BACKDROP["pre"](ST) + LAB_BACK_PUMP if back else "")
    for g in G:
        comp += _toggle("q17", gi.index(g), CG[g])
    comp += "    float3 col = float3(0.0, 0.0, 0.0);\n" + _chain("bkx_look", L, LOOKS) + LAB_BLOOM + ("    col *= bright;\n" if bright else "")
    if back:
        comp += BACKDROP["mix"](B, ST)
    pals = [n for n in PALETTES if n != "original"]
    if pals:
        comp += "    if (bkx_pal > 0.5)\n    {\n" + _indent(_chain("bkx_pal", pals, {n: dict(code=palette_code(n)) for n in PALETTES})) + "    }\n"
    if back:
        comp += BACKDROP["post"]
    comp += LAB_VEIL_COMP
    for q in P:
        comp += _toggle("q18", pi.index(q), POSTS[q])
    comp += lab_holds(S, B)
    comp += """    float2 vc = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(vc, vc);
    ret = col;
}
""" % vig
    return warp, comp


def _lab_head(comp):
    """A comp shader with the helpers the lab's reaction layer calls (LAB_NEEDS) in its head, each piece once."""
    head, body = comp.split("shader_body", 1)
    have = {_piece_key(p)[1] for p in _pieces(head)}
    add = [_piece_key(p)[1] for k in _need_order(LAB_NEEDS) for p in _pieces(NEEDS[k])]
    return head + "".join(x for x in add if x not in have) + "shader_body" + body


def lab_write(name, warp, comp, frame_extra=(), init_extra=()):
    """write_preset with the lab's reaction layer (LAB_BOIL, LAB_REACT; LAB_REACT_HOLD where the comp sets the holds)
    and the helpers it calls. BOG_TEST_SEED (test rigs only) pins the visit's seed (q12), so two takes of one combo get
    the same flavours and draws."""
    if os.environ.get("BOG_TEST_SEED"):
        init_extra = list(init_extra) + ["seed=%.3f;" % float(os.environ["BOG_TEST_SEED"])]
    finish = "lab_hold" if re.search(r"\bfloat hold_hue\b", comp) else "lab"
    return write_preset(name, warp, _lab_head(comp), frame_extra=frame_extra, init_extra=init_extra, finish=finish)


def _text(name, warp, comp, frame=(), init=()):
    """The .milk text of a preset, without touching the pack."""
    import tempfile, build_presets
    with tempfile.TemporaryDirectory() as d:
        old = build_presets.OUT
        build_presets.OUT = d
        try:
            path = lab_write(name, warp, comp, frame_extra=list(frame), init_extra=list(init))
        finally:
            build_presets.OUT = old
        return open(path, newline="").read()


def parse_combo(args):
    """source=puca motion=tunnel geoms=kaleido,tape look=hexled posts=tape palette=amber  ->  scene(); a fold or post
    that another needs (requires) is turned on with it, as the app does."""
    kv = dict(a.split("=", 1) for a in args if "=" in a)
    sp = lambda v: [x for x in (v or "").split(",") if x]
    g, p = sp(kv.get("geoms")), sp(kv.get("posts"))
    c = requires_fix(dict(sources=kv.get("source", list(SOURCES)[0]), motions=kv.get("motion", "none"), geoms=list(g),
                          looks=kv.get("look", "clean"), posts=list(p), palettes=kv.get("palette", "original")))
    bk = {s: kv.get(s[:-1]) for s in BACK_SLOTS}         # back=, backstyle=, backswap=, backpal=
    for s, v in bk.items():
        if v is not None and v not in dict(SLOTS)[s]:
            raise SystemExit("no %s called %r (python3 mixer.py --list)" % (s[:-1], v))
    return scene(c["sources"], c["motions"], g + [x for x in c["geoms"] if x not in g], c["looks"],
                 p + [x for x in c["posts"] if x not in p], c["palettes"], bk["backs"] or "none", bk["backstyles"],
                 bk["backswaps"], bk["backpals"])         # in the order given, the added ones last


SAVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_mixes.txt")
HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
SLOTS = (("sources", SOURCES), ("motions", MOTIONS), ("geoms", GEOMS), ("looks", LOOKS), ("posts", POSTS), ("palettes", PALETTES),
         ("backs", BACKS), ("backstyles", BACKSTYLES), ("backswaps", BACKSWAPS), ("backpals", BACKPALS))


# ---------------------------------------------------------------- texture units (the sampler budget)
# A fragment shader may use at most GL_MAX_TEXTURE_IMAGE_UNITS samplers: 16 on the Radeon Pro 5500M (measured 27 Nov
# 2026) and on Apple silicon. projectM binds one unit per distinct sampler_<name> (and texsize_<name>) the shader
# mentions, "main" always, plus blur1..N for GetBlurN. A shader over the budget fails to link and projectM silently
# shows a blank default instead, so every lab preset and group preset is counted before it is written.
SAMPLER_BUDGET = int(os.environ.get("BOG_SAMPLER_BUDGET") or 16)
LAB_MAX_SOURCES = int(os.environ.get("BOG_LAB_SOURCES") or 8)     # sources per lab preset (compile time grows with each)


def _strip_comments(t):
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", t, flags=re.S))


def samplers(text):
    """(names, blur level) of the samplers a shader's text makes projectM bind, as MilkdropShader.cpp finds them."""
    t = _strip_comments(text)
    names = {"main"}
    for m in re.finditer(r"\b(?:sampler|texsize)_([A-Za-z0-9_]+)", t):
        if m.group(1) != "state":
            names.add(m.group(1))
    blur = [int(b) for b in re.findall(r"GetBlur([123])", t)]
    for n in list(names):
        if n.lower() in ("blur1", "blur2", "blur3"):
            blur.append(int(n[-1]))
            names.discard(n)
    return names, max(blur + [0])


def units(*sets):
    """Texture units used by the union of some (names, blur) pairs."""
    names = set().union(*[n for n, b in sets]) if sets else {"main"}
    return len(names | {"main"}) + max([b for n, b in sets] + [0])


def _shaders(milk):
    """The warp and comp shader text of a .milk file's text."""
    out = {}
    for w in ("warp", "comp"):
        out[w] = "\n".join(l.split("=`", 1)[1] for l in milk.replace("\r\n", "\n").split("\n") if re.match(w + r"_\d+=`", l))
    return out["warp"], out["comp"]


def check_budget(milk, what):
    """Fails if either shader of a preset's text would use more texture units than the budget. Returns (warp, comp)."""
    w, c = _shaders(milk)
    uw, uc = units(samplers(w)), units(samplers(c))
    if max(uw, uc) > SAMPLER_BUDGET:
        raise SystemExit("%s: over the sampler budget (warp %d, comp %d texture units; the budget is %d). Names: warp %s, "
                         "comp %s" % (what, uw, uc, SAMPLER_BUDGET, sorted(samplers(w)[0]), sorted(samplers(c)[0])))
    return uw, uc


def _part_samplers(table, n):
    p = table[n]
    return samplers(_needs([p]) + p.get("exports", "") + p["code"])


# ---------------------------------------------------------------- the lab, split to scale (--lab-all)
# One preset cannot hold every part once there are many: each part's textures need texture units and every part adds to
# the shader the driver has to compile. So the lab is a set of presets. Each holds:
#   - a run of sources, as many (in --list order) as fit the warp budget together with every motion, at most
#     LAB_MAX_SOURCES of them;
#   - every motion (if the motions alone outgrow the budget they are split into banks the same way);
#   - every geom, look and post (split into banks only if they outgrow the comp budget: the parts that use nothing but
#     the main picture and blur go in every bank, the ones with their own textures are shared out).
# Switching treatments inside a lab preset is instant (bcx inputs, as before); a source in another lab preset costs one
# preset load. The app reads lab.json to find which preset holds a combination.
def _banks(parts, budget, what):
    """Split [(table, name)] into banks, each under the budget. Parts with no textures of their own go in every bank."""
    ps = [(t, n, _part_samplers(t, n)) for t, n in parts]
    if units(*[x for t, n, x in ps]) <= budget:
        return [[(t, n) for t, n, x in ps]]
    free = [(t, n, x) for t, n, x in ps if not (x[0] - {"main"})]
    banks = []
    for t, n, x in ps:
        if not (x[0] - {"main"}):
            continue
        for b in banks:
            if units(*[y for _, _, y in free + b + [(t, n, x)]]) <= budget:
                b.append((t, n, x))
                break
        else:
            if units(*[y for _, _, y in free + [(t, n, x)]]) > budget:
                raise SystemExit("%s %r alone is over the sampler budget (%d units)" % (what, n, units(x)))
            banks.append([(t, n, x)])
    order = {(id(t), n): k for k, (t, n, x) in enumerate(ps)}
    return [[(t, n) for t, n, x in sorted(free + b, key=lambda e: order[(id(e[0]), e[1])])] for b in banks]


def lab_plan():
    """The lab presets: a list of dicts with the part names each holds, slot by slot."""
    for slot, table in (("geoms", GEOMS), ("posts", POSTS)):
        if len(table) > LAB_MAX_TOGGLES:
            raise SystemExit("%d %s: the lab can switch at most %d" % (len(table), slot, LAB_MAX_TOGGLES))
    base_w, base_c = (samplers(x) for x in _shaders(_text("base", "shader_body\n{\n    float3 col = float3(0.0, 0.0, 0.0);\n    ret = col;\n}\n",
                                                             "shader_body\n{\n    float3 col = float3(0.0, 0.0, 0.0);\n    ret = col;\n}\n", frame=LAB_FRAME_ALL, init=LAB_INIT_ALL)))
    mbanks = _banks([(MOTIONS, m) for m in MOTIONS], SAMPLER_BUDGET - units(base_w) + 1, "motion")
    cbanks = _banks([(GEOMS, g) for g in GEOMS] + [(LOOKS, l) for l in LOOKS] + [(POSTS, p) for p in POSTS],
                    SAMPLER_BUDGET - units(base_c) + 1, "comp part")
    plan = []
    for mb in mbanks:
        mset = [base_w] + [_part_samplers(t, n) for t, n in mb]
        runs, run = [], []
        for src in SOURCES:
            x = _part_samplers(SOURCES, src)
            if units(*(mset + [x])) > SAMPLER_BUDGET:
                raise SystemExit("source %r is over the sampler budget with the motions (%d units)" % (src, units(*(mset + [x]))))
            if run and (len(run) >= LAB_MAX_SOURCES or units(*(mset + [_part_samplers(SOURCES, r) for r in run] + [x])) > SAMPLER_BUDGET):
                runs.append(run)
                run = []
            run.append(src)
        runs.append(run)
        for run in runs:
            for cb in cbanks:
                for bb in _back_banks(cb, base_c):
                    plan.append(dict(sources=run, motions=[n for t, n in mb], palettes=list(PALETTES),
                                     geoms=[n for t, n in cb if t is GEOMS], looks=[n for t, n in cb if t is LOOKS],
                                     posts=[n for t, n in cb if t is POSTS], backs=bb, backstyles=list(BACKSTYLES),
                                     backswaps=list(BACKSWAPS), backpals=list(BACKPALS)))
    return plan


# The BACK layer's sources run in the comp shader, so they share its texture units with the folds, looks and posts. The
# backs are split into banks like the front's sources: "none" and the slogan boards in every bank, then the other backs
# first fit in --list order, as many as fit the comp budget beside the comp bank, at most LAB_MAX_BACKS (each adds to the comp
# shader the driver compiles). Every bank is paired with every run of front sources, so any front goes with any back;
# a back in another bank costs one lab preset load, as a source in another run does.
LAB_MAX_BACKS = int(os.environ.get("BOG_LAB_BACKS") or 11)


def _back_banks(cb, base_c):
    fixed = [base_c] + [_part_samplers(t, n) for t, n in cb] + \
        [samplers(_needs(BACKDROP["parts_for"]([n for n in BACKS if n in BOARDS], list(BACKSTYLES))) +
                  "".join(BACKS[n]["code"] for n in BACKS if n in BOARDS))]
    every = ["none"] + [n for n in BACKS if n in BOARDS]
    banks = []
    for n in BACKS:                   # first fit, in --list order: each back into the first bank it fits
        if n in every:
            continue
        x = _part_samplers(BACKS, n)
        if units(*(fixed + [x])) > SAMPLER_BUDGET:
            raise SystemExit("back %r does not fit the comp shader's sampler budget (%d units)" % (n, units(*(fixed + [x]))))
        for b in banks:
            if len(b) < LAB_MAX_BACKS and units(*(fixed + [_part_samplers(BACKS, m) for m in b] + [x])) <= SAMPLER_BUDGET:
                b.append(n)
                break
        else:
            banks.append([n])
    order = list(BACKS)
    return [every + sorted(b, key=order.index) for b in banks or [[]]]


def lab_presets():
    """[(file name, .milk text, plan entry)] for every lab preset, each checked against the budget."""
    out = []
    for k, e in enumerate(lab_plan(), 1):
        w, c = build_lab(S=e["sources"], M=e["motions"], G=e["geoms"], L=e["looks"], P=e["posts"], B=e["backs"])
        name = "Mixer Lab %02d" % k
        milk = _text(name, w, c, frame=LAB_FRAME_ALL, init=LAB_INIT_ALL)
        e["warp_units"], e["comp_units"] = check_budget(milk, name + " (" + ", ".join(e["sources"]) + ")")
        e["file"] = "lab_%02d.milk" % k
        e["bytes"] = len(milk)
        out.append((e["file"], milk, e))
    return out


# ---------------------------------------------------------------- the cost budget (mixer_costs.py)
# Each part's GPU cost, ms a frame at 1400x875 on the 2019 MacBook Pro, measured alone over the ttxtv reference with
# mactest/perf.sh (a back with its "depth" style; a back style, swap or colour as what it adds to depth). The app sums
# them for a combination and keeps random picks, rhythm steps, the walk and encounters under BUDGET (lab.json carries
# both); --group-presets does the same. A part not in the table counts as its slot's DEFAULT until it is measured.
try:
    import mixer_costs
    COSTS, COST_DEFAULT, COST_BUDGET = mixer_costs.COSTS, mixer_costs.DEFAULT, mixer_costs.BUDGET
    FOLD_MULT = getattr(mixer_costs, "LOOK_FOLD_MULT", {})
except ImportError:
    COSTS, COST_DEFAULT, COST_BUDGET, FOLD_MULT = {}, {}, 0.0, {}


def part_cost(slot, name):
    return COSTS.get(slot, {}).get(name, COST_DEFAULT.get(slot, 0.0))


def combo_cost(c):
    """pick()'s combination (dict of slot -> name or list) in ms; a back's style, swap and colour only with a back."""
    total = 0.0
    for slot, table in SLOTS:
        v = c.get(slot)
        if slot in BACK_SLOTS[1:] and c.get("backs", "none") == "none":
            continue
        k = 1.0 + FOLD_MULT.get(c.get("looks"), 0.0) if slot == "geoms" else 1.0   # tearing folds under a many-read look
        for n in (v if isinstance(v, (list, tuple)) else [v] if v else []):
            total += part_cost(slot, n) * k
    return total


def fit_budget(c, spec=None, keep_back=False, budget=None):
    """Slims c (in place) to the budget as the app does: the optional posts (heaviest first), then the back (where the
    group allows none), then the optional folds. spec: the group's slots (its always-on parts stay). True if it fits."""
    budget = COST_BUDGET if budget is None else budget
    if budget <= 0 or combo_cost(c) <= budget:
        return True
    spec = spec or {}
    def drop(slot):
        always = set(spec.get(slot, {}).get("always", []))
        while combo_cost(c) > budget:
            opt = [n for n in c[slot] if n not in always and part_cost(slot, n) > 0.05]
            if not opt:
                return
            n = max(opt, key=lambda n: part_cost(slot, n))
            c[slot] = [x for x in c[slot] if x != n]
            for other in TOGGLES:        # what needed it goes too (the tape post without the tape fold)
                c[other] = [x for x in c[other] if n not in dict(SLOTS)[other][x].get("requires", {}).get(slot, [])]
    drop("posts")
    bspec = spec.get("backs")
    if combo_cost(c) > budget and not keep_back and c.get("backs", "none") != "none" and (not bspec or "none" in bspec["allowed"]):
        c["backs"] = "none"
    drop("geoms")
    return combo_cost(c) <= budget


def parts_info():
    """Every part, slot by slot, in --list order: name, label, about, origin, requires (the app's view of mixer.py)."""
    out = {slot: [dict(name=n, label=table[n].get("label", n), about=table[n].get("about", ""),
                       origin=table[n].get("origin", ""), requires=table[n].get("requires", {}),
                       cost=round(part_cost(slot, n), 2)) for n in table]
           for slot, table in SLOTS}
    for e in out["looks"]:
        e["fold_mult"] = FOLD_MULT.get(e["name"], 0.0)
    for e in out["palettes"]:
        e["stops"] = [list(c) for c in PALETTES[e["name"]].get("stops") or []]
        e["steps"] = bool(PALETTES[e["name"]].get("steps"))
    return out


def _inputs():
    """The files the lab is made from (this file, the builders it imports, mixer_parts/*.py), with their mtimes."""
    files = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and os.path.abspath(f).startswith(HERE + os.sep) and f.endswith(".py"):
            files.add(os.path.abspath(f))
    files.add(os.path.abspath(__file__))
    files.update(os.path.abspath(f) for f in PARTS_LOADED)
    return [dict(path=f, mtime_ns=str(os.stat(f).st_mtime_ns)) for f in sorted(files)]


def _parts_files():
    d = os.path.join(HERE, "mixer_parts")
    return sorted(f for f in os.listdir(d) if f.endswith(".py") and not f.startswith("_")) if os.path.isdir(d) else []


def _write_if_changed(path, text):
    try:
        with open(path, newline="") as fh:
            if fh.read() == text:
                return False
    except OSError:
        pass
    tmp = path + ".%d.tmp" % os.getpid()
    with open(tmp, "w", newline="") as fh:
        fh.write(text)
    os.replace(tmp, path)
    return True


def lab_all(d):
    """Writes every lab preset and lab.json into d (only the files that changed), and removes old ones."""
    import json
    os.makedirs(d, exist_ok=True)
    labs = lab_presets()
    changed = sum(_write_if_changed(os.path.join(d, f), milk) for f, milk, e in labs)
    keep = {f for f, milk, e in labs}
    for f in os.listdir(d):
        if f.startswith("lab_") and f.endswith(".milk") and f not in keep:
            os.remove(os.path.join(d, f))
    manifest = dict(format=2, budget=SAMPLER_BUDGET, cost_budget=COST_BUDGET, mixer=os.path.abspath(__file__), slots=parts_info(),
                    labs=[e for f, milk, e in labs], inputs=_inputs(), parts_dir=os.path.join(HERE, "mixer_parts"),
                    parts_files=_parts_files())
    _write_if_changed(os.path.join(d, "lab.json"), json.dumps(manifest, indent=1) + "\n")
    return labs, changed


# ---------------------------------------------------------------- groups and named sets (mixer_groups.txt, mixer_sets.txt)
# A GROUP is a name and, per slot, the parts allowed in it (an OR), e.g.
#     Night tape: motion=trails,melt look=nightvis folds=+tape posts=tape
#     Dark anything: source=* motion=tunnel,melt look=*,!teletext
# Slots: source, motion, look (pick one of the allowed), folds (or geoms) and posts (each listed part may be on or
# off, +name is always on, an unlisted one is always off, "folds=" is all off). A slot left out is filled from the
# other active groups (see pick()). * is every part, glob patterns match part names (gabba*), !name or !glob leaves
# parts out. Patterns are matched against the parts there are now, so new parts join a wildcard by themselves.
# A NAMED SET is a name and the groups active together, with its own auto-cycle: seconds, off, on the drop, or every
# so many bars on the phrase grid (Bog Couture.app's beat clock; landing on bar 1 of the phrase):
#     Beasts at night: Beasts + Night tape  auto=8        (auto=off, auto=drop, auto=2drops, auto=8bars, auto=phrase,
#                                                          auto=2phrases)
# Either may carry a MOOD tag, for Bog Couture.app's mood chapters (its README: MOOD AND CHAPTERS): the moods of music
# it suits, from dark, bright, sparse, chaotic, driving (also heavy = dark, harsh = bright, breakdown or calm = sparse,
# breakcore = chaotic, steady = driving), with commas between them:
#     Ogham CRT: source=ogham,gabbacube motion=none look=crt mood=dark,driving
#     Ceefax night: Ceefax + Closedown globes  auto=phrase  mood=sparse
# A set without one takes its groups' moods. Anywhere on the line; the app only reads it.
# The app and --group-presets both use these functions (the app through --groups-json).
# BOG_GROUPS_FILE, BOG_SETS_FILE and BOG_PLAYLISTS_FILE point at other files (the app's tests use them).
GROUPS_FILE = os.environ.get("BOG_GROUPS_FILE") or os.path.join(HERE, "mixer_groups.txt")
SETS_FILE = os.environ.get("BOG_SETS_FILE") or os.path.join(HERE, "mixer_sets.txt")
GROUP_SLOTS = {"source": "sources", "sources": "sources", "motion": "motions", "motions": "motions", "look": "looks",
               "looks": "looks", "folds": "geoms", "fold": "geoms", "geoms": "geoms", "geom": "geoms", "posts": "posts",
               "post": "posts", "palette": "palettes", "palettes": "palettes",
               # the BACK layer (mixer_parts/backdrop.py)
               "back": "backs", "backs": "backs", "backstyle": "backstyles", "backstyles": "backstyles",
               "backswap": "backswaps", "backswaps": "backswaps", "backpal": "backpals", "backpals": "backpals",
               "backcolour": "backpals", "backcolor": "backpals"}
PICK_ONE = ("sources", "motions", "looks", "palettes", "backs", "backstyles", "backswaps", "backpals")
MOODS = ("dark", "bright", "sparse", "chaotic", "driving")
MOOD_ALIASES = dict(heavy="dark", harsh="bright", breakdown="sparse", calm="sparse", breakcore="chaotic", chaos="chaotic",
                    steady="driving")


def parse_moods(value, problems, where):
    """'dark, driving' -> ['dark', 'driving'] (aliases folded in, unknown words reported)."""
    out = []
    for w in (x.strip().lower() for x in value.split(",")):
        if not w:
            continue
        m = MOOD_ALIASES.get(w, w)
        if m not in MOODS:
            problems.append("%s: no mood called %r (dark, bright, sparse, chaotic, driving)" % (where, w))
        elif m not in out:
            out.append(m)
    return out
TOGGLES = ("geoms", "posts")


def _resolve(slot, value, problems, where):
    import fnmatch
    table = dict(SLOTS)[slot]
    names = list(table)
    labels = {table[n].get("label", n).lower(): n for n in names}
    inc, exc, always = set(), set(), set()
    toks = [t.strip() for t in value.split(",") if t.strip()]
    for t in toks:
        neg = t.startswith("!")
        plus = t.startswith("+")
        pat = t.lstrip("!+").strip().lower()
        hit = {n for n in names if fnmatch.fnmatchcase(n.lower(), pat)}
        if pat in labels:
            hit.add(labels[pat])
        if not hit and not any(ch in pat for ch in "*?["):
            problems.append("%s: no %s called %r" % (where, slot[:-1], pat))
        if neg:
            exc |= hit
        else:
            inc |= hit
            if plus:
                if slot in PICK_ONE:
                    problems.append("%s: + only means something for folds and posts" % where)
                always |= hit
    if toks and all(t.startswith("!") for t in toks):
        inc = set(names)                       # only exclusions: everything but those
    allowed = [n for n in names if n in inc and n not in exc]
    out = dict(raw=value.strip(), any=value.strip() == "*", allowed=allowed)
    if slot in TOGGLES:
        out["always"] = [n for n in allowed if n in always]
    return out


def _slot_spans(rest):
    """'motion=a,b look = c' -> [('motion', 'a,b'), ('look', 'c')] (values may contain spaces after commas)."""
    ks = list(re.finditer(r"([A-Za-z]+)\s*=", rest))
    return [(m.group(1), rest[m.end():ks[i + 1].start() if i + 1 < len(ks) else len(rest)].strip()) for i, m in enumerate(ks)]


def parse_groups(text):
    """The groups in a mixer_groups.txt text, resolved against the parts there are now, and the problems found."""
    groups, problems, seen = [], [], set()
    for ln, line in enumerate(text.split("\n"), 1):
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        if ":" not in body:
            problems.append("mixer_groups.txt line %d: no ':' after the group's name" % ln)
            continue
        name, rest = (x.strip() for x in body.split(":", 1))
        where = "group %r (line %d)" % (name, ln)
        if name.lower() in seen:
            problems.append("%s: there is already a group of that name" % where)
        seen.add(name.lower())
        slots, moods, look = {}, [], {}
        if rest.strip() and not _slot_spans(rest):
            problems.append("%s: expected slot=parts" % where)
        for k, v in _slot_spans(rest):
            if k.lower() in ("mood", "moods"):
                moods = parse_moods(v, problems, where)
                continue
            if mixer_looks.parse_field(k, v, look, problems, where):   # rhythm=, pace=, near=... (the app's looks)
                continue
            slot = GROUP_SLOTS.get(k.lower())
            if not slot:
                problems.append("%s: unknown slot %r (source, motion, look, palette, folds, posts, back, backstyle, backswap, "
                                "backpal)" % (where, k))
                continue
            slots[slot] = _resolve(slot, v, problems, where)
        mixer_looks.finish(look)
        groups.append(dict(name=name, line=ln, text=line.rstrip("\r"), slots=slots, moods=moods, **look))
    return groups, problems


def parse_auto(v):
    """An auto= value: (seconds, drops, bars), or None if it is not one. off -> (0, None, None); 8 or 8s -> (8.0, None,
    None); drop -> (None, 1, None); 2drops -> (None, 2, None); 8bars -> (None, None, 8); bar -> 1 bar; phrase ->
    (None, None, 16); 2phrases -> 32 bars. Bars are counted on the phrase grid (see the app's README: 16 = bar 1 of
    every phrase, 8 = bars 1 and 9)."""
    v = v.strip().lower().replace(" ", "")
    if v in ("off", "0", "no", "none"):
        return 0.0, None, None
    m = re.match(r"^(\d+(?:\.\d+)?)(?:s|sec|secs|seconds?)?$", v)
    if m and float(m.group(1)) > 0:
        return float(m.group(1)), None, None
    m = re.match(r"^(\d*)drops?$", v)
    if m and (not m.group(1) or int(m.group(1)) > 0):
        return None, int(m.group(1) or 1), None
    m = re.match(r"^(\d*)bars?$", v)
    if m and (not m.group(1) or int(m.group(1)) > 0):
        return None, None, int(m.group(1) or 1)
    m = re.match(r"^(\d*)phrases?$", v)
    if m and (not m.group(1) or int(m.group(1)) > 0):
        return None, None, 16 * int(m.group(1) or 1)
    return None


def parse_sets(text, groups):
    """The named sets in a mixer_sets.txt text: name, the groups (by name, + between them) and
    auto=<seconds>/off/drop/<n>drops/<n>bars/phrase/<n>phrases."""
    sets, problems = [], []
    byname = {g["name"].lower(): g["name"] for g in groups}
    for ln, line in enumerate(text.split("\n"), 1):
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        if ":" not in body:
            problems.append("mixer_sets.txt line %d: no ':' after the set's name" % ln)
            continue
        name, rest = (x.strip() for x in body.split(":", 1))
        auto = auto_drops = auto_bars = None
        moods, own_moods = [], False
        mm = re.search(r"\bmoods?\s*=\s*([A-Za-z, ]*?)\s*(?=\bauto\s*=|$)", rest)
        if mm:
            moods, own_moods = parse_moods(mm.group(1), problems, "set %r (line %d)" % (name, ln)), True
            rest = (rest[:mm.start()] + " " + rest[mm.end():]).rstrip()
        m = re.search(r"\bauto\s*=\s*(\S+)\s*$", rest)
        if m:
            a = parse_auto(m.group(1))
            if a is None:
                problems.append("set %r (line %d): auto= wants seconds, off, drop, 2drops, 8bars or phrase" % (name, ln))
            else:
                auto, auto_drops, auto_bars = a
            rest = rest[:m.start()]
        names, missing = [], []
        for g in (x.strip() for x in rest.split("+")):
            if not g:
                continue
            (names if g.lower() in byname else missing).append(byname.get(g.lower(), g))
        for g in missing:
            problems.append("set %r (line %d): no group called %r" % (name, ln, g))
        if not own_moods:                       # a set without its own mood= takes its groups'
            gm = {g["name"]: g.get("moods", []) for g in groups}
            moods = [m for m in MOODS if any(m in gm.get(g, []) for g in names)]
        sets.append(dict(name=name, line=ln, text=line.rstrip("\r"), groups=names, missing=missing, auto=auto,
                         auto_drops=auto_drops, auto_bars=auto_bars, moods=moods, own_moods=own_moods))
    return sets, problems


def load_groups():
    """(groups, sets, problems) from mixer_groups.txt and mixer_sets.txt (missing files = none)."""
    read = lambda f: open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    groups, p1 = parse_groups(read(GROUPS_FILE))
    sets, p2 = parse_sets(read(SETS_FILE), groups)
    return groups, sets, p1 + p2


def _toggle_p(n, grouped):
    """Chance of each optional fold or post being on: about one on at a time (the app uses the same rule)."""
    return 0.0 if n == 0 else min(0.5 if grouped else 0.25, 1.0 / n)


def requires_fix(combo):
    """Turns on what the parts that are on need (the tape post needs the tape geom)."""
    for slot in TOGGLES:
        for n in list(combo[slot]):
            for rslot, rnames in dict(SLOTS)[slot][n].get("requires", {}).items():
                for r in rnames:
                    if r in dict(SLOTS)[rslot] and r not in combo[rslot]:
                        combo[rslot].append(r)
    for slot in TOGGLES:
        combo[slot] = [n for n in dict(SLOTS)[slot] if n in combo[slot]]
    return combo


def pick(groups, active, current, rng):
    """One combination by the set rule (the app does the same):
      1. choose one active group at random;
      2. every slot it specifies is drawn from it;
      3. a slot it leaves out is drawn from the union of the other active groups that specify that slot;
      4. a slot no active group specifies stays as it is (with no group active at all: drawn from everything, except
         the palette, which stays: colours change only when a group asks for it).
    Returns (combo, the group's index or None). combo = dict(sources=name, motions=name, looks=name, palettes=name,
    geoms=[..], posts=[..])."""
    combo = dict(current, geoms=list(current["geoms"]), posts=list(current["posts"]))
    combo.setdefault("palettes", "original")
    for slot in BACK_SLOTS:
        combo.setdefault(slot, list(dict(SLOTS)[slot])[0])
    g = rng.choice(active) if active else None
    for slot, table in SLOTS:
        if g is None:
            if slot == "palettes" or slot in BACK_SLOTS:     # colours and the back change only when a group asks
                continue
            spec, grouped = dict(allowed=list(table), always=[]), False
        elif slot in groups[g]["slots"]:
            spec, grouped = groups[g]["slots"][slot], True
        else:
            others = [groups[o]["slots"][slot] for o in active if o != g and slot in groups[o]["slots"]]
            if not others:
                continue
            allowed = set().union(*[set(o["allowed"]) for o in others])
            spec = dict(allowed=[n for n in table if n in allowed],
                        always=[n for n in table if any(n in o.get("always", []) for o in others)])
            grouped = True
        if slot in PICK_ONE:
            if spec["allowed"]:
                combo[slot] = rng.choice(spec["allowed"])
        else:
            maybe = [n for n in spec["allowed"] if n not in spec.get("always", [])]
            p = _toggle_p(len(maybe), grouped)
            on = set(spec.get("always", [])) | {n for n in maybe if rng.random() < p}
            combo[slot] = [n for n in table if n in on]
    return requires_fix(combo), g


def _key(c):
    return (c["sources"], c["motions"], c["looks"], c.get("palettes", "original"), tuple(c["geoms"]), tuple(c["posts"])) + \
        tuple(c.get(s, "") for s in BACK_SLOTS)


def _combo_scene(c):
    """pick()'s combination as a scene."""
    return scene(c["sources"], c["motions"], c["geoms"], c["looks"], c["posts"], c["palettes"], c.get("backs", "none"),
                 c.get("backstyles"), c.get("backswaps"), c.get("backpals"))


def group_presets(only=None):
    """One preset per group (into BOG_OUT, or "Mixer groups" at the pack root): up to eight combinations drawn from the
    group alone by pick(), seeded by the group's name, as scenes that change like the Mix presets. A slot the group
    leaves out stays as the first draw (seeded, from everything) left it."""
    import random, zlib, build_presets
    groups, sets, problems = load_groups()
    for p in problems:
        print("warning:", p, file=sys.stderr)
    build_presets.OUT = os.environ.get("BOG_OUT") or os.path.join(PACK_ROOT, "Mixer groups")
    paths = []
    for gi, g in enumerate(groups):
        if only and not any(o.lower() in g["name"].lower() for o in only):
            continue
        rng = random.Random(zlib.crc32(g["name"].encode("utf-8")))
        state, _ = pick(groups, [], dict(sources=None, motions=None, looks=None, palettes="original", geoms=[], posts=[], backs="none"), rng)
        scenes, keys = [], set()
        for attempt in range(60):
            if len(scenes) >= 8:
                break
            c, _ = pick(groups, [gi], state, rng)
            state = c
            if not fit_budget(c, groups[gi]["slots"]) and (scenes or attempt < 40):
                continue                 # over the cost budget even slimmed (a group with nothing lighter still gets one)
            if _key(c) in keys:
                continue
            sc = _combo_scene(c)
            w, cc = build(scenes + [sc], holds=True)
            n = len(scenes) + 1
            mi, mf = modes(n, 12) if n > 1 else ([], [])
            bi, bf = back_frame(scenes + [sc])
            try:
                check_budget(_text("x", w, cc, frame=mf + bf, init=mi + bi), "group %r" % g["name"])
            except SystemExit as e:
                if not scenes:
                    raise
                print("warning: %s: leaving out %s (%s)" % (g["name"], "/".join(_key(c)[:4]), e), file=sys.stderr)
                continue
            scenes.append(sc)
            keys.add(_key(c))
        w, cc = build(scenes, holds=True)
        mi, mf = modes(len(scenes), 12) if len(scenes) > 1 else ([], [])
        bi, bf = back_frame(scenes)
        name = "Group - " + re.sub(r'[\\/:*?"<>|]', "_", g["name"])
        paths.append(lab_write(name, w, cc, frame_extra=mf + bf, init_extra=mi + bi))
    return paths


# ---------------------------------------------------------------- encounters (mixer_encounters.txt)
# An ENCOUNTER is who (a cast member: the front's source) + where (a place: the back) + how (back style, and a swap and
# a back colour if wanted), with the moods it suits and a weight (Bog Couture.app's director turns some picks into
# encounters, and calls a cast member back later in another place; its README: CAST AND ENCOUNTERS):
#     Saint on the weather: who=saints where=ttxweather how=tv,depth mood=dark,sparse
#     Couture on Ceefax: who=@couture where=@ceefax how=tv,depth,drop weight=2
# Tags name lists for who= and where=, one a line, anywhere in the file:  cast @couture = heels, bags, lipstick
# (or place @ceefax = ...; the word in front is only for reading; tags may hold tags and wildcards). Any group slot
# (motion=, look=, palette=, folds=, posts=, backswap=, backpal=) may follow and is used as a group's would be.
# Each encounter comes out as a group (its slots, resolved) plus weight, who and where.
ENCOUNTERS_FILE = os.environ.get("BOG_ENCOUNTERS_FILE") or os.path.join(HERE, "mixer_encounters.txt")
_TAG_LINE = re.compile(r"^(?:(cast|place|places|tag)\s+)?@([A-Za-z0-9_-]+)\s*=\s*(.*)$", re.I)


def parse_encounters(text):
    """The encounters in a mixer_encounters.txt text, resolved against the parts there are now: (encounters, tags,
    problems)."""
    fn = "mixer_encounters.txt"
    tags, problems, encounters, seen = {}, [], [], set()
    lines = text.split("\n")
    for ln, line in enumerate(lines, 1):
        m = _TAG_LINE.match(line.split("#", 1)[0].strip())
        if m:
            name = m.group(2).lower()
            if name in tags:
                problems.append("%s line %d: there is already a tag @%s (line %d)" % (fn, ln, name, tags[name]["line"]))
            tags[name] = dict(name=name, kind=(m.group(1) or "").lower().rstrip("s"), value=m.group(3).strip(), line=ln)

    def expand(value, where, depth=0):
        out = []
        for t in (x.strip() for x in value.split(",")):
            if not t:
                continue
            neg = t.startswith("!")
            core = t.lstrip("!").strip()
            if not core.startswith("@"):
                out.append(t)
                continue
            tg = tags.get(core[1:].lower())
            if not tg:
                problems.append("%s: no tag called %s (define it on a line of its own: cast %s = ...)" % (where, core, core))
            elif depth > 6:
                problems.append("%s: the tags go round in a circle at %s" % (where, core))
            else:
                out += [("!" + s.lstrip("!") if neg else s) for s in expand(tg["value"], where, depth + 1)]
        return out

    styles, swaps, pals = (list(dict(SLOTS)[s]) for s in ("backstyles", "backswaps", "backpals"))
    for ln, line in enumerate(lines, 1):
        body = line.split("#", 1)[0].strip()
        if not body or _TAG_LINE.match(body):
            continue
        if ":" not in body:
            problems.append("%s line %d: no ':' after the encounter's name (or a tag line without @)" % (fn, ln))
            continue
        name, rest = (x.strip() for x in body.split(":", 1))
        where = "encounter %r (line %d)" % (name, ln)
        if name.lower() in seen:
            problems.append("%s: there is already an encounter of that name" % where)
        seen.add(name.lower())
        if "bog" in name.lower():
            problems.append("%s: the name shows on screen, and \"bog\" never does" % where)
        slots, moods, weight, how = {}, [], 1.0, None
        given = set()
        if not _slot_spans(rest):
            problems.append("%s: expected who=... where=..." % where)
        for k, v in _slot_spans(rest):
            kl = k.lower()
            if kl in ("mood", "moods"):
                moods = parse_moods(v, problems, where)
            elif kl == "weight":
                try:
                    weight = max(0.0, float(v))
                except ValueError:
                    problems.append("%s: weight= wants a number" % where)
            elif kl == "how":
                how = [t.strip().lower() for t in v.split(",") if t.strip()]
            elif kl in ("who", "cast"):
                slots["sources"] = _resolve("sources", ",".join(expand(v, where)), problems, where)
            elif kl in ("where", "place", "places"):
                slots["backs"] = _resolve("backs", ",".join(expand(v, where)), problems, where)
            elif GROUP_SLOTS.get(kl):
                slot = GROUP_SLOTS[kl]
                if slot in ("sources", "backs"):
                    problems.append("%s: use who= for the front and where= for the back" % where)
                    continue
                slots[slot] = _resolve(slot, ",".join(expand(v, where)), problems, where)
                given.add(slot)
            else:
                problems.append("%s: unknown key %r (who, where, how, mood, weight, or a group slot)" % (where, k))
        # how: back styles, and a swap and a back colour, in any order (each slot given on its own wins)
        hs, hw, hp = [], [], []
        for t in how or []:
            if t == "*":
                hs += styles
            elif t in styles:
                hs.append(t)
            elif t in swaps:
                hw.append(t)
            elif t in pals:
                hp.append(t)
            else:
                problems.append("%s: how=%s is not a back style (%s), a swap (%s) or a back colour (%s)" %
                                (where, t, " ".join(styles), " ".join(swaps), " ".join(pals)))
        for slot, got, default in (("backstyles", hs, styles), ("backswaps", hw, ["still"]), ("backpals", hp, ["same"])):
            if slot not in given:
                slots[slot] = dict(raw=",".join(got), any=not got and slot == "backstyles", allowed=[n for n in dict(SLOTS)[slot]
                                                                                                    if n in (got or default)])
        who = slots.get("sources", {}).get("allowed", [])
        at = [b for b in slots.get("backs", {}).get("allowed", []) if b != "none"]
        if "backs" in slots:
            slots["backs"]["allowed"] = at                  # an encounter always has a place
        if "sources" not in slots:
            problems.append("%s: who= is missing (the cast member in front)" % where)
        elif not who:
            problems.append("%s: who= names no source" % where)
        if "backs" not in slots:
            problems.append("%s: where= is missing (the place behind)" % where)
        elif not at:
            problems.append("%s: where= names no back" % where)
        same = who and at and not any(w != b for w in who for b in at)
        if same:
            problems.append("%s: who and where are the same picture (it never goes behind itself)" % where)
        if not who or not at or same or "bog" in name.lower():    # left out (the app never shows "bog")
            continue
        encounters.append(dict(name=name, line=ln, text=line.rstrip("\r"), slots=slots, moods=moods, weight=weight,
                               who=who, where=at))
    return encounters, sorted(tags.values(), key=lambda t: t["line"]), problems


def load_encounters():
    if not os.path.exists(ENCOUNTERS_FILE):
        return [], [], []
    return parse_encounters(open(ENCOUNTERS_FILE, encoding="utf-8").read())


def encounters_text():
    """--encounters: the file as the app reads it, a line each, and its problems."""
    enc, tags, problems = load_encounters()
    out = ["%s: %d encounters, %d tags" % (ENCOUNTERS_FILE, len(enc), len(tags))]
    for t in tags:
        out.append("  @%-12s %s" % (t["name"], t["value"]))
    for e in enc:
        s = e["slots"]
        extra = " ".join("%s=%s" % (k, ",".join(v["allowed"]) or "-") for k, v in s.items()
                         if k not in ("sources", "backs", "backstyles", "backswaps", "backpals"))
        out.append("  %-28s %s  IN  %s  (%s; swap %s; colour %s)%s%s%s" % (
            e["name"], ",".join(e["who"]), ",".join(e["where"]), ",".join(s["backstyles"]["allowed"]),
            ",".join(s["backswaps"]["allowed"]), ",".join(s["backpals"]["allowed"]), "  " + extra if extra else "",
            "  mood=" + ",".join(e["moods"]) if e["moods"] else "", "  weight=%g" % e["weight"] if e["weight"] != 1 else ""))
    for p in problems:
        out.append("PROBLEM " + p)
    return "\n".join(out) + "\n"


def groups_json():
    import json
    groups, sets, problems = load_groups()
    encounters, tags, p3 = load_encounters()
    return json.dumps(dict(format=1, groups_file=GROUPS_FILE, sets_file=SETS_FILE, groups=groups, sets=sets,
                           problems=problems + p3, encounters_file=ENCOUNTERS_FILE, encounters=encounters, tags=tags),
                      indent=1) + "\n"


# ---------------------------------------------------------------- playlists (mixer_playlists.txt)
# A PLAYLIST is a name and its entries, played one after another (the app's / , . M keys). A name line ends in ':'
# and is not indented; its entries are the lines after it (indented, by custom). Each entry is
#     a named set (mixer_sets.txt)          Beasts at night
#     groups mixed there and then           Beasts + Night tape          (or one group alone: Beasts)
#     a pack preset, by name or glob        84 Rewind      8? *      Rewind (part of a name)
# then, at the end of the line, how it moves on by itself (the keys always work too):
#     4 min   90 s   1:30   8 drops   1 drop   2 drops or 3 min (whichever comes first)   until next (keys only)
#     8 bars   1 phrase   4 phrases   on the phrase (= 1 phrase)   2 min on the phrase (the time, then the next bar 1)
#   (bars and phrases are Bog Couture.app's beat clock: they move on at a bar on the phrase grid - 8 bars on bar 1 or 9,
#   phrases on bar 1 - and "N phrases" is the N-th bar 1 after the entry started)
# A name line may give the rule for entries that give none, and what happens after the last entry:
#     Warm-up:  2 drops  then stop        (then loop is the default; then <another playlist> goes on to it)
# An entry may carry auto=<seconds>/off/drop/2drops/8bars/phrase, the auto-cycle while it plays (a named set brings its own).
# set=, groups= or preset= in front of an entry says which it is when a name could be either.
PLAYLISTS_FILE = os.environ.get("BOG_PLAYLISTS_FILE") or os.path.join(HERE, "mixer_playlists.txt")
PRESETS_DIR = os.path.join(PACK_ROOT, "Bog Couture", "presets")
_UNITS = {"s": 1, "sec": 1, "secs": 1, "second": 1, "seconds": 1, "m": 60, "min": 60, "mins": 60, "minute": 60,
          "minutes": 60}


def parse_rule(text):
    """How an entry moves on: dict(seconds=<float or None>, drops=<int or None>, bars=<int or None>, phrase=<bool>),
    all None = only by the keys. bars count on the app's phrase grid (16 = a phrase); phrase = a time rule waits for
    the next bar 1 ("2 min on the phrase"). None if the text is not a rule."""
    s = re.sub(r"\s+", " ", text.strip().lower())
    if s in ("until next", "until next one", "manual", "keys", "by hand"):
        return dict(seconds=None, drops=None, bars=None, phrase=False)
    out = dict(seconds=None, drops=None, bars=None, phrase=False)
    if s in ("on the phrase", "next phrase", "the next phrase", "phrase"):
        out["bars"] = 16
        return out
    m = re.match(r"^(.+?) (?:on|then on) the (?:next )?phrase$", s)
    if m:
        out["phrase"] = True
        s = m.group(1).strip()
    for term in s.split(" or "):
        term = term.strip()
        m = re.match(r"^(?:(\d+) ?)?(bars?|phrases?)$", term)
        if m and out["bars"] is None and (not m.group(1) or int(m.group(1)) > 0):
            out["bars"] = int(m.group(1) or 1) * (16 if m.group(2).startswith("phrase") else 1)
            continue
        m = re.match(r"^(\d+):([0-5]\d)$", term)
        if m and out["seconds"] is None:
            out["seconds"] = int(m.group(1)) * 60.0 + int(m.group(2))
            continue
        m = re.match(r"^(\d+(?:\.\d+)?) ?([a-z]+)$", term)
        if m and m.group(2) in _UNITS and out["seconds"] is None and float(m.group(1)) > 0:
            out["seconds"] = float(m.group(1)) * _UNITS[m.group(2)]
            continue
        m = re.match(r"^(?:(\d+) ?)?drops?$", term) or re.match(r"^(?:on the |next )drop$", term)
        if m and out["drops"] is None and (not m.groups() or not m.group(1) or int(m.group(1)) > 0):
            out["drops"] = int(m.group(1)) if m.groups() and m.group(1) else 1
            continue
        return None
    return out


def rule_text(rule):
    """The rule as the app shows it and writes it back: '4 min', '90 s', '8 drops', '2 drops or 3 min', '8 bars',
    '2 phrases', '3 min on the phrase', 'until next'."""
    def secs(v):
        if v >= 60 and v % 60 == 0:
            return "%d min" % (v // 60)
        if v > 60:
            return "%d:%02d" % (v // 60, v % 60)
        return ("%g s" % v)
    parts = []
    if rule.get("drops"):
        parts.append("1 drop" if rule["drops"] == 1 else "%d drops" % rule["drops"])
    b = rule.get("bars")
    if b:
        parts.append(("1 phrase" if b == 16 else "%d phrases" % (b // 16)) if b % 16 == 0 else ("1 bar" if b == 1 else "%d bars" % b))
    if rule.get("seconds"):
        parts.append(secs(rule["seconds"]))
    return " or ".join(parts) + (" on the phrase" if rule.get("phrase") and parts else "") if parts else "until next"


def _split_rule(body):
    """'Beasts at night   8 drops' -> ('Beasts at night', rule, column of the rule); the rule is the longest run of
    words at the end that reads as one, as long as something is left before it."""
    words = list(re.finditer(r"\S+", body))
    for k in range(min(len(words) - 1, 7), 0, -1):
        start = words[-k].start()
        r = parse_rule(body[start:])
        if r is not None:
            return body[:start].strip(), r, start
    return body.strip(), None, -1


def preset_names(presets_dir):
    """{display name: file path relative to presets_dir} for every .milk in it (and its folders)."""
    out = {}
    for root, dirs, files in os.walk(presets_dir):
        dirs.sort()
        for f in sorted(files):
            if f.lower().endswith(".milk"):
                rel = os.path.relpath(os.path.join(root, f), presets_dir)
                name = f[:-5]
                if name.startswith("Bog Couture - "):
                    name = name[len("Bog Couture - "):]
                out.setdefault(name, rel)
    return out


def _match_presets(what, presets):
    """The presets an entry names: the one with that name, or every one a glob matches, or every one whose name
    starts with it, or contains it. (names, how) or ([], None)."""
    import fnmatch
    w = what.strip().lower()
    if w.startswith("bog couture - "):
        w = w[len("bog couture - "):]
    if w.endswith(".milk"):
        w = w[:-5]
    names = list(presets)
    exact = [n for n in names if n.lower() == w]
    if exact:
        return exact, "name"
    if any(ch in w for ch in "*?["):
        hit = [n for n in names if fnmatch.fnmatchcase(n.lower(), w)]
        return hit, "glob" if hit else None
    for how, test in (("start", lambda n: n.lower().startswith(w + " ")), ("start", lambda n: n.lower().startswith(w)),
                      ("part", lambda n: w in n.lower())):
        hit = [n for n in names if test(n)]
        if hit:
            return hit, how
    return [], None


def parse_playlists(text, groups, sets, presets):
    """The playlists in a mixer_playlists.txt text, each entry resolved to a named set, groups or pack presets.
    Returns (playlists, problems, notes). An entry that names nothing known stays in, with kind 'unknown' and its
    problem (the app skips it and says so)."""
    gby = {g["name"].lower(): g["name"] for g in groups}
    sby = {s["name"].lower(): s for s in sets}
    playlists, problems, notes = [], [], []
    cur = None

    def resolve(what, force, where):
        """(kind, fields, problem)"""
        w = what.strip()
        if force in (None, "set") and w.lower() in sby:
            s = sby[w.lower()]
            return "set", dict(set=s["name"], groups=s["groups"], set_auto=s.get("auto"), set_auto_drops=s.get("auto_drops"),
                               set_auto_bars=s.get("auto_bars")), \
                ("set %r names groups there are not: %s" % (s["name"], ", ".join(s["missing"])) if s.get("missing") else None)
        if force in (None, "groups"):
            parts = [x.strip() for x in w.split("+") if x.strip()]
            known = [p for p in parts if p.lower() in gby]
            if parts and len(known) == len(parts):
                return "groups", dict(groups=[gby[p.lower()] for p in parts]), None
            if force == "groups" or (len(parts) > 1 and known):
                return "unknown", {}, "%s: no group called %s" % (where, ", ".join(repr(p) for p in parts if p.lower() not in gby))
        if force in (None, "preset"):
            hit, how = _match_presets(w, presets)
            if hit:
                if len(hit) > 1 and how != "glob":
                    notes.append("%s: %r is part of %d preset names (%s), so it plays one of them at random; put a * in it "
                                 "to say that is what you meant" % (where, w, len(hit), ", ".join(hit[:4]) + (", ..." if len(hit) > 4 else "")))
                return "preset", dict(presets=[presets[n] for n in hit], preset_names=hit), None
        if force == "set":
            return "unknown", {}, "%s: no named set called %r (mixer_sets.txt)" % (where, w)
        if force == "preset":
            return "unknown", {}, "%s: no preset called %r" % (where, w)
        return "unknown", {}, "%s: no named set, group or preset called %r" % (where, w)

    for ln, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip("\r")
        body = line.split("#", 1)[0].rstrip()
        if not body.strip():
            continue
        hm = re.match(r"^([^\s:][^:]*):(\s|$)", body)       # "Warm-up:" (a time like 1:30 has no space after the colon)
        if hm and not re.match(r"^\s*(set|groups|preset)\s*=", body, re.I):
            name, opts = hm.group(1).strip(), body[hm.end():].strip()
            where = "playlist %r (line %d)" % (name, ln)
            then = dict(kind="loop", name=None)
            m = re.search(r"\bthen\s+(.+)$", opts, re.I)
            if m:
                v = m.group(1).strip()
                then = dict(kind="loop", name=None) if v.lower() in ("loop", "again", "repeat") else \
                    dict(kind="stop", name=None) if v.lower() in ("stop", "end") else dict(kind="playlist", name=v)
                opts = opts[:m.start()].strip()
            rule = parse_rule(opts) if opts else dict(seconds=None, drops=None, bars=None, phrase=False)
            if rule is None:
                problems.append("%s: %r is not a rule (e.g. 4 min, 90 s, 8 drops, 8 bars, 2 phrases, until next, then stop)" % (where, opts))
                rule = dict(seconds=None, drops=None, bars=None, phrase=False)
            if any(p["name"].lower() == name.lower() for p in playlists):
                problems.append("%s: there is already a playlist of that name" % where)
            cur = dict(name=name, line=ln, text=line, end_line=ln, rule=rule, rule_text=rule_text(rule), then=then,
                       indent="    ", entries=[])
            playlists.append(cur)
            continue
        if cur is None:
            problems.append("mixer_playlists.txt line %d: an entry before any playlist name (a line like 'Warm-up:')" % ln)
            continue
        where = "%s line %d" % (cur["name"], ln)
        indent = re.match(r"^\s*", body).group(0)
        if not cur["entries"] and indent:
            cur["indent"] = indent
        auto = None
        m = re.search(r"(^|\s)auto\s*=\s*(\S+)", body, re.I)
        stripped = body
        if m:
            auto = parse_auto(m.group(2))
            if auto is None:
                problems.append("%s: auto= wants seconds, off, drop, 2drops, 8bars or phrase" % where)
            stripped = body[:m.start()] + " " * (m.end() - m.start()) + body[m.end():]
        force = None
        fm = re.match(r"^\s*(set|groups|preset)\s*=\s*", stripped, re.I)
        what, rule, col = _split_rule(stripped[fm.end():] if fm else stripped)
        if fm:
            force = fm.group(1).lower()
            col = col + fm.end() if col >= 0 else -1
        kind, fields, problem = resolve(what, force, where)
        if kind == "unknown" and rule is not None:          # "Set 2 drops": the whole line may be the name
            k2, f2, p2 = resolve((stripped[fm.end():] if fm else stripped).strip(), force, where)
            if k2 != "unknown":
                what, rule, col, kind, fields, problem = (stripped[fm.end():] if fm else stripped).strip(), None, -1, k2, f2, p2
        own = rule is not None
        rule = rule or cur["rule"]
        if problem:
            problems.append(problem)
        # the line without its rule (and comment), for the app to put a new rule on: an auto= after the rule moves before it
        keep = (body[:col] if own else body).rstrip()
        if own and m and m.start() >= col:
            keep += "  " + body[m.start():m.end()].strip()
        e = dict(line=ln, text=line, what=what, kind=kind, label=what, rule=rule, own_rule=own, rule_text=rule_text(rule),
                 rule_col=col if own else -1, body=keep, auto=None, auto_drops=None, auto_bars=None, has_auto=False,
                 problem=problem, set=None, groups=[], presets=[], preset_names=[])
        e.update(fields)
        if kind == "set" and any(fields.get(k) is not None for k in ("set_auto", "set_auto_drops", "set_auto_bars")):
            e.update(has_auto=True, auto=fields.get("set_auto"), auto_drops=fields.get("set_auto_drops"),
                     auto_bars=fields.get("set_auto_bars"))
        if auto is not None:                                # the entry's own auto= wins over its set's
            e.update(has_auto=True, auto=auto[0], auto_drops=auto[1], auto_bars=auto[2])
        for k in ("set_auto", "set_auto_drops", "set_auto_bars"):
            e.pop(k, None)
        if kind == "preset" and len(e["preset_names"]) == 1:
            e["label"] = e["preset_names"][0]
        cur["entries"].append(e)
        cur["end_line"] = ln
    names = {p["name"].lower(): p["name"] for p in playlists}
    for p in playlists:
        if p["then"]["kind"] == "playlist":
            if p["then"]["name"].lower() in names:
                p["then"]["name"] = names[p["then"]["name"].lower()]
            else:
                problems.append("playlist %r: then %r: there is no playlist of that name (it loops instead)" % (p["name"], p["then"]["name"]))
                p["then"] = dict(kind="loop", name=None)
        if not p["entries"]:
            notes.append("playlist %r has no entries yet" % p["name"])
    return playlists, problems, notes


def load_playlists(presets_dir=None):
    """(playlists, problems, notes) from mixer_playlists.txt (a missing file = none), against the groups, the named
    sets and the presets in presets_dir (default: the pack's)."""
    groups, sets, _ = load_groups()
    text = open(PLAYLISTS_FILE, encoding="utf-8").read() if os.path.exists(PLAYLISTS_FILE) else ""
    return parse_playlists(text, groups, sets, preset_names(presets_dir or PRESETS_DIR))


def playlists_json(presets_dir=None):
    import json
    playlists, problems, notes = load_playlists(presets_dir)
    return json.dumps(dict(format=1, playlists_file=PLAYLISTS_FILE, presets_dir=os.path.abspath(presets_dir or PRESETS_DIR),
                           playlists=playlists, problems=problems, notes=notes), indent=1) + "\n"


# ---------------------------------------------------------------- the lint (render.py's rules, as mactest/stage.sh runs them)
def lint_milk(milk, what):
    """render.py's lint (GLSL-reserved names, projectM's built-in names, HLSL-only rules) over a preset's two shaders.
    render.py needs numpy and a GL context to render, so only its rules are taken, as the mactest tools do."""
    global _LINT
    if _LINT is None:
        src = open(os.path.join(HERE, "render.py")).read()
        ns = {"re": re}
        exec(src[src.index("BANNED = ["):src.index("class GLW")], ns)
        _LINT = ns["lint_hlsl"]
    w, c = _shaders(milk)
    split = ["%s [%s]: line %d of the shader runs on to the next line: %s" % (what, side, ln, line[:80])
             for side, code in (("warp", w), ("comp", c)) for ln, line in split_statements(code)]
    return sorted(set(_LINT(what + " [warp]", w) + _LINT(what + " [comp]", c) + split))


_LINT = None
_check_parts()


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["--list"]:            # the parts, one line per slot, in the order the lab's indices use
        for slot, table in SLOTS:
            print(slot, " ".join(table))
    elif a[:1] == ["--list-json"]:     # the same with each part's label, about, origin and requires, as JSON
        import json
        print(json.dumps(dict(format=1, slots=parts_info()), indent=1))
    elif a[:1] == ["--emit"]:          # one combination as a preset, printed
        sc = parse_combo(a[1:])
        w, c = build([sc], holds=True)
        pal = "" if sc["palette"] == "original" else " " + sc["palette"]
        bi, bf = back_frame([sc])
        bk = " over %s %s" % (sc["back"], sc["backstyle"]) if _has_back(sc) else ""
        sys.stdout.write(_text("Mix - %s %s %s%s%s" % (sc["source"], sc["motion"], sc["look"], pal, bk), w, c, frame=bf, init=bi))
    elif a[:1] == ["--lab"]:           # the single lab preset holding every part, printed (the (player) app uses it)
        w, c = build_lab()
        milk = _text("Mixer Lab", w, c, frame=LAB_FRAME_ALL, init=LAB_INIT_ALL)
        try:
            check_budget(milk, "the single lab preset (--lab)")
        except SystemExit as e:
            print("warning: %s. Use --lab-all." % e, file=sys.stderr)
        sys.stdout.write(milk)
    elif a[:1] == ["--lab-all"]:       # the lab as several presets plus lab.json, into a folder (the app's lab)
        d = a[1] if len(a) > 1 else os.environ.get("BOG_OUT")
        if not d:
            raise SystemExit("usage: mixer.py --lab-all <folder>   (or BOG_OUT=<folder>)")
        labs, changed = lab_all(d)
        for f, milk, e in labs:
            print("%s  warp %2d / comp %2d units  %6d bytes  %s  | back: %s" % (f, e["warp_units"], e["comp_units"], e["bytes"], ", ".join(e["sources"]),
                                                                          ", ".join(b for b in e["backs"] if b != "none" and b not in BOARDS) or "boards"))
        print("%d lab presets (%d rewritten) in %s; the budget is %d texture units" % (len(labs), changed, d, SAMPLER_BUDGET))
    elif a[:1] == ["--lab-check"]:     # texture units and the lint of every lab preset; fails if one is over or fails the lint
        labs = lab_presets()
        w = max(e["warp_units"] for f, m, e in labs)
        c = max(e["comp_units"] for f, m, e in labs)
        probs = [p for f, m, e in labs for p in lint_milk(m, f)]
        for p in probs:
            print("LINT", p)
        if probs:
            raise SystemExit("%d lint problems in the lab presets" % len(probs))
        print("OK: %d lab presets, at most %d (warp) and %d (comp) of %d texture units, lint clean" % (len(labs), w, c, SAMPLER_BUDGET))
    elif a[:1] == ["--specialise"]:    # one combination as the lab preset for it alone (mixer_special.py): same per-frame code, no dead parts
        import mixer_special
        sys.stdout.write(mixer_special.special_milk(parse_combo(a[1:])))
    elif a[:1] == ["--costs"]:         # the cost budget: each look's picks, how many fit (slimmed) and the heaviest left
        import random
        groups, sets, problems = load_groups()
        base = dict(sources="ttxtv", motions="none", looks="clean", palettes="original", geoms=[], posts=[], backs="none",
                    backstyles="depth", backswaps="still", backpals="same")
        print("budget %.1f (mixer_costs.py; the app's bogCouture.costBudget, -1 = this)" % COST_BUDGET)
        rows = []
        for gi, g in enumerate(groups):
            rng, fit, worst, heavy = random.Random(gi), 0, 0.0, None
            for i in range(200):
                c, _ = pick(groups, [gi], dict(base), rng)
                raw = combo_cost(c)
                ok = fit_budget(c, g["slots"])
                fit += ok
                if raw > worst:
                    worst, heavy = raw, c
            rows.append((fit / 2.0, worst, g["name"], heavy))
        for share, worst, name, c in sorted(rows):
            print("%5.0f%% fit  heaviest %5.1f  %-34s %s %s %s %s+%s+%s back=%s" % (share, worst, name[:34], c["sources"],
                  c["motions"], c["looks"], ",".join(c["geoms"]) or "-", ",".join(c["posts"]) or "-", c["palettes"], c.get("backs")))
    elif a[:1] == ["--groups-json"]:   # mixer_groups.txt and mixer_sets.txt, resolved against the parts, as JSON
        sys.stdout.write(groups_json())
    elif a[:1] == ["--encounters"]:    # mixer_encounters.txt as the app reads it (who, where, how), and its problems
        sys.stdout.write(encounters_text())
    elif a[:1] == ["--playlists-json"]:  # mixer_playlists.txt, resolved against the sets, groups and presets, as JSON
        d = a[a.index("--presets") + 1] if "--presets" in a[:-1] else None
        sys.stdout.write(playlists_json(d))
    elif a[:1] == ["--group-presets"]: # one preset per group (or the named ones), into BOG_OUT or "Mixer groups"
        for p in group_presets(a[1:] or None):
            print(p)
    elif a[:1] == ["--saved"]:         # the mixes saved in the lab (saved_mixes.txt) as presets, into BOG_OUT or "Mixer saved"
        import build_presets
        out = os.environ.get("BOG_OUT") or os.path.join(os.path.dirname(SAVED), "..", "Mixer saved")
        build_presets.OUT = out
        for i, line in enumerate(l for l in open(SAVED) if l.strip() and not l.startswith("#")):
            sc = parse_combo(line.split())
            w, c = build([sc], holds=True)
            pal = "" if sc["palette"] == "original" else " " + sc["palette"]
            bi, bf = back_frame([sc])
            bk = " over %s" % sc["back"] if _has_back(sc) else ""
            print(lab_write("Mix %02d - %s %s %s%s%s" % (i + 1, sc["source"], sc["motion"], sc["look"], pal, bk), w, c,
                            frame_extra=bf, init_extra=bi))
    else:
        for p in main(a or None):
            print(p)

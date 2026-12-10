"""What each Mixer part costs the GPU, as weights for the cost budget (2 Dec 2026, Benji: "some of the combinations are
extremely heavy and kill the performance").

Each number is roughly the ms a frame the part adds at 1400x875 on the 2019 MacBook Pro (Radeon Pro 5500M), measured
alone over the cheap ttxtv reference with mactest/perf.sh. Where the 30 Nov profile (app/PERF.txt, after that night's
slimming) has a part, its number is used; parts made since are from the 2 Dec runs (perf.sh, two passes) rounded and
held to what their code does, because on 2 Dec the Mac was on battery with the lid shut and swung between full speed and
a CPU limit of 20 inside a minute, so a single part's number is good to about +-1 ms. They are weights, not a stopwatch:
what matters is that the heavy things weigh more than the light ones, and that a combination's sum says how heavy it is.

A BACK is its source drawn a second time in the comp shader (wherever the front is dark, so about its whole cost) plus the
style: the 30 Nov numbers where there are some, else the source's own cost plus 1.0. Back styles, swaps and colours are
what each adds to the "depth" style. The lab preset itself adds 1-3 ms over all this (the same for every combination,
so it is in the budget, not here).

The app (bogCouture.costBudget, default -1 = BUDGET here) adds the parts of a combination up and keeps random picks,
auto-cycle, rhythm steps, the walk and encounters at or under BUDGET; see mixer.py fit_budget() and MixerLab::FitBudget.
A part missing from the table counts as its slot's DEFAULT until it is measured; mixer.py --costs lists the table and
the heaviest combinations each look can make.
"""

# the budget, in the table's ms: a combination over it is slimmed (optional posts, then the back, then optional folds)
# or passed over. 9.0 keeps the heaviest combinations measured on 2 Dec (20-46 ms frames hot) out while every look still
# has most of its combinations: see app/README.txt, THE COST BUDGET. A weaker machine (the BMAX's Iris Xe): about 5.
BUDGET = 9.0

DEFAULT = {"sources": 1.0, "motions": 0.4, "geoms": 0.4, "looks": 0.5, "posts": 0.5, "palettes": 0.1, "backs": 2.0,
           "backstyles": 0.0, "backswaps": 0.3, "backpals": 0.2}

_S = dict(
    # 30 Nov profile (after slimming that night); tesseract and gimbal raised to what their stacks measured on 2 Dec
    tesseract=9.0, slerp=6.1, gimbal=5.5, teapots=2.9, fireworks=3.8, bags=2.9, lipstick=2.7, botanica=2.5, heels=2.2,
    deck=1.9, globes=1.6, fields=1.6, dandelion=1.2, herdtunnel=1.0, gears=0.9, julia=0.8, salmon=0.7, hopf=0.6,
    puca=0.3, errortext=0.3, celtic=0.3, slogan=0.3, tara=0.4, lichen=0.4, saints=0.4, bridge=0.4, chalk=0.4, arrows=0.4,
    stamps=0.4, postcard=0.4, moonlake=0.4, landmarks=0.4, dancefloor=0.4, suits=0.4, canyon=0.4, silage=0.4, owls=0.4,
    owlflight=0.4, gabba=0.4, gabbacube=0.4, ogham=0.4, ttxnews=0.3, ttxweather=0.3, ttxsport=0.3, ttxtv=0.0,
    ttxtravel=0.3, ttxstars=0.3, murmur=0.4, kells=0.4, interlace=0.4, morph=0.4,
    # since 30 Nov (2 Dec runs, held to their code: texture reads and loops a pixel)
    clarkewin=1.0, clarkefig=1.0, clarkepan=1.0,
    bigtwo=0.6, courts=0.6, lady=2.5, pips=0.5, cardbacks=1.5,   # lady and pips after the 2 Dec slimming
    sett=0.8, mink=0.8, marten=1.0, fogherd=1.2,
    goldnore=1.0, glowmoor=1.0, cardleaves=1.0, dawnflock=1.0,
    hurl=1.5, knitting=1.5, singer=0.8, aranwall=0.5,
    invaders=0.6, invfleet=0.5, invparish=0.6,
    grennan=0.8, keep=0.8, townbridge=0.8, railcar=0.8, bmdiamond=0.8,
    headlights=0.8, carpark=0.8, civichop=0.8, wipers=0.8, vandoors=0.8, bus4=0.8, forecourt=0.6,
)
# the hit variants: the calm source and its camera
_S.update({k + "_hit": round(_S[k] + 0.2, 2) for k in ("bigtwo", "courts", "pips", "cardbacks", "sett", "mink", "marten",
                                                         "fogherd", "invaders", "invparish", "railcar", "headlights",
                                                         "wipers", "bus4")})
_S["fogherd_hit"] = 1.5

# backs measured on 30 Nov (with the depth style); the others are the source plus 1.0
_B = dict(heels=4.2, fields=3.6, globes=3.5, deck=3.2, saints=2.2, gabbacube=2.2, ttxnews=2.1, kells=1.7, morph=1.6,
          clarkepan=1.3, murmur=1.1, interlace=1.0, puca=0.5, board_neon=1.6, board_ttx=1.3, board_knit=1.3,
          board_enamel=1.3, board_chalk=1.3)

COSTS = {
    "sources": _S,
    "motions": dict(none=0.0, trails=0.2, tunnel=0.3, melt=0.3, mosh=0.3, liquid=0.3, meltdown=0.8, phosphor=1.1,
                    ghosts=0.4, pressure=0.4, staircase=0.4, chladni=0.7, jetstream=1.0, fractal=0.5, beam=0.6,
                    tilemelt=0.5),
    "geoms": dict(kaleido=0.5, mirror=0.2, tape=0.4, wormhole=0.6, kells=0.5, twins=0.9, turbine=0.6, fourway=0.8,
                  shockwave=0.4, lock=0.3, rewind=0.4, ffwd=1.0, pause=1.0, marquee=0.3, ribbons=0.3, road=0.6,
                  crtcurve=0.3, blockshift=0.5, stompkal=0.8, spiralkal=0.6, wallpaper=0.5, tworing=0.3, barflip=0.1),
    "looks": dict(clean=0.0, hexled=0.4, teletext=0.6, nightvis=0.3, bloom=0.6, haze=0.6, sunbeams=0.6, candyfax=1.0,
                  offair=1.0, homevideo=1.2, causeway=0.3, flipdot=0.3, hexmarquee=0.3, crt=0.4, hologram=1.4, knit=0.3),
    "posts": dict(tape=0.7, night=0.3, tapedover=1.0, datestamp=0.4, osd=1.6, ffbars=0.6, camcorder=0.9, tube=0.3,
                  closedown=0.5, newsstrap=1.1, glitch=0.3, hud=1.1, rain=0.8, foil=0.3, tvnews=1.0),
    "palettes": {},          # all about 0.1 (a few lines of maths each): DEFAULT
    "backs": None,           # made below
    "backstyles": dict(depth=0.0, window=0.0, tv=0.0, silhouette=0.1, wallpaper=0.0, double=0.1, peek=0.0, giant=0.0),
    "backswaps": dict(still=0.0, drop=0.5, phrase=0.5, both=0.5),
    "backpals": dict(same=0.0, dark=0.1, complement=0.9, faded=0.3),
}


# A look that reads the picture many times (offair's smear, homevideo's bleed, hologram's edges) costs far more over folds
# that tear the picture (pause, ffwd, rewind, blockshift, stompkal ...): the reads stop sharing the texture cache. Measured
# on 2 Dec by taking one thing at a time out of the heaviest stacks: "Taped over the teletext" (lady, offair, four tape
# folds, two posts, a back) ran 46 ms a frame, 23 ms without the look and 36 ms without the folds, though offair alone
# costs about 1 ms; "Heels on videotape" the same with hologram and stompkal. So with these looks every fold counts
# (1 + this) times.
LOOK_FOLD_MULT = dict(offair=2.0, homevideo=1.5, hologram=1.5, teletext=0.5, candyfax=0.5)


def _backs():
    import sys
    m = sys.modules.get("mixer")
    names = list(getattr(m, "BACKS", {})) if m else []
    out = {"none": 0.0}
    for n in names:
        if n == "none":
            continue
        out[n] = _B.get(n, round(_S.get(n, DEFAULT["sources"]) + 1.0, 2))
    out.update({k: v for k, v in _B.items() if k not in out})
    return out


class _Lazy(dict):
    """COSTS["backs"] is made the first time it is read (mixer.py's BACKS exist by then)."""
    def get(self, k, d=None):
        if k == "backs" and dict.get(self, "backs") is None:
            self["backs"] = _backs()
        return dict.get(self, k, d)

    def __getitem__(self, k):
        return self.get(k)


COSTS = _Lazy(COSTS)

# ---- 3 Dec: the space parts (mixer_parts/space.py), from perf.sh on 3 Dec (three runs over the ttxtv reference, the Mac
# throttled to a CPU limit of 20-31, so good to about +-1 ms; grennan and lady measured alongside came out 0.7 to 2.5 and
# 1.3 to 3.0). hyperspace about 2 ms (four layers of stars, the gas read twice, a place, the near stars' sprites);
# nebula under 1 (the photograph twice and its glow, the near stars); lightspeed one read of the last frame, as tunnel.
# Their backs are the source plus 1.0 (_backs), which is what back=hyperspace measured (1.7 to 3.3).
_S.update(hyperspace=2.0, nebula=0.8)
COSTS["motions"]["lightspeed"] = 0.3

# ---- 3 Dec: the cosmos with an Irish angle (mixer_parts/irishsky.py), from perf.sh on 3 Dec: four runs over the ttxtv
# reference, the Mac throttling from a CPU limit of 80 to 20 within each, so read against parts measured alongside in the
# same run (lady 2.5, fogherd 1.2, hurl 1.5). whirlpool: two reads of its sheet, nothing to speak of (+0.0 to +0.2 ms).
# orbit: a ray onto a sphere, eight reads of its sheet, eight towns: +0.8 to +2.7 ms, about lady and above fogherd.
# constellations: twelve lines and twelve stars a pixel after one station's data is picked: +1.8 ms cool, up to +6 hot.
# Their backs are the source plus 1.0 (_backs).
_S.update(whirlpool=0.3, orbit=1.8, constellations=2.5)

# ---- 3 Dec: the viewport (mixer_parts/viewport.py). perf.sh on the hot Mac could not rank it (the reference swung 4-20 ms
# a frame; slerp came out -0.2 and +2.8 in two runs), so measured offline: each warp shader as the app hands it to the
# driver, drawn uncapped at 1400x875 on this Mac's Radeon, interleaved with the ttxtv reference (scratchpad tools
# glbench/xb.py). Extra ms over ttxtv, cool GPU: hyperspace +0.57, tesseract +1.26; viewport +1.0 to +1.8 by shape family
# (the 4D and knot families highest, the fractal faces lowest), +1.4 on average; hot GPU: viewport 0.8x tesseract and
# 1.2x hyperspace. So about tesseract's GPU time on the cool card and well above hyperspace's: put between the two scales.
# viewportlite (no big shapes passing) is about half of viewport, about hyperspace hot. Backs: the source plus 1.0.
_S.update(viewport=5.5, viewportlite=2.0)

# ---- 5 Dec, xmas chop (mixer_parts/xmas_chop.py): held to their code, not timed on the rig (estimates).
# amenchop: a few hashes a pixel and no reads of its own, like barflip and lock. twomoods: both moods are drawn every
# pixel (eleven reads of the last frame and four of the blurs), about homevideo's work and a little more; it reads the
# picture many times, so folds count more under it, as under homevideo. The palettes are the usual few lines (DEFAULT).
COSTS["geoms"]["amenchop"] = 0.2
COSTS["looks"]["twomoods"] = 1.4
LOOK_FOLD_MULT["twomoods"] = 1.5

# ---- 5 Dec, xmas cgi (mixer_parts/xmas_cgi.py): chromeheart and baubleplanet, drawn in code (no sheets, no loops).
# Measured offline: the warp shader drawn uncapped at 1400x875 on this Mac's Radeon, two rounds, over a stub source
# (s = c): chromeheart +1.2 ms (the heart's distance field four times a pixel inside it, the world twice), baubleplanet
# +0.75 ms (one Koch flake, the sphere's facets, one read of the last frame); hyperspace, translated the same way, +1.23.
# Put on hyperspace's scale. Their backs are the source plus 1.0 (_backs).
_S.update(chromeheart=2.0, baubleplanet=1.3)

# ---- 5 Dec, xmas flyer (mixer_parts/xmas_flyer.py): held to their code, not timed with perf.sh (estimates; the rig ran
# them at full frame rate at 960x540). raveflyer: a 22-step Julia set a pixel, two laser fans, two layers of fractal
# snowflakes (four segments each), and up to seven reads of its sheet (each piece only inside its box): about hyperspace.
# pirate: about a dozen point reads of its small sheet and box tests, like tvnews.
_S.update(raveflyer=1.8)
COSTS["posts"]["pirate"] = 1.0

# ---- 5 Dec, xmas snow (mixer_parts/xmas_snow.py): perf.sh on 5 Dec, one run of two passes with the Mac throttled (CPU limit
# 20-25), so read against the parts measured alongside: extra ms over ttxtv, hyperspace +0.20, viewportlite +0.49,
# viewport +2.23, fogherd +1.72; acidfire +0.20, snowspace +0.48, gondola +0.65, snowviewport +0.88. Put on the table's
# scale by those neighbours and held to the code: snowspace is hyperspace plus a flake's angle a star and the VHS snow
# (two falling-snow cells and a hash a pixel); snowviewport is viewport with flat crystals in place of the edge loops
# (well under viewport, above viewportlite); gondola a five-step fractal loop and two sprite reads; acidfire a sine plasma
# and six bubbles. Backs: the source plus 1.0 (_backs).
_S.update(gondola=1.5, snowspace=2.3, snowviewport=3.0, acidfire=0.8)

# ---- 10 Dec: the suit invaders (mixer_parts/suitinvaders.py). No loops; about eight sprite reads a pixel (the invaders
# read six), two more for the second or so of the drop's explosion. Held to their code against invaders (0.6) until
# perf.sh has measured them on the Mac; the fleet has no joker, shots or ring bursts. Their backs are the source plus 1.0.
_S.update(suitinv=0.8, suitfleet=0.6)

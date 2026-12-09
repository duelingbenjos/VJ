"""Mixer SOURCES and a PALETTE after the Bangface weekender's main-stage screens (9 Dec 2026, from phone footage):
thin glowing line art on pure black in three inks only, white, cyan (#00D8FF) and hot pink (#FF2FA0), everything
centred and mirrored left to right, no fills, most of the screen black. Our own drawing throughout: no texture, no text.

    reticle     a targeting reticle: a thin cyan ring and crosshair, a white-hot beam across the screen through the
                centre, a dotted outer ring turning slowly, thin pink arcs
    orbrow      a row of round LED orbs, pink and cyan in turn, with a neon hexagon outline in the middle
  PALETTE
    bangface    black, cyan, hot pink, white: the darks stay black

THE PROGRESSIONS (neither source loops one motif; both read the app's phrase clock, the energy and the drop):
    reticle     bare ring and crosshair in a breakdown (q22 low). With the tune running the phrase builds it: the pink
                side arcs close in over bar 1 (the lock), the dotted ring fills round from the top over bars 3-8, twelve
                tick marks from bar 5, thirty-six from bar 7, an outer ring from bar 9 as the beam splits in two, pink
                arcs top and bottom from bar 11, an inner ring and the third beam from bar 13 (or at once in a snare
                roll, q25). The beam is a stub in a breakdown, 60% of the width at bar 1 and the full width by bar 7. On
                each phrase the crosshair turns a step of 45 degrees (+ to x) with its arms thrown long, then pulls in.
                The ring punches on each kick (q1), the side arcs widen on the snare (q19), the dots glint on the hats
                (q21). On the drop (q23) everything is on with the beam at full width and three beams, a thin ring runs
                out from the middle, and over about four seconds it settles back to bar 1 of the new phrase.
    orbrow      a chase runs outwards from the middle, one orb a beat (two in a snare roll). The orbs that stay lit
                grow from the middle pair to the whole row through the phrase (one more a side every 2.3 bars) and
                start again at bar 1. In a breakdown only the chase is left. The hexagon shows on each snare and holds
                from bar 5; a second one (pink, nested, turning the other way) from bar 9 or in a snare roll; a pair
                either side from bar 13. The two nested ones turn a step of 30 degrees every four bars. On the drop every orb
                and every hexagon is lit and a hexagon runs out from the middle; then it settles back.

With no tempo yet (bt_lock 0) the kick count stands in for the beat clock: 64 kicks a phrase.

THE PART CONTRACT at the top of mixer.py: s from c, on black. A line is 0.0022 of the width at half brightness (a
little over 4 px of a 1080p picture, 0.004 of its height) and gone at 0.0032, with a glow out to 0.013 either side.
Everything lit is thin or small, so nothing here is a full-screen flash: on the Linux rig (9 Dec, 1280 x 720, clean look,
the test track through a breakdown and a drop) the whole screen's mean brightness in linear light never passed 6% of
white with the reticle (its biggest change inside half a second 5%, at the drop) or 3% with the orb row. The kick, snare
and hats move small things only and the drop's lot comes in on the drop itself. No loops and no texture reads, so both
run as a BACK too.
"""
from mixer import _indent

CYAN = "float3(0.0, 0.847, 1.0)"
PINK = "float3(1.0, 0.184, 0.627)"
WHITE = "float3(1.0, 1.0, 1.0)"

NEEDS = {
    # bf_ln(d, w): a glowing line, d from its middle: full inside 0.4 w, gone at w, a glow out to 8 w
    # bf_bm: the same for the beam, with a wider, brighter glow; bf_hex: a hexagon's size at p (upright sides)
    "bf_ink": """float bf_ln(float d, float w)
{
    float g = saturate(1.0 - d / (w * 8.0));
    return max(smoothstep(w, w * 0.4, d), 0.42 * g * g);
}
float bf_bm(float d, float w)
{
    float g = saturate(1.0 - d / (w * 8.0));
    return max(smoothstep(w, w * 0.4, d), 0.50 * g * g);
}
float bf_hex(float2 p)
{
    p = abs(p);
    return max(dot(p, float2(0.5, 0.8660254)), p.x);
}
""",
    # the clocks: bf_pp() bars into the phrase (0..16), bf_beats() the beat count, bf_phr() the phrase count; bf_en()
    # 0 in a breakdown, 1 while the tune runs; bf_dr() 1 for two seconds from a drop, gone after four and a half;
    # bf_on(b) how far a thing that comes in at b bars into the phrase is on (all of them on the drop, none in a
    # breakdown); bf_sd() seconds since the drop (99 before the first)
    "bf_clock": """float bf_pp()
{
    float k = q2 - q1;
    return bt_lock > 0.0 ? bt_phrasepos : (k - 64.0 * floor(k / 64.0)) * 0.25;
}
float bf_beats()
{
    return bt_lock > 0.0 ? bt_beats : q2 - q1;
}
float bf_phr()
{
    return bt_lock > 0.0 ? floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) : floor((q2 - q1) / 64.0);
}
float bf_en()
{
    return smoothstep(0.35, 0.85, q22);
}
float bf_dr()
{
    return smoothstep(0.02, 0.18, q23);
}
float bf_on(float b)
{
    return max(saturate((bf_pp() - b) * 2.0) * bf_en(), bf_dr());
}
float bf_sd()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
""",
}
NEED_DEPS = {}

RETICLE = """float pp = bf_pp();
float en = bf_en();
float dr = bf_dr();
float w = 0.0016;
float R0 = 0.118;
float R = R0 * (1.0 + 0.11 * q1);
float r = length(c);
float am = atan2(abs(c.x), -c.y);
float icy = bf_ln(abs(r - R), w * (1.0 + 0.5 * q1));
float2 xp = bc_rot(c, 0.7854 * (bf_phr() + smoothstep(0.0, 0.5, pp)));
float xo = R * (1.19 + 0.9 * (1.0 - smoothstep(0.0, 1.0, pp)) * max(en, dr));
icy = max(icy, bf_ln(min(abs(xp.x), abs(xp.y)), w) * smoothstep(R * 0.16, R * 0.24, r) * smoothstep(xo, xo - 0.012, r));
icy = max(icy, bf_ln(r, w * 1.4));
float g5 = bf_on(8.0);
float g7 = max(bf_on(12.0), q25 * en);
float t12 = abs(frac(am * 1.9099 + 0.5) - 0.5) * 0.5236 * r;
float t36 = abs(frac(am * 5.7296 + 0.5) - 0.5) * 0.17453 * r;
icy = max(icy, bf_on(4.0) * bf_ln(t12, w) * step(R * 1.07, r) * step(r, R * 1.21));
icy = max(icy, 0.8 * bf_on(6.0) * bf_ln(t36, w * 0.8) * step(R * 1.07, r) * step(r, R * 1.13));
icy = max(icy, 0.85 * g5 * bf_ln(abs(r - R0 * 1.66), w));
icy = max(icy, 0.85 * g7 * bf_ln(abs(r - R * 0.5), w));
float ra = R0 * (1.36 + 1.3 * (1.0 - smoothstep(0.0, 1.0, pp)));
float sa = 0.42 + 0.30 * q19;
float ipk = bf_on(0.0) * bf_ln(abs(r - ra), w) * smoothstep(sa, sa - 0.04, abs(am - 1.5708));
float sb = 0.40 + 0.16 * sin(3.1416 * pp);
ipk = max(ipk, bf_on(10.0) * bf_ln(abs(r - R0 * 1.85), w) * smoothstep(sb, sb - 0.04, min(am, 3.1416 - am)));
float fill = max(saturate((pp - 2.0) / 6.0) * en, dr);
float da = (frac((atan2(c.y, c.x) + q11 * 0.12) * 6.3662) - 0.5) * 0.15708 * r;
float iwh = bf_on(2.0) * (0.75 + 0.25 * q21) * bf_ln(length(float2(da, r - R0 * 2.05)), 0.0034) * step(am, 3.1416 * fill + 0.001);
float bl = max(en * (0.40 + 0.60 * saturate(pp / 6.0)), dr);
float hl = lerp(0.07, 0.64, bl);
float off = g5 * (0.048 + 0.014 * sin(6.2832 * pp));
float wb = 0.0022 * (1.0 + 0.35 * dr);
float bm = max(bf_bm(abs(abs(c.y) - off), wb), g7 * bf_bm(abs(c.y), wb));
iwh = max(iwh, (0.30 + 0.70 * bl) * bm * smoothstep(hl, hl * 0.80, abs(c.x)));
float td = bf_sd();
iwh = max(iwh, saturate(1.0 - td / 0.9) * bf_ln(abs(r - R0 - td * 0.55), w * 1.4));
s = CYAN * icy;
s = max(s, PINK * ipk);
s = max(s, WHITE * iwh);
"""

ORBROW = """float pp = bf_pp();
float en = bf_en();
float dr = bf_dr();
float w = 0.0016;
float hb = bf_beats() * (1.0 + step(0.5, q25));
float xi = floor(abs(c.x) * 14.0);
float od = length(float2(abs(c.x) - (xi + 0.5) / 14.0, c.y));
float nl = max((1.0 + floor(pp * 0.4375)) * en, 7.0 * dr);
float hd = floor(hb) - 7.0 * floor(floor(hb) / 7.0);
float hv = step(abs(xi - hd), 0.5) * (1.0 - 0.5 * frac(hb));
float tl = step(abs(xi - hd + 1.0 - 7.0 * step(hd, 0.5)), 0.5) * 0.5 * (1.0 - frac(hb));
float ob = max(max(step(xi + 0.5, nl) * 0.68, hv), tl);
float orad = 0.026 * (1.0 + 0.14 * q1 * hv);
float og = saturate(1.0 - od / (orad * 1.7));
float oi = ob * max(smoothstep(orad, orad * 0.45, od), 0.40 * og * og);
oi = max(oi, 0.30 * bf_ln(abs(od - 0.026), w * 0.8));
float3 ink = lerp(PINK, CYAN, step(0.5, frac(xi * 0.5)));
s = lerp(ink, WHITE, 0.75 * ob * smoothstep(orad * 0.55, orad * 0.15, od)) * oi;
float k4 = pp * 0.25;
float th = 0.5236 * (floor(k4) + smoothstep(0.0, 0.0625, frac(k4)));
float h1 = saturate(max(max(q19 * 1.1, 0.5 * bf_on(4.0)), dr));
float h2 = max(bf_on(8.0) * (0.45 + 0.55 * q19), max(q25 * en, dr));
float h3 = max(bf_on(12.0) * (0.45 + 0.55 * q19), dr);
float pk = 1.0 + 0.05 * q1;
float hx = bf_hex(bc_rot(c, th));
float icy = h1 * bf_ln(abs(hx - 0.135 * pk), w);
float ipk = h2 * bf_ln(abs(bf_hex(bc_rot(c, -th)) - 0.185 * pk), w);
icy = max(icy, h3 * bf_ln(abs(bf_hex(float2(abs(c.x) - 0.335, c.y)) - 0.082 * pk), w));
float td = bf_sd();
float iwh = saturate(1.0 - td / 0.9) * bf_ln(abs(hx - 0.135 - td * 0.55), w * 1.4);
s = max(s, CYAN * icy);
s = max(s, PINK * ipk);
s = max(s, WHITE * iwh);
"""


def _inks(code):
    return _indent(code.replace("CYAN", CYAN).replace("PINK", PINK).replace("WHITE", WHITE))


SOURCES = {
    "reticle": dict(label="Reticle",
                    about="a cyan targeting ring and crosshair, a white beam across the middle, a dotted ring and pink arcs; it builds through the phrase",
                    origin="new (Bangface main-stage screens)", needs=["bf_ink", "bf_clock", "rot"], code=_inks(RETICLE)),
    "orbrow": dict(label="Orb row",
                   about="a row of pink and cyan LED orbs chasing out from the middle on the beat, with neon hexagons on the snare",
                   origin="new (Bangface main-stage screens)", needs=["bf_ink", "bf_clock", "rot"], code=_inks(ORBROW)),
}

# ================================================================= PALETTE
# A gradient map goes by brightness, and a stop may be no brighter than its place on the scale (check_palette). Six
# stops, a fifth apart: the first two are black, so anything under a fifth of white stays black; then dim cyan, cyan
# (its own brightness is 0.61, so 0.6 is the lowest place it fits), hot pink and white. Cyan lines stay cyan all the way
# down their glow, and anything white-hot gets a pink and then a cyan fringe. A pink line (brightness 0.48) lands in
# the cyan part: under this palette the two sources above show cyan and white with pink only round the hot parts
# ("original" shows them in their own three inks).
PALETTES = {
    "bangface": dict(label="Bangface", about="black, cyan, hot pink and white: neon inks, the darks left black",
                     origin="new (Bangface main-stage screens)",
                     stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.55, 0.65), (0.0, 0.83, 0.98), (1.0, 0.184, 0.627),
                            (1.0, 1.0, 1.0)]),
}

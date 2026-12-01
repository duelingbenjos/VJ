"""Mixer SOURCES: a pixel-alien invasion in the style of the 1978 arcade games, on the beat (30 Nov 2026, overnight).
Our own sprites throughout (make_pixinv.swift draws them; nothing is copied from any game), no name, no score, no text.

    invaders    the whole game: a formation of our own pixel aliens (three kinds, two frames each) stepping side to side
                on the beat and dropping a row at each wall, faster through the phrase (a step a beat, then two, then
                four in the last four bars); the cannon slides under a column and shoots one alien a beat from bar 2,
                each one bursting; bombs fall on the snare; four portal-tomb bunkers wear away over the phrase; the
                mothership crosses in the last two bars; on the drop the bottom row bursts all at once
    invfleet    a slow fleet for the BACK layer (or a quiet front): a bigger formation, a step a beat, never faster, no
                guns, the bottom row bursting on the drop
    invparish   the parish invasion: every row a different motif of the pack's own (owls, the hare, squirrel, badger,
                mink, pine marten, cow, ram, heel, handbag, lipstick, triskele, the four suits, stag, raven, sheep,
                St Brigid's cross, the high cross, a globe, ogham), pixelled down from the pack's textures (the animals
                pixelled by eye from their photographs), new rows each phrase; cannon, shots, bunkers and mothership as
                in the game, and the bottom row bursting on the drop

The formation steps on the app's beat clock (bt_*; with no tempo yet, the kick count stands in), so beat 1 of the phrase
starts a fresh wave and a drop (which the app puts on bar 1) starts one too. The phrase arc: full formation, thinning
a beat at a time as it speeds up, the mothership over the last two bars, cleared by the end.

bc_pixinv.png (256 x 256, cells of 16 x 16, one texel per pixel; see make_pixinv.swift for the layout) is the one texture.
THE PART CONTRACT at the top of mixer.py: s from c, near black; the sprites are small and dim (about 3% of the screen
lit), the bursts are a sprite each, and the drop's row burst is a row of small sprites: no full-screen flash. Sources
run as a BACK too (no loops; a handful of texture reads).
"""
from mixer import _indent

NEEDS = {
    # inv_spr(l, cx, cy): sheet cell (cx, cy) at pixel l (0..16 across the cell, y down), 0 outside; texel centres, so
    # the linear filter reads one texel
    "inv_sheet": """sampler sampler_fw_bc_pixinv;
float inv_spr(float2 l, float cx, float cy)
{
    float inb = step(0.0, l.x) * step(l.x, 15.99) * step(0.0, l.y) * step(l.y, 15.99);
    float2 t = (float2(cx, cy) * 16.0 + floor(clamp(l, float2(0.0, 0.0), float2(15.0, 15.0))) + float2(0.5, 0.5)) / 256.0;
    return tex2D(sampler_fw_bc_pixinv, t).x * inb;
}
float inv_mod(float x, float m)
{
    return x - m * floor(x / m);
}
float inv_pb()
{
    float k = q2 - q1;
    return bt_lock > 0.0 ? bt_phrasepos * 4.0 : k - 64.0 * floor(k / 64.0);
}
float inv_phrase()
{
    return bt_lock > 0.0 ? floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) : floor((q2 - q1) / 64.0);
}
float inv_sincedrop()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
""",
}
NEED_DEPS = {}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


def body(PX, NC, NR, SX, SY, TOP, STEP, NS, DROP, rowcell, colours, fast=True, guns=True, glow=0.62, bunker=10, coach=False, hit=False):
    """The formation's code. PX pixels across the screen; NC x NR aliens in cells SX x SY pixels; TOP the formation's top
    row (pixels from the middle, y down); STEP pixels a step, NS steps a pass, DROP pixels down at each wall.
    rowcell: code setting float2 mcell (the sheet cell of row rj's frame 0). colours: code setting float3 rcol by rj.
    hit (1 Dec, the _hit variants): the formation steps on every kick (eight passes, then a fresh wave), the cannon fires
    on every snare (the shot lands in a quarter of a second and that alien bursts), the stars glint on the hats, and the
    drop bursts the whole formation row by row from the bottom while the mothership crosses; two seconds later a new wave."""
    fw = NC * SX
    steps = ("float S = pb < 32.0 ? floor(pb) : (pb < 48.0 ? 32.0 + floor((pb - 32.0) * 2.0) : 64.0 + floor((pb - 48.0) * 4.0));"
             if fast else "float S = floor(pb);")
    if hit:
        steps = "float S = inv_mod(q2, %.1f);\nfloat pf = inv_mod(q20, 60.0) + min(mx_since_snare() / 0.25, 1.0);" % (NS * 8)
    F = "pf" if hit else "pb"
    code = f"""float pb = inv_pb();
float cdrop = inv_sincedrop();
float seed = inv_mod(floor(q12 * 11.0) + inv_phrase() * 3.0, 11.0);
float2 g = c * {PX:.1f};
{steps}
float fpass = floor(S / {NS:.1f});
float spos = S - fpass * {NS:.1f};
float xo = (inv_mod(fpass, 2.0) < 0.5 ? spos : {NS:.1f} - spos) * {STEP:.1f};
float2 fo = float2({-PX * 0.5 + (PX - fw - NS * STEP) * 0.5:.1f} + xo, {TOP:.1f} + fpass * {DROP:.1f});
float2 f = g - fo;
float ci = floor(f.x / {SX:.1f});
float rj = floor(f.y / {SY:.1f});
float inF = step(0.0, ci) * step(ci, {NC - 1:.1f}) * step(0.0, rj) * step(rj, {NR - 1:.1f});
float2 l = float2(f.x - ci * {SX:.1f} - {(SX - 16) * 0.5:.1f}, f.y - rj * {SY:.1f} - {(SY - 16) * 0.5:.1f});
float fr = inv_mod(S, 2.0);
{rowcell}
{colours}
float k0 = inv_mod(3.0 * (ci - seed), 11.0);
float dieAt = {("%s + k0 + 11.0 * (%.1f - rj)" % ("1.0" if hit else "5.0", NR - 1)) if guns else "999.0"};
{HITDEATH if hit else CALMDEATH}
float av = inv_spr(l, mcell.x + fr, mcell.y) * alive * inF;
float bv = inv_spr(l, 7.0, 0.0) * burst * (1.0 - alive * (1.0 - dropburst));
float3 o = rcol * (step(0.6, av) + 0.30 * step(0.2, av) * step(av, 0.6));
o = max(o, float3(1.0, 0.85, 0.55) * step(0.6, bv) * 0.75);
"""
    if guns:
        code += f"""float kb = floor({F}) - {"0.0" if hit else "4.0"};
float fireOn = step(0.0, kb) * step(kb, {NC * NR - 1:.1f});
float ti = inv_mod(4.0 * kb + seed, 11.0);
float tp = inv_mod(4.0 * (kb - 1.0) + seed, 11.0);
float tj = {NR - 1:.1f} - floor(kb / 11.0);
float ph = frac({F});
float tx = fo.x + floor(ti) * {SX:.1f} + {SX * 0.5:.1f};
float txp = fo.x + floor(tp) * {SX:.1f} + {SX * 0.5:.1f};
float cxp = lerp(txp, tx, smoothstep(0.0, 0.15, ph) * step(1.0, kb)) * fireOn + ({-PX * 0.32:.1f}) * (1.0 - fireOn);
float cyp = {PX * 0.28 - 9.0:.1f};
float2 cl = g - float2(floor(cxp) - 8.0, cyp - 8.0);
float cv = inv_spr(cl, 6.0, 0.0);
o = max(o, float3(0.35, 1.0, 0.45) * step(0.6, cv) * {glow:.2f});
float ty = fo.y + tj * {SY:.1f} + {SY * 0.5:.1f};
float shy = lerp(cyp - 10.0, ty, saturate((ph - 0.15) / 0.80));
float shot = step(abs(g.x - floor(tx) - 0.5), 0.5) * step(shy, g.y) * step(g.y, shy + 4.0) * step(0.15, ph) * fireOn;
o = max(o, float3(1.0, 1.0, 0.9) * shot * 0.8);
float bk = mx_since_snare();
float bci = floor(bc_hash(float2(q20, 5.0)) * {NC:.1f});
float2 bl = g - float2(fo.x + bci * {SX:.1f} + {SX * 0.5 - 8.0:.1f}, fo.y + {NR * SY - 4.0:.1f} + bk * 70.0 - 8.0);
float bomb = inv_spr(bl, 13.0 - step(0.5, frac(bk * 8.0)), 0.0) * step(bk, 1.4) * step(0.5, q20);
o = max(o, float3(1.0, 0.55, 0.45) * step(0.6, bomb) * 0.7);
float byt = cyp - 32.0;
float bxi = floor((g.x + {PX * 0.5:.1f}) / {PX * 0.25:.1f});
float bxc = {-PX * 0.5:.1f} + (bxi + 0.5) * {PX * 0.25:.1f};
float2 tl = g - float2(bxc - 16.0, byt - 2.0);
float tv = inv_spr(float2(tl.x - 16.0 * step(16.0, tl.x), tl.y), {bunker:.1f} + step(16.0, tl.x), 0.0) * step(0.0, tl.x) * step(tl.x, 31.99);
float wear = bc_hash(floor(g) + float2(seed * 7.0, inv_phrase()));
tv *= step(saturate(pb / 64.0) * 0.55 * (1.2 - tl.y / 16.0), wear);
o = max(o, float3(0.30, 0.85, 0.40) * step(0.6, tv) * 0.45);
float shipOn = step(56.0, pb);
float shx = {-PX * 0.5 - 20.0:.1f} + (pb - 56.0) / 8.0 * {PX + 40.0:.1f};
{HITSHIP if hit else ''}{{SHIP}}o = max(o, SHIPCOL * (step(0.6, shv) * 0.70 + step(0.2, shv) * step(shv, 0.6) * 0.30));
"""
    code = code.replace("NRm15", "%.1f" % (NR - 1.5)).replace("NRm1", "%.1f" % (NR - 1)).replace("SHIPX0", "%.1f" % (-PX * 0.5 - 20.0)).replace("SHIPW", "%.1f" % (PX + 40.0))
    code = code.replace("{SHIP}", SHIP_COACH if coach else SHIP_OWN).replace("SHIPY", "%.1f" % (TOP - 8.0))
    code = code.replace("SHIPCOL", "float3(0.95, 0.92, 0.88)" if coach else "float3(1.0, 0.25, 0.30)")
    code += f"""float scan = 0.78 + 0.22 * step(0.5, frac(g.y));
float star = step(0.985, bc_hash(floor(g * 0.5))) * {"(0.05 + 0.12 * q21)" if hit else "0.05"} * (0.6 + 0.4 * sin(q11 * 0.7 + bc_hash(floor(g * 0.5) + 3.0) * 6.28));
s = o * scan + float3(star, star, star * 1.2) + float3(0.004, 0.004, 0.008);
"""
    return code


# the formation's losses: the calm game (one shot a beat; the bottom row bursting on the drop) and the hit variant's (a
# shot a snare, the burst showing from when it lands until 0.6 s after the snare; the drop bursting every row in turn
# from the bottom, 0.09 s apart, and the formation gone for two seconds)
CALMDEATH = """float dropburst = step(NRm15, rj) * step(cdrop, 0.45);
float alive = step(pb, dieAt) * (1.0 - step(NRm15, rj) * step(cdrop, 0.45 + pb * 60.0 / max(bt_bpm, 60.0)) * step(0.5, q24));
float burst = (step(dieAt, pb) * step(pb, dieAt + 0.4) + dropburst * step(0.5, q24)) * inF;"""
HITDEATH = """float rdl = (NRm1 - rj) * 0.09;
float dropburst = step(rdl, cdrop) * step(cdrop, rdl + 0.40);
float alive = step(pf, dieAt - 0.001) * (1.0 - step(rdl, cdrop) * step(cdrop, 2.2) * step(0.5, q24));
float burst = (step(dieAt - 0.001, pf) * step(pf, dieAt + 0.4) * step(0.24, mx_since_snare()) * step(mx_since_snare(), 0.6) + dropburst * step(0.5, q24)) * inF;"""
# the hit variant's mothership also crosses over the two seconds after the drop
HITSHIP = """float shd = step(0.5, q24) * step(cdrop, 2.0);
shipOn = max(shipOn, shd);
shx = lerp(shx, SHIPX0 + cdrop * 0.5 * SHIPW, shd);
"""

# the mothership: our own (row 0 cells 8-9), or the route 4 coach (row 6, 32 wide, cells 0-1 and 2-3 for frame two)
SHIP_OWN = """float2 sl = g - float2(floor(shx) - 8.0, SHIPY - 8.0);
float shv = inv_spr(sl, 8.0 + inv_mod(floor(pb * 2.0), 2.0), 0.0) * shipOn;
"""
SHIP_COACH = """float2 sl = g - float2(floor(shx) - 16.0, SHIPY - 8.0);
float shf = inv_mod(floor(pb * 2.0), 2.0) * 2.0;
float shv = inv_spr(float2(sl.x - 16.0 * step(16.0, sl.x), sl.y), shf + step(16.0, sl.x), 6.0) * step(0.0, sl.x) * step(sl.x, 31.99) * shipOn;
"""

CLASSIC_ROWS = """float2 mcell = float2(rj < 0.5 ? 0.0 : (rj < 2.5 ? 4.0 : 2.0), 0.0);"""
CLASSIC_COLS = """float3 rcol = rj < 0.5 ? float3(1.0, 0.45, 0.75) : (rj < 2.5 ? float3(0.45, 0.90, 1.0) : float3(0.55, 1.0, 0.55));
rcol *= 0.62;"""

# the parish: row rj's motif, 23 of them in the sheet's rows 1-3 (slot m: cell (m mod 8) x 2, row 1 + m / 8); a new set
# of rows each phrase (and each drop), never the same motif twice in one formation
NMOTIF = 28
PARISH_ROWS = """float mm = inv_mod(floor(q12 * %(n)d.0) + inv_phrase() * 7.0 + q24 * 5.0 + rj * 5.0, %(n)d.0);
float2 mcell = float2(inv_mod(mm, 8.0) * 2.0, 1.0 + floor(mm / 8.0));""" % {"n": NMOTIF}
PARISH_COLS = """float3 rcol = float3(0.55, 1.0, 0.60);
rcol = lerp(rcol, float3(1.0, 0.80, 0.40), step(0.5, inv_mod(rj, 4.0)));
rcol = lerp(rcol, float3(0.50, 0.85, 1.0), step(1.5, inv_mod(rj, 4.0)));
rcol = lerp(rcol, float3(1.0, 0.50, 0.70), step(2.5, inv_mod(rj, 4.0)));
rcol *= 0.60;"""

src("invaders", "Pixel invaders", "our own pixel aliens marching on the beat, faster through the phrase; one shot a beat, bunkers wearing, the mothership in the last bars",
    "new: our own sprites in the 1978 arcade style (make_pixinv.swift)",
    ["inv_sheet", "hash", "mx_since"],
    body(PX=260.0, NC=11, NR=5, SX=16, SY=13, TOP=-60.0, STEP=3.0, NS=24, DROP=5.0, rowcell=CLASSIC_ROWS, colours=CLASSIC_COLS))

src("invfleet", "Pixel fleet", "a slow formation of our own pixel aliens, a step a beat, the bottom row bursting on the drop (made for the back layer)",
    "new: our own sprites in the 1978 arcade style (make_pixinv.swift)",
    ["inv_sheet", "hash", "mx_since"],
    body(PX=190.0, NC=9, NR=5, SX=18, SY=16, TOP=-48.0, STEP=2.0, NS=16, DROP=3.0, rowcell=CLASSIC_ROWS, colours=CLASSIC_COLS,
         fast=False, guns=False))

src("invparish", "Parish invaders", "the invasion in our own iconography: rows of pixel owls, badgers, martens, cows, heels, suits, crosses; one shot a beat, a row bursting on the drop",
    "new: the pack's own pictures pixelled down (make_pixinv.swift)",
    ["inv_sheet", "hash", "mx_since"],
    body(PX=300.0, NC=11, NR=4, SX=19, SY=18, TOP=-66.0, STEP=3.0, NS=24, DROP=4.0, rowcell=PARISH_ROWS, colours=PARISH_COLS, bunker=14, coach=True))


# ================================================================= the hit variants (1 Dec, mixer_hits.py)
# The same games, played on the drums: the formation steps on every kick, the cannon fires on every snare, the stars glint
# on the hats; the drop bursts the whole formation row by row from the bottom with the mothership crossing, and the
# camera takes the hits (pushed in on the kick, shoved on the snare, a lurch on the drop).
import mixer_hits
NEEDS.update(mixer_hits.NEEDS)
NEED_DEPS.update(mixer_hits.NEED_DEPS)

src("invaders_hit", "Pixel invaders (hit)", "the invaders on the drums: a step every kick, a shot every snare, the whole formation bursting row by row on the drop",
    "new: our own sprites in the 1978 arcade style (make_pixinv.swift); the hit variant (mixer_hits.py)",
    ["inv_sheet", "hash", "mx_since", "hit_cam"],
    body(PX=260.0, NC=11, NR=5, SX=16, SY=13, TOP=-60.0, STEP=3.0, NS=24, DROP=5.0, rowcell=CLASSIC_ROWS, colours=CLASSIC_COLS, hit=True))
src("invparish_hit", "Parish invaders (hit)", "the parish invasion on the drums: a step every kick, a shot every snare, every row bursting on the drop",
    "new: the pack's own pictures pixelled down (make_pixinv.swift); the hit variant (mixer_hits.py)",
    ["inv_sheet", "hash", "mx_since", "hit_cam"],
    body(PX=300.0, NC=11, NR=4, SX=19, SY=18, TOP=-66.0, STEP=3.0, NS=24, DROP=4.0, rowcell=PARISH_ROWS, colours=PARISH_COLS, bunker=14, coach=True, hit=True))
for _k in ("invaders_hit", "invparish_hit"):
    SOURCES[_k]["code"] = "    float2 hitc = hit_cam(c, 0.035, 0.010, 0.035, 0.0);\n" + mixer_hits._C.sub("hitc", SOURCES[_k]["code"])

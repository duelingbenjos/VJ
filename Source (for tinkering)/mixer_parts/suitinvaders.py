"""Mixer SOURCES: the suit invaders (10 Dec 2026: Benji asked for the arcade invasion "but with card suits & court
cards", and for the round "it should all be more bombastic ... we want a bit more action").

    suitinv     an arcade invasion dealt from a deck of cards. Rows of pixel suits with eyes and feet (a row of spades,
                of hearts, of diamonds, of clubs: the four-colour deck, white, red, cyan, green) march across on the
                beat under three officers, our own pixel jack, queen and king. At each wall the formation steps down a
                row: the officers deal a new row in at the top, and whatever is left of the front row shatters into
                suits on the joker's line. The joker at the bottom slides under the front row and picks one invader off
                on every beat: his shot lands on the beat with a white-hot beam from him to it (a tenth of a second),
                and each one bursts into a ring of suit-shaped pieces. Faster through the phrase: a step
                a beat for six bars (a wall and a new row every bar), two for four bars (a row every two beats), then
                for the last six bars half-length passes in the middle of the floor (a wall, a new row and a shattered
                row on every beat). On the drop the whole fleet, officers and all, explodes into suits flying out past
                the camera, with one flash; then the officers drop back in and deal the fleet again, a row on every
                beat, and for a couple of bars the rows run through the rainbow before they settle back into the four
                colours (the surprise). The kick pumps the formation, the snare lights the officers and drops a pip from
                the front row, the hats glint the stars.
    suitfleet   the same fleet for the BACK layer (or a quiet front): more and smaller, a step a beat and never faster,
                a new row dealt at each wall (every two bars) while the front row shatters, no joker; the same explosion
                and deal on the drop

How the march and the rows dropping in go together: the rows are a conveyor. The formation is always NR rows deep, from
the officers down to the front row. Stepping down a row (at each wall, and on every beat while the fleet is dealt after
a drop) moves every row down one place, and the new row comes out from behind the officers into the top place. The joker
only ever shoots the front row, in an order that changes every pass: in a bar-long pass he takes four of its seven,
and the wall shatters the rest.
The phrase ends at the wall it began at, with the same suits in the same places (the rows are numbered on across
phrases), so a phrase runs on into the next with no jump; only a drop restarts the fleet.

A drop here is the pack's own surge (q23). The explosion and the deal are timed from how far q23 has decayed (it halves
every 0.8 s, so its level is its age), and from nothing else: not the flash counts (q10, q30), which count differently
once the hit channel is uncapped. The lab's bar-1 accent lifts q23 to a half surge (0.45, the level 0.92 s after a
drop), so with the accents on each phrase opens on a half drop: no flash, the tail of the explosion (the fleet goes up
in a cloud of big suits that fades), and the fleet dealt again from its second row.

Everything else is on the app's beat clock, as mixer_parts/invaders.py (its helpers inv_pb, inv_phrase and inv_mod are
used here as they stand); with no tempo yet the kick count stands in. bc_suitinv.png (256 x 256, drawn by
photo_tools/make_suitinv.py; its three channels are three inks: the sprite's own colour, white, gold) is the one
texture. Our own sprites throughout: nothing is copied from any game or any deck, and there is no name, score or text.
THE PART CONTRACT at the top of mixer.py: s from c, on black; no loops, about nine texture reads a pixel, so it runs as
a BACK too. About 14% of the screen is lit. There is no flash limit (HITS AND LIGHT in mixer.py): the drop's explosion
and its flash, the kick's pump and the hits are as bright as looks good. Nothing here tears or cuts the picture (Benji,
10 Dec: "tears are cool for emphasis but not all the time"): march steps, bursts, falls and one flash on the drop.
"""
from mixer import NEEDS as _MIXER_NEEDS, _indent, _pieces

# the invaders' own clock helpers, as they stand (the mixer merges helper code by content, so they are put in once);
# not their sheet: this source has its own
_INV = "".join(p for p in _pieces(_MIXER_NEEDS["inv_sheet"]) if "pixinv" not in p)
assert "inv_pb" in _INV and "inv_phrase" in _INV and "sampler" not in _INV

NEEDS = {
    # si_spr(l, org, sz): the sprite whose top left texel is org, at its pixel l (0..sz, y down), 0 outside; texel
    # centres, so the linear filter reads one texel. si_col(su): suit su's colour in the four-colour deck (0 spades
    # white, 1 hearts red, 2 diamonds cyan, 3 clubs green). si_ink(t, a): a sprite's three inks as a colour (a its own).
    "si_sheet": """sampler sampler_fw_bc_suitinv;
float3 si_spr(float2 l, float2 org, float2 sz)
{
    float inb = step(0.0, l.x) * step(l.x, sz.x - 0.01) * step(0.0, l.y) * step(l.y, sz.y - 0.01);
    float2 t = (org + floor(clamp(l, float2(0.0, 0.0), sz - float2(1.0, 1.0))) + float2(0.5, 0.5)) / 256.0;
    return tex2D(sampler_fw_bc_suitinv, t).xyz * inb;
}
float3 si_col(float su)
{
    return su < 0.5 ? float3(0.96, 0.96, 0.92) : (su < 1.5 ? float3(1.0, 0.13, 0.22) : (su < 2.5 ? float3(0.10, 0.85, 1.0) : float3(0.22, 1.0, 0.30)));
}
float3 si_ink(float3 t, float3 a)
{
    return a * t.x + float3(0.96, 0.96, 0.92) * t.y + float3(1.0, 0.78, 0.20) * t.z;
}
""" + _INV,
}
NEED_DEPS = {}

SOURCES = {}

BOOMT = 1.5          # seconds the drop's explosion lasts


def _fill(code, **kw):
    """@KEY@ in the code replaced by its number, written as a float."""
    for k, v in kw.items():
        code = code.replace("@%s@" % k, v if isinstance(v, str) else "%.3f" % v)
    if "@" in code:
        raise SystemExit("suitinvaders.py: a number is missing: " + code[code.index("@"):][:30])
    return code


def _inverse(a, n):
    return [k for k in range(n) if (a * k) % n == 1][0]


def body(PX, NC, NR, SX, SY, NS, STEP, OY, Y0, fast=True, guns=True, lit=1.0, FG=9.0, JG=5.0, big=0.0):
    """The fleet's code. PX pixels across the screen; NC x NR suits in places SX x SY pixels; NS steps of STEP pixels a
    pass; OY the officers' top and Y0 the top row's top (pixels from the middle, y down). fast: two steps a beat from bar
    7 and a wall on every beat from bar 11 (else a step a beat). guns: the joker, his shots, the ring bursts and the
    falling pips.
    lit: the brightness of the sprites. FG the gap from the front row down to the joker's line, JG from the line to the
    joker. big: the size in pixels of one block of the giant suit behind the fleet (the front row's suit, 7 blocks
    across, dim, lit up on every step; it changes with the front row at each wall), 0 for none.

    The names in the code: pb beats into the phrase; cdrop seconds and db beats since the drop (99 with no live drop);
    S steps taken, fpass walls passed, bw beats since the last wall, shots the joker's hits landed in this pass; scp the
    conveyor's scroll in pixels and K the rows dealt so far (row n sits K - n places down); ext the rows dealt since the
    drop. A row's suit is n (plus the visit's and the phrase's offsets) mod 4."""
    A = 3 if NC % 3 else 5                          # the joker's order across the front row: a step of A places
    assert NC % A != 0
    # the phrase's three parts (fast): to beat B1 a step a beat and NS steps a pass; to B2 two steps a beat; then two
    # steps a beat and half the steps a pass (in the middle of the floor), so a wall on every beat
    B1, B2 = 24, 40
    NSh = NS // 2
    P1, P2 = B1 // NS, B1 // NS + (B2 - B1) * 2 // NS    # the walls passed by B1, by B2
    assert NS % 4 == 0 and B1 % NS == 0 and (B2 - B1) * 2 % NS == 0 and (64 - B2) * 2 % NSh == 0
    passes = P2 + (64 - B2) * 2 // NSh if fast else 64 // NS
    assert passes % 2 == 0                          # the phrase ends on the side it began on
    X0 = -(NC * SX + NS * STEP) * 0.5               # the formation's left edge at the left wall
    OP = NC * SX / 3.0                              # the officers' places
    assert OP == int(OP) and (OP - 24) % 2 == 0
    FY = Y0 + NR * SY + FG                          # the joker's line
    JY = FY + JG                                    # the joker's top
    if fast:
        steps = """float rate = pb < @B1@ ? 1.0 : 2.0;
float third = step(@B2@, pb);
float nsp = lerp(@NS@, @NSh@, third);
float sf = pb < @B1@ ? pb : (pb < @B2@ ? (pb - @B1@) * 2.0 : (pb - @B2@) * 2.0);
float lp = floor(floor(sf) / nsp);
float fpass = lp + (pb < @B1@ ? 0.0 : (pb < @B2@ ? @P1@ : @P2@));
float plenp = fpass < 0.5 ? @L3@ : (fpass < @P1@ + 0.5 ? @NS@ : (fpass < @P2@ + 0.5 ? @NSh@ : @L3@));
float thirdp = max(step(fpass, 0.5), step(@P2@ + 0.5, fpass));
float nspp = lerp(@NS@, @NSh@, thirdp);"""
    else:
        steps = """float rate = 1.0;
float third = 0.0;
float nsp = @NS@;
float sf = pb;
float lp = floor(floor(sf) / nsp);
float fpass = lp;
float plenp = @NS@;
float thirdp = 0.0;
float nspp = @NS@;"""
    code = """float pb = inv_pb();
float cdrop = -1.154 * log(max(q23, 0.0001));
float dlive = step(0.0005, q23);
float db = lerp(99.0, cdrop * max(bt_bpm, 60.0) / 60.0, dlive);
float boom = dlive * step(cdrop, @BOOMT@);
float rs = floor(q12 * 4.0) + @PASSES@ * inv_phrase();
float2 g = c * @PX@;
""" + steps + """
float S = floor(sf);
float spos = S - lp * nsp;
float bw = (sf - lp * nsp) / rate;
float ph = frac(bw);
float shots = floor(bw);
float gpass = inv_mod(fpass + @PASSES@ * inv_phrase(), 9973.0);
float even = step(inv_mod(fpass, 2.0), 0.5);
float xo = (lerp(nsp - spos, spos, even) + @OFF@ * third) * @STEP@;
float xop = (lerp(nspp - 1.0, 1.0, even) + @OFF@ * thirdp) * @STEP@;
float ext = clamp(floor(db), 0.0, @NR@);
float dfr = saturate(frac(db) / 0.4);
float deal = db < 1.0 ? 0.0 : min(floor(db) - 1.0 + dfr * dfr, @NR@);
float ew = saturate(bw / 0.3);
float scp = floor((fpass - 1.0 + ew * ew + deal) * @SY@ + 0.5);
float K = fpass + ext;
float fx = g.x - (@X0@ + xo);
float ci = floor(fx / @SX@);
float ty = scp - (g.y - @Y0@);
float n = -floor(-ty / @SY@);
float j = K - n;
float inF = step(0.0, ci) * step(ci, @NCm1@) * step(-0.5, j) * step(j, ext - 0.5);
float2 l = float2(fx - ci * @SX@ - @SXpad@, n * @SY@ - ty);
float su = inv_mod(n + rs, 4.0);
float seedp = floor(bc_hash(float2(gpass, 7.0)) * @NC@);
float seedq = floor(bc_hash(float2(inv_mod(gpass + 9972.0, 9973.0), 7.0)) * @NC@);
float k0 = 1.0 + inv_mod(@AINV@ * (ci - seedp) - 1.0, @NC@);
float dead = @GUNS@ * step(k0, shots) * step(@NR@ + 1.0 + bw - k0, db) * step(@NRm15@, j);
float wave = dlive * (1.0 - smoothstep(@NR@ + 1.0, @NR@ + 6.0, db));
float3 rainbow = bc_hsv(frac(q11 * 0.45 - (g.x + 1.6 * g.y) * 0.006), 0.80, 1.0);
float3 rcol = lerp(si_col(su), rainbow, 0.92 * wave) * (@LIT@ * (0.74 + 0.26 * q1));
float3 tv = si_spr(l, float2(su * 32.0 + inv_mod(S + n, 2.0) * 16.0, 0.0), float2(16.0, 16.0)) * inF * (1.0 - dead);
float3 o = rcol * tv.x;
float odr = 1.0 - saturate((db - 0.35) / 0.55);
float ohop = 2.0 * (step(bw, 0.12) + step(1.0, db) * step(db, @NR@ + 0.99) * step(frac(db), 0.12));
float oi = floor(fx / @OP@);
float2 ol = float2(fx - oi * @OP@ - @OPpad@, g.y - (@OY@ - floor(odr * odr * 44.0) + min(ohop, 2.0)));
float3 ov = si_spr(ol, float2(oi * 64.0 + even * 32.0, 32.0), float2(24.0, 20.0)) * step(0.0, oi) * step(oi, 2.0) * step(0.35, db);
float3 orobe = oi < 0.5 ? float3(0.22, 1.0, 0.30) : (oi < 1.5 ? float3(1.0, 0.13, 0.22) : float3(0.10, 0.62, 1.0));
float3 oc = si_ink(ov, lerp(orobe, rainbow, 0.6 * wave)) * (@LIT@ * (0.82 + 0.18 * q19));
oc = lerp(oc, float3(1.0, 1.0, 1.0), 0.35 * q19 * step(0.01, ov.x + ov.z));
o = lerp(o, oc, step(0.01, ov.x + ov.y + ov.z));
float fci = floor((g.x - (@X0@ + xop)) / @SX@);
float k0p = 1.0 + inv_mod(@AINV@ * (fci - seedq) - 1.0, @NC@);
float fsurv = 1.0 - @GUNS@ * step(k0p, plenp) * step(@NR@ + 1.0 + bw + plenp - k0p, db);
float fon = step(@NR@, db - bw) * step(bw, 0.85) * step(0.0, fci) * step(fci, @NCm1@) * fsurv;
float2 fd = float2(g.x - (@X0@ + xop) - (fci + 0.5) * @SX@, g.y - (@YB@ + 3.0 * bw + 24.0 * bw * bw));
float2 fq = float2(step(0.0, fd.x) * 2.0 - 1.0, step(0.0, fd.y) * 2.0 - 1.0);
float2 fl = fd - fq * float2(3.5 + 2.0 * bw, 3.5 + 6.0 * bw) + float2(3.5, 3.5);
float fsu = inv_mod(K - @NR@ + rs, 4.0);
float3 fv = si_spr(fl, float2(fsu * 8.0, 16.0), float2(7.0, 7.0)) * fon;
o = max(o, lerp(float3(1.0, 1.0, 1.0), si_col(fsu), saturate(bw * 3.5)) * fv.x * (1.0 - 0.85 * smoothstep(0.45, 0.85, bw)));
"""
    if guns:
        code += """float tci = inv_mod(@A@ * (shots + 1.0) + seedp, @NC@);
float lci = shots > 0.5 ? inv_mod(@A@ * shots + seedp, @NC@) : inv_mod(@A@ * plenp + seedq, @NC@);
float fireOn = step(@NR@, db - ph);
float fired = step(@NR@ + 1.0, db - ph);
float park = 34.0 * sin(q11 * 1.9);
float jx = lerp(lerp(park, @X0@ + xo + (lci + 0.5) * @SX@, fired), @X0@ + xo + (tci + 0.5) * @SX@, smoothstep(0.04, 0.38, ph));
jx = floor(lerp(park, jx, fireOn));
float jrec = step(0.55, ph) * step(ph, 0.68) * fireOn - 3.0 * boom * sin(3.14159 * saturate(cdrop / 0.45));
float2 jl = g - float2(jx - 7.0, @JY@ + floor(jrec + 0.5));
float3 jv = si_spr(jl, float2(inv_mod(floor(pb), 2.0) * 16.0, 64.0), float2(15.0, 15.0));
o = max(o, si_ink(jv, float3(1.0, 0.20, 0.85)) * @LIT@);
float fence = step(abs(g.y - @FY@), 0.5) * step(0.5, frac(g.x * 0.25)) * step(abs(g.x), @PXh@ - 3.0);
o = max(o, float3(1.0, 0.78, 0.20) * fence * (0.30 + 0.45 * step(bw, 0.2)));
float bfl = saturate((ph - 0.55) / 0.45);
float by = lerp(@JY@ - 2.0, @YB@ + 4.0, bfl * bfl);
float bolt = step(abs(g.x - jx - 0.5), 1.0) * step(by, g.y) * step(g.y, by + 6.0) * step(0.55, ph) * fireOn;
float btr = step(abs(g.x - jx - 0.5), 0.5) * step(by + 6.0, g.y) * step(g.y, @JY@ - 1.0) * step(0.55, ph) * fireOn;
o = max(o, float3(1.0, 0.97, 0.70) * bolt + float3(0.9, 0.25, 0.75) * btr * 0.5);
float hsp = shots * rate - 1.0;
float xoh = shots > 0.5 ? (lerp(nsp - hsp, hsp, even) + @OFF@ * third) * @STEP@ : xop;
float2 hp = float2(@X0@ + xoh + (lci + 0.5) * @SX@, @YB@);
float2 hd0 = g - hp;
float2 hd = hd0 - float2(0.0, 12.0 * ph * ph);
float hr = 5.0 + 27.0 * (1.0 - (1.0 - ph) * (1.0 - ph));
float hspin = 0.9 * ph + 0.52;
float hth = floor((atan2(hd.y, hd.x) - hspin) / 1.0472 + 0.5) * 1.0472 + hspin;
float2 hl = hd - hr * float2(cos(hth), sin(hth)) + float2(3.5, 3.5);
float hsu = inv_mod(K - @NR@ + 1.0 - step(shots, 0.5) + rs, 4.0);
float hon = fired * step(ph, 0.94);
float3 hcol = lerp(float3(1.0, 1.0, 1.0), si_col(hsu), saturate(ph * 3.0)) * (1.0 - 0.8 * smoothstep(0.55, 0.94, ph));
float3 hv = si_spr(hl, float2(hsu * 8.0, 16.0), float2(7.0, 7.0)) * hon;
o = max(o, hcol * hv.x);
float hth2 = floor((atan2(hd.y, hd.x) + 1.3 * ph) / 1.5708 + 0.5) * 1.5708 - 1.3 * ph;
float2 hl2 = hd - hr * 0.48 * float2(cos(hth2), sin(hth2)) + float2(2.5, 2.5);
float3 hv2 = si_spr(hl2, float2(hsu * 8.0, 24.0), float2(5.0, 5.0)) * hon;
o = max(o, hcol * hv2.x);
float2 ha = abs(floor(hd0) + float2(0.5, 0.5));
float hk = saturate(1.0 - ph / 0.22);
float star = step(ha.x + ha.y, 11.0 * hk) + step(min(ha.x, ha.y), 1.0) * step(max(ha.x, ha.y), 22.0 * hk);
o = max(o, float3(1.0, 1.0, 0.92) * min(star, 1.0) * fired * step(0.001, hk));
float bmk = fired * saturate(1.0 - ph / 0.22);
float beam = step(abs(g.x - hp.x), 0.6 + 2.4 * bmk) * step(hp.y, g.y) * step(g.y, @JY@ + 2.0);
o = max(o, lerp(float3(1.0, 0.25, 0.85), float3(1.0, 1.0, 1.0), bmk * bmk) * beam * bmk);
float bk = mx_since_snare();
float bci = floor(bc_hash(float2(q20, 5.0)) * @NC@);
float2 bl = g - float2(@X0@ + @XMID@ + (bci + 0.5) * @SX@ - 2.5, @YBB@ + bk * 70.0 - 2.5);
float bsu = inv_mod(K - @NR@ + 1.0 + rs, 4.0);
float3 bv = si_spr(bl, float2(bsu * 8.0, 24.0), float2(5.0, 5.0)) * step(bk, 0.55) * step(0.5, q20) * step(@NR@ + 0.5, db);
o = max(o, si_col(bsu) * bv.x);
"""
    if big:
        code += """float gsu = inv_mod(K - @NR@ + 1.0 + rs, 4.0);
float gbp = (1.0 - ph) * (1.0 - ph);
float3 gv = si_spr((g - float2(0.0, @BGY@)) / (@BGZ@ * (1.0 + 0.08 * gbp)) + float2(3.5, 3.5), float2(gsu * 8.0, 16.0), float2(7.0, 7.0));
float3 gc = si_col(gsu) * gv.x * (0.11 + 0.21 * gbp) * smoothstep(@NR@, @NR@ + 1.0, db);
o = max(o, gc * (1.0 - step(0.02, max(o.x, max(o.y, o.z)))));
"""
    code += """if (boom > 0.5)
{
    float te = 1.0 - exp(-2.6 * cdrop);
    float2 ec = float2(0.0, @EY@);
    float2 eg = g - float2(0.0, 16.0 * cdrop * cdrop);
    float efade = 1.0 - smoothstep(0.55 * @BOOMT@, @BOOMT@, cdrop);
    float3 ehot = float3(1.0, 1.0, 1.0) * saturate(1.0 - cdrop * 2.5);
    float ea = 1.0 + 2.4 * te;
    float2 ia = floor((bc_rot(eg - ec, -0.55 * te) / ea + ec - float2(@LX0@, @LY0@)) / float2(@FXP@, @FYP@));
    float ina = step(0.0, ia.x) * step(ia.x, @LNX@) * step(0.0, ia.y) * step(ia.y, @LNY@) * step(inv_mod(ia.x + ia.y, 2.0), 0.5);
    float2 pa = ec + bc_rot(float2(@LX0@, @LY0@) + (ia + float2(0.5, 0.5)) * float2(@FXP@, @FYP@) - ec, 0.55 * te) * ea;
    float cta = step(ia.y, 2.5);
    float sua = lerp(inv_mod(floor((ia.y - 3.0) * 0.5) + rs + q24, 4.0), inv_mod(ia.x + ia.y * 3.0, 4.0), cta);
    float3 va = si_spr((eg - pa) / (1.0 + 1.5 * te) + float2(3.5, 3.5), float2(sua * 8.0, 16.0), float2(7.0, 7.0)) * ina;
    float3 cla = lerp(lerp(si_col(sua), float3(1.0, 0.78, 0.20), cta), bc_hsv(frac(q11 * 0.9 + ia.x * 0.06 + ia.y * 0.09), 0.75, 1.0), saturate(cdrop * 2.2 - 0.25));
    o = max(o, max(cla, ehot) * va.x * efade);
    float eb = 1.0 + 5.0 * te;
    float2 ib = floor((bc_rot(eg - ec, 0.8 * te) / eb + ec - float2(@LX0@, @LY0@)) / float2(@FXP@, @FYP@));
    float inb = step(0.0, ib.x) * step(ib.x, @LNX@) * step(0.0, ib.y) * step(ib.y, @LNY@) * step(0.5, inv_mod(ib.x + ib.y, 2.0));
    float2 pq = ec + bc_rot(float2(@LX0@, @LY0@) + (ib + float2(0.5, 0.5)) * float2(@FXP@, @FYP@) - ec, -0.8 * te) * eb;
    float ctb = step(ib.y, 2.5);
    float sub = lerp(inv_mod(floor((ib.y - 3.0) * 0.5) + rs + q24, 4.0), inv_mod(ib.x + ib.y * 3.0, 4.0), ctb);
    float3 vb = si_spr((eg - pq) / (1.0 + 2.3 * te) + float2(3.5, 3.5), float2(sub * 8.0, 16.0), float2(7.0, 7.0)) * inb;
    float3 clb = lerp(lerp(si_col(sub), float3(1.0, 0.78, 0.20), ctb), bc_hsv(frac(q11 * 0.9 + ib.x * 0.06 + ib.y * 0.09 + 0.3), 0.75, 1.0), saturate(cdrop * 2.2 - 0.25));
    o = max(o, max(clb, ehot) * vb.x * efade);
    float2 rg = floor(g - ec) + float2(0.5, 0.5);
    float ring = step(abs(length(rg * float2(1.0, 1.25)) - 190.0 * te), 2.5 + 3.0 * te) * efade;
    o = max(o, lerp(float3(1.0, 1.0, 1.0), float3(1.0, 0.78, 0.20), saturate(cdrop * 3.0)) * ring * 0.85);
    o += float3(1.0, 0.95, 0.85) * 0.9 * saturate(1.0 - cdrop / 0.22);
}
float scan = 0.86 + 0.14 * step(0.5, frac(g.y));
float tw = step(0.988, bc_hash(floor(g * 0.5))) * (0.05 + 0.20 * q21) * (0.6 + 0.4 * sin(q11 * 0.7 + bc_hash(floor(g * 0.5) + 3.0) * 6.28));
s = o * scan + float3(tw, tw, tw * 1.2) + float3(0.004, 0.004, 0.008);
"""
    return _fill(code, PX=PX, NC=NC, NCm1=NC - 1, NR=NR, NRm15=NR - 1.5, SX=SX, SY=SY, NS=NS, STEP=STEP, OY=OY, Y0=Y0,
                 X0=X0, SXpad=(SX - 16) * 0.5, OP=OP, OPpad=(OP - 24) * 0.5, FY=FY, JY=JY, PXh=PX * 0.5,
                 YB=Y0 + (NR - 0.5) * SY, YBB=Y0 + NR * SY, XMID=NS * STEP * 0.5, PASSES=passes,
                 B1=B1, B2=B2, P1=P1, P2=P2, NSh=NSh, L3=NSh * 0.5, OFF=NS * 0.25, A=A, AINV=_inverse(A, NC), GUNS=1.0 if guns else 0.0, LIT=lit,
                 BOOMT=BOOMT, EY=Y0 + NR * SY * 0.5 - 8.0, LX0=X0 + NS * STEP * 0.5, LY0=Y0 - 1.5 * SY,
                 FXP=SX * 0.5, FYP=SY * 0.5, LNX=2 * NC - 1, LNY=2 * NR + 2,
                 BGZ=big or 1.0, BGY=(OY + JY + 15.0) * 0.5)


def src(key, label, about, origin, needs, code, **more):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code), **more)


_NEEDS = ["si_sheet", "hash", "hsv", "rot", "mx_since"]
_ORIGIN = "new: our own pixel suits, jack, queen, king and joker (photo_tools/make_suitinv.py)"
# The four suits keep their colours (white spades, red hearts, cyan diamonds, green clubs): they are how the rows are
# told apart. So both sources take none of the lab's hue turn (hue_turn, mixer.py: above _load_parts), as the front or
# the back; the drop, the pump, the light and the camera react as before. (11 Dec 2026, software takes: with the lab's
# hue turn, a step a bar and a fifth of a turn more on each drop, the hearts went purple, magenta and pink through a
# phrase and the clubs orange and yellow; held, 76% of the coloured pixels sit on the set colours through the phrase,
# against 40%, and 72% against 50% with the fleet as a back behind a front that still turns.)
_HOLD = dict(hue_turn=0.0)

src("suitinv", "Suit invaders", "rows of pixel spades, hearts, diamonds and clubs marching on the beat under a jack, queen and king; "
    "the joker picks one off a beat, a new row is dealt at each wall, and the whole fleet explodes into suits on the drop",
    _ORIGIN, _NEEDS,
    body(PX=184.0, NC=6, NR=4, SX=18, SY=14, NS=4, STEP=18.0, OY=-51.0, Y0=-29.0, FG=5.0, JG=3.0), **_HOLD)

src("suitfleet", "Suit fleet", "a slow fleet of pixel suits under its jack, queen and king, a step a beat, a new row dealt at each wall, "
    "exploding into suits on the drop (made for the back layer)",
    _ORIGIN, _NEEDS,
    body(PX=264.0, NC=9, NR=5, SX=18, SY=15, NS=8, STEP=11.0, OY=-62.0, Y0=-40.0, fast=False, guns=False, lit=0.9),
    **_HOLD)

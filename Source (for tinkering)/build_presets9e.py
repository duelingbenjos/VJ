"""Bog Couture: Errortext, a page per preset (26 Nov 2026 evening review). Benji: "Errortext all of those are absolutely
lit. Each page deserves its own preset complete with progressions."

Eight presets, numbered 86, 87 and 95-100 (numbers freed by the cuts), one for each page of the service: the index, the
news, the weather, the sport, the TV, travel, the horoscopes, and TONIGHT'S HAND, a card page for the party's
deck-of-cards theme. The pages are drawn by make_bogtext.swift into bc_ttx2.png (see the list at the top of its second
half); everything that moves is added here: the page number and the clock in the header, cursors and highlights, lines
typing in, subpages turning over, the figures, the weather, the race, the cards, the trains.

Same scene machinery as Vols. 7 and 8 (build_presets6.py): modes() moves to another scene every dozen or so capped
flashes and on every drop; MODEW(n) gives each scene's weight. On top of that each preset runs a subpage clock
(subpages() below): q31 counts subpages (one every k capped flashes), q32 is the seconds since the subpage turned,
q13 the kicks since then, q17 the seconds since the last capped flash. Run with part of a preset's name to build just
that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import atlas_fn
from build_presets3 import sdf_fn

V7.PRESETS.clear()                    # this file builds only its own presets


def subpages(k, extra=()):
    init = ["spl=-1; spt=0; skb=0; lkk=0;"]
    frame = ["spg=floor(scount/%d); chg=1-equal(spg,spl); spt=if(chg,time,spt); skb=if(chg,bcount,skb); spl=spg;" % k,
             "lkk=if(isbeat,time,lkk); q31=spg; q32=time-spt; q13=bcount-skb; q17=time-laststrobe;"] + list(extra)
    return init, frame


# ---------------------------------------------------------------- the teletext toolkit
# bc_tx: one pixel of page pg of bc_ttx2 at page pixel px (240 x 250 to a page); flashing text blinks on the capped flash.
# bc_gl: one character of the font row (0-9 digits, 10 : 11 / 12 . 13 - 14 % 15 + 16 space, 40-65 A-Z, 66 ' 67 ! 68 ? 69 &)
# bc_num: a digit of value v printed right-aligned in character columns c0..c1, at column cc (z = 1 keeps leading zeros)
# bc_hd: the header's live fields: page number (columns 1-3; green and counting while the set searches) and the clock
# bc_tc: the seven teletext colours (0 red, 1 green, 2 yellow, 3 blue, 4 magenta, 5 cyan, 6 white, repeating)
# bc_bk / bc_bkc: the mosaic block under a page pixel (80 x 75 blocks, 2 x 3 to a character) and its centre
# bc_scr: the screen to page pixels: wide = 0 is a 4:3 set, 1 fills the width; bulge curves it like the glass
H_T2 = H_HASH + """sampler sampler_pc_bc_ttx2;
float3 bc_tx(float pg, float2 px)
{
    float inb = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    float2 q = clamp(px, float2(0.5, 0.5), float2(239.5, 249.5));
    float row = floor(pg / 4.0 + 0.001);
    float3 t = tex2D(sampler_pc_bc_ttx2, float2(((pg - row * 4.0) * 240.0 + q.x) / 960.0, (row * 250.0 + q.y) / 1750.0)).xyz;
    float mx = max(t.x, max(t.y, t.z));
    float fl = step(mx, 0.9) * step(0.5, frac(q10 * 0.5));
    return t / max(mx, 0.01) * step(0.5, mx) * (1.0 - fl) * inb;
}
float bc_gl(float ch, float2 f)
{
    float r = floor(ch / 40.0 + 0.001);
    float2 px = float2((ch - r * 40.0 + clamp(f.x, 0.02, 0.98)) * 6.0, (r + clamp(f.y, 0.02, 0.98)) * 10.0);
    float inb = step(0.0, f.x) * step(f.x, 1.0) * step(0.0, f.y) * step(f.y, 1.0);
    return step(0.5, tex2D(sampler_pc_bc_ttx2, float2((720.0 + px.x) / 960.0, (1250.0 + px.y) / 1750.0)).x) * inb;
}
float bc_num(float v, float cc, float c0, float c1, float z, float2 f)
{
    float e = max(c1 - cc, 0.0);
    float d = floor(max(v, 0.0) / pow(10.0, e) + 0.001);
    float show = step(c0 - 0.5, cc) * step(cc, c1 + 0.5) * max(z, max(step(0.5, d), step(e, 0.5)));
    return bc_gl(d - 10.0 * floor(d / 10.0), f) * show;
}
float3 bc_hd(float3 col, float2 px, float pn, float nd, float roll)
{
    float inh = step(0.0, px.y) * step(px.y, 10.0) * step(0.0, px.x) * step(px.x, 240.0);
    float cc = floor(px.x / 6.0);
    float2 f = float2(frac(px.x / 6.0), px.y / 10.0);
    float ts = 85620.0 + q11;
    float hh = floor(ts / 3600.0);
    float mm = floor(ts / 60.0);
    float rn = floor(q11 * 23.0);
    float pv = lerp(pn, 100.0 + rn - 800.0 * floor(rn / 800.0), roll);
    float pd = bc_num(pv, cc, 1.0, 3.0, 1.0, f) * step(cc, nd + 0.5);
    float ck = bc_num(hh - 24.0 * floor(hh / 24.0), cc, 32.0, 33.0, 1.0, f) + bc_num(mm - 60.0 * floor(mm / 60.0), cc, 35.0, 36.0, 1.0, f) + bc_num(floor(ts) - 60.0 * mm, cc, 38.0, 39.0, 1.0, f);
    return saturate(col + (lerp(float3(1.0, 1.0, 1.0), float3(0.0, 1.0, 0.0), roll) * pd + float3(1.0, 1.0, 0.0) * ck) * inh);
}
float3 bc_tc(float i)
{
    i = 1.0 + i - 7.0 * floor(i / 7.0);
    return float3(i - 2.0 * floor(i / 2.0), floor(i / 2.0) - 2.0 * floor(i / 4.0), floor(i / 4.0));
}
float2 bc_bk(float2 px)
{
    float cx = floor(px.x / 6.0);
    float ry = px.y - 10.0 * floor(px.y / 10.0);
    return float2(cx * 2.0 + step(3.0, px.x - cx * 6.0), floor(px.y / 10.0) * 3.0 + step(3.0, ry) + step(7.0, ry));
}
float2 bc_bkc(float2 b)
{
    float r = floor(b.y / 3.0 + 0.001);
    return float2(b.x * 3.0 + 1.5, r * 10.0 + 1.5 + (b.y - r * 3.0) * 3.5);
}
float2 bc_scr(float2 c, float wide, float bulge)
{
    float2 p = c / float2(lerp(0.75, 0.97, wide), 0.54);
    p *= 1.0 + bulge * dot(p, p);
    return (p + float2(0.5, 0.5)) * float2(240.0, 250.0);
}
float bc_lit(float3 t)
{
    return step(0.5, max(t.x, max(t.y, t.z)));
}
"""
# the glass: scan lines every second page row, and a dark edge
CRT = """float3 bc_crt(float3 col, float2 px)
{
    float2 e = abs(px / float2(240.0, 250.0) - float2(0.5, 0.5)) * 2.0;
    float inp = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    return col * (0.80 + 0.20 * step(0.3, frac(px.y * 0.5))) * (1.0 - 0.25 * dot(e * e, e * e)) * inp;
}
"""
# a drop recolours every lit pixel row by row for the first three flashes after it (hue only, so no full-screen flash)
DROPCOL = """    float dk = step(q30, 2.5);
"""


SPI = subpages(8)[0]


# ================================================================= 86 Errortext P100 Index
# The front page of the service. Scenes: the index on the telly, a cursor working down the list a flash at a time
# and keying the page number into the header a digit at a time; the ERRORTEXT logo huge, its blocks arriving one by
# one, between the levels drawn as block bars; the whole service as a wall of nine pages, the cursor hopping between
# them and each one turning its subpages; and the page search: the header counting through the pages in green
# while the number asked for stands huge in the middle, then the page paints in from the top.
# kick: blocks of the logo pop. hats: the logo letters change colour. drop: every row a new colour for three flashes.
@preset("86 Errortext P100 Index", nmodes=4, every=12, init=SPI, frame=subpages(8)[1])
def p86():
    warp = H_T2 + CRT + """shader_body
{
""" + C0 + MODEW(4) + DROPCOL + """    float2 p0 = bc_scr(c, 0.35, 0.05);
    float3 s0 = bc_tx(0.0, p0);
    float r0 = floor(p0.y / 10.0);
    float k0 = floor(p0.x / 6.0);
    float it = q10 - 10.0 * floor(q10 / 10.0);
    float ir = 7.0 + it - 5.0 * floor(it / 5.0);
    float ic = 19.0 * floor(it / 5.0);
    float sel = step(abs(r0 - ir), 0.5) * step(ic - 0.5, k0) * step(k0, ic + 18.5);
    float lit0 = bc_lit(s0);
    s0 = lerp(s0, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), lit0), sel);
    float inlogo = step(0.5, r0) * step(r0, 4.5);
    s0 = lerp(s0, bc_tc(floor((k0 - 2.0) / 4.0) * 2.0 + floor(q28 * 0.25) + q24 * 3.0) * lit0, inlogo);
    float pn = 101.0 + step(0.5, it) * 59.0 + step(1.5, it) * 40.0 + step(2.5, it) * 2.0 + step(3.5, it) * 98.0 - step(4.5, it) * 120.0 + step(5.5, it) * 10.0 + step(6.5, it) * 210.0 + step(7.5, it) - step(8.5, it) * 99.0;
    s0 = bc_hd(s0, p0, pn, 1.0 + floor(q17 * 8.0), 0.0);
    s0 = lerp(s0, bc_tc(r0 + floor(q11 * 3.0)) * bc_lit(s0), dk);
    s0 = bc_crt(s0, p0);

    float2 p1 = float2(12.0 + (c.x / 0.94 + 0.5) * 210.0, 26.5 + c.y * 190.0);
    float2 b1 = bc_bk(p1);
    float2 bc1 = bc_bkc(b1);
    float3 t1 = bc_tx(0.0, bc1);
    float on1 = bc_lit(t1) * step(10.0, bc1.y) * step(bc1.y, 44.0) * step(12.0, bc1.x) * step(bc1.x, 222.0);
    float arrive = step(bc_hash(b1 + float2(q31 * 7.0, 3.0)), q32 * 1.6);
    float ry1 = p1.y - 10.0 * floor(p1.y / 10.0);
    float fy1 = lerp(lerp(ry1 / 3.0, (ry1 - 3.0) / 4.0, step(3.0, ry1)), (ry1 - 7.0) / 3.0, step(7.0, ry1));
    float fx1 = frac(p1.x / 3.0);
    float led = step(0.10, fx1) * step(fx1, 0.90) * step(0.10, fy1) * step(fy1, 0.90);
    float3 lc = bc_tc(floor((bc1.x - 12.0) / 24.0) * 2.0 + floor(q28 * 0.25) + q24 * 3.0);
    lc = lerp(lc, float3(1.0, 1.0, 1.0), step(0.9, bc_hash(b1 + float2(q2, 1.0))) * q1);
    float3 s1 = lc * on1 * arrive * led;
    float2 eg = float2(floor((c.x + 0.5) * 64.0), floor((c.y + 0.28125) / 0.5625 * 36.0));
    float ef = (c.x + 0.5);
    float lvl = lerp(lerp(q3, q26, smoothstep(0.25, 0.42, ef)), q6, smoothstep(0.58, 0.75, ef));
    float eh = floor(saturate(lvl * 0.42) * 9.0 * (0.55 + 0.6 * bc_hash(float2(eg.x, floor(q11 * 7.0)))) + 3.0 * q1 * bc_hash(float2(eg.x, q2)));
    float ee = min(eg.y, 35.0 - eg.y);
    float2 ecf = frac(float2((c.x + 0.5) * 64.0, (c.y + 0.28125) / 0.5625 * 36.0));
    float eon = step(ee, eh) * step(0.12, ecf.x) * step(ecf.x, 0.88) * step(0.12, ecf.y) * step(ecf.y, 0.88);
    float3 ecol = lerp(lerp(float3(0.0, 1.0, 0.0), float3(1.0, 1.0, 0.0), step(3.5, ee)), float3(1.0, 0.0, 0.0), step(6.5, ee));
    s1 = lerp(ecol * eon * 0.45, s1, step(0.05, on1 * arrive));
    s1 = lerp(s1, bc_tc(b1.y * 0.34 + floor(q11 * 3.0)) * bc_lit(s1), dk);

    float2 g2 = float2(c.x + 0.5, c.y / 0.5625 + 0.5) * 3.0;
    float2 id2 = floor(g2);
    float k2 = id2.x + id2.y * 3.0;
    float sel2 = q10 - 9.0 * floor(q10 / 9.0);
    float me = step(abs(k2 - sel2), 0.5);
    float2 f2 = (frac(g2) - float2(0.5, 0.5)) / lerp(0.84, 0.93, me) + float2(0.5, 0.5);
    float2 p2 = f2 * float2(240.0, 250.0);
    float sub4 = q31 - 4.0 * floor(q31 / 4.0);
    float sub3 = q31 - 3.0 * floor(q31 / 3.0);
    float pg2 = lerp(1.0 + sub4, 5.0, step(0.5, k2));
    pg2 = lerp(pg2, 8.0, step(1.5, k2));
    pg2 = lerp(pg2, 10.0, step(2.5, k2));
    pg2 = lerp(pg2, 11.0, step(3.5, k2));
    pg2 = lerp(pg2, 13.0, step(4.5, k2));
    pg2 = lerp(pg2, 14.0, step(5.5, k2));
    pg2 = lerp(pg2, 17.0 + sub3, step(6.5, k2));
    pg2 = lerp(pg2, 21.0, step(7.5, k2));
    float pn2 = 101.0 + step(0.5, k2) * 59.0 + step(1.5, k2) * 40.0 + step(2.5, k2) * 2.0 + step(3.5, k2) * 98.0 + step(4.5, k2) * 2.0 - step(5.5, k2) * 122.0 + step(6.5, k2) * 10.0 + step(7.5, k2) * 211.0;
    float3 s2 = bc_hd(bc_tx(pg2, p2), p2, pn2, 3.0, 0.0);
    s2 *= lerp(0.6, 1.0, me) * lerp(1.0, step(p2.y, q17 * 700.0), me);
    float2 fe = abs(f2 - float2(0.5, 0.5));
    float frame2 = me * step(0.5, max(fe.x, fe.y)) * step(max(fe.x - 0.5, fe.y - 0.5), 0.025);
    s2 = lerp(s2, float3(1.0, 1.0, 0.0) * (0.7 + 0.3 * q9), frame2);
    s2 = lerp(s2, bc_tc(floor(p2.y / 10.0) + floor(q11 * 3.0)) * bc_lit(s2), dk);
    s2 = bc_crt(s2, p2);

    float fi = q31 - 8.0 * floor(q31 / 8.0);
    float pg3 = 1.0 + step(0.5, fi) * 4.0 + step(1.5, fi) * 3.0 + step(2.5, fi) * 3.0 + step(3.5, fi) * 3.0 + step(4.5, fi) * 3.0 + step(5.5, fi) * 3.0 - step(6.5, fi) * 7.0;
    float pn3 = 101.0 + step(0.5, fi) * 59.0 + step(1.5, fi) * 40.0 + step(2.5, fi) * 100.0 - step(3.5, fi) * 120.0 + step(4.5, fi) * 10.0 + step(5.5, fi) * 210.0 - step(6.5, fi) * 98.0;
    float srch = step(q32, 1.3);
    float2 p3 = bc_scr(c, 0.0, 0.07);
    float3 s3 = bc_tx(pg3, p3) * max(step(p3.y, 10.0), step(p3.y, (q32 - 1.3) * 450.0));
    s3 = bc_hd(s3, p3, pn3, 3.0, srch);
    float2 gp = float2((c.x + 0.27) / 0.03, (c.y + 0.17) / 0.034);
    float gi = floor(gp.x / 6.0);
    float gm = bc_num(pn3, gi + 1.0, 1.0, 3.0, 1.0, float2(frac(gp.x / 6.0), gp.y / 10.0)) * step(0.0, gp.x) * step(gp.x, 18.0);
    float2 gq = frac(gp);
    gm *= step(0.1, gq.x) * step(gq.x, 0.9) * step(0.1, gq.y) * step(gq.y, 0.9) * step(gi + 0.5, 1.0 + floor(q32 * 4.0));
    s3 = lerp(s3, float3(0.0, 1.0, 0.0) * (0.75 + 0.25 * q1), gm * srch);
    s3 = lerp(s3, bc_tc(floor(p3.y / 10.0) + floor(q11 * 3.0)) * bc_lit(s3), dk);
    s3 = bc_crt(s3, p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 87 Errortext P101 News
# Four stories, a subpage each, turning over every six capped flashes: the new page paints in over the old one from the
# top, then the story types itself out, then its picture develops block by block. The pictures are teletext mosaics of
# photographs (the mirror ball, the brown teapot, a gull, a sheep: bc_trace and bc_trace2), a colour to each
# character cell, as the real thing did it. Scenes: the page; SIZE (the set's double-size button: the top half, then
# the bottom half); all four subpages at once with the one on air lit; and MIX (the page over its own picture, huge).
# kick: picture blocks pop white. drop: NEWSFLASH, SCENES AT THE BROWN MOUNTAIN, boxed across the page for four flashes.
NEWSPIC = """float bc_pic(float2 p, float s)
{
    float a = bc_trace(p, lerp(5.0, 2.0, step(0.5, s)));
    float b = bc_trace2(p, lerp(5.0, 0.0, step(2.5, s)));
    return lerp(a, b, step(1.5, s));
}
float3 bc_npic(float2 bk, float2 b0, float2 bs, float2 asp, float s, float dev)
{
    float2 rel = (bk + float2(0.5, 0.5) - b0) / bs;
    float inb = step(0.0, rel.x) * step(rel.x, 1.0) * step(0.0, rel.y) * step(rel.y, 1.0);
    float v = bc_pic((rel - float2(0.5, 0.5)) * asp, s);
    float2 cell = floor(bk / float2(2.0, 3.0));
    float2 crel = (cell * float2(2.0, 3.0) + float2(1.0, 1.5) - b0) / bs;
    float vc = bc_pic((crel - float2(0.5, 0.5)) * asp, s);
    float t = saturate((max(vc, v) - 0.25) / 0.75);
    float3 ca = bc_tc(lerp(lerp(lerp(5.0, 2.0, step(0.5, s)), 6.0, step(1.5, s)), 2.0, step(2.5, s)));
    float3 cb = bc_tc(lerp(lerp(lerp(4.0, 0.0, step(0.5, s)), 5.0, step(1.5, s)), 4.0, step(2.5, s)));
    float3 col = lerp(lerp(cb, ca, step(0.30, t)), float3(1.0, 1.0, 1.0), step(0.62, t));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.93, bc_hash(bk + float2(q2, s))) * q1);
    return col * step(0.15, v) * inb * step(bc_hash(bk + float2(s * 13.0, 1.0)), dev);
}
"""
NEWS_PAGE = """float3 bc_news(float2 px, float sub, float subo, float age, float dev)
{
    float row = floor(px.y / 10.0);
    float cl = floor(px.x / 6.0);
    float isnew = step(px.y, age * 500.0);
    float3 t = lerp(bc_tx(1.0 + subo, px), bc_tx(1.0 + sub, px), isnew);
    float k = (row - 9.0) * 26.0 + cl;
    float typed = 1.0 - step(8.5, row) * step(row, 21.5) * step(cl, 25.5) * step((age - 0.35) * 110.0, k) * isnew;
    t *= typed;
    float3 pic = bc_npic(bc_bk(px), float2(54.0, 27.0), float2(26.0, 36.0), float2(1.2, 1.0), lerp(subo, sub, isnew), lerp(1.2, dev, isnew));
    t = max(t, pic);
    float nf = step(q30, 3.5) * step(8.5, row) * step(row, 12.5);
    t = lerp(t, bc_tx(22.0, float2(px.x, px.y - 90.0)), nf);
    return bc_hd(t, px, 101.0, 3.0, 0.0);
}
"""


@preset("87 Errortext P101 News", nmodes=4, every=12, init=SPI, frame=subpages(6)[1])
def p87():
    warp = H_T2 + H_TRACE + H_TRACE2 + CRT + NEWSPIC + NEWS_PAGE + """shader_body
{
""" + C0 + MODEW(4) + """    float sub = q31 - 4.0 * floor(q31 / 4.0);
    float subo = q31 + 3.0 - 4.0 * floor((q31 + 3.0) / 4.0);
    float age = q32;
    float dev = (age - 1.6) * 1.4;
    float2 p0 = bc_scr(c, 1.0, 0.03);
    float3 s0 = bc_crt(bc_news(p0, sub, subo, age, dev), p0);

    float hfp = floor(q10 / 4.0) - 2.0 * floor(q10 / 8.0);
    float2 p1 = float2((c.x / 0.97 + 0.5) * 240.0, hfp * 125.0 + (c.y / 0.54 + 0.5) * 125.0);
    float3 s1 = bc_crt(bc_news(p1, sub, subo, age + 1.0, dev + 1.0), float2(p1.x, (p1.y - hfp * 125.0) * 2.0));

    float2 g2 = float2(c.x + 0.5, c.y / 0.5625 + 0.5) * 2.0;
    float2 id2 = floor(g2);
    float k2 = id2.x + id2.y * 2.0;
    float on2 = step(abs(k2 - sub), 0.5);
    float2 p2 = ((frac(g2) - float2(0.5, 0.5)) / lerp(0.88, 0.95, on2) + float2(0.5, 0.5)) * float2(240.0, 250.0);
    float3 s2 = lerp(bc_news(p2, k2, k2, 9.0, 9.0), bc_news(p2, sub, subo, age, dev), on2) * lerp(0.42, 1.0, on2);
    float2 fe = abs(p2 / float2(240.0, 250.0) - float2(0.5, 0.5));
    s2 = lerp(s2, float3(0.0, 1.0, 1.0) * (0.7 + 0.3 * q9), on2 * step(0.5, max(fe.x, fe.y)) * step(max(fe.x, fe.y), 0.525));
    s2 = bc_crt(s2, p2);

    float2 p3 = bc_scr(c, 1.0, 0.03);
    float2 b3 = bc_bk(p3);
    float3 big = bc_npic(b3, float2(-10.0, 0.0), float2(100.0, 75.0), float2(2.2, 1.0), sub, 9.0) * 0.40;
    float3 fg = bc_news(p3, sub, subo, age, dev);
    float3 s3 = bc_crt(lerp(big, fg, bc_lit(fg)), p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.2, 0.035)


# ================================================================= 95 Errortext P160 Weather
# The weather pages. Scenes: the map (P160) with the weather on it live: a rain band crossing the country with the bass,
# sun over Kilkenny with its rays turning, lightning on the snare, the BPM figures for the towns; the map huge, the sea
# all round it with the isobars of a low turning in from the Atlantic; P161, the towns typing in with their BPM and
# wind bars that are the music's three bands; and P162, the outlook, five days of mosaic weather symbols (sun, cloud,
# rain, thunder, and a cup of tea) and the line underneath cycling through the approved weather slogans.
# The coastline is the land in a NASA MODIS picture of Ireland (public domain), cut to blocks.
# kick: the sun swells. snare: lightning. hats: spits of rain. drop: STATUS RED, the land goes red for two flashes.
WEATHER = """float3 bc_rain(float2 bk, float3 t, float dropk)
{
    float land = step(0.5, t.y) * step(t.x, 0.5) * step(t.z, 0.5);
    float n = tex2D(sampler_noise_lq, bk * float2(0.011, 0.016) + float2(-q4 * 0.02, q11 * 0.002)).x;
    float rn = step(0.58 - 0.05 * q22, n);
    float sp = step(0.93 - 0.08 * q21, bc_hash(bk + float2(q28, 7.0))) * step(0.5, n);
    float3 col = lerp(t, float3(0.0, 1.0, 1.0), saturate(rn + sp) * land);
    return lerp(col, float3(1.0, 0.0, 0.0), land * dropk);
}
float bc_bolt(float2 bk, float x0, float y0, float y1)
{
    float x = x0 + floor(sin(bk.y * 1.3 + q20 * 2.1) * 1.6);
    return step(abs(bk.x - x), 0.5) * step(y0, bk.y) * step(bk.y, y1) * step(0.25, q19);
}
float3 bc_sun(float2 u, float r)
{
    float d = length(u);
    float a = atan2(u.y, u.x) * 0.1591549;
    float rays = step(r + 1.5, d) * step(d, r + 3.5 + 1.5 * q1) * step(0.5, frac(a * 8.0 + q4 * 0.05));
    return float3(1.0, 1.0, 0.0) * saturate(step(d, r + q1) + rays);
}
float bc_cloud(float2 u)
{
    float c1 = step(length((u - float2(5.0, 12.0)) * float2(0.8, 1.0)), 3.6);
    float c2 = step(length((u - float2(9.0, 9.5)) * float2(0.8, 1.0)), 4.6);
    float c3 = step(length((u - float2(12.5, 12.0)) * float2(0.8, 1.0)), 3.2);
    float bar = step(3.0, u.x) * step(u.x, 14.0) * step(11.0, u.y) * step(u.y, 15.0);
    return saturate(c1 + c2 + c3 + bar);
}
float3 bc_wicon(float2 u, float kind)
{
    float3 sun = bc_sun((u - float2(8.0, 10.5)) * float2(0.8, 1.0), 3.5);
    float cl = bc_cloud(u);
    float cu = bc_cloud(u + float2(0.0, 3.0));
    float drops = step(13.0, u.y) * step(0.5, frac(u.x * 0.5)) * step(0.72, bc_hash(float2(u.x, floor(u.y - q11 * 9.0)))) * step(2.0, u.x) * step(u.x, 15.0);
    float bolt = step(abs(u.x - 8.0 - floor((frac(u.y * 0.25) - 0.5) * 4.0)), 0.5) * step(13.0, u.y) * step(u.y, 20.0);
    float cup = step(4.0, u.x) * step(u.x, 11.0) * step(11.0, u.y) * step(u.y, 18.0);
    float hdl = step(abs(length((u - float2(12.5, 14.5)) * float2(1.0, 0.9)) - 2.0), 0.7) * step(11.5, u.x);
    float tea = step(4.5, u.x) * step(u.x, 10.5) * step(11.0, u.y) * step(u.y, 12.0);
    float stm = step(abs(u.x - 6.0 - floor(sin(u.y * 0.9 - q11 * 4.0) * 1.3)), 0.5) + step(abs(u.x - 9.0 - floor(sin(u.y * 0.9 - q11 * 4.0 + 2.0) * 1.3)), 0.5);
    stm *= step(2.0, u.y) * step(u.y, 9.5) * step(0.25, bc_hash(float2(u.y, floor(q11 * 5.0))));
    float3 c0 = sun;
    float3 c1 = float3(1.0, 1.0, 1.0) * cl;
    float3 c2 = lerp(float3(1.0, 1.0, 1.0) * cu, float3(0.0, 1.0, 1.0), drops * (1.0 - cu));
    float3 c3 = lerp(float3(1.0, 1.0, 1.0) * cu, float3(1.0, 1.0, 0.0) * (0.5 + 0.5 * step(0.25, q19)), bolt * (1.0 - cu));
    float3 c4 = lerp(float3(1.0, 1.0, 1.0) * saturate(cup + hdl + stm * 0.8), float3(1.0, 1.0, 0.0), tea);
    float3 r = lerp(c0, c1, step(0.5, kind));
    r = lerp(r, c2, step(1.5, kind));
    r = lerp(r, c3, step(2.5, kind));
    return lerp(r, c4, step(3.5, kind));
}
"""


@preset("95 Errortext P160 Weather", nmodes=4, every=12, init=SPI, frame=subpages(8)[1])
def p95():
    warp = H_T2 + CRT + WEATHER + """shader_body
{
""" + C0 + MODEW(4) + """    float dropk = step(q30, 1.5) * step(0.5, q24);
    float2 p0 = bc_scr(c, 0.6, 0.04);
    float2 b0 = bc_bk(p0);
    float3 t0 = bc_tx(5.0, p0);
    float onmap = step(p0.x, 88.0) * step(36.0, p0.y) * step(p0.y, 210.0);
    float3 w0 = bc_rain(b0, bc_tx(5.0, bc_bkc(b0)), dropk);
    w0 = lerp(w0, float3(1.0, 1.0, 0.0), bc_bolt(b0, 4.0 + floor(q27 * 18.0), 16.0, 44.0) * step(0.5, w0.y));
    float3 sn0 = bc_sun((b0 - float2(18.5, 46.5)) * float2(1.3, 1.0), 2.2);
    w0 = lerp(w0, sn0, bc_lit(sn0));
    w0 = lerp(w0, float3(1.0, 0.0, 1.0), step(length(b0 - float2(18.5, 46.5)), 0.8) * (0.4 + 0.6 * q9));
    float3 s0 = lerp(t0, w0, onmap);
    float r0 = floor(p0.y / 10.0);
    float k0 = floor(p0.x / 6.0);
    float2 f0 = float2(frac(p0.x / 6.0), frac(p0.y / 10.0));
    float bpm = 150.0 + floor(bc_hash(float2(r0, floor(q10 / 3.0))) * 55.0) + floor(q22 * 15.0);
    s0 += float3(1.0, 1.0, 0.0) * bc_num(bpm, k0, 31.0, 33.0, 0.0, f0) * step(8.5, r0) * step(r0, 13.5);
    s0 = bc_crt(bc_hd(s0, p0, 160.0, 3.0, 0.0), p0);

    float2 p1 = float2(66.0 + c.x / 0.003125, (c.y / 0.5625 + 0.5) * 250.0);
    float2 b1 = bc_bk(p1);
    float2 bc1 = bc_bkc(b1);
    float3 t1 = bc_tx(24.0, bc1) * step(0.0, bc1.x) * step(bc1.x, 132.0);
    float land1 = bc_lit(t1);
    float3 w1 = bc_rain(b1, t1, dropk);
    w1 = lerp(w1, float3(1.0, 1.0, 0.0), bc_bolt(b1, 8.0 + floor(q27 * 28.0), 10.0, 60.0) * land1);
    float2 L = float2(-30.0 + frac(q11 * 0.006) * 150.0, 22.0 + 12.0 * sin(q11 * 0.07));
    float pr = 1.0 / (1.0 + length((b1 - L) * float2(0.8, 1.0)) / 22.0) - 0.6 / (1.0 + length((b1 - float2(110.0, 60.0)) * float2(0.8, 1.0)) / 30.0);
    float iso = step(0.44, abs(frac(pr * 7.0 - q4 * 0.02) - 0.5));
    float wave = step(0.93, sin(b1.x * 0.5 + b1.y * 0.3 - q4 * 2.0));
    float3 sea = lerp(lerp(float3(0.0, 0.0, 1.0) * 0.85, float3(0.0, 1.0, 1.0), wave * 0.6), float3(1.0, 1.0, 1.0), iso * 0.8);
    float3 s1 = lerp(sea, w1, land1);
    float3 sn1 = bc_sun((b1 - float2(28.0, 52.0)) * float2(1.25, 1.0), 2.8);
    s1 = lerp(s1, sn1, bc_lit(sn1) * land1);
    float2 lp = (p1 - bc_bkc(floor(L))) / float2(12.0, 20.0) + float2(0.5, 0.5);
    s1 = lerp(s1, float3(1.0, 0.0, 0.0), bc_gl(51.0, lp));
    float ry1 = p1.y - 10.0 * floor(p1.y / 10.0);
    float fy1 = lerp(lerp(ry1 / 3.0, (ry1 - 3.0) / 4.0, step(3.0, ry1)), (ry1 - 7.0) / 3.0, step(7.0, ry1));
    float fx1 = frac(p1.x / 3.0);
    s1 *= step(0.08, fx1) * step(fx1, 0.92) * step(0.08, fy1) * step(fy1, 0.92);

    float2 p2 = bc_scr(c, 0.6, 0.04);
    float r2 = floor(p2.y / 10.0);
    float k2 = floor(p2.x / 6.0);
    float2 f2 = float2(frac(p2.x / 6.0), frac(p2.y / 10.0));
    float shown = step(r2, 5.5 + q32 * 3.0 + q13 * 0.5) + step(r2, 3.5) + step(20.5, r2);
    float3 s2 = bc_tx(6.0, p2) * saturate(shown);
    float town = step(5.5, r2) * step(r2, 19.5) * saturate(shown);
    float hl = step(abs(r2 - 6.0 - (q20 - 14.0 * floor(q20 / 14.0))), 0.5) * town;
    s2 = lerp(s2, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), bc_lit(s2)), hl);
    float bpm2 = 140.0 + floor(bc_hash(float2(r2, floor(q10 / 2.0))) * 70.0);
    s2 += float3(0.0, 1.0, 0.0) * bc_num(bpm2, k2, 29.0, 31.0, 0.0, f2) * town;
    float2 b2 = bc_bk(p2);
    float hb = bc_hash(float2(r2, 3.0));
    float lv2 = lerp(lerp(q3, q26, step(0.33, hb)), q6, step(0.66, hb));
    float bl = floor(saturate(lv2 * 0.32) * 14.0 * (0.5 + 0.7 * bc_hash(float2(r2, floor(q11 * 6.0)))) + 3.0 * q1);
    float bx = b2.x - 66.0;
    float bar = step(0.0, bx) * step(bx, bl) * town * step(abs(b2.y - 3.0 * r2 - 1.0), 0.5);
    s2 = lerp(s2, lerp(lerp(float3(0.0, 1.0, 0.0), float3(1.0, 1.0, 0.0), step(5.5, bx)), float3(1.0, 0.0, 0.0), step(9.5, bx)), bar);
    s2 = bc_crt(bc_hd(s2, p2, 161.0, 3.0, 0.0), p2);

    float2 p3 = bc_scr(c, 0.6, 0.04);
    float r3 = floor(p3.y / 10.0);
    float k3 = floor(p3.x / 6.0);
    float2 f3 = float2(frac(p3.x / 6.0), frac(p3.y / 10.0));
    float3 s3 = bc_tx(7.0, p3);
    float2 b3 = bc_bk(p3);
    float dd = floor(b3.x / 16.0);
    float2 u3 = float2(b3.x - dd * 16.0, b3.y - 15.0);
    float kind = floor(bc_hash(float2(dd, q31 + q12 * 9.0)) * 4.999);
    float3 ic3 = bc_wicon(u3, kind) * step(0.0, u3.y) * step(u3.y, 20.0);
    s3 = max(s3, ic3);
    float bpm3 = 120.0 + floor(bc_hash(float2(dd, q31 + 4.0)) * 80.0) + floor(q22 * 10.0);
    s3 += float3(1.0, 1.0, 0.0) * bc_num(bpm3, k3 - dd * 8.0, 1.0, 3.0, 0.0, f3) * step(abs(r3 - 13.0), 0.5);
    float wl = floor(q10 / 4.0) - 4.0 * floor(q10 / 16.0);
    float wrow = step(14.5, r3) * step(r3, 16.5);
    float3 wt = bc_tx(22.0, float2(p3.x, (16.0 + wl * 2.0) * 10.0 + p3.y - 150.0)) * step(k3, q17 * 40.0);
    s3 = lerp(s3, wt, wrow);
    s3 = bc_crt(bc_hd(s3, p3, 162.0, 3.0, 0.0), p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 96 Errortext P200 Sport
# The sport pages. Scenes: P200, the latest scores typing in like the old vidiprinter, a block cursor running along;
# P202, racing from Gowran Park: the six runners (named after the approved slogans) galloping across the bottom of the
# page, each a teletext mosaic of the black horse traced for Puca Morph, in its silks colour, kicks giving one or other
# of them a burst, then the result; P201, the league table, the rows coming in, the leaders lit, each team's form in
# blocks; and the big scoreboard, CALLAN v THOMASTOWN in giant blocks: a point on every fourth snare, a goal on a drop.
# drop: GOAL!!! across the screen for three flashes.
H_PUCA9 = atlas_fn("puca", 4, 2)
RACE = """float3 bc_race(float2 px, float age, float nk, float race)
{
    float2 bk = bc_bk(px);
    float3 col = float3(0.0, 0.0, 0.0);
    float best = -99.0;
    float win = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float v = 6.0 + 3.5 * bc_hash(float2(fi, race * 3.1 + 1.0));
        float x = 2.0 + max(age - 0.8, 0.0) * v + nk * (0.15 + 0.3 * bc_hash(float2(fi, race + 5.0)));
        win = lerp(win, fi, step(best, x));
        best = max(best, x);
        x = min(x, 77.0);
        float base = 46.0 + fi * 3.9;
        float bob = floor(frac(q11 * 3.0 + fi * 0.37) * 2.0);
        float2 rel = float2((bk.x + 0.5 - (x - 8.0)) / 8.0, (bk.y + 0.5 - (base - 9.5 - bob)) / 9.5);
        float v2 = bc_puca((rel - float2(0.5, 0.5)) * float2(0.92, 0.66) + float2(-0.03, 0.10), 6.0);
        float on = step(0.15, v2) * step(0.0, rel.x) * step(rel.x, 1.0) * step(0.0, rel.y) * step(rel.y, 1.0);
        float3 silk = bc_tc(fi);
        col = lerp(col, lerp(silk, float3(1.0, 1.0, 1.0), step(0.80, saturate((v2 - 0.25) / 0.75))), on);
        fi += 1.0;
    }
    float rail = step(abs(bk.y - 36.0), 0.5) * step(0.5, frac(bk.x * 0.25 - q11 * 2.0));
    float post = step(abs(bk.x - 77.5), 0.6) * step(36.0, bk.y) * step(bk.y, 66.0);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(rail + post) * (1.0 - step(0.1, max(col.x, max(col.y, col.z)))));
    return col;
}
float2 bc_winner(float age, float nk, float race)
{
    float best = -99.0;
    float win = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float v = 6.0 + 3.5 * bc_hash(float2(fi, race * 3.1 + 1.0));
        float x = 2.0 + max(age - 0.8, 0.0) * v + nk * (0.15 + 0.3 * bc_hash(float2(fi, race + 5.0)));
        win = lerp(win, fi, step(best, x));
        best = max(best, x);
        fi += 1.0;
    }
    return float2(win, best);
}
"""


@preset("96 Errortext P200 Sport", nmodes=4, every=12, init=SPI, frame=subpages(16)[1])
def p96():
    warp = H_T2 + H_PUCA9 + CRT + RACE + """shader_body
{
""" + C0 + MODEW(4) + """    float age = q32;
    float2 p0 = bc_scr(c, 0.6, 0.04);
    float r0 = floor(p0.y / 10.0);
    float k0 = floor(p0.x / 6.0);
    float n0 = (age - 0.3) * 32.0;
    float kk = (r0 - 6.0) * 40.0 + k0;
    float res = step(5.5, r0) * step(r0, 15.5);
    float3 s0 = bc_tx(8.0, p0) * (1.0 - res * step(n0, kk));
    float cur = res * step(abs(kk - floor(n0)), 0.5) * step(0.5, frac(q11 * 2.5));
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), cur);
    s0 = bc_crt(bc_hd(s0, p0, 200.0, 3.0, 0.0), p0);

    float2 p1 = bc_scr(c, 0.6, 0.04);
    float r1 = floor(p1.y / 10.0);
    float k1 = floor(p1.x / 6.0);
    float3 s1 = bc_tx(10.0, p1);
    float trk = step(11.5, r1) * step(r1, 21.5);
    float3 rc = bc_race(p1, age, q13, q31);
    s1 = lerp(s1, rc, trk);
    float2 wn = bc_winner(age, q13, q31);
    float done = step(77.0, wn.y);
    float3 l22 = lerp(bc_tx(23.0, float2(p1.x, 30.0 + p1.y - 220.0)) * step(age, 3.0), bc_tx(23.0, float2(p1.x, 50.0 + p1.y - 220.0)) * step(k1, 11.5), done);
    l22 = lerp(l22, bc_tx(10.0, float2(p1.x - 60.0, (6.0 + wn.x) * 10.0 + p1.y - 220.0)), done * step(11.5, k1) * step(k1, 27.5));
    s1 = lerp(s1, l22, step(abs(r1 - 22.0), 0.5));
    float rw = step(abs(r1 - 6.0 - wn.x), 0.5) * done;
    s1 = lerp(s1, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), bc_lit(s1)), rw * (0.6 + 0.4 * q9));
    s1 = bc_crt(bc_hd(s1, p1, 202.0, 3.0, 0.0), p1);

    float2 p2 = bc_scr(c, 0.6, 0.04);
    float r2 = floor(p2.y / 10.0);
    float k2 = floor(p2.x / 6.0);
    float rows2 = step(r2, 5.5 + age * 2.5 + q13 * 0.5) + step(16.5, r2) + step(r2, 4.5);
    float3 s2 = bc_tx(9.0, p2) * saturate(rows2);
    float team = step(5.5, r2) * step(r2, 15.5) * saturate(rows2);
    float lead = step(r2, 6.5) * team;
    s2 = lerp(s2, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), bc_lit(s2)), lead * (0.5 + 0.5 * step(0.5, frac(q2 * 0.5))));
    float2 b2 = bc_bk(p2);
    float fm = b2.x - 70.0;
    float gm = floor(fm / 2.0);
    float res2 = bc_hash(float2(r2 + gm * 7.0, floor(q10 / 6.0) + gm));
    float3 fcol = lerp(lerp(float3(1.0, 0.0, 0.0), float3(1.0, 1.0, 0.0), step(0.20 + 0.05 * (r2 - 6.0), res2)), float3(0.0, 1.0, 0.0), step(0.45 + 0.05 * (r2 - 6.0), res2));
    float fon = team * step(0.0, fm) * step(fm, 9.5) * step(fm - gm * 2.0, 0.5) * step(b2.y - 3.0 * r2, 1.5) * step(gm, age * 2.5 - 0.5);
    s2 = lerp(s2, fcol, fon);
    s2 = bc_crt(bc_hd(s2, p2, 201.0, 3.0, 0.0), p2);

    float hg = q24 - 6.0 * floor(q24 / 6.0);
    float hp = floor(q20 / 4.0) - 30.0 * floor(q20 / 120.0);
    float ag = floor(q10 / 30.0) - 5.0 * floor(q10 / 150.0);
    float ap = floor(q2 / 14.0) - 30.0 * floor(q2 / 420.0);
    float side = step(0.0, c.x);
    float2 gp = float2((c.x + 0.47 - side * 0.5) / 0.0175, (c.y + 0.04) / 0.026);
    float gi = floor(gp.x / 6.0);
    float g = lerp(hg, ag, side);
    float pts = lerp(hp, ap, side);
    float ch = lerp(lerp(lerp(g, 13.0, step(0.5, gi)), floor(pts / 10.0), step(1.5, gi)), pts - 10.0 * floor(pts / 10.0), step(2.5, gi));
    float big = bc_gl(ch, float2(frac(gp.x / 6.0), gp.y / 10.0)) * step(0.0, gp.x) * step(gp.x, 24.0);
    float2 gq = frac(gp);
    big *= step(0.1, gq.x) * step(gq.x, 0.9) * step(0.1, gq.y) * step(gq.y, 0.9);
    float3 s3 = lerp(float3(1.0, 1.0, 0.0), float3(0.0, 1.0, 1.0), side) * big;
    float2 np = float2(((c.x + 0.47 - side * 0.5) / 0.44) * 66.0, 100.0 + (c.y + 0.235) / 0.11 * 20.0 + side * 20.0);
    float3 nm = bc_tx(23.0, np) * step(0.0, np.x) * step(np.x, 66.0) * step(abs(c.y + 0.18), 0.055);
    s3 = max(s3, nm);
    float2 lv = float2((c.x + 0.06) / 0.12 * 24.0, 200.0 + (c.y - 0.18) / 0.05 * 20.0);
    s3 = max(s3, bc_tx(23.0, lv) * step(0.0, lv.x) * step(lv.x, 24.0) * step(abs(c.y - 0.205), 0.025) * step(0.5, frac(q11)));
    float2 gl = float2((c.x + 0.45) / 0.9 * 42.0, 140.0 + (c.y + 0.10) / 0.24 * 20.0);
    float3 goal = bc_tx(23.0, gl) * step(0.0, gl.x) * step(gl.x, 42.0) * step(abs(c.y - 0.02), 0.12);
    float gk = step(q30, 2.5) * step(0.5, q24);
    s3 = lerp(s3, bc_tc(floor(gl.y * 0.5) + floor(q11 * 8.0)) * bc_lit(goal), gk);
    s3 *= 0.85 + 0.15 * step(0.3, frac((c.y + 0.28) * 270.0));

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 97 Errortext P300 TV
# What's on. Scenes: KILKENNY ONE (P300), the NOW bar working down the evening; KILKENNY TWO and the radio (P301), each
# station's meter one of the music's bands and the dial moving on; TOP OF THE POTS (P302), the chart re-done every six
# flashes (last week's places, up and down) with each entry's own level bars; and channel hopping, the set rolling
# (the vertical hold going) as it changes channel, the channel number in green in the corner.
# drop: the advert line on P301 flashes and the chart's number one changes colour.
@preset("97 Errortext P300 TV", nmodes=4, every=12, init=SPI, frame=subpages(6)[1])
def p97():
    warp = H_T2 + CRT + """shader_body
{
""" + C0 + MODEW(4) + """    float2 p0 = bc_scr(c, 0.6, 0.04);
    float r0 = floor(p0.y / 10.0);
    float3 s0 = bc_tx(11.0, p0);
    float now = 4.0 + floor(q11 / 5.0) - 12.0 * floor(q11 / 60.0);
    float lit0 = bc_lit(s0);
    s0 = lerp(s0, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), lit0), step(abs(r0 - now), 0.5));
    s0 = lerp(s0, float3(0.0, 1.0, 0.0) * lit0, step(abs(r0 - now - 1.0), 0.5));
    s0 = bc_crt(bc_hd(s0, p0, 300.0, 3.0, 0.0), p0);

    float2 p1 = bc_scr(c, 0.6, 0.04);
    float r1 = floor(p1.y / 10.0);
    float3 s1 = bc_tx(12.0, p1);
    float2 b1 = bc_bk(p1);
    float rs = r1 - 15.0;
    float lv1 = lerp(lerp(lerp(q3, q26, step(0.5, rs)), q6, step(1.5, rs)), q1 * 2.0 + q21, step(2.5, rs));
    float bl = floor(saturate(lv1 * 0.45) * 14.0);
    float bx = b1.x - 66.0;
    float radio = step(14.5, r1) * step(r1, 18.5);
    s1 = lerp(s1, lerp(lerp(float3(0.0, 1.0, 0.0), float3(1.0, 1.0, 0.0), step(6.5, bx)), float3(1.0, 0.0, 0.0), step(10.5, bx)), radio * step(0.0, bx) * step(bx, bl) * step(abs(b1.y - 3.0 * r1 - 1.0), 0.5));
    float tun = 15.0 + floor(q10 / 2.0) - 4.0 * floor(q10 / 8.0);
    s1 = lerp(s1, lerp(float3(1.0, 0.0, 1.0), float3(1.0, 1.0, 1.0), bc_lit(s1)), step(abs(r1 - tun), 0.5) * step(p1.x, 66.0));
    float adv = step(abs(r1 - 21.0), 0.5) * step(q30, 3.5) * step(0.5, q24);
    s1 = lerp(s1, lerp(float3(1.0, 1.0, 0.0), float3(0.0, 0.0, 1.0), bc_lit(s1)), adv * step(0.5, frac(q11 * 2.0)));
    s1 = bc_crt(bc_hd(s1, p1, 301.0, 3.0, 0.0), p1);

    float2 p2 = bc_scr(c, 0.6, 0.04);
    float r2 = floor(p2.y / 10.0);
    float k2 = floor(p2.x / 6.0);
    float2 f2 = float2(frac(p2.x / 6.0), frac(p2.y / 10.0));
    float isnew = step(p2.y, q32 * 500.0);
    float3 s2 = bc_tx(13.0, p2);
    float ent = step(5.5, r2) * step(r2, 15.5);
    float tw = r2 - 5.0;
    float hh = bc_hash(float2(tw, q31 + q12 * 3.0));
    float lw = clamp(tw + floor((hh - 0.5) * 7.0), 1.0, 12.0);
    float nw = step(0.86, hh);
    float lwd = bc_num(lw, k2, 4.0, 5.0, 0.0, f2) * (1.0 - nw) + nw * (bc_gl(53.0, f2) * step(abs(k2 - 3.0), 0.5) + bc_gl(44.0, f2) * step(abs(k2 - 4.0), 0.5) + bc_gl(62.0, f2) * step(abs(k2 - 5.0), 0.5));
    float arw = step(abs(k2 - 7.0), 0.5) * (1.0 - nw);
    float up = step(tw + 0.5, lw);
    float dn = step(lw, tw - 0.5);
    float3 ac = lerp(lerp(float3(1.0, 1.0, 1.0), float3(0.0, 1.0, 0.0), up), float3(1.0, 0.0, 0.0), dn);
    float ag = bc_gl(lerp(13.0, 15.0, up), f2);
    s2 += (float3(1.0, 1.0, 1.0) * lwd + ac * ag * arw) * ent * isnew;
    float2 b2 = bc_bk(p2);
    float he = bc_hash(float2(tw, 9.0));
    float lv2 = lerp(lerp(q3, q26, step(0.33, he)), q6, step(0.66, he));
    float bl2 = floor(saturate(lv2 * 0.42) * 17.0 * (0.5 + 0.7 * bc_hash(float2(tw, floor(q11 * 8.0)))) + 4.0 * q1);
    float bx2 = b2.x - 62.0;
    s2 = lerp(s2, bc_tc(tw + floor(bx2 / 6.0)), ent * step(0.0, bx2) * step(bx2, bl2) * isnew);
    s2 = lerp(s2, bc_tc(floor(q2 * 0.5) + q24) * bc_lit(s2), step(abs(r2 - 6.0), 0.5) * step(k2, 29.5));
    s2 *= lerp(0.0, 1.0, saturate(isnew + step(p2.y, 30.0)));
    s2 = bc_crt(bc_hd(s2, p2, 302.0, 3.0, 0.0), p2);

    float ch = q31 - 4.0 * floor(q31 / 4.0);
    float pg3 = lerp(lerp(lerp(11.0, 12.0, step(0.5, ch)), 13.0, step(1.5, ch)), 0.0, step(2.5, ch));
    float2 p3 = bc_scr(c, 0.3, 0.07);
    float roll = (1.0 - smoothstep(0.0, 0.8, q32)) * 520.0;
    float py = p3.y + roll;
    py = py - 270.0 * floor(py / 270.0);
    float2 q3p = float2(p3.x, py);
    float3 s3 = bc_tx(pg3, q3p) * step(py, 250.0);
    s3 = bc_hd(s3, q3p, lerp(lerp(lerp(300.0, 301.0, step(0.5, ch)), 302.0, step(1.5, ch)), 100.0, step(2.5, ch)), 3.0, 0.0);
    float2 op = float2((c.x - 0.36) / 0.012, (c.y + 0.25) / 0.012);
    float osd = bc_gl(ch + 1.0, op / float2(6.0, 10.0)) * step(q32, 2.5);
    s3 = lerp(s3, float3(0.0, 1.0, 0.0), osd);
    s3 = bc_crt(s3, p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 98 Errortext P180 Travel
# Travel. Scenes: ROADWATCH (P180), a map of County Kilkenny: the roads between the towns lit, traffic moving along
# them with the bass, one road jammed and flashing red (it moves on every third snare), Kilkenny pulsing; DEPARTURES
# (P181), each status flicking over like a split-flap board in turn, and a train running along the bottom; LOST
# PROPERTY (P182), the items handed in one per kick, and once the sheep is listed, the sheep (traced from a
# photograph) walking off across the bottom of the page; and SAIL N RAIL, the boat crossing a sea that moves with the
# bass towards a striped lighthouse (traced) sweeping its beam.
TOWNS = [(80.4, 63.3), (61.2, 66.0), (22.2, 86.7), (50.4, 84.0), (73.8, 108.0), (85.2, 125.3), (102.0, 113.3),
         (51.6, 140.7), (91.2, 143.3), (121.2, 140.7), (103.8, 155.3), (61.2, 196.7), (73.8, 214.7)]
# Castlecomer, Ballyragget, Urlingford, Freshford, Kilkenny, Bennettsbridge, Gowran, Callan, Thomastown, Graiguenamanagh,
# Inistioge, Piltown, Mooncoin
ROADS = [(4, 0), (4, 1), (4, 3), (3, 2), (4, 7), (4, 5), (5, 8), (8, 10), (4, 6), (6, 9), (6, 8), (8, 12), (12, 11), (7, 11)]


def roads_code():
    lines = ["float3 bc_seg(float2 c0, float2 a, float2 b, float i, float jr, float dir)", "{",
             "    float2 ab = b - a;", "    float2 ap = c0 - a;",
             "    float h = saturate(dot(ap, ab) / dot(ab, ab));",
             "    float on = step(length(ap - ab * h), 2.4);",
             "    return float3(on, on * step(frac(h * length(ab) / 16.0 - q4 * 0.35 * dir + i * 0.37), 0.22), on * step(abs(jr - i), 0.5));",
             "}",
             "float3 bc_roads(float2 bk, float3 t)", "{",
             "    float2 c0 = bc_bkc(bk);",
             "    float land = step(0.5, t.y) * step(t.x, 0.5) * step(t.z, 0.5);",
             "    float jr = floor(q20 / 3.0) - %d.0 * floor(q20 / %d.0);" % (len(ROADS), 3 * len(ROADS)),
             "    float3 r = float3(0.0, 0.0, 0.0);"]
    for i, (a, b) in enumerate(ROADS):
        lines.append("    r = max(r, bc_seg(c0, float2(%.1f, %.1f), float2(%.1f, %.1f), %d.0, jr, %s));"
                     % (TOWNS[a] + TOWNS[b] + (i, "1.0" if i % 2 else "-1.0")))
    lines += ["    float3 col = lerp(t, float3(1.0, 1.0, 0.0), r.x * land);",
              "    col = lerp(col, float3(1.0, 1.0, 1.0), r.y * land);",
              "    col = lerp(col, float3(1.0, 0.0, 0.0), r.z * land * (0.4 + 0.6 * step(0.5, frac(q11 * 3.0))));",
              "    float d = 99.0;"]
    for x, y in TOWNS:
        lines.append("    d = min(d, length(c0 - float2(%.1f, %.1f)));" % (x, y))
    lines += ["    col = lerp(col, float3(1.0, 1.0, 1.0), step(d, 3.2));",
              "    col = lerp(col, float3(1.0, 0.0, 1.0), step(length(c0 - float2(73.8, 108.0)), 3.0 + 3.0 * q1));",
              "    return col;", "}", ""]
    return "\n".join(lines)


SEA = """float3 bc_sea(float2 bk, float age)
{
    float lvl = 55.0 + 1.6 * sin(bk.x * 0.22 - q4 * 2.2) + 1.0 * sin(bk.x * 0.51 + q11 * 1.3) - 1.5 * q3 * 0.4;
    float sea = step(lvl, bk.y);
    float crest = step(abs(bk.y - floor(lvl)), 0.5);
    float3 col = lerp(float3(0.0, 0.0, 1.0), float3(0.0, 1.0, 1.0), crest + step(0.96, bc_hash(float2(bk.x, floor(bk.y + q11 * 2.0)))) * 0.6) * sea;
    float fx = 8.0 + frac(q11 / 36.0) * 62.0;
    float by = floor(lvl);
    float hull = step(fx - 16.0 + (by - bk.y), bk.x) * step(bk.x, fx) * step(by - 4.0, bk.y) * step(bk.y, by);
    float cabin = step(fx - 13.0, bk.x) * step(bk.x, fx - 3.0) * step(by - 8.0, bk.y) * step(bk.y, by - 4.0);
    float win = cabin * step(0.5, frac(bk.x * 0.5)) * step(abs(bk.y - by + 6.0), 0.5);
    float fun = step(fx - 9.0, bk.x) * step(bk.x, fx - 7.0) * step(by - 12.0, bk.y) * step(bk.y, by - 8.0);
    float smk = step(0.55, bc_hash(float2(floor(bk.x - fx + q11 * 3.0), floor(bk.y * 0.5)))) * step(by - 20.0, bk.y) * step(bk.y, by - 13.0) * step(abs(bk.x - fx + 8.0 + (by - 13.0 - bk.y) * 0.6), 1.6);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(hull + cabin + smk * 0.8));
    col = lerp(col, float3(1.0, 0.0, 0.0), hull * step(bk.y, by - 2.5) * step(by - 3.5, bk.y));
    col = lerp(col, float3(0.0, 0.0, 1.0), win);
    col = lerp(col, float3(1.0, 1.0, 0.0), fun);
    float lv = bc_trace2(float2((bk.x + 0.5 - 74.0) * 0.108, (bk.y + 0.5 - 48.5) / 13.0 * 0.92), 2.0);
    float lt = saturate((lv - 0.25) / 0.75);
    col = lerp(col, lerp(float3(1.0, 0.0, 0.0), float3(1.0, 1.0, 1.0), step(0.55, lt)), step(0.15, lv));
    float2 lb = bk - float2(74.0, 43.0);
    float ba = atan2(lb.y, lb.x * 1.25) * 0.1591549;
    float beam = step(frac(ba - q11 * 0.18), 0.03) * step(length(lb), 60.0) * step(bk.y, lvl - 1.0) * (1.0 - step(0.15, lv));
    return lerp(col, float3(1.0, 1.0, 0.0), beam * 0.8);
}
"""


@preset("98 Errortext P180 Travel", nmodes=4, every=12, init=SPI, frame=subpages(12, ["trn=trn+(5+14*flash)*dt; q18=trn;"])[1])
def p98():
    warp = H_T2 + H_TRACE2 + CRT + roads_code() + SEA + """shader_body
{
""" + C0 + MODEW(4) + """    float2 p0 = bc_scr(c, 0.6, 0.04);
    float2 b0 = bc_bk(p0);
    float3 t0 = bc_tx(14.0, p0);
    float3 mp = bc_roads(b0, bc_tx(14.0, bc_bkc(b0)));
    float isart = step(0.5, t0.y) * step(t0.x, 0.5) * step(t0.z, 0.5);
    float3 s0 = lerp(t0, mp, isart * step(p0.x, 140.0) * step(26.0, p0.y));
    s0 = bc_crt(bc_hd(s0, p0, 180.0, 3.0, 0.0), p0);

    float2 p1 = bc_scr(c, 0.6, 0.04);
    float r1 = floor(p1.y / 10.0);
    float k1 = floor(p1.x / 6.0);
    float2 f1 = float2(frac(p1.x / 6.0), frac(p1.y / 10.0));
    float3 s1 = bc_tx(15.0, p1);
    float fr = 5.0 + q10 - 4.0 * floor(q10 / 4.0);
    float flap = step(abs(r1 - fr), 0.5) * step(30.5, k1) * step(q17, 0.4);
    float rg = bc_gl(40.0 + floor(bc_hash(float2(k1, floor(q11 * 25.0))) * 26.0), f1);
    s1 = lerp(s1, float3(1.0, 1.0, 0.0) * rg, flap);
    float2 b1 = bc_bk(p1);
    float tx = b1.x - (frac(q18 / 170.0) * 170.0 - 50.0);
    float ty = b1.y - 66.0;
    float tr = step(0.0, tx) * step(tx, 46.0) * step(0.0, ty) * step(ty, 2.0);
    float cx = tx - 12.0 * floor(tx / 12.0);
    float eng = step(35.5, tx);
    float gapc = step(10.5, cx) * (1.0 - eng);
    float wnd = step(abs(ty - 1.0), 0.5) * step(0.25, frac(tx * 0.5)) * (1.0 - eng) * step(0.5, cx) * step(cx, 9.5);
    float3 trc = lerp(lerp(float3(0.0, 1.0, 1.0), float3(1.0, 1.0, 1.0), wnd), float3(1.0, 1.0, 0.0), eng);
    s1 = lerp(s1, trc, tr * (1.0 - gapc));
    s1 = bc_crt(bc_hd(s1, p1, 181.0, 3.0, 0.0), p1);

    float2 p2 = bc_scr(c, 0.6, 0.04);
    float r2 = floor(p2.y / 10.0);
    float3 s2 = bc_tx(16.0, p2);
    float item = step(5.5, r2) * step(r2, 13.5);
    s2 *= 1.0 - item * step(q13, r2 - 6.0);
    float newest = item * step(abs(r2 - 6.0 - min(q13 - 1.0, 7.0)), 0.5);
    s2 = lerp(s2, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), bc_lit(s2)), newest * (0.6 + 0.4 * q9));
    float2 b2 = bc_bk(p2);
    float sx = 96.0 - max(q32 - 4.0, 0.0) * 6.0 - 0.6 * floor(q2 - 4.0 * floor(q2 / 4.0));
    float2 srel = float2((sx - b2.x - 0.5) / 22.0, (b2.y + 0.5 - 51.0) / 18.0);
    float sv = bc_trace2((srel - float2(0.5, 0.5)) * float2(1.0, 0.58) + float2(-0.03, -0.18), 0.0);
    float sin2 = step(0.0, srel.x) * step(srel.x, 1.0) * step(0.0, srel.y) * step(srel.y, 1.0) * step(7.5, q13);
    float st = saturate((sv - 0.25) / 0.75);
    s2 = lerp(s2, lerp(float3(1.0, 1.0, 0.0), float3(1.0, 1.0, 1.0), step(0.45, st)), step(0.15, sv) * sin2);
    s2 = bc_crt(bc_hd(s2, p2, 182.0, 3.0, 0.0), p2);

    float2 p3 = bc_scr(c, 0.6, 0.04);
    float r3 = floor(p3.y / 10.0);
    float3 s3 = bc_tx(15.0, p3) * step(r3, 12.5);
    float2 b3 = bc_bk(p3);
    s3 = lerp(s3, bc_sea(b3, q32), step(12.5, r3) * step(r3, 23.5));
    s3 = lerp(s3, bc_tx(15.0, p3), step(23.5, r3));
    float sr = step(abs(r3 - 10.0), 0.5);
    s3 = lerp(s3, bc_tc(floor(p3.x / 6.0) * 0.5 + floor(q11 * 4.0)) * bc_lit(s3), sr);
    s3 = bc_crt(bc_hd(s3, p3, 181.0, 3.0, 0.0), p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 99 Errortext P190 Horoscopes
# The stars. Scenes: the three pages of four signs turning over, the sign in focus lit and its lucky BPM rolling like a
# fruit machine before it settles; the wheel of fortune, all twelve signs in a grid with the light running round them
# (faster in a roll, flying on a drop) and the reading for wherever it is underneath in double height; one sign, its
# name in giant blocks in rainbow rows, its reading under it; and the column, all twelve readings stepping up a row
# on every kick past a lit band.
HORO = """float3 bc_hsrc(float k, float2 px)
{
    return bc_tx(17.0 + floor(k / 4.0 + 0.001), float2(px.x, (4.0 + 5.0 * (k - 4.0 * floor(k / 4.0 + 0.001))) * 10.0 + px.y));
}
"""


@preset("99 Errortext P190 Horoscopes", nmodes=4, every=12, init=SPI,
        frame=subpages(8, ["rl=rl+(0.7+5*rush+10*drop)*dt; q18=rl;"])[1])
def p99():
    warp = H_T2 + CRT + HORO + """shader_body
{
""" + C0 + MODEW(4) + """    float sub = q31 - 3.0 * floor(q31 / 3.0);
    float subo = q31 + 2.0 - 3.0 * floor((q31 + 2.0) / 3.0);
    float2 p0 = bc_scr(c, 0.6, 0.04);
    float r0 = floor(p0.y / 10.0);
    float k0 = floor(p0.x / 6.0);
    float2 f0 = float2(frac(p0.x / 6.0), frac(p0.y / 10.0));
    float3 s0 = lerp(bc_tx(17.0 + subo, p0), bc_tx(17.0 + sub, p0), step(p0.y, q32 * 500.0));
    float hs = q10 - 4.0 * floor(q10 / 4.0);
    float hr = r0 - 4.0 - 5.0 * hs;
    float band = step(-0.5, hr) * step(hr, 3.5);
    s0 = lerp(s0, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 0.0), bc_lit(s0)), band * 0.85);
    float si = floor((r0 - 4.0) / 5.0);
    float lb = 120.0 + floor(bc_hash(float2(si + sub * 4.0, q31 + q12 * 5.0)) * 90.0);
    lb = lerp(lb, 100.0 + floor(bc_hash(float2(k0, floor(q11 * 20.0))) * 899.0), step(q17, 0.6) * step(abs(si - hs), 0.5));
    float lrow = step(abs(r0 - 7.0 - 5.0 * si), 0.5) * step(-0.5, si) * step(si, 3.5);
    s0 += float3(0.0, 1.0, 0.0) * bc_num(lb, k0, 36.0, 38.0, 0.0, f0) * lrow;
    s0 = bc_crt(bc_hd(s0, p0, 190.0, 3.0, 0.0), p0);

    float2 p1 = bc_scr(c, 0.6, 0.04);
    float r1 = floor(p1.y / 10.0);
    float k1 = floor(p1.x / 6.0);
    float3 s1 = bc_tx(17.0, p1) * step(r1, 2.5);
    float tx = floor(k1 / 13.0);
    float ty = floor((r1 - 4.0) / 2.0);
    float tk = ty * 3.0 + tx;
    float grid = step(3.5, r1) * step(r1, 11.5) * step(k1, 38.5);
    float sel = floor(q18) - 12.0 * floor(q18 / 12.0);
    float3 tl = bc_hsrc(tk, float2(p1.x - tx * 78.0, p1.y - (4.0 + ty * 2.0) * 10.0)) * step(p1.x - tx * 78.0, 72.0);
    float on1 = step(abs(tk - sel), 0.5);
    tl = lerp(tl * 0.45, lerp(float3(1.0, 0.0, 1.0), float3(1.0, 1.0, 1.0), bc_lit(tl)), on1);
    s1 = lerp(s1, tl, grid);
    float l1 = step(13.5, r1) * step(r1, 15.5);
    float l2 = step(16.5, r1) * step(r1, 18.5);
    float l3 = step(19.5, r1) * step(r1, 21.5);
    s1 = lerp(s1, bc_hsrc(sel, float2(p1.x, 20.0 + floor((p1.y - 140.0) * 0.5))), l1);
    s1 = lerp(s1, bc_hsrc(sel, float2(p1.x, 30.0 + floor((p1.y - 170.0) * 0.5))), l2);
    s1 = lerp(s1, bc_hsrc(sel, float2(p1.x, p1.y - 200.0)), l3);
    s1 = bc_crt(bc_hd(s1, p1, 190.0, 3.0, 0.0), p1);

    float sg = floor(q10 / 4.0) - 12.0 * floor(q10 / 48.0);
    float2 np = float2((c.x / 0.94 + 0.5) * 72.0, (c.y + 0.27) / 0.21 * 20.0);
    float3 nm = bc_hsrc(sg, np) * step(0.0, np.y) * step(np.y, 20.0);
    float3 s2 = bc_tc(floor(np.y * 0.5) + floor(q11 * 5.0) + q24 * 2.0) * bc_lit(nm);
    float2 gq = frac(np / float2(1.0, 1.0));
    s2 *= step(0.08, gq.x) * step(gq.x, 0.92) * step(0.08, gq.y) * step(gq.y, 0.92);
    float lsel = step(0.0, c.y) * step(c.y, 0.25);
    float2 rq = float2((c.x / 0.97 + 0.5) * 240.0, lerp(20.0, 30.0, step(0.125, c.y)) + frac(c.y / 0.125) * 10.0);
    s2 = max(s2, bc_hsrc(sg, rq) * lsel);
    s2 *= 0.85 + 0.15 * step(0.3, frac((c.y + 0.28) * 200.0));

    float2 p3 = bc_scr(c, 0.6, 0.04);
    float r3 = floor(p3.y / 10.0);
    float3 s3 = bc_tx(17.0, p3) * step(r3, 2.5);
    float idx = r3 - 3.0 + q2 - 60.0 * floor((r3 - 3.0 + q2) / 60.0);
    float3 cl = bc_tx(17.0 + floor(idx / 20.0), float2(p3.x, (4.0 + idx - 20.0 * floor(idx / 20.0)) * 10.0 + p3.y - r3 * 10.0));
    float body = step(2.5, r3) * step(r3, 23.5);
    s3 = lerp(s3, cl, body);
    float midb = step(11.5, r3) * step(r3, 13.5);
    s3 = lerp(s3, lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 1.0), bc_lit(s3)), midb);
    s3 = bc_crt(bc_hd(s3, p3, 191.0, 3.0, 0.0), p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.25, 0.035)


# ================================================================= 100 Errortext P400 Tonight's Hand
# The card page for the party's deck-of-cards theme. Scenes: the hand, five cards dealt face down and turned over one per
# kick, then the hand called (NOTHING. FOLD. up to FULL HOUSE; for the ten flashes after a drop it is a ROYAL FLUSH),
# HELD under the cards on the snares, the pot growing; one card huge, flipping to the next every second flash, on a
# field of small suits; the whist drive results typing in, with the rules of Twenty-Five; and the whole deck, 52 cards
# in their suits, being dealt face up a pair per kick, then gathered and dealt again. The suits and the big letters are
# bc_sdf_cards (the Apple Symbols suits and Didot capitals); the ranks are the teletext font.
CARDS = """float bc_rank(float r)
{
    return lerp(lerp(lerp(lerp(40.0, r + 1.0, step(0.5, r)), 49.0, step(9.5, r)), 56.0, step(10.5, r)), 50.0, step(11.5, r));
}
float3 bc_card(float2 px, float2 org, float rank, float suit, float up, float wide)
{
    float2 lp = px - org;
    float2 bk = bc_bk(lp);
    float inb = step(0.0, lp.x) * step(lp.x, 41.9) * step(0.0, lp.y) * step(lp.y, 79.9);
    float corner = step(abs(bk.x - 6.5), 6.0) + step(abs(bk.y - 11.5), 11.0);
    inb *= step(0.5, corner);
    float red = step(0.5, suit) * step(suit, 2.5);
    float3 ink = lerp(float3(0.0, 0.0, 0.0), float3(1.0, 0.0, 0.0), red);
    float2 f = float2(frac(lp.x / 6.0), frac(lp.y / 10.0));
    float cc = floor(lp.x / 6.0);
    float rr = floor(lp.y / 10.0);
    float ch = bc_rank(rank);
    float ten = step(8.5, rank) * step(rank, 9.5);
    float g = bc_gl(lerp(ch, 1.0, ten), f) * step(cc, 0.5) * step(rr, 0.5) + bc_gl(0.0, f) * ten * step(abs(cc - 1.0), 0.5) * step(rr, 0.5);
    g += bc_gl(lerp(ch, 0.0, ten), f) * step(5.5, cc) * step(6.5, rr) + bc_gl(1.0, f) * ten * step(abs(cc - 5.0), 0.5) * step(6.5, rr);
    float face = step(9.5, rank);
    float2 bp = lerp(float2((bk.x + 0.5 - 7.0) / 8.0, (bk.y + 0.5 - 12.5) / 13.0), float2((lp.x - 21.0) / (24.0 * wide), (lp.y - 41.7) / 43.3), step(1.1, wide));
    float pip = step(0.5, bc_cards(bp, lerp(suit, 18.0 - rank, face)));
    float3 front = lerp(float3(1.0, 1.0, 1.0), ink, saturate(g + pip * step(1.5, rr) * step(rr, 6.5)));
    float lat = step(frac((bk.x + bk.y) * 0.25), 0.25) + step(frac((bk.x - bk.y) * 0.25), 0.25);
    float3 back = lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 1.0), saturate(lat) * 0.85);
    return lerp(back, front, up) * inb;
}
"""


BIGCARD = """float3 bc_bigcard(float2 p, float k, float hand, float ht, float base, float stp, float st0, float royal)
{
    float gc = k - 5.0 * floor(k / 5.0);
    float gk = lerp(lerp(lerp(lerp(gc, max(gc - 1.0, 0.0), step(0.5, ht)), floor(gc / 2.0), step(1.5, ht)), max(gc - 2.0, 0.0), step(2.5, ht)), step(2.5, gc), step(3.5, ht));
    float grk = base + gk * stp;
    grk = lerp(grk - 13.0 * floor(grk / 13.0), (13.0 - gc) * step(0.5, gc), royal);
    float gsu = st0 + gc * 3.0;
    gsu = lerp(gsu - 4.0 * floor(gsu / 4.0), st0, royal);
    float2 gv = float2((p.x / 0.36 + 0.5) * 42.0, (p.y / 0.5 + 0.5) * 80.0);
    return bc_card(gv, float2(0.0, 0.0), grk, gsu, 1.0, 1.3);
}
"""


@preset("100 Errortext P400 Tonight's Hand", nmodes=4, every=12, init=SPI, frame=subpages(10, ["q18=time-lkk;"])[1])
def p100():
    warp = H_T2 + sdf_fn("cards") + CRT + CARDS + BIGCARD + """shader_body
{
""" + C0 + MODEW(4) + """    float hand = q31 + q12 * 17.0;
    float ht = floor(bc_hash(float2(hand, 2.0)) * 4.999);
    float royal = step(q30, 9.5) * step(0.5, q24);
    ht = lerp(ht, 5.0, royal);
    float base = floor(bc_hash(float2(hand, 5.0)) * 13.0);
    float stp = 1.0 + floor(bc_hash(float2(hand, 6.0)) * 3.0);
    float st0 = floor(bc_hash(float2(hand, 7.0)) * 4.0);

    float2 p0 = bc_scr(c, 0.6, 0.04);
    float r0 = floor(p0.y / 10.0);
    float k0 = floor(p0.x / 6.0);
    float2 f0 = float2(frac(p0.x / 6.0), frac(p0.y / 10.0));
    float3 s0 = bc_tx(20.0, p0);
    float ci = floor((k0 - 1.0) / 8.0);
    float ki = lerp(lerp(lerp(lerp(ci, max(ci - 1.0, 0.0), step(0.5, ht)), floor(ci / 2.0), step(1.5, ht)), max(ci - 2.0, 0.0), step(2.5, ht)), step(2.5, ci), step(3.5, ht));
    float rk = base + ki * stp;
    rk = rk - 13.0 * floor(rk / 13.0);
    float su = st0 + ci * 3.0;
    su = su - 4.0 * floor(su / 4.0);
    rk = lerp(rk, (13.0 - ci) * step(0.5, ci), royal);
    su = lerp(su, st0, royal);
    float up = step(ci + 0.5, q13);
    float fresh = step(abs(ci - q13 + 1.0), 0.5);
    float3 cd = bc_card(p0, float2(6.0 + ci * 48.0, 60.0), rk, su, up, 1.0);
    cd *= 1.0 - fresh * step(q18 * 500.0, p0.y - 60.0);
    float incard = step(0.0, ci) * step(ci, 4.0) * step(5.5, r0) * step(r0, 13.5);
    s0 = lerp(s0, cd, incard);
    float alld = step(4.5, q13);
    float3 hn = bc_tx(22.0, float2(p0.x, (4.0 + ht * 2.0) * 10.0 + p0.y - 170.0));
    s0 = lerp(s0, hn, alld * step(16.5, r0) * step(r0, 18.5) * step(p0.x, q18 * 400.0 + 6.0));
    float held = alld * step(0.5, bc_hash(float2(ci + hand, floor(q20 / 2.0)))) * step(abs(r0 - 15.0), 0.5) * step(0.0, ci) * step(ci, 4.0);
    float hx = k0 - 3.0 - ci * 8.0;
    s0 = lerp(s0, bc_tx(23.0, float2(p0.x - (3.0 + ci * 8.0) * 6.0, 60.0 + p0.y - 150.0)), held * step(-0.5, hx) * step(hx, 3.5));
    float pot = 2.0 + floor(q10 / 3.0) + 10.0 * q24;
    s0 += float3(1.0, 1.0, 0.0) * bc_num(pot, k0, 5.0, 7.0, 0.0, f0) * step(abs(r0 - 20.0), 0.5);
    s0 = bc_crt(bc_hd(s0, p0, 400.0, 3.0, 0.0), p0);

    float gcn = floor(q10 / 2.0);
    float odd = q10 - 2.0 * floor(q10 / 2.0);
    float sl = lerp(smoothstep(0.0, 0.35, q17), 1.0, odd);
    float2 cpos = float2(c.x - (1.0 - sl) * 0.62, c.y);
    float2 opos = float2(c.x + sl * 0.62, c.y);
    float3 s1 = bc_bigcard(cpos, gcn, hand, ht, base, stp, st0, royal);
    float3 so = bc_bigcard(opos, gcn - 1.0, hand, ht, base, stp, st0, royal);
    float inc = step(abs(cpos.x), 0.18) * step(abs(cpos.y), 0.25);
    float ino = step(abs(opos.x), 0.18) * step(abs(opos.y), 0.25) * (1.0 - step(0.999, sl));
    s1 = lerp(so, s1, inc);
    float inbig = saturate(inc + ino);
    float2 tg = (c + float2(q4 * 0.01, q11 * 0.01)) * 22.0;
    float2 tid = floor(tg);
    float tsu = tid.x + tid.y * 2.0;
    tsu = tsu - 4.0 * floor(tsu / 4.0);
    float tv = step(0.5, bc_cards(frac(tg) - float2(0.5, 0.5), tsu));
    float3 tcol = lerp(float3(0.0, 0.0, 1.0), float3(1.0, 0.0, 0.0), step(0.5, tsu) * step(tsu, 2.5)) * 0.35 * tv;
    tcol *= 0.6 + 0.4 * step(0.9, bc_hash(tid + float2(q2, 0.0))) * q1 + 0.4 * step(0.97, bc_hash(tid + float2(q28, 1.0)));
    s1 = lerp(tcol, s1, inbig);
    s1 *= 0.85 + 0.15 * step(0.3, frac((c.y + 0.25) * 160.0));

    float2 p2 = bc_scr(c, 0.6, 0.04);
    float r2 = floor(p2.y / 10.0);
    float k2 = floor(p2.x / 6.0);
    float3 s2 = bc_tx(21.0, p2) * (1.0 - step(3.5, r2) * step(r2, 22.5) * step((q32 - 0.3) * 90.0, (r2 - 4.0) * 40.0 + k2));
    float rl = step(abs(r2 - 15.0), 0.5) * step(0.5, frac(q20 * 0.5));
    s2 = lerp(s2, lerp(float3(1.0, 0.0, 0.0), float3(1.0, 1.0, 1.0), bc_lit(s2)), rl);
    s2 = bc_crt(bc_hd(s2, p2, 401.0, 3.0, 0.0), p2);

    float2 p3 = bc_scr(c, 0.6, 0.04);
    float r3 = floor(p3.y / 10.0);
    float k3 = floor(p3.x / 6.0);
    float3 s3 = bc_tx(20.0, p3) * (step(r3, 2.5) + step(20.5, r3));
    float dr = floor(k3 / 3.0);
    float ds = floor((r3 - 4.0) / 4.0);
    float2 dl = float2(p3.x - dr * 18.0, p3.y - (4.0 + ds * 4.0) * 10.0);
    float dealt = step(bc_hash(float2(dr + ds * 13.0, hand)), (q13 * 2.0 - 2.0) / 52.0);
    float2 dbk = bc_bk(dl);
    float dbody = step(1.0, dl.x) * step(dl.x, 17.0) * step(1.0, dl.y) * step(dl.y, 39.0);
    float dred = step(0.5, ds) * step(ds, 2.5);
    float3 dink = lerp(float3(0.0, 0.0, 0.0), float3(1.0, 0.0, 0.0), dred);
    float dch = lerp(bc_rank(dr), 59.0, step(8.5, dr) * step(dr, 9.5));
    float dg = bc_gl(dch, float2(frac(dl.x / 6.0), frac(dl.y / 10.0))) * step(dl.x, 6.0) * step(dl.y, 10.0);
    float dpip = step(0.5, bc_cards(float2((dbk.x + 0.5 - 3.0) / 4.6, (dbk.y + 0.5 - 7.5) / 7.0), ds)) * step(3.5, dbk.y);
    float3 dfront = lerp(float3(1.0, 1.0, 1.0), dink, saturate(dg + dpip));
    float dlat = step(frac((dbk.x + dbk.y) * 0.25), 0.25) + step(frac((dbk.x - dbk.y) * 0.25), 0.25);
    float3 dback = lerp(float3(0.0, 0.0, 1.0), float3(1.0, 1.0, 1.0), saturate(dlat) * 0.8);
    float indeck = step(0.0, dr) * step(dr, 12.0) * step(0.0, ds) * step(ds, 3.0) * step(3.5, r3) * step(r3, 19.5);
    s3 = lerp(s3, lerp(dback, dfront, dealt) * dbody, indeck);
    s3 = bc_crt(bc_hd(s3, p3, 400.0, 3.0, 0.0), p3);

    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.35, 0.25, 0.02)


def main(only=None):
    return V7.main(only)


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)

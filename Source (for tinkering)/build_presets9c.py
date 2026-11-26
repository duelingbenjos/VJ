"""Bog Couture: the 26 Nov evening review, worker C. Benji, on the strongest of the slogan and turbine presets:
"Hex Marquee is lit, I love it - riff on it, create variants"; "Pixel Riot the transitions suck, they feel rushed and
not integrated"; "Slogan Towers are cool, but I would like to see the colors change a bit more, and for another scene";
"Turbine Mandala is cool, needs more scenes, can we make it go more crazy, more colors, more transitions?"; "Liquid
Mosh needs the same treatment". The party's theme is a deck of cards, so the turbine (already black, red and bone)
spins the four suits and one marquee is lit in suits.

Three new marquees take numbers freed by the cuts (21, 23, 58); 29, 33, 34 and 35 moved here from build_presets4.py,
rebuilt on the scene machinery of Vols. 7 and 8 (build_presets6.py): modes() moves to another scene every dozen or so
capped flashes and on every drop; q14/q15/q16 are the scene now, before, and the eased mix. Here q17 is a slower
version of that mix (1.6 to 2 s) for the wipes, so a scene change sweeps across the picture instead of cutting.

bc_sdf_cards (make_sdf.swift cards): 0 spade, 1 heart, 2 diamond, 3 club, 4 a blank card, 5-8 the letters A K Q J.

Run with part of a preset's name to build just that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins
scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGANS, H_CELTIC, H_FASHION
from build_presets3 import sdf_fn
from build_presets4 import UV_HAZE
from photo_beasts import H_BEAST    # sixteen animals and two Kilkenny dolmens cut from photographs (worker B)
from photo_tiles import H_PH_TECH   # Y2K tech cut from photographs (worker A1): 0-7 computer, video, floppy, mobile, pager, mouse, console, tape

V7.PRESETS.clear()                    # this file builds only its own presets

H_CARDS = sdf_fn("cards")
H_PUCA = atlas_fn("puca", 4, 2)       # the puca's forms, cut from photographs: 0 hare 1 stag 2 raven 3 swan 4 owl 5 ram 6 horse 7 goat


def MODEW_AT(n, mix):
    """Scene weights like MODEW, but with a mix value of the shader's own (a wipe that reaches each pixel in turn)."""
    return "".join("    float m%d = lerp(step(abs(q15 - %d.0), 0.5), step(abs(q14 - %d.0), 0.5), %s);\n" % (k, k, k, mix)
                   for k in range(n))


SLOW_MIX = "q17=min(1,(time-mdt)/%s);"    # per-frame: the slow scene mix (mdt is when modes() last switched)

HEX = """float4 bc_hexc(float2 p)
{
    float2 r = float2(1.0, 1.7320508);
    float2 h = r * 0.5;
    float2 a = p - r * floor(p / r) - h;
    float2 b = (p - h) - r * floor((p - h) / r) - h;
    float2 gv = lerp(b, a, step(dot(a, a), dot(b, b)));
    return float4(gv.x, gv.y, p.x - gv.x, p.y - gv.y);
}
float bc_hexd(float2 q)
{
    q = abs(q);
    return max(dot(q, float2(0.5, 0.8660254)), q.x);
}
"""
# the deck's two inks: red for hearts and diamonds, bone for spades and clubs; after a drop, neon round the wheel
INK = """float3 bc_ink(float s, float dk)
{
    float red = step(0.5, s) * step(s, 2.5);
    float3 ink = lerp(float3(0.96, 0.93, 0.86), float3(0.95, 0.07, 0.13), red);
    return lerp(ink, bc_hsv(frac(s * 0.27 + q11 * 0.3), 0.85, 1.0), dk);
}
"""


def wrap(v, n="NSLOG"):
    return "%s = %s - %s * floor(%s / %s);\n" % (v, v, n, v, n)


# ================================================================= 21 Suit Marquee
# Hex Marquee dealt from a deck: the LED wall's pixels are the four suits. Scenes: the giant slogan scrolling across
# the board, lit in one suit and its ink (red hearts and diamonds, bone spades and clubs) over dim suits in rings;
# a giant suit beating like a heart with a slogan running through it, cut out where it crosses; two lines going
# opposite ways, red over bone, with the four suits marching between them. A new scene turns the board over card by
# card, corner to corner. kick: lit suits swell. snare: a scatter of cards turns right over. hats: rims glint.
# rush: the marquee races. drop: a white ring runs out, and four flashes in neon inks.
@preset("21 Suit Marquee", nmodes=3, every=12, init=["mq=0;"],
        frame=["mq=mq+(0.14+0.22*energy+0.9*rush+0.5*flash)*dt; q31=mq;", SLOW_MIX % "1.6"])
def p21():
    warp = H_SLOGANS + H_HASH + H_HSV + H_CARDS + INK + """shader_body
{
""" + C0 + """    float G = 56.0;
    float2 id = floor(c * G);
    float2 f = frac(c * G) - float2(0.5, 0.5);
    float2 k = (id + float2(0.5, 0.5)) / G;
    float ord = (k.x + 0.5) * 0.62 + (k.y + 0.3) * 0.62;
    float tw = saturate((q17 * 1.35 - ord) / 0.30);
    float sw = step(0.5, tw);
""" + MODEW_AT(3, "sw") + """    float dropk = step(q30, 3.5);
    float rid = length(k);
    float wave = pow(sin(rid * 26.0 - q4 * 8.0) * 0.5 + 0.5, 2.0);
    float dim = 0.035 + 0.17 * wave * (0.35 + 0.65 * q22);
    float bgs = id.x + id.y * 2.0;
    bgs = bgs - 4.0 * floor(bgs / 4.0);
    float u0 = (k.x + q31) / 3.2;
    float w0 = floor(u0) * 3.0 + q24 * 5.0 + floor(q10 / 8.0);
    """ + wrap("w0") + """    float lit0 = step(0.38, bc_slogans(float2(frac(u0) - 0.5, k.y / 0.80), w0));
    float ls0 = floor(u0) + q24;
    ls0 = ls0 - 4.0 * floor(ls0 / 4.0);
    float lv0 = lerp(dim, 1.15, lit0);
    float s0 = lerp(bgs, ls0, lit0);
    float bi = floor(q10 / 16.0) + q24 * 3.0 + 1.0;
    bi = bi - 4.0 * floor(bi / 4.0);
    float bsd = bc_cards(k / (0.62 * (1.0 + 0.06 * q1)), bi);
    float ins = step(0.5, bsd);
    float rim1 = step(abs(bsd - 0.5), 0.03);
    float u1 = (k.x + q31 * 0.8) / 1.9;
    float w1 = floor(u1) * 5.0 + q24 * 3.0 + 7.0;
    """ + wrap("w1") + """    float tx1 = step(0.38, bc_slogans(float2(frac(u1) - 0.5, k.y / 0.475), w1));
    float lv1 = lerp(lerp(dim, 1.15, tx1), lerp(1.1, 0.10, tx1), ins);
    lv1 = max(lv1, rim1 * 1.3);
    float s1 = lerp(lerp(bgs, 0.0 + 3.0 * step(0.5, bi) * step(bi, 2.5), tx1), bi, ins);
    float uA = (k.x + q31) / 2.0;
    float wA = floor(uA) * 3.0 + q24 * 2.0 + 11.0;
    """ + wrap("wA") + """    float tA = step(0.38, bc_slogans(float2(frac(uA) - 0.5, (k.y + 0.125) / 0.46), wA));
    float uB = (k.x - q31 * 0.9) / 2.0;
    float wB = floor(uB) * 7.0 + q24 * 2.0 + 23.0;
    """ + wrap("wB") + """    float tB = step(0.38, bc_slogans(float2(frac(uB) - 0.5, (k.y - 0.125) / 0.46), wB));
    float rs = 1.0 + step(0.5, frac(q24 * 0.5));
    float bs = 3.0 * step(0.5, frac(q24 * 0.5));
    float march = step(abs(k.y), 0.012);
    float ms = id.x + floor(q31 * 6.0);
    ms = ms - 4.0 * floor(ms / 4.0);
    float lv2 = max(max(tA, tB) * 1.15, max(march * 0.9, dim));
    float s2 = lerp(lerp(lerp(bgs, ms, march), bs, tB), rs, tA);
    float lv = lv0 * m0 + lv1 * m1 + lv2 * m2;
    float sidx = s0 * m0 + s1 * m1 + s2 * m2;
    float lit = step(0.9, lv);
    float fx = abs(cos(3.14159 * tw));
    float sn = step(0.88, bc_hash(id + float2(q20, 4.0))) * step(0.02, q19);
    float sph = (1.0 - q19) * sn;
    fx = fx * abs(cos(6.28318 * sph));
    float back = step(0.25, sph) * step(sph, 0.75);
    float oth = 3.0 - sidx;
    float lift = 1.0 + 0.16 * q1 * lit;
    float g = bc_cards(float2(f.x / max(fx, 0.04), f.y) * lerp(1.35, 1.02, lit) / lift, sidx);
    float gm = smoothstep(0.44, 0.56, g) * step(0.04, fx);
    float3 ink = bc_ink(lerp(sidx, oth, back), dropk);
    float3 col = float3(0.0, 0.045, 0.028) * (1.0 - 1.6 * dot(c, c)) + float3(0.0, 0.03, 0.02) * q3 * 0.4;
    col += ink * 0.10 * lit * step(0.04, fx);
    col = lerp(col, ink * lv, gm);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(g - 0.5)) * step(0.9, bc_hash(id + float2(3.0, q28))) * q21 * 0.8;
    col += float3(1.0, 1.0, 1.0) * (1.0 - fx) * step(abs(f.x), 0.06) * step(abs(f.y), 0.32) * 0.5;
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.03, 0.0, abs(rid - (1.0 - q23) * 0.7)) * q23 * gm;
    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


# ================================================================= 23 Flip-Dot Marquee
# Hex Marquee as the flip-dot sign on the front of the bus: discs painted on one side, flipping over to spell the
# approved slogans. Scenes: the destination board, a new slogan flipping in column by column every fourth flash;
# a big board scrolling, the discs turning as the letters pass; the departures wall, five boards each changing in
# its own time. kick: the lit discs glow. snare: a row turns right over. hats: glints. drop: a band of discs sweeps
# over and back, and a new paint for the discs (yellow, cyan, pink, lime, orange, white).
@preset("23 Flip-Dot Marquee", nmodes=3, every=12, init=["fd=0; lfd=0; fat=-100; sc=0;"],
        frame=["fd=floor(scount/4)+dcount*5; fat=if(equal(fd,lfd),fat,time); lfd=fd; q13=fd; q32=time-fat;",
               "sc=sc+(0.10+0.20*energy+0.6*rush+0.35*flash)*dt; q31=sc;", SLOW_MIX % "1.6"])
def p23():
    warp = H_SLOGANS + H_HASH + H_HSV + """float3 bc_paint(float p)
{
    p = p - 6.0 * floor(p / 6.0);
    float3 a = lerp(float3(1.0, 0.82, 0.08), float3(0.10, 0.95, 1.0), step(0.5, p));
    a = lerp(a, float3(1.0, 0.25, 0.70), step(1.5, p));
    a = lerp(a, float3(0.55, 1.0, 0.15), step(2.5, p));
    a = lerp(a, float3(1.0, 0.50, 0.08), step(3.5, p));
    return lerp(a, float3(0.95, 0.95, 0.90), step(4.5, p));
}
float bc_slog(float2 p, float w)
{
    w = w - NSLOG * floor(w / NSLOG);
    return step(0.5, bc_slogans(p, w));
}
float3 bc_disc(float2 f, float on, float fx, float3 paint, float glow, float gl)
{
    float2 d = float2(f.x / max(fx, 0.03), f.y);
    float r = length(d);
    float m = smoothstep(0.43, 0.39, r) * step(0.03, fx);
    float3 face = lerp(float3(0.045, 0.045, 0.05), paint * (0.78 + 0.22 * (1.0 - r * r * 4.0)) * glow, on);
    float3 col = face * m;
    col += paint * on * (1.0 - fx) * smoothstep(0.08, 0.0, abs(f.x)) * step(abs(f.y), 0.40) * 0.7;
    col += float3(1.0, 1.0, 1.0) * gl * smoothstep(0.16, 0.0, length(d - float2(-0.14, -0.14))) * m;
    return col;
}
shader_body
{
""" + C0 + MODEW_AT(3, "step(0.5, saturate((q17 * 1.3 - (c.x + 0.5)) / 0.3))") + """    float paint = q24 + floor(q12 * 6.0);
    float3 pc = bc_paint(paint);
    float glow = 1.0 + 0.25 * q1;
    float3 col = float3(0.012, 0.010, 0.022) + float3(0.10, 0.02, 0.16) * (0.15 + 0.25 * q3) * (1.0 - 2.0 * dot(c, c));
    // ---- scene 0: the destination board
    float P0 = 0.01225;
    float2 b0 = c - float2(0.0, 0.0);
    float2 i0 = floor(b0 / P0);
    float2 f0 = frac(b0 / P0) - float2(0.5, 0.5);
    float2 k0 = (i0 + float2(0.5, 0.5)) * P0;
    float in0 = step(abs(k0.x), 0.49) * step(abs(k0.y), 0.196);
    float2 tq0 = float2(k0.x / 0.96, k0.y / 0.40);
    float sOld = bc_slog(tq0, q13 - 1.0 + floor(q12 * 40.0));
    float sNew = bc_slog(tq0, q13 + floor(q12 * 40.0));
    float jit = bc_hash(i0 + float2(5.0, 1.0));
    float ph0 = saturate((q32 - (k0.x + 0.5) * 0.95 - jit * 0.05) / 0.10);
    float ch0 = step(0.5, abs(sOld - sNew));
    float on0 = lerp(sNew, lerp(sOld, sNew, step(0.5, ph0)), ch0);
    float fx0 = lerp(1.0, abs(cos(3.14159 * ph0)), ch0);
    float rsel0 = step(0.86, bc_hash(float2(i0.y, q20))) * step(0.02, q19);
    float rph0 = (1.0 - q19) * rsel0;
    fx0 = fx0 * abs(cos(6.28318 * rph0));
    on0 = lerp(on0, 1.0 - on0, step(0.25, rph0) * step(rph0, 0.75));
    float band0 = step(abs(k0.x + k0.y * 0.4 - ((1.0 - q23) * 1.5 - 0.75)), 0.10) * step(0.02, q23);
    on0 = max(on0, band0);
    float3 d0 = bc_disc(f0, on0, fx0, pc, glow, step(0.95, bc_hash(i0 + float2(q28, 1.0))) * q21) * in0;
    float3 h0 = lerp(float3(0.0, 0.0, 0.0), float3(0.02, 0.02, 0.025), step(abs(c.x), 0.505) * step(abs(c.y), 0.215));
    float3 s0 = col + h0 + d0;
    // ---- scene 1: the big board, scrolling
    float P1 = 0.0165;
    float2 i1 = floor(c / P1);
    float2 f1 = frac(c / P1) - float2(0.5, 0.5);
    float2 k1 = (i1 + float2(0.5, 0.5)) * P1;
    float u1 = (k1.x + q31) / 2.4;
    float w1 = floor(u1) * 3.0 + q24 * 4.0 + 9.0;
    float on1 = bc_slog(float2(frac(u1) - 0.5, k1.y / 0.60), w1);
    float u1b = (k1.x + q31 - P1 * 0.6) / 2.4;
    float pv1 = bc_slog(float2(frac(u1b) - 0.5, k1.y / 0.60), floor(u1b) * 3.0 + q24 * 4.0 + 9.0);
    float fx1 = lerp(1.0, 0.25, step(0.5, abs(on1 - pv1)));
    float rph1 = (1.0 - q19) * step(0.82, bc_hash(float2(i1.y, q20 + 3.0))) * step(0.02, q19);
    fx1 = fx1 * abs(cos(6.28318 * rph1));
    on1 = lerp(on1, 1.0 - on1, step(0.25, rph1) * step(rph1, 0.75));
    on1 = max(on1, step(abs(k1.x - k1.y * 0.4 - ((1.0 - q23) * 1.5 - 0.75)), 0.10) * step(0.02, q23));
    float3 s1 = col + bc_disc(f1, on1, fx1, pc, glow, step(0.95, bc_hash(i1 + float2(q28, 1.0))) * q21);
    // ---- scene 2: the departures wall
    float3 s2 = col;
    float P2 = 0.0088;
    float fr = 0.0;
    for (int r = 0; r < 5; r++)
    {
        float yc = -0.208 + fr * 0.104;
        float2 b2 = c - float2(0.0, yc);
        float2 i2 = floor(b2 / P2);
        float2 f2 = frac(b2 / P2) - float2(0.5, 0.5);
        float2 k2 = (i2 + float2(0.5, 0.5)) * P2;
        float in2 = step(abs(k2.x), 0.455) * step(abs(k2.y), 0.040);
        float T = 4.0 + fr * 0.7;
        float tt = (q11 + fr * 1.9) / T;
        float wn = floor(tt) * 3.0 + fr * 7.0 + floor(q12 * 40.0);
        float2 tq2 = float2(k2.x / 0.90, k2.y / 0.21);
        float o2 = bc_slog(tq2, wn - 3.0);
        float n2 = bc_slog(tq2, wn);
        float ph2 = saturate((frac(tt) * T - (k2.x + 0.5) * 0.8 - bc_hash(i2 + float2(fr, 2.0)) * 0.05) / 0.10);
        float ch2 = step(0.5, abs(o2 - n2));
        float on2 = lerp(n2, lerp(o2, n2, step(0.5, ph2)), ch2);
        float fx2 = lerp(1.0, abs(cos(3.14159 * ph2)), ch2);
        float rph2 = saturate((1.0 - q19) * 1.25 - (k2.x + 0.5) * 0.25) * step(abs(floor(bc_hash(float2(q20, 4.0)) * 4.999) - fr), 0.5) * step(0.02, q19);
        fx2 = fx2 * abs(cos(6.28318 * rph2));
        on2 = lerp(on2, 1.0 - on2, step(0.25, rph2) * step(rph2, 0.75));
        float3 pr = bc_paint(paint + fr * step(0.5, frac(q24 * 0.5)));
        s2 += float3(0.02, 0.02, 0.025) * step(abs(b2.x), 0.465) * step(abs(b2.y), 0.046);
        s2 += bc_disc(f2, on2, fx2, pr, glow, step(0.95, bc_hash(i2 + float2(q28, fr))) * q21) * in2;
        fr += 1.0;
    }
    col = s0 * m0 + s1 * m1 + s2 * m2;
    ret = col;
}
"""
    return warp, comp_k(0.5, 0.5, 0.04)


# ================================================================= 58 Ribbon Marquee
# Hex Marquee wrapped round a stadium: the LED ribbon boards that run round the tiers, each scrolling its own slogan
# its own way. Scenes: standing in the middle of the bowl, three tiers of ribbons going round you with the phone
# lights of the crowd between them; one ribbon twisted into a helix round a pillar, turning; lying on the pitch
# looking straight up, the tiers as rings round the night sky. A new scene sweeps in from the middle outwards.
# kick: lit pixels swell. snare: one ribbon turns negative. hats: the crowd's lights twinkle. rush: the ribbons
# race. drop: a white ring, new inks, four flashes round the rainbow.
@preset("58 Ribbon Marquee", nmodes=3, every=12, init=["rb=0;"],
        frame=["rb=rb+(0.16+0.25*energy+0.9*rush+0.5*flash)*dt; q31=rb;", SLOW_MIX % "1.6"])
def p58():
    warp = H_SLOGANS + H_HASH + H_HSV + H_ROT + HEX + """float3 bc_rib(float2 st, float H, float W, float N, float w, float3 ink, float3 inkB, float neg, float per)
{
    float4 hx = bc_hexc(st * N);
    float2 k = hx.zw / N;
    float u = k.x / W;
    float fu = floor(u);
    fu = lerp(fu, fu - per * floor(fu / max(per, 1.0)), step(0.5, per));
    float wi = fu * 3.0 + w;
    wi = wi - NSLOG * floor(wi / NSLOG);
    float lit = step(0.5, bc_slogans(float2((frac(u) - 0.5) * 1.08, k.y / H), wi));
    lit = lerp(lit, 1.0 - lit, neg);
    float d = bc_hexd(hx.xy);
    float sz = 0.36 + 0.10 * q1 * lit;
    float face = smoothstep(sz + 0.03, sz - 0.03, d);
    float wave = pow(sin(k.x * 5.0 - q4 * 6.0) * 0.5 + 0.5, 2.0);
    float3 cell = lerp(inkB * (0.06 + 0.22 * wave * (0.4 + 0.6 * q22)), ink * (1.2 - d), lit);
    cell += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(d - sz + 0.04)) * step(0.9, bc_hash(hx.zw + float2(3.0, q28))) * q21;
    return cell * face;
}
shader_body
{
""" + C0 + """    float rr = length(c);
    float tw = saturate((q17 * 1.6 - rr * 1.1) / 0.35);
""" + MODEW_AT(3, "tw") + """    float hb = frac(q12 + q24 * 0.37);
    float3 iA = bc_hsv(hb, 0.85, 1.0);
    float3 iB = bc_hsv(hb + 0.33, 0.85, 1.0);
    float3 iC = bc_hsv(hb + 0.62, 0.80, 1.0);
    float dropk = step(q30, 3.5);
    float sn = step(0.02, q19) * step(0.5, q19);
    float snt = floor(bc_hash(float2(q20, 7.0)) * 2.999);
    float wb = floor(q10 / 10.0) + q24 * 4.0 + floor(q12 * 40.0);
    // ---- scene 0: inside the bowl
    float yaw = q11 * 0.06 + 0.35 * sin(q11 * 0.11);
    float3 rd = normalize(float3(c.x * 1.6, -c.y * 1.6, 1.0));
    float2 rxz = bc_rot(rd.xz, yaw);
    float R = 2.0;
    float tr = R / max(length(rxz), 0.001);
    float hy = rd.y * tr;
    float bwa = atan2(rxz.y, rxz.x);
    float sa = -bwa * R;
    float3 s0 = float3(0.01, 0.008, 0.03) + float3(0.04, 0.02, 0.10) * smoothstep(0.6, 1.2, hy);
    float stand = step(abs(hy), 1.05);
    float2 cg = floor(float2(sa * 40.0, hy * 40.0));
    float tw0 = step(0.985, bc_hash(cg + float2(floor(q11 * 2.0), 0.0)));
    s0 += lerp(float3(0.9, 0.9, 1.0), iB, step(0.5, bc_hash(cg))) * tw0 * (0.25 + 0.75 * q21) * stand * smoothstep(0.35, 0.10, length(frac(float2(sa, hy) * 40.0) - float2(0.5, 0.5)));
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float yc = 0.62 - fi * 0.62;
        float onb = step(abs(hy - yc), 0.21);
        float dirn = lerp(1.0, -1.0, step(0.5, frac(fi * 0.5)));
        float3 ink = lerp(lerp(iA, iB, step(0.5, fi)), iC, step(1.5, fi));
        float3 rb = bc_rib(float2(sa + q31 * dirn * (1.0 + 0.3 * fi), yc - hy), 0.42, 1.7952, 50.0, wb + fi * 7.0, ink, lerp(iC, iA, step(0.5, fi)), sn * step(abs(snt - fi), 0.5), 7.0);
        float rim = smoothstep(0.012, 0.0, abs(abs(hy - yc) - 0.215));
        s0 = lerp(s0, rb, onb);
        s0 += ink * rim * (0.35 + 0.65 * q1);
        fi += 1.0;
    }
    // ---- scene 1: the helix
    float3 ro = float3(0.0, 0.0, -2.2);
    float3 rh = normalize(float3(c.x * 1.4, -c.y * 1.4, 1.0));
    float Rh = 0.55;
    float qa = dot(rh.xz, rh.xz);
    float qb = 2.0 * dot(ro.xz, rh.xz);
    float qc = dot(ro.xz, ro.xz) - Rh * Rh;
    float disc = qb * qb - 4.0 * qa * qc;
    float sq = sqrt(max(disc, 0.0));
    float hit = step(0.0, disc);
    float3 s1 = float3(0.012, 0.01, 0.03) * (1.0 + 0.6 * q3);
    float Ph = 0.78;
    float spin = q31 * 0.9;
    float bk = 0.0;
    for (int j = 0; j < 2; j++)
    {
        float t = (-qb + lerp(sq, -sq, bk)) / (2.0 * qa);
        float3 p = ro + rh * t;
        float a = atan2(p.z, p.x) + spin;
        float n = floor(p.y / Ph - a / 6.28318 + 0.5);
        float th = a + 6.28318 * n;
        float v = p.y - th / 6.28318 * Ph;
        float on = step(abs(v), 0.17) * hit;
        float3 rb = bc_rib(float2(th * Rh * lerp(-1.0, 1.0, bk), -v), 0.34, 1.36, 62.0, wb + 3.0, lerp(iA, iB, step(0.5, frac(n * 0.5))), iC, sn, 0.0);
        s1 = lerp(s1, rb * lerp(0.35, 1.0, bk), on);
        s1 += lerp(iA, iB, step(0.5, frac(n * 0.5))) * smoothstep(0.010, 0.0, abs(abs(v) - 0.172)) * hit * lerp(0.3, 1.0, bk) * (0.4 + 0.6 * q1);
        bk += 1.0;
    }
    // ---- scene 2: looking up from the pitch
    float pa = atan2(c.y, c.x);
    float3 s2 = float3(0.01, 0.01, 0.035);
    s2 += float3(1.0, 1.0, 1.0) * step(0.992, bc_hash(floor(c * 300.0))) * smoothstep(0.10, 0.04, rr) * (0.3 + 0.7 * q21);
    float fk = 0.0;
    for (int m = 0; m < 4; m++)
    {
        float rc = 0.11 + fk * 0.11;
        float nc = floor(6.28318 * rc / 0.72 + 0.5);
        float W = 6.28318 * rc / nc;
        float dirn = lerp(1.0, -1.0, step(0.5, frac(fk * 0.5)));
        float onr = step(abs(rr - rc), 0.04);
        float3 ink = lerp(lerp(iA, iB, step(0.5, frac(fk * 0.5))), iC, step(1.5, fk) * step(fk, 2.5));
        float3 rb = bc_rib(float2(pa * rc + q31 * dirn * 0.5, -(rr - rc)), 0.18, W, 220.0, wb + fk * 5.0, ink, iC, sn * step(abs(snt - fk), 0.5), nc);
        s2 = lerp(s2, rb, onr);
        s2 += ink * smoothstep(0.004, 0.0, abs(abs(rr - rc) - 0.042)) * (0.35 + 0.65 * q1);
        fk += 1.0;
    }
    float3 col = s0 * m0 + s1 * m1 + s2 * m2;
    float cmx = max(col.x, max(col.y, col.z));
    col = lerp(col, bc_hsv(frac(dot(c, float2(1.1, 0.6)) - q11 * 0.35), 0.85, cmx), dropk * 0.85);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.03, 0.0, abs(rr - (1.0 - q23) * 0.7)) * q23 * 0.5;
    ret = col;
}
"""
    return warp, comp_k(0.55, 0.45, 0.05)


# ================================================================= 29 Pixel Riot
# Rainbow pixel blocks making pictures: a slogan, one of sixteen animals in its own tones (cut from photographs,
# photo_beasts.py), a Celtic symbol (triskele, triquetra, high cross, tree of life, Brigid's cross),
# three slogans stacked, a piece of Y2K tech and a Kilkenny dolmen (Kilmogue or Brownshill), both cut from
# photographs (photo_tiles.py, photo_beasts.py); lettering in fine blocks, the rest chunkier. Benji: "the transitions suck, they feel rushed and not
# integrated". Now a picture holds for ten capped flashes (or until a drop) and the next one arrives over two
# seconds, block by block,
# in one of four ways: the blocks turn over like cards in a wave from the corner, or out from the middle, or the old
# picture flies off one way while the new one flies in from the other, or they turn over at random. The picture
# never empties. kick: a ripple runs out through the blocks, lit blocks swell. snare: a scatter of blocks flashes
# white. hats: a rain of dim blocks behind. Trails fly out behind everything.
@preset("29 Pixel Riot", nmodes=1, init=["pn=0; lpn=0; pat=-100;"],
        frame=["pn=floor(scount/10)+dcount*3; pat=if(equal(pn,lpn),pat,time); lpn=pn; q13=pn; q32=time-pat;"])
def p29():
    warp = H_SLOGANS + H_HASH + H_HSV + H_BEAST + H_PH_TECH + sdf_fn("celtic") + """float2 bc_pic(float2 p, float n)
{
    float kind = n - 6.0 * floor(n / 6.0);
    float h = bc_hash(float2(n, 2.0));
    float w = n * 5.0 + floor(q12 * 40.0);
    float wa = w - NSLOG * floor(w / NSLOG);
    float s0 = step(0.42, bc_slogans(p / float2(0.98, 0.245), wa));
    float v = bc_btone(p / 0.54, floor(h * 15.999));
    float dv = bc_bthing(p / float2(0.62, 0.62), 1.0 + step(0.5, h));
    float tv = bc_ph_tech(p / 0.56, floor(h * 7.999));
    float ci = floor(h * 4.999);
    float s2 = smoothstep(0.46, 0.54, bc_celtic(p / 0.54, ci + step(2.5, ci)));
    float ry = floor((p.y + 0.255) / 0.17);
    float wb = w + ry * 7.0;
    wb = wb - NSLOG * floor(wb / NSLOG);
    float s3 = step(0.42, bc_slogans(float2(p.x / 0.98, (p.y - (ry - 1.0) * 0.17) / 0.245), wb)) * step(abs(ry - 1.0), 1.0);
    float k0 = step(kind, 0.5);
    float k1 = step(0.5, kind) * step(kind, 1.5);
    float k2 = step(1.5, kind) * step(kind, 2.5);
    float k3 = step(2.5, kind) * step(kind, 3.5);
    float k4 = step(3.5, kind) * step(kind, 4.5);
    float k5 = step(4.5, kind);
    float pv = v * k1 + tv * k4 + dv * k5;
    float lit = s0 * k0 + s2 * k2 + s3 * k3 + step(0.15, pv) * (k1 + k4 + k5);
    float tone = lerp(1.0, floor(saturate((pv - 0.25) / 0.75) * 3.99) / 3.0, k1 + k4 + k5);
    return float2(lit, tone);
}
// one picture drawn in its own blocks (fine ones for lettering, chunky ones for the animals and symbols), part way
// through the change to picture q13: isn = 1 for the new picture, 0 for the old one. Returns colour and coverage.
float4 bc_layer(float2 c, float n, float isn)
{
    float kind = n - 6.0 * floor(n / 6.0);
    float G = lerp(lerp(54.0, 72.0, step(1.5, kind) * step(kind, 2.5)), 92.0, step(kind, 0.5) + step(2.5, kind) * step(kind, 3.5));
    float2 id = floor(c * G);
    float2 bfr = frac(c * G) - float2(0.5, 0.5);
    float2 bctr = (id + float2(0.5, 0.5)) / G;
    float bh = bc_hash(id + float2(q13 * 0.37, 1.0));
    float sty = q13 - 4.0 * floor(q13 / 4.0);
    float ord = lerp(lerp((bctr.x + 0.5) * 0.62 + (bctr.y + 0.3) * 0.62 + bh * 0.08, length(bctr) * 1.6 + bh * 0.08, step(0.5, sty)), bh, step(1.5, sty));
    float lp = saturate((q32 - ord * 1.3) / 0.5);
    float fly = step(1.5, sty) * step(sty, 2.5);
    float e = lp * lp * (3.0 - 2.0 * lp);
    float dang = bc_hash(float2(q13, 7.0)) * 6.28318;
    float2 dirv = float2(cos(dang), sin(dang)) * (0.35 + 0.6 * bh) * fly;
    float2 rip = normalize(bctr + float2(0.0001, 0.0)) * q1 * 0.02 * sin(length(bctr) * 30.0 - q11 * 18.0);
    float2 pic = bc_pic(bctr + rip + lerp(-dirv * e, dirv * (1.0 - e), isn), n);
    float vis = lerp(lerp(step(lp, 0.5), 1.0 - step(0.999, lp), fly), lerp(step(0.5, lp), 1.0, fly), isn);
    float fx = lerp(abs(cos(3.14159 * lp)), 1.0, fly);
    float sw = 0.37 + 0.06 * q1;
    float sq = step(abs(bfr.x), sw * fx) * step(abs(bfr.y), sw);
    float hue = frac(bc_hash(float2(n, 3.0)) + bctr.x * 0.7 + bctr.y * 0.35 - q11 * 0.12);
    float3 bcol = bc_hsv(hue, 0.92, 0.30 + 0.70 * pic.y);
    bcol = lerp(bcol, float3(1.0, 1.0, 1.0), step(0.86, bh) * 0.6 * pic.y);
    float scan = smoothstep(0.03, 0.0, abs(c.y - (-0.32 + frac(q11 * 0.4) * 0.64)));
    bcol = bcol * (1.0 + 0.5 * scan);
    bcol = lerp(bcol, float3(1.0, 1.0, 1.0), step(0.93, bc_hash(id + float2(q20, 5.0))) * q19);
    bcol = lerp(bcol, float3(0.95, 0.12, 0.2), (1.0 - fx) * 0.6);
    return float4(bcol, pic.x * sq * vis);
}
shader_body
{
""" + C0 + """    float bgh = 0.58 + 0.36 * abs(frac(c.x * 0.35 + c.y * 0.6 + q11 * 0.06 + q13 * 0.21) * 2.0 - 1.0);
    float3 col = bc_hsv(bgh, 0.95, 0.16 + 0.06 * sin(c.x * 14.0 + q11 * 2.0));
    float2 rid = floor(c * 54.0);
    float2 rfr = frac(c * 54.0) - float2(0.5, 0.5);
    float rain = step(0.93, bc_hash(float2(rid.x, floor(rid.y * 0.25 - q11 * 6.0 + bc_hash(float2(rid.x, 3.0)) * 40.0))));
    rain *= step(abs(rfr.x), 0.37) * step(abs(rfr.y), 0.37);
    col = lerp(col, bc_hsv(bgh + 0.5, 0.9, 0.40 + 0.3 * q21), rain * 0.5);
    float4 lo = bc_layer(c, q13 - 1.0, 0.0);
    float4 ln = bc_layer(c, q13, 1.0);
    col = lerp(col, lo.xyz, lo.w);
    col = lerp(col, ln.xyz, ln.w);
    float3 prev = tex2D(sampler_main, (uv - float2(0.5, 0.5)) * 0.985 + float2(0.5, 0.5)).xyz;
    col = max(col, prev * 0.62);
    ret = col;
}
"""
    return warp, comp_k(0.8, 0.4, 0.04)


# ================================================================= 33 Slogan Towers
# Glass towers of the approved slogans turning in 3D, the rows going opposite ways. Benji: "I would like to see the
# colors change a bit more, and for another scene in there". The colours now run up each tower and round it, jump
# on every capped flash, and a snare turns one tower's colours negative; the haze behind changes colour with the
# night. Scenes: the three towers (two small ones behind a big one); a ring of seven towers seen from above,
# turning like a carousel; one huge tower close up like a combination lock, each row clicking round a notch on every beat,
# with brass bands between the rows. A new scene sweeps in from the left. kick: lit letters flare and the camera
# moves in. drop: four flashes round the rainbow.
@preset("33 Slogan Towers", nmodes=3, every=12, frame=[SLOW_MIX % "1.6"])
def p33():
    warp = H_SLOGANS + H_HASH + H_HSV + """float2 bc_cyl(float3 ro, float3 rd, float R)
{
    float a = dot(rd.xz, rd.xz);
    float b = 2.0 * dot(ro.xz, rd.xz);
    float cc = dot(ro.xz, ro.xz) - R * R;
    float disc = b * b - 4.0 * a * cc;
    float sq = sqrt(max(disc, 0.0));
    float2 t = float2(-b - sq, -b + sq) / (2.0 * a);
    return lerp(float2(-1.0, -1.0), t, step(0.0, disc));
}
float4 bc_shade(float3 p, float R, float rot, float sd, float lock)
{
    float cang = atan2(p.z, p.x) + rot;
    float uw = cang * R;
    float rh = 0.15;
    float ri = floor(p.y / rh);
    float rf = frac(p.y / rh) - 0.5;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(ri * 0.5)));
    float notch = (floor(q2) + 1.0 - q1) * 0.31 * R * dirn * (0.6 + 0.4 * bc_hash(float2(ri, 2.0)));
    float u = frac((uw + lerp(q11 * 0.14 * dirn, notch, lock) + ri * 0.21) / 0.62) - 0.5;
    float widx = ri + sd + floor(q11 / 5.0);
    widx = widx - NSLOG * floor(widx / NSLOG);
    float m = bc_slogans(float2(u, rf * 1.08), widx);
    float neg = step(0.5, q19) * step(0.6, bc_hash(float2(sd, q20)));
    float hue = frac(ri * 0.17 + sd * 0.29 + q11 * 0.09 + q10 * 0.125 + 0.10 * sin(cang * 2.0 + q11) + 0.5 * neg);
    return float4(bc_hsv(hue, 0.85, 1.0), m);
}
float3 bc_tower(float3 col, float3 o, float3 rd, float R, float H, float rot, float sd, float lock, float hue)
{
    float2 t = bc_cyl(o, rd, R);
    float3 pb = o + rd * t.y;
    float vb = step(0.0, t.y) * step(abs(pb.y), H);
    float4 sb = bc_shade(pb, R, rot, sd, lock);
    col = lerp(col, sb.xyz * 0.30, sb.w * vb * 0.85);
    float3 pf = o + rd * t.x;
    float vf = step(0.0, t.x) * step(abs(pf.y), H);
    float4 sf = bc_shade(pf, R, rot, sd, lock);
    col = lerp(col, col * 0.55 + bc_hsv(hue + 0.5, 0.7, 0.07), vf);
    col = lerp(col, sf.xyz * (0.8 + 0.5 * q1), sf.w * vf);
    col += bc_hsv(hue, 0.7, 1.0) * vf * smoothstep(0.012, 0.0, H - abs(pf.y));
    col += bc_hsv(hue + 0.5, 0.8, 1.0) * vf * smoothstep(0.85, 1.0, abs(pf.x) / R) * 0.5;
    return col;
}
shader_body
{
""" + C0 + """    float tw = saturate((q17 * 1.4 - (c.x + 0.5)) / 0.4);
""" + UV_HAZE + """    float3 tint = bc_hsv(frac(0.66 + q11 * 0.015 + q24 * 0.21 + 0.05 * q10), 0.75, 1.0);
    col = lerp(col, tint * dot(col, float3(0.3, 0.4, 0.3)) * 1.7, 0.65);
    col = col * 0.7 + bc_hsv(frac(q11 * 0.03 + 0.7), 0.8, 0.12) * smoothstep(0.6, 0.0, length(c));
    float3 bg = col;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(q10 * 0.5)));
    float tl = 0.12 * sin(q11 * 0.21);
    float zoom = 1.0 + 0.10 * q9;
    float3 rd = normalize(float3(c.x * 1.5, c.y * 1.5, 1.0));
    rd = float3(rd.x, rd.y * cos(tl) - rd.z * sin(tl), rd.y * sin(tl) + rd.z * cos(tl));
    // Each pixel draws one tower only (the nearest one it sees, in the scene it is showing), which keeps the
    // shader small enough to compile quickly. The scene change is a hard wipe from the left with a bright seam.
    float sc = lerp(q15, q14, step(0.5, tw));
    float w0 = step(abs(sc), 0.5);
    float w1 = step(abs(sc - 1.0), 0.5);
    float w2 = step(abs(sc - 2.0), 0.5);
    // ---- scene 0: the three towers (two small ones behind a big one)
    float3 ro = float3(0.0, 0.0, -1.75 / zoom);
    float tb = 100.0;
    float p0 = -1.0;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float big = step(1.5, fi);
        float3 o = ro - float3((fi * 2.0 - 1.0) * 1.15, 0.0, 0.7) * (1.0 - big);
        float2 t = bc_cyl(o, rd, lerp(0.34, 0.62, big));
        float3 p = o + rd * t.x;
        float ok = step(0.0, t.x) * step(abs(p.y), lerp(1.2, 1.6, big)) * step(t.x, tb);
        tb = lerp(tb, t.x, ok);
        p0 = lerp(p0, fi, ok);
        fi += 1.0;
    }
    float b0 = step(1.5, p0);
    float3 o0 = ro - float3((p0 * 2.0 - 1.0) * 1.15, 0.0, 0.7) * (1.0 - b0);
    // ---- scene 1: a ring of seven towers, seen from outside and above, the ring turning
    float3 ro1 = float3(0.0, -0.75, -4.4);
    float3 r1 = normalize(float3(c.x * 1.5, c.y * 1.5 + 0.17, 1.0));
    float yaw = q11 * 0.10 * dirn + q4 * 0.15;
    float tn = 100.0;
    float pick = -1.0;
    float fj = 0.0;
    for (int j = 0; j < 7; j++)
    {
        float th = fj * 0.8975979 + yaw;
        float3 o = ro1 - float3(1.55 * cos(th), 0.0, 1.55 * sin(th));
        float2 t = bc_cyl(o, r1, 0.30);
        float3 p = o + r1 * t.x;
        float ok = step(0.0, t.x) * step(abs(p.y), 1.1) * step(t.x, tn);
        tn = lerp(tn, t.x, ok);
        pick = lerp(pick, fj, ok);
        fj += 1.0;
    }
    float th1 = pick * 0.8975979 + yaw;
    float3 o1 = ro1 - float3(1.55 * cos(th1), 0.0, 1.55 * sin(th1));
    // ---- scene 2: the combination lock
    float3 ro2 = float3(0.0, 0.0, -2.6 / zoom);
    // ---- the one tower this pixel shows
    float3 To = o0 * w0 + o1 * w1 + ro2 * w2;
    float3 Tr = rd * (w0 + w2) + r1 * w1;
    float TR = lerp(0.34, 0.62, b0) * w0 + 0.30 * w1 + 1.05 * w2;
    float TH = lerp(1.2, 1.6, b0) * w0 + 1.1 * w1 + 1.6 * w2;
    float Trot = lerp(-q4 * 1.4 * dirn + p0 * 2.1, q4 * 0.9 * dirn + 4.2, b0) * w0 + (q4 * 0.8 * lerp(1.0, -1.0, frac(pick * 0.5) * 2.0) + pick) * w1 + 0.3 * sin(q11 * 0.2) * w2;
    float Tsd = lerp(p0 * 5.0, 10.0, b0) * w0 + (pick * 5.0 + 3.0) * w1 + 17.0 * w2;
    float Thue = frac(q11 * 0.1 + lerp(p0 * 0.3, 0.6, b0)) * w0 + frac(q11 * 0.1 + pick * 0.14) * w1 + frac(q11 * 0.07 + 0.2) * w2;
    float has = max(step(0.0, p0) * w0, max(step(0.0, pick) * w1, w2));
    col = lerp(bg, bc_tower(bg, To, Tr, TR, TH, Trot, Tsd, w2, Thue), has);
    float2 t2 = bc_cyl(ro2, rd, 1.05);
    float3 p2 = ro2 + rd * t2.x;
    float band = step(0.0, t2.x) * step(abs(p2.y), 1.6) * smoothstep(0.465, 0.495, abs(frac(p2.y / 0.15) - 0.5)) * w2;
    col = lerp(col, float3(0.85, 0.62, 0.22) * (0.5 + 0.5 * sin(atan2(p2.z, p2.x) * 40.0)) * (0.8 + 0.4 * q1), band);
    float seam = smoothstep(0.08, 0.0, abs(tw - 0.5)) * step(0.001, q17) * step(q17, 0.999);
    col += bc_hsv(frac(q11 * 0.2), 0.6, 1.0) * seam;
    float cmx = max(col.x, max(col.y, col.z));
    col = lerp(col, bc_hsv(frac(dot(c, float2(1.1, 0.6)) - q11 * 0.35), 0.85, cmx), step(q30, 3.5) * 0.85);
    ret = col;
}
"""
    return warp, comp_k(0.7, 0.4, 0.05)


# ================================================================= 34 Turbine Mandala
# Black, red and bone turbine rings spinning round a red triskele: the colours of a deck of cards, so every other
# ring now carries the four suits round. Benji: "needs more scenes, can we make it go more crazy, more colors, more
# transitions?" Scenes: the turbine; flying down a tunnel of turbine rings, suits and blades, each ring its own
# colour; the card wheel, twelve cards dealt round a roulette rim with a big suit in the middle that turns over on
# every snare; overdrive, the turbine folded six ways in every colour. Each new scene arrives through a different
# wipe: an iris opening from the middle, a clock hand sweeping round, or ring by ring, with a bright seam at its edge.
# kick: the rings lurch, the triskele pulses. snare: one ring turns negative. hats: the suits glint. drop: four
# flashes of rainbow and a new scene.
@preset("34 Turbine Mandala", finish="full", nmodes=4, every=10, frame=[SLOW_MIX % "1.6"])
def p34():
    warp = H_CELTIC + H_CARDS + H_ROT + H_HASH + H_HSV + """float3 bc_turb(float2 c, float hm)
{
    float2 e = float2(c.x, c.y * 1.25);
    float r = length(e);
    float a = atan2(e.y, e.x) * 0.1591549;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(q10 * 0.5)));
    float3 col = lerp(float3(0.02, 0.015, 0.015), float3(0.05, 0.0, 0.08), hm);
    float3 bone = float3(0.95, 0.93, 0.88);
    float3 cred = float3(0.88, 0.06, 0.09);
    float inv = step(0.5, q19);
    float pr = floor(bc_hash(float2(q20, 3.0)) * 5.999);
    float spokes = step(abs(frac(a * 24.0 + q11 * 0.1) - 0.5), 0.06) * step(0.06, r) * step(r, 0.42);
    col = lerp(col, lerp(bone, bc_hsv(frac(a + q11 * 0.2), 0.8, 1.0), hm), spokes * 0.2);
    float fi = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float r0 = 0.09 + fi * 0.055;
        float band = step(r0, r) * step(r, r0 + 0.038);
        float segs = 6.0 + fi * 4.0;
        float sp = (0.05 + 0.03 * fi) * lerp(1.0, -1.0, frac(fi * 0.5) * 2.0) * dirn;
        float aa = a * segs + q4 * sp * 3.0;
        float sring = step(0.5, frac(fi * 0.5));
        float pat = step(0.35 + 0.25 * bc_hash(float2(fi, floor(q2 / 4.0))), frac(aa));
        float j = floor(aa);
        float su = j - 4.0 * floor(j / 4.0);
        float2 lp = float2((frac(aa) - 0.5) * 6.28318 * (r0 + 0.019) / segs, (r0 + 0.019) - r) / 0.038;
        float gd = bc_cards(lp * 0.95, su);
        float g = smoothstep(0.45, 0.55, gd);
        float glint = smoothstep(0.05, 0.0, abs(gd - 0.5)) * step(0.8, bc_hash(float2(j + fi * 31.0, q28))) * q21;
        float red = step(0.5, su) * step(su, 2.5);
        float3 hc = bc_hsv(frac(fi * 0.17 + q11 * 0.08 + a * (1.0 + fi)), 0.9, 1.0);
        float3 suitC = lerp(lerp(bone, cred, red), hc, hm);
        float3 ringS = lerp(float3(0.03, 0.02, 0.02), suitC, g) + float3(1.0, 1.0, 1.0) * glint;
        float3 ringB = lerp(lerp(lerp(float3(0.03, 0.02, 0.02), cred, step(0.5, frac(fi * 0.5 + 0.25)) * 0.85), bone, pat), lerp(hc * 0.15, hc, pat), hm);
        float3 rc = lerp(ringB, ringS, sring);
        rc = lerp(rc, float3(1.0, 1.0, 1.0) - rc * float3(0.2, 1.0, 1.0), inv * step(abs(pr - fi), 0.5));
        float edge = smoothstep(0.003, 0.0, min(abs(r - r0), abs(r - r0 - 0.038))) * sring;
        col = lerp(col, rc, band);
        col = lerp(col, lerp(bone, hc, hm) * 0.8, edge);
        fi += 1.0;
    }
    float tri = bc_celtic(bc_rot(c, -q11 * 1.2 * dirn) / (0.15 * (1.0 + 0.10 * q1)), 0.0);
    col = lerp(col, lerp(cred, bc_hsv(frac(q11 * 0.15), 0.9, 1.0), hm), tri);
    return col;
}
shader_body
{
""" + C0 + """    float rr = length(c);
    float wt = q14 - 3.0 * floor(q14 / 3.0);
    float ord = lerp(lerp(rr * 1.75, atan2(c.y, c.x) * 0.1591549 + 0.5, step(0.5, wt)), frac(floor(rr * 18.0) * 0.618), step(1.5, wt));
    float tw = saturate((q17 * 1.5 - ord) / 0.4);
""" + MODEW_AT(4, "tw") + """    float dirn = lerp(1.0, -1.0, step(0.5, frac(q10 * 0.5)));
    float3 bone = float3(0.95, 0.93, 0.88);
    float3 cred = float3(0.88, 0.06, 0.09);
    // ---- scene 0: the turbine
    float3 s0 = bc_turb(c, 0.0);
    // ---- scene 1: the tunnel of rings
    float2 et = float2(c.x, c.y * 1.25);
    float rt = length(et) + 0.0001;
    float zt = -log(rt) * 2.2 + q4 * 1.1;
    float ri = floor(zt);
    float rf = frac(zt);
    float rdir = lerp(1.0, -1.0, step(0.5, frac(ri * 0.5)));
    float at = atan2(et.y, et.x) * 0.1591549 * 12.0 + ri * 0.37 + q11 * 0.25 * rdir * dirn;
    float tj = floor(at);
    float tsu = tj - 4.0 * floor(tj / 4.0);
    float tg = smoothstep(0.45, 0.55, bc_cards(float2(frac(at) - 0.5, 0.5 - rf) * 1.2, tsu));
    float tred = step(0.5, tsu) * step(tsu, 2.5);
    float3 rh = bc_hsv(frac(ri * 0.13 + q11 * 0.04 + q24 * 0.3), 0.9, 1.0);
    float kind = ri - 3.0 * floor(ri / 3.0);
    float blade = step(0.45, frac(at * 2.0 + rdir * q4 * 0.5));
    float3 tA = lerp(float3(0.03, 0.02, 0.02), lerp(bone, cred, tred), tg);
    float3 tB = lerp(lerp(float3(0.03, 0.02, 0.02), cred, 0.85), bone, blade);
    float3 tC = lerp(rh * 0.12, rh, blade);
    float3 s1 = lerp(lerp(tA, tB, step(0.5, kind)), tC, step(1.5, kind));
    s1 *= smoothstep(0.08, 0.35, rf) * smoothstep(1.0, 0.9, rf) * 0.25 + 0.75;
    s1 *= smoothstep(0.0, 0.16, rt);
    s1 += cred * bc_celtic(bc_rot(c, q11 * 1.5) / (0.07 * (1.0 + 0.15 * q1)), 0.0);
    // ---- scene 2: the card wheel
    float rot = q4 * 0.5 * dirn + q11 * 0.12;
    float aw = atan2(c.y, c.x) + rot;
    float sec = floor(aw / 0.5235988 + 0.5);
    float thc = sec * 0.5235988 - rot;
    float2 lc = bc_rot(c - 0.30 * float2(cos(thc), sin(thc)), -thc - 1.5708);
    float scs = sec - 12.0 * floor(sec / 12.0);
    float csu = scs - 4.0 * floor(scs / 4.0);
    float card = smoothstep(0.47, 0.53, bc_cards(lc / 0.19, 4.0));
    float pip = smoothstep(0.46, 0.54, bc_cards(lc / 0.085, csu));
    float lett = smoothstep(0.46, 0.54, bc_cards((lc - float2(-0.034, -0.050)) / 0.05, 5.0 + scs - 4.0 * floor(scs / 4.0)));
    float cr2 = step(0.5, csu) * step(csu, 2.5);
    float rr2 = length(c);
    float3 s2 = lerp(float3(0.0, 0.10, 0.05), float3(0.0, 0.05, 0.03), smoothstep(0.1, 0.5, rr2));
    float rim = step(0.40, rr2) * step(rr2, 0.47);
    float pocket = step(0.5, frac((atan2(c.y, c.x) - rot * 0.6) * 0.1591549 * 36.0));
    s2 = lerp(s2, lerp(float3(0.04, 0.03, 0.03), cred, pocket), rim);
    s2 = lerp(s2, float3(0.85, 0.62, 0.22) * (0.7 + 0.5 * q1), smoothstep(0.004, 0.0, min(abs(rr2 - 0.40), abs(rr2 - 0.47))));
    float3 ink = lerp(float3(0.06, 0.05, 0.05), cred, cr2);
    float3 cardc = lerp(bone * (0.85 + 0.25 * q1), ink, max(pip, lett));
    s2 = lerp(s2, cardc, card);
    s2 = lerp(s2, float3(0.05, 0.04, 0.04), smoothstep(0.03, 0.0, abs(bc_cards(lc / 0.19, 4.0) - 0.5)) * 0.5);
    float fph = saturate(1.0 - q19);
    float bsu = q20 - lerp(1.0, 0.0, step(0.5, fph));
    bsu = bsu - 4.0 * floor(bsu / 4.0);
    float bfx = max(abs(cos(3.14159 * fph)), 0.02);
    float big = smoothstep(0.46, 0.54, bc_cards(float2(c.x / bfx, c.y) / (0.30 * (1.0 + 0.06 * q1)), bsu));
    s2 = lerp(s2, lerp(float3(0.95, 0.93, 0.88), cred, step(0.5, bsu) * step(bsu, 2.5)), big * step(rr2, 0.20));
    // ---- scene 3: overdrive, six ways
    float ka = atan2(c.y, c.x) + q11 * 0.15 * dirn;
    float ks = ka - 1.0471976 * floor(ka / 1.0471976);
    ks = abs(ks - 0.5235988);
    float2 kc = float2(cos(ks), sin(ks)) * rr * (1.15 + 0.1 * sin(q11 * 0.4));
    float3 s3 = bc_turb(kc, 1.0);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float seam = smoothstep(0.12, 0.0, abs(tw - 0.5)) * step(0.001, q17) * step(q17, 0.999);
    col = lerp(col, lerp(bone, cred, step(0.5, frac(q14 * 0.5))), seam * 0.8);
    float cmx = max(col.x, max(col.y, col.z));
    col = lerp(col, bc_hsv(frac(dot(c, float2(1.1, 0.6)) - q11 * 0.35), 0.85, cmx), step(q30, 3.5) * 0.85);
    ret = col;
}
"""
    return warp, comp_k(0.45, 0.6, 0.06)


# ================================================================= 35 Liquid Mosh
# A red and cyan liquid glitch collage: everything printed into it melts and drags away. Benji: "needs the same
# treatment" as Turbine Mandala (more scenes, crazier, more colours, more transitions). Each scene is its own
# flow, palette, things printed in and symmetry, and the melt itself carries one into the next: the original
# (cyan sky, pink blobs, red cut-outs of the fashion photographs, glitch panels); acid, rainbow bands swirling
# round and inward, the slogans melting through, folded six ways; datamosh, the picture dragged in blocks that
# change direction on every flash, neon green and magenta, the puca's animals; and the drip, gold, purple and teal
# running down, folded four ways. kick: figures print crisp, the picture punches. snare: blocks of the picture
# refresh. hats: flecks. drop: a new scene.
@preset("35 Liquid Mosh", nmodes=4, every=12)
def p35():
    warp = H_HASH + H_HSV + H_ROT + H_SLOGANS + H_PUCA + H_FASHION + """shader_body
{
""" + C0 + MODEW(4) + """    float2 fn = tex2D(sampler_noise_hq, uv * 0.45 + float2(q11 * 0.012, -q11 * 0.008)).xy - float2(0.5, 0.5);
    float2 bl = floor(uv * float2(12.0, 8.0));
    float bh = bc_hash(bl + float2(floor(q11 * 3.0), 0.0));
    float2 drag = (float2(bc_hash(bl + float2(1.0, 0.0)), bc_hash(bl + float2(0.0, 1.0))) - float2(0.5, 0.5)) * 0.012 * step(0.86, bh);
    float2 f0 = fn * 0.006 + drag + float2(0.0, 0.0016);
    float2 src1 = bc_rot(c, -(0.010 + 0.010 * q1)) * 0.994;
    float2 f1 = uv - (src1 / aspect.xy + float2(0.5, 0.5)) + fn * 0.003;
    float2 mb = floor(uv * float2(16.0, 9.0));
    float2 f2 = (float2(bc_hash(mb + float2(q10, 0.0)), bc_hash(mb + float2(q10, 7.0))) - float2(0.5, 0.5)) * 0.016 * (0.4 + q22);
    float2 f3 = float2(0.0025 * sin(uv.y * 24.0 + q11 * 2.0) + fn.x * 0.002, 0.0045 * (0.6 + fn.y));
    float3 prev = tex2D(sampler_main, uv - (f0 * m0 + f1 * m1 + f2 * m2 + f3 * m3)).xyz;
    float sky = smoothstep(-0.3, 0.3, c.y + 0.1 * sin(c.x * 6.0 + q11 * 0.3));
    float blob = smoothstep(0.55, 0.60, tex2D(sampler_noise_hq, uv * 1.4 + float2(q11 * 0.04, q11 * 0.03)).x);
    float3 p0 = lerp(lerp(float3(0.55, 0.95, 1.0), float3(0.05, 0.55, 0.70), sky), lerp(float3(0.95, 0.05, 0.25), float3(1.0, 0.25, 0.65), fn.x + 0.5), blob);
    float3 p1 = bc_hsv(frac(length(c) * 1.5 - q11 * 0.12 + fn.x * 0.8 + blob * 0.3), 0.85, 0.9);
    float3 p2 = lerp(lerp(float3(0.05, 0.02, 0.08), float3(0.10, 1.0, 0.35), blob), float3(1.0, 0.10, 0.80), step(0.62, fn.y + 0.5));
    float3 p3 = lerp(lerp(float3(0.30, 0.05, 0.45), float3(0.0, 0.55, 0.55), sky), float3(1.0, 0.75, 0.20), blob);
    float3 paint = p0 * m0 + p1 * m1 + p2 * m2 + p3 * m3;
    float pick = floor(q10 * 0.5);
    float2 sp = c / 0.42;
    float fsh = pick - 6.0 * floor(pick / 6.0);
    float vfa = bc_fashion(sp * 1.05, fsh + 2.0 * step(2.5, fsh));
    float van = bc_puca(sp, pick - 8.0 * floor(pick / 8.0));
    float wi = pick * 3.0 + floor(q12 * 40.0);
    wi = wi - NSLOG * floor(wi / NSLOG);
    float vsl = step(0.45, bc_slogans(c / float2(0.95, 0.24), wi));
    float alt = step(0.5, frac(q10 * 0.25));
    float fm0 = step(0.15, lerp(vfa, van, alt));
    float ft0 = saturate((lerp(vfa, van, alt) - 0.25) / 0.75);
    float fm = fm0 * m0 + vsl * m1 + step(0.15, van) * m2 + step(0.15, lerp(van, vfa, alt)) * m3;
    float ft = ft0 * m0 + 1.0 * m1 + saturate((van - 0.25) / 0.75) * m2 + saturate((lerp(van, vfa, alt) - 0.25) / 0.75) * m3;
    float3 fc0 = lerp(float3(0.45, 0.0, 0.06), float3(1.0, 0.45, 0.55), ft);
    float3 fc1 = bc_hsv(frac(length(c) * 1.5 - q11 * 0.12 + 0.5), 0.9, 1.0);
    float3 fc2 = lerp(float3(0.0, 0.0, 0.0), float3(0.9, 1.0, 0.9), ft);
    float3 fc3 = lerp(float3(0.15, 0.0, 0.25), float3(1.0, 0.85, 0.35), ft);
    float3 figc = fc0 * m0 + fc1 * m1 + fc2 * m2 + fc3 * m3;
    paint = lerp(paint, figc, fm);
    float fleck = step(0.996, bc_hash(floor(c * 180.0) + float2(q28, 2.0))) * q21;
    paint = lerp(paint, float3(1.0, 1.0, 1.0), fleck);
    float refresh = step(0.55, bc_hash(bl + float2(q10, 5.0))) * step(0.5, q9);
    float panel = step(0.93, bc_hash(bl + float2(q10, 9.0))) * step(0.5, q9);
    float k = 0.035 + 0.25 * fm * q9 + refresh * 0.85 + fleck;
    float3 col = lerp(prev, paint, saturate(k));
    float3 pc = float3(0.95, 0.05, 0.12) * m0 + float3(1.0, 1.0, 1.0) * m1 + float3(0.1, 1.0, 0.35) * m2 + float3(1.0, 0.75, 0.2) * m3;
    col = lerp(col, pc, panel);
    ret = col;
}
"""
    comp = """shader_body
{
""" + MODEW(4) + """    float2 kq = (uv - float2(0.5, 0.5)) * aspect.xy;
    kq = kq / (1.0 + 0.04 * q1);
    float kr = length(kq);
    float ka = atan2(kq.y, kq.x) + q11 * 0.1;
    float kf = ka - 1.0471976 * floor(ka / 1.0471976);
    kf = abs(kf - 0.5235988);
    kq = kq * (m0 + m2) + float2(cos(kf), sin(kf)) * kr * m1 + abs(kq) * m3;
    uv = kq / aspect.xy + float2(0.5, 0.5);
""" + COMP_POST.replace("GLOW", "0.35") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.4 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

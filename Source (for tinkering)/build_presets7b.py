"""Bog Couture Vol. 8 'Thirty More', part B: home, toys and machines (presets 95-104).

Same pattern as Vol. 7 (build_presets6.py, which this builds on): every preset is several scenes; modes() moves
to another scene every dozen or so capped flashes and on every drop; MODEW(n) gives each scene's weight in the
shader (q14 scene, q15 previous scene, q16 eased mix). q13, q17, q18, q31 and q32 are free for counters.
Run with part of a preset's name to build just that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k
pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases

V7.PRESETS.clear()

# ---- the rough-up after the Denon test: same helpers as build_presets7a.py (C0R, rough_tail, comp_tape)
from build_presets7a import C0R, rough_tail, comp_tape  # noqa: E402
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE  # noqa: E402
V7.PRESETS.clear()                    # this file builds only its own presets


# ================================================================= 95 Lava Lamp
# Bog butter, slowly. The lava lamp from the Good Room: a glass bottle on a spun-metal base, wax rising and
# sinking in warm liquid. Modes: one lamp; three in a row, each its own colour; inside the lamp, the wax
# filling the screen; and GROOVY, with the wax showing through the letters. This is the calm one.
# kick: the wax swells a little. snare: one blob is nudged sideways. hats: small bubbles glint.
# drop: new colours, and everything rises at once.
@preset("95 Lava Lamp", nmodes=4, every=14, init=["lv=0;"], frame=["lv=lv+(0.10+0.12*energy+0.25*flash+1.2*drop)*dt; q31=lv;"])
def p95():
    warp = H_W13 + H_HASH + H_HSV + H_ROT + """float bc_wax(float2 l, float seed, float sx, float sy, float rs)
{
    float f = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float h = bc_hash(float2(fi, seed));
        float h2 = bc_hash(float2(seed, fi + 9.0));
        float ph = q31 * (0.5 + 0.9 * h) + h2 * 6.2832;
        float2 bp = float2(sx * sin(ph * 0.63 + fi) + sx * 0.5 * q19 * (q27 - 0.5) * step(4.5, fi), -0.08 * step(rs, 1.5) + sy * sin(ph));
        float r = (0.045 + 0.045 * h2) * rs * (1.0 + 0.10 * q1);
        float2 d = l - bp;
        f += r * r / (dot(d, d) + 0.0004);
        fi += 1.0;
    }
    return f;
}
float4 bc_lamp(float2 l, float seed, float hue)
{
    float hw = lerp(0.085, 0.185, smoothstep(-0.50, 0.12, l.y)) - 0.03 * smoothstep(0.12, 0.30, l.y);
    float glass = step(abs(l.x), hw) * step(-0.50, l.y) * step(l.y, 0.30);
    float f = bc_wax(l, seed, 0.085, 0.34, 1.0) + 1.4 * smoothstep(0.20, 0.30, l.y) + 0.8 * smoothstep(-0.41, -0.50, l.y);
    float3 liquid = bc_hsv(hue + 0.55, 0.8, 0.34) * (0.55 + 0.75 * smoothstep(-0.5, 0.3, l.y));
    float3 waxc = bc_hsv(hue, 0.85, 1.0) * (0.72 + 0.28 * smoothstep(1.0, 2.5, f)) * (0.75 + 0.35 * smoothstep(-0.5, 0.3, l.y));
    float3 col = lerp(liquid, waxc, smoothstep(0.92, 1.08, f));
    col += float3(1.0, 1.0, 1.0) * step(0.9975, bc_hash(floor(l * 110.0) + float2(0.0, floor(q31 * 14.0) + q28))) * (0.35 + 0.65 * q21);
    col += float3(1.0, 1.0, 1.0) * 0.22 * smoothstep(0.016, 0.0, abs(l.x + hw * 0.58));
    col *= 0.80 + 0.20 * smoothstep(hw, hw * 0.75, abs(l.x));
    float t = (l.y - 0.30) / 0.22;
    float bw = lerp(0.155, 0.20, t) - 0.07 * sin(saturate(t) * 3.14159);
    float base = step(abs(l.x), bw) * step(0.30, l.y) * step(l.y, 0.52);
    float cap = step(abs(l.x), 0.078) * step(-0.585, l.y) * step(l.y, -0.50);
    float3 metal = float3(0.62, 0.62, 0.68) * (0.30 + 0.70 * (0.5 + 0.5 * cos(l.x / 0.2 * 9.0))) * (0.85 + 0.15 * step(0.5, frac(l.y * 40.0)));
    col = lerp(col, metal, saturate(base + cap));
    return float4(col, saturate(glass + base + cap));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.04 + q24 * 0.19);
    float3 room = float3(0.12, 0.07, 0.10) * (0.75 + 0.25 * step(0.5, frac(c.x * 11.0))) * (0.8 + 0.3 * tex2D(sampler_noise_hq, c * 1.5).x);
    room = lerp(room, float3(0.20, 0.11, 0.05) * (0.8 + 0.4 * tex2D(sampler_noise_hq, float2(c.x * 0.4, c.y * 6.0)).x), step(0.25, c.y));
    float2 l0 = (c - float2(0.0, 0.02)) / 0.48;
    float4 a = bc_lamp(l0, 1.0, hb);
    float3 one = room + bc_hsv(hb, 0.8, 1.0) * 0.30 * smoothstep(0.75, 0.0, length(l0 - float2(0.0, -0.05)));
    one = lerp(one, a.xyz, a.w);
    float kx = clamp(floor((c.x + 0.45) / 0.30), 0.0, 2.0);
    float2 l1 = (c - float2(-0.30 + 0.30 * kx, 0.05)) / 0.40;
    float4 b = bc_lamp(l1, 3.0 + kx * 5.0, hb + 0.33 * kx);
    float3 three = room + bc_hsv(hb + 0.33 * kx, 0.8, 1.0) * 0.26 * smoothstep(0.65, 0.0, length(l1 - float2(0.0, -0.05)));
    three = lerp(three, b.xyz, b.w);
    float fw = bc_wax(c * 1.15, 7.0, 0.40, 0.26, 2.3);
    float3 liquid = bc_hsv(hb + 0.55, 0.8, 0.34) * (0.65 + 1.0 * (c.y + 0.28));
    float3 waxc = bc_hsv(hb, 0.85, 1.0) * (0.72 + 0.28 * smoothstep(1.0, 2.5, fw));
    float3 inside = lerp(liquid, waxc, smoothstep(0.92, 1.08, fw));
    inside += float3(1.0, 1.0, 1.0) * step(0.9985, bc_hash(floor(c * 160.0) + float2(0.0, floor(q31 * 14.0) + q28))) * (0.3 + 0.7 * q21);
    float2 gp = c / (float2(0.94, 0.235) * (1.0 + 0.03 * q1));
    float gm = bc_words13(gp, 8.0);
    float gs = bc_words13(gp + float2(-0.010, -0.045), 8.0);
    float rings = floor(length(c * float2(1.0, 1.5)) * 10.0 - q31 * 0.6);
    float3 back = bc_hsv(hb + 0.30 + 0.07 * rings, 0.55, 0.42 + 0.12 * step(0.5, frac(rings * 0.5)));
    float3 groovy = lerp(back, float3(0.05, 0.02, 0.06), smoothstep(0.1, 0.6, gs));
    groovy = lerp(groovy, inside * 1.1, smoothstep(0.35, 0.65, gm));
    ret = one * m0 + three * m1 + inside * m2 + groovy * m3;
}
"""
    return warp, comp_k(0.75, 0.45, 0.02)


# ================================================================= 96 Plasma Ball
# The plasma ball on the Good Room sideboard: violet tendrils wandering from the electrode to the glass.
# Modes: the ball on its base, on a doily; close up on the electrode; someone touching the glass, the tendrils
# gathering into one thick beam at the fingertip; and from inside the ball, DO NOT TOUCH THE GLASS.
# kick: the fingertip moves (every second kick) and the electrode pulses. snare: a stray fork.
# hats: every tendril flickers on its own. drop: a discharge, thicker and a new colour.
@preset("96 Plasma Ball", nmodes=4, every=12, init=["pl=0;"], frame=["pl=pl+(0.6+0.8*energy+1.5*flash)*dt; q31=pl;"])
def p96():
    warp = H_W13 + H_HASH + H_HSV + H_ROT + """float bc_tendrils(float2 p, float R, float touch, float ta)
{
    float r = length(p);
    float a = atan2(p.y, p.x);
    float rn = r / R;
    float acc = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 8; i++)
    {
        float h = bc_hash(float2(fi, 3.0));
        float first = step(fi, 0.5);
        float stray = step(6.5, fi);
        float dir = fi * 0.8976 + 1.3 * sin(q31 * (0.23 + 0.21 * h) + fi * 2.1);
        dir = lerp(dir, ta, touch * first);
        dir = lerp(dir, q27 * 6.2832, stray);
        float wig = (0.22 * sin(rn * 9.0 - q31 * 2.3 + fi * 1.7) + 0.10 * sin(rn * 23.0 + q31 * 5.1 + fi)) * rn * (1.0 - 0.7 * touch * first);
        float da = abs(frac((a - dir - wig) * 0.1591549 + 0.5) - 0.5) * 6.2832;
        float d = da * r;
        float flick = 0.55 + 0.45 * bc_hash(float2(fi, q28 + floor(q31 * 9.0)));
        float thick = (0.0030 + 0.0060 * touch * first) * (1.0 + 0.6 * q23) * R / 0.21;
        float w = lerp(lerp(1.0, 0.35, touch * (1.0 - first)), q19, stray);
        acc += thick / (d + thick * 0.6) * flick * w * 0.5;
        fi += 1.0;
    }
    return acc * (1.0 + 1.6 * smoothstep(0.82, 1.0, rn)) * smoothstep(1.0, 0.97, rn);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.76 + q24 * 0.23);
    float R = m0 * 0.20 + m1 * 0.50 + m2 * 0.235 + m3 * 0.95;
    float2 ctr = m0 * float2(0.0, -0.045) + m1 * float2(0.0, 0.03) + m2 * float2(-0.07, -0.01);
    float2 p = c - ctr;
    float r = length(p);
    float ta = (bc_hash(float2(floor(q2 * 0.5), 4.0)) - 0.5) * 1.7;
    float3 col = float3(0.05, 0.03, 0.06) * (0.8 + 0.3 * step(0.5, frac(c.x * 11.0))) + bc_hsv(hb, 0.7, 1.0) * 0.10 * smoothstep(R * 3.2, R, r);
    float show = saturate(m0 + m2);
    float2 dq = (c - ctr - float2(0.0, R * 1.52)) / float2(R * 1.35, R * 0.20);
    float dr = length(dq);
    float lace = step(dr, 1.0) * (0.45 + 0.35 * step(0.5, frac(atan2(dq.y, dq.x) * 3.82)) * step(0.72, dr) + 0.2 * step(0.5, frac(dr * 6.0)));
    col = lerp(col, float3(0.85, 0.82, 0.75) * lace * (0.5 + 0.5 * bc_hsv(hb, 0.5, 1.0)), step(dr, 1.0) * show * 0.9);
    float by = (p.y - R * 0.84) / (R * 0.70);
    float bw = R * lerp(0.42, 0.70, saturate(by));
    float base = step(abs(p.x), bw) * step(0.0, by) * step(by, 1.0);
    col = lerp(col, float3(0.07, 0.07, 0.09) * (0.5 + 1.2 * smoothstep(bw, 0.0, abs(p.x + bw * 0.4))), base * show);
    float inball = step(r, R);
    float acc = bc_tendrils(p, R, m2, ta);
    float3 glow = bc_hsv(hb, 0.75, 1.0) * saturate(acc * 0.7) + float3(1.0, 0.9, 1.0) * saturate(acc - 0.85) * 0.9;
    float3 ball = bc_hsv(hb + 0.05, 0.7, 0.07) + glow;
    float core = smoothstep(R * 0.085 * (1.0 + 0.35 * q1), R * 0.05, r);
    ball = lerp(ball, float3(1.0, 0.92, 1.0), core);
    ball = lerp(ball, float3(0.02, 0.02, 0.03), step(abs(p.x), R * 0.012) * step(R * 0.07, p.y) * (1.0 - m3));
    ball += float3(1.0, 1.0, 1.0) * 0.16 * smoothstep(R * 0.30, 0.0, length(p - float2(-0.45, -0.50) * R));
    col = lerp(col, ball, inball);
    col += bc_hsv(hb, 0.5, 1.0) * smoothstep(R * 0.035, 0.0, abs(r - R)) * (0.35 + 0.65 * q23);
    float2 tp = ctr + float2(cos(ta), sin(ta)) * R;
    float2 fd = bc_rot(c - tp, -ta);
    float finger = step(length(float2(max(fd.x - 0.03, 0.0) * step(fd.x, 0.6), fd.y)), 0.030) * step(0.0, fd.x + 0.03) * step(fd.x, 0.6) * step(R, r);
    col = lerp(col, float3(0.10, 0.06, 0.07) + bc_hsv(hb, 0.6, 1.0) * 0.8 * smoothstep(0.10, 0.0, length(c - tp)), finger * m2);
    float tw = lerp(0.46, 0.92, m3);
    float txt = bc_words13((c - float2(0.0, lerp(0.248, 0.215, m3))) / float2(tw, tw * 0.25), 7.0);
    col = lerp(col, lerp(float3(0.95, 0.85, 0.3), float3(1.0, 1.0, 1.0), m3), txt * saturate(m0 + m3));
    ret = col;
}
"""
    return warp, comp_k(0.85, 0.4, 0.02)


# ================================================================= 97 Magic Eye
# A real autostereogram: a strip of random dots repeated across the screen, each repeat shifted by the depth of
# a hidden shape, so the shape stands out of the dots if you let your eyes go slack (or line up the two guide
# dots at the top until you see three). Modes hide a teapot and a mink, both from photographs, a triskele, and
# KILKENNY. The shape turns and bobs so it keeps catching the eye.
# kick: the shape pulses in depth. snare: the dots change colour. hats: a few dots sparkle.
# drop: the cheat, the hidden shape shown plainly for a second.
@preset("97 Magic Eye", nmodes=4, every=14, init=["me=0;"], frame=["me=me+(0.05+0.08*energy)*dt; q31=me;"])
def p97():
    warp = H_TRACE + H_W9 + H_W13 + H_HASH + H_HSV + H_ROT + sdf_fn("celtic") + """float bc_depth(float2 p, float w01, float tcell, float w2, float w3)
{
    float2 q = bc_rot(p - float2(0.0, 0.012 * sin(q31 * 5.0)), 0.14 * sin(q31 * 2.0));
    float v = bc_trace(q / 0.45, tcell);
    float dtr = step(0.12, v) * (0.55 + 0.45 * saturate((v - 0.25) / 0.75));
    float dk = saturate((bc_celtic(bc_rot(p, q31 * 0.8) / 0.48, 0.0) - 0.46) * 9.0);
    float dw = bc_words9(p / float2(0.84, 0.21), 14.0);
    return saturate(dtr * w01 + dk * w2 + dw * w3) * (0.82 + 0.18 * q1);
}
shader_body
{
""" + C0 + MODEW(4) + """    float w01 = saturate(m0 + m1);
    float tcell = lerp(2.0, 1.0, step(0.5, m1));
    float P = 0.105;
    float x = c.x;
    for (int i = 0; i < 13; i++)
    {
        float go = step(-0.5, x);
        x -= go * P * (1.0 - 0.24 * bc_depth(float2(x, c.y), w01, tcell, m2, m3));
    }
    float2 g = float2((x + 0.5 + P) / P * 26.0, c.y / P * 26.0 + q31 * 4.0);
    float2 id = floor(g) + float2(q24 * 7.0, 0.0);
    float h1 = bc_hash(id);
    float h2 = bc_hash(id + float2(3.0, 17.0));
    float2 g2 = floor(g / 3.0);
    float big = bc_hash(g2 + float2(q24 * 3.0, 5.0));
    float3 col = bc_hsv(h1 * 0.5 + big * 0.5 + q20 * 0.13, 0.80, 0.25 + 0.75 * h2 * (0.55 + 0.45 * big));
    col += float3(1.0, 1.0, 1.0) * step(0.975, bc_hash(id + float2(q28, 2.0))) * q21 * 0.6;
    float d0 = bc_depth(c, w01, tcell, m2, m3);
    float rev = saturate(q23 * 1.5 - 0.2);
    float3 plain = lerp(col * 0.22, bc_hsv(frac(q24 * 0.21 + 0.1), 0.55, 1.0) * (0.45 + 0.55 * d0), step(0.04, d0));
    col = lerp(col, plain, rev);
    float2 gd = float2(abs(c.x) - P * 0.5, c.y + 0.248);
    col = lerp(col, float3(1.0, 1.0, 1.0), smoothstep(0.016, 0.013, length(gd)));
    col = lerp(col, float3(0.0, 0.0, 0.0), smoothstep(0.010, 0.008, length(gd)));
    col = lerp(col, float3(0.0, 0.0, 0.0), step(0.236, c.y));
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words13((c - float2(0.0, 0.258)) / float2(0.34, 0.085), 6.0));
    ret = col;
}
"""
    return warp, comp_k(0.0, 0.0, 0.0)


# ================================================================= 98 Pocket Sheep
# The egg-shaped pixel pet of 1997, except it is a sheep: a real sheep (from a photograph) reduced to a
# 40 x 24 LCD, walking the screen and hopping on the kick. Modes: the egg on its keyring, three buttons and
# all; the LCD close up; feeding time, FEED ME SPUDS crawling across and a spud landing on every snare; and
# the status screen, the sheep's face, three hunger hearts and its heart rate, 200.
# kick: it hops, and the left button is pressed. snare: the middle button, and a spud. hats: the right button.
# drop: sheep disco, three of them hopping under a coloured backlight until the fourth flash.
@preset("98 Pocket Sheep", nmodes=4, every=12)
def p98():
    warp = H_TRACE2 + H_W11 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float bc_gly(float2 px, float2 ctr, float sz, float idx)
{
    float2 p = (px - ctr) / sz;
    float d = 0.3 / sz;
    float g = max(max(bc_glyphs(p + float2(d, d), idx), bc_glyphs(p + float2(-d, d), idx)), max(bc_glyphs(p + float2(d, -d), idx), bc_glyphs(p + float2(-d, -d), idx)));
    return step(0.45, g);
}
float bc_lcd(float2 lp, float sB, float sC, float disco)
{
    float2 id = floor(lp * float2(40.0, 24.0));
    float2 px = id + float2(0.5, 0.5);
    float inb = step(0.0, lp.x) * step(lp.x, 1.0) * step(0.0, lp.y) * step(lp.y, 1.0);
    float tri = clamp(floor(px.x / 13.34), 0.0, 2.0);
    float2 sc = lerp(float2(20.0 + 8.0 * sin(q2 * 0.4), 12.0), float2(20.0, 15.5), sB);
    float ssz = lerp(23.0, 14.0, sB);
    sc = lerp(sc, float2(8.5, 13.0), sC);
    ssz = lerp(ssz, 16.0, sC);
    sc = lerp(sc, float2(6.67 + 13.34 * tri, 13.5), disco);
    ssz = lerp(ssz, 13.0, disco);
    float cell = 0.0;
    sc.y -= floor(q1 * 3.0 + 0.3) * lerp(1.0, step(0.5, frac((tri + q2) * 0.5)) * 2.0, disco);
    float flip = lerp(1.0, -1.0, step(cos(q2 * 0.4), 0.0) * (1.0 - sC) * (1.0 - disco));
    float2 sp = (px - sc) / ssz * float2(flip, 1.0);
    float v = bc_trace2(sp, cell);
    float sil = step(0.12, v);
    float tone = saturate((v - 0.25) / 0.75);
    float on = sil;
    on = max(on, step(abs(id.y - 22.0), 0.25));
    float note = bc_gly(px, float2(35.0, 5.0 - floor(q21 * 2.5)), 8.0, 59.0);
    on = max(on, note * (1.0 - sB) * (1.0 - sC) * (1.0 - disco));
    float mx = frac((px.x + floor(q11 * 14.0)) / 130.0) * 130.0 / 102.0;
    float mt = bc_words11(float2(mx - 0.5, (px.y - 7.5) / 25.5), 6.0) * step(mx, 1.0);
    float2 sd = px - float2(sc.x + 6.0, 11.0 + 5.0 * (1.0 - q19));
    float spud = step(length(sd * float2(0.7, 1.0)), 1.7) * step(0.1, q19);
    on = max(on, max(step(0.45, mt), spud) * sB * (1.0 - disco));
    float hk = clamp(floor((px.x - 17.0) / 8.0), 0.0, 2.0);
    float cyc = floor(q2 / 8.0);
    float fill = 3.0 - (cyc - 3.0 * floor(cyc / 3.0));
    float hg = bc_gly(px, float2(21.0 + 8.0 * hk, 6.5), 8.5 + 1.0 * q1, 57.0);
    float dg = bc_gly(px, float2(21.0 + 8.0 * hk, 16.5), 10.0, 2.0 * step(hk, 0.5));
    on = max(on, max(hg * lerp(step(0.5, frac((id.x + id.y) * 0.5)), 1.0, step(hk + 0.5, fill)), dg) * sC * (1.0 - disco));
    return on * inb;
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.86 + q24 * 0.27);
    float z = saturate(m1 + m2 + m3);
    float disco = step(q30, 3.5);
    float es = lerp(1.0, 3.52, z);
    float2 e = (c - float2(0.0, lerp(0.0, 0.07, z))) / es;
    float2 st = bc_rot(c, 0.6) * 14.0 + float2(q11 * 0.4, 0.0);
    float3 col = lerp(bc_hsv(hb + 0.45, 0.30, 0.95), bc_hsv(hb + 0.55, 0.40, 0.85), step(0.5, frac(st.x)));
    col = lerp(col, bc_hsv(hb + 0.2 + bc_hash(floor(st * 0.5)), 0.6, 1.0), step(length(frac(st * 0.5) - float2(0.5, 0.5)), 0.16) * step(0.6, bc_hash(floor(st * 0.5) + float2(3.0, 1.0))));
    float2 eg = float2(e.x / (0.185 + 0.10 * e.y), e.y / 0.250);
    float egd = dot(eg, eg);
    float3 shell = bc_hsv(hb, 0.72, 0.98) * (0.72 + 0.28 * (1.0 - egd)) + float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(e * 260.0))) * 0.5;
    shell += float3(1.0, 1.0, 1.0) * 0.35 * smoothstep(0.05, 0.0, length((e - float2(-0.08, -0.15)) * float2(1.0, 2.2)));
    col = lerp(col, float3(0.0, 0.0, 0.0), 0.30 * smoothstep(1.25, 0.9, dot(eg - float2(0.06, -0.05), eg - float2(0.06, -0.05))));
    col = lerp(col, shell, step(egd, 1.0));
    float ring = smoothstep(0.006, 0.003, abs(length(e - float2(0.0, -0.268)) - 0.020));
    col = lerp(col, float3(0.75, 0.76, 0.80), ring);
    float2 bz = abs(e - float2(0.0, -0.022)) - float2(0.128, 0.080);
    col = lerp(col, bc_hsv(hb, 0.75, 0.55), step(length(max(bz, float2(0.0, 0.0))), 0.022));
    float bk = clamp(floor((e.x + 0.105) / 0.07), 0.0, 2.0);
    float press = lerp(lerp(q1, q19, step(0.5, bk)), q21, step(1.5, bk));
    float bd = length(e - float2(-0.07 + 0.07 * bk, 0.138));
    col = lerp(col, float3(0.0, 0.0, 0.0), 0.35 * step(length(e - float2(-0.065 + 0.07 * bk, 0.143)), 0.021));
    col = lerp(col, float3(1.0, 0.93, 0.35) * (1.0 - 0.35 * saturate(press)), step(bd, 0.019));
    float2 lp = (e - float2(0.0, -0.022)) / float2(0.25, 0.15) + float2(0.5, 0.5);
    float inl = step(0.0, lp.x) * step(lp.x, 1.0) * step(0.0, lp.y) * step(lp.y, 1.0);
    float on = bc_lcd(lp, step(0.5, m2), step(0.5, m3), disco);
    float2 gf = frac(lp * float2(40.0, 24.0));
    float cellm = step(0.10, gf.x) * step(0.10, gf.y);
    float3 back = float3(0.60, 0.68, 0.52);
    float3 dz = bc_hsv(q11 * 0.35, 0.55, 1.0);
    back = lerp(back, dz * (0.62 / dot(dz, float3(0.30, 0.55, 0.15))), disco);
    float3 lcd = lerp(back * (0.94 + 0.06 * cellm), float3(0.10, 0.14, 0.10), on * cellm * 0.93);
    lcd *= 0.90 + 0.10 * smoothstep(0.0, 0.08, min(lp.y, lp.x));
    col = lerp(col, lcd, inl);
    ret = col;
}
"""
    return warp, comp_k(0.25, 0.3, 0.02)


# ================================================================= 99 Dot-Matrix Banner
# HAPPY BIRTHDAY MAMMY, on continuous green-bar paper with the holes down both sides, coming out of the
# dot-matrix printer one column of pins at a time. Modes: the banner printing, the paper running under the
# head; close on the head and its pins; a picture of a mink printed in dots of different sizes; and the
# finished banner sellotaped to the wall, sagging, with balloons.
# kick: the paper feeds and the head races. snare: a line-feed jolt. hats: the pins spark.
# drop: PAPER JAM. The paper crumples at the head and the red light comes on until the third flash.
@preset("99 Dot-Matrix Banner", nmodes=4, every=12, init=["pa=0; hp=0;"],
        frame=["pa=pa+(0.03+0.05*energy+0.10*flash)*dt*above(q30,2.5); hp=hp+(1.5+2.5*energy+6*flash)*dt*above(q30,2.5); q31=pa; q32=hp;"])
def p99():
    warp = H_TRACE + H_W11 + H_HASH + H_HSV + H_ROT + """float bc_dots(float2 pp, float pic, float dsz)
{
    float2 gid = floor(pp / dsz);
    float2 ce = (gid + float2(0.5, 0.5)) * dsz;
    float u = frac(ce.x / 2.3) * 2.3 / 1.9;
    float txt = step(0.5, bc_words11(float2(u - 0.5, ce.y / 0.90), 0.0)) * step(u, 1.0);
    float v = bc_trace(float2((frac(ce.x / 0.60) - 0.5) * 1.30, ce.y / 0.46), 1.0);
    float dark = step(0.12, v) * (1.0 - 0.80 * saturate((v - 0.25) / 0.75));
    float rr = lerp(0.44 * txt, 0.50 * sqrt(dark), pic);
    float wear = 0.72 + 0.28 * bc_hash(float2(gid.y, floor(ce.x * 3.0)));
    return smoothstep(rr * dsz, rr * dsz * 0.75, length(pp - ce)) * step(0.02, rr) * wear * step(abs(ce.y), 0.200);
}
float3 bc_paper(float2 pp)
{
    float3 col = lerp(float3(0.97, 0.97, 0.93), float3(0.84, 0.94, 0.84), step(0.5, frac(pp.x / 0.17)) * step(abs(pp.y), 0.205));
    col *= 0.95 + 0.05 * tex2D(sampler_noise_hq, pp * 3.0).x;
    col = lerp(col, float3(0.70, 0.72, 0.70), step(abs(abs(pp.y) - 0.207), 0.0012) * step(0.4, frac(pp.x * 90.0)));
    col = lerp(col, float3(0.72, 0.74, 0.72), step(abs(frac(pp.x / 0.75) - 0.5), 0.0016) * step(0.4, frac(pp.y * 90.0)));
    float2 hq = float2(frac(pp.x / 0.035) - 0.5, (abs(pp.y) - 0.228) / 0.035);
    col = lerp(col, float3(0.05, 0.05, 0.06), smoothstep(0.26, 0.22, length(hq)));
    return col;
}
shader_body
{
""" + C0 + MODEW(4) + """    float jam = step(q30, 2.5);
    float hx = 0.30;
    float hy = 0.185 * sin(q32 * 2.0);
    float2 cc = lerp(c, float2(hx, hy * 0.6) + c / 3.4, m1);
    cc.x += jam * 0.016 * sin(cc.y * 55.0 + q11 * 25.0) * smoothstep(0.30, 0.0, abs(cc.x - hx));
    cc.y += jam * 0.010 * sin(cc.x * 70.0 + q11 * 17.0) * smoothstep(0.30, 0.0, abs(cc.x - hx));
    float2 pp = float2(cc.x + q31 * 4.0 + 0.006 * q19, cc.y);
    float3 col = bc_paper(pp);
    float printed = saturate(step(cc.x, hx - 0.012) + step(abs(cc.x - hx), 0.012) * step(cc.y, hy));
    float ink = bc_dots(pp, step(0.5, m2), 0.0085) * printed;
    col = lerp(col, float3(0.09, 0.09, 0.20), ink * 0.92);
    col = lerp(col, float3(0.03, 0.03, 0.04), step(0.246, abs(cc.y)));
    col = lerp(col, float3(0.62, 0.64, 0.68) * (0.7 + 0.3 * step(0.5, frac(cc.y * 60.0))), step(abs(cc.x - hx - 0.034), 0.004));
    float2 hd = abs(cc - float2(hx + 0.008, hy)) - float2(0.022, 0.030);
    float head = step(length(max(hd, float2(0.0, 0.0))), 0.006);
    col = lerp(col, float3(0.16, 0.16, 0.19) + 0.10 * step(abs(cc.y - hy), 0.012), head);
    float pins = step(abs(cc.x - hx + 0.012), 0.0022) * step(abs(cc.y - hy), 0.021) * step(0.45, frac((cc.y - hy) * 190.0));
    col = lerp(col, float3(0.75, 0.75, 0.80), pins);
    col += float3(1.0, 0.9, 0.6) * smoothstep(0.03, 0.0, length(cc - float2(hx - 0.014, hy))) * q21 * 0.8;
    col = lerp(col, float3(1.0, 0.1, 0.05) * (0.4 + 0.6 * step(0.5, frac(q11 * 4.0))), step(length(cc - float2(hx + 0.018, hy - 0.020)), 0.004) * jam);
    float3 wall = lerp(float3(0.62, 0.50, 0.42), float3(0.70, 0.58, 0.48), step(0.5, frac(c.x * 8.0))) * (0.9 + 0.1 * tex2D(sampler_noise_hq, c * 2.0).x);
    float sag = 0.035 * cos(c.x * 6.2832) + 0.012 * sin(c.x * 19.0 + q11 * 1.5);
    float2 bp = float2(c.x, c.y + 0.03 - sag);
    float onb = step(abs(bp.y), 0.115) * step(abs(bp.x), 0.48);
    float2 gid = floor(bp / 0.0056);
    float2 ce = (gid + float2(0.5, 0.5)) * 0.0056;
    float bt = step(0.5, bc_words11(float2(ce.x / 0.94, ce.y / 0.40), 0.0));
    float3 ban = lerp(float3(0.97, 0.97, 0.93), float3(0.84, 0.94, 0.84), step(0.5, frac(bp.x / 0.08)) * step(abs(bp.y), 0.098));
    ban = lerp(ban, float3(0.72, 0.74, 0.72), step(abs(frac(bp.x / 0.24) - 0.5), 0.004) * step(0.4, frac(bp.y * 90.0)));
    ban = lerp(ban, float3(0.05, 0.05, 0.06), smoothstep(0.30, 0.24, length(float2(frac(bp.x / 0.022) - 0.5, (abs(bp.y) - 0.107) / 0.022))));
    ban = lerp(ban, float3(0.09, 0.09, 0.20), bt * smoothstep(0.0026, 0.0018, length(bp - ce)) * step(abs(ce.y), 0.095));
    ban *= 0.90 + 0.10 * cos(c.x * 6.2832 * 4.0);
    float3 hung = lerp(wall * (1.0 - 0.25 * step(abs(bp.y - 0.012), 0.118) * step(abs(bp.x), 0.485)), ban, onb);
    hung = lerp(hung, float3(0.95, 0.90, 0.60), 0.55 * step(abs(abs(bp.x) - 0.475), 0.022) * step(abs(bp.y + 0.10), 0.016));
    float bi = clamp(floor((c.x + 0.5) * 5.0), 0.0, 4.0);
    float2 bl = c - float2(-0.4 + 0.2 * bi + 0.012 * sin(q11 * 1.3 + bi * 2.0), -0.215 + 0.012 * sin(q11 * 1.7 + bi) - 0.02 * q1 * step(0.5, frac((bi + q2) * 0.5)));
    float bal = smoothstep(0.046, 0.043, length(bl * float2(1.0, 0.85)));
    hung = lerp(hung, float3(0.25, 0.22, 0.20), step(abs(bl.x - 0.006 * sin(bl.y * 60.0)), 0.0012) * step(0.045, bl.y) * step(bl.y, 0.11) * (1.0 - onb));
    hung = lerp(hung, bc_hsv(bi * 0.21 + q24 * 0.13, 0.75, 1.0) * (0.75 + 0.35 * smoothstep(0.03, 0.0, length(bl + float2(0.012, 0.016)))), bal);
    col = lerp(col, hung, m3);
    float2 jp = c / float2(0.80, 0.20);
    float plate = step(abs(c.x), 0.44) * step(abs(c.y), 0.10) * jam;
    col = lerp(col, float3(0.10, 0.02, 0.02), plate * 0.92);
    col = lerp(col, float3(1.0, 0.16, 0.08) * (0.55 + 0.45 * step(0.5, frac(q11 * 4.0))), bc_words11(jp, 1.0) * plate);
    ret = col;
}
"""
    return warp, comp_k(0.2, 0.3, 0.02)


# ================================================================= 100 Slide Night
# The projector is out. Six slides, all real photographs given the faded Kodachrome treatment (a lighthouse, a
# donkey, a caravan, a gull, an ice cream, a puffin), dust, a hair in the gate, a light leak. The gull went in
# upside down. Modes: the picture on the pull-down screen; the room from the side, the beam full of dust; one
# slide in its mount held to the light, with what somebody wrote on it; and all six on the light box.
# every eighth kick: clunk, the next slide pushes the last one out. snare: the slide jiggles in the gate.
# hats: dust in the beam. drop: the slide burns through from the middle, then the next one drops in.
@preset("100 Slide Night", nmodes=4, every=12, init=["sl=0; slp=0; chg=0; bp=0; so=0;"],
        frame=["bp=if(isdrop,0.001,if(above(bp,0),bp+dt/1.1,0)); so=so+above(bp,1); bp=if(above(bp,1),0,bp);",
               "sl=int(bcount/8)+so; chg=if(above(sl,slp),1,chg*pow(0.5,dt/0.10)); slp=sl; q31=sl; q32=chg; q13=bp;"])
def p100():
    warp = H_TRACE + H_TRACE2 + H_W11 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float3 bc_slide(float2 p, float kk)
{
    float k = kk - 6.0 * floor(kk / 6.0);
    float2 q = float2(p.x, p.y * lerp(1.0, -1.0, step(abs(k - 3.0), 0.5)));
    float3 col = lerp(float3(0.50, 0.74, 0.88), float3(0.92, 0.93, 0.86), saturate(q.y * 1.7 + 0.62));
    float seaside = step(abs(k - 0.0), 0.5) + step(abs(k - 3.0), 0.5) + step(abs(k - 5.0), 0.5);
    col = lerp(col, float3(0.22, 0.48, 0.58) * (0.9 + 0.2 * step(0.5, frac(q.y * 60.0 + sin(q.x * 20.0)))), step(0.10, q.y) * seaside);
    float3 ground = lerp(float3(0.86, 0.76, 0.55), float3(0.42, 0.60, 0.28), step(0.5, frac(k * 0.5)));
    col = lerp(col, ground * (0.85 + 0.3 * tex2D(sampler_noise_hq, q * 1.5).x), step(0.30, q.y));
    float i2 = 2.0 + step(0.5, k) + 4.0 * step(1.5, k) - 2.0 * step(2.5, k) - step(3.5, k);
    float2 sp = (q - float2(0.0, 0.02)) / 0.88;
    float v = lerp(bc_trace2(sp, i2), bc_trace(sp, 4.0), step(4.5, k));
    float t = saturate((v - 0.25) / 0.75);
    float3 sub = lerp(float3(0.20, 0.09, 0.09), float3(1.0, 0.95, 0.82), t) * lerp(float3(1.0, 1.0, 1.0), bc_hsv(k * 0.17 + 0.03, 0.40, 1.0), 0.45);
    col = lerp(col, sub, step(0.12, v));
    col = col * float3(1.06, 0.90, 0.86) + float3(0.08, 0.03, 0.05);
    col += float3(1.0, 0.45, 0.10) * 0.55 * smoothstep(0.40, 0.0, p.x + 0.75) * (0.3 + 0.7 * bc_hash(float2(k, 1.0)));
    col *= 1.0 - 0.45 * dot(p * float2(0.85, 1.25), p * float2(0.85, 1.25));
    col = lerp(col, float3(0.10, 0.08, 0.08), step(0.9990, bc_hash(floor(p * 260.0) + float2(k, 3.0))));
    col = lerp(col, float3(0.10, 0.08, 0.08), smoothstep(0.004, 0.001, abs(p.y - 0.28 - 0.05 * sin(p.x * 9.0 + k))) * step(abs(p.x - 0.35), 0.12) * step(0.5, bc_hash(float2(k, 7.0))));
    float burn = length(p * float2(0.9, 1.25)) + 0.10 * tex2D(sampler_noise_hq, p * 0.8 + float2(q13, 0.0)).x;
    float rb = q13 * 1.25;
    col = lerp(col, float3(0.25, 0.10, 0.03), smoothstep(rb + 0.10, rb, burn) * step(0.0005, q13));
    col = lerp(col, float3(1.0, 0.55, 0.12), smoothstep(rb + 0.02, rb - 0.03, burn) * step(0.0005, q13));
    col = lerp(col, float3(1.0, 0.97, 0.90), smoothstep(rb - 0.03, rb - 0.07, burn) * step(0.0005, q13));
    return col;
}
float bc_frame(float2 p)
{
    return step(length(max(abs(p) - float2(0.70, 0.45), float2(0.0, 0.0))), 0.05);
}
shader_body
{
""" + C0 + MODEW(4) + """    float k = q31;
    float jig = 0.006 * q19 * sin(q11 * 50.0);
    float3 dark = float3(0.035, 0.03, 0.04) * (0.8 + 0.4 * tex2D(sampler_noise_hq, c * 1.3).x);
    float3 scr = dark;
    float2 se = abs(c - float2(0.0, 0.005)) - float2(0.405, 0.262);
    scr = lerp(scr, float3(0.22, 0.22, 0.21), step(max(se.x, se.y), 0.0));
    scr = lerp(scr, float3(0.01, 0.01, 0.01), step(abs(c.x), 0.42) * step(abs(c.y + 0.268), 0.010));
    float2 pn = (c - float2(jig, -q32 * 0.56)) / 0.50;
    float2 po = (c - float2(jig, 0.56 - q32 * 0.56)) / 0.50;
    float onscr = step(abs(c.y - 0.005), 0.262);
    scr = lerp(scr, bc_slide(pn, k), bc_frame(pn) * onscr);
    scr = lerp(scr, bc_slide(po, k - 1.0), bc_frame(po) * onscr);
    float3 kc = bc_hsv(k * 0.17 + 0.03, 0.35, 1.0);
    float3 beam = dark;
    float bt = saturate((c.x + 0.33) / 0.66);
    float bh = lerp(0.012, 0.15, bt);
    float inbeam = step(abs(c.y - 0.02 + 0.05 * bt), bh) * step(-0.33, c.x) * step(c.x, 0.33);
    float mote = step(0.9975, bc_hash(floor(float2(c.x * 220.0 - q11 * 6.0, c.y * 220.0 + q11 * 2.0)))) * (0.5 + 1.5 * q21);
    beam += kc * inbeam * (0.10 + 0.10 * (1.0 - bt) + mote);
    float2 pb = float2((c.x - 0.385) / 0.085 * 0.75, (c.y + 0.03) / 0.36);
    beam = lerp(beam, bc_slide(pb, k) * 0.9, bc_frame(pb));
    float2 pj = c - float2(-0.40, 0.035);
    beam = lerp(beam, float3(0.16, 0.16, 0.18) + 0.08 * step(pj.y, -0.02), step(abs(pj.x), 0.07) * step(abs(pj.y), 0.045));
    beam = lerp(beam, float3(1.0, 0.95, 0.8), smoothstep(0.016, 0.012, length(pj - float2(0.075, -0.012))));
    float2 cq = (c - float2(-0.41, -0.035)) / float2(0.075, 0.022);
    float cring = step(length(cq), 1.0);
    beam = lerp(beam, float3(0.22, 0.22, 0.25) * (0.6 + 0.4 * step(0.5, frac(atan2(cq.y, cq.x) * 2.546 + q31 * 0.0625))), cring);
    beam = lerp(beam, float3(0.30, 0.20, 0.10), step(0.20, c.y) * 0.5);
    float3 lightbox = float3(0.95, 0.93, 0.84) * (0.75 + 0.25 * smoothstep(0.7, 0.0, length(c)));
    float2 mr = bc_rot(c, 0.04 * sin(q11 * 0.7));
    float3 held = float3(0.10, 0.07, 0.05) + lightbox * 0.35 * smoothstep(0.75, 0.1, length(c));
    float2 me = abs(mr) - float2(0.21, 0.21);
    float mount = step(length(max(me, float2(0.0, 0.0))), 0.02);
    held = lerp(held, float3(0.93, 0.92, 0.88) * (0.92 + 0.08 * tex2D(sampler_noise_hq, mr * 4.0).x), mount);
    float2 pw = (mr - float2(jig, -0.03)) / 0.215;
    held = lerp(held, bc_slide(pw, k) * 1.15, step(abs(pw.x), 0.75) * step(abs(pw.y), 0.5) * mount);
    float capt = bc_words11((mr - float2(0.0, 0.155)) / float2(0.34, 0.085), 2.0 + step(0.5, frac(k * 0.5)));
    held = lerp(held, float3(0.10, 0.12, 0.45), capt * mount);
    float kd = k - 6.0 * floor(k / 6.0);
    held = lerp(held, float3(0.75, 0.10, 0.10), step(0.5, bc_glyphs((mr - float2(-0.165, -0.165)) / 0.05, kd + 1.0)) * mount);
    float2 gc = float2((c.x + 0.48) / 0.32, (c.y + 0.26) / 0.26);
    float2 gi = clamp(floor(gc), float2(0.0, 0.0), float2(2.0, 1.0));
    float2 gl = (frac(gc) - float2(0.5, 0.5)) * float2(0.32, 0.26);
    float gk = gi.x + gi.y * 3.0;
    float3 grid = lightbox;
    float2 ge = abs(gl) - float2(0.118, 0.105);
    float gm = step(length(max(ge, float2(0.0, 0.0))), 0.012) * step(0.0, gc.x) * step(gc.x, 3.0) * step(0.0, gc.y) * step(gc.y, 2.0);
    grid = lerp(grid, float3(0.0, 0.0, 0.0), 0.3 * step(length(max(abs(gl - float2(0.006, 0.008)) - float2(0.118, 0.105), float2(0.0, 0.0))), 0.012));
    grid = lerp(grid, float3(0.92, 0.91, 0.87), gm);
    float2 pg = (gl - float2(0.0, -0.012)) / 0.135;
    float cur = step(abs(gk - kd), 0.5);
    grid = lerp(grid, bc_slide(pg, gk) * (0.80 + 0.35 * cur), step(abs(pg.x), 0.75) * step(abs(pg.y), 0.5) * gm);
    grid = lerp(grid, float3(0.85, 0.15, 0.10), cur * gm * step(0.5, bc_glyphs((gl - float2(0.0, 0.086)) / 0.030, 58.0)));
    ret = scr * m0 + beam * m1 + held * m2 + grid * m3;
}
"""
    return warp, comp_k(0.35, 0.35, 0.02)


# ================================================================= 101 Bog Paint
# The paint program on the computer in the computer room. The canvas is real: what the tools put on it stays
# there. The spray can wanders about spraying, the fill bucket floods one region on every kick, the ellipse
# tool goes off on the snare and every fourth kick stamps a heart, a star or a note.
# Modes: the whole program, toolbox, palette and title bar; just the canvas; zoomed in four times, following the
# spray can at a lag, with the pixel grid on, and the thumbnail in the corner; and three copies of the window cascaded on
# the desktop. drop: Save changes to the afters? Whatever you press, the canvas is wiped and it starts again
# with the regions cut differently. Every paint colour has the same brightness, so a region flooding with a new
# colour changes the hue on screen, not the light level (at the zoom that was a full-screen flash on every kick).
@preset("101 Bog Paint", nmodes=4, every=12, init=["pa=0; fc=0; zx=0.5; zy=0.5;"],
        frame=["pa=pa+(0.8+1.6*energy+2.5*flash)*dt; q31=0.5+0.40*sin(pa*1.3)*cos(pa*0.31+q20*0.7); q32=0.5+0.36*sin(pa*1.7+1.0+q20*1.3); fc=fc+1; q13=fc;",
               "zx=zx+(q31-zx)*min(1,dt*1.2); zy=zy+(q32-zy)*min(1,dt*1.2); q17=zx; q18=zy;"])
def p101():
    warp = H_GLYPH + H_HASH + H_HSV + """float3 bc_paint(float h)
{
    float3 p = bc_hsv(h, 0.8, 1.0);
    return saturate(p * (0.42 / dot(p, float3(0.30, 0.55, 0.15))));
}
shader_body
{
    float3 col = tex2D(sampler_main, uv).xyz;
    float2 vp = uv * float2(5.0, 3.0);
    float2 ip = floor(vp);
    float f1 = 9.0;
    float f2 = 9.0;
    float2 cid = float2(0.0, 0.0);
    float fi = 0.0;
    for (int i = 0; i < 9; i++)
    {
        float2 id = ip + float2(fi - 3.0 * floor(fi / 3.0) - 1.0, floor(fi / 3.0) - 1.0);
        float2 pt = id + float2(bc_hash(id + float2(q24, 0.0)), bc_hash(id + float2(17.0, 31.0 + q24)));
        float d = length(vp - pt);
        float closer = step(d, f1);
        f2 = lerp(min(f2, d), f1, closer);
        cid = lerp(cid, id, closer);
        f1 = min(f1, d);
        fi += 1.0;
    }
    float wipe = saturate(step(q13, 20.5) + step(abs(q30 - 2.0), 0.5));
    col = lerp(col, float3(0.0, 0.0, 0.0), wipe);
    float2 tgt = float2(floor(bc_hash(float2(q2, 1.0)) * 5.0), floor(bc_hash(float2(q2, 2.0)) * 3.0));
    col = lerp(col, bc_paint(q2 * 0.21 + 0.05), step(length(cid - tgt), 0.5) * saturate(q7));
    float sd = length((uv - float2(q31, q32)) * aspect.xy);
    float rnd = tex2D(sampler_noise_lq, (floor(uv * texsize.xy) + float2(floor(frac(time * 7.13) * 256.0), floor(frac(time * 3.71) * 256.0)) + float2(0.5, 0.5)) / 256.0).x;
    col = lerp(col, bc_paint(floor(q2 / 4.0) * 0.21 + 0.05), step(1.0 - 0.14 * smoothstep(0.045, 0.0, sd), rnd));
    float2 ec = float2(bc_hash(float2(q20, 3.0)), bc_hash(float2(q20, 4.0)));
    float2 er = float2(0.04, 0.03) + 0.07 * float2(bc_hash(float2(q20, 5.0)), bc_hash(float2(q20, 6.0)));
    float el = abs(length((uv - ec) * aspect.xy / er) - 1.0);
    col = lerp(col, bc_paint(q20 * 0.37), smoothstep(0.10, 0.05, el) * step(0.7, q19));
    float2 sp = (uv - float2(0.1 + 0.8 * bc_hash(float2(q2, 7.0)), 0.15 + 0.7 * bc_hash(float2(q2, 8.0)))) * aspect.xy / 0.11;
    float stamp = step(0.5, bc_glyphs(sp, 57.0 + q2 - 3.0 * floor(q2 / 3.0))) * saturate(q7) * step(frac(q2 * 0.25), 0.1);
    col = lerp(col, float3(0.90, 0.92, 1.0), stamp);
    col = lerp(col, float3(0.0, 0.0, 0.0), smoothstep(0.035, 0.015, f2 - f1));
    ret = col;
}
"""
    comp = H_TAPE + H_W11 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float4 bc_win(float2 c)
{
    float inw = step(abs(c.x), 0.47) * step(abs(c.y), 0.265);
    float3 col = float3(0.13, 0.13, 0.15);
    float tb = step(c.y, -0.235);
    col = lerp(col, lerp(float3(0.0, 0.0, 0.5), float3(0.06, 0.52, 0.82), saturate(c.x + 0.5)), tb);
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words11((c - float2(-0.325, -0.250)) / float2(0.26, 0.065), 4.0) * tb);
    float2 xb = abs(c - float2(0.452, -0.250)) - float2(0.010, 0.010);
    col = lerp(col, float3(0.13, 0.13, 0.15), step(max(xb.x, xb.y), 0.0));
    col = lerp(col, float3(0.8, 0.8, 0.8), step(0.5, bc_glyphs((c - float2(0.452, -0.250)) / 0.022, 33.0)));
    float mb = step(-0.235, c.y) * step(c.y, -0.213);
    col = lerp(col, float3(0.6, 0.6, 0.6), mb * step(abs(c.y + 0.224), 0.0035) * step(frac((c.x + 0.47) / 0.055), 0.55) * step(c.x, -0.14));
    float2 tg = float2((c.x + 0.468) / 0.034, (c.y + 0.208) / 0.0525);
    float intool = step(0.0, tg.x) * step(tg.x, 2.0) * step(0.0, tg.y) * step(tg.y, 8.0);
    float2 tid = floor(tg);
    float2 tf = frac(tg) - float2(0.5, 0.5);
    float sel = step(abs(tid.x), 0.5) * step(abs(tid.y - 3.0), 0.5);
    float bev = step(0.42, max(abs(tf.x), abs(tf.y)));
    float3 btn = lerp(float3(0.13, 0.13, 0.15), lerp(float3(0.40, 0.40, 0.42), float3(0.03, 0.03, 0.04), step(0.0, tf.x + tf.y)), bev);
    btn = lerp(btn, float3(0.30, 0.30, 0.34) - 0.12 * step(0.5, frac((tg.x + tg.y) * 8.0)), sel * (1.0 - bev));
    btn = lerp(btn, float3(0.70, 0.85, 1.0), step(0.5, bc_glyphs(tf * float2(1.0, 1.5) / 0.75, 39.0 + tid.x + tid.y * 2.0)) * (1.0 - bev));
    col = lerp(col, btn, intool);
    float2 pg = float2((c.x + 0.385) / 0.030, (c.y - 0.219) / 0.021);
    float inpal = step(0.0, pg.x) * step(pg.x, 14.0) * step(0.0, pg.y) * step(pg.y, 2.0);
    float2 pid = floor(pg);
    float3 grey = float3(1.0, 1.0, 1.0) * lerp(lerp(0.0, 0.5, pid.y), lerp(1.0, 0.75, pid.y), step(0.5, pid.x));
    float3 pc = lerp(grey, bc_hsv((pid.x - 2.0) / 12.0, 0.9, lerp(1.0, 0.55, pid.y)), step(1.5, pid.x));
    col = lerp(col, lerp(pc, float3(0.2, 0.2, 0.2), step(0.44, max(abs(frac(pg.x) - 0.5), abs(frac(pg.y) - 0.5)))), inpal);
    float2 cb = abs(c - float2(-0.43, 0.240)) - float2(0.022, 0.018);
    float3 cc = bc_hsv(floor(q2 / 4.0) * 0.21 + 0.05, 0.8, 1.0);
    col = lerp(col, saturate(cc * (0.42 / dot(cc, float3(0.30, 0.55, 0.15)))), step(max(cb.x, cb.y), 0.0));
    float2 cu = float2((c.x + 0.39) / 0.76, (c.y + 0.213) / 0.428);
    float incan = step(0.0, cu.x) * step(cu.x, 1.0) * step(0.0, cu.y) * step(cu.y, 1.0);
    col = lerp(col, float3(0.25, 0.25, 0.28), step(-0.006, cu.x) * step(cu.x, 1.006) * step(-0.010, cu.y) * step(cu.y, 1.010));
    col = lerp(col, tex2D(sampler_main, cu).xyz, incan);
    float2 cd = c - float2(-0.39 + 0.76 * q31, -0.213 + 0.428 * q32) - float2(0.012, 0.016);
    float can = saturate(step(abs(cd.x), 0.006) * step(abs(cd.y), 0.011) + step(abs(cd.x + 0.002), 0.003) * step(abs(cd.y + 0.014), 0.003));
    col = lerp(col, float3(0.85, 0.85, 0.90), can * incan);
    return float4(col, inw);
}
shader_body
{
    float2 uv0 = uv;
""" + TAPE_UV + """    uv = tuv + float2(sin(uv.y * 31.0 + q11 * 4.0), cos(uv.x * 27.0 - q11 * 3.0)) * (0.0015 + 0.006 * q1 + 0.006 * q19);
    float3 col = tex2D(sampler_main, uv).xyz;
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + MODEW(4) + """    float2 cur = float2(q31, q32);
    float2 cd = c - (cur - float2(0.5, 0.5)) * aspect.xy - float2(0.014, 0.019);
    float can = saturate(step(abs(cd.x), 0.007) * step(abs(cd.y), 0.013) + step(abs(cd.x + 0.002), 0.0035) * step(abs(cd.y + 0.0165), 0.0035));
    float3 whole = lerp(col, float3(0.85, 0.85, 0.90), can);
    float3 desk = float3(0.0, 0.07, 0.09);
    float4 w0 = float4(0.0, 0.0, 0.0, 0.0);
    if (m0 > 0.001) w0 = bc_win(c);
    float3 prog = lerp(desk, w0.xyz, w0.w);
    float2 zc = (float2(q17, q18) + (uv - float2(0.5, 0.5)) / 4.0) * float2(240.0, 135.0);
    float3 zm = tex2D(sampler_main, (floor(zc) + float2(0.5, 0.5)) / float2(240.0, 135.0)).xyz;
    zm = lerp(zm, float3(0.12, 0.12, 0.14), step(0.93, max(frac(zc.x), frac(zc.y))));
    float2 tu = float2((c.x + 0.475) / 0.24, (c.y + 0.262) / 0.135);
    float inth = step(0.0, tu.x) * step(tu.x, 1.0) * step(0.0, tu.y) * step(tu.y, 1.0);
    zm = lerp(zm, float3(0.2, 0.2, 0.2), step(-0.02, tu.x) * step(tu.x, 1.02) * step(-0.035, tu.y) * step(tu.y, 1.035));
    zm = lerp(zm, tex2D(sampler_main, tu).xyz, inth);
    float4 wa = float4(0.0, 0.0, 0.0, 0.0);
    float4 wb = wa;
    float4 wd = wa;
    if (m3 > 0.001)
    {
        wa = bc_win((c - float2(-0.11, -0.07)) / 0.74);
        wb = bc_win(c / 0.74);
        wd = bc_win((c - float2(0.11, 0.07)) / 0.74);
    }
    float3 casc = lerp(lerp(lerp(desk, wa.xyz, wa.w), wb.xyz, wb.w), wd.xyz, wd.w);
    col = prog * m0 + whole * m1 + zm * m2 + casc * m3;
    float dlg = step(q30, 1.5);
    float2 dq = abs(c) - float2(0.23, 0.085);
    float ind = step(max(dq.x, dq.y), 0.0) * dlg;
    col = lerp(col, float3(0.0, 0.0, 0.0), 0.4 * step(max(abs(c.x - 0.012) - 0.23, abs(c.y - 0.014) - 0.085), 0.0) * dlg);
    float3 dc = float3(0.13, 0.13, 0.15);
    dc = lerp(dc, float3(0.0, 0.0, 0.5), step(c.y, -0.058));
    dc = lerp(dc, float3(0.85, 0.85, 0.85), bc_words11((c - float2(0.0, -0.012)) / float2(0.40, 0.10), 5.0) * step(-0.058, c.y));
    float bside = step(0.0, c.x);
    float2 bl = c - float2(lerp(-0.075, 0.075, bside), 0.052);
    float2 bq = abs(bl) - float2(0.050, 0.018);
    float inbt = step(max(bq.x, bq.y), 0.0);
    dc = lerp(dc, lerp(float3(0.40, 0.40, 0.42), float3(0.03, 0.03, 0.04), step(0.0, bl.x * 0.4 + bl.y)), inbt * step(-0.004, max(bq.x, bq.y)));
    float lx = (bl.x + lerp(0.033, 0.022, bside)) / 0.022;
    float li = floor(lx);
    float gi = lerp(lerp(lerp(34.0, 14.0, step(0.5, li)), 28.0, step(1.5, li)), lerp(23.0, 24.0, step(0.5, li)), bside);
    float lv = step(0.0, li) * step(li, lerp(2.5, 1.5, bside));
    dc = lerp(dc, float3(0.85, 0.85, 0.85), step(0.5, bc_glyphs(float2(frac(lx) - 0.5, bl.y / 0.022), gi)) * lv * inbt);
    col = lerp(col, dc, ind);
    float rgr = frac(sin(dot(floor(uv0 * texsize.xy) + float2(floor(q11 * 61.0), 0.0), float2(12.9898, 78.233))) * 43758.5453);
    col *= 0.86 + 0.14 * rgr;
""" + TAPE_POST.split("\n", 1)[1] + NIGHT_GRADE + """    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 102 Aran Hypercolour
# The Aran jumper, knitted in the dye that changes colour where it is warm (reworked 26 Nov evening: "needs more
# variations & work"). The warmth is kept from frame to frame in the warp shader, spreads and cools; the comp shader
# knits. Modes: a real Aran jumper laid flat (a public-domain photograph, bc_celtaran, its own cables giving the
# relief); close on the centre panel, rope cables crossing over and under with diamonds, honeycomb and moss; a Fair
# Isle band of sheep (from a photograph) and zigzags; the label, HYPERCOLOUR, PURE NEW WOOL; and the jumper in the
# wash, tumbling behind the porthole with the suds. Five dye pairs, a new one on every drop: purple to pink, teal to
# yellow, blue to turquoise, green to lemon, red to orange.
# kick: a warm spot over the heart. snare: a handprint, somewhere new each time. hats: sparks of warmth (bubbles in
# the wash). rolls: a band of warmth climbs the jumper. drop: the whole jumper flushes, in the new pair, and cools.
@preset("102 Aran Hypercolour", nmodes=5, every=12, init=["dr=0;"], frame=["dr=dr+(0.6+1.2*energy+3.5*flash+6.0*drop)*dt; q31=dr;"])
def p102():
    H_ARAN = atlas_fn("celtaran", 1, 1)
    warp = H_HASH + H_ROT + """float bc_hand(float2 p)
{
    float d = length((p - float2(0.0, 0.16)) * float2(1.0, 0.85)) - 0.30;
    float fi = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float a = -0.26 + 0.17 * fi;
        float2 b = float2(-0.23 + 0.155 * fi, -0.05);
        float2 dir = float2(sin(a), -cos(a));
        float t = clamp(dot(p - b, dir), 0.0, 0.36 + 0.07 * (1.0 - abs(fi - 1.5) / 1.5));
        d = min(d, length(p - b - dir * t) - 0.068);
        fi += 1.0;
    }
    float2 tb = float2(0.24, 0.12);
    float2 td = float2(0.80, -0.60);
    d = min(d, length(p - tb - td * clamp(dot(p - tb, td), 0.0, 0.30)) - 0.075);
    return smoothstep(0.02, -0.02, d);
}
shader_body
{
""" + C0 + MODEW(5) + """    float2 su = lerp(uv, bc_rot(c, -0.035 * (1.0 + q1)) / aspect.xy + float2(0.5, 0.5), m4);
    float heat = tex2D(sampler_main, su).x;
    heat = lerp(heat, GetBlur1(su).x, 0.18);
    float rnd = tex2D(sampler_noise_lq, (floor(uv * texsize.xy) + float2(floor(frac(time * 7.13) * 256.0), floor(frac(time * 3.71) * 256.0)) + float2(0.5, 0.5)) / 256.0).x;
    heat -= 0.024 * step(0.78, rnd);
    float2 hc = float2((bc_hash(float2(q20, 1.0)) - 0.5) * 0.8, (bc_hash(float2(q20, 2.0)) - 0.5) * 0.36);
    float2 hq = bc_rot(c - hc, (bc_hash(float2(q20, 3.0)) - 0.5) * 1.2) / 0.20;
    hq.x *= lerp(1.0, -1.0, step(0.5, bc_hash(float2(q20, 4.0))));
    heat = max(heat, bc_hand(hq) * step(0.55, q19) * 0.95);
    heat = max(heat, smoothstep(0.075, 0.02, length(c - float2(0.07, -0.05))) * q1 * 0.85);
    heat = max(heat, step(0.9975, bc_hash(floor(c * 62.0) + float2(q28, 0.0))) * step(0.5, q21) * 0.9);
    heat = max(heat, smoothstep(0.03, 0.0, abs(c.y - 0.28 + frac(q11 * 0.5) * 0.56)) * saturate(q25 - 0.3) * 0.8);
    heat = max(heat, step(0.93, q23));
    heat = saturate(heat);
    ret = float3(heat, heat, heat);
}
"""
    comp = H_ARAN + H_TRACE2 + H_W11 + H_HASH + H_HSV + H_ROT + """float bc_cable(float u, float y, float amp, float fq)
{
    float s = sin(y * fq);
    float wA = smoothstep(0.42, 0.12, abs(u - amp * s));
    float wB = smoothstep(0.42, 0.12, abs(u + amp * s));
    float over = step(0.0, cos(y * fq));
    float top = lerp(wB, wA, over);
    float bot = lerp(wA, wB, over);
    return max(top, bot * (1.0 - smoothstep(0.0, 0.6, top)) * 0.62);
}
float2 bc_rope(float x, float y, float A, float w, float fq)
{
    float s = sin(y * fq);
    float over = step(0.0, cos(y * fq));
    float dA = x - A * s;
    float dB = x + A * s;
    float d1 = lerp(dB, dA, over);
    float d2 = lerp(dA, dB, over);
    float in1 = step(abs(d1), w);
    float in2 = step(abs(d2), w) * (1.0 - in1);
    float d = lerp(d2, d1, in1);
    float tube = sqrt(saturate(1.0 - (d / w) * (d / w)));
    float2 sf = float2(frac(d + 0.5) - 0.5, frac(y) - 0.5);
    float st = smoothstep(0.46, 0.20, abs(sf.y - (abs(sf.x) * 1.5 - 0.30)));
    float shade = (0.25 + 0.75 * st) * (0.30 + 0.70 * tube) * lerp(0.62, 1.0, in1);
    shade *= 1.0 - 0.45 * in2 * smoothstep(w + 0.8, w, abs(d1));
    return float2(saturate(in1 + in2), shade);
}
shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + MODEW(5) + """    float pk = q24 - 5.0 * floor(q24 / 5.0);
    float hcold = lerp(lerp(lerp(0.78, 0.50, step(0.5, pk)), lerp(0.62, 0.36, step(2.5, pk)), step(1.5, pk)), 0.99, step(3.5, pk));
    float hhot = lerp(lerp(lerp(0.92, 0.15, step(0.5, pk)), lerp(0.48, 0.17, step(2.5, pk)), step(1.5, pk)), 0.08, step(3.5, pk));
    float3 cold = bc_hsv(hcold, 0.80, 0.62);
    float3 hot = bc_hsv(hhot, 0.55, 1.0);
    float2 kc = lerp(c, bc_rot(c, q31 * 0.35), m4);
    float N = 52.0 * (m0 + m3) + 15.0 * m1 + 50.0 * m2 + 30.0 * m4;
    float2 k = float2(kc.x * N, kc.y * N * 0.82);
    float2 kid = floor(k);
    float2 f = frac(k) - float2(0.5, 0.5);
    float2 huv = (kid + float2(0.5, 0.5)) / float2(N, N * 0.82);
    huv = lerp(huv, bc_rot(huv, -q31 * 0.35), m4) / aspect.xy + float2(0.5, 0.5);
    float heat = saturate(tex2D(sampler_main, huv).x + (bc_hash(kid) - 0.5) * 0.12);
    float yarn = smoothstep(0.46, 0.20, abs(f.y - (abs(f.x) * 1.5 - 0.30)));
    float leg = 0.86 + 0.14 * sign(-f.x) + 0.12 * smoothstep(0.20, 0.0, abs(f.y - (abs(f.x) * 1.5 - 0.30)));
    float fuzz = 0.85 + 0.15 * tex2D(sampler_noise_hq, k * 0.21).x;
    float ax = abs(kid.x + 0.5);
    float cab1 = bc_cable((kid.x + 0.5) / 4.0, kid.y, 0.45, 0.42) * step(ax, 4.0);
    float cab2 = bc_cable((ax - 17.0) / 3.0, kid.y + 3.0 * step(kid.x, 0.0), 0.45, 0.60) * step(14.0, ax) * step(ax, 20.0);
    float gut = step(abs(ax - 4.5), 0.6) + step(abs(ax - 13.5), 0.6) + step(abs(ax - 20.5), 0.6);
    float dl = min(abs(frac((kid.x + kid.y) / 8.0) - 0.5), abs(frac((kid.x - kid.y) / 8.0) - 0.5)) * 8.0;
    float dia = (step(dl, 0.9) + 0.30 * step(0.9, dl) * step(0.5, frac((kid.x + kid.y) * 0.5))) * step(5.0, ax) * step(ax, 13.0);
    float hcomb = 0.55 * step(0.5, frac(floor(kid.y / 3.0) * 0.5 + floor((kid.x + 0.5 * floor(kid.y / 3.0)) / 2.0) * 0.5)) * step(21.0, ax) * step(ax, 26.0);
    float moss = 0.40 * step(0.5, frac((floor(kid.x * 0.5) + floor(kid.y * 0.5)) * 0.5)) * step(26.0, ax);
    float aran = saturate(cab1 + cab2 + dia + hcomb + moss) - 0.5 * saturate(gut);
    float relief = aran * saturate(m0 + m1 + m4) + 0.5 * saturate(m2 + m3);
    float yb = kid.y - 14.0 * floor(kid.y / 14.0);
    float stripe = step(yb, 1.5);
    float zig = step(abs(abs(frac(kid.x / 6.0) * 6.0 - 3.0) - (yb - 2.0)), 0.6) * step(1.5, yb) * step(yb, 4.5);
    float sx = floor(kid.x / 14.0);
    float2 shp = float2((frac(kid.x / 14.0) * 14.0 + 0.5 - 7.0) / 12.0 * lerp(1.0, -1.0, step(0.5, frac(sx * 0.5))), (yb - 9.5) / 9.5);
    float sheep = step(0.12, bc_trace2(shp, 0.0)) * step(4.5, yb);
    float fair = saturate(stripe + zig + sheep) * m2;
    float3 dye = lerp(cold, hot, smoothstep(0.18, 0.55, heat));
    dye = lerp(dye, lerp(float3(0.94, 0.91, 0.82), lerp(float3(0.80, 0.15, 0.12), dye, 0.5), stripe), fair);
    float3 col = dye * (0.28 + 0.72 * yarn) * leg * (0.58 + 0.42 * relief) * fuzz;
    if (m1 > 0.001)
    {
        float2 rc = bc_rope(k.x, k.y, 2.3, 1.7, 0.40);
        float2 rl = bc_rope(abs(k.x) - 8.5, k.y + 3.0 * step(k.x, 0.0), 1.1, 1.0, 0.62);
        float purl = smoothstep(0.40, 0.05, abs(f.y)) * (0.55 + 0.45 * abs(sin((f.x + 0.5) * 3.14159)));
        float3 cc = dye * (0.16 + 0.30 * purl);
        cc = lerp(cc, dye * rl.y * 1.15, rl.x);
        cc = lerp(cc, dye * rc.y * 1.20, rc.x);
        col = lerp(col, cc * fuzz, m1);
    }
    if (m0 > 0.001)
    {
        float2 jp = (c - float2(0.0, 0.005)) / 0.58;
        float jv = bc_celtaran(jp, 0.0);
        float jm = smoothstep(0.08, 0.16, jv);
        float jt = saturate((jv - 0.25) / 0.75);
        float jh = tex2D(sampler_main, uv).x;
        float3 jd = lerp(cold, hot, smoothstep(0.18, 0.55, jh));
        float2 fk = frac(float2(c.x * 110.0, c.y * 90.0)) - float2(0.5, 0.5);
        float fy = smoothstep(0.46, 0.20, abs(fk.y - (abs(fk.x) * 1.5 - 0.30)));
        float3 jc = jd * (0.10 + 1.25 * pow(jt, 1.2)) * (0.80 + 0.20 * fy);
        float2 wv = frac(float2(c.x + c.y, c.x - c.y) * 70.0);
        float3 bg = lerp(float3(0.10, 0.07, 0.06), float3(0.16, 0.12, 0.09), step(0.5, wv.x) * step(0.5, wv.y) + 0.3 * step(0.5, wv.x));
        bg = lerp(bg, jd * 0.35, smoothstep(0.30, 0.9, jh) * 0.5);
        float shadow = smoothstep(0.04, 0.16, bc_celtaran(jp - float2(0.018, -0.022), 0.0));
        bg *= 1.0 - 0.55 * shadow;
        col = lerp(col, lerp(bg, jc, jm), m0);
    }
    float2 lb = abs(c - float2(0.0, 0.01)) - float2(0.27, 0.105);
    float inl = step(max(lb.x, lb.y), 0.0) * m3;
    float3 lab = float3(0.95, 0.94, 0.89) * (0.94 + 0.06 * step(0.5, frac(c.y * 240.0)));
    lab = lerp(lab, float3(0.75, 0.70, 0.55), step(-0.012, max(lb.x, lb.y)) * step(0.5, frac((c.x + c.y) * 60.0)));
    float lheat = tex2D(sampler_main, uv).x;
    float lg = bc_words11((c - float2(0.0, -0.022)) / float2(0.46, 0.115), 14.0);
    lab = lerp(lab, lerp(cold, hot, smoothstep(0.15, 0.5, lheat)), lg);
    lab = lerp(lab, float3(0.35, 0.33, 0.30), bc_words11((c - float2(0.0, 0.062)) / float2(0.24, 0.06), 15.0));
    col = lerp(col, float3(0.0, 0.0, 0.0), 0.35 * step(max(abs(c.x - 0.006) - 0.27, abs(c.y - 0.018) - 0.105), 0.0) * m3 * (1.0 - step(max(lb.x, lb.y), 0.0)));
    col = lerp(col, lab, inl);
    if (m4 > 0.001)
    {
        float r = length(c);
        float R = 0.235;
        float2 jp = bc_rot(c, q31 * 0.35) / 0.40;
        float jv = bc_celtaran(jp, 0.0);
        float jt = saturate((jv - 0.25) / 0.75);
        float3 tumble = lerp(col * 0.55, lerp(cold, hot, smoothstep(0.18, 0.55, tex2D(sampler_main, uv).x)) * (0.15 + 1.1 * jt), smoothstep(0.08, 0.16, jv));
        float bub = 0.0;
        float fb = 0.0;
        for (int b = 0; b < 7; b++)
        {
            float h1 = bc_hash(float2(fb, floor(q28 / 7.0)));
            float2 bp = float2((h1 - 0.5) * 0.36, 0.20 - frac(q11 * (0.12 + 0.05 * h1) + h1) * 0.42);
            float br = 0.012 + 0.020 * bc_hash(float2(fb, 3.0));
            bub += smoothstep(0.006, 0.0, abs(length(c - bp) - br)) + 0.5 * step(length(c - bp - float2(-0.3, -0.3) * br), br * 0.25);
            fb += 1.0;
        }
        tumble += float3(0.9, 0.95, 1.0) * saturate(bub) * (0.5 + 0.5 * q21);
        tumble *= 0.85 + 0.15 * smoothstep(R, 0.0, r);
        float ring = smoothstep(0.004, 0.0, r - R - 0.036) * step(R, r);
        float3 chrome = float3(0.62, 0.64, 0.70) * (0.55 + 0.45 * sin(atan2(c.y, c.x) * 2.0 + 1.2)) + float3(1.0, 1.0, 1.0) * smoothstep(0.006, 0.0, abs(r - R - 0.012)) * 0.4;
        float3 front = float3(0.30, 0.31, 0.34) * (0.85 + 0.15 * c.y) + float3(1.0, 1.0, 1.0) * 0.03 * step(0.5, frac(c.x * 6.0));
        float3 wash = lerp(lerp(front, chrome, ring), tumble, step(r, R));
        wash += float3(1.0, 1.0, 1.0) * 0.18 * smoothstep(0.08, 0.0, length(c - float2(-0.09, -0.11))) * step(r, R);
        col = lerp(col, wash, m4);
    }
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 103 Biscuit Tin
# The tin from the top of the press, seen from above on the gingham cloth. Modes: the lid, ASSORTED BISCUITS in
# gold; the first layer, nineteen biscuits in their paper cups on a slow turntable; THE SECOND LAYER, the
# paper sliding off to show mostly empty cups and the plain ones nobody wanted; and one biscuit close up, a
# different kind every four flashes.
# kick: every second biscuit jumps. snare: somebody takes one (the cup is left, with crumbs). hats: sugar glints.
# drop: IT'S A SEWING KIT. Buttons, spools, a thimble and a tomato pincushion, until the next drop puts the
# biscuits back.
@preset("103 Biscuit Tin", nmodes=4, every=12, init=["tr=0;"], frame=["tr=tr+(0.06+0.10*energy+0.4*flash)*dt; q31=tr;"])
def p103():
    warp = H_W11 + H_KNOT + H_HASH + H_HSV + H_ROT + """float4 bc_item(float2 q, float ty, float sew, float seed)
{
    float r = length(q);
    float a = atan2(q.y, q.x);
    float grain = 0.90 + 0.10 * tex2D(sampler_noise_hq, q * 9.0 + float2(seed, 0.0)).x;
    float rd = step(r, 0.036 * (1.0 + 0.035 * cos(a * 14.0)));
    float2 re = abs(q) - float2(0.036, 0.021);
    float rc = step(length(max(re, float2(0.0, 0.0))), 0.004);
    float k6 = floor(a * 0.9549 + 0.5) / 0.9549;
    float dim = step(length(q - 0.021 * float2(cos(k6), sin(k6))), 0.0042) + step(r, 0.004);
    float3 b0 = float3(0.90, 0.72, 0.42) * grain * (1.0 - 0.45 * saturate(dim));
    float3 b1 = lerp(float3(0.92, 0.76, 0.46) * grain + float3(1.0, 1.0, 1.0) * 0.5 * step(0.93, bc_hash(floor(q * 500.0))), float3(0.78, 0.05, 0.10) + float3(1.0, 1.0, 1.0) * 0.5 * smoothstep(0.006, 0.0, length(q - float2(-0.004, -0.005))), step(r, 0.014));
    float3 b2 = float3(0.30, 0.16, 0.09) * (0.85 + 0.25 * sin(q.y * 420.0 + 2.0 * sin(q.x * 190.0)));
    float3 b3 = float3(1.0, 0.62, 0.72) * (0.80 + 0.20 * step(0.12, frac(q.x * 110.0)) * step(0.12, frac(q.y * 110.0)));
    float3 b4 = float3(0.32, 0.17, 0.10) * grain * (1.0 - 0.5 * step(length(float2(frac(q.x * 62.0) - 0.5, (abs(q.y) - 0.010) * 62.0)), 0.22));
    float dmd = abs(q.x) / 0.026 + abs(q.y) / 0.014;
    float3 b5 = float3(0.96, 0.86, 0.55) * grain * (1.0 - 0.30 * step(abs(dmd - 0.85), 0.10) - 0.30 * step(dmd, 0.35) - 0.25 * step(-0.003, max(re.x, re.y) + 0.004));
    float3 bis = lerp(lerp(b0, b1, step(0.5, ty)), b2, step(1.5, ty));
    bis = lerp(bis, lerp(lerp(b3, b4, step(3.5, ty)), b5, step(4.5, ty)), step(2.5, ty));
    float bal = lerp(rd, rc, step(2.5, ty));
    bis *= 0.82 + 0.18 * smoothstep(0.040, 0.020, r);
    float3 bc1 = bc_hsv(seed, 0.70, 0.92);
    float holes4 = step(length(abs(q) - float2(0.007, 0.007)), 0.0036);
    float3 s0 = bc1 * (1.0 - 0.25 * step(abs(r - 0.024), 0.002)) * (1.0 - 0.85 * holes4);
    float3 s1 = bc_hsv(seed + 0.4, 0.6, 0.85) * (1.0 - 0.25 * step(abs(r - 0.018), 0.0018)) * (1.0 - 0.85 * step(length(float2(abs(q.x) - 0.007, q.y)), 0.0036));
    float3 s2 = lerp(bc_hsv(seed + 0.2, 0.85, 0.95) * (0.70 + 0.30 * step(0.5, frac(r * 420.0))), float3(0.82, 0.66, 0.42), step(r, 0.014)) * (1.0 - 0.9 * step(r, 0.006));
    float3 s3 = float3(0.76, 0.78, 0.82) * (0.70 + 0.30 * step(0.25, length(frac(q * 190.0) - float2(0.5, 0.5)))) * (0.75 + 0.5 * smoothstep(0.03, 0.0, length(q + float2(0.008, 0.008))));
    float3 s4 = float3(0.86, 0.12, 0.10) * (1.0 - 0.35 * step(abs(frac(a * 0.9549) - 0.5), 0.06)) * (0.75 + 0.25 * smoothstep(0.036, 0.0, r));
    s4 = lerp(s4, float3(0.15, 0.50, 0.15), step(r, 0.008 * (1.0 + 0.5 * cos(a * 5.0))));
    s4 = lerp(s4, float3(1.0, 1.0, 1.0), step(length(frac(q * 70.0 + float2(seed * 7.0, 0.0)) - float2(0.5, 0.5)), 0.13) * step(0.55, bc_hash(floor(q * 70.0 + float2(seed * 7.0, 0.0)))) * step(0.012, r));
    float3 kit = lerp(lerp(s0, s1, step(0.5, ty)), s2, step(1.5, ty));
    kit = lerp(kit, lerp(s3, s4, step(3.5, ty)), step(2.5, ty));
    float kal = lerp(lerp(step(r, 0.030), step(r, 0.024), step(0.5, ty)), lerp(step(r, 0.034), lerp(step(r, 0.026), step(r, 0.036), step(3.5, ty)), step(2.5, ty)), step(1.5, ty));
    return float4(lerp(bis, kit, sew), lerp(bal, kal, sew));
}
float3 bc_cup(float2 q, float3 under, float eaten, float seed)
{
    float r = length(q);
    float a = atan2(q.y, q.x);
    float3 col = lerp(under, float3(0.97, 0.96, 0.92) * (0.72 + 0.28 * step(0.5, frac(a * 3.82))), step(r, 0.048) * step(0.034, r));
    col = lerp(col, float3(0.90, 0.89, 0.84), step(r, 0.034));
    col = lerp(col, float3(0.78, 0.60, 0.34), step(0.94, bc_hash(floor(q * 330.0) + float2(seed, 0.0))) * step(r, 0.030) * eaten);
    return col;
}
shader_body
{
""" + C0 + MODEW(4) + """    float sew = step(0.5, frac(q24 * 0.5));
    float gx = step(0.5, frac(c.x * 9.0));
    float gy = step(0.5, frac(c.y * 9.0));
    float3 cloth = lerp(float3(0.97, 0.95, 0.92), float3(0.80, 0.10, 0.12), 0.5 * (gx + gy)) * (0.93 + 0.07 * tex2D(sampler_noise_hq, c * 5.0).x);
    float2 p = c - float2(0.0, 0.0);
    float rr = length(p);
    float pa = atan2(p.y, p.x);
    cloth *= 1.0 - 0.35 * smoothstep(0.34, 0.27, length(p - float2(0.012, 0.016)));
    float3 tinf = float3(0.05, 0.07, 0.16) * (0.8 + 0.5 * smoothstep(0.27, 0.0, rr));
    float ringi = step(0.062, rr) + step(0.160, rr);
    float n = lerp(1.0, lerp(6.0, 12.0, step(1.5, ringi)), step(0.5, ringi));
    float ringr = lerp(0.0, lerp(0.112, 0.208, step(1.5, ringi)), step(0.5, ringi));
    float rot = q31 * lerp(1.0, -0.6, step(1.5, ringi));
    float kk = floor((pa - rot) / (6.2832 / n) + 0.5);
    float ia = kk * 6.2832 / n + rot;
    float2 ic = ringr * float2(cos(ia), sin(ia));
    float id = ringi * 20.0 + kk - n * floor(kk / n);
    float lay2 = step(0.5, m2);
    float eaten = step(lerp(0.86, 0.38, lay2 * (1.0 - sew)), bc_hash(float2(id, q20 + lay2 * 9.0)));
    float h = bc_hash(float2(id, 3.0 + q24 + lay2 * 5.0));
    float ty = lerp(lerp(floor(h * 5.999), 2.0 * step(0.75, h), lay2), floor(h * 4.999), sew);
    float sc = (1.0 + 0.25 * step(ringi, 0.5)) * (1.0 + 0.10 * q1 * step(0.5, frac((id + q2) * 0.5)));
    float2 ql = bc_rot(p - ic, -ia - 1.5708) / sc;
    float4 it = bc_item(ql, ty, sew, h);
    float3 layer = bc_cup(ql * sc / (1.0 + 0.25 * step(ringi, 0.5)), tinf, eaten, id);
    layer = lerp(layer, float3(0.0, 0.0, 0.0), 0.30 * bc_item(ql - float2(0.004, 0.005), ty, sew, h).w * (1.0 - eaten));
    layer = lerp(layer, it.xyz, it.w * (1.0 - eaten));
    layer += float3(1.0, 1.0, 1.0) * step(0.994, bc_hash(floor(p * 330.0) + float2(q28, 0.0))) * q21 * it.w * 0.7;
    float2 dp = p - float2(0.17 + 0.02 * sin(q11 * 0.8), -0.065);
    float dr = length(dp);
    float3 paper = float3(0.80, 0.65, 0.42) * (0.82 + 0.18 * step(0.5, frac(atan2(dp.y, dp.x) * 9.5))) * (0.9 + 0.1 * tex2D(sampler_noise_hq, dp * 3.0).x);
    paper = lerp(paper, float3(0.25, 0.14, 0.06), bc_words11(bc_rot(dp, -0.25) / float2(0.40, 0.10), 12.0));
    float3 lid = float3(0.07, 0.14, 0.52) * (0.75 + 0.45 * smoothstep(0.30, 0.0, length(p + float2(0.07, 0.08))));
    float kn = tex2D(sampler_fw_bc_knot, float2(pa * 1.2732, (rr - 0.175) * 16.0)).x;
    float3 gold = float3(1.0, 0.80, 0.25) * (0.75 + 0.35 * sin(pa * 3.0 + rr * 30.0 + q11 * 0.6));
    lid = lerp(lid, gold, smoothstep(0.35, 0.6, kn) * step(0.175, rr) * step(rr, 0.235));
    lid = lerp(lid, gold, step(abs(rr - 0.170), 0.003) + step(abs(rr - 0.240), 0.003));
    lid = lerp(lid, gold, bc_words11(p / (float2(0.31, 0.0775) * (1.0 + 0.03 * q1)), 11.0));
    float3 tin = layer;
    tin = lerp(tin, paper, step(dr, 0.262) * lay2);
    float lidw = m0 * (1.0 - sew);
    tin = lerp(tin, lid, lidw);
    float3 col = lerp(cloth, tin, step(rr, 0.262));
    col = lerp(col, lerp(cloth, paper, 0.92), step(dr, 0.262) * step(0.262, rr) * lay2 * (1.0 - lidw));
    col = lerp(col, float3(0.95, 0.76, 0.28) * (0.65 + 0.45 * sin(pa * 2.0 + 1.0) * sin(pa * 2.0 + 1.0)), step(abs(rr - 0.268), 0.007));
    float ci = floor(q10 * 0.25);
    float cty = lerp(ci - 6.0 * floor(ci / 6.0), ci - 5.0 * floor(ci / 5.0), sew);
    float2 qc = bc_rot(c, q31 * 0.6) / (5.2 * (1.0 + 0.04 * q1));
    float4 big = bc_item(qc, cty, sew, bc_hash(float2(ci, 2.0)));
    float3 clo = bc_cup(qc, tinf * 1.3, 1.0, ci);
    clo = lerp(clo, float3(0.0, 0.0, 0.0), 0.30 * bc_item(qc - float2(0.003, 0.004), cty, sew, 0.5).w);
    clo = lerp(clo, big.xyz, big.w);
    clo += float3(1.0, 1.0, 1.0) * step(0.996, bc_hash(floor(c * 200.0) + float2(q28, 0.0))) * q21 * big.w * 0.6;
    col = lerp(col, clo, m3);
    float2 tp = (c - float2(0.0, 0.228)) / float2(0.66, 0.165);
    col = lerp(col, float3(0.05, 0.03, 0.08), smoothstep(0.1, 0.6, bc_words11(tp + float2(-0.006, -0.03), 13.0)) * sew);
    col = lerp(col, float3(1.0, 0.95, 0.30), bc_words11(tp, 13.0) * sew);
    ret = col;
}
"""
    return warp, comp_k(0.3, 0.35, 0.03)


# ================================================================= 104 The Copybook
# A page of a school copybook. Modes: lines, I must not rave in class and I must not drink tea in class, writing themselves one after another
# with the biro, a red tick in the margin for each one done and See me. at the bottom; close on the margin,
# where the doodles draw themselves (a spiral, a star, a cube, RAVE in bubble letters, a heart, a chessboard);
# a page of sums on squared paper that all come to 200, 10/10, Maith thú!; and the back cover with the
# twelve times tables, one square lit at a time.
# kick: the newest tick lands, the lit square moves on. snare: an ink blot. hats: the pen trembles.
# drop: a gold star and An-mhaith!
@preset("104 The Copybook", nmodes=4, every=12, init=["wr=0;"], frame=["wr=wr+(0.35+0.5*energy+1.0*flash)*dt; q31=wr;"])
def p104():
    warp = H_W11 + H_W14 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float bc_seg2(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    return length(pa - ba * saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001)));
}
float bc_tick(float2 p)
{
    return smoothstep(0.0045, 0.0030, min(bc_seg2(p, float2(-0.014, 0.0), float2(-0.004, 0.012)), bc_seg2(p, float2(-0.004, 0.012), float2(0.020, -0.022))));
}
float bc_sumglyph(float s, float a, float b)
{
    float da = floor(a / pow(10.0, 2.0 - clamp(s, 0.0, 2.0)) + 0.001);
    da = da - 10.0 * floor(da / 10.0);
    float db = floor(b / pow(10.0, 2.0 - clamp(s - 6.0, 0.0, 2.0)) + 0.001);
    db = db - 10.0 * floor(db / 10.0);
    float g = -1.0;
    g = lerp(g, da, step(-0.5, s) * step(s, 2.5));
    g = lerp(g, 44.0, step(abs(s - 4.0), 0.5));
    g = lerp(g, db, step(5.5, s) * step(s, 8.5) * step(pow(10.0, 8.0 - clamp(s, 6.0, 8.0)) - 0.5, b));
    g = lerp(g, 45.0, step(abs(s - 10.0), 0.5));
    g = lerp(g, 2.0 * step(s, 12.5), step(11.5, s) * step(s, 14.5));
    return g;
}
float3 bc_lines(float2 c, float P)
{
    float3 col = float3(0.06, 0.06, 0.09) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 2.0).x);
    float j = floor((c.y + 0.262) / 0.052);
    float base = -0.262 + 0.052 * (j + 1.0);
    col = lerp(col, float3(0.10, 0.30, 0.55), step(abs(c.y - base), 0.0012));
    col = lerp(col, float3(0.70, 0.10, 0.12), step(abs(c.x + 0.345), 0.0014));
    float3 biro = float3(0.35, 0.55, 1.0);
    float lpr = saturate(P - j) * step(j, 7.5);
    float2 tl = float2(c.x, c.y - base + 0.016) / float2(0.64, 0.16);
    float tm = lerp(bc_words11(tl, 10.0), bc_words14(tl, 5.0), step(0.25, frac(j * 0.5))) * step(base - 0.047, c.y) * step(c.y, base + 0.008);
    col = lerp(col, biro, tm * step(c.x, -0.32 + 0.64 * lpr) * (0.80 + 0.20 * tex2D(sampler_noise_hq, c * 9.0).x));
    float newest = step(abs(j - floor(P) + 1.0), 0.5);
    float tk = bc_tick((c - float2(-0.415, base - 0.020)) / (1.0 + 0.5 * q1 * newest)) * step(j + 1.0, P) * step(j, 7.5);
    col = lerp(col, float3(0.85, 0.08, 0.08), tk);
    float2 sm = bc_rot(c - float2(0.22, 0.222), -0.10);
    col = lerp(col, float3(0.85, 0.08, 0.08), bc_words11(sm / float2(0.26, 0.065), 8.0) * step(7.6, P));
    float dc = frac(q31 * 0.55 / 7.0) * 7.0;
    float2 d1 = c - float2(-0.425, -0.170);
    float r1 = length(d1);
    float sp = abs(frac((r1 / 0.0034 - atan2(d1.y, d1.x)) * 0.1591549) - 0.5) * 0.0213;
    col = lerp(col, biro, smoothstep(0.0020, 0.0010, sp) * step(r1, 0.004 + 0.040 * saturate(dc)));
    float2 d2 = c - float2(-0.425, -0.055);
    float st = bc_glyphs(d2 / 0.085, 58.0);
    col = lerp(col, biro, step(abs(st - 0.5), 0.22) * step(frac(atan2(d2.y, d2.x) * 0.1591549 + 0.5), saturate(dc - 1.0)));
    float2 d3 = c - float2(-0.430, 0.050);
    float cu = min(abs(max(abs(d3.x), abs(d3.y)) - 0.022), abs(max(abs(d3.x - 0.014), abs(d3.y + 0.014)) - 0.022));
    cu = min(cu, min(min(bc_seg2(d3, float2(-0.022, -0.022), float2(-0.008, -0.036)), bc_seg2(d3, float2(0.022, -0.022), float2(0.036, -0.036))), min(bc_seg2(d3, float2(0.022, 0.022), float2(0.036, 0.008)), bc_seg2(d3, float2(-0.022, 0.022), float2(-0.008, 0.008)))));
    col = lerp(col, biro, smoothstep(0.0020, 0.0010, cu) * step(d3.x + d3.y * 0.3, -0.05 + 0.11 * saturate(dc - 2.0)));
    float2 d4 = (c - float2(-0.478, 0.150)) / 0.030;
    float li = floor(d4.x);
    float rv = bc_glyphs(float2(frac(d4.x) - 0.5, d4.y / 1.25), lerp(lerp(27.0, 10.0, step(0.5, li)), lerp(31.0, 14.0, step(2.5, li)), step(1.5, li))) * step(0.0, d4.x) * step(d4.x, 4.0);
    col = lerp(col, biro, step(abs(rv - 0.5), 0.25) * step(d4.x, 4.0 * saturate(dc - 3.0)));
    float2 d5 = c - float2(-0.425, 0.225);
    float ht = bc_glyphs(d5 / 0.060, 57.0);
    col = lerp(col, float3(0.85, 0.08, 0.08), step(abs(ht - 0.5), 0.25) * step(frac(atan2(d5.y, d5.x) * 0.1591549 + 0.5), saturate(dc - 4.0)));
    col = lerp(col, biro, smoothstep(0.0020, 0.0010, bc_seg2(d5, float2(-0.045, 0.020), float2(-0.045 + 0.09 * saturate(dc - 4.6), 0.020 - 0.04 * saturate(dc - 4.6)))) * step(4.6, dc));
    float2 d6 = (c - float2(-0.320, 0.215)) / 0.012;
    float chk = step(0.0, d6.x) * step(d6.x, 4.0) * step(0.0, d6.y) * step(d6.y, 4.0) * step(0.5, frac((floor(d6.x) + floor(d6.y)) * 0.5)) * step(floor(d6.x) + floor(d6.y) * 4.0, 16.0 * saturate(dc - 5.5));
    col = lerp(col, biro, chk * (0.7 + 0.3 * step(0.3, frac((d6.x + d6.y) * 3.0))));
    float blot = smoothstep(0.012, 0.008, length(c - float2(bc_hash(float2(q20, 1.0)) - 0.5, (bc_hash(float2(q20, 2.0)) - 0.5) * 0.4) * 0.7) + 0.004 * sin(atan2(c.y, c.x) * 9.0)) * step(0.4, q19);
    col = lerp(col, biro * 0.7, blot);
    float jw = floor(P);
    float2 pt = float2(-0.32 + 0.64 * frac(P), -0.262 + 0.052 * (jw + 1.0) - 0.012) + 0.002 * q21 * float2(sin(q11 * 60.0), cos(q11 * 47.0));
    float pen = bc_seg2(c, pt, pt + float2(0.10, -0.13));
    col = lerp(col, lerp(float3(0.10, 0.20, 0.75), float3(0.85, 0.90, 1.0), step(abs(pen - 0.003), 0.0015)), step(pen, 0.0065) * step(jw, 7.5));
    return col;
}
shader_body
{
""" + C0R + MODEW(4) + """    float P = frac(q31 / 9.5) * 9.5;
    float2 cz = lerp(c, c / 2.3 + float2(-0.325, 0.0), m1);
    float3 lines = bc_lines(cz, P);
    float3 sums = float3(0.06, 0.06, 0.09) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 2.0).x);
    sums = lerp(sums, float3(0.10, 0.22, 0.34), saturate(step(abs(frac(c.x / 0.026) - 0.5), 0.02) + step(abs(frac(c.y / 0.026) - 0.5), 0.02)) * 0.8);
    float rj = floor((c.y + 0.235) / 0.078);
    float ry = -0.235 + 0.078 * (rj + 0.5);
    float pg = floor(q31 / 9.5);
    float av = 101.0 + floor(bc_hash(float2(rj, pg)) * 98.0);
    float sx = (c.x + 0.34) / 0.036;
    float sg = bc_sumglyph(floor(sx), av, 200.0 - av);
    float solved = step(rj + 1.0, P * 0.6);
    float show = step(-0.5, sg) * step(0.0, rj) * step(rj, 4.5) * lerp(1.0, solved, step(11.5, floor(sx)));
    float gm = step(0.5, bc_glyphs(float2(frac(sx) - 0.5, (c.y - ry) / 0.046), max(sg, 0.0))) * show;
    sums = lerp(sums, float3(0.35, 0.55, 1.0), gm);
    float newest = step(abs(rj - floor(P * 0.6) + 1.0), 0.5);
    sums = lerp(sums, float3(0.85, 0.08, 0.08), bc_tick((c - float2(0.275, ry - 0.004)) / (1.3 * (1.0 + 0.5 * q1 * newest))) * solved * step(0.0, rj) * step(rj, 4.5));
    float2 tn = bc_rot(c - float2(0.385, -0.215), -0.15) / 0.034;
    float tl = floor(tn.x + 2.5);
    float tgi = lerp(step(abs(tl), 0.5) + step(abs(tl - 3.0), 0.5), 40.0, step(abs(tl - 2.0), 0.5));
    float ten = step(0.5, bc_glyphs(float2(frac(tn.x + 2.5) - 0.5, tn.y / 1.3), tgi)) * step(0.0, tl) * step(tl, 4.5) * step(3.0, P);
    sums = lerp(sums, float3(0.85, 0.08, 0.08), ten);
    sums = lerp(sums, float3(0.85, 0.08, 0.08), bc_words11(bc_rot(c - float2(0.33, 0.215), -0.10) / float2(0.30, 0.075), 7.0) * step(3.0, P));
    float hb = frac(0.02 + q24 * 0.23);
    float3 cover = bc_hsv(hb, 0.75, 0.22) * (0.70 + 0.30 * tex2D(sampler_noise_hq, c * 2.5).x);
    float2 tg = float2((c.x + 0.40) / 0.0615, (c.y + 0.25) / 0.0385);
    float2 ti = floor(tg);
    float inpan = step(0.0, tg.x) * step(tg.x, 13.0) * step(0.0, tg.y) * step(tg.y, 13.0);
    float prod = max(ti.x, 1.0) * max(ti.y, 1.0);
    float slot = floor(frac(tg.x) * 3.6 - 0.3);
    float dg = floor(prod / pow(10.0, 2.0 - clamp(slot, 0.0, 2.0)) + 0.001);
    float hi = 1.0 + q2 - 12.0 * floor(q2 / 12.0);
    float hj = 1.0 + floor(q2 / 12.0) - 12.0 * floor(floor(q2 / 12.0) / 12.0);
    float3 pan = float3(0.05, 0.05, 0.07);
    pan = lerp(pan, bc_hsv(hb + 0.5, 0.60, 0.30), saturate(step(abs(ti.x - hi), 0.5) + step(abs(ti.y - hj), 0.5)));
    pan = lerp(pan, float3(1.0, 0.92, 0.20), step(abs(ti.x - hi), 0.5) * step(abs(ti.y - hj), 0.5));
    pan = lerp(pan, bc_hsv(hb, 0.7, 0.32), saturate(step(ti.x, 0.5) + step(ti.y, 0.5)));
    pan = lerp(pan, float3(0.20, 0.20, 0.24), saturate(step(frac(tg.x), 0.03) + step(frac(tg.y), 0.05)));
    float dgm = step(0.5, bc_glyphs(float2(frac(frac(tg.x) * 3.6 - 0.3) - 0.5, (frac(tg.y) - 0.5) * 1.05), dg - 10.0 * floor(dg / 10.0)));
    float dshow = step(0.0, slot) * step(slot, 2.5) * step(pow(10.0, 2.0 - clamp(slot, 0.0, 2.0)) - 0.5, prod) * (1.0 - step(ti.x + ti.y, 0.5));
    pan = lerp(pan, float3(0.80, 0.85, 1.0), dgm * dshow);
    cover = lerp(cover, pan, inpan);
    float3 col = lines * saturate(m0 + m1) + sums * m2 + cover * m3;
    float star = step(q30, 3.5);
    float2 sq = bc_rot(c - float2(0.24, -0.02), 0.25 + 0.4 * q23) / (0.30 * (1.0 + 0.3 * q23));
    float sg2 = bc_glyphs(sq, 58.0);
    col = lerp(col, float3(0.55, 0.38, 0.05), smoothstep(0.30, 0.45, sg2) * star);
    col = lerp(col, float3(1.0, 0.82, 0.15) * (0.85 + 0.25 * sin(sq.x * 9.0 - sq.y * 7.0 + q11 * 4.0)), smoothstep(0.50, 0.56, sg2) * star);
    col = lerp(col, float3(0.85, 0.08, 0.08), bc_words11(bc_rot(c - float2(0.24, 0.17), -0.08) / float2(0.34, 0.085), 9.0) * star);
""" + rough_tail("0.80") + """    ret = col;
}
"""
    return warp, comp_tape(0.40, 0.55, 0.02)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

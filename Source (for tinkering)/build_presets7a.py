"""Bog Couture Vol. 8 'Thirty More', part A: screens and telly (presets 85-94).

Same pattern as Vol. 7 (build_presets6.py, which this builds on): every preset is several scenes; modes() moves
to another scene every dozen or so capped flashes and on every drop; MODEW(n) gives each scene's weight in the
shader (q14 scene, q15 previous scene, q16 eased mix). q13, q17, q18, q31 and q32 are free for counters.
Run with part of a preset's name to build just that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k
pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases

V7.PRESETS.clear()                    # this file builds only its own presets

# ---- the rough-up after the Denon test (dark, distorted, taped). C0R: C0 with the picture wobbling on the kick
# and snare. rough_tail(): trails (the last frame zoomed out a little, fading) and grain; put it before ret = col.
# comp_tape(): comp_k with the shared tape drop (tape_drop.py) and the night grade.
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE  # noqa: E402

C0R = C0 + """    c += float2(sin(c.y * 23.0 + q11 * 3.1), cos(c.x * 19.0 - q11 * 2.3)) * (0.002 + 0.008 * q1 + 0.010 * q19);
"""


def rough_tail(decay="0.80"):
    return """    float2 rfz = c * (0.975 - 0.02 * q1) + float2(0.004 * sin(q11 * 0.7), 0.003 * cos(q11 * 0.9));
    float3 rpv = tex2D(sampler_main, rfz / aspect.xy + float2(0.5, 0.5)).xyz;
    col = max(col, rpv * (%s));
    float rgr = frac(sin(dot(floor(uv * texsize.xy) + float2(floor(q11 * 61.0), 0.0), float2(12.9898, 78.233))) * 43758.5453);
    col *= 0.88 + 0.12 * rgr;
""" % decay


def comp_tape(glow=0.4, vig=0.5, punch=0.03, grade=NIGHT_GRADE):
    return H_TAPE + """shader_body
{
    uv = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);
""" % punch + TAPE_UV + "    uv = tuv;\n" + COMP_POST.replace("GLOW", "%.2f" % glow) + TAPE_POST + grade + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(c, c);
    ret = col;
}
""" % vig


# ---- shared by several presets in this file
# bc_num: a whole number in glyph digits. p.x counts digit slots (a slot is 0.66 of the glyph's height), p.y is
# -0.5..0.5 over the glyph's height, nd is how many digits to show (leading zeros included).
H_NUM = """float bc_num(float2 p, float v, float nd)
{
    float k = floor(p.x);
    float dv = floor(v / pow(10.0, nd - 1.0 - k) + 0.001);
    dv = dv - 10.0 * floor(dv / 10.0);
    return bc_glyphs(float2((frac(p.x) - 0.5) * 0.66, p.y), dv) * step(0.0, p.x) * step(p.x, nd);
}
"""
# bc_str4: up to four glyphs in a row (same slots as bc_num); n is how many of them to draw.
H_STR = """float bc_str4(float2 p, float g0, float g1, float g2, float g3, float n)
{
    float k = floor(p.x);
    float idx = lerp(lerp(g0, g1, step(0.5, k)), lerp(g2, g3, step(2.5, k)), step(1.5, k));
    return bc_glyphs(float2((frac(p.x) - 0.5) * 0.66, p.y), idx) * step(0.0, p.x) * step(p.x, n);
}
"""
# the weather map of Ireland from Bogtext page 2, as a mask: p runs 0..1 across the map's 14 x 17 teletext cells
H_EIRE = H_TTXS + """float bc_eire(float2 p)
{
    float inb = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float2 q = float2(p.x * 0.35, (4.0 + p.y * 17.0) / 25.0);
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2((2.0 + q.x) * 0.25, q.y / 3.0)).y) * inb;
}
"""


# ================================================================= 85 Lotto Drum
# Saturday night, the draw. Ten numbered balls that fly between four arrangements: tumbling in the glass drum,
# one shot out to the side on every kick; the line of six drawn balls, the newest one hopping; one ball close up
# with the rest in orbit; and raining down behind IT COULD BE YOU and TAKE THE GAMBLE. Numbers change every eight kicks.
# kick: a ball pops. snare: the studio rays step round. hats: glitter. drop: jackpot, every ball gold with a
# star on it until the fourth flash, and the drum bursts.
H_BALL = """float4 bc_ball(float2 p, float num, float3 tint, float star)
{
    float r = length(p);
    float zz = sqrt(max(1.0 - r * r, 0.0));
    float3 col = tint * (0.45 + 0.55 * zz) + float3(1.0, 1.0, 1.0) * smoothstep(0.40, 0.0, length(p - float2(-0.38, -0.42))) * 0.5;
    float2 q = p / 0.58;
    float disc = smoothstep(1.0, 0.94, length(q));
    float tens = floor(num / 10.0 + 0.001);
    float ones = num - 10.0 * tens;
    float two = step(9.5, num);
    float g = bc_glyphs(float2(q.x + 0.30 * two, q.y) / 1.35, lerp(ones, tens, two)) + two * bc_glyphs(float2(q.x - 0.30, q.y) / 1.35, ones);
    g = lerp(g, bc_glyphs(q / 1.5, 58.0), star);
    col = lerp(col, float3(1.0, 1.0, 1.0) * (0.78 + 0.22 * zz), disc);
    col = lerp(col, float3(0.05, 0.04, 0.10), saturate(g) * disc);
    return float4(col, smoothstep(1.0, 0.95, r));
}
"""


@preset("85 Lotto Drum", nmodes=4, every=12, init=["lt=0;"], frame=["lt=lt+(0.8+1.6*energy+3.0*flash)*dt; q31=lt;"])
def p85():
    warp = H_GLYPH + H_W10 + H_W14 + H_HASH + H_HSV + H_ROT + H_BALL + """shader_body
{
""" + C0R + MODEW(4) + """    float hb = frac(0.62 + q24 * 0.17);
    float jack = step(q30, 3.5);
    float t = q31;
    float ra = atan2(c.y, c.x);
    float3 col = lerp(bc_hsv(hb, 0.85, 0.14), bc_hsv(hb + 0.08, 0.9, 0.04), step(0.5, frac(ra * 1.9099 + q11 * 0.03 + q20 * 0.25)));
    col *= 1.0 - 1.2 * dot(c, c);
    col += float3(1.0, 0.95, 0.8) * step(0.993, bc_hash(floor(c * 90.0) + float2(q28, 0.0))) * (0.2 + 0.8 * q21);
    float2 dc = float2(0.0, -0.025);
    float dr = length(c - dc);
    float glass = smoothstep(0.006, 0.002, abs(dr - 0.228)) + 0.10 * step(dr, 0.228) + smoothstep(0.03, 0.0, abs(dr - 0.205)) * 0.25 * step(c.x, -0.05) * step(c.y, 0.0);
    col = lerp(col, bc_hsv(hb + 0.5, 0.30, 0.85), saturate(glass) * m0);
    col = lerp(col, float3(0.70, 0.74, 0.82), step(abs(abs(c.x) - 0.09 - (c.y - 0.20) * 0.8), 0.006) * step(0.20, c.y) * m0);
    float sel = q2 - 10.0 * floor(q2 / 10.0);
    float bnc = q2 - 6.0 * floor(q2 / 6.0);
    float fi = 0.0;
    for (int i = 0; i < 10; i++)
    {
        float h1 = bc_hash(float2(fi, 3.0));
        float h2 = bc_hash(float2(fi, 8.0));
        float isel = step(abs(fi - sel), 0.5);
        float a0 = fi * 0.6283 + t * (0.9 + 0.5 * h1);
        float2 p0 = dc + float2(cos(a0), sin(a0 * 1.3 + h2 * 6.0)) * (0.05 + 0.12 * abs(sin(t * 0.6 + fi * 1.7))) * (1.0 + 1.6 * q23);
        p0 = lerp(p0, float2(0.36, 0.16), isel * q1);
        float2 p1 = float2((fi - 2.5) * 0.155, -0.03 - 0.05 * q1 * step(abs(fi - bnc), 0.5) + 0.6 * step(5.5, fi));
        float oa = fi * 0.698 + t * 0.25;
        float2 p2 = float2(cos(oa) * 0.43, sin(oa) * 0.23) * step(0.5, fi);
        float2 p3 = float2(h1 - 0.5, frac(t * 0.07 * (0.6 + h2) + h2) * 0.80 - 0.40);
        float2 bp = p0 * m0 + p1 * m1 + p2 * m2 + p3 * m3;
        float br = (0.038 + 0.02 * isel * q1) * m0 + 0.066 * m1 + lerp(0.20 * (1.0 + 0.05 * q1), 0.030, step(0.5, fi)) * m2 + 0.045 * m3;
        float num = 1.0 + floor(bc_hash(float2(fi, floor((q2 + fi * 3.0) / 8.0))) * 46.99);
        float3 tint = lerp(bc_hsv(h1 + q24 * 0.13, 0.8, 1.0), float3(1.0, 0.8, 0.15), jack);
        float2 lp = bc_rot((c - bp) / br, 0.5 * sin(t * (1.0 + h1) + fi) * (1.0 - m1));
        if (dot(lp, lp) < 1.5)
        {
            float4 b = bc_ball(lp, num, tint, jack);
            col = lerp(col, float3(0.0, 0.0, 0.0), 0.35 * smoothstep(1.15, 0.8, length((c - bp - float2(0.006, 0.010)) / br)));
            col = lerp(col, b.xyz, b.w);
        }
        fi += 1.0;
    }
    float2 tp = c / (float2(0.94, 0.235) * (1.0 + 0.04 * q1));
    float gam = step(0.5, frac(q2 / 16.0));
    col = lerp(col, float3(0.03, 0.02, 0.08), smoothstep(0.0, 0.5, lerp(bc_words10(tp + float2(-0.006, -0.03), 0.0), bc_words14(tp + float2(-0.006, -0.03), 4.0), gam)) * m3);
    col = lerp(col, float3(1.0, 0.92, 0.25), lerp(bc_words10(tp, 0.0), bc_words14(tp, 4.0), gam) * m3);
    float2 cp = (c - float2(0.0, 0.215)) / float2(0.52, 0.13);
    col = lerp(col, float3(1.0, 1.0, 1.0), lerp(bc_words10(cp, 0.0), bc_words14(cp, 4.0), gam) * m1);
""" + rough_tail() + """    ret = col;
}
"""
    return warp, comp_tape(0.5, 0.6, 0.03)


# ================================================================= 86 Bingo Night
# The parish hall on bingo night. Modes: your card, numbers getting dabbed as the game goes and the dabber
# coming down on the kick; the caller's ball, a new number every four kicks, with TWO FAT LADIES and LEGS ELEVEN
# coming up more often than chance allows; the board of all ninety on the wall, lighting as they are called;
# and nine cards at once under EYES DOWN. snare: the card gets a knock. hats: the carpet twinkles.
# drop: FULL HOUSE! Every number dabbed, and confetti, until the fourth flash; then a new game in a new ink.
H_CARD = """float3 bc_card(float2 g, float card, float prog, float3 dabc)
{
    float2 id = floor(g);
    float2 f = frac(g) - float2(0.5, 0.5);
    float has = step(bc_hash(id + float2(card * 7.0, 1.0)), 0.56);
    float tens = id.x;
    float one = step(tens, 0.5);
    float ones = max(floor(bc_hash(id + float2(card * 3.0, 9.0)) * 9.99), one);
    float gl = bc_glyphs(float2(f.x + 0.19, f.y) / 0.92, tens) * (1.0 - one) + bc_glyphs(float2(f.x - 0.19 * (1.0 - one), f.y) / 0.92, ones);
    float3 col = lerp(float3(0.84, 0.89, 0.97), float3(0.98, 0.97, 0.92), has);
    col = lerp(col, float3(0.06, 0.07, 0.22), saturate(gl) * has);
    col = lerp(col, float3(0.12, 0.18, 0.50), step(0.455, max(abs(f.x), abs(f.y))));
    float dab = has * step(bc_hash(id + float2(card * 5.0, 4.0)), prog) * smoothstep(0.40, 0.34, length(f) + 0.04 * sin(atan2(f.y, f.x) * 5.0 + id.x * 2.0 + id.y));
    col = lerp(col, col * dabc, dab * 0.9);
    return col;
}
"""


@preset("86 Bingo Night", nmodes=4, every=12)
def p86():
    warp = H_GLYPH + H_W10 + H_HASH + H_HSV + H_ROT + H_CARD + """shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.88 + q24 * 0.21);
    float3 dabc = bc_hsv(hb, 0.70, 1.0);
    float full = step(q30, 3.5);
    float game = floor(q2 / 64.0) + q24 * 3.0;
    float prog = saturate(frac(q2 / 64.0) * 1.1 + full);
    float callk = floor(q2 / 4.0);
    float sp = callk - 4.0 * floor(callk / 4.0);
    float cnum = lerp(lerp(1.0 + floor(bc_hash(float2(callk, 5.0)) * 89.99), 11.0, step(1.5, sp) * step(sp, 2.5)), 88.0, step(sp, 0.5));
    float ctens = floor(cnum / 10.0 + 0.001);
    float cones = cnum - 10.0 * ctens;
    float2 cj = bc_rot(c, 0.02 * q19 * (q27 - 0.5));
    float2 cp = bc_rot(c, 0.7854) * 14.0;
    float3 col = lerp(bc_hsv(hb + 0.45, 0.45, 0.22), bc_hsv(hb + 0.55, 0.50, 0.30), step(0.5, frac(floor(cp.x) * 0.5 + floor(cp.y) * 0.5)));
    col += bc_hsv(hb + 0.5, 0.3, 1.0) * smoothstep(0.12, 0.0, length(frac(cp) - float2(0.5, 0.5))) * 0.10 * (1.0 + 2.0 * q21);
    col *= 1.0 - 0.9 * dot(c, c);
    float2 g0 = (cj - float2(-0.42, -0.19)) / float2(0.09333, 0.105);
    float in0 = step(0.0, g0.x) * step(g0.x, 9.0) * step(0.0, g0.y) * step(g0.y, 3.0);
    float2 e0 = abs(cj - float2(0.0, -0.0325)) - float2(0.435, 0.1725);
    float3 s0 = lerp(col, float3(0.0, 0.0, 0.0), 0.4 * step(max(abs(cj.x - 0.008) - 0.435, abs(cj.y + 0.0225) - 0.1725), 0.0));
    s0 = lerp(s0, float3(0.12, 0.18, 0.50), step(max(e0.x, e0.y), 0.0));
    s0 = lerp(s0, bc_card(g0, game, prog, dabc), in0);
    float lk = floor(bc_hash(float2(q2, 1.0)) * 8.99);
    float lr = floor(bc_hash(float2(q2, 2.0)) * 2.99);
    float2 dpos = float2(-0.42 + (lk + 0.5) * 0.09333, -0.19 + (lr + 0.5) * 0.105);
    float2 dq = bc_rot(cj - dpos, -0.6) + float2(0.0, 0.05 * (1.0 - q1));
    s0 = lerp(s0, dabc * 0.8, step(length(dq - float2(0.0, -0.016)), 0.021));
    s0 = lerp(s0, float3(0.92, 0.92, 0.95), step(abs(dq.x), 0.022) * step(abs(dq.y + 0.036), 0.010));
    s0 = lerp(s0, lerp(dabc * 0.55, dabc, smoothstep(0.03, -0.01, dq.x)), step(abs(dq.x), 0.030) * step(abs(dq.y + 0.115), 0.075));
    float2 bq = c / (0.15 * (1.0 + 0.06 * q1));
    float bl = length(bq);
    float3 s1 = lerp(col, dabc, smoothstep(1.0, 0.97, bl));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), smoothstep(0.80, 0.77, bl));
    float one1 = step(cnum, 9.5);
    float cg = bc_glyphs(float2(bq.x + 0.33 * (1.0 - one1), bq.y) / 1.25, lerp(ctens, cones, one1)) + (1.0 - one1) * bc_glyphs(float2(bq.x - 0.33, bq.y) / 1.25, cones);
    s1 = lerp(s1, float3(0.06, 0.05, 0.15), saturate(cg));
    float2 np = (c - float2(0.0, 0.222)) / float2(0.50, 0.125);
    float nick = bc_words10(np, 1.0) * step(sp, 0.5) + bc_words10(np, 2.0) * step(1.5, sp) * step(sp, 2.5);
    s1 = lerp(s1, float3(1.0, 0.95, 0.3), saturate(nick));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), bc_words10((c - float2(0.0, -0.222)) / float2(0.40, 0.10), 4.0));
    float2 g2 = (c - float2(-0.42, -0.25)) / float2(0.084, 0.0555);
    float in2 = step(0.0, g2.x) * step(g2.x, 10.0) * step(0.0, g2.y) * step(g2.y, 9.0);
    float2 id2 = floor(g2);
    float2 f2 = frac(g2) - float2(0.5, 0.5);
    float fx2 = f2.x * 1.514;
    float n2 = id2.y * 10.0 + id2.x + 1.0;
    float t2 = floor(n2 / 10.0 + 0.001);
    float two2 = step(0.5, t2);
    float lit = step(bc_hash(float2(n2, game + 11.0)), prog);
    float now2 = step(abs(n2 - cnum), 0.5);
    float gl2 = bc_glyphs(float2(fx2 + 0.22, f2.y) / 0.95, t2) * two2 + bc_glyphs(float2(fx2 - 0.22 * two2, f2.y) / 0.95, n2 - 10.0 * t2);
    float3 s2 = lerp(col, float3(0.10, 0.02, 0.03), in2);
    float3 lampc = lerp(float3(0.30, 0.08, 0.06), float3(1.0, 0.85, 0.15), lit);
    lampc = lerp(lampc, float3(1.0, 1.0, 1.0), now2 * (0.5 + 0.5 * q1));
    s2 = lerp(s2, lampc, saturate(gl2) * in2);
    s2 = lerp(s2, float3(0.25, 0.05, 0.05), step(0.47, max(abs(f2.x), abs(f2.y))) * in2);
    float2 tg = float2(c.x + 0.5, c.y + 0.28125) / float2(0.3333, 0.1875);
    float2 tid = floor(tg);
    float2 tf = frac(tg);
    float2 g3 = (tf - float2(0.05, 0.23)) / float2(0.1, 0.18);
    float in3 = step(0.0, g3.x) * step(g3.x, 9.0) * step(0.0, g3.y) * step(g3.y, 3.0);
    float3 s3 = lerp(col, bc_card(g3, game + 1.0 + tid.x * 3.0 + tid.y * 7.0, saturate(frac(prog + bc_hash(tid)) + full), dabc), in3);
    float2 ep = c / (float2(0.90, 0.225) * (1.0 + 0.04 * q1));
    float band3 = step(abs(c.y), 0.072 + 0.006 * sin(c.x * 40.0 + q11 * 2.0));
    s3 = lerp(s3, float3(0.10, 0.03, 0.18), band3 * 0.92);
    s3 = lerp(s3, float3(1.0, 0.85, 0.15), band3 * step(abs(abs(c.y) - 0.066), 0.004));
    s3 = lerp(s3, float3(0.03, 0.02, 0.10), smoothstep(0.0, 0.5, bc_words10(ep + float2(-0.008, -0.04), 4.0)));
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_words10(ep, 4.0));
    col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float2 fp = bc_rot(c, -0.06) / (float2(0.96, 0.24) * (1.0 + 0.06 * q1));
    col = lerp(col, float3(0.03, 0.02, 0.10), smoothstep(0.0, 0.5, bc_words10(fp + float2(-0.008, -0.04), 3.0)) * full);
    col = lerp(col, float3(1.0, 0.9, 0.2), bc_words10(fp, 3.0) * full);
    float2 cf = floor(c * 42.0);
    col = lerp(col, bc_hsv(bc_hash(cf), 0.8, 1.0), step(0.985, bc_hash(cf + float2(floor(q11 * 12.0), 3.0))) * full);
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.35, 0.03)


# ================================================================= 87 The Sunday Pitch
# Championship Sunday. Modes: the pitch from the top of the stand, thirty dots and the ball going from end to
# end; the scoreboard, CATS against THEM, the points going up as the tune goes on; behind the goals as the ball
# comes over the bar on every kick and the umpire's white flag goes up; and UP THE PARISH on the flag, the crowd
# doing the wave. snare: a ring round the ball. drop: a goal. The green flag, one on the scoreboard, every player
# on the pitch piles in on the ball, and the teams change ends (and colours).
@preset("87 The Sunday Pitch", nmodes=4, every=12, init=["pt=0; kp=1;"],
        frame=["pt=pt+(0.5+1.0*energy+2.5*flash)*dt; kp=if(isbeat,0,min(kp+dt*1.8,1)); q31=pt; q32=kp;"])
def p87():
    warp = H_GLYPH + H_STR + H_W13 + H_HASH + H_HSV + H_ROT + """float bc_ln(float d)
{
    return smoothstep(0.0032, 0.0014, abs(d));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.02 + q24 * 0.5);
    float3 homec = bc_hsv(hb, 0.85, 1.0);
    float3 awayc = bc_hsv(hb + 0.58, 0.80, 1.0);
    float t = q31;
    float goal = step(q30, 2.5);
    float ax = abs(c.x);
    float ay = abs(c.y);
    float inp = step(ax, 0.46) * step(ay, 0.25);
    float3 grass = lerp(float3(0.10, 0.42, 0.14), float3(0.14, 0.50, 0.17), step(0.5, frac(c.x * 6.5))) * (0.92 + 0.08 * bc_hash(floor(c * 300.0)));
    float3 s0 = lerp(float3(0.05, 0.20, 0.08), grass, inp);
    float wl = bc_ln(ax - 0.46) * step(ay, 0.25) + bc_ln(ay - 0.25) * step(ax, 0.46) + (bc_ln(c.x) + bc_ln(ax - 0.377) + bc_ln(ax - 0.333) + bc_ln(ax - 0.174)) * step(ay, 0.25);
    wl += (bc_ln(max(0.431 - ax, ay - 0.045)) + bc_ln(max(0.377 - ax, ay - 0.085))) * step(ax, 0.46);
    wl += bc_ln(length(float2(ax - 0.333, c.y)) - 0.06) * step(ax, 0.333);
    s0 = lerp(s0, float3(0.95, 0.97, 0.95), saturate(wl) * 0.9);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), step(abs(ax - 0.466), 0.004) * step(ay, 0.022));
    float2 ball = float2(0.36 * sin(t * 0.45), 0.16 * sin(t * 0.71 + 1.0));
    float fi = 0.0;
    for (int i = 0; i < 30; i++)
    {
        float team = step(14.5, fi);
        float k = fi - 15.0 * team;
        float lv = step(0.5, k) + step(3.5, k) + step(6.5, k) + step(8.5, k) + step(11.5, k);
        float first = step(0.5, lv) + 3.0 * step(1.5, lv) + 3.0 * step(2.5, lv) + 2.0 * step(3.5, lv) + 3.0 * step(4.5, lv);
        float cnt = 1.0 + 2.0 * step(0.5, lv) - step(2.5, lv) * step(lv, 3.5);
        float2 pp = float2((-0.43 + lv * 0.155) * (1.0 - 2.0 * team), (k - first - (cnt - 1.0) * 0.5) * 0.13);
        pp += float2(sin(t * 1.3 + fi * 2.1), cos(t * 1.1 + fi * 1.7)) * 0.022;
        float prox = smoothstep(0.30, 0.0, length(pp - ball));
        pp = lerp(pp, ball + float2(cos(fi * 2.4), sin(fi * 2.4)) * 0.03, saturate(0.45 * prox + 0.9 * q23) * step(0.5, k));
        float d = length(c - pp);
        float3 kit = lerp(lerp(homec, awayc, team), float3(1.0, 0.9, 0.2), step(k, 0.5));
        s0 = lerp(s0, float3(0.02, 0.05, 0.02), smoothstep(0.0125, 0.0105, d));
        s0 = lerp(s0, kit, smoothstep(0.0095, 0.0075, d));
        fi += 1.0;
    }
    float bd = length(c - ball);
    s0 += float3(1.0, 1.0, 1.0) * smoothstep(0.005, 0.0, abs(bd - 0.02 - (1.0 - q19) * 0.07)) * q19;
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), smoothstep(0.0075, 0.0055, bd));
    float3 s1 = lerp(float3(0.30, 0.50, 0.80), float3(0.65, 0.80, 0.95), saturate(0.5 - c.y * 2.0));
    s1 = lerp(s1, float3(0.10, 0.35, 0.12), step(0.20, c.y));
    s1 = lerp(s1, float3(0.45, 0.45, 0.48), step(abs(ax - 0.30), 0.012) * step(0.10, c.y));
    float2 be = abs(c - float2(0.0, -0.03)) - float2(0.40, 0.19);
    s1 = lerp(s1, float3(0.88, 0.88, 0.82), step(max(be.x, be.y), 0.012));
    s1 = lerp(s1, float3(0.04, 0.07, 0.05), step(max(be.x, be.y), 0.0));
    float gh = q24 - 10.0 * floor(q24 / 10.0);
    float ph = floor(q10 / 3.0) - 30.0 * floor(q10 / 90.0);
    float pt1 = floor(ph / 10.0 + 0.001);
    float2 r1 = float2((c.x + 0.36) / 0.0792, (c.y + 0.115) / 0.12);
    float2 r2 = float2((c.x + 0.36) / 0.0792, (c.y - 0.045) / 0.12);
    float sb = bc_str4(r1, 12.0, 10.0, 29.0, 28.0, 4.0) + bc_str4(r1 - float2(4.8, 0.0), gh, 41.0, pt1, ph - 10.0 * pt1, 4.0);
    sb += bc_str4(r2, 29.0, 17.0, 14.0, 22.0, 4.0) + bc_str4(r2 - float2(4.8, 0.0), 0.0, 41.0, 0.0, 3.0, 4.0);
    s1 = lerp(s1, float3(0.97, 0.97, 0.90), saturate(sb));
    float3 s2 = lerp(float3(0.35, 0.55, 0.85), float3(0.75, 0.86, 0.96), saturate(c.y * 2.0 + 0.6));
    float2 cg = float2(c.x * 46.0, (c.y - 0.17) * 46.0);
    float crow = floor(cg.y);
    float ccol = floor(cg.x + 0.5 * crow);
    float2 cf = float2(frac(cg.x + 0.5 * crow) - 0.5, frac(cg.y) - 0.5 + 0.12 * sin(q11 * 6.0 + ccol * 1.7) * (0.3 + q1));
    float3 crowd = bc_hsv(bc_hash(float2(ccol, crow)) * 0.2 + hb, 0.7, 0.9) * smoothstep(0.42, 0.30, length(cf)) + float3(0.08, 0.08, 0.10);
    s2 = lerp(s2, crowd, step(0.17, c.y));
    float net = step(ax, 0.115) * step(0.075, c.y) * step(c.y, 0.17) * saturate(step(0.9, frac(c.x * 60.0)) + step(0.9, frac(c.y * 60.0)));
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), net * 0.6);
    float ph2 = q32;
    float2 bp = float2(lerp((bc_hash(float2(q2, 4.0)) - 0.5) * 0.6, (bc_hash(float2(q2, 6.0)) - 0.5) * 0.15, ph2), lerp(0.30, lerp(-0.10, 0.12, goal), ph2) - 0.25 * sin(ph2 * 3.14159) * (1.0 - goal));
    float bdd = length(c - bp) / lerp(0.055, 0.016, ph2);
    float3 ballc = float3(1.0, 1.0, 1.0) * (0.75 + 0.25 * sqrt(max(1.0 - bdd * bdd, 0.0)));
    ballc = lerp(ballc, float3(0.1, 0.1, 0.1), step(0.5, frac(atan2(c.y - bp.y, c.x - bp.x) * 0.955 + q11 * 3.0)) * step(abs(bdd - 0.55), 0.08));
    s2 = lerp(s2, ballc, smoothstep(1.0, 0.9, bdd));
    s2 = lerp(s2, float3(0.97, 0.97, 0.97), saturate(step(abs(ax - 0.115), 0.006) * step(-0.26, c.y) * step(c.y, 0.17) + step(abs(c.y - 0.075), 0.006) * step(ax, 0.121)));
    float up = smoothstep(0.6, 0.9, ph2);
    float2 fq = c - float2(0.20, 0.17 - 0.16 * up);
    float flag = step(0.0, fq.x) * step(fq.x, 0.07 + 0.008 * sin(fq.y * 80.0 + q11 * 10.0)) * step(abs(fq.y - 0.022), 0.022);
    s2 = lerp(s2, float3(0.35, 0.25, 0.15), step(abs(c.x - 0.20), 0.003) * step(0.17 - 0.16 * up, c.y) * step(c.y, 0.20));
    s2 = lerp(s2, lerp(float3(1.0, 1.0, 1.0), float3(0.1, 0.8, 0.25), goal), flag);
    float wv = c.y + 0.03 * sin(c.x * 9.0 + q11 * 2.5) + 0.012 * sin(c.x * 23.0 - q11 * 4.0);
    float3 s3 = lerp(homec * 0.85, float3(0.97, 0.97, 0.92), step(0.5, frac(wv * 3.2 + 0.25))) * (0.80 + 0.20 * sin(c.x * 9.0 + q11 * 2.5 + 1.5));
    float2 wg = float2(c.x * 30.0, (c.y - 0.13) * 30.0);
    float wrow = floor(wg.y);
    float wcol = floor(wg.x + 0.5 * wrow);
    float lift = saturate(1.0 - abs(frac(wcol / 30.0 - q11 * 0.25) - 0.5) * 8.0);
    float2 wf = float2(frac(wg.x + 0.5 * wrow) - 0.5, frac(wg.y) - 0.5 + 0.35 * lift);
    float3 ppl = lerp(float3(0.10, 0.08, 0.12), bc_hsv(bc_hash(float2(wcol, wrow)) * 0.15 + hb, 0.75, 0.95), smoothstep(0.40, 0.28, length(wf)));
    s3 = lerp(s3, ppl, step(0.13, c.y));
    float2 up2 = (c - float2(0.0, -0.06)) / (float2(0.92, 0.23) * (1.0 + 0.05 * q1));
    s3 = lerp(s3, float3(0.03, 0.05, 0.03), smoothstep(0.0, 0.5, bc_words13(up2 + float2(-0.008, -0.04), 2.0)));
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_words13(up2, 2.0));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.3, 0.35, 0.03)


# ================================================================= 88 Weather Chart
# The forecast, after the news. Modes: the synoptic chart, lows swinging in from the Atlantic with their isobars
# and fronts, Ireland (the Bogtext weather map) in the way; the satellite picture, a great spiral of cloud;
# the rainfall radar in blocks, sweeping; and the five-day forecast, which is rain. kick: the isobars breathe and
# the clouds bob. snare: lightning on the radar and under one cloud. hats: the rain glints.
# drop: STATUS RED. The chart goes to warning colours and the isobars double, until the fourth flash.
@preset("88 Weather Chart", nmodes=4, every=12, init=["wt=0;"], frame=["wt=wt+(0.10+0.15*energy+0.5*flash+0.8*drop)*dt; q31=wt;"])
def p88():
    warp = H_EIRE + H_GLYPH + H_NUM + H_W13 + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float storm = step(q30, 3.5);
    float t = q31;
    float2 l1 = float2(-0.25 + 0.12 * sin(t * 0.7), -0.05 + 0.08 * cos(t * 0.9));
    float2 l2 = float2(0.05 + 0.10 * sin(t * 0.5 + 2.0), -0.20 + 0.05 * cos(t * 0.6));
    float2 h1 = float2(0.37, 0.19);
    float land = bc_eire((c - float2(0.07, -0.22)) / float2(0.30, 0.44));
    float pf = log(length(c - l1) + 0.03) + 0.6 * log(length(c - l2) + 0.03) - 0.8 * log(length(c - h1) + 0.05);
    float iso = smoothstep(0.07, 0.02, abs(frac(pf * (4.0 + 3.0 * storm) + 0.15 * q1) - 0.5));
    float3 sea = lerp(float3(0.78, 0.86, 0.93), float3(0.95, 0.72, 0.66), storm);
    float3 s0 = lerp(sea, lerp(float3(0.80, 0.88, 0.68), float3(0.93, 0.86, 0.62), storm), land);
    s0 *= 1.0 - 0.08 * step(0.97, max(frac(c.x * 8.0), frac(c.y * 8.0)));
    s0 = lerp(s0, float3(0.18, 0.24, 0.36), iso * 0.85);
    float2 v1 = c - l1;
    float r1 = length(v1);
    float a1 = atan2(v1.y, v1.x);
    float w1 = (frac((a1 - 1.0 - 4.0 * r1) * 0.1591549 + 0.5) - 0.5) * 6.2832 * r1;
    float w2 = (frac((a1 + 1.4 - 4.0 * r1) * 0.1591549 + 0.5) - 0.5) * 6.2832 * r1;
    float onf = step(0.045, r1) * step(r1, 0.45);
    float sarc = frac(r1 * 16.0 - t * 2.0) - 0.5;
    float cold = saturate(smoothstep(0.004, 0.002, abs(w1)) + step(0.0, w1) * step(w1, 0.022 * (1.0 - abs(sarc) * 2.0))) * onf;
    float warm = saturate(smoothstep(0.004, 0.002, abs(w2)) + step(0.0, w2) * step(length(float2(w2, sarc / 16.0)), 0.013)) * onf;
    s0 = lerp(s0, float3(0.10, 0.20, 0.85), cold);
    s0 = lerp(s0, float3(0.88, 0.12, 0.10), warm);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), step(r1, 0.034) + step(length(c - l2), 0.028) + step(length(c - h1), 0.034));
    s0 = lerp(s0, float3(0.85, 0.10, 0.10), bc_glyphs(v1 / 0.075, 21.0) + bc_glyphs((c - l2) / 0.06, 21.0));
    s0 = lerp(s0, float3(0.10, 0.20, 0.80), bc_glyphs((c - h1) / 0.075, 17.0));
    float2 sv = c - l1 * 0.6;
    float sr = length(sv);
    float sa = atan2(sv.y, sv.x);
    float2 su = float2(sa * 0.9549 + log(sr + 0.02) * 2.2 - t * 0.8, log(sr + 0.02) * 1.6 + t * 0.2);
    float cl = tex2D(sampler_noise_hq, float2(su.x * 0.5, su.y * 0.30)).x * 0.65 + tex2D(sampler_noise_hq, float2(su.x, su.y * 0.7) + float2(0.3, 0.1)).y * 0.35;
    cl = smoothstep(0.42, 0.75, cl + 0.25 * smoothstep(0.45, 0.0, sr) - 0.15);
    float3 s1 = lerp(float3(0.02, 0.05, 0.16), float3(0.05, 0.22, 0.10), land);
    s1 = lerp(s1, float3(0.95, 0.96, 1.0), cl * 0.92);
    s1 = lerp(s1, float3(0.02, 0.05, 0.16), smoothstep(0.03, 0.0, sr));
    float2 rg = floor(c * 64.0) / 64.0;
    float rn = tex2D(sampler_noise_hq, rg * 0.35 + float2(-t * 0.25, t * 0.05)).x * 0.7 + tex2D(sampler_noise_hq, rg * 0.9 + float2(-t * 0.4, 0.2)).y * 0.3;
    float lv = floor(pow(saturate((rn - 0.46 + 0.08 * storm) * 2.7), 1.7) * 5.0);
    float3 rc = lerp(lerp(float3(0.10, 0.35, 0.95), float3(0.10, 0.80, 0.25), step(1.5, lv)), lerp(float3(0.98, 0.90, 0.10), float3(0.95, 0.15, 0.10), step(3.5, lv)), step(2.5, lv));
    float3 s2 = lerp(float3(0.03, 0.04, 0.07), float3(0.12, 0.16, 0.13), bc_eire((c - float2(-0.172, -0.25)) / float2(0.345, 0.50)));
    s2 = lerp(s2, rc, step(0.5, lv) * 0.85);
    float rl = length(c);
    s2 += float3(0.2, 1.0, 0.4) * smoothstep(0.08, 0.0, frac(atan2(c.y, c.x) * 0.1591549 - q11 * 0.15)) * 0.22;
    s2 += float3(0.2, 0.8, 0.4) * smoothstep(0.012, 0.004, abs(frac(rl * 6.0) - 0.5)) * 0.25;
    float2 bolt = float2((q27 - 0.5) * 0.8, (frac(q27 * 7.3) - 0.5) * 0.4);
    s2 = lerp(s2, float3(1.0, 1.0, 0.6), step(max(abs(rg.x - bolt.x), abs(rg.y - bolt.y)), 0.03) * step(min(abs(rg.x - bolt.x), abs(rg.y - bolt.y)), 0.010) * step(0.3, q19));
    s2 = lerp(s2, float3(0.02, 0.02, 0.05), step(0.188, c.y));
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), bc_words13((c - float2(0.0, 0.236)) / float2(0.40, 0.10), 0.0));
    float3 s3 = lerp(float3(0.10, 0.30, 0.65), float3(0.30, 0.60, 0.90), saturate(0.5 - c.y * 1.8));
    float dk = floor((c.x + 0.5) * 5.0);
    float2 df = float2(frac((c.x + 0.5) * 5.0) - 0.5, c.y / 0.2);
    s3 = lerp(s3, s3 * 1.25 + float3(0.03, 0.03, 0.03), step(abs(df.x), 0.45) * step(abs(df.y + 0.12), 1.06));
    float sun = step(abs(dk - 2.0), 0.5);
    float2 sq = df - float2(0.17, -0.74);
    s3 = lerp(s3, float3(1.0, 0.85, 0.15), step(length(sq), 0.17 + 0.03 * step(0.5, frac(atan2(sq.y, sq.x) * 1.91 + q11 * 0.2))) * sun);
    float2 cq = df - float2(0.03 * sin(q11 * 1.5 + dk), -0.55 - 0.03 * q1);
    float cloud = max(max(step(length(cq - float2(-0.17, 0.03)), 0.15), step(length(cq - float2(0.0, -0.07)), 0.20)), max(step(length(cq - float2(0.19, 0.04)), 0.14), step(abs(cq.x), 0.26) * step(abs(cq.y - 0.09), 0.08)));
    float2 rq = float2(df.x * 9.0 + df.y * 2.0, df.y * 5.0 - q11 * 4.0 - dk * 0.37);
    float rain = step(abs(frac(rq.x) - 0.5), 0.10) * step(frac(rq.y + bc_hash(float2(floor(rq.x), dk))), 0.5) * step(abs(df.x), 0.30) * step(-0.36, df.y) * step(df.y, 0.26);
    s3 = lerp(s3, float3(0.75, 0.92, 1.0) * (0.8 + 0.4 * q21), rain);
    float zig = step(abs(df.x - 0.05 - 0.06 * (abs(frac(df.y * 3.0) - 0.5) * 2.0 - 0.5)), 0.022) * step(-0.38, df.y) * step(df.y, 0.10);
    s3 = lerp(s3, float3(1.0, 0.95, 0.3), zig * saturate(step(abs(dk - floor(q27 * 4.99)), 0.5) * step(0.25, q19) + storm));
    s3 = lerp(s3, lerp(float3(0.93, 0.94, 0.97), float3(0.55, 0.57, 0.62), saturate(cq.y * 4.0 + 0.2 + 0.5 * storm)), cloud);
    float temp = 10.0 + floor(bc_hash(float2(dk, floor(q10 / 16.0))) * 3.99);
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_num(float2((df.x + 0.277) / 0.277, (df.y - 0.66) / 0.42), temp, 2.0));
    float dayg = lerp(lerp(22.0, 29.0, step(0.5, dk)), lerp(32.0, lerp(29.0, 15.0, step(3.5, dk)), step(2.5, dk)), step(1.5, dk));
    s3 = lerp(s3, float3(1.0, 0.9, 0.4), bc_glyphs(float2(df.x, df.y + 1.14) / 0.32, dayg));
    s3 = lerp(s3, float3(0.02, 0.03, 0.10), step(0.205, c.y));
    float2 wp = (c - float2(0.0, 0.243)) / float2(0.46, 0.115);
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), lerp(bc_words13(wp, 1.0), bc_words13(wp, 0.0), step(0.5, frac(q10 / 32.0))));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.3, 0.35, 0.03)


# ================================================================= 89 Breaking Beat
# The nine o'clock news titles. Modes: the wire globe turning, with Ireland on it far too big, over the straps
# BREAKING BEAT and LIVE FROM THE BROWN MOUNTAIN; the story box over the newsreader's shoulder (the story is a mink, a
# teapot, a puffin or a mirror ball) with the ticker running underneath; the countdown to the bulletin, one
# number every two kicks; and a wall of BREAKING BEAT in sliding rows. kick: the globe swells, rings go out.
# snare: the rows step sideways. hats: gold sparkle. drop: the globe spins up and a red BREAKING BEAT band
# takes the middle of the screen until the third flash.
@preset("89 Breaking Beat", nmodes=4, every=12, init=["gt=0;"], frame=["gt=gt+(0.35+0.5*energy+1.5*flash+3.0*drop)*dt; q31=gt;"])
def p89():
    warp = H_EIRE + H_GLYPH + H_TRACE + H_W10 + H_HASH + H_HSV + H_ROT + """float3 bc_news_globe(float2 p, float rot, float3 seac, float3 landc, float3 linec)
{
    float d2 = dot(p, p);
    float zz = sqrt(max(1.0 - d2, 0.0));
    float lon = atan2(p.x, zz) + rot;
    float lat = asin(clamp(p.y, -1.0, 1.0));
    float land = bc_eire(float2((frac(lon * 0.1591549) - 0.30) / 0.36, (lat + 0.85) / 1.7));
    float grid = smoothstep(0.06, 0.02, min(abs(frac(lat * 3.8197) - 0.5), abs(frac(lon * 1.9099) - 0.5) * cos(lat)));
    float3 col = lerp(seac, landc, land) * (0.55 + 0.45 * zz);
    col = lerp(col, linec, grid * 0.8);
    return col + linec * smoothstep(0.08, 0.0, abs(d2 - 0.97)) * 0.6;
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.60 + q24 * 0.13);
    float3 navy = bc_hsv(hb, 0.85, 0.22);
    float3 redc = bc_hsv(hb + 0.40, 0.90, 0.85);
    float3 goldc = float3(1.0, 0.82, 0.30);
    float rr = length(c);
    float3 bg = lerp(navy, navy * 1.8, smoothstep(0.5, 0.0, abs(frac(rr * 5.0 - q4 * 0.25) - 0.5)) * 0.5);
    bg += goldc * step(0.9965, bc_hash(floor(c * 110.0) + float2(q28, 1.0))) * q21 * 0.8;
    float2 gp = (c - float2(-0.20, -0.075)) / (0.185 * (1.0 + 0.04 * q1));
    float3 s0 = lerp(bg, bc_news_globe(gp, q31, navy * 2.2, goldc, float3(0.6, 0.85, 1.0)), step(dot(gp, gp), 1.0));
    float st1 = step(0.115, c.y) * step(c.y, 0.205);
    float st2 = step(0.205, c.y) * step(c.y, 0.258);
    float bb = bc_words10((c - float2(-0.10, 0.160)) / float2(0.72, 0.18), 5.0);
    float lf = bc_words10((c - float2(-0.24, 0.2315)) / float2(0.44, 0.11), 6.0);
    s0 = lerp(s0, redc, st1);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), saturate(bb * st1 + st2));
    s0 = lerp(s0, navy, lf * st2);
    float3 s1 = bg * (0.7 + 0.5 * smoothstep(0.3, 0.0, abs(frac(c.x * 3.0 + 0.1 * sin(c.y * 9.0)) - 0.5)));
    float2 wd = floor(c * 60.0 + float2(q11 * 0.8, 0.0));
    s1 += navy * 2.0 * step(0.55, tex2D(sampler_noise_hq, wd / 60.0 * 0.5).x) * smoothstep(0.35, 0.2, length(frac(c * 60.0 + float2(q11 * 0.8, 0.0)) - float2(0.5, 0.5))) * step(c.x, 0.0);
    float2 bx = (c - float2(0.24, -0.085)) / (1.0 + 0.03 * q1);
    float2 be = abs(bx) - float2(0.19, 0.145);
    float inbox = step(max(be.x, be.y), 0.0);
    float sk = floor(q10 / 16.0);
    sk = sk - 4.0 * floor(sk / 4.0);
    float sidx = lerp(lerp(0.0, 2.0, step(0.5, sk)), lerp(4.0, 5.0, step(2.5, sk)), step(1.5, sk));
    float tv = bc_trace(bx / 0.27, sidx);
    float3 boxc = lerp(redc * 0.55, redc * 0.85, step(0.5, frac((bx.x + bx.y) * 9.0 - q11 * 0.2)));
    boxc = lerp(boxc, lerp(navy * 1.2, goldc, saturate((tv - 0.25) / 0.75)), step(0.12, tv));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), step(max(be.x, be.y), 0.006));
    s1 = lerp(s1, boxc, inbox);
    float u1 = step(0.10, c.y) * step(c.y, 0.18);
    float u2 = step(0.18, c.y) * step(c.y, 0.228);
    float u3 = step(0.228, c.y);
    s1 = lerp(s1, redc, u1);
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), saturate(bc_words10((c - float2(-0.12, 0.140)) / float2(0.68, 0.17), 5.0) * u1 + u2));
    s1 = lerp(s1, navy, bc_words10((c - float2(-0.22, 0.204)) / float2(0.40, 0.10), 6.0) * u2);
    s1 = lerp(s1, navy * 0.6, u3);
    s1 = lerp(s1, goldc, bc_words10(float2(frac((c.x + q11 * 0.10) / 0.44) - 0.5, (c.y - 0.2545) / 0.11), 7.0) * u3);
    s1 = lerp(s1, redc, step(length(c - float2(-0.455, 0.204)), 0.011 * (0.6 + 0.6 * q19)));
    float cdn = 9.0 - (floor(q2 * 0.5) - 10.0 * floor(q2 * 0.05));
    float ca = atan2(c.x, -c.y) * 0.1591549 + 0.5;
    float seg = step(abs(frac(ca * 60.0) - 0.5), 0.32) * step(abs(rr - 0.235), 0.014);
    float3 s2 = lerp(bg, lerp(navy * 2.5, goldc, step(frac(ca + 0.5), (cdn + 1.0) / 10.0)), seg);
    s2 = lerp(s2, redc, smoothstep(0.004, 0.002, abs(rr - 0.20)));
    s2 = lerp(s2, float3(0.6, 0.85, 1.0), smoothstep(0.012, 0.0, frac(ca - frac(q11 * 0.5) + 1.0)) * step(0.13, rr) * step(rr, 0.195));
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), bc_glyphs(c / (0.30 * (1.0 + 0.10 * q1)), cdn));
    float wy = (c.y + 0.28125) / 0.140625;
    float wr = floor(wy);
    float odd = step(0.5, frac(wr * 0.5));
    float wtx = bc_words10(float2(frac((c.x + (q11 * 0.12 + q20 * 0.07) * (1.0 - 2.0 * odd)) / 0.56 + wr * 0.37) - 0.5, frac(wy) - 0.5), 5.0);
    float3 s3 = lerp(lerp(redc, float3(0.97, 0.97, 0.97), odd), lerp(float3(1.0, 1.0, 1.0), redc, odd), wtx);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float brk = step(q30, 2.5) * step(abs(c.y), 0.115);
    col = lerp(col, redc, brk);
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words10(c / float2(0.90, 0.225), 5.0) * brk);
    ret = col;
}
"""
    return warp, comp_k(0.4, 0.35, 0.03)


# ================================================================= 90 Owl Cam
# The barn camera, with real barn owls (cut from photographs). Modes: the perch in green night vision, the owl
# bobbing; the face close up, the head snapping to a new tilt on every kick; three owls in flight on the thermal
# camera, with a mouse; and the security monitor, four cameras at once, the fourth on the yard, where there is
# a mink. REC, the clock and BARN CAM 2 - LIVE sit over all of it. snare: the picture tears. hats: noise.
# drop: every camera goes thermal and the face comes right up to the lens, until the fourth flash.
@preset("90 Owl Cam", nmodes=4, every=12, init=["ot=0;"], frame=["ot=ot+(0.10+0.12*energy+0.3*flash)*dt; q31=ot;"])
def p90():
    warp = H_TRACE2 + H_TRACE + H_GLYPH + H_NUM + H_W10 + H_HASH + H_HSV + H_ROT + """float bc_owl(float2 p, float idx)
{
    float v = bc_trace2(p, idx);
    return step(0.12, v) * (0.22 + 0.78 * saturate((v - 0.25) / 0.75));
}
float bc_cam(float2 p, float k)
{
    float nz = tex2D(sampler_noise_hq, p * 1.3).x;
    float b0 = 0.06 + 0.05 * nz + 0.07 * step(abs(frac(p.x * 3.0 + p.y * 1.2) - 0.5), 0.06) + 0.16 * step(abs(p.y - 0.185), 0.022);
    float o0 = bc_owl((p - float2(0.02 * sin(q31 * 3.0), -0.035 + 0.012 * q1)) / 0.46, 10.0);
    b0 = lerp(b0, o0, step(0.01, o0));
    float o1 = bc_owl(bc_rot(p - float2(0.0, 0.02), 0.30 * sin(q2 * 1.5708)) / (0.66 * (1.0 + 0.35 * q23)), 9.0);
    float b1 = lerp(0.05 + 0.05 * nz, o1, step(0.01, o1));
    float b2 = 0.05 + 0.06 * saturate(0.5 - p.y * 2.0) + 0.10 * step(0.2, p.y) * nz;
    float fj = 0.0;
    for (int j = 0; j < 3; j++)
    {
        float2 oq = (p - float2(frac(q31 * (0.5 + 0.25 * fj) + fj * 0.37) * 1.7 - 0.85, -0.13 + 0.10 * fj + 0.03 * sin(q31 * 5.0 + fj * 2.0))) / (0.20 + 0.13 * fj);
        oq.y /= 1.0 + 0.22 * sin(q11 * 9.0 + fj * 1.9);
        float o2 = bc_owl(oq, 8.0);
        b2 = lerp(b2, o2, step(0.01, o2));
        fj += 1.0;
    }
    b2 = max(b2, smoothstep(1.0, 0.5, length((p - float2(frac(q11 * 0.11) * 1.3 - 0.65, 0.235)) / float2(0.022, 0.011))) * 0.95);
    float b3 = 0.07 + 0.05 * nz + 0.10 * step(abs(frac(p.x * 9.0) - 0.5), 0.05) * step(p.y, 0.12) + 0.08 * step(0.12, p.y);
    float mv = bc_trace((p - float2(0.75 - frac(q31 * 0.6) * 1.5, 0.06)) / 0.30, 0.0);
    float mk = step(0.12, mv) * (0.25 + 0.75 * saturate((mv - 0.25) / 0.75));
    b3 = lerp(b3, mk, step(0.01, mk));
    return b0 * step(abs(k), 0.5) + b1 * step(abs(k - 1.0), 0.5) + b2 * step(abs(k - 2.0), 0.5) + b3 * step(abs(k - 3.0), 0.5);
}
float3 bc_therm(float b)
{
    float3 col = lerp(float3(0.02, 0.0, 0.10), float3(0.45, 0.0, 0.55), saturate(b * 3.0));
    col = lerp(col, float3(1.0, 0.35, 0.05), saturate(b * 3.0 - 1.0));
    return lerp(col, float3(1.0, 0.95, 0.6), saturate(b * 3.0 - 2.0));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hot = step(q30, 3.5);
    float2 cs = float2(c.x + 0.02 * q19 * step(0.75, bc_hash(float2(floor(c.y * 28.0), q20))), c.y);
    float2 qp = float2(frac((cs.x + 0.5) * 2.0) - 0.5, (frac((cs.y + 0.28125) * 3.5556) - 0.5) * 0.5625);
    float qi = step(0.0, cs.x) + 2.0 * step(0.0, cs.y);
    float b = bc_cam(cs, 0.0) * m0 + bc_cam(cs, 1.0) * m1 + bc_cam(cs, 2.0) * m2 + bc_cam(qp, qi) * m3;
    float th = saturate(m2 + m3 * step(abs(qi - 2.0), 0.5) + hot);
    b += (bc_hash(floor(c * float2(240.0, 135.0)) + float2(floor(q11 * 30.0), q28)) - 0.5) * (0.08 + 0.10 * q21);
    b *= 0.86 + 0.14 * step(0.5, frac(c.y * 240.0));
    float3 col = lerp(float3(0.08, 1.0, 0.28) * b + float3(1.0, 1.0, 1.0) * smoothstep(0.8, 1.0, b) * 0.4, bc_therm(b), th);
    col *= lerp(smoothstep(0.66, 0.36, length(c)), 1.0, m3);
    col = lerp(col, float3(0.02, 0.02, 0.02), saturate(step(abs(c.x), 0.003) + step(abs(c.y), 0.003)) * m3);
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_glyphs((qp - float2(-0.42, -0.215)) / 0.09, qi + 1.0) * m3);
    col = lerp(col, float3(1.0, 0.1, 0.1), step(length(c - float2(-0.445, -0.238)), 0.011) * step(0.5, frac(q11)));
    float ts = floor(q11);
    float2 tq = float2((c.x - 0.215) / 0.033, (c.y + 0.238) / 0.05);
    float mmv = floor(ts / 60.0) - 60.0 * floor(ts / 3600.0);
    float stamp = bc_num(tq, 2.0, 2.0) + bc_glyphs(float2((tq.x - 2.5) * 0.66, tq.y), 39.0) + bc_num(tq - float2(3.0, 0.0), mmv, 2.0) + bc_glyphs(float2((tq.x - 5.5) * 0.66, tq.y), 39.0) + bc_num(tq - float2(6.0, 0.0), ts - 60.0 * floor(ts / 60.0), 2.0);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(stamp));
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words10((c - float2(-0.30, 0.238)) / float2(0.36, 0.09), 15.0));
    ret = col;
}
"""
    return warp, comp_k(0.45, 0.25, 0.02)


# ================================================================= 91 Dial-Up
# Getting on the internet, 1998. Modes: the handshake drawn as a waterfall, each new line of the modem's noise
# added at the top and the rest sliding down (the tones, the hiss and the scramble change every two kicks);
# the dialog, CONNECTING AT 200 BPM, its progress bar a block per kick; a home page loading from the top down,
# UNDER CONSTRUCTION, a picture of a mink coming in blocky first, a visitor counter; and YOU'VE GOT POST.
# kick: progress. snare: a link is clicked. hats: the stars on the page twinkle. drop: connected. Everything
# streaks past as the information superhighway until the third flash, and the counter jumps.
@preset("91 Dial-Up", nmodes=4, every=12)
def p91():
    warp = H_TRACE + H_GLYPH + H_NUM + H_STR + H_W10 + H_HASH + H_HSV + H_ROT + """float3 bc_fall(float v)
{
    float3 col = lerp(float3(0.0, 0.0, 0.08), float3(0.05, 0.15, 0.85), saturate(v * 3.0));
    col = lerp(col, float3(0.10, 0.90, 0.35), saturate(v * 3.0 - 1.0));
    return lerp(col, float3(1.0, 1.0, 0.75), saturate(v * 3.0 - 2.0));
}
float3 bc_bevel(float2 dp, float2 hs, float3 face)
{
    float2 de = abs(dp) - hs;
    float lightside = lerp(step(dp.y, 0.0), step(dp.x, 0.0), step(de.y, de.x));
    return lerp(face, lerp(float3(0.04, 0.04, 0.05), float3(0.42, 0.44, 0.48), lightside), step(-0.005, max(de.x, de.y)));
}
shader_body
{
""" + C0R + MODEW(4) + """    float conn = step(q30, 2.5);
    float rr = length(c);
    float hsk = floor(q2 * 0.5) - 5.0 * floor(q2 * 0.1);
    float f = uv.x;
    float d1 = (f - 0.18) / 0.006;
    float d2 = (f - 0.27) / 0.006;
    float d3 = (f - frac(q11 * 0.45)) / 0.010;
    float tone = exp(-d1 * d1) + exp(-d2 * d2) * step(hsk, 2.5);
    float chirp = exp(-d3 * d3) * step(0.5, hsk) * step(hsk, 1.5);
    float hiss = bc_hash(float2(floor(f * 240.0), floor(q11 * 60.0))) * step(0.08, f) * step(f, 0.70) * (0.35 + 0.45 * step(1.5, hsk) * step(hsk, 3.5));
    float scr = step(0.45, bc_hash(float2(floor(f * 36.0), floor(q11 * 14.0)))) * 0.75 * step(3.5, hsk) * step(0.10, f) * step(f, 0.86);
    float band = lerp(lerp(q3, q26, saturate(f * 2.0)), q6, saturate(f * 2.0 - 1.0));
    float v = saturate(tone + chirp + max(hiss, scr) * (0.55 + 0.35 * band));
    float3 s0 = lerp(tex2D(sampler_main, uv - float2(0.0, 2.0 * texsize.w)).xyz, bc_fall(v), step(uv.y, 0.075));
    float hd = step(uv.y, 0.066);
    s0 = lerp(s0, float3(0.10, 0.11, 0.13), hd);
    s0 = lerp(s0, float3(0.25, 1.0, 0.45), bc_words10((c - float2(-0.27, -0.2615)) / float2(0.40, 0.10), 8.0) * hd);
    s0 = lerp(s0, float3(0.25, 1.0, 0.45), step(0.47, abs(frac(f * 10.0) - 0.5)) * step(0.052, uv.y) * hd);
    float3 desk = float3(0.0, 0.07, 0.09) * (0.8 + 0.4 * step(0.5, frac((c.x - c.y) * 20.0)));
    float2 dp = c - float2(0.0, -0.01);
    float2 de = abs(dp) - float2(0.30, 0.17);
    float3 s1 = lerp(desk, float3(0.0, 0.0, 0.0), 0.35 * step(max(abs(dp.x - 0.012) - 0.30, abs(dp.y - 0.012) - 0.17), 0.0));
    float3 wc = bc_bevel(dp, float2(0.30, 0.17), float3(0.16, 0.17, 0.19));
    float tb = step(abs(dp.x), 0.290) * step(abs(dp.y + 0.142), 0.020);
    wc = lerp(wc, lerp(float3(0.0, 0.0, 0.5), float3(0.06, 0.52, 0.82), saturate(dp.x / 0.58 + 0.5)), tb);
    float2 tq = float2((dp.x + 0.28) / 0.0211, (dp.y + 0.142) / 0.032);
    wc = lerp(wc, float3(1.0, 1.0, 1.0), saturate(bc_str4(tq, 13.0, 18.0, 10.0, 21.0, 4.0) + bc_str4(tq - float2(4.0, 0.0), 41.0, 30.0, 25.0, 25.0, 3.0)) * tb);
    float2 ic = float2(abs(dp.x) - 0.20, dp.y + 0.075);
    wc = lerp(wc, float3(0.15, 0.15, 0.18), saturate(step(max(abs(ic.x) - 0.032, abs(ic.y) - 0.026), 0.0) + step(max(abs(ic.x) - 0.040, abs(ic.y - 0.034) - 0.005), 0.0)));
    wc = lerp(wc, float3(0.2, 0.9, 0.9), step(max(abs(ic.x) - 0.025, abs(ic.y) - 0.019), 0.0));
    float dk = floor((dp.x + 0.14) / 0.04);
    wc = lerp(wc, lerp(float3(0.45, 0.45, 0.45), float3(1.0, 0.85, 0.1), step(abs(dk - (q2 - 7.0 * floor(q2 / 7.0))), 0.5)), step(length(float2(frac((dp.x + 0.14) / 0.04) - 0.5, (dp.y + 0.075) / 0.04)), 0.22) * step(abs(dp.x), 0.14));
    wc = lerp(wc, float3(0.55, 1.0, 0.65), bc_words10((dp - float2(0.0, -0.005)) / float2(0.46, 0.115), 8.0));
    float2 pe = abs(dp - float2(0.0, 0.058)) - float2(0.26, 0.019);
    wc = lerp(wc, float3(0.35, 0.35, 0.35), step(max(pe.x, pe.y), 0.004));
    wc = lerp(wc, float3(0.02, 0.02, 0.03), step(max(pe.x, pe.y), 0.0));
    float pk = floor((dp.x + 0.26) / 0.026);
    wc = lerp(wc, float3(0.15, 0.75, 1.0), step(max(pe.x, pe.y), -0.004) * step(pk, q2 - 20.0 * floor(q2 / 20.0)) * step(0.12, frac((dp.x + 0.26) / 0.026)));
    float2 bt = dp - float2(0.0, 0.122);
    float btm = step(max(abs(bt.x) - 0.075, abs(bt.y) - 0.022), 0.0);
    wc = lerp(wc, bc_bevel(bt, float2(0.075, 0.022), float3(0.16, 0.17, 0.19)), btm);
    float2 bq = float2((bt.x + 0.0594) / 0.0198, bt.y / 0.030);
    wc = lerp(wc, float3(0.85, 0.88, 0.92), saturate(bc_str4(bq, 12.0, 10.0, 23.0, 12.0, 4.0) + bc_str4(bq - float2(4.0, 0.0), 14.0, 21.0, 0.0, 0.0, 2.0)) * btm);
    s1 = lerp(s1, wc, step(max(de.x, de.y), 0.0));
    float ld = frac(q2 / 32.0) * 1.25;
    float yn = (c.y + 0.28125) / 0.5625;
    float2 sg = frac(c * 9.0) - float2(0.5, 0.5);
    float sh = bc_hash(floor(c * 9.0));
    float3 s2 = float3(0.03, 0.02, 0.16) + float3(1.0, 0.9, 0.3) * step(length(sg - (float2(sh, frac(sh * 7.3)) - float2(0.5, 0.5)) * 0.6), 0.03 + 0.05 * step(0.6, bc_hash(floor(c * 9.0) + float2(q28, 0.0))) * q21) * step(0.3, sh);
    float bn = step(abs(c.y + 0.195), 0.055);
    s2 = lerp(s2, lerp(float3(0.98, 0.85, 0.05), float3(0.05, 0.05, 0.05), step(0.5, frac((c.x + c.y) * 11.0 - q11 * 0.4))), bn);
    float2 ue = abs(c - float2(0.0, -0.195)) - float2(0.33, 0.038);
    s2 = lerp(s2, float3(0.98, 0.85, 0.05), step(max(ue.x, ue.y), 0.0));
    s2 = lerp(s2, float3(0.05, 0.05, 0.05), bc_words10((c - float2(0.0, -0.195)) / float2(0.62, 0.155), 9.0));
    s2 = lerp(s2, bc_hsv(c.x * 2.0 + q11 * 0.3, 0.9, 1.0), step(abs(c.y + 0.125), 0.005));
    float2 im = c - float2(-0.27, 0.01);
    float px = lerp(10.0, 200.0, saturate((ld - 0.35) * 2.5));
    float mv = bc_trace(floor(im / 0.26 * px + float2(0.5, 0.5)) / px, 0.0);
    float3 imc = lerp(float3(0.05, 0.08, 0.14), lerp(float3(0.10, 0.06, 0.04), float3(0.85, 0.72, 0.55), saturate((mv - 0.25) / 0.75)), step(0.12, mv));
    s2 = lerp(s2, float3(0.3, 0.3, 0.32), step(max(abs(im.x) - 0.135, abs(im.y) - 0.105), 0.0));
    s2 = lerp(s2, imc, step(max(abs(im.x) - 0.128, abs(im.y) - 0.098), 0.0));
    float lr = floor((c.y + 0.085) / 0.042);
    float lw = 0.10 + 0.14 * bc_hash(float2(lr, 3.0));
    float lnk = step(0.0, lr) * step(lr, 4.5) * step(0.0, c.x - 0.02) * step(c.x - 0.02, lw) * step(abs(frac((c.y + 0.085) / 0.042) - 0.45), 0.28) * step(0.25, bc_hash(float2(floor((c.x - 0.02) * 70.0), lr)));
    float und = step(0.0, lr) * step(lr, 4.5) * step(0.0, c.x - 0.02) * step(c.x - 0.02, lw) * step(abs(frac((c.y + 0.085) / 0.042) - 0.86), 0.04);
    float clicked = step(abs(lr - floor(q27 * 4.99)), 0.5) * step(0.2, q19);
    s2 = lerp(s2, lerp(lerp(float3(0.35, 0.55, 1.0), float3(0.75, 0.40, 0.95), step(2.5, lr)), float3(1.0, 0.2, 0.2), clicked), saturate(lnk + und));
    float2 vc = c - float2(0.17, 0.185);
    s2 = lerp(s2, float3(0.0, 0.0, 0.0), step(max(abs(vc.x) - 0.115, abs(vc.y) - 0.030), 0.0));
    s2 = lerp(s2, float3(0.2, 1.0, 0.3), bc_num(float2((vc.x + 0.105) / 0.035, vc.y / 0.053), 200.0 + q10 + 1000.0 * q24, 6.0));
    s2 = lerp(s2, float3(0.07, 0.07, 0.09) + 0.05 * step(0.5, bc_hash(float2(floor(uv.x * 120.0), floor(uv.y * 68.0) + floor(q11 * 8.0)))), step(ld, yn) * step(yn, 0.955));
    s2 = lerp(s2, float3(0.16, 0.17, 0.19), step(0.955, yn));
    s2 = lerp(s2, float3(0.15, 0.75, 1.0), step(0.965, yn) * step(yn, 0.99) * step(uv.x, saturate(ld)) * step(0.15, frac(uv.x * 40.0)));
    float3 s3 = desk * (0.9 + 0.1 * step(0.5, frac((c.x - c.y) * 20.0)));
    float2 ev = bc_rot(c - float2(0.0, -0.055 - 0.03 * abs(sin(q11 * 4.0)) - 0.03 * q1), 0.08 * sin(q11 * 2.0));
    float2 ee = abs(ev) - float2(0.17, 0.105);
    s3 = lerp(s3, float3(0.0, 0.0, 0.0), 0.35 * step(max(abs(ev.x - 0.012) - 0.17, abs(ev.y - 0.012) - 0.105), 0.0));
    float3 envc = float3(0.50, 0.50, 0.47) - 0.30 * smoothstep(0.006, 0.0, abs(abs(ev.x) * 0.62 + ev.y)) * step(ev.y, 0.0);
    s3 = lerp(s3, envc, step(max(ee.x, ee.y), 0.0));
    float2 bg2 = ev - float2(0.15, -0.09);
    s3 = lerp(s3, float3(0.90, 0.10, 0.10), step(length(bg2), 0.045));
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_glyphs(bg2 / 0.075, 1.0 + (q2 - 9.0 * floor(q2 / 9.0))));
    float2 yp = (c - float2(0.0, 0.185)) / (float2(0.70, 0.175) * (1.0 + 0.04 * q1));
    s3 = lerp(s3, float3(0.0, 0.15, 0.15), smoothstep(0.0, 0.5, bc_words10(yp + float2(-0.006, -0.035), 10.0)));
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_words10(yp, 10.0));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float sa = floor(atan2(c.y, c.x) * 28.0);
    float streak = step(0.80, bc_hash(float2(sa, 2.0))) * step(frac(rr * 1.6 - q11 * 3.0 + bc_hash(float2(sa, 5.0))), 0.45) * smoothstep(0.02, 0.25, rr);
    col = lerp(col, bc_hsv(bc_hash(float2(sa, 9.0)), 0.5, 1.0), streak * conn * 0.9);
""" + rough_tail("0.80 * (1.0 - m0)") + """    ret = col;
}
"""
    return warp, comp_tape(0.4, 0.55, 0.03)


# ================================================================= 92 Bogamp
# The skinned MP3 player. Modes: the main window, green on charcoal: the clock, the spectrum, the title going
# past (DJ YER MAN - ROLL THE BASS, ROLLS AHEAD, OOPS I DROPPED THE BASS, QUIT PLAYING GAMES WITH MY DONK: bc_words14
# cells 8-11), volume, seek and the five buttons; the visualiser full screen, bars mirrored about a scope trace;
# the equaliser, ten sliders and the curve through them; and the playlist of those four tunes, the one playing
# lit, moving on every eight kicks. The bars and sliders show which part of the music is ahead, not how loud it
# is, so the screen keeps its brightness. kick: play lights, the scope jumps. snare: the EQ's ON lamp.
# hats: peak caps glint. drop: a new skin, and the spectrum runs rainbow until the fourth flash.
@preset("92 Bogamp", nmodes=4, every=12)
def p92():
    warp = H_GLYPH + H_NUM + H_STR + H_W14 + H_HASH + H_HSV + H_ROT + """float bc_bal(float w, float jit)
{
    float band = lerp(lerp(q3, q26, saturate(w * 2.0)), q6, saturate(w * 2.0 - 1.0));
    return saturate(0.50 + 0.6 * (band - (q3 + q26 + q6) * 0.3333) + jit * min(band, 1.4));
}
float3 bc_panel(float2 dp, float2 hs, float3 face)
{
    float2 de = abs(dp) - hs;
    float lightside = lerp(step(dp.y, 0.0), step(dp.x, 0.0), step(de.y, de.x));
    return lerp(face, lerp(face * 0.45, face * 1.9, lightside), step(-0.005, max(de.x, de.y)));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.33 + q24 * 0.19);
    float rain = step(q30, 3.5);
    float3 lcd = bc_hsv(hb, 0.85, 1.0);
    float3 skin = float3(0.17, 0.18, 0.21);
    float3 desk = bc_hsv(hb + 0.5, 0.5, 0.12) * (0.8 + 0.4 * step(0.5, frac((c.x + c.y) * 14.0)));
    float2 we = abs(c) - float2(0.45, 0.205);
    float inw = step(max(we.x, we.y), 0.0);
    float3 shell = bc_panel(c, float2(0.45, 0.205), skin);
    float tb = step(abs(c.x), 0.44) * step(abs(c.y + 0.182), 0.016);
    shell = lerp(shell, lerp(skin * 2.2, lcd * 0.5, step(0.5, frac(c.y * 160.0))), tb * step(0.09, abs(c.x)));
    float2 tq = float2((c.x + 0.0693) / 0.0198, (c.y + 0.182) / 0.030);
    shell = lerp(shell, float3(1.0, 1.0, 1.0), saturate(bc_str4(tq, 28.0, 25.0, 18.0, 23.0, 4.0) + bc_str4(tq - float2(4.0, 0.0), 10.0, 22.0, 25.0, 0.0, 3.0)) * tb);
    float3 s0 = shell;
    float2 l1 = abs(c - float2(-0.295, -0.095)) - float2(0.135, 0.058);
    s0 = lerp(s0, float3(0.01, 0.02, 0.02), step(max(l1.x, l1.y), 0.0));
    float ts = floor(q11);
    float2 cq = float2((c.x + 0.405) / 0.0462, (c.y + 0.095) / 0.07);
    float clock = bc_num(cq, floor(ts / 60.0) - 60.0 * floor(ts / 3600.0), 2.0) + bc_glyphs(float2((cq.x - 2.4) * 0.66, cq.y), 39.0) * step(0.5, frac(q11)) + bc_num(cq - float2(2.8, 0.0), ts - 60.0 * floor(ts / 60.0), 2.0);
    s0 = lerp(s0, lcd, saturate(clock));
    float2 l2 = abs(c - float2(0.145, -0.095)) - float2(0.285, 0.058);
    float ins = step(max(l2.x, l2.y), 0.0);
    s0 = lerp(s0, float3(0.01, 0.02, 0.02), ins);
    float bk = floor((c.x + 0.135) / 0.0295);
    float bf = frac((c.x + 0.135) / 0.0295);
    float lvl = bc_bal(bk / 18.0, (bc_hash(float2(bk, floor(q11 * 12.0))) - 0.5) * 0.5);
    float by = (-0.040 - c.y) / 0.110;
    float seg = step(by, lvl) * step(0.0, by) * step(0.14, bf) * step(0.18, frac(by * 11.0));
    float3 barc = lerp(lerp(float3(0.1, 0.95, 0.2), float3(1.0, 0.9, 0.1), step(0.55, by)), float3(1.0, 0.2, 0.1), step(0.8, by));
    barc = lerp(barc, bc_hsv(bk * 0.06 + q11 * 0.4, 0.9, 1.0), rain);
    s0 = lerp(s0, barc, seg * ins);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0) * (0.6 + 0.4 * q21), step(abs(by - lvl - 0.05), 0.02) * step(0.14, bf) * ins);
    float2 l3 = abs(c - float2(0.0, -0.002)) - float2(0.43, 0.024);
    float in3 = step(max(l3.x, l3.y), 0.0);
    s0 = lerp(s0, float3(0.01, 0.02, 0.02), in3);
    float crow = floor(q2 / 8.0) - 7.0 * floor(q2 / 56.0);
    float ctr = crow - 4.0 * floor(crow / 4.0);
    s0 = lerp(s0, lcd, bc_words14(float2(frac((c.x + q11 * 0.07) / 0.64) - 0.5, (c.y + 0.002) / 0.16), 8.0 + ctr) * in3);
    float vx = -0.42 + 0.36 * q22;
    s0 = lerp(s0, float3(0.02, 0.02, 0.03), step(abs(c.x + 0.24), 0.185) * step(abs(c.y - 0.055), 0.006));
    s0 = lerp(s0, lcd * 0.8, step(c.x, vx) * step(-0.425, c.x) * step(abs(c.y - 0.055), 0.006));
    s0 = lerp(s0, bc_panel(c - float2(vx, 0.055), float2(0.014, 0.016), skin * 2.4), step(max(abs(c.x - vx) - 0.014, abs(c.y - 0.055) - 0.016), 0.0));
    float2 kq = float2((c.x - 0.02) / 0.0264, (c.y - 0.055) / 0.04);
    s0 = lerp(s0, lcd, bc_num(kq, 200.0, 3.0) + bc_str4(kq - float2(3.5, 0.0), 20.0, 11.0, 25.0, 28.0, 4.0));
    float sx = -0.42 + 0.84 * frac(q11 / 200.0);
    s0 = lerp(s0, float3(0.02, 0.02, 0.03), step(abs(c.x), 0.425) * step(abs(c.y - 0.105), 0.006));
    s0 = lerp(s0, bc_panel(c - float2(sx, 0.105), float2(0.022, 0.012), skin * 2.4), step(max(abs(c.x - sx) - 0.022, abs(c.y - 0.105) - 0.012), 0.0));
    float bi = floor((c.x + 0.42) / 0.075);
    float2 bp = float2(frac((c.x + 0.42) / 0.075) - 0.5, (c.y - 0.160) / 0.050);
    float inb = step(bi, 4.5) * step(-0.42, c.x) * step(max(abs(bp.x) - 0.44, abs(bp.y) - 0.40), 0.0);
    float3 btc = bc_panel(float2(bp.x * 0.075, bp.y * 0.050), float2(0.033, 0.020), skin * 2.0);
    float arrow = bc_glyphs(float2(bp.x * 1.5, bp.y) / 0.9, lerp(55.0, 56.0, step(0.5, bi)));
    float sym = lerp(lerp(arrow, step(abs(abs(bp.x) - 0.10), 0.05) * step(abs(bp.y), 0.25), step(abs(bi - 2.0), 0.5)), step(max(abs(bp.x) * 1.5, abs(bp.y)), 0.24), step(abs(bi - 3.0), 0.5));
    btc = lerp(btc, lerp(float3(0.85, 0.87, 0.9), lcd, step(abs(bi - 1.0), 0.5) * (0.4 + 0.6 * q1)), sym);
    s0 = lerp(s0, btc, inb);
    float3 s1 = float3(0.01, 0.01, 0.03);
    float vk = floor((c.x + 0.5) * 32.0);
    float vl = bc_bal(vk / 31.0, (bc_hash(float2(vk, floor(q11 * 12.0))) - 0.5) * 0.5);
    float vy = abs(c.y) / 0.25;
    float vseg = step(vy, vl) * step(0.12, frac((c.x + 0.5) * 32.0)) * step(0.2, frac(vy * 14.0));
    s1 = lerp(s1, lerp(bc_hsv(hb + 0.25 * vy, 0.9, 1.0), bc_hsv(vk * 0.03 + q11 * 0.4, 0.9, 1.0), rain) * lerp(1.0, 0.35, step(0.0, c.y)), vseg);
    float sy = 0.05 * (q3 - 0.6) * sin(c.x * 21.0 + q11 * 9.0) + 0.04 * (q26 - 0.6) * sin(c.x * 47.0 - q11 * 13.0) + 0.03 * (q6 - 0.6) * sin(c.x * 97.0 + q11 * 17.0) + 0.02 * q1 * sin(c.x * 9.0);
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), smoothstep(0.005 + 0.004 * rain, 0.002, abs(c.y - sy)));
    float3 s2 = shell;
    float2 l4 = abs(c - float2(0.03, 0.012)) - float2(0.40, 0.165);
    s2 = lerp(s2, float3(0.02, 0.03, 0.03), step(max(l4.x, l4.y), 0.0));
    float ek = floor((c.x + 0.33) / 0.076);
    float ex = frac((c.x + 0.33) / 0.076) - 0.5;
    float ew = (c.x + 0.33) / 0.076 - 0.5;
    float ein = step(-0.5, ek) * step(ek, 9.5) * step(abs(c.y - 0.012), 0.15);
    float ey = 0.012 + 0.13 - 0.26 * bc_bal(ek / 9.0, 0.22 * sin(q11 * (1.0 + 0.13 * ek) + ek * 1.7));
    float cy = 0.012 + 0.13 - 0.26 * bc_bal(saturate(ew / 9.0), 0.22 * sin(q11 * (1.0 + 0.13 * ew) + ew * 1.7));
    s2 = lerp(s2, skin * 1.6, step(abs(ex), 0.05) * ein);
    s2 = lerp(s2, lcd * 0.7, smoothstep(0.006, 0.003, abs(c.y - cy)) * step(0.0, ew) * step(ew, 9.0));
    s2 = lerp(s2, bc_panel(float2(ex * 0.076, c.y - ey), float2(0.022, 0.011), lcd), step(max(abs(ex) * 0.076 - 0.022, abs(c.y - ey) - 0.011), 0.0) * step(-0.5, ek) * step(ek, 9.5));
    float pe = 0.012 + 0.10 - 0.20 * q22;
    s2 = lerp(s2, skin * 1.6, step(abs(c.x + 0.40), 0.004) * step(abs(c.y - 0.012), 0.15));
    s2 = lerp(s2, bc_panel(c - float2(-0.40, pe), float2(0.020, 0.011), float3(0.9, 0.9, 0.9)), step(max(abs(c.x + 0.40) - 0.020, abs(c.y - pe) - 0.011), 0.0));
    s2 = lerp(s2, lerp(skin * 2.0, lcd, 0.3 + 0.7 * q19), step(max(abs(c.x - 0.39) - 0.022, abs(c.y + 0.182) - 0.010), 0.0));
    float3 s3 = shell;
    float2 l5 = abs(c - float2(-0.012, 0.012)) - float2(0.41, 0.168);
    float in5 = step(max(l5.x, l5.y), 0.0);
    float prow = floor((c.y + 0.156) / 0.048);
    float pfy = frac((c.y + 0.156) / 0.048) - 0.5;
    float cur = step(abs(prow - crow), 0.5);
    s3 = lerp(s3, lerp(float3(0.02, 0.03, 0.03), float3(0.05, 0.10, 0.55), cur), in5);
    float ptr = prow - 4.0 * floor(prow / 4.0);
    float pt1 = step(0.5, ptr) * step(ptr, 1.5);
    float pt2 = step(1.5, ptr) * step(ptr, 2.5);
    float pt3 = step(2.5, ptr);
    float pmm = 3.0 + pt1 - pt2 + 2.0 * pt3;
    float pss = 20.0 - 8.0 * pt1 + 39.0 * pt2 - 13.0 * pt3;
    float ptx = bc_glyphs(float2((c.x + 0.395) / 0.042, pfy * 1.14), prow + 1.0) + bc_glyphs(float2((c.x + 0.372) / 0.042, pfy * 1.14), 38.0) + bc_words14(float2((c.x + 0.045) / 0.60, pfy * 0.32), 8.0 + ptr);
    ptx += bc_num(float2((c.x - 0.285) / 0.0264, pfy * 1.2), pmm, 1.0) + bc_glyphs(float2((c.x - 0.318) / 0.04, pfy * 1.2), 39.0) + bc_num(float2((c.x - 0.325) / 0.0264, pfy * 1.2), pss, 2.0);
    s3 = lerp(s3, lerp(lcd, float3(1.0, 1.0, 1.0), cur), saturate(ptx) * in5 * step(-0.5, prow) * step(prow, 6.5));
    s3 = lerp(s3, skin * 1.5, step(abs(c.x - 0.415), 0.012) * step(abs(c.y - 0.012), 0.168));
    s3 = lerp(s3, lcd * 0.8, step(abs(c.x - 0.415), 0.009) * step(abs(c.y - 0.012 + 0.11 - 0.22 * frac(q2 / 56.0)), 0.035));
    float3 col = lerp(desk, s0 * m0 + s2 * m2 + s3 * m3, inw * (1.0 - m1)) * (1.0 - m1) + s1 * m1;
    ret = col;
}
"""
    return warp, comp_k(0.45, 0.3, 0.03)


# ================================================================= 93 Wake.exe
# EIREOS. Modes: the error box (Wake.exe is not responding) drifting round the desktop and leaving a copy of
# itself wherever it has been, the way a hung program used to, the copies slowly dissolving; the blue screen
# (A fatal exception has occurred at the afters); the last screen of the night, It is now safe to stick the
# heating on, in orange on black; and the start-up screen, a ringed high cross in four colours waving over the clouds
# (the pack's own mark, not the real one). kick: the box lurches on.
# snare: the usual tearing. hats: speckle. drop: on the desktop, five more boxes at once and a clean slate;
# everywhere else, the blue screen until the second flash.
@preset("93 Wake.exe", nmodes=4, every=12, init=["wx=0.1; wy=0.05; vx=0.23; vy=0.17; fc=0;"],
        frame=["wsp=(0.6+energy+2*flash)*dt; wx=wx+vx*wsp; wy=wy+vy*wsp;",
               "vx=if(above(abs(wx),0.27),-sign(wx)*abs(vx),vx); vy=if(above(abs(wy),0.16),-sign(wy)*abs(vy),vy);",
               "fc=fc+1; q31=wx; q32=wy; q13=fc;"])
def p93():
    warp = H_GLYPH + H_STR + H_W10 + H_HASH + H_HSV + H_ROT + """float4 bc_dialog(float2 dp)
{
    float2 de = abs(dp) - float2(0.21, 0.105);
    float3 wc = float3(0.75, 0.75, 0.75);
    wc = lerp(wc, lerp(float3(0.30, 0.30, 0.30), float3(1.0, 1.0, 1.0), lerp(step(dp.y, 0.0), step(dp.x, 0.0), step(de.y, de.x))), step(-0.005, max(de.x, de.y)));
    float tb = step(abs(dp.x), 0.200) * step(abs(dp.y + 0.079), 0.017);
    wc = lerp(wc, float3(0.0, 0.0, 0.5), tb);
    float2 tq = float2((dp.x + 0.193) / 0.0185, (dp.y + 0.079) / 0.028);
    wc = lerp(wc, float3(1.0, 1.0, 1.0), saturate(bc_str4(tq, 32.0, 10.0, 20.0, 14.0, 4.0) + bc_str4(tq - float2(4.0, 0.0), 38.0, 14.0, 33.0, 14.0, 4.0)) * tb);
    float2 ic = dp - float2(-0.155, -0.012);
    float icr = length(ic);
    wc = lerp(wc, float3(0.85, 0.08, 0.08), step(icr, 0.030));
    wc = lerp(wc, float3(1.0, 1.0, 1.0), step(min(abs(ic.x + ic.y), abs(ic.x - ic.y)), 0.006) * step(icr, 0.021));
    wc = lerp(wc, float3(0.0, 0.0, 0.0), bc_words10((dp - float2(0.035, -0.012)) / float2(0.32, 0.08), 11.0));
    float2 bt = dp - float2(0.0, 0.066);
    float2 be = abs(bt) - float2(0.045, 0.019);
    float btm = step(max(be.x, be.y), 0.0);
    wc = lerp(wc, lerp(float3(0.30, 0.30, 0.30), float3(1.0, 1.0, 1.0), lerp(step(bt.y, 0.0), step(bt.x, 0.0), step(be.y, be.x))), btm * step(-0.004, max(be.x, be.y)));
    wc = lerp(wc, float3(0.0, 0.0, 0.0), bc_str4(float2((bt.x + 0.0185) / 0.0185, bt.y / 0.028), 24.0, 20.0, 0.0, 0.0, 2.0));
    return float4(wc, step(max(de.x, de.y), 0.0));
}
shader_body
{
""" + C0 + MODEW(4) + """    float3 desk = float3(0.0, 0.50, 0.50);
    float3 prev = tex2D(sampler_main, uv).xyz;
    float fade = 0.10 * step(0.965, tex2D(sampler_noise_lq, (floor(uv * texsize.xy) + float2(floor(frac(time * 7.13) * 256.0), floor(frac(time * 3.71) * 256.0)) + float2(0.5, 0.5)) / 256.0).x);
    float3 s0 = lerp(prev, desk, saturate(fade + step(q13, 20.5) + 0.25 * step(0.9, q23) + 0.15 * (1.0 - q16) * step(q16, 0.98)));
    float4 d0 = bc_dialog(c - float2(q31, q32));
    s0 = lerp(s0, d0.xyz, d0.w);
    float fi = 0.0;
    for (int i = 0; i < 5; i++)
    {
        float4 dk = bc_dialog(c - float2(bc_hash(float2(fi, q24)) - 0.5, (bc_hash(float2(q24, fi + 7.0)) - 0.5) * 0.4) * 0.8);
        s0 = lerp(s0, dk.xyz, dk.w * step(q30, 1.5) * step(fi * 0.18, 1.0 - q23));
        fi += 1.0;
    }
    float3 blue = float3(0.0, 0.0, 0.62);
    float2 hq = abs(c - float2(0.0, -0.165)) - float2(0.10, 0.026);
    float3 s1 = lerp(blue, float3(0.72, 0.72, 0.72), step(max(hq.x, hq.y), 0.0));
    float2 hg = float2((c.x + 0.0831) / 0.0277, (c.y + 0.165) / 0.042);
    s1 = lerp(s1, blue, saturate(bc_str4(hg, 14.0, 18.0, 27.0, 14.0, 4.0) + bc_str4(hg - float2(4.0, 0.0), 24.0, 28.0, 0.0, 0.0, 2.0)));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), bc_words10((c - float2(0.0, -0.075)) / float2(0.86, 0.215), 13.0));
    float grow = floor((c.y + 0.02) / 0.034);
    float wx2 = (c.x + 0.5) * 16.0 + bc_hash(float2(grow, 1.0)) * 5.0;
    float greek = step(0.0, grow) * step(grow, 5.5) * step(abs(frac((c.y + 0.02) / 0.034) - 0.5), 0.22) * step(abs(c.x), 0.42 - 0.12 * bc_hash(float2(grow, 2.0)))
                * step(0.18, frac(wx2)) * step(0.3, bc_hash(float2(floor(wx2), grow))) * step(0.25, frac(wx2 * 5.0));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), greek * 0.9);
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), step(abs(c.x + 0.05), 0.012) * step(abs(c.y - 0.225), 0.004) * step(0.5, frac(q11 * 1.5)));
    float3 s2 = float3(1.0, 0.55, 0.10) * bc_words10(c / (float2(0.84, 0.21) * (1.0 + 0.02 * q1)), 12.0);
    s2 += float3(0.05, 0.03, 0.01) * bc_hash(floor(c * float2(240.0, 135.0)) + float2(floor(q11 * 30.0), q28)) * (0.4 + q21);
    float cn = tex2D(sampler_noise_hq, c * float2(0.35, 0.7) + float2(q11 * 0.008, 0.0)).x * 0.6 + tex2D(sampler_noise_hq, c * float2(0.9, 1.6) + float2(q11 * 0.012, 0.3)).y * 0.4;
    float3 s3 = lerp(float3(0.25, 0.50, 0.90), float3(0.97, 0.98, 1.0), smoothstep(0.45, 0.70, cn));
    float2 fp = c - float2(0.03, -0.06);
    fp.y += 0.016 * sin(fp.x * 22.0 + q11 * 2.5) * (1.0 + q1);
    float2 ap = abs(fp);
    float flare = 0.012 * smoothstep(0.03, 0.115, max(ap.x, ap.y));
    float arm = step(min(ap.x, ap.y), 0.028 + flare) * step(max(ap.x, ap.y), 0.115);
    float armo = step(min(ap.x, ap.y), 0.036 + flare) * step(max(ap.x, ap.y), 0.123);
    float rgd = abs(length(fp) - 0.074);
    float3 pc = lerp(lerp(float3(0.90, 0.20, 0.10), float3(0.15, 0.65, 0.20), step(0.0, fp.x)), lerp(float3(0.15, 0.35, 0.90), float3(0.98, 0.80, 0.10), step(0.0, fp.y)), step(ap.x, ap.y));
    s3 = lerp(s3, float3(0.05, 0.05, 0.08), saturate(armo + step(rgd, 0.020)));
    s3 = lerp(s3, float3(0.93, 0.94, 0.97), step(rgd, 0.012));
    s3 = lerp(s3, pc, arm);
    s3 = lerp(s3, float3(0.05, 0.05, 0.08), step(length(fp), 0.024));
    s3 = lerp(s3, float3(0.93, 0.94, 0.97), step(length(fp), 0.016));
    float bits = step(-0.32, fp.x) * step(fp.x, -0.125) * step(abs(fp.y), 0.10) * step(bc_hash(floor(fp / 0.02) + float2(floor(q11 * 6.0), 0.0)), (fp.x + 0.32) / 0.22) * step(0.2, frac(fp.x / 0.02)) * step(0.2, frac(fp.y / 0.02));
    s3 = lerp(s3, lerp(float3(0.90, 0.20, 0.10), float3(0.15, 0.35, 0.90), step(0.0, fp.y)), bits);
    float2 lg = float2((c.x + 0.198) / 0.066, (c.y - 0.135) / 0.10);
    float logo = saturate(bc_str4(lg, 14.0, 18.0, 27.0, 14.0, 4.0) + bc_str4(lg - float2(4.0, 0.0), 24.0, 28.0, 0.0, 0.0, 2.0));
    s3 = lerp(s3, float3(0.02, 0.03, 0.10), logo);
    s3 = lerp(s3, lerp(float3(0.0, 0.0, 0.45), float3(0.45, 0.70, 1.0), frac(c.x * 1.5 - q11 * 0.6)), step(0.245, c.y));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    ret = lerp(col, s1, step(q30, 1.5) * (m2 + m3));
}
"""
    return warp, comp_k(0.3, 0.3, 0.03)


# ================================================================= 94 Calculator Words
# The back of maths class. A calculator (RAVIO fx-200BPM, with a heart key and a star key) types a number, one
# digit per kick, holds it, and then turns upside down so that 0.7734 reads hELLO, 919 reads GIG, 5508 BOSS,
# 53045 ShOES and 5338 BEES; sixteen kicks a word. Modes: the calculator on squared paper; the display close
# up; six calculators in different plastics turning opposite ways; and the keys close up. kick: a key lights and
# a digit lands. snare: one of the sums keys lights. hats: the solar cell glints. drop: 200 on the display, and
# every calculator spins right round.
@preset("94 Calculator Words", nmodes=4, every=12, init=["ro=0;"],
        frame=["cb=bcount-16*floor(bcount/16); wd=floor(bcount/16); wd=wd-5*floor(wd/5); ro=ro+(above(cb,9.5)-ro)*min(1,dt*6); q31=cb; q32=ro; q13=wd;"])
def p94():
    warp = H_GLYPH + H_W13 + H_HASH + H_HSV + H_ROT + """float bc_bit(float m, float d)
{
    return step(0.25, frac(floor(m / d + 0.001) * 0.5));
}
float bc_seg7(float2 p, float d)
{
    float mk = 63.0 * step(abs(d), 0.5) + 6.0 * step(abs(d - 1.0), 0.5) + 91.0 * step(abs(d - 2.0), 0.5) + 79.0 * step(abs(d - 3.0), 0.5) + 102.0 * step(abs(d - 4.0), 0.5)
             + 109.0 * step(abs(d - 5.0), 0.5) + 125.0 * step(abs(d - 6.0), 0.5) + 7.0 * step(abs(d - 7.0), 0.5) + 127.0 * step(abs(d - 8.0), 0.5) + 111.0 * step(abs(d - 9.0), 0.5);
    float2 q = float2(p.x + p.y * 0.10, p.y);
    float hz = step(abs(q.x), 0.19);
    float ha = hz * step(abs(q.y + 0.37), 0.05);
    float hg = hz * step(abs(q.y), 0.05);
    float hd = hz * step(abs(q.y - 0.37), 0.05);
    float vr = step(abs(q.x - 0.25), 0.05);
    float vl = step(abs(q.x + 0.25), 0.05);
    float vt = step(abs(q.y + 0.185), 0.125);
    float vb = step(abs(q.y - 0.185), 0.125);
    float on7 = ha * bc_bit(mk, 1.0) + vr * vt * bc_bit(mk, 2.0) + vr * vb * bc_bit(mk, 4.0) + hd * bc_bit(mk, 8.0) + vl * vb * bc_bit(mk, 16.0) + vl * vt * bc_bit(mk, 32.0) + hg * bc_bit(mk, 64.0);
    return max(saturate(on7), 0.10 * saturate(ha + hg + hd + (vr + vl) * (vt + vb)));
}
float bc_wordv(float w)
{
    return lerp(lerp(7734.0, 919.0, step(0.5, w)), lerp(5508.0, lerp(53045.0, 5338.0, step(3.5, w)), step(2.5, w)), step(1.5, w));
}
float bc_wordn(float w)
{
    return lerp(lerp(5.0, 3.0, step(0.5, w)), lerp(4.0, lerp(5.0, 4.0, step(3.5, w)), step(2.5, w)), step(1.5, w));
}
float bc_lcd(float2 p)
{
    float big = step(q30, 3.5);
    float v = lerp(bc_wordv(q13), 200.0, big);
    float nd = lerp(bc_wordn(q13), 3.0, big);
    float shown = lerp(min(q31 + 1.0, nd), 3.0, big);
    float r = floor(8.0 - p.x);
    float num = floor(v / pow(10.0, nd - shown) + 0.001);
    float dg = floor(num / pow(10.0, r) + 0.001);
    dg = dg - 10.0 * floor(dg / 10.0);
    float vis = step(r, shown - 0.5);
    float2 f = float2(frac(p.x) - 0.5, p.y);
    float s = bc_seg7(f, lerp(-1.0, dg, vis));
    float dpm = step(length((f - float2(0.44, 0.40)) * float2(1.0, 2.0)), 0.07) * step(abs(r - shown + 1.0), 0.5) * step(1.5, shown) * step(q13, 0.5) * (1.0 - big);
    return max(s, dpm) * step(abs(p.y), 0.5) * step(0.0, p.x) * step(p.x, 8.0);
}
float3 bc_calc(float2 p, float3 bodyc, float3 under)
{
    float2 be = abs(p) - float2(0.16, 0.245);
    float3 col = bodyc * (0.85 + 0.15 * step(be.x, -0.008) * step(be.y, -0.008));
    float2 le = abs(p - float2(0.0, -0.165)) - float2(0.137, 0.046);
    float3 lcdc = lerp(float3(0.03, 0.06, 0.04), float3(0.35, 1.0, 0.55), bc_lcd(float2((p.x + 0.135) / 0.03375, (p.y + 0.165) / 0.072)));
    col = lerp(col, float3(0.05, 0.05, 0.06), step(max(le.x, le.y), 0.006));
    col = lerp(col, lcdc, step(max(le.x, le.y), 0.0));
    col = lerp(col, float3(0.55, 0.57, 0.62), bc_words13((p - float2(-0.045, -0.226)) / float2(0.20, 0.05), 5.0));
    float2 se = abs(p - float2(0.105, -0.226)) - float2(0.040, 0.011);
    col = lerp(col, float3(0.22, 0.12, 0.10) + float3(0.5, 0.4, 0.3) * q21 * step(0.5, frac(p.x * 50.0)), step(max(se.x, se.y), 0.0));
    float2 kg = float2((p.x + 0.135) / 0.0675, (p.y + 0.098) / 0.066);
    float2 kid = floor(kg);
    float2 kf = frac(kg) - float2(0.5, 0.5);
    float keym = step(max(abs(kf.x) - 0.40, abs(kf.y) - 0.36), 0.0) * step(0.0, kg.x) * step(kg.x, 4.0) * step(0.0, kg.y) * step(kg.y, 5.0);
    float c3 = step(2.5, kid.x);
    float lab0 = lerp(lerp(12.0, 42.0, step(0.5, kid.x)), lerp(40.0, 50.0, c3), step(1.5, kid.x));
    float lab4 = lerp(lerp(0.0, 38.0, step(0.5, kid.x)), lerp(57.0, 58.0, c3), step(1.5, kid.x));
    float labn = lerp(10.0 - 3.0 * kid.y + kid.x, lerp(41.0, lerp(44.0, 45.0, step(2.5, kid.y)), step(1.5, kid.y)), c3);
    float lab = lerp(lerp(lab0, labn, step(0.5, kid.y)), lab4, step(3.5, kid.y));
    float isnum = step(lab, 9.5);
    float toprow = step(kid.y, 0.5);
    float nd = bc_wordn(q13);
    float shown = min(q31 + 1.0, nd);
    float num = floor(bc_wordv(q13) / pow(10.0, nd - shown) + 0.001);
    float typing = step(q31, nd - 0.5) * (1.0 - step(q30, 3.5));
    float hit = step(abs(lab - (num - 10.0 * floor(num / 10.0))), 0.5) * typing * q1 + 0.6 * c3 * step(abs(kid.y - floor(q27 * 4.99)), 0.5) * q19;
    float3 keyc = lerp(lerp(float3(0.10, 0.10, 0.12), float3(0.22, 0.22, 0.25), isnum), float3(0.55, 0.22, 0.04), toprow);
    keyc = lerp(keyc, float3(1.0, 0.95, 0.5), saturate(hit)) * (1.0 - 0.25 * step(0.22, kf.y));
    col = lerp(col, keyc, keym);
    col = lerp(col, lerp(float3(1.0, 1.0, 1.0), float3(0.75, 0.95, 1.0), isnum * (1.0 - toprow)), bc_glyphs(kf / 0.62, lab) * keym);
    return lerp(under, col, step(length(max(be + float2(0.02, 0.02), float2(0.0, 0.0))), 0.02));
}
shader_body
{
""" + C0R + MODEW(4) + """    float spin = 3.14159 * q32 + 6.2832 * q23;
    float2 cr = bc_rot(c, spin);
    float3 bodyc = bc_hsv(0.62 + q24 * 0.17, 0.35, 0.34);
    float3 bg = float3(0.03, 0.035, 0.05) + float3(0.0, 0.09, 0.13) * saturate(step(0.94, frac(c.x * 22.0)) + step(0.94, frac(c.y * 22.0)));
    float3 s0 = lerp(bg, float3(0.0, 0.0, 0.0), 0.3 * step(length(max(abs(cr - float2(0.012, 0.012)) - float2(0.14, 0.225), float2(0.0, 0.0))), 0.02));
    s0 = bc_calc(cr, bodyc, s0);
    float2 lp1 = float2((cr.x + 0.46) / 0.115, cr.y / 0.25);
    float3 s1 = float3(0.03, 0.06, 0.04) * (0.85 + 0.30 * step(0.5, frac(cr.x * 160.0)) * step(0.5, frac(cr.y * 160.0)));
    s1 = lerp(s1, float3(0.06, 0.25, 0.12), bc_lcd(lp1 - float2(0.04, 0.03)));
    s1 = lerp(s1, float3(0.35, 1.0, 0.55), bc_lcd(lp1));
    s1 = lerp(s1, float3(0.05, 0.05, 0.06), step(0.20, abs(cr.y)));
    float2 tg = float2((c.x + 0.5) * 3.0, (c.y + 0.28125) / 0.28125);
    float2 tid = floor(tg);
    float2 tp = float2((frac(tg.x) - 0.5) * 0.3333, (frac(tg.y) - 0.5) * 0.28125);
    float3 s2 = bc_calc(bc_rot(tp, spin * (1.0 - 2.0 * step(0.5, frac((tid.x + tid.y) * 0.5)))) / 0.52, bc_hsv(bc_hash(tid + float2(q24, 0.0)), 0.65, 0.40), bg);
    float3 s3 = bc_calc(float2(c.x * 0.33, 0.067 + 0.06 * sin(q11 * 0.5) + c.y * 0.33), bodyc, bg);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + rough_tail("0.82") + """    ret = col;
}
"""
    return warp, comp_tape(0.45, 0.55, 0.03)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

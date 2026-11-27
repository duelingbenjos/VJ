"""Bog Couture, 26 Nov evening review, worker G: Gabba Gaeilge and its mutations, Neo-Rave Ceili, Ninety-Nine and
Rainbow Road.

Benji's notes: "Gabba Gaeilge needs work. The slogans need to be..." and "Gabba GAELGE is lit - I want more mutations
of this"; "Neo rave ceili is ok, but needs work"; "Rainbow road - needs more"; "Ninety nine, needs a proper image of a
ninety-nine" and "the flake needs to stick into the icecream properly".

These presets moved here from build_presets2.py (20), build_presets3.py (26) and build_presets7c.py (113, 114) so that
each is built by one file only. Same scene machinery as Vols. 7 and 8 (build_presets6.py): modes() moves to another
scene every dozen or so capped flashes and on every drop; MODEW(n) gives each scene's weight. Run with part of a
preset's name to build just that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k.

Artwork: bc_99.png, a ninety-nine composed from three photographs (public domain / CC0, see ARTWORK SOURCES): a wafer
cornet, a soft-serve swirl laid over its rim, and a Flake pushed into the top of the swirl. Two cells
of 512 x 1024: cell 0 R = picture tones (0 background, 64..255 subject), G = how much is ice cream, B = how much is
wafer; cell 1 R = the Flake, in its place, darkened where it goes into the cream. The fingers holding the cornet hid
the bottom of the cone, so its tip is continued from the cone's own wafer just above it."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGANS, H_CELTIC, kpost
from build_presets3 import morph

from build_presets7c import DISTORT, roughen, rough_comp   # the Denon-test rough-up (26 Nov)
V7.PRESETS.clear()                    # this file builds only its own presets


# ---------------------------------------------------------------- the ninety-nine
# bc_99(p, cream, fout, grow): p is the 99's own space, x -0.5..0.5 across the cell and y -0.5..0.5 down it (the cell
# is twice as tall as it is wide, so draw it with p = (c - pos) / float2(0.5 * S, S) for a cell S tall on screen; the 99
# itself is about 0.83 S tall, flake tip at p.y = -0.37, cone tip at p.y = 0.45).
# cream: the ice cream's colour. fout: 0 = the Flake pushed in, 1 = pulled right out along its own line.
# grow: how much of the swirl has been piped (1 = all of it). Returns colour and coverage.
N99 = """sampler sampler_fw_bc_99;
float4 bc_99(float2 p, float3 cream, float fout, float grow)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    float3 a = tex2D(sampler_fw_bc_99, float2(clamp(q.x, 0.004, 0.996) * 0.5, clamp(q.y, 0.002, 0.998))).xyz * inb;
    float2 qf = q + float2(0.3125, 0.2706) * fout;
    float inf = step(0.0, qf.x) * step(qf.x, 1.0) * step(0.0, qf.y) * step(qf.y, 1.0);
    float fv = tex2D(sampler_fw_bc_99, float2(0.5 + clamp(qf.x, 0.004, 0.996) * 0.5, clamp(qf.y, 0.002, 0.998))).x * inf;
    float al = saturate(a.x * 4.0);
    float t = saturate((a.x / max(al, 0.02) - 0.25) / 0.75);
    float wc = saturate(a.y / max(al, 0.02));
    float ww = saturate(a.z / max(al, 0.02));
    float front = lerp(0.53, 0.15, grow) + 0.012 * sin(q.x * 40.0 - grow * 25.0);
    al *= lerp(1.0, smoothstep(front - 0.004, front + 0.004, q.y), wc);
    float3 hand = lerp(float3(0.40, 0.24, 0.18), float3(0.98, 0.78, 0.64), t);
    float3 waf = lerp(float3(0.50, 0.26, 0.08), float3(1.0, 0.80, 0.44), t);
    float3 crm = cream * lerp(0.58, 1.06, t);
    float3 rgb = lerp(lerp(hand, waf, ww), crm, wc);
    float fa = saturate(fv * 4.0);
    float ft = saturate((fv / max(fa, 0.02) - 0.25) / 0.75);
    float3 fl = lerp(float3(0.20, 0.09, 0.03), float3(0.72, 0.45, 0.25), ft);
    float oa = max(al, fa);
    return float4((fl * fa * (1.0 - al) + rgb * al) / max(oa, 0.001), oa);
}
float3 bc_flav(float k)
{
    k = k - 4.0 * floor(k / 4.0);
    return lerp(lerp(float3(1.0, 0.97, 0.88), float3(1.0, 0.74, 0.82), step(0.5, k)), lerp(float3(0.72, 0.96, 0.80), float3(1.0, 0.93, 0.58), step(2.5, k)), step(1.5, k));
}
"""


# ================================================================= 113 Ninety-Nine
# A ninety-nine, a real one (composed from photographs: cone in a hand, the swirl, a Flake pushed into it).
# Modes: the pour, the swirl piped up the cone tier by tier and the Flake pushed in at the end, then the next one slides
# in; a conveyor of 99s in two rows going opposite ways, every Flake jumping out on the snare; the side of the van,
# MIND THAT CHILD, the price star, a 99 held out over the counter and a gull patrolling the roof; the gull and the 99 face
# to face; and a kaleidoscope of 99s, two rings turning against each other.
# kick: the 99s bob and the rings swell. snare: the Flakes jump, the gull lunges and the 99 dodges. hats: sugar
# sparkles. drop: hundreds and thousands rain down and the flavours change.
# Denon test (26 Nov): taken into the night: dark neon stripes, the van under a sodium lamp against a night sky, the
# 99s carrying the light; the picture bends with the music and smears trails, and the drop tears the tape.
@preset("113 Ninety-Nine", nmodes=5, every=12, init=["sv=0;"], frame=["sv=sv+(0.10+0.12*energy+0.30*flash)*dt; q31=sv;"])
def p113():
    warp = N99 + H_TRACE2 + H_W12 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float4 bc_cut(float2 p, float idx, float3 dark, float3 light)
{
    float v = bc_trace2(p, idx);
    return float4(lerp(dark, light, saturate((v - 0.25) / 0.75)), step(0.12, v));
}
shader_body
{
""" + C0 + MODEW(5) + DISTORT + """    float fl = q24;
    float3 stripes = lerp(float3(0.24, 0.02, 0.13), float3(0.03, 0.01, 0.05), step(0.5, frac((c.x + c.y) * 5.0 + q31 * 0.3)));
    float cyc = q31 * 0.45;
    float prog = frac(cyc);
    float grow = smoothstep(0.08, 0.66, prog);
    float fout = 1.0 - smoothstep(0.70, 0.84, prog);
    float slide = -0.75 * (1.0 - smoothstep(0.0, 0.08, prog)) + 0.75 * smoothstep(0.94, 1.0, prog);
    float3 cr0 = bc_flav(floor(cyc) + fl);
    float S0 = 0.62;
    float2 pos0 = float2(slide + 0.006 * sin(q11 * 2.0) * (1.0 + 2.0 * q1), -0.022 - 0.006 * q1);
    float2 p0 = (c - pos0) / float2(0.5 * S0, S0);
    p0.x += 0.012 * sin(p0.y * 9.0 + q11 * 4.0) * q1 * smoothstep(0.1, -0.3, p0.y);
    float3 s0 = stripes;
    float sx = pos0.x + 0.5 * S0 * lerp(0.0, 0.17, grow) + 0.004 * sin(c.y * 50.0 + q11 * 14.0);
    float stop = pos0.y + S0 * (lerp(0.53, 0.17, grow) - 0.5);
    float pour = step(0.02, grow) * step(grow, 0.995) * step(abs(c.x - sx), 0.011) * step(c.y, stop);
    s0 = lerp(s0, cr0 * (0.80 + 0.20 * step(0.5, frac(c.y * 30.0 - q11 * 6.0))), pour);
    s0 = lerp(s0, float3(0.55, 0.57, 0.62) * (0.7 + 0.3 * smoothstep(0.03, -0.03, c.x - sx)), step(abs(c.x - sx), 0.035 - 0.018 * saturate((c.y + 0.28) / 0.04)) * step(c.y, -0.245));
    float4 n0 = bc_99(p0, cr0, fout, grow);
    s0 = lerp(s0, float3(0.0, 0.0, 0.0), 0.22 * bc_99(p0 - float2(-0.04, -0.012), cr0, fout, grow).w * (1.0 - n0.w));
    s0 = lerp(s0, n0.xyz, n0.w);
    s0 += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(c * 110.0) + float2(q28, 1.0))) * q21 * n0.w;
    float row = step(0.0, c.y);
    float dir = 1.0 - 2.0 * row;
    float gx = c.x * 7.0 + dir * q31 * 1.6 + row * 0.5;
    float gi = floor(gx);
    float odd = step(0.5, frac(gi * 0.5));
    float gh = bc_hash(float2(gi, row * 7.0 + fl));
    float3 bgc = lerp(lerp(float3(1.0, 0.62, 0.74), float3(0.62, 0.93, 0.80), step(0.33, gh)), float3(1.0, 0.92, 0.55), step(0.66, gh));
    float hop = 0.012 * (1.0 - 2.0 * odd) * cos(q2 * 3.14159) * (1.0 - q1);
    float2 lp = float2((frac(gx) - 0.5) / 7.0, c.y - (row * 0.28 - 0.14) + hop + 0.013);
    float4 n1 = bc_99(lp / float2(0.16, 0.32), bc_flav(gi + row + fl), saturate(q19 * 0.9) * step(0.5, frac(gi * 0.5 + q20 * 0.5)), 1.0);
    float3 s1 = lerp(bgc * 0.2 * (0.92 + 0.08 * step(0.5, frac((c.x - c.y) * 22.0))), n1.xyz, n1.w);
    s1 = lerp(s1, bc_hsv(0.9 + row * 0.4, 0.8, 0.8), step(0.48, abs(frac(gx) - 0.5)) * 0.9);
    s1 = lerp(s1, float3(0.85, 0.20, 0.30), step(abs(c.y), 0.005));
    float roof = -0.170;
    float3 s2 = lerp(float3(0.17, 0.13, 0.09), float3(0.26, 0.04, 0.12), step(0.155, c.y));
    s2 = lerp(s2, float3(0.85, 0.20, 0.30), step(abs(c.y - 0.155), 0.005));
    float2 hq = c - float2(-0.17, 0.045);
    s2 = lerp(s2, lerp(float3(0.10, 0.12, 0.18), float3(0.35, 0.40, 0.50), saturate(0.5 - hq.y * 5.0)), step(abs(hq.x), 0.15) * step(abs(hq.y), 0.080));
    float4 n2 = bc_99((c - float2(-0.15 + 0.03 * sin(q31 * 3.0), 0.062 + 0.008 * cos(q2 * 3.14159))) / float2(0.13, 0.26), bc_flav(fl + 1.0), 0.25 * q19, 1.0);
    s2 = lerp(s2, n2.xyz, n2.w * step(abs(hq.x), 0.15) * step(hq.y, 0.080));
    s2 = lerp(s2, lerp(float3(0.60, 0.10, 0.25), float3(0.38, 0.32, 0.26), step(0.5, frac(hq.x * 16.0))), step(abs(hq.x), 0.17) * step(-0.125, hq.y) * step(hq.y, -0.072 + 0.010 * abs(sin(hq.x * 55.0))));
    s2 = lerp(s2, float3(0.35, 0.33, 0.30), step(abs(hq.x), 0.158) * step(abs(hq.y - 0.086), 0.007));
    s2 = lerp(s2, float3(0.85, 0.10, 0.14), bc_words12((c - float2(0.0, -0.125)) / float2(0.56, 0.14), 11.0));
    float2 sq = bc_rot(c - float2(0.26, 0.045), 0.15 * sin(q11 * 1.2));
    float starm = step(length(sq), 0.118 + 0.020 * cos(atan2(sq.y, sq.x) * 12.0) + 0.006 * q1);
    s2 = lerp(s2, float3(0.85, 0.70, 0.10), starm);
    s2 = lerp(s2, float3(0.85, 0.10, 0.14), bc_words12(sq / float2(0.21, 0.0525), 12.0) * starm);
    s2 = lerp(s2, float3(0.06, 0.06, 0.08), step(length(float2(abs(c.x) - 0.30, c.y - 0.285)), 0.075));
    s2 = lerp(s2, float3(0.55, 0.56, 0.60), step(length(float2(abs(c.x) - 0.30, c.y - 0.285)), 0.035));
    float fn = 0.0;
    for (int n = 0; n < 3; n++)
    {
        float nu = frac(q11 * 0.35 + fn / 3.0);
        s2 = lerp(s2, bc_hsv(fn * 0.33 + q28 * 0.1, 0.8, 0.85), bc_glyphs((c - float2(0.02 + 0.10 * nu + 0.015 * sin(nu * 12.0), 0.11 - 0.14 * nu)) / (0.05 + 0.03 * nu), 59.0) * smoothstep(1.0, 0.7, nu) * (0.5 + 0.5 * q21));
        fn += 1.0;
    }
    float3 sky3 = lerp(float3(0.01, 0.015, 0.05), float3(0.07, 0.05, 0.12), saturate(c.y * 2.0 + 0.5));
    s2 = lerp(s2, sky3, step(c.y, roof));
    s2 = lerp(s2, float3(0.85, 0.20, 0.30), step(abs(c.y - roof - 0.004), 0.004));
    float gxw = 0.30 * sin(q31 * 2.2);
    float gdir = sign(cos(q31 * 2.2));
    float4 gl = bc_cut(float2((c.x - gxw) * -gdir, c.y - roof + 0.052 + 0.004 * abs(sin(q11 * 9.0))) / 0.105, 5.0, float3(0.12, 0.10, 0.10), float3(0.95, 0.75, 0.50));
    s2 = lerp(s2, gl.xyz, gl.w);
    float3 s3 = lerp(sky3, float3(0.40, 0.10, 0.50), 0.5 * step(0.5, frac(atan2(c.y + 0.4, c.x - 0.5) * 2.5 + q31 * 0.2)) * saturate(1.0 - length(c - float2(0.5, -0.4)) * 1.2));
    float4 g3 = bc_cut(float2(-(c.x + 0.20 - 0.10 * q19), c.y + 0.01 - 0.012 * cos(q2 * 3.14159) * (1.0 - q1)) / 0.50, 5.0, float3(0.10, 0.09, 0.10), float3(0.95, 0.75, 0.50));
    float4 c3 = bc_99((c - float2(0.22 + 0.07 * q19, -0.02 - 0.03 * q19)) / float2(0.31, 0.62), bc_flav(fl + 2.0), 0.0, 1.0);
    s3 = lerp(s3, c3.xyz, c3.w);
    s3 = lerp(s3, g3.xyz, g3.w);
    float r4 = length(c);
    float a4 = atan2(c.y, c.x);
    float3 s4 = lerp(float3(0.30, 0.03, 0.15), float3(0.02, 0.01, 0.05), step(0.5, frac(a4 * 1.909859 + log(r4 + 0.02) * 1.5 - q31 * 0.8)));
    s4 = lerp(s4, bc_hsv(q11 * 0.05, 0.8, 0.3), 0.25);
    float sec1 = 0.7853982;
    float aa1 = a4 + q31 * 0.55;
    float k1 = floor(aa1 / sec1 + 0.5);
    float ac1 = aa1 - k1 * sec1;
    float2 l1 = float2(r4 * sin(ac1), r4 * cos(ac1));
    float4 o1 = bc_99(float2(l1.x, -(l1.y - 0.205 - 0.014 * q1)) / float2(0.145, 0.29), bc_flav(k1 + fl), 0.10 * q19 * step(0.5, frac(k1 * 0.5 + q20 * 0.5)), 1.0);
    s4 = lerp(s4, float3(0.0, 0.0, 0.0), 0.18 * smoothstep(0.30, 0.22, r4) * smoothstep(0.10, 0.16, r4) * (1.0 - o1.w));
    s4 = lerp(s4, o1.xyz, o1.w);
    float sec2 = 1.5707963;
    float aa2 = a4 - q31 * 0.9;
    float k2 = floor(aa2 / sec2 + 0.5);
    float ac2 = aa2 - k2 * sec2;
    float2 l2 = float2(r4 * sin(ac2), r4 * cos(ac2));
    float4 o2 = bc_99(float2(l2.x, -(l2.y - 0.058 - 0.006 * q1)) / float2(0.06, 0.12), bc_flav(k2 + fl + 2.0), 0.0, 1.0);
    s4 = lerp(s4, o2.xyz, o2.w);
    s4 += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(c * 120.0) + float2(q28, 3.0))) * q21 * (o1.w + o2.w);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3 + s4 * m4;
    float rainy = step(q30, 3.5);
    float2 hg = float2(c.x * 30.0, (c.y - q11 * 0.45) * 30.0);
    float2 hid = floor(hg);
    float hh = bc_hash(hid);
    float2 hr = bc_rot(frac(hg) - float2(0.5, 0.5), hh * 6.28);
    col = lerp(col, bc_hsv(hh * 7.0, 0.85, 1.0), step(abs(hr.x), 0.30) * step(abs(hr.y), 0.09) * step(0.72, hh) * rainy);
    ret = col;
}
"""
    return roughen(warp, 0.6), rough_comp(0.45, 0.5, 0.03)


# ---------------------------------------------------------------- Gabba Gaeilge and its mutations
# The DNA: blood red, hazard yellow, bone and black; the triskele from bc_celtic (cell 0) turning a third of a turn on every
# kick, like a stomp; hazard tape; the approved slogans slammed in big, a new one on every capped flash; chromatic
# split on the kick, glitch bands on the highs and a negative flash on every other (or every fourth) capped flash
# (comp). The first four capped flashes after a drop swap the red and the yellow.
# The mutations (122-124) carry no slogans (26 Nov evening: slogans only where they are the point). In their shaders
# bc_slogans() is this stand-in: every slogan slot (a 4:1 strip) shows a row of four Celtic symbols instead, the
# symbol changing with the slot's line number (never cell 7, the drawn stone circle). It must come after H_CELTIC.
H_GSYM = """float bc_slogans(float2 p, float idx)
{
    float k = idx - 7.0 * floor(idx / 7.0);
    float2 q = float2(frac(p.x * 4.0 + 0.5) - 0.5, p.y) * 1.15;
    return bc_celtic(q, k) * step(abs(p.x), 0.5) * step(abs(p.y), 0.5);
}
"""
GABBA = """float bc_hazs(float2 c, float sc, float sp)
{
    return step(0.5, frac((c.x + c.y) * sc + sp));
}
float bc_sl(float2 c, float2 pos, float w, float idx)
{
    return bc_slogans((c - pos) / float2(w, w * 0.25), idx);
}
float bc_tri(float2 c, float2 pos, float sz, float ta)
{
    return bc_celtic(bc_rot(c - pos, ta) / sz, 0.0);
}
"""
GINK = """    float drp = step(q30, 3.5);
    float3 gR = lerp(float3(0.82, 0.02, 0.03), float3(1.0, 0.82, 0.0), drp);
    float3 gY = lerp(float3(1.0, 0.84, 0.0), float3(0.82, 0.02, 0.03), drp);
    float3 gW = float3(1.0, 0.97, 0.92);
    float3 gK = float3(0.02, 0.015, 0.015);
    float tang = 2.0943951 * (q2 - q1);
    float wi = q10 + floor(q12 * 41.0);
    wi = wi - NSLOG * floor(wi / NSLOG);
    float punch = 1.0 + 0.30 * q9;
    float r = length(c);
"""
# the big slam, weighted by w: the slogan in bone (hazard yellow on every other flash) with a hard black drop shadow
def SLAM(w, width="0.84", pos="0.0, 0.0"):
    return """    float wsh = bc_sl(c, float2(%(pos)s) + float2(0.011, 0.011), %(wd)s * (1.0 + 0.15 * q9), wi);
    float wsm = bc_sl(c, float2(%(pos)s), %(wd)s * (1.0 + 0.15 * q9), wi);
    col = lerp(col, gK, wsh * (%(w)s));
    col = lerp(col, lerp(gW, gY, step(0.5, frac(q10 * 0.5))), wsm * (%(w)s));
""" % {"w": w, "wd": width, "pos": pos}

def gcomp(every=2):
    return H_HASH + """shader_body
{
    float glt = saturate((q6 - 1.15) * 2.0);
    float2 u2 = uv;
    float band = floor(uv.y * 24.0 + floor(time * 16.0));
    u2.x += (bc_hash(float2(band, 3.1)) - 0.5) * 0.10 * glt * step(0.55, bc_hash(float2(band, 9.7)));
    u2 = (u2 - float2(0.5, 0.5)) / (1.0 + 0.035 * q1) + float2(0.5, 0.5);
    float2 cdir = u2 - float2(0.5, 0.5);
    float ab = 0.004 + 0.02 * q1;
    float3 col;
    col.x = tex2D(sampler_main, u2 - cdir * ab).x;
    col.y = tex2D(sampler_main, u2).y;
    col.z = tex2D(sampler_main, u2 + cdir * ab).z;
    col += GetBlur2(uv) * 0.3;
    float flip = step(1.0 - 1.0 / %(e)s.0, frac(q10 / %(e)s.0)) * step(0.55, q9);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, flip);
    ret = col;
}
""" % {"e": every}


# ================================================================= 20 Gabba Gaeilge
# Modes: the classic, the giant triskele stomping round on a red field between bands of hazard tape and a slogan slammed
# over it; a hazard-tape tunnel stomping round a twelfth of a turn on every kick, the triskele at the end of it; a wall
# of slogans, every row running the other way, a triskele-shaped window turning the wall to negative; and three
# triskeles in a row, one for the kick, one for the snare, one for the hats, under a slogan banner.
# kick: the triskeles stomp round a third of a turn, the tunnel twists. snare: the triskele flares, the middle one
# stomps. hats: the right one ticks round. capped flash: a new slogan, slammed in; every fourth one, the negative.
# drop: red and yellow swap for four flashes.
@preset("20 Gabba Gaeilge", finish="full", nmodes=4, every=10)
def p20():
    warp = H_SLOGANS + H_CELTIC + H_ROT + H_HASH + GABBA + """shader_body
{
""" + C0 + MODEW(4) + GINK + """    c += float2(bc_hash(float2(time, 1.0)) - 0.5, bc_hash(float2(time, 2.0)) - 0.5) * q1 * 0.010;
    float3 s0 = lerp(float3(0.10, 0.0, 0.0), gR * 0.50, step(0.5, frac(r * 9.0 - q11 * 1.5)));
    s0 = lerp(s0, lerp(gR, gY, 0.3 * q19), bc_tri(c, float2(0.0, 0.0), 0.60 + 0.05 * q3, tang));
    s0 = lerp(s0, lerp(gK, gY, bc_hazs(c, 7.0, q11 * 1.5 * sign(c.y))), step(0.205, abs(c.y)));
    float a1 = atan2(c.y, c.x) + 0.25 * sin(q11 * 0.7) + 0.5235988 * (q2 - q1);
    float z1 = 0.09 / max(r, 0.004) + q11 * 1.2;
    float rb = step(0.5, frac(z1 * 0.5));
    float hz = step(0.5, frac(a1 * 1.9098593 + z1 * 2.0));
    float3 s1 = lerp(lerp(gK, gY, hz), lerp(gR * 0.35, gR, hz), rb) * smoothstep(0.0, 0.22, r);
    s1 = lerp(s1, lerp(gR, gW, q21), bc_tri(c, float2(0.0, 0.0), 0.15 + 0.03 * q1, -tang * 0.5));
    float ry = c.y / 0.0625 + 4.5;
    float ri = floor(ry);
    float rdir = 1.0 - 2.0 * step(0.5, frac(ri * 0.5));
    float rx = c.x / 0.27 + rdir * (q11 * 0.9 + 0.35 * (q2 - q1)) + bc_hash(float2(ri, 3.0)) * 5.0;
    float ti = floor(rx);
    float wr = bc_slogans(float2(frac(rx) - 0.5, (frac(ry) - 0.5) * 1.1), floor(bc_hash(float2(ti, ri)) * NSLOG));
    float rk = ri - 3.0 * floor(ri / 3.0);
    float3 rbg = lerp(lerp(gK, gY, step(0.5, rk) * step(rk, 1.5)), gR, step(1.5, rk));
    float3 rfg = lerp(lerp(gR, gK, step(0.5, rk) * step(rk, 1.5)), gW, step(1.5, rk));
    float3 s2 = lerp(rbg, rfg, wr);
    s2 = lerp(s2, float3(1.0, 1.0, 1.0) - s2, bc_tri(c, float2(0.0, 0.0), 0.50 + 0.08 * q3, tang));
    float3 s3 = lerp(gK, gR * 0.30, smoothstep(0.5, 0.0, r));
    s3 = lerp(s3, lerp(gK, gY, bc_hazs(c, 8.0, -q11 * 2.0)), step(0.175, c.y));
    s3 = lerp(s3, gR, bc_tri(c, float2(-0.31, 0.0), 0.29 * (1.0 + 0.20 * q1), tang));
    s3 = lerp(s3, gY, bc_tri(c, float2(0.0, 0.0), 0.29 * (1.0 + 0.20 * q19), 2.0943951 * (q20 - q19)));
    s3 = lerp(s3, gW, bc_tri(c, float2(0.31, 0.0), 0.29 * (1.0 + 0.20 * q21), 0.5235988 * q28));
    s3 = lerp(s3, gK, step(c.y, -0.175));
    s3 = lerp(s3, gY, bc_sl(c, float2(0.0, -0.228), 0.40 * punch, wi));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + SLAM("m0 + m1") + """    ret = col;
}
"""
    return warp, gcomp(4)


# ================================================================= 122 Gabba Engine
# Gabba Gaeilge as a machine. Modes: three gears meshing, hazard-striped, the big one with the triskele for its hub, a
# slogan stamped on the steel plate above; a row of eight pistons, each slamming to its own part of the music (kick,
# bass, mids, snare, highs, hats, tops, the drop), a slogan running along the beam over them; and the press, a steel
# head that comes down on a plate on every kick, the slogan stamped into it glowing red-hot, sparks on the snare.
# kick: the gears turn a tooth, the press slams. snare: sparks, the gears jump. hats: the rivets glint.
# capped flash: a new slogan, every other one the negative. drop: red and yellow swap for four flashes.
@preset("122 Gabba Engine", finish="full", nmodes=3, every=10)
def p122():
    warp = H_CELTIC + H_GSYM + H_ROT + H_HASH + GABBA + """float bc_gear(float2 p, float gr, float teeth, float ga)
{
    float r = length(p);
    float a = atan2(p.y, p.x) + ga;
    float R = gr * (1.0 + 0.11 * smoothstep(-0.25, 0.25, cos(a * teeth)));
    return smoothstep(R + 0.002, R - 0.002, r) * smoothstep(gr * 0.16 - 0.002, gr * 0.16 + 0.002, r);
}
float4 bc_gearface(float2 p, float gr, float ga, float3 ink, float3 gY, float3 gK)
{
    float2 q = bc_rot(p, ga);
    float r = length(q);
    float an = atan2(q.y, q.x);
    float3 col = ink * (0.70 + 0.35 * smoothstep(gr, -gr, q.y));
    float hz = step(0.5, frac(an * 3.8197186));
    col = lerp(col, lerp(gK, gY, hz), step(gr * 0.74, r) * step(r, gr * 0.88));
    float spoke = step(abs(frac(an * 0.7957747) - 0.5), 0.17);
    float hole = (1.0 - spoke) * step(gr * 0.30, r) * step(r, gr * 0.66);
    float ln = smoothstep(0.005, 0.0, abs(r - gr * 0.74)) + smoothstep(0.005, 0.0, abs(r - gr * 0.88)) + smoothstep(0.005, 0.0, abs(r - gr * 0.30));
    col = lerp(col, gK, saturate(ln));
    return float4(col, 1.0 - hole);
}
shader_body
{
""" + C0 + MODEW(3) + GINK + """    float gang = 0.3926991 * (q2 - q1) + 0.15 * q19;
    float3 s0 = lerp(gK, gR * 0.22, smoothstep(0.45, 0.0, length(c - float2(0.0, 0.03))));
    s0 += gY * step(0.996, bc_hash(floor(c * 160.0) + float2(q20, 0.0))) * q19;
    float2 pc = c - float2(0.0, 0.055);
    float gC = bc_gear(pc, 0.185, 16.0, gang);
    float2 pl = c - float2(-0.305, 0.115);
    float gL = bc_gear(pl, 0.115, 10.0, -gang * 1.6 + 0.3141593);
    float2 pr = c - float2(0.305, 0.115);
    float gRt = bc_gear(pr, 0.115, 10.0, -gang * 1.6 + 0.3141593);
    float4 fL = bc_gearface(pl, 0.115, -gang * 1.6 + 0.3141593, gR, gY, gK);
    float4 fR = bc_gearface(pr, 0.115, -gang * 1.6 + 0.3141593, gR, gY, gK);
    float4 fC = bc_gearface(pc, 0.185, gang, lerp(gY, gW, 0.35), gR, gK);
    s0 = lerp(s0, fL.xyz, gL * fL.w);
    s0 = lerp(s0, fR.xyz, gRt * fR.w);
    s0 = lerp(s0, fC.xyz, gC * fC.w);
    s0 = lerp(s0, lerp(gR, gW, q21), bc_tri(c, float2(0.0, 0.055), 0.13 + 0.015 * q1, gang));
    float plate0 = step(abs(c.x), 0.47) * step(abs(c.y + 0.215), 0.055);
    s0 = lerp(s0, lerp(float3(0.30, 0.31, 0.34), float3(0.55, 0.56, 0.60), smoothstep(-0.27, -0.16, c.y)), plate0);
    s0 = lerp(s0, gK, plate0 * bc_sl(c, float2(0.003, -0.212), 0.80 * punch, wi));
    s0 = lerp(s0, gY, plate0 * bc_sl(c, float2(0.0, -0.215), 0.80 * punch, wi));
    s0 += gW * step(length(frac(float2(c.x * 21.0, (c.y + 0.215) * 21.0)) - float2(0.5, 0.5)), 0.12) * plate0 * step(0.42, abs(c.x)) * (0.3 + 0.7 * q21);
    float px = (c.x + 0.5) * 8.0;
    float pcol = floor(px);
    float pf = frac(px) - 0.5;
    float lv = q1;
    lv = lerp(lv, saturate((q3 - 0.7) * 1.5), step(0.5, pcol));
    lv = lerp(lv, saturate((q26 - 0.7) * 1.5), step(1.5, pcol));
    lv = lerp(lv, q19, step(2.5, pcol));
    lv = lerp(lv, saturate((q6 - 0.7) * 1.5), step(3.5, pcol));
    lv = lerp(lv, q21, step(4.5, pcol));
    lv = lerp(lv, saturate((q29 - 0.7) * 1.5), step(5.5, pcol));
    lv = lerp(lv, saturate(q23 + 0.5 * q9), step(6.5, pcol));
    lv = saturate(lv);
    float head = -0.06 + 0.22 * lv;
    float3 s1 = lerp(float3(0.07, 0.07, 0.08), float3(0.13, 0.12, 0.13), step(0.5, frac(c.x * 8.0 + 0.5))) + gR * 0.30 * smoothstep(-0.05, 0.28, c.y);
    float3 chrome = lerp(float3(0.30, 0.31, 0.35), float3(0.95, 0.95, 0.98), pow(saturate(1.0 - abs(pf + 0.12) * 2.2), 2.0));
    float house = step(abs(pf), 0.36) * step(-0.20, c.y) * step(c.y, -0.11);
    s1 = lerp(s1, lerp(chrome * 0.55, lerp(gK, gY, bc_hazs(c, 14.0, 0.0)), step(-0.135, c.y)), house);
    float rod = step(abs(pf), 0.13) * step(-0.11, c.y) * step(c.y, head - 0.05);
    s1 = lerp(s1, chrome, rod);
    float hd = step(abs(pf), 0.42) * step(head - 0.05, c.y) * step(c.y, head);
    s1 = lerp(s1, lerp(chrome * (0.85 + 0.3 * lv), lerp(gK, gY, bc_hazs(c, 16.0, 0.0)), step(head - 0.014, c.y)), hd);
    float anvil = step(abs(pf), 0.46) * step(0.17, c.y) * step(c.y, 0.215);
    float hit = smoothstep(0.75, 1.0, lv);
    s1 = lerp(s1, lerp(float3(0.20, 0.20, 0.22), lerp(gR, gW, hit * 0.5) * (0.6 + 0.8 * hit), saturate(hit + 0.1)), anvil);
    s1 += lerp(gY, gW, 0.5) * hit * smoothstep(0.06, 0.0, abs(c.y - 0.17)) * step(abs(pf), 0.5) * 0.6;
    s1 = lerp(s1, lerp(gK, gY, bc_hazs(c, 7.0, q11)), step(0.215, c.y));
    float beam = step(c.y, -0.20);
    s1 = lerp(s1, float3(0.22, 0.22, 0.25), beam);
    float bx = c.x / 0.48 + q11 * 0.35;
    float bw = bc_slogans(float2(frac(bx) - 0.5, (c.y + 0.24) / 0.12), floor(bc_hash(float2(floor(bx), q12)) * NSLOG));
    s1 = lerp(s1, gY, bw * beam);
    float slam = q1 * q1;
    float hy = lerp(-0.25, -0.035, slam);
    float3 s2 = lerp(gK, float3(0.12, 0.10, 0.10), smoothstep(0.4, 0.0, abs(c.x)));
    s2 = lerp(s2, lerp(gK, gY, bc_hazs(c, 10.0, 0.0)), step(0.40, abs(c.x)));
    float body = step(abs(c.x), 0.30) * step(c.y, hy);
    s2 = lerp(s2, lerp(float3(0.30, 0.31, 0.35), float3(0.62, 0.63, 0.68), smoothstep(-0.3, 0.3, c.x)), body);
    s2 = lerp(s2, lerp(gK, gY, bc_hazs(c, 12.0, 0.0)), body * step(hy - 0.035, c.y));
    float pl2 = step(abs(c.x), 0.40) * step(-0.035, c.y) * step(c.y, 0.11);
    float hot = saturate(q1 * 1.2 + q9 * 0.5);
    float3 steel = lerp(float3(0.28, 0.29, 0.32), float3(0.50, 0.51, 0.55), smoothstep(0.11, -0.035, c.y));
    float ws2 = bc_sl(c, float2(0.0, 0.040), 0.74, wi);
    float wsh2 = bc_sl(c, float2(-0.004, 0.036), 0.74, wi);
    steel = lerp(steel, steel * 0.45, wsh2);
    steel = lerp(steel, lerp(float3(0.70, 0.71, 0.76), lerp(gR, float3(1.0, 0.75, 0.35), hot * 0.6) * (0.8 + 1.2 * hot), saturate(hot + 0.25)), ws2);
    s2 = lerp(s2, steel, pl2);
    s2 = lerp(s2, float3(0.08, 0.08, 0.09), step(0.11, c.y) * step(abs(c.x), 0.46));
    float2 sp = c - float2(0.0, 0.0);
    float sa = atan2(sp.y, sp.x);
    float sr = length(sp);
    float sk = floor(sa * 5.0);
    float sparks = step(abs(frac(sa * 5.0) - 0.5), 0.06) * step(abs(sr - (1.0 - q19) * 0.45 - 0.05), 0.012) * step(0.4, bc_hash(float2(sk, q20)));
    s2 += float3(1.0, 0.80, 0.30) * sparks * q19 * 1.5;
    float3 col = s0 * m0 + s1 * m1 + s2 * m2;
    ret = col;
}
"""
    return warp, gcomp(2)


# ================================================================= 123 Gabba Cubes
# Gabba Gaeilge in three dimensions: cubes whose faces are its panels (the triskele on red, hazard tape, a slogan on
# black). Modes: one big cube tumbling over a field of red rays, an eighth of a turn on every snare; eight cubes in two rows,
# turning in a wave a quarter turn per kick, each with its own slogan; and inside the cube, the room turning slowly round you,
# a slogan on the far wall.
# kick: the cubes swell and the row turns. snare: the big cube snaps round. hats: the edges glint.
# capped flash: new slogans, every fourth one the negative. drop: red and yellow swap for four flashes.
GCUBE = """float3 bc_r3(float3 v, float yaw, float pitch)
{
    float2 a = bc_rot(float2(v.x, v.z), yaw);
    v = float3(a.x, v.y, a.y);
    float2 b = bc_rot(float2(v.y, v.z), pitch);
    return float3(v.x, b.x, b.y);
}
float3 bc_cubecol(float3 p, float3 nrm, float b, float3 L, float idx, float3 gR, float3 gY, float3 gW, float3 gK, float tang, float flipx)
{
    float3 an = abs(nrm);
    float2 fuv = (float2(p.z, p.y) * an.x + float2(p.x, p.z) * an.y + float2(p.x, p.y) * an.z) / b;
    float2 f = fuv * 0.5;
    float3 cx = lerp(gR, gW, bc_celtic(bc_rot(f, tang) / 0.92, 0.0));
    float3 cy = lerp(gK, gY, step(0.5, frac((fuv.x + fuv.y) * 2.5 + q11 * 0.5)));
    float3 cz = lerp(gK, gY, bc_slogans(float2(f.x * flipx, f.y) / float2(0.94, 0.235), idx));
    float3 col = cx * an.x + cy * an.y + cz * an.z;
    float e = max(abs(fuv.x), abs(fuv.y));
    col = lerp(col, gK, smoothstep(0.90, 0.95, e));
    col += gW * smoothstep(0.95, 0.99, e) * q21 * 0.8;
    return col * (0.42 + 0.72 * saturate(dot(nrm, L)));
}
"""
@preset("123 Gabba Cubes", finish="full", nmodes=3, every=10)
def p123():
    warp = H_CELTIC + H_GSYM + H_ROT + H_HASH + GABBA + GCUBE + """shader_body
{
""" + C0 + MODEW(3) + GINK + """    float3 Lw = normalize(float3(-0.5, -0.7, -0.6));
    float yaw0 = q11 * 0.35 + 0.7853982 * (q20 - q19);
    float pit0 = 0.50 + 0.25 * sin(q11 * 0.4);
    float b0 = 0.60 * (1.0 + 0.05 * q1);
    float3 rd0 = bc_r3(normalize(float3(c.x * 1.2, c.y * 1.2, 1.0)) + float3(0.00001, 0.00001, 0.00001), yaw0, pit0);
    float3 ro0 = bc_r3(float3(0.0, 0.0, -3.0), yaw0, pit0);
    float3 L0 = bc_r3(Lw, yaw0, pit0);
    float3 m0r = 1.0 / rd0;
    float3 n0 = m0r * ro0;
    float3 k0 = abs(m0r) * b0;
    float3 t10 = -n0 - k0;
    float3 t20 = -n0 + k0;
    float tn0 = max(max(t10.x, t10.y), t10.z);
    float tf0 = min(min(t20.x, t20.y), t20.z);
    float hit0 = step(tn0, tf0) * step(0.0, tn0);
    float3 nr0 = -sign(rd0) * step(t10.yzx, t10.xyz) * step(t10.zxy, t10.xyz);
    float rayv = atan2(c.y, c.x) * 1.9098593 + q11 * 0.3;
    float3 s0 = lerp(gK, gR * 0.55, step(0.5, frac(rayv)) * smoothstep(0.0, 0.3, r));
    s0 = lerp(s0, lerp(gK, gY, bc_hazs(c, 7.0, q11)), step(0.235, abs(c.y)));
    s0 = lerp(s0, gK, 0.6 * smoothstep(0.30, 0.0, length(c - float2(0.0, 0.17))) * (1.0 - hit0));
    s0 = lerp(s0, bc_cubecol(ro0 + rd0 * tn0, nr0, b0, L0, wi, gR, gY, gW, gK, tang, -sign(nr0.z)), hit0);
    float tx = floor(c.x * 4.0 + 2.0);
    float ty = step(0.0, c.y);
    float tid = tx + ty * 4.0;
    float2 lc = (c - float2((tx - 1.5) * 0.25, ty * 0.28 - 0.14)) * 2.4;
    float odd = step(0.5, frac((tx + ty) * 0.5));
    float yaw1 = 1.5707963 * (q2 - q1) * (1.0 - 2.0 * odd) + tid * 0.7 + q11 * 0.3;
    float pit1 = 0.55 + 0.35 * sin(q11 * 0.5 + tid);
    float b1 = 0.62 * (1.0 + 0.12 * q1 * odd + 0.12 * q19 * (1.0 - odd));
    float3 rd1 = bc_r3(normalize(float3(lc.x * 1.2, lc.y * 1.2, 1.0)) + float3(0.00001, 0.00001, 0.00001), yaw1, pit1);
    float3 ro1 = bc_r3(float3(0.0, 0.0, -3.0), yaw1, pit1);
    float3 L1 = bc_r3(Lw, yaw1, pit1);
    float3 m1r = 1.0 / rd1;
    float3 n1 = m1r * ro1;
    float3 k1 = abs(m1r) * b1;
    float3 t11 = -n1 - k1;
    float3 t21 = -n1 + k1;
    float tn1 = max(max(t11.x, t11.y), t11.z);
    float hit1 = step(tn1, min(min(t21.x, t21.y), t21.z)) * step(0.0, tn1);
    float3 nr1 = -sign(rd1) * step(t11.yzx, t11.xyz) * step(t11.zxy, t11.xyz);
    float i1 = wi + tid * 5.0;
    i1 = i1 - NSLOG * floor(i1 / NSLOG);
    float3 s1 = lerp(lerp(gK, gR * 0.25, odd), lerp(gR * 0.25, gK, odd), bc_hazs(c, 3.0, q11 * 0.2) * 0.6);
    s1 = lerp(s1, bc_cubecol(ro1 + rd1 * tn1, nr1, b1, L1, i1, gR, gY, gW, gK, tang, -sign(nr1.z)), hit1);
    float yaw2 = q11 * 0.22;
    float pit2 = 0.30 * sin(q11 * 0.27) + 0.15 * sin(q11 * 0.61);
    float3 rd2 = bc_r3(normalize(float3(c.x * 2.4, c.y * 2.4, 1.0)) + float3(0.00001, 0.00001, 0.00001), yaw2, pit2);
    float3 L2 = bc_r3(Lw, yaw2, pit2);
    float3 m2r = 1.0 / rd2;
    float3 k2 = abs(m2r) * (1.0 + 0.04 * q1);
    float3 t22 = k2;
    float tf2 = min(min(t22.x, t22.y), t22.z);
    float3 nr2 = sign(rd2) * step(t22.xyz, t22.yzx) * step(t22.xyz, t22.zxy);
    float3 s2 = bc_cubecol(rd2 * tf2, nr2, 1.0 + 0.04 * q1, -L2, wi, gR, gY, gW, gK, tang, sign(rd2.z));
    s2 *= 0.75 + 0.35 * smoothstep(3.0, 1.0, tf2);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2;
    ret = col;
}
"""
    return warp, gcomp(4)


# ================================================================= 124 Gabba Kaleidoscope
# Gabba Gaeilge put through a kaleidoscope: a panel of its parts (rings, hazard tape, the triskele, the triquetra, a
# slogan) folded six ways, stomping round a twelfth of a turn on every kick; folded three ways and twisted into a spiral
# that pours outward forever; and mirrored into a wallpaper of tiles. A plate in the middle keeps the slogan readable.
# kick: the folds stomp round, the rings close in. snare: the triskeles flare yellow. bass: the zoom breathes.
# capped flash: a new slogan, slammed in; every other one the negative. drop: red and yellow swap for four flashes.
@preset("124 Gabba Kaleidoscope", finish="full", nmodes=3, every=10)
def p124():
    warp = H_CELTIC + H_GSYM + H_ROT + H_HASH + GABBA + """float3 bc_gpanel(float2 p, float3 gR, float3 gY, float3 gW, float3 gK, float tang, float idx)
{
    float3 col = lerp(gK, gR * 0.60, step(0.5, frac(length(p) * 6.0 - q11 * 0.8)));
    float band = step(abs(p.y - 0.12 - 0.05 * sin(q11 * 0.7)), 0.06);
    col = lerp(col, lerp(gK, gY, step(0.5, frac((p.x + p.y) * 10.0 + q11 * 1.5))), band);
    col = lerp(col, lerp(gR, gY, q19), bc_celtic(bc_rot(p - float2(0.28, -0.10), tang) / (0.26 + 0.04 * q1), 0.0));
    col = lerp(col, gW, bc_celtic(bc_rot(p - float2(-0.05, 0.36), -tang) / 0.20, 1.0));
    col = lerp(col, gW, bc_slogans(bc_rot(p - float2(0.15, 0.30), 0.5) / float2(0.50, 0.125), idx) * 0.95);
    col += gY * smoothstep(0.012, 0.0, abs(length(p - float2(-0.20, -0.05)) - 0.10 - 0.08 * (1.0 - q1)));
    return col;
}
shader_body
{
""" + C0 + MODEW(3) + GINK + """    float a = atan2(c.y, c.x);
    float i2 = wi + 7.0;
    i2 = i2 - NSLOG * floor(i2 / NSLOG);
    float a0 = a + 0.5235988 * (q2 - q1) + q11 * 0.05;
    float af0 = a0 - 1.0471976 * floor(a0 / 1.0471976);
    af0 = abs(af0 - 0.5235988);
    float3 s0 = bc_gpanel(float2(cos(af0), sin(af0)) * r * (1.45 - 0.25 * saturate(q3 - 0.5)) + float2(0.04, 0.0), gR, gY, gW, gK, tang, i2);
    float lr = log(r + 0.02);
    float a1 = a + lr * 0.8 - q11 * 0.4 + 0.3 * (q2 - q1);
    float af1 = a1 - 2.0943951 * floor(a1 / 2.0943951);
    float3 s1 = bc_gpanel(float2(cos(af1), sin(af1)) * (0.15 + 0.55 * frac(lr * 0.7 - q11 * 0.15)), gR, gY, gW, gK, tang, i2);
    s1 *= smoothstep(0.0, 0.06, r);
    float2 g2 = c * 2.2 + float2(q11 * 0.15, 0.0);
    float2 fi = floor(g2);
    float2 ff = frac(g2) - float2(0.5, 0.5);
    ff = ff * (float2(1.0, 1.0) - 2.0 * step(0.5, frac(fi * 0.5)));
    float3 s2 = bc_gpanel(bc_rot(ff, 0.5235988 * floor(q2 * 0.25)) * 1.25, gR, gY, gW, gK, tang, i2);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2;
    float2 pc = c / punch;
    float plate = step(abs(pc.x), 0.31) * step(abs(pc.y), 0.072);
    col = lerp(col, lerp(gK, gY, bc_hazs(c, 14.0, q11)), plate * (1.0 - step(abs(pc.x), 0.297) * step(abs(pc.y), 0.059)));
    col = lerp(col, gK, plate * step(abs(pc.x), 0.297) * step(abs(pc.y), 0.059) * 0.92);
    col = lerp(col, lerp(gW, gY, step(0.5, frac(q10 * 0.5))), bc_sl(c, float2(0.0, 0.0), 0.56 * punch, wi));
    ret = col;
}
"""
    return warp, gcomp(2)


# ================================================================= 114 Rainbow Road
# Sun and rain at once, so a rainbow, and it listens: every band has its own part of the music, and flares white when
# that part hits (red the kick, orange the bass, yellow the mids, green the snare, blue the hats, indigo the highs,
# violet the very top). Modes: a double rainbow over the fields, rain on one side and sun on the other; looking straight
# down the rainbow, a tunnel of rings; the seven bands close up as seven strings, each shaking to its own part; END OF
# THE RAINBOW, where it comes down into a pot of gold; the bow as a level meter, seven arcs of lights filling with their
# parts of the music; and a rainbow mandala, seven petals of bands stomping round on the kick.
# kick: the low bands thicken, the coins jump, the mandala stomps. snare: the rain gusts. hats: gold and rain glint.
# drop: a third bow appears, rays burst from the sun and the colours run round the arc for a few flashes.
# Denon test (26 Nov): taken into the night: the bows glow like neon over dark fields under a moon, the tunnel and the
# mandala have black between their bands; the picture bends with the music and smears trails, and the drop tears
# the tape (tape_drop.py).
@preset("114 Rainbow Road", nmodes=6, every=10, init=["rb=0;"], frame=["rb=rb+(0.20+0.30*energy+0.6*flash)*dt; q31=rb;"])
def p114():
    warp = H_W12 + H_HASH + H_HSV + H_ROT + """float bc_lv(float b)
{
    return saturate(lerp(lerp(q6, q26, step(1.5, b)), q3, step(4.5, b)) - 0.45);
}
float bc_hit(float b)
{
    float h = saturate(q29 - 0.8);
    h = lerp(h, saturate(q6 - 0.8), step(0.5, b));
    h = lerp(h, q21, step(1.5, b));
    h = lerp(h, q19, step(2.5, b));
    h = lerp(h, saturate(q26 - 0.8), step(3.5, b));
    h = lerp(h, saturate(q3 - 0.8), step(4.5, b));
    h = lerp(h, q1, step(5.5, b));
    return saturate(h);
}
float3 bc_bow(float b, float sh)
{
    return bc_hsv(0.78 * (1.0 - (b + 0.5) / 7.0) + sh, 0.85, 1.0);
}
float4 bc_arc(float2 d, float r0, float w, float rev, float sh)
{
    float t = (length(d) - r0) / w;
    float b = floor(t * 7.0);
    float bb = lerp(b, 6.0 - b, rev);
    float3 bc = bc_bow(bb, sh) * (0.72 + 0.45 * bc_lv(bb));
    return float4(lerp(bc, float3(1.0, 1.0, 1.0), 0.55 * bc_hit(bb)), step(0.0, t) * step(t, 1.0));
}
shader_body
{
""" + C0 + MODEW(6) + DISTORT + """    float party = step(q30, 5.5);
    float sh = party * q11 * 0.6;
    float gust = 1.0 + 1.5 * q19;
    float rain = step(0.972, bc_hash(floor(float2(c.x * 120.0 + c.y * 45.0 * gust, c.y * 11.0 - q11 * 10.0))));
    float wet = smoothstep(0.15, -0.35, c.x + c.y * 0.3);
    float3 sky = lerp(lerp(float3(0.015, 0.02, 0.06), float3(0.08, 0.06, 0.12), saturate(c.x + 0.4)), float3(0.04, 0.045, 0.07), wet * 0.85);
    float2 sunp = c - float2(0.42, -0.24);
    float3 s0 = sky + float3(0.55, 0.65, 0.90) * (smoothstep(0.30, 0.0, length(sunp)) * 0.18 + smoothstep(0.052, 0.046, length(sunp)) * 0.7);
    s0 += float3(1.0, 0.92, 0.70) * step(0.5, frac(atan2(sunp.y, sunp.x) * 2.2 + q11 * 0.5)) * smoothstep(0.55, 0.05, length(sunp)) * party * 0.18;
    float2 bd = c - float2(0.0, 0.27);
    float4 a1 = bc_arc(bd, 0.335, 0.085, 0.0, sh);
    float4 a2 = bc_arc(bd, 0.475, 0.055, 1.0, sh);
    float4 a3 = bc_arc(bd, 0.235, 0.050, 1.0, sh);
    s0 = lerp(s0, a1.xyz, a1.w * 0.80);
    s0 = lerp(s0, a2.xyz, a2.w * 0.38);
    s0 = lerp(s0, a3.xyz, a3.w * 0.55 * party);
    s0 += float3(0.7, 0.8, 0.95) * rain * wet * (0.25 + 0.5 * q21);
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float hy = 0.11 + fi * 0.055 + 0.022 * sin(c.x * (5.0 + fi * 2.0) + fi * 2.0) + 0.008 * sin(c.x * (17.0 + fi * 5.0) + fi);
        float3 g = bc_hsv(0.27 + 0.03 * fi + 0.03 * step(0.5, frac(c.x * (7.0 + fi * 3.0) + fi * 0.3)), 0.75, 0.15 - 0.035 * fi) * (0.85 + 0.25 * (1.0 - wet));
        g = lerp(g, g * 0.6, smoothstep(0.004, 0.0, abs(frac((c.x + (c.y - hy) * 0.8) * (9.0 + fi * 3.0)) - 0.5) - 0.47));
        s0 = lerp(s0, g, step(hy, c.y));
        fi += 1.0;
    }
    float r = length(c);
    float a = atan2(c.y, c.x);
    float z = log(r + 0.01) * 1.1 - q31 + 0.045 * (bc_lv(6.0) * sin(a * 4.0 + q11 * 2.0) + bc_lv(3.0) * sin(a * 9.0 - q11 * 3.0) + bc_lv(0.0) * sin(a * 17.0 + q11 * 5.0));
    float ri = floor(z * 7.0);
    float rbn = ri - 7.0 * floor(ri / 7.0);
    float3 rc = bc_bow(rbn, sh);
    rc = rc / (0.45 + 0.75 * dot(rc, float3(0.25, 0.65, 0.10))) * 0.72;
    float3 s1 = rc * 0.6 * (0.10 + 0.90 * smoothstep(0.0, 0.18, frac(z * 7.0)) * smoothstep(1.0, 0.70, frac(z * 7.0)));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), 0.45 * bc_hit(rbn) * smoothstep(0.0, 0.2, frac(z * 7.0)) * smoothstep(0.6, 0.3, frac(z * 7.0)));
    s1 = lerp(s1, float3(1.0, 1.0, 0.95), smoothstep(0.05, 0.0, r));
    float3 s2 = lerp(float3(0.02, 0.02, 0.05), float3(0.22, 0.12, 0.05), smoothstep(-0.25, 0.25, c.x * 0.6 - c.y));
    float2 dq = bc_rot(c, -0.38);
    float fb = 0.0;
    for (int b = 0; b < 7; b++)
    {
        float amp = 0.004 + 0.030 * bc_lv(fb) + 0.012 * bc_hit(fb);
        float yy = (fb - 3.0) * 0.040 + amp * sin(dq.x * (14.0 + fb * 3.0) + q11 * (6.0 + fb) + fb * 1.3) * sin(saturate(dq.x + 0.6) * 2.6);
        float rib = smoothstep(0.016, 0.012, abs(dq.y - yy));
        s2 = lerp(s2, float3(0.0, 0.0, 0.0), 0.18 * smoothstep(0.016, 0.012, abs(dq.y - yy - 0.008)));
        s2 = lerp(s2, lerp(bc_bow(fb, sh), float3(1.0, 1.0, 1.0), 0.5 * bc_hit(fb)) * (0.85 + 0.15 * smoothstep(0.012, 0.0, abs(dq.y - yy))), rib);
        fb += 1.0;
    }
    s2 += float3(0.9, 0.95, 1.0) * rain * (0.20 + 0.6 * q21) + bc_hsv(c.x * 3.0 + c.y * 5.0, 0.6, 1.0) * step(0.9935, bc_hash(floor(c * 130.0) + float2(q28, 5.0))) * q21;
    float3 s3 = lerp(float3(0.015, 0.02, 0.07), float3(0.18, 0.08, 0.10), saturate(c.y * 2.6 + 0.55));
    float4 a4 = bc_arc(c - float2(-0.30, 0.16), 0.415, 0.090, 0.0, sh);
    s3 = lerp(s3, a4.xyz, a4.w * 0.85);
    float gy = 0.150 + 0.02 * sin(c.x * 6.0);
    s3 = lerp(s3, bc_hsv(0.29, 0.75, 0.13) * (0.85 + 0.15 * step(0.5, frac(c.x * 9.0 + c.y * 30.0))), step(gy, c.y));
    float2 pp = c - float2(0.155, 0.150);
    s3 += float3(1.0, 0.85, 0.35) * smoothstep(0.22, 0.0, length(pp - float2(0.0, -0.04))) * 0.35;
    float jump = 0.012 * q1;
    float heap = step(length(float2(pp.x, (pp.y + 0.030 + jump) * 1.5)), 0.070) * step(pp.y, -0.020);
    float2 cg = float2(pp.x * 46.0, (pp.y + jump) * 70.0 + 0.5 * floor(pp.x * 46.0));
    float coin = smoothstep(0.50, 0.38, length(frac(cg) - float2(0.5, 0.5)));
    float3 gold = lerp(float3(0.75, 0.50, 0.08), float3(1.0, 0.86, 0.30), coin) + float3(1.0, 1.0, 0.9) * step(0.80, bc_hash(floor(cg) + float2(q28, 0.0))) * q21 * coin;
    s3 = lerp(s3, gold, heap);
    float pot = step(length(float2(pp.x, (pp.y - 0.045) * 1.25)), 0.085) * step(-0.020, pp.y) + step(abs(pp.x), 0.092) * step(abs(pp.y + 0.016), 0.010);
    pot += step(abs(abs(pp.x) - 0.045), 0.010) * step(0.09, pp.y) * step(pp.y, 0.125);
    s3 = lerp(s3, float3(0.05, 0.05, 0.07) + float3(0.25, 0.25, 0.30) * smoothstep(0.03, 0.0, length(pp - float2(-0.035, 0.03))), saturate(pot));
    float ttl = bc_words12((c - float2(-0.16, 0.212)) / float2(0.42, 0.105), 14.0);
    s3 = lerp(s3, float3(0.10, 0.05, 0.0), smoothstep(0.0, 0.5, bc_words12((c - float2(-0.157, 0.216)) / float2(0.42, 0.105), 14.0)));
    s3 = lerp(s3, float3(1.0, 0.86, 0.30), ttl);
    float2 md = c - float2(0.0, 0.30);
    float mr = length(md);
    float ma = atan2(-md.y, md.x);
    float mt = (mr - 0.13) / 0.36;
    float mb = floor(mt * 7.0);
    float mbb = 6.0 - mb;
    float mlv = saturate(0.15 + 1.1 * bc_lv(mbb) + 0.5 * bc_hit(mbb));
    float seg = floor(ma / 3.14159 * 24.0);
    float segf = frac(ma / 3.14159 * 24.0);
    float lit = step(seg / 24.0, mlv) * step(0.0, ma) * step(ma, 3.14159);
    float led = step(0.12, segf) * step(segf, 0.88) * step(0.12, frac(mt * 7.0)) * step(frac(mt * 7.0), 0.88) * step(0.0, mt) * step(mt, 1.0) * step(0.0, ma);
    float3 s4 = lerp(float3(0.02, 0.02, 0.06), float3(0.06, 0.05, 0.14), saturate(-c.y * 2.0 + 0.4));
    s4 += float3(0.8, 0.85, 1.0) * step(0.9975, bc_hash(floor(c * 200.0))) * (0.4 + 0.6 * q21);
    float3 mcol = bc_bow(mbb, sh);
    s4 = lerp(s4, mcol * 0.16, led);
    s4 = lerp(s4, lerp(mcol, float3(1.0, 1.0, 1.0), 0.35 * bc_hit(mbb)), led * lit);
    float pk = step(abs(seg / 24.0 - floor(mlv * 24.0) / 24.0), 0.001) * led;
    s4 = lerp(s4, float3(1.0, 1.0, 1.0), pk * 0.8);
    s4 += float3(1.0, 0.95, 0.80) * smoothstep(0.13, 0.0, mr) * (0.6 + 0.4 * q1);
    float ka = a + 0.4487990 * (q2 - q1) + q11 * 0.05;
    float kf = ka - 0.8975979 * floor(ka / 0.8975979);
    kf = abs(kf - 0.4487990);
    float kz = r * (1.0 + 0.6 * sin(kf * 3.0)) * 7.0 / 0.42 - q31 * 3.0;
    float kb = floor(kz);
    float kbn = kb - 7.0 * floor(kb / 7.0);
    float3 s5 = lerp(bc_bow(kbn, sh), float3(1.0, 1.0, 1.0), 0.18 * bc_hit(kbn)) * (0.10 + 0.45 * smoothstep(0.0, 0.25, frac(kz)) * smoothstep(1.0, 0.6, frac(kz)));
    s5 = lerp(s5, s5 * 0.25, smoothstep(0.44, 0.48, abs(frac(kz) - 0.5)));
    s5 = lerp(s5, float3(1.0, 0.97, 0.85), smoothstep(0.07 + 0.008 * q1, 0.05, r));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3 + s4 * m4 + s5 * m5;
    ret = col;
}
"""
    return roughen(warp, 0.6), rough_comp(0.55, 0.5, 0.03)


# ================================================================= 26 Neo-Rave Ceili (Bangface-inspired)
# Acid smileys, inflatables and the placards (SLOGANS.txt's PLACARDS: CUP OF SCALD, AMEN, LADS, ANY CRAIC?...).
# bc_sdf_rave: 0-7 the rave objects (smiley, melting smiley, inflatable banana, ring, glowsticks, whistle, air horn,
# keyboard), 8-15 the placards. bc_ceili.png, cut from photographs (public domain / CC0, see ARTWORK SOURCES): 0 a
# traffic cone, 1 a whistle (both as tones, 0 background), 2 two glow sticks on black and 3 a heap of balloons (both in
# their own colours).
# Modes: the checker tunnel, a grid of rave objects and the big shape melting from object to placard and back; the
# crowd, three rows of placards waving at different heights under the lasers; the ceili, two rings of acid smileys
# dancing round each other, swapping direction on the snare, a placard turning in the middle; and the props, rows of
# real traffic cones and whistles bouncing on a checker floor under glow sticks.
# kick: the placards jump, the cones bounce, the picture punches. snare: the rings swap. hats: the lasers flicker.
# drop: a heap of real balloons falls through the picture.
H_CEILI = """sampler sampler_fw_bc_ceili;
float3 bc_ceili(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / 2.0 + 0.001);
    float col = idx - row * 2.0;
    return tex2D(sampler_fw_bc_ceili, float2((col + q.x) / 2.0, (row + q.y) / 2.0)).xyz * inb;
}
float4 bc_plac(float2 p, float idx, float3 board, float3 ink)
{
    float d = bc_rave(p, idx);
    float fill = smoothstep(0.48, 0.52, d);
    float2 q = p + float2(0.5, 0.5);
    float inboard = step(0.06, q.x) * step(q.x, 0.94) * step(0.12, q.y) * step(q.y, 0.66);
    float stick = step(0.47, q.x) * step(q.x, 0.53) * step(0.60, q.y) * step(q.y, 0.96);
    float3 col = lerp(ink, board, fill * inboard);
    col = lerp(col, float3(0.55, 0.36, 0.18), stick * (1.0 - inboard));
    return float4(col, saturate(fill + inboard));
}
float3 bc_neon(float k)
{
    k = k - 5.0 * floor(k / 5.0);
    float3 a = lerp(float3(1.0, 0.95, 0.0), float3(1.0, 0.20, 0.70), step(0.5, k));
    a = lerp(a, float3(0.10, 1.0, 0.90), step(1.5, k));
    a = lerp(a, float3(0.45, 1.0, 0.15), step(2.5, k));
    return lerp(a, float3(1.0, 0.55, 0.05), step(3.5, k));
}
"""


@preset("26 Neo-Rave Ceili", finish="full", nmodes=4, every=12)
def p26():
    warp = H_HASH + H_ROT + sdf_fn("rave") + H_CEILI + """shader_body
{
""" + C0 + MODEW(4) + """    float r = length(c);
    float a = atan2(c.y, c.x);
    float pc = q10 - 3.0 * floor(q10 / 3.0);
    float3 cA = float3(1.0, 0.95, 0.0) * step(pc, 0.5) + float3(1.0, 0.2, 0.7) * step(0.5, pc) * step(pc, 1.5) + float3(0.1, 1.0, 0.9) * step(1.5, pc);
    float2 w = float2(a * 0.9549297 + q11 * 0.1, log(r + 0.02) * 2.5 - q4 * 0.6);
    float chk = abs(step(0.5, frac(w.x)) - step(0.5, frac(w.y)));
    float3 s0 = lerp(float3(0.06, 0.0, 0.12), cA, chk) * 0.78;
    float2 g = c * float2(4.0, 4.0) + float2(0.0, q11 * 0.08);
    float2 gid = floor(g);
    float2 gl = g - gid - float2(0.5, 0.5);
    float gh = bc_hash(gid + float2(q12 * 11.0, 0.0));
    float fidx = floor(gh * 3.999);
    float fd = bc_rave((gl + float2(0.0, 0.06 * sin(q11 * 2.0 + gh * 6.0))) / 0.8, fidx + step(2.5, fidx)) * step(0.55, bc_hash(gid + float2(5.0, 9.0)));
    s0 = lerp(s0, float3(0.02, 0.0, 0.05), smoothstep(0.45, 0.5, fd));
    s0 += float3(1.0, 0.9, 0.2) * smoothstep(0.035, 0.0, abs(fd - 0.5)) * 0.8;
    float sz = 0.44 * (1.0 + 0.10 * q1);
    float2 sp = c / sz;
""" + morph("bc_rave", "2.0", "0.0", 16) + """    s0 = lerp(s0, float3(0.0, 0.0, 0.0), mglow * 0.85);
    s0 += float3(1.0, 0.15, 0.65) * mring2 + float3(0.1, 1.0, 0.85) * mring3;
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), mfill);
    s0 = lerp(s0, float3(1.0, 0.95, 0.2), mline);
    float3 s1 = lerp(float3(0.08, 0.0, 0.20), float3(0.36, 0.04, 0.46), smoothstep(-0.28, 0.25, c.y));
    float2 lo = c - float2(0.0, -0.32);
    float la = atan2(lo.x, lo.y);
    float fan = smoothstep(0.022 + 0.012 * q21, 0.0, abs(frac(la * 4.0 + 0.9 * sin(q11 * 0.8)) - 0.5) - 0.0);
    s1 += lerp(float3(0.1, 1.0, 0.4), float3(1.0, 0.2, 0.8), step(0.5, frac(q10 * 0.5))) * fan * smoothstep(0.75, 0.05, length(lo)) * (0.35 + 0.65 * q21);
    float rk = 0.0;
    for (int k = 0; k < 3; k++)
    {
        float psz = 0.13 + 0.05 * rk;
        float py0 = 0.02 + 0.085 * rk;
        float sp1 = psz * 1.02;
        float gx = (c.x + 0.5) / sp1 + rk * 0.37;
        float gi = floor(gx);
        float alt = step(0.5, frac((gi + rk) * 0.5));
        float bob = 0.018 * sin(q11 * 4.0 + gi * 1.7 + rk) + 0.035 * lerp(q1, q19, alt);
        float4 pl = bc_plac(float2((frac(gx) - 0.5) * sp1, c.y - py0 + bob) / psz + float2(0.0, 0.0), 8.0 + floor(bc_hash(float2(gi, rk + q12)) * 7.999), bc_neon(gi * 3.0 + rk + q10), float3(0.04, 0.0, 0.08));
        s1 = lerp(s1, pl.xyz * (0.50 + 0.25 * rk), pl.w);
        rk += 1.0;
    }
    float swp = 1.0 - 2.0 * step(0.5, frac(q20 * 0.5));
    float chk2 = abs(step(0.5, frac(a * 1.2732395 + q11 * 0.1)) - step(0.5, frac(r * 7.0 - q4 * 0.5)));
    float3 s2 = lerp(float3(0.05, 0.0, 0.10), cA * 0.55, chk2);
    float aa1 = a + q11 * 0.45 * swp;
    float k1 = floor(aa1 / 0.6283185 + 0.5);
    float ac1 = aa1 - k1 * 0.6283185;
    float2 l1 = float2(r * sin(ac1), r * cos(ac1));
    float2 p1 = float2(l1.x, -(l1.y - 0.215 - 0.012 * q1)) / 0.095;
    float d1 = bc_rave(bc_rot(p1, 0.3 * sin(q11 * 3.0 + k1)), step(0.5, frac(k1 * 0.5)));
    float disc1 = step(length(p1), 0.44);
    s2 = lerp(s2, float3(0.02, 0.0, 0.04), disc1);
    s2 = lerp(s2, bc_neon(k1 + q10 * 0.0), smoothstep(0.47, 0.53, d1));
    float aa2 = a - q11 * 0.70 * swp;
    float k2 = floor(aa2 / 1.0471976 + 0.5);
    float ac2 = aa2 - k2 * 1.0471976;
    float2 l2 = float2(r * sin(ac2), r * cos(ac2));
    float2 p2 = float2(l2.x, -(l2.y - 0.125)) / 0.075;
    float d2 = bc_rave(p2, 0.0);
    s2 = lerp(s2, float3(0.02, 0.0, 0.04), step(length(p2), 0.44));
    s2 = lerp(s2, float3(1.0, 0.95, 0.0), smoothstep(0.47, 0.53, d2));
    float4 pc2 = bc_plac(bc_rot(c, 0.25 * sin(q11 * 0.9)) / (0.16 * (1.0 + 0.12 * q1)) + float2(0.0, 0.12), 8.0 + floor(q10 * 0.5) - 8.0 * floor(floor(q10 * 0.5) / 8.0), bc_neon(q10 + 2.0), float3(0.04, 0.0, 0.08));
    s2 = lerp(s2, pc2.xyz, pc2.w);
    float fy = c.y + 0.02;
    float dep = 0.06 / max(fy, 0.003);
    float fxx = c.x * dep;
    float fchk = abs(step(0.5, frac(fxx * 2.0)) - step(0.5, frac(dep * 1.5 - q4 * 0.4)));
    float3 s3 = lerp(float3(0.05, 0.0, 0.14), float3(0.20, 0.02, 0.30), smoothstep(-0.28, 0.0, c.y));
    float3 gls = bc_ceili(bc_rot(float2(frac(c.x * 1.6 + q11 * 0.04) - 0.5, c.y * 1.6 + 0.20), 0.2 * sin(q11 * 0.5)), 2.0);
    s3 += gls * (0.55 + 0.6 * q21) * step(c.y, 0.0);
    s3 = lerp(s3, lerp(float3(0.03, 0.0, 0.06), lerp(float3(1.0, 0.2, 0.7), float3(1.0, 0.95, 0.0), step(0.5, frac(q10 * 0.5))), fchk) * saturate(fy * 6.0), step(0.0, fy));
    float wx = (c.x + 0.5) * 5.0;
    float wi2 = floor(wx);
    float walt = step(0.5, frac(wi2 * 0.5));
    float2 wq = float2((frac(wx) - 0.5) / 5.0, c.y + 0.20);
    wq = bc_rot(wq, 0.35 * sin(q11 * 2.5 + wi2 * 1.3) + 0.5 * q19 * (1.0 - 2.0 * walt));
    float3 wv = bc_ceili((wq - float2(0.0, 0.075)) / 0.15, 1.0);
    float wa = saturate(wv.x * 4.0);
    s3 = lerp(s3, lerp(float3(0.30, 0.30, 0.34), float3(1.0, 1.0, 1.0), saturate((wv.x / max(wa, 0.02) - 0.25) / 0.75)) * lerp(float3(1.0, 1.0, 1.0), bc_neon(wi2), 0.35), wa);
    float cx = (c.x + 0.5) * 4.0;
    float ci = floor(cx);
    float calt = step(0.5, frac(ci * 0.5));
    float cb = 0.045 * lerp(q1, q19, calt) + 0.01 * sin(q11 * 3.0 + ci);
    float3 cv = bc_ceili(float2((frac(cx) - 0.5) / 4.0, c.y - 0.155 + cb) / 0.20, 0.0);
    float ca = saturate(cv.x * 4.0);
    float ct = saturate((cv.x / max(ca, 0.02) - 0.25) / 0.75);
    s3 = lerp(s3, bc_neon(ci + 4.0) * lerp(0.35, 1.15, ct), ca);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float fall = -0.9 + 1.8 * (1.0 - q23);
    float3 bal = bc_ceili(float2(frac(c.x * 1.5 + 0.5 * floor(c.y * 1.5)) - 0.5, frac((c.y - fall) * 1.5) - 0.5), 3.0);
    float band = smoothstep(0.30, 0.22, abs(c.y - fall)) * step(0.5, q24) * step(q30, 6.5);
    col = lerp(col, bal, band);
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.5, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

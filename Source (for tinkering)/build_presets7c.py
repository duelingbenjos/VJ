"""Bog Couture Vol. 8 'Thirty More', part C: parish, place and nature (presets 105-114).

Same pattern as Vol. 7 (build_presets6.py, which this builds on): every preset is several scenes; modes() moves
to another scene every dozen or so capped flashes and on every drop; MODEW(n) gives each scene's weight in the
shader (q14 scene, q15 previous scene, q16 eased mix). q13, q17, q18, q31 and q32 are free for counters.
Run with part of a preset's name to build just that one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k
pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases

V7.PRESETS.clear()                    # this file builds only its own presets


# ---------------------------------------------------------------- roughed up (after the Denon test, 26 Nov)
# Benji: the dark, distorted presets went best on the night; the clean, bright, illustrated ones didn't. These helpers
# take a clean preset into the dark: DISTORT bends the picture with the music (a ripple on the kick, slices thrown
# sideways on the snare, a breathing lens with the energy), roughen() leaves trails (each frame keeps a dimmed,
# slightly zoomed copy of the last), and rough_comp() plays it all off a worn tape: grain, scanlines, the shared
# drop from tape_drop.py (Rewind's tear) and a night grade.
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE

DISTORT = """    float dsl = bc_hash(float2(floor(c.y * 18.0), q20));
    c.x += 0.008 * q1 * sin(c.y * 31.0 + q11 * 7.0) + 0.05 * q19 * step(0.88, dsl) * (dsl - 0.94);
    c *= 1.0 + 0.012 * sin(length(c) * 22.0 - q11 * 4.0) * saturate(q22);
"""


def roughen(warp, trail=0.55):
    """Swap the warp's final 'ret = X;' for X with trails of the previous frame behind it."""
    i = warp.rindex("    ret = ")
    j = warp.index(";\n", i)
    expr = warp[i + 10:j]
    return warp[:i] + ("    float3 pic = %s;\n" % expr +
                       "    float2 tq = bc_rot(c * (0.975 - 0.015 * q1), 0.006 * sin(q11 * 0.7));\n"
                       "    float3 prv = tex2D(sampler_main, tq / aspect.xy + float2(0.5, 0.5)).xyz;\n"
                       "    ret = max(pic, prv * min(%.2f * (0.85 + 0.15 * q22), 0.8));" % trail) + warp[j + 1:]


def rough_comp(glow=0.4, vig=0.5, punch=0.03, grade=NIGHT_GRADE):
    return H_TAPE + """shader_body
{
""" + TAPE_UV + """    float2 su = (tuv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);
    float2 cdir = su - float2(0.5, 0.5);
    float ab = 0.004 + 0.02 * q1 + 0.012 * tdr;
    float3 col;
    col.x = tex2D(sampler_main, su - cdir * ab + float2(0.0013, 0.0007)).x;
    col.y = tex2D(sampler_main, su).y;
    col.z = tex2D(sampler_main, su + cdir * ab - float2(0.0011, 0.0009)).z;
    col += GetBlur2(su) * %.2f * 0.6;
""" % (punch, glow) + TAPE_POST + """    float tgrn = bc_thash(uv * 731.0 + float2(frac(q11 * 7.0) * 91.0, frac(q11 * 3.0) * 57.0));
    col += (tgrn - 0.5) * 0.07;
    col *= 0.88 + 0.12 * sin(uv.y * 1700.0);
""" + grade + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(c, c);
    ret = col;
}
""" % vig


# ================================================================= 105 Lighthouse
# A real striped lighthouse (cut from a photograph) on its rock at night, two beams turning through the rain.
# Modes: the light from the shore, sea below; inside the lamp room, the rings of the great lens turning; the
# light seen from a small boat, swell in the way; and the shipping forecast on a radar scope, MALIN HEAD: GALE 8.
# kick: the lamp swells. snare: a wave breaks on the rock (a blip on the scope). hats: rain glints in the beam.
# drop: the lamp turns every colour for a few flashes and the beams race round.
@preset("105 Lighthouse", nmodes=4, every=12, init=["bm=0;"], frame=["bm=bm+(0.55+0.7*energy+1.0*flash+4.0*drop)*dt; q31=bm;"])
def p105():
    warp = H_TRACE2 + H_W12 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float bc_beam(float2 d, float cs, float wide)
{
    float along = d.x * sign(cs);
    float len = abs(cs) * 0.95 + 0.03;
    float w = 0.006 + wide * along;
    return step(0.0, along) * smoothstep(len, len * 0.45, along) * smoothstep(w, w * 0.25, abs(d.y + 0.05 * along));
}
shader_body
{
""" + C0 + MODEW(4) + """    float party = step(q30, 5.5);
    float3 lampc = lerp(float3(1.0, 0.93, 0.70), bc_hsv(q11 * 0.5, 0.75, 1.0), party);
    float cs = cos(q31);
    float facing = pow(saturate(sin(q31)), 8.0);
    float stars = step(0.9985, bc_hash(floor(c * 240.0))) * (0.5 + 0.8 * q21);
    float rain = step(0.965, bc_hash(floor(float2(c.x * 110.0 + c.y * 40.0, c.y * 12.0 - q11 * 10.0))));
    float3 sky = lerp(float3(0.01, 0.02, 0.07), float3(0.05, 0.07, 0.17), saturate(c.y * 2.0 + 0.5));
    float2 lpos = float2(-0.17, -0.150);
    float lv = bc_trace2((c - float2(-0.17, 0.005)) / 0.44, 2.0);
    float lt = saturate((lv - 0.25) / 0.75);
    float3 lhc = lerp(float3(0.60, 0.07, 0.05), float3(0.92, 0.90, 0.84), step(0.55, lt)) * (0.30 + 0.70 * lt);
    float bm0 = bc_beam(c - lpos, cs, 0.11) + bc_beam(c - lpos, -cs, 0.11);
    float hz = 0.185;
    float3 s0 = sky + float3(1.0, 1.0, 1.0) * stars * step(c.y, hz);
    s0 += lampc * bm0 * (0.26 + 0.9 * rain * (0.5 + q21)) + float3(0.5, 0.6, 0.8) * rain * 0.07;
    float dp = max(c.y - hz, 0.0);
    float rip = smoothstep(0.6, 1.0, sin(dp * 420.0 / (1.0 + dp * 26.0) + 2.0 * sin(c.x * 13.0 + q11) - q11 * 2.5));
    float3 sea = float3(0.01, 0.03, 0.08) + lampc * rip * (0.05 + 0.5 * smoothstep(0.30, 0.0, abs(c.x - lpos.x - cs * 0.3)) * abs(cs));
    s0 = lerp(s0, sea, step(hz, c.y));
    float rock = step(0.150 + 3.2 * (c.x + 0.17) * (c.x + 0.17) + 0.02 * tex2D(sampler_noise_hq, c * 3.0).x, c.y);
    s0 = lerp(s0, float3(0.02, 0.02, 0.03), rock);
    s0 = lerp(s0, lhc, step(0.12, lv));
    s0 += lampc * smoothstep(0.05 + 0.03 * q1, 0.0, length(c - lpos)) * (0.6 + 1.5 * facing);
    float2 sp0 = (c - float2(-0.17 + 0.16 * (q27 - 0.5), 0.185)) / float2(1.0, 1.7);
    s0 += float3(0.9, 0.95, 1.0) * step(0.55, bc_hash(floor(c * 120.0) + float2(q20, 0.0))) * smoothstep(0.02 + 0.09 * (1.0 - q19), 0.0, length(sp0)) * q19;
    float r = length(c);
    float a = atan2(c.y, c.x);
    float lobe = pow(saturate(cos(a - q31)), 6.0) + pow(saturate(-cos(a - q31)), 6.0);
    float prism = frac(r * 26.0);
    float3 s1 = float3(0.02, 0.025, 0.05);
    float2 dg = float2(c.x + c.y, c.x - c.y) * 7.0;
    float pane = step(0.06, abs(frac(dg.x) - 0.5)) * step(0.06, abs(frac(dg.y) - 0.5));
    s1 = lerp(float3(0.30, 0.20, 0.07), s1 + float3(0.4, 0.5, 0.7) * rain * 0.15 + lampc * 0.10 * lobe, pane);
    float3 glass = lampc * (0.10 + 0.25 * prism + (0.35 + 0.65 * prism) * lobe * 1.1) + bc_hsv(prism * 0.9 + r * 2.0, 0.6, 1.0) * 0.12 * lobe;
    glass *= 0.75 + 0.25 * step(0.08, prism);
    s1 = lerp(s1, glass, step(r, 0.262));
    float strut = step(abs(frac(a * 1.27324 + 0.5) - 0.5) * r, 0.006) * step(0.055, r);
    s1 = lerp(s1, float3(0.45, 0.30, 0.10), saturate(strut + step(abs(r - 0.268), 0.008)) * step(r, 0.28));
    s1 += lampc * smoothstep(0.06 + 0.02 * q1, 0.0, r) * 1.2;
    float2 lp2 = float2(0.20, 0.035);
    float lv2 = bc_trace2((c - float2(0.20, 0.085)) / 0.15, 2.0);
    float hz2 = 0.135;
    float bm2 = bc_beam((c - lp2) / 1.5, cs, 0.20) + bc_beam((c - lp2) / 1.5, -cs, 0.20);
    float3 s2 = sky + float3(1.0, 1.0, 1.0) * stars * step(c.y, hz2) + lampc * bm2 * (0.22 + 0.6 * rain);
    s2 = lerp(s2, lerp(float3(0.60, 0.07, 0.05), float3(0.9, 0.9, 0.85), step(0.55, saturate((lv2 - 0.25) / 0.75))) * 0.6, step(0.12, lv2));
    s2 += lampc * smoothstep(0.03 + 0.02 * q1, 0.0, length(c - lp2)) * (0.6 + 2.0 * facing);
    float fi = 0.0;
    for (int i = 0; i < 5; i++)
    {
        float amp = (0.006 + 0.012 * fi) * (0.6 + 0.4 * q3);
        float wy = hz2 + fi * fi * 0.011 + amp * sin(c.x * (30.0 - fi * 4.5) + q11 * (1.2 + fi * 0.3) + fi * 1.9) + amp * 0.5 * sin(c.x * (71.0 - fi * 9.0) - q11 * 2.0);
        float inw = step(wy, c.y);
        float crest = smoothstep(0.010 + 0.002 * fi, 0.0, c.y - wy) * inw;
        float3 wc = lerp(float3(0.02, 0.06, 0.12), float3(0.005, 0.02, 0.05), fi / 4.0) + lampc * crest * (0.10 + 0.55 * abs(cs) * smoothstep(0.5, 0.0, abs(c.x - lp2.x - cs * 0.25)) + 0.5 * facing);
        s2 = lerp(s2, wc, inw);
        fi += 1.0;
    }
    float2 rc = c - float2(-0.19, 0.0);
    float rr = length(rc);
    float ra = atan2(rc.y, rc.x);
    float swp = frac((ra - q31) * 0.1591549);
    float3 ph = lerp(float3(0.15, 1.0, 0.40), bc_hsv(q11 * 0.5, 0.7, 1.0), party);
    float grid = smoothstep(0.0035, 0.001, abs(frac(rr * 12.0 + 0.5) - 0.5) / 12.0) + step(abs(rc.x), 0.0012) + step(abs(rc.y), 0.0012);
    float2 pcell = float2(floor(ra * 3.5), floor(rr * 18.0));
    float2 pf = float2(frac(ra * 3.5) - 0.5, frac(rr * 18.0) - 0.5);
    float blip = step(0.84, bc_hash(pcell + float2(q24, 7.0))) * smoothstep(0.32, 0.10, length(pf));
    float2 hit = float2(cos(q27 * 6.2832), sin(q27 * 6.2832)) * (0.06 + 0.14 * frac(q27 * 7.0));
    float3 s3 = float3(0.0, 0.03, 0.02) + ph * 0.035 * step(0.5, frac(c.y * 135.0));
    float3 sc3 = ph * (0.12 * grid + 0.40 * pow(swp, 6.0) + blip * pow(swp, 2.5) * 1.2 + 0.03 + smoothstep(0.025, 0.0, length(rc - hit)) * q19 * 1.5);
    s3 = lerp(s3, sc3, step(rr, 0.245));
    s3 += ph * smoothstep(0.005, 0.002, abs(rr - 0.247));
    float t1 = bc_words12((c - float2(0.24, -0.14)) / float2(0.46, 0.115), 15.0);
    float gale = bc_glyphs((c - float2(0.24, 0.06)) / (0.27 * (1.0 + 0.06 * q1)), 8.0);
    s3 += ph * (t1 + gale * (0.55 + 0.45 * step(0.5, frac(q11 * 2.0))));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.6, 0.4, 0.03)


# ================================================================= 106 Wild Atlantic
# Big rollers coming in. Modes: side-on in daylight, six ranks of swell with foam on the crests, spray and a
# rainbow in it; inside the tube, water wheeling round the light at the end; the wash from above, foam lace
# sliding up the sand and back; and sunset, the sun glowing with slow rays, its path burning on the water and
# the swell lines catching it (the tourist sign went in the 26 Nov evening review: "glow it up a bit" instead).
# kick: the swell lurches on. snare: spray flies higher. hats: sparkle in the spray and on the water.
# drop: one enormous set rolls through and the sea changes colour.
# Denon test (26 Nov): taken into the night: a black sea under a moon, the foam glowing blue-green like the
# plankton does on a warm night, a moonbow in the spray, wet black sand, the sunset sunk to embers; the picture
# bends with the music and leaves trails, and the drop tears the tape (tape_drop.py).
@preset("106 Wild Atlantic", nmodes=4, every=12, init=["wv=0;"], frame=["wv=wv+(0.30+0.5*energy+0.9*flash)*dt; q31=wv;"])
def p106():
    warp = H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + DISTORT + """    float hs = q24 * 0.23;
    float big = 1.0 + 0.8 * q23;
    float3 deep = bc_hsv(0.58 + hs, 0.90, 0.07);
    float3 shal = bc_hsv(0.55 + hs, 0.80, 0.22);
    float3 foam = bc_hsv(0.47 + hs, 0.65, 0.95 + 0.25 * q1);
    float3 s0 = lerp(bc_hsv(0.66 + hs, 0.80, 0.03), bc_hsv(0.62 + hs, 0.70, 0.12), saturate(c.y * 2.5 + 0.6));
    s0 += float3(0.85, 0.90, 1.0) * (smoothstep(0.045, 0.040, length(c - float2(0.30, -0.17))) + 0.25 * smoothstep(0.16, 0.04, length(c - float2(0.30, -0.17))));
    s0 += float3(0.9, 0.95, 1.0) * step(0.997, bc_hash(floor(c * 190.0))) * 0.5 * step(c.y, 0.0);
    float ar = length(c - float2(-0.12, 0.10));
    float bow = smoothstep(0.0, 0.01, ar - 0.20) * smoothstep(0.26, 0.25, ar);
    s0 = lerp(s0, bc_hsv(0.78 - (ar - 0.20) / 0.06 * 0.78, 0.8, 1.0), bow * 0.22 * smoothstep(0.12, -0.05, c.y));
    if (m0 > 0.0)
    {
        float fi = 0.0;
        for (int i = 0; i < 6; i++)
        {
            float k = fi / 5.0;
            float amp = (0.012 + 0.030 * k) * big;
            float wph = c.x * (14.0 - 7.0 * k) + q31 * (2.0 + 2.0 * k) + fi * 2.1;
            float wy = -0.02 + 0.055 * fi - amp * (sin(wph) + 0.35 * sin(wph * 2.3 + 1.0));
            float inw = step(wy, c.y);
            float d = c.y - wy;
            float cr = smoothstep(0.012 + 0.012 * k, 0.0, d) * inw;
            float lace = step(0.62, tex2D(sampler_noise_hq, float2(c.x * (3.0 + k) + q31 * 0.2 * (1.0 + k), d * 6.0 + fi * 0.37)).x) * smoothstep(0.07, 0.0, d);
            float3 wc = lerp(shal, deep, saturate(d * 9.0 + 0.15)) * (1.0 - 0.2 * k);
            wc = lerp(wc, foam, saturate(cr + lace * 0.7));
            s0 = lerp(s0, wc, inw);
            float spray = step(0.80, bc_hash(floor(float2(c.x * 160.0, d * 160.0)) + float2(q28, fi))) * smoothstep(-0.05 - 0.04 * q19, 0.0, d) * (1.0 - inw) * saturate(sin(wph) * 0.5 + 0.5);
            s0 = lerp(s0, foam, spray * (0.25 + 0.75 * q21) * step(2.5, fi));
            fi += 1.0;
        }
    }
    float2 tc = c - float2(0.12, -0.03);
    float tr = length(tc * float2(0.8, 1.25));
    float ta = atan2(tc.y, tc.x);
    float sw = sin(ta * 5.0 + log(tr + 0.02) * 7.0 - q31 * 5.0);
    float streak = tex2D(sampler_noise_hq, float2(ta * 0.31831 + q31 * 0.15, log(tr + 0.02) * 0.6 - q31 * 0.4)).x;
    float3 s1 = lerp(deep * 0.3, shal, saturate(0.45 + 0.35 * sw * (0.5 + 0.5 * streak) - tr * 0.9));
    s1 = lerp(s1, foam, smoothstep(0.68, 0.80, streak) * smoothstep(0.10, 0.30, tr) * 0.8);
    float mr = tr * (1.0 + 0.15 * sin(ta * 3.0 + q31));
    float3 out1 = lerp(bc_hsv(0.62 + hs, 0.6, 0.35), float3(0.85, 0.92, 1.0), smoothstep(0.08, 0.0, length(tc - float2(0.02, -0.02))));
    s1 = lerp(s1, out1, smoothstep(0.105, 0.085, mr));
    s1 = lerp(s1, foam, smoothstep(0.02, 0.0, abs(mr - 0.10)) * 0.9);
    float lip = step(c.y, -0.19 + 0.04 * sin(c.x * 9.0 + q31 * 3.0) + 0.05 * tex2D(sampler_noise_hq, float2(c.x * 2.0 - q31 * 0.5, 0.3)).x);
    s1 = lerp(s1, foam, lip * (0.45 + 0.3 * tex2D(sampler_noise_hq, c * 5.0 + float2(q31, 0.0)).x));
    s1 += float3(1.0, 1.0, 1.0) * step(0.993, bc_hash(floor(c * 140.0) + float2(q28, 3.0))) * q21;
    float wash = 0.06 * sin(q31 * 1.3) + 0.03 * sin(q31 * 2.9 + c.x * 5.0);
    float shore = c.y - (0.14 + wash + 0.02 * tex2D(sampler_noise_hq, float2(c.x * 1.5, q31 * 0.05)).x);
    float2 lp = float2(c.x * 2.2 + 0.1 * sin(c.y * 9.0 + q31), (c.y - wash) * 2.2);
    float n1 = tex2D(sampler_noise_hq, lp * 0.5 + float2(0.0, q31 * 0.03)).x;
    float n2 = tex2D(sampler_noise_hq, lp * 1.1 - float2(q31 * 0.02, 0.0)).y;
    float lace2 = smoothstep(0.035, 0.0, abs(n1 - 0.5)) + smoothstep(0.03, 0.0, abs(n2 - 0.5)) * 0.8;
    float3 s2 = lerp(deep, shal, saturate(0.55 + c.y * 2.2 + 0.2 * n1));
    s2 = lerp(s2, foam, saturate(lace2) * (0.55 + 0.45 * saturate(c.y * 3.0 + 0.6)));
    s2 = lerp(s2, foam, smoothstep(-0.02, 0.0, shore));
    float3 sand = float3(0.10, 0.085, 0.07) * (0.9 + 0.1 * tex2D(sampler_noise_hq, c * 9.0).x) + float3(0.05, 0.12, 0.13) * smoothstep(0.05, 0.0, shore);
    s2 = lerp(s2, sand, smoothstep(0.0, 0.012, shore));
    s2 += float3(1.0, 1.0, 1.0) * step(0.992, bc_hash(floor(c * 150.0) + float2(q28, 0.0))) * q21 * step(shore, 0.0);
    float hz3 = 0.02;
    float3 s3 = lerp(bc_hsv(0.72 + hs, 0.7, 0.10), bc_hsv(0.02 + hs, 0.90, 0.55), saturate((c.y + 0.28) / 0.30));
    float2 sun3 = c - float2(-0.10, hz3 - 0.035);
    float sd3 = length(sun3);
    float ra3 = atan2(sun3.y, sun3.x);
    float rays3 = pow(saturate(0.5 + 0.5 * sin(ra3 * 18.0 + q11 * 0.25 + 0.6 * sin(ra3 * 5.0 - q11 * 0.4))), 5.0) * smoothstep(0.55, 0.07, sd3);
    s3 += float3(1.0, 0.55, 0.22) * (smoothstep(0.34, 0.0, sd3) * 0.50 + smoothstep(0.13, 0.05, sd3) * 0.45 + rays3 * (0.28 + 0.12 * q22)) * step(c.y, hz3);
    s3 = lerp(s3, float3(1.0, 0.92, 0.55), smoothstep(0.062, 0.058, sd3));
    float dp3 = max(c.y - hz3, 0.0);
    float3 sea3 = lerp(bc_hsv(0.05 + hs, 0.8, 0.55), bc_hsv(0.66 + hs, 0.7, 0.18), saturate(dp3 * 5.0));
    float gl = step(0.45 + 0.5 * abs(c.x + 0.10) / (0.03 + dp3 * 0.9), bc_hash(floor(float2(c.x * 70.0 / (0.25 + dp3 * 4.0), dp3 * 260.0 / (1.0 + dp3 * 7.0))) + float2(floor(q11 * 9.0), q28)));
    sea3 += float3(1.0, 0.85, 0.45) * gl * (1.2 + 0.4 * q21);
    sea3 += float3(1.0, 0.55, 0.25) * smoothstep(0.05 + dp3 * 0.7, 0.0, abs(c.x + 0.10)) * 0.40 * (1.0 - saturate(dp3 * 3.0));
    float swl = smoothstep(0.06, 0.0, abs(frac(dp3 * 40.0 / (1.0 + dp3 * 10.0) - q31 * 0.4 + 0.02 * sin(c.x * 20.0)) - 0.5));
    sea3 *= 1.0 - 0.35 * swl;
    sea3 += float3(1.0, 0.62, 0.30) * swl * 0.30 * smoothstep(0.40, 0.0, abs(c.x + 0.10)) * (1.0 - saturate(dp3 * 2.5));
    s3 = lerp(s3, sea3, step(hz3, c.y));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return roughen(warp, 0.6), rough_comp(0.55, 0.5, 0.03)


# ================================================================= 107 Jellyfish
# Galway Bay, under the surface: real jellyfish (cut from photographs), lit from inside, their bells closing on
# every kick. Modes: one big one drifting; a bloom of nine rising past at three depths; from below, six of them
# wheeling against the bright window of the surface; and the long-tentacled one streaming across, Galway Bay.
# kick: every bell pulses. snare: a ring of light spreads through the water. hats: sparks on the bells and in
# the water. drop: the water goes dark and the jellyfish neon, until the next drop.
@preset("107 Jellyfish", nmodes=4, every=14, init=["jd=0;"], frame=["jd=jd+(0.05+0.07*energy+0.20*flash)*dt; q31=jd;"])
def p107():
    warp = H_TRACE2 + H_W13 + H_HASH + H_HSV + H_ROT + """float3 bc_jelly(float2 p, float kind, float pulse, float3 tint, float glit)
{
    float2 q = float2(p.x * (1.0 + 0.14 * pulse), p.y * (1.0 - 0.12 * pulse) + 0.05 * pulse);
    float v = bc_trace2(q, kind);
    float tone = saturate((v - 0.25) / 0.75);
    float body = step(0.12, v);
    float3 jc = tint * (0.25 + 0.95 * tone * tone) * body;
    jc += float3(1.0, 1.0, 1.0) * step(0.93, bc_hash(floor(q * 34.0) + float2(q28, kind))) * glit * body;
    float fs = 0.0;
    for (int s = 0; s < 4; s++)
    {
        float xs = (fs - 1.5) * 0.09;
        float sway = 0.035 * sin(p.y * 9.0 - q11 * 2.5 + fs * 1.7) * saturate(p.y * 2.0);
        jc += tint * 0.45 * smoothstep(0.012, 0.0, abs(p.x - xs - sway)) * step(0.30, p.y) * smoothstep(1.15, 0.40, p.y);
        fs += 1.0;
    }
    return jc;
}
shader_body
{
""" + C0 + MODEW(4) + """    float neon = step(0.5, frac(q24 * 0.5));
    float pulse = q1;
    float3 water = lerp(float3(0.0, 0.05, 0.16), float3(0.0, 0.14, 0.26), saturate(0.5 - c.y * 1.8));
    water = lerp(water, float3(0.02, 0.0, 0.10), neon * 0.7);
    float rays = pow(saturate(tex2D(sampler_noise_hq, float2((c.x - c.y * 0.35) * 0.9 + q31 * 0.3, 0.2)).x), 2.0) * saturate(0.45 - c.y * 1.5);
    water += float3(0.25, 0.45, 0.5) * rays * 0.35 * (1.0 - 0.6 * neon);
    float snow = step(0.996, bc_hash(floor(float2(c.x * 130.0, (c.y + q31 * 0.6) * 130.0))));
    water += float3(0.6, 0.7, 0.8) * snow * (0.3 + 0.7 * q21);
    water += float3(0.3, 0.9, 1.0) * smoothstep(0.012, 0.0, abs(length(c) - (1.0 - q19) * 0.40)) * q19 * 0.8;
    float2 p0 = (c - float2(0.06 * sin(q31 * 2.0), -0.07 + 0.03 * sin(q31 * 3.1) - 0.02 * q1)) / 0.36;
    float3 t0 = lerp(float3(1.0, 0.75, 0.88), bc_hsv(q11 * 0.08, 0.8, 1.0), neon);
    float3 j0 = bc_jelly(p0, 6.0, pulse, t0, q21);
    float3 j1 = float3(0.0, 0.0, 0.0);
    float fi = 0.0;
    for (int i = 0; i < 9; i++)
    {
        float dpt = 0.5 + 0.5 * bc_hash(float2(fi, 3.0));
        float2 pos = float2((frac(fi * 0.381 + 0.1) - 0.5) * 0.95, 0.5 - frac(q31 * (0.6 + dpt) + fi * 0.27));
        float2 pj = (c - pos) / (0.10 + 0.10 * dpt);
        float3 tj = lerp(lerp(float3(1.0, 0.75, 0.88), float3(0.70, 0.85, 1.0), frac(fi * 0.5) * 2.0), bc_hsv(fi * 0.13 + q11 * 0.08, 0.8, 1.0), neon);
        j1 = max(j1, bc_jelly(pj, 6.0, saturate(pulse * (0.6 + 0.4 * sin(fi * 2.0))), tj, q21) * (0.45 + 0.55 * dpt));
        fi += 1.0;
    }
    float r = length(c);
    float win = smoothstep(0.30, 0.10, r * (1.0 + 0.06 * sin(atan2(c.y, c.x) * 7.0 + q11 * 1.5)));
    float3 s2 = lerp(float3(0.0, 0.03, 0.10), lerp(float3(0.35, 0.75, 0.85), float3(0.9, 1.0, 0.95), smoothstep(0.16, 0.0, r)), win);
    s2 += float3(1.0, 1.0, 1.0) * 0.25 * win * smoothstep(0.45, 0.6, tex2D(sampler_noise_hq, c * 1.5 + float2(q31 * 0.8, q31 * 0.5)).x);
    float3 j2 = float3(0.0, 0.0, 0.0);
    float m2a = 0.0;
    float fk = 0.0;
    for (int k = 0; k < 6; k++)
    {
        float oa = fk * 1.0472 + q31 * 1.5;
        float2 pk = bc_rot(c - float2(cos(oa), sin(oa)) * (0.15 + 0.03 * sin(q31 * 4.0 + fk)), 1.5708 - oa) / 0.17;
        float v2 = bc_trace2(float2(pk.x * (1.0 + 0.14 * pulse), pk.y), 6.0);
        m2a = max(m2a, step(0.12, v2));
        j2 = max(j2, lerp(float3(0.9, 0.5, 0.7), bc_hsv(fk * 0.16 + q11 * 0.08, 0.8, 1.0), neon) * saturate((v2 - 0.25) / 0.75) * step(0.12, v2));
        fk += 1.0;
    }
    s2 = lerp(s2, s2 * 0.25 + j2 * (0.35 + 0.65 * neon), m2a);
    float2 p3 = (c - float2(-0.02 + 0.04 * sin(q31 * 2.0), -0.02 + 0.02 * sin(q31 * 3.3))) / 0.86;
    float3 t3 = lerp(float3(0.95, 0.85, 1.0), bc_hsv(q11 * 0.08 + 0.5, 0.8, 1.0), neon);
    float2 w3 = float2(p3.x + 0.012 * sin(p3.y * 20.0 - q11 * 3.0) * saturate(p3.x + 0.2), p3.y * (1.0 + 0.10 * pulse * saturate(-p3.x * 3.0)));
    float v3 = bc_trace2(w3, 11.0);
    float3 j3 = t3 * (0.2 + 1.0 * pow(saturate((v3 - 0.25) / 0.75), 1.5)) * step(0.12, v3);
    j3 += float3(1.0, 1.0, 1.0) * step(0.94, bc_hash(floor(w3 * 60.0) + float2(q28, 0.0))) * q21 * step(0.12, v3);
    float ttl = bc_words13((c - float2(0.25, 0.215)) / float2(0.40, 0.10), 10.0);
    float3 col = water + j0 * m0 + j1 * m1 + (j3 + float3(1.0, 1.0, 1.0) * ttl * 0.85) * m3;
    col = lerp(col, s2, m2);
    ret = col;
}
"""
    return warp, comp_k(0.9, 0.35, 0.02)


# ================================================================= 108 Constellations
# Join-the-dots in the night sky: THE TEAPOT, THE MINK and THE HARP, their stars set along the outlines of real
# photographs (the brown teapot, the mink, the harpist), the lines between them drawing in one flash at a time.
# Modes: one figure and its name; the whole sky wheeling round the pole star, all three in it; the same figure
# engraved in an old star atlas; and a sky tiled with small ones that light up in turn.
# kick: the stars swell. snare: a shooting star. hats: the field stars twinkle. drop: the sky spins a full
# turn in a second, and the lines change colour.
# Denon test (26 Nov): roughed up: the atlas is now printed in gold on a night-blue page, the sky bends with the
# music and smears trails, and the drop tears the tape (tape_drop.py).
@preset("108 Constellations", nmodes=4, every=12, init=["sk=0;"], frame=["sk=sk+(0.03+0.05*energy+1.5*drop)*dt; q31=sk;"])
def p108():
    warp = H_TRACE + H_W13 + H_HASH + H_HSV + H_ROT + """float bc_fig(float2 p, float k)
{
    return step(0.12, bc_trace(p, lerp(lerp(2.0, 0.0, step(0.5, k)), 6.0, step(1.5, k))));
}
float bc_figedge(float2 p, float k, float e)
{
    return saturate(abs(bc_fig(p + float2(e, 0.0), k) - bc_fig(p - float2(e, 0.0), k)) + abs(bc_fig(p + float2(0.0, e), k) - bc_fig(p - float2(0.0, e), k)));
}
float3 bc_const(float2 p, float k, float prog, float tw)
{
    float edge = bc_figedge(p, k, 0.006);
    float drawn = step(frac(atan2(p.y, p.x) * 0.1591549 + 0.5), prog);
    float2 g = p * 13.0;
    float2 id = floor(g);
    float2 jit = (float2(bc_hash(id + float2(k, 1.0)), bc_hash(id + float2(5.0, k))) - float2(0.5, 0.5)) * 0.6;
    float on = bc_figedge((id + float2(0.5, 0.5) + jit) / 13.0, k, 0.03) * step(0.30, bc_hash(id + float2(k, 9.0)));
    float2 dv = g - id - float2(0.5, 0.5) - jit;
    float d = length(dv);
    float mag = 0.5 + 0.5 * bc_hash(id + float2(2.0, k));
    float star = smoothstep(0.17 * mag + 0.05 * tw, 0.0, d) + 0.6 * smoothstep(0.025, 0.0, min(abs(dv.x), abs(dv.y))) * smoothstep(0.42 * mag, 0.0, d);
    return float3(edge * drawn, star * on, on);
}
shader_body
{
""" + C0 + MODEW(4) + DISTORT + """    float hb = frac(0.58 + q24 * 0.21);
    float3 linec = bc_hsv(hb, 0.55, 1.0);
    float3 starc = float3(1.0, 0.97, 0.90);
    float3 night = lerp(float3(0.01, 0.01, 0.05), float3(0.03, 0.02, 0.10), saturate(0.5 - c.y));
    float2 pole = float2(0.0, 0.10);
    float2 rs = bc_rot(c - pole, q31) + pole;
    float mw = smoothstep(0.35, 0.75, tex2D(sampler_noise_hq, bc_rot(rs, 0.6) * float2(0.4, 1.6) + float2(0.3, 0.1)).x);
    night += float3(0.09, 0.08, 0.15) * mw;
    float2 sgc = floor(rs * 170.0);
    night += float3(0.9, 0.95, 1.0) * step(0.994, bc_hash(sgc)) * (0.30 + 0.70 * bc_hash(sgc + float2(q28, 1.0)) * (0.4 + q21));
    float which = floor(q10 * 0.125);
    which = which - 3.0 * floor(which / 3.0);
    float prog = saturate(frac(q10 * 0.125) * 1.6 + 0.2);
    float2 p0 = (c - float2(0.0, -0.03)) / (0.46 * (1.0 + 0.02 * q1));
    float3 k0 = bc_const(p0, which, prog, q1);
    float nm = bc_words13((c - float2(0.0, 0.200)) / float2(0.34, 0.085), 11.0 + which);
    float3 s0 = night + linec * (k0.x * 0.55 + nm * 0.9) + starc * k0.y * 1.3;
    float3 s1 = night;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float aa = fi * 2.0944;
        float2 pp = bc_rot(rs - pole - float2(cos(aa), sin(aa)) * 0.22, -aa - 1.5708) / 0.27;
        float3 kk = bc_const(pp, fi, 1.0, q1);
        s1 += bc_hsv(hb + fi * 0.33, 0.55, 1.0) * kk.x * 0.5 + starc * kk.y * 1.2;
        fi += 1.0;
    }
    s1 += float3(1.0, 1.0, 1.0) * smoothstep(0.012, 0.0, length(c - pole));
    float3 parch = float3(0.035, 0.045, 0.10) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 1.5).x);
    float2 gc = float2(atan2(c.x, c.y + 0.9) * 14.0, length(c + float2(0.0, 0.9)) * 9.0);
    float gridl = smoothstep(0.03, 0.0, abs(frac(gc.x) - 0.5)) + smoothstep(0.03, 0.0, abs(frac(gc.y) - 0.5));
    float3 inkc = float3(0.95, 0.72, 0.30);
    float3 s2 = parch + float3(0.30, 0.22, 0.08) * saturate(gridl) * 0.45;
    float2 p2 = (c - float2(0.0, -0.03)) / 0.46;
    float3 k2 = bc_const(p2, which, 1.0, 0.0);
    float tn = saturate((bc_trace(p2, lerp(lerp(2.0, 0.0, step(0.5, which)), 6.0, step(1.5, which))) - 0.25) / 0.75);
    float hatch = step(frac((p2.x + p2.y) * 38.0), 0.15 + 0.55 * (1.0 - tn));
    s2 = lerp(s2, s2 + float3(0.16, 0.11, 0.04) * hatch, bc_fig(p2, which) * 0.75);
    s2 = lerp(s2, inkc, saturate(k2.x * 0.85 + bc_words13((c - float2(0.0, 0.232)) / float2(0.34, 0.085), 11.0 + which)));
    s2 = lerp(s2, float3(1.0, 0.95, 0.80), saturate(k2.y * 1.6));
    float2 e2 = abs(c) - float2(0.485, 0.268);
    s2 = lerp(s2, inkc, step(abs(max(e2.x, e2.y) + 0.010), 0.0015) + step(abs(max(e2.x, e2.y) + 0.016), 0.0008));
    float2 tg = float2(c.x * 4.0, c.y * 4.0 + 0.5);
    float2 tid = floor(tg);
    float tk = floor(bc_hash(tid + float2(q24, 4.0)) * 2.999);
    float2 tp = bc_rot(frac(tg) - float2(0.5, 0.5), (bc_hash(tid + float2(1.0, 1.0)) - 0.5) * 1.2) * 1.25;
    float3 k3 = bc_const(tp, tk, 1.0, q1);
    float lit = step(0.5, bc_hash(tid + float2(floor(q2 * 0.5), 2.0)));
    float3 s3 = night + bc_hsv(hb + tk * 0.33 + tid.x * 0.07, 0.6, 1.0) * k3.x * (0.12 + 0.55 * lit) + starc * k3.y * (0.7 + 0.6 * lit);
    float2 ss0 = float2(q27 - 0.5, frac(q27 * 5.3) * 0.3 - 0.25);
    float2 sd = normalize(float2(0.8, 0.30 + 0.3 * frac(q27 * 9.1)));
    float2 sq = c - ss0 - sd * (1.0 - q19) * 0.45;
    float alongs = dot(sq, sd);
    float shoot = smoothstep(0.004, 0.0, abs(sq.x * sd.y - sq.y * sd.x)) * step(alongs, 0.0) * smoothstep(-0.18, 0.0, alongs) * q19;
    float hill = step(0.238 + 0.018 * sin(c.x * 7.0 + 1.0) + 0.008 * sin(c.x * 23.0), c.y);
    float3 col = s0 * m0 + s1 * m1 + s3 * m3 + float3(1.0, 1.0, 1.0) * shoot;
    col = lerp(col, float3(0.0, 0.01, 0.02), hill);
    ret = lerp(col, s2, m2);
}
"""
    return roughen(warp, 0.65), rough_comp(0.7, 0.4, 0.02)


# ================================================================= 109 Counting Sheep
# You cannot sleep, so you count them: real sheep (cut from a photograph) going over a five-bar gate under the
# moon, and a counter keeping the tally, one for every kick. Modes: the gate; the counter itself, with five small
# sheep as tally marks and the Zs rising; a sheep's face, chewing, in front of the spiral that is meant to send
# you off, ONE MORE TUNE; and eight of them hopping in a ring round the moon.
# kick: the count goes up and the sheep lurch on. snare: one sheep turns a somersault. hats: the stars twinkle.
# drop: a hundred are added, a second flock piles over the gate, and the moon moves on a phase.
@preset("109 Counting Sheep", nmodes=4, every=12, init=["sj=0;"], frame=["sj=sj+(0.35+0.25*energy)*dt+0.12*isbeat; q31=sj;"])
def p109():
    warp = H_TRACE2 + H_W12 + H_GLYPH + H_HASH + H_HSV + H_ROT + """float4 bc_shp(float2 p)
{
    float v = bc_trace2(p, 0.0);
    return float4(lerp(float3(0.16, 0.15, 0.20), float3(1.0, 0.98, 0.92), saturate((v - 0.25) / 0.75)), step(0.12, v));
}
shader_body
{
""" + C0 + MODEW(4) + """    float cnt = q2 + 100.0 * q24;
    float3 night = lerp(float3(0.02, 0.03, 0.12), float3(0.10, 0.10, 0.30), saturate(c.y * 2.0 + 0.5));
    float2 sgc = floor(c * 170.0);
    night += float3(0.9, 0.95, 1.0) * step(0.993, bc_hash(sgc)) * (0.30 + 0.70 * bc_hash(sgc + float2(q28, 1.0)) * (0.4 + q21));
    float mph = q24 - 4.0 * floor(q24 / 4.0);
    float moff = 0.155 - 0.035 * mph;
    float2 mo = c - float2(-0.30, -0.14);
    float moon = smoothstep(0.075, 0.072, length(mo)) * (1.0 - smoothstep(0.075, 0.072, length(mo - float2(moff, 0.0))));
    float3 s0 = night + float3(1.0, 0.97, 0.85) * moon + float3(0.3, 0.3, 0.5) * smoothstep(0.22, 0.07, length(mo)) * 0.25;
    s0 = lerp(s0, float3(0.03, 0.09, 0.10), step(0.115 + 0.03 * sin(c.x * 5.0 + 1.0) + 0.012 * sin(c.x * 17.0), c.y));
    s0 = lerp(s0, float3(0.04, 0.16, 0.09) * (0.8 + 0.4 * tex2D(sampler_noise_hq, float2(c.x * 6.0, c.y * 20.0)).x), step(0.195, c.y));
    float2 gp = c - float2(0.0, 0.135);
    float gate = step(abs(gp.x), 0.095) * step(abs(gp.y), 0.060) * saturate(step(abs(frac(gp.y * 36.0 + 0.5) - 0.5), 0.15) + step(abs(gp.y - gp.x * 0.6), 0.005));
    gate = saturate(gate + step(abs(abs(gp.x) - 0.095), 0.008) * step(-0.075, gp.y) * step(gp.y, 0.075));
    float stam = step(q30, 3.5);
    float fi = 0.0;
    for (int i = 0; i < 10; i++)
    {
        float back = step(fi, 4.5);
        float u = frac(q31 * 0.5 + fi * 0.2 + back * 0.1);
        float h = 0.17 * exp(-pow((u - 0.5) / 0.13, 2.0)) * (1.0 + 0.25 * q23);
        float2 pos = float2((u - 0.5) * 1.3, 0.150 - h - 0.012 * abs(sin(u * 40.0)) * step(0.2, abs(u - 0.5)) + back * 0.012);
        float tilt = (u - 0.5) * 7.0 * exp(-pow((u - 0.5) / 0.16, 2.0));
        float flip = step(abs(fi - 5.0 - floor(q27 * 4.99)), 0.5) * (1.0 - q19) * 6.2832 * step(0.02, q19);
        float4 sh = bc_shp(bc_rot(c - pos, tilt + flip) / (0.13 - 0.02 * back));
        s0 = lerp(s0, sh.xyz * (0.85 - 0.2 * back), sh.w * lerp(1.0, stam, back));
        s0 = lerp(s0, float3(0.62, 0.64, 0.70), gate * step(abs(fi - 4.0), 0.5));
        fi += 1.0;
    }
    float2 dq = (c - float2(0.24, -0.245)) / float2(0.05, 0.065);
    float dk = floor(dq.x);
    float dv = floor(cnt / pow(10.0, 3.0 - dk) + 0.001);
    dv = dv - 10.0 * floor(dv / 10.0);
    s0 = lerp(s0, float3(1.0, 0.95, 0.75), bc_glyphs(float2(frac(dq.x) - 0.5, dq.y - 0.5), dv) * step(0.0, dq.x) * step(dq.x, 4.0));
    float3 s1 = lerp(float3(0.04, 0.03, 0.12), float3(0.10, 0.06, 0.22), saturate(0.5 - c.y * 1.5));
    float2 bq = (c - float2(-0.40, -0.19)) / float2(0.20, 0.26);
    float bk = floor(bq.x);
    float bv = floor(cnt / pow(10.0, 3.0 - bk) + 0.001);
    bv = bv - 10.0 * floor(bv / 10.0);
    float inb1 = step(0.0, bq.x) * step(bq.x, 4.0) * step(0.0, bq.y) * step(bq.y, 1.0);
    float drum = inb1 * step(abs(frac(bq.x) - 0.5), 0.46);
    s1 = lerp(s1, float3(0.05, 0.05, 0.07) * (1.0 - 0.8 * pow(abs(bq.y - 0.5) * 2.0, 3.0)), drum);
    s1 = lerp(s1, float3(1.0, 0.95, 0.75), bc_glyphs(float2(frac(bq.x) - 0.5, bq.y - 0.5 + 0.25 * q1 * step(2.5, bk)) / 0.92, bv) * inb1);
    float2 tq = float2((c.x + 0.375) / 0.15, (c.y - 0.185) / 0.15);
    float4 ts = bc_shp(float2(frac(tq.x) - 0.5, tq.y) * 1.15);
    float inrow = step(0.0, tq.x) * step(tq.x, 5.0);
    s1 = lerp(s1, ts.xyz * (0.22 + 0.78 * step(floor(tq.x), q2 - 5.0 * floor(q2 / 5.0))), ts.w * inrow);
    float fz = 0.0;
    for (int z = 0; z < 3; z++)
    {
        float zu = frac(q11 * 0.25 + fz / 3.0);
        s1 += float3(0.7, 0.75, 1.0) * bc_glyphs((c - float2(0.36 + 0.07 * zu + 0.02 * sin(zu * 9.0), 0.13 - zu * 0.36)) / (0.04 + 0.07 * zu), 35.0) * smoothstep(1.0, 0.7, zu) * smoothstep(0.0, 0.1, zu);
        fz += 1.0;
    }
    float r = length(c);
    float spi = step(0.5, frac(atan2(c.y, c.x) * 0.31831 + log(r + 0.02) * 0.9 - q11 * 0.25));
    float3 s2 = lerp(bc_hsv(0.72 + q24 * 0.2, 0.55, 0.30), bc_hsv(0.62 + q24 * 0.2, 0.45, 0.55), spi);
    float2 hp = (c - float2(0.0, -0.035 + 0.008 * sin(q2 * 3.14159))) / 0.46;
    float hv = bc_trace2(float2(hp.x + saturate(hp.y * 3.0) * 0.03 * sin(q11 * 9.0), hp.y), 1.0);
    s2 = lerp(s2, lerp(float3(0.10, 0.08, 0.10), float3(1.0, 0.97, 0.90), saturate((hv - 0.25) / 0.75)), step(0.12, hv));
    s2 = lerp(s2, float3(0.05, 0.02, 0.12), smoothstep(0.0, 0.5, bc_words12((c - float2(0.004, 0.230)) / float2(0.56, 0.14), 13.0)));
    s2 = lerp(s2, float3(1.0, 0.95, 0.8), bc_words12((c - float2(0.0, 0.225)) / float2(0.56, 0.14), 13.0));
    float3 s3 = night + float3(1.0, 0.97, 0.85) * smoothstep(0.105, 0.100, r) * (0.85 + 0.15 * tex2D(sampler_noise_hq, c * 3.0).x) + float3(0.3, 0.3, 0.5) * smoothstep(0.30, 0.10, r) * 0.3;
    float fk = 0.0;
    for (int k = 0; k < 8; k++)
    {
        float oa = fk * 0.7854 + q31 * 0.9;
        float2 op = float2(cos(oa), sin(oa) * 0.93) * (0.165 + 0.035 * abs(sin(q31 * 6.2832 + fk * 0.7854)));
        float4 so = bc_shp(bc_rot(c - op, -oa - 1.5708) / 0.105);
        s3 = lerp(s3, so.xyz, so.w);
        fk += 1.0;
    }
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.5, 0.4, 0.03)


# ================================================================= 110 Neon Chipper
# The chipper at closing time: CHIPPER in red tubes, OPEN LATE in the window with one letter that will not stay
# lit, rain, and a gull (a real one, from a photograph) waiting. Modes: the shopfront and its reflection in the
# wet pavement; the OPEN LATE tubes close up, moths at them; the menu in lights, with what everything costs in
# beats a minute; and the whole sign upside down in a puddle.
# kick: the menu's arrow moves on. snare: a ripple crosses the puddle. hats: the bad letter buzzes, rain glints.
# drop: every tube changes colour and for a few flashes the bad letter works.
@preset("110 Neon Chipper", nmodes=4, every=12)
def p110():
    warp = H_W12 + H_W13 + H_GLYPH + H_TRACE2 + H_HASH + H_HSV + H_ROT + """float3 bc_tube(float m, float3 tint, float on)
{
    return tint * m * (0.10 + 0.80 * on) + float3(1.0, 1.0, 1.0) * smoothstep(0.80, 1.0, m) * 0.55 * on;
}
float3 bc_shop(float2 p, float onl, float3 red, float3 cyan)
{
    float2 bk = float2(p.x * 16.0 + 0.5 * floor(p.y * 32.0), p.y * 32.0);
    float3 sc = lerp(float3(0.03, 0.02, 0.03), float3(0.11, 0.05, 0.05), step(0.06, frac(bk.x)) * step(0.10, frac(bk.y)));
    float2 bq = p - float2(-0.04, -0.165);
    sc = lerp(sc, float3(0.02, 0.02, 0.03), step(abs(bq.x), 0.30) * step(abs(bq.y), 0.072));
    sc += bc_tube(bc_words12(bq / float2(0.52, 0.13), 1.0), red, 1.0) + red * 0.10 * smoothstep(0.30, 0.0, length(bq / float2(1.6, 1.0)));
    float2 wq = p - float2(-0.04, 0.045);
    float3 inside = lerp(float3(0.70, 0.52, 0.22), float3(0.30, 0.20, 0.08), saturate(wq.y * 5.0 + 0.5));
    inside = lerp(inside, float3(0.10, 0.07, 0.04), step(0.045, wq.y));
    sc = lerp(sc, inside, step(abs(wq.x), 0.29) * step(abs(wq.y), 0.105));
    sc = lerp(sc, float3(0.02, 0.02, 0.02), saturate(step(abs(abs(wq.x) - 0.29), 0.006) * step(abs(wq.y), 0.111) + step(abs(abs(wq.y) - 0.105), 0.006) * step(abs(wq.x), 0.296)));
    float2 olp = (p - float2(-0.10, 0.025)) / float2(0.36, 0.09);
    float bad = step(abs(floor((olp.x + 0.47) / 0.94 * 9.0) - 6.0), 0.5);
    sc += bc_tube(bc_words12(olp, 0.0), cyan, lerp(1.0, onl, bad));
    return sc;
}
shader_body
{
""" + C0 + MODEW(4) + """    float lit = step(q30, 5.5);
    float fail = lerp(0.15 + 0.85 * step(0.45, bc_hash(float2(floor(q11 * 14.0), q28))), 1.0, lit);
    float3 red = bc_hsv(0.98 + q24 * 0.27, 0.9, 1.0);
    float3 cyan = bc_hsv(0.50 + q24 * 0.27, 0.85, 1.0);
    float3 pinkc = bc_hsv(0.88 + q24 * 0.27, 0.7, 1.0);
    float rain = step(0.975, bc_hash(floor(float2(c.x * 120.0 + c.y * 25.0, c.y * 10.0 - q11 * 11.0))));
    float pv = 0.17;
    float2 rc2 = float2(c.x + 0.004 * sin(c.y * 150.0 + q11 * 4.0), 2.0 * pv - c.y + 0.004 * sin(c.x * 40.0 + q11 * 2.0));
    float3 wet = bc_shop(rc2, fail, red, cyan) * 0.45 * (0.7 + 0.3 * tex2D(sampler_noise_hq, float2(c.x * 2.0, c.y * 9.0)).x) + float3(0.02, 0.02, 0.03);
    float3 s0 = lerp(bc_shop(c, fail, red, cyan), wet, step(pv, c.y));
    s0 += float3(0.5, 0.6, 0.8) * rain * 0.10 * (0.5 + q21);
    float2 gq = (c - float2(0.385, 0.115 - 0.006 * sin(q2 * 3.14159))) / 0.21;
    float gv = bc_trace2(float2(-gq.x, gq.y), 5.0);
    s0 = lerp(s0, lerp(float3(0.10, 0.08, 0.12), float3(0.95, 0.88, 0.92), saturate((gv - 0.25) / 0.75)) * 0.8, step(0.12, gv));
    float2 cp = (c - float2(0.0, -0.01)) / float2(0.94, 0.235);
    float bad1 = step(abs(floor((cp.x + 0.47) / 0.94 * 9.0) - 6.0), 0.5);
    float3 s1 = float3(0.02, 0.015, 0.04) + float3(0.05, 0.03, 0.06) * step(0.08, frac(c.x * 14.0 + 0.5 * floor(c.y * 28.0))) * step(0.12, frac(c.y * 28.0));
    s1 += bc_tube(bc_words12(cp + float2(-0.010, -0.035), 0.0), pinkc, 0.55) * 0.6 + bc_tube(bc_words12(cp, 0.0), cyan, lerp(1.0, fail, bad1));
    float fm = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float2 mp = float2(0.25 + 0.09 * sin(q11 * (2.1 + fm) + fm * 2.0), -0.02 + 0.07 * sin(q11 * (2.9 + fm * 0.7) + fm));
        s1 += float3(1.0, 0.95, 0.8) * smoothstep(0.006, 0.002, length(c - mp)) * (0.4 + 0.6 * q21);
        fm += 1.0;
    }
    float3 s2 = float3(0.03, 0.03, 0.04);
    float2 e2 = abs(c) - float2(0.455, 0.245);
    s2 += bc_tube(smoothstep(0.012, 0.004, abs(max(e2.x, e2.y))), pinkc, 1.0);
    float row = clamp(floor((c.y + 0.165) / 0.11), 0.0, 2.0);
    float ry = c.y - (-0.11 + row * 0.11);
    float sel = step(abs(row - (q2 - 3.0 * floor(q2 / 3.0))), 0.5);
    float2 tq = float2(c.x + 0.13, ry) / float2(0.44, 0.11);
    float mt = bc_words12(tq, 2.0 + min(row, 1.0)) * step(row, 1.5) + bc_words13(tq, 14.0) * step(1.5, row);
    s2 += bc_tube(mt, lerp(lerp(red, cyan, step(0.5, row)), pinkc, step(1.5, row)), 0.45 + 0.55 * sel);
    float2 dq = float2((c.x - 0.20) / 0.062, ry / 0.085 + 0.5);
    float dk = floor(dq.x);
    float d0 = lerp(2.0, 1.0, step(0.5, row));
    float d1 = lerp(lerp(0.0, 7.0, step(0.5, row)), 6.0, step(1.5, row));
    float d2 = lerp(lerp(0.0, 4.0, step(0.5, row)), 0.0, step(1.5, row));
    float dg = bc_glyphs(float2(frac(dq.x) - 0.5, dq.y - 0.5), lerp(lerp(d0, d1, step(0.5, dk)), d2, step(1.5, dk))) * step(0.0, dq.x) * step(dq.x, 3.0);
    s2 += bc_tube(dg, float3(1.0, 0.85, 0.3), 0.45 + 0.55 * sel);
    s2 += bc_tube(bc_glyphs(float2(c.x + 0.415 - 0.012 * q1, ry) / 0.075, 61.0), float3(1.0, 1.0, 1.0), 1.0) * sel;
    float2 ctr = float2(0.3 * (q27 - 0.5), 0.0);
    float rd = length(c - ctr);
    float ring = rd - (1.0 - q19) * 0.45;
    float2 rp = c + 0.005 * float2(sin(c.y * 60.0 + q11 * 3.0), cos(c.x * 50.0 - q11 * 2.5)) + (c - ctr) / max(rd, 0.001) * 0.015 * sin(ring * 90.0) * exp(-abs(ring) * 18.0) * q19;
    float pud = smoothstep(0.50, 0.56, tex2D(sampler_noise_hq, c * 0.55 + float2(0.21, 0.37)).x + 0.55 - 1.6 * dot(c * float2(0.8, 1.5), c * float2(0.8, 1.5)));
    float3 tar = float3(0.05, 0.05, 0.06) * (0.6 + 0.8 * tex2D(sampler_noise_hq, c * 7.0).x);
    float2 fp = float2(rp.x, -rp.y);
    float2 op3 = (fp - float2(0.0, -0.085)) / float2(0.60, 0.15);
    float bad3 = step(abs(floor((op3.x + 0.47) / 0.94 * 9.0) - 6.0), 0.5);
    float3 s3 = float3(0.01, 0.01, 0.03) + bc_tube(bc_words12((fp - float2(0.0, 0.105)) / float2(0.80, 0.20), 1.0), red, 1.0) * 0.8 + bc_tube(bc_words12(op3, 0.0), cyan, lerp(1.0, fail, bad3)) * 0.8;
    float2 hc = (float2(bc_hash(float2(q28, 1.0)), bc_hash(float2(q28, 2.0))) - float2(0.5, 0.5)) * float2(0.7, 0.35);
    s3 += float3(0.6, 0.7, 0.9) * smoothstep(0.004, 0.0, abs(length(c - hc) - (1.0 - q21) * 0.05)) * q21;
    s3 = lerp(tar, s3, pud);
    float2 g3 = (c - float2(0.36, -0.165)) / 0.20;
    float gv3 = bc_trace2(g3, 5.0);
    s3 = lerp(s3, lerp(float3(0.10, 0.08, 0.12), float3(0.95, 0.88, 0.92), saturate((gv3 - 0.25) / 0.75)) * 0.75, step(0.12, gv3));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(1.0, 0.4, 0.02)


# ================================================================= 111 Fingerpost
# The signpost at the crossroads, with far too many arms and none of them agreeing: BALLYGOBACKWARDS 7,
# THE RAVE 200, AN LAR, BACK OF BEYOND 12, NOWHERE 3. Each arm turns about the post at its own rate.
# Modes: the post against the sky; one arm close up, swinging to and fro; a wood of posts at dusk; and the post
# from straight above, its arms sweeping over the map like the hands of a clock.
# kick: every arm clicks round a notch. snare: one arm lights up yellow. hats: the paint glints.
# drop: the arms spin free, and for a few flashes every one of them says THE RAVE 200.
# Denon test (26 Nov): taken into the night: a black sky with moonlit cloud, the white arms catching the light like
# road signs in headlights, a sodium-lit map; the picture bends with the music and smears trails, and the drop tears
# the tape (tape_drop.py).
@preset("111 Fingerpost", nmodes=4, every=12, init=["fp=0;"], frame=["fp=fp+(0.25+0.35*energy+0.9*flash+7.0*drop)*dt; q31=fp;"])
def p111():
    warp = H_W12 + H_HASH + H_HSV + H_ROT + """float4 bc_arm(float2 d, float yaw, float idx, float sc, float3 paint)
{
    float cs = cos(yaw);
    float ax = d.x / max(abs(cs), 0.04);
    float along = ax * sign(cs);
    float len = 0.37 * sc;
    float hh = 0.026 * sc * saturate((len - along) / (0.045 * sc));
    float m = step(0.015 * sc, along) * step(along, len) * step(abs(d.y), hh);
    float txt = bc_words12(float2(ax - sign(cs) * len * 0.49, d.y) / float2(len * 0.80, len * 0.20), idx);
    float rim = step(hh - 0.004 * sc, abs(d.y));
    float glint = step(0.975, bc_hash(floor(d * 140.0 / sc) + float2(q28, idx))) * q21;
    float3 ac = lerp(paint + float3(0.3, 0.3, 0.3) * glint, float3(0.03, 0.03, 0.04), saturate(txt + rim)) * (0.55 + 0.45 * abs(cs));
    return float4(ac, m);
}
float bc_pole(float2 d, float w, float top, float bot)
{
    return step(abs(d.x), w) * step(top, d.y) * step(d.y, bot);
}
shader_body
{
""" + C0 + MODEW(4) + DISTORT + """    float rave = step(q30, 5.5);
    float hot = floor(q27 * 4.99);
    float3 sky = lerp(float3(0.015, 0.02, 0.05), float3(0.07, 0.06, 0.10), saturate(c.y * 2.2 + 0.55));
    sky = lerp(sky, float3(0.16, 0.17, 0.24), smoothstep(0.50, 0.75, tex2D(sampler_noise_hq, float2(c.x * 0.5 + q11 * 0.004, c.y * 1.1)).x) * 0.8);
    float3 land = lerp(float3(0.03, 0.07, 0.035), float3(0.01, 0.03, 0.015), saturate((c.y - 0.15) * 8.0));
    float3 s0 = lerp(sky, land, step(0.165 + 0.012 * sin(c.x * 9.0) + 0.006 * sin(c.x * 31.0), c.y));
    s0 = lerp(s0, float3(0.10, 0.09, 0.08), step(0.20, c.y) * step(abs(c.x - 0.02) - (c.y - 0.20) * 1.6, 0.03));
    float3 band = lerp(float3(0.95, 0.95, 0.95), float3(0.05, 0.05, 0.06), step(0.5, frac(c.y * 9.0)));
    s0 = lerp(s0, band * (0.75 + 0.25 * smoothstep(0.012, -0.012, c.x)), bc_pole(c, 0.012, -0.235, 0.26));
    s0 = lerp(s0, float3(0.05, 0.05, 0.06), step(length(c - float2(0.0, -0.243)), 0.016));
    if (m0 > 0.0)
    {
        float fi = 0.0;
        for (int i = 0; i < 5; i++)
        {
            float yaw = q31 * (0.7 + 0.25 * fi) * (1.0 - 2.0 * step(0.5, frac(fi * 0.5))) + fi * 1.3 + q2 * 0.3927;
            float3 paint = lerp(float3(0.96, 0.96, 0.94), float3(1.0, 0.9, 0.1), step(abs(fi - hot), 0.5) * saturate(q19 * 2.0));
            float4 ar = bc_arm(c - float2(0.0, -0.195 + fi * 0.062), yaw, lerp(4.0 + fi, 5.0, rave), 1.0, paint);
            s0 = lerp(s0, ar.xyz, ar.w);
            fi += 1.0;
        }
    }
    float3 s1 = lerp(sky, float3(0.03, 0.07, 0.035), step(0.20 + 0.02 * sin(c.x * 6.0), c.y));
    float2 pc1 = c - float2(-0.40, 0.0);
    s1 = lerp(s1, lerp(float3(0.95, 0.95, 0.95), float3(0.05, 0.05, 0.06), step(0.5, frac(c.y * 3.6 + 0.2))) * (0.75 + 0.25 * smoothstep(0.03, -0.03, pc1.x)), step(abs(pc1.x), 0.030));
    float w1 = floor(q10 * 0.125);
    float yaw1 = 0.85 * sin(q31 * 1.3) + 12.566 * q23 * q23;
    float4 a1 = bc_arm(pc1 - float2(0.0, -0.02), yaw1, lerp(4.0 + w1 - 5.0 * floor(w1 / 5.0), 5.0, rave), 2.35, lerp(float3(0.96, 0.96, 0.94), float3(1.0, 0.9, 0.1), saturate(q19 * 2.0)));
    float4 a1s = bc_arm(pc1 - float2(0.012, -0.002), yaw1, 4.0, 2.35, float3(0.0, 0.0, 0.0));
    s1 = lerp(s1, float3(0.0, 0.0, 0.0), 0.25 * a1s.w);
    s1 = lerp(s1, a1.xyz, a1.w);
    float3 dusk = lerp(float3(0.03, 0.015, 0.06), float3(0.55, 0.18, 0.08), saturate(c.y * 2.4 + 0.45));
    float3 s2 = lerp(dusk, float3(0.05, 0.08, 0.07), step(0.20, c.y));
    if (m2 > 0.0)
    {
        float fj = 0.0;
        for (int j = 0; j < 6; j++)
        {
            float dpt = 0.42 + 0.115 * fj;
            float px = (frac(fj * 0.381 + 0.13) - 0.5) * 0.92;
            float base = 0.11 + 0.17 * dpt;
            float3 fog = lerp(dusk, float3(1.0, 1.0, 1.0), 0.0);
            float2 pd = c - float2(px, 0.0);
            float pm = bc_pole(pd, 0.011 * dpt, base - 0.44 * dpt, base);
            float3 pcol = lerp(float3(0.9, 0.9, 0.9), float3(0.05, 0.05, 0.06), step(0.5, frac((c.y - base) * 9.0 / dpt)));
            s2 = lerp(s2, lerp(fog, pcol, 0.35 + 0.65 * (dpt - 0.42) / 0.575), pm);
            float fa = 0.0;
            for (int a = 0; a < 3; a++)
            {
                float yw = q31 * (0.6 + 0.3 * fa + 0.1 * fj) * (1.0 - 2.0 * step(0.5, frac((fa + fj) * 0.5))) + fa * 2.1 + fj * 0.9 + q2 * 0.3927;
                float kx = fj + fa * 2.0;
                float4 aa = bc_arm(pd - float2(0.0, base - 0.42 * dpt + fa * 0.062 * dpt), yw, lerp(4.0 + kx - 5.0 * floor(kx / 5.0), 5.0, rave), dpt, float3(0.96, 0.96, 0.94));
                s2 = lerp(s2, lerp(fog, aa.xyz, 0.35 + 0.65 * (dpt - 0.42) / 0.575), aa.w);
                fa += 1.0;
            }
            fj += 1.0;
        }
    }
    float3 s3 = float3(0.04, 0.05, 0.09) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 2.0).x);
    float fld = tex2D(sampler_noise_hq, c * 0.35 + float2(0.3, 0.6)).x;
    s3 = lerp(s3, float3(0.05, 0.11, 0.09), step(0.5, frac(fld * 5.0)) * 0.6);
    s3 = lerp(s3, float3(0.12, 0.35, 0.30), smoothstep(0.035, 0.0, abs(frac(fld * 5.0) - 0.5)) * 0.7);
    float r = length(c);
    float ma = atan2(c.y, c.x);
    float road = smoothstep(0.016, 0.012, abs(frac(ma * 0.79577 + 0.13) - 0.5) / 0.79577 * r);
    s3 = lerp(s3, float3(0.95, 0.55, 0.15), saturate(road + step(r, 0.06)));
    s3 = lerp(s3, float3(0.35, 0.15, 0.04), smoothstep(0.003, 0.0, abs(abs(frac(ma * 0.79577 + 0.13) - 0.5) / 0.79577 * r - 0.014)) * step(0.06, r));
    if (m3 > 0.0)
    {
        float fk = 0.0;
        for (int k = 0; k < 5; k++)
        {
            float th = q31 * (0.5 + 0.2 * fk) * (1.0 - 2.0 * step(0.5, frac(fk * 0.5))) + fk * 1.2566 + q2 * 0.3927;
            float2 q = bc_rot(c, -th);
            float hh3 = 0.024 * saturate((0.33 - q.x) / 0.04);
            float m3k = step(0.02, q.x) * step(q.x, 0.33) * step(abs(q.y), hh3);
            float3 p3 = lerp(float3(0.98, 0.98, 0.96), float3(1.0, 0.9, 0.1), step(abs(fk - hot), 0.5) * saturate(q19 * 2.0));
            float t3 = bc_words12(float2(q.x - 0.165, q.y) / float2(0.27, 0.0675), lerp(4.0 + fk, 5.0, rave));
            s3 = lerp(s3, float3(0.0, 0.0, 0.0), 0.22 * step(0.02, q.x) * step(q.x - 0.01, 0.33) * step(abs(q.y - 0.008), hh3));
            s3 = lerp(s3, lerp(p3, float3(0.03, 0.03, 0.04), saturate(t3 + step(hh3 - 0.004, abs(q.y)))), m3k);
            fk += 1.0;
        }
    }
    s3 = lerp(s3, float3(0.05, 0.05, 0.06), step(r, 0.022));
    s3 = lerp(s3, float3(0.95, 0.95, 0.95), step(r, 0.012));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return roughen(warp, 0.6), rough_comp(0.45, 0.5, 0.03)


# ================================================================= 112 The Merries
# The funfair on the edge of town, at night. Modes: the big wheel turning, bulbs chasing round its rim and out
# along its spokes, THE MERRIES in lights; the waltzer from straight above, six cars spinning on a turning
# floor; the gallopers, two carousel horses, a stag and a hare going up and down under a striped canopy; and reels
# of ADMIT ONE tickets running past each other.
# kick: the bulbs step on, the cars spin harder. snare: the ticket reels jump. hats: bulbs sparkle.
# drop: everything turns the other way and every bulb comes on in colours for a few flashes.
# Denon test (26 Nov): roughed up: the cream canopy, deck and tickets dimmed so the bulbs carry it, the picture bends
# with the music and smears trails, and the drop tears the tape (tape_drop.py).
@preset("112 The Merries", nmodes=4, every=12, init=["mr=0; mdir=1;"],
        frame=["mdir=if(isdrop,-mdir,mdir); mr=mr+mdir*(0.20+0.35*energy+0.8*flash)*dt; q31=mr;"])
def p112():
    # 26 Nov evening review ("anything drawn really, can we get traced images?"): the gallopers are now cut out of
    # photographs and paintings (photo_beasts.py): two carousel horses, the stag and the hare, each pole a new colour.
    warp = H_W12 + H_W13 + H_GLYPH + H_HASH + H_HSV + H_ROT + H_BEAST + """float bc_bulb(float2 d, float sz)
{
    return smoothstep(sz, sz * 0.3, length(d));
}
float bc_galv(float2 p, float pk)
{
    return lerp(bc_bthing(p, lerp(0.0, 3.0, step(0.5, pk))), bc_btone(p, lerp(1.0, 0.0, step(2.5, pk))), step(1.5, pk));
}
shader_body
{
""" + C0 + MODEW(4) + DISTORT + """    float party = step(q30, 5.5);
    float hb = q24 * 0.19;
    float3 night = lerp(float3(0.02, 0.01, 0.07), float3(0.10, 0.04, 0.16), saturate(c.y * 2.0 + 0.5));
    night += float3(0.9, 0.9, 1.0) * step(0.9975, bc_hash(floor(c * 200.0))) * 0.6;
    float2 wc = c - float2(0.0, -0.03);
    float wr = length(wc);
    float wa = atan2(wc.y, wc.x) - q31;
    float3 steel = float3(0.30, 0.32, 0.42);
    float3 s0 = night;
    s0 = lerp(s0, steel * 0.7, saturate(step(abs(abs(wc.x) - wc.y * 0.42), 0.005) * step(0.0, wc.y)));
    float sdist = abs(frac(wa * 1.90986 + 0.5) - 0.5) / 1.90986 * wr;
    s0 = lerp(s0, steel, saturate(smoothstep(0.004, 0.001, sdist) * step(wr, 0.205) + smoothstep(0.004, 0.0015, abs(wr - 0.205)) + smoothstep(0.003, 0.001, abs(wr - 0.125))));
    float bi = floor(wa * 5.72958 + 0.5);
    float2 bd = float2((wa * 5.72958 - bi) / 5.72958 * wr, wr - 0.205);
    float bon = saturate(step(frac((bi - q2) * 0.25), 0.3) + party);
    s0 += bc_hsv(bi * 0.0278 + hb + party * q11, 0.75, 1.0) * bc_bulb(bd, 0.0085) * (0.18 + 1.1 * bon) * (0.8 + 0.4 * q21 * step(0.6, bc_hash(float2(bi, q28))));
    float si = floor(wr * 46.0);
    float2 sbd = float2(sdist, (frac(wr * 46.0) - 0.5) / 46.0);
    float son = saturate(step(frac((si - q2) * 0.2), 0.25) + party);
    s0 += float3(1.0, 0.9, 0.6) * bc_bulb(sbd, 0.0055) * (0.12 + 0.9 * son) * step(0.03, wr) * step(wr, 0.20);
    float gk = floor(wa * 1.90986 + 0.5);
    float ga = gk / 1.90986 + q31;
    float2 gd = wc - float2(cos(ga), sin(ga)) * 0.205 - float2(0.0, 0.028);
    float gon = step(abs(gd.x), 0.019) * step(abs(gd.y), 0.014) + step(length(gd + float2(0.0, 0.014)), 0.019) * step(gd.y, -0.014);
    s0 = lerp(s0, bc_hsv(gk * 0.0833 + hb, 0.7, 0.9) * (0.7 + 0.3 * step(gd.y, 0.002)), saturate(gon));
    s0 = lerp(s0, float3(0.9, 0.85, 0.6), step(wr, 0.022));
    s0 = lerp(s0, float3(0.04, 0.02, 0.07), step(0.235, c.y));
    float gb = floor(c.x * 26.0 + 0.5);
    s0 += bc_hsv(gb * 0.11 + hb, 0.7, 1.0) * bc_bulb(float2((c.x * 26.0 - gb) / 26.0, c.y - 0.243), 0.008) * (0.2 + 1.0 * saturate(step(0.5, frac((gb + q2) * 0.5)) + party));
    float sgn = bc_words12((c - float2(0.0, -0.245)) / float2(0.34, 0.085), 9.0);
    s0 += float3(1.0, 0.85, 0.3) * sgn * (0.55 + 0.45 * step(0.5, frac(c.x * 30.0 - q2 * 0.5)));
    float2 pc = bc_rot(c, q31 * 0.8);
    float pr = length(c);
    float pa = atan2(pc.y, pc.x);
    float3 s1 = float3(0.05, 0.03, 0.08) + float3(0.10, 0.07, 0.05) * step(0.5, frac(c.x * 12.0));
    float3 deck = lerp(float3(0.42, 0.04, 0.06), float3(0.36, 0.28, 0.16), step(0.5, frac(pa * 1.59155))) * (0.62 + 0.20 * sin(pa * 3.0 + pr * 20.0));
    s1 = lerp(s1, deck, step(pr, 0.262));
    float ck = floor(pa * 0.95493 + 0.5);
    float cang = ck / 0.95493;
    float2 cd = bc_rot(pc - float2(cos(cang), sin(cang)) * 0.165, q31 * (2.5 + ck * 0.4) * (1.0 - 2.0 * step(0.5, frac(ck * 0.5))) + q2 * 0.7854 + 2.0 * q1);
    float cl = length(cd);
    float3 carc = bc_hsv(ck * 0.1667 + hb, 0.75, 0.95);
    s1 = lerp(s1, float3(0.0, 0.0, 0.0), 0.35 * step(length(pc - float2(cos(cang), sin(cang)) * 0.165 - float2(0.008, 0.008)), 0.062) * step(pr, 0.262));
    s1 = lerp(s1, carc, step(cl, 0.058));
    s1 = lerp(s1, carc * 0.35, step(cl, 0.044) * step(-0.012, cd.x));
    s1 = lerp(s1, float3(0.95, 0.9, 0.8), step(length(cd - float2(0.012, 0.0)), 0.010));
    s1 = lerp(s1, float3(0.85, 0.75, 0.25), step(pr, 0.045));
    s1 = lerp(s1, float3(0.2, 0.05, 0.1), step(pr, 0.038) * step(0.5, frac(pa * 1.27324)));
    float rb = floor(atan2(c.y, c.x) * 6.3662 + 0.5);
    float2 rbd = float2((atan2(c.y, c.x) * 6.3662 - rb) / 6.3662 * pr, pr - 0.270);
    s1 += bc_hsv(rb * 0.05 + hb + party * q11, 0.7, 1.0) * bc_bulb(rbd, 0.008) * (0.18 + 1.1 * saturate(step(frac((rb + q2) * 0.25), 0.3) + party));
    float wz = bc_words12((c - float2(0.0, -0.243)) / float2(0.26, 0.065), 10.0) + bc_words12((c - float2(0.0, 0.243)) / float2(0.26, 0.065), 10.0);
    s1 = lerp(s1, float3(1.0, 0.85, 0.3), wz * step(0.262, pr));
    float3 s2 = lerp(float3(0.06, 0.03, 0.12), float3(0.16, 0.08, 0.20), saturate(c.y * 2.0 + 0.5));
    s2 = lerp(s2, lerp(float3(0.75, 0.85, 0.95), float3(1.0, 1.0, 1.0), step(0.5, frac(c.y * 30.0))) * (0.25 + 0.2 * sin(c.x * 40.0 - q31 * 6.0)), step(abs(c.x), 0.035));
    float sx = c.x * 3.2 + q31 * 0.9;
    float sk = floor(sx);
    float fx = frac(sx) - 0.5;
    float bob = 0.035 * cos(q2 * 3.14159 + sk * 3.14159) * (1.0 - q1) * (1.0 - q1);
    s2 = lerp(s2, lerp(float3(0.75, 0.55, 0.12), float3(1.0, 0.9, 0.45), step(0.5, frac(c.y * 40.0 + fx * 30.0))), step(abs(fx), 0.012) * step(-0.15, c.y) * step(c.y, 0.20));
    float pick = floor(bc_hash(float2(sk, 3.0)) * 3.999);
    float2 gq = float2(fx * 0.3125, c.y - 0.035 - bob) / 0.23;
    float gv = bc_galv(gq, pick);
    float gs = step(0.15, gv);
    float gin = step(0.15, bc_galv(gq + float2(0.010, 0.0), pick)) * step(0.15, bc_galv(gq - float2(0.010, 0.0), pick)) * step(0.15, bc_galv(gq + float2(0.0, 0.010), pick)) * step(0.15, bc_galv(gq - float2(0.0, 0.010), pick));
    float3 anc = bc_hsv(sk * 0.23 + hb, 0.45, 1.0);
    s2 = lerp(s2, anc * (0.28 + 0.85 * saturate((gv - 0.25) / 0.75)), gs);
    s2 = lerp(s2, float3(0.25, 0.12, 0.05), gs * (1.0 - gin));
    float scal = -0.150 + 0.022 * abs(sin(sx * 9.4248));
    float3 canopy = lerp(float3(0.45, 0.05, 0.07), float3(0.40, 0.33, 0.20), step(0.5, frac(sx * 1.5))) * (0.75 + 0.25 * saturate(-c.y * 6.0 - 0.8));
    s2 = lerp(s2, canopy, step(c.y, scal));
    float cb = floor(sx * 6.0 + 0.5);
    s2 += bc_hsv(cb * 0.07 + hb + party * q11, 0.6, 1.0) * bc_bulb(float2((sx * 6.0 - cb) / 19.2, c.y + 0.132), 0.008) * (0.2 + 1.0 * saturate(step(0.5, frac((cb + q2) * 0.5)) + party));
    s2 = lerp(s2, lerp(float3(0.45, 0.05, 0.07), float3(0.40, 0.33, 0.20), step(0.5, frac(sx * 3.0))) * 0.8, step(0.215, c.y));
    float2 tr = bc_rot(c, -0.35);
    float row = floor(tr.y / 0.13 + 0.5);
    float dirr = 1.0 - 2.0 * step(0.5, frac(row * 0.5));
    float tx = tr.x / 0.30 + dirr * (q31 * 0.9 + 0.5 * q20) + row * 0.37;
    float tk = floor(tx);
    float tf = frac(tx) - 0.5;
    float ty = (tr.y - row * 0.13) / 0.13;
    float th = bc_hash(float2(tk, row));
    float3 tcol = lerp(lerp(float3(1.0, 0.62, 0.75), float3(1.0, 0.90, 0.45), step(0.33, th)), float3(0.60, 0.92, 0.80), step(0.66, th));
    float3 s3 = float3(0.05, 0.04, 0.12);
    float body = step(abs(ty), 0.42) * (1.0 - step(length(float2((0.5 - abs(tf)) * 2.3, frac(ty * 4.0 + 0.5) - 0.5)), 0.22));
    s3 = lerp(s3, tcol * 0.55 * (0.92 + 0.08 * tex2D(sampler_noise_hq, tr * 3.0).x), body);
    float adm = bc_words13(float2(tf, ty * 0.4333 + 0.045) / float2(0.74, 0.185), 15.0);
    float serial = th * 900.0 + q2;
    float2 nq = float2(tf / 0.085 + 1.5, (ty * 0.4333 - 0.115) / 0.085 + 0.5);
    float nk = floor(nq.x);
    float nv = floor(serial / pow(10.0, 2.0 - nk) + 0.001);
    nv = nv - 10.0 * floor(nv / 10.0);
    float num = bc_glyphs(float2(frac(nq.x) - 0.5, nq.y - 0.5), nv) * step(0.0, nq.x) * step(nq.x, 3.0);
    s3 = lerp(s3, float3(0.10, 0.05, 0.20), saturate(adm + num + step(abs(abs(ty) - 0.36), 0.012) * step(abs(tf), 0.44)) * body);
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return roughen(warp, 0.6), rough_comp(0.9, 0.45, 0.03)


# 113 Ninety-Nine and 114 Rainbow Road were reworked in the 26 Nov evening review and moved to build_presets9g.py.


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

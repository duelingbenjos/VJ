"""Bog Couture: the Causeway crosses (26 Nov 2026 review). Benji: "Giant's Causeway Sound System is perfect, and it
would be cool if we could cross-pollinate this look with others". Three presets take the numbers freed by the cut
ones (11, 15, 109).

The look, from 17 Giants Causeway Soundsystem: the tops of the basalt columns as an LED wall, neon on black, rings of
light running outward with the bass, about a third of the columns speakers whose cones pump on the kick, a white
ring running out on every kick, two inks that swap on the strobe. For lettering and pictures the wall is built at
two scales: big basalt columns, and each one a panel of small LED hexagons, so a word or a teletext page can be read
in the small ones while the big ones keep the causeway.

Same scene machinery as Vols. 7 and 8 (build_presets6.py): modes() moves to another scene every dozen or so capped
flashes and on every drop; MODEW(n) gives each scene's weight. Run with part of a preset's name to build just that
one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGANS

V7.PRESETS.clear()                    # this file builds only its own presets

# ---------------------------------------------------------------- the causeway
CAUSE = """float4 bc_hexc(float2 p)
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
float bc_cone(float2 gv, float pump)
{
    float cr = length(gv);
    return saturate(smoothstep(0.035, 0.0, abs(cr - (0.15 + 0.10 * pump))) + smoothstep(0.03, 0.0, abs(cr - 0.31)) * 0.6 + smoothstep(0.08, 0.0, cr));
}
float3 bc_column(float2 gv, float2 id, float lit, float3 ink, float3 inkB, float rid)
{
    float hgt = bc_hash(id);
    float d = bc_hexd(gv);
    float face = smoothstep(0.47, 0.44, d);
    float rim = smoothstep(0.37, 0.43, d) * face;
    float pump = q3 * 0.22 + q1 * 0.6;
    float3 top = lerp(float3(0.05, 0.06, 0.10), ink, saturate(lit)) * (0.70 + 0.45 * hgt);
    top += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(rid - (1.0 - q1) * 0.55)) * q1 * 0.35;
    float3 col = top * face * (1.0 - 0.55 * rim);
    return lerp(col, inkB * (0.50 + 0.60 * pump), bc_cone(gv, pump) * step(0.64, hgt) * step(lit, 0.05) * face);
}
float3 bc_wall(float2 c, float4 hf, float3 led, float3 inkA, float3 inkB, float big, float rid)
{
    float4 hb = bc_hexc(c * big);
    float db = bc_hexd(hb.xy);
    float face = smoothstep(0.485, 0.455, db);
    float rim = smoothstep(0.36, 0.45, db) * face;
    float hgt = bc_hash(hb.zw);
    float2 bc = hb.zw / big;
    float wave = pow(sin(length(bc) * 22.0 - q4 * 8.0) * 0.5 + 0.5, 2.0);
    float lit = max(led.x, max(led.y, led.z));
    float dotm = smoothstep(0.47, 0.36, bc_hexd(hf.xy));
    float3 col = lerp(lerp(float3(0.035, 0.04, 0.07), inkA, wave * 0.42) * (0.75 + 0.40 * hgt), led, step(0.05, lit)) * (0.25 + 0.75 * dotm);
    float pump = q3 * 0.22 + q1 * 0.6;
    col = lerp(col, inkB * (0.45 + 0.55 * pump), bc_cone(hb.xy, pump) * step(0.70, hgt) * step(lit, 0.05) * face);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(rid - (1.0 - q1) * 0.55)) * q1 * 0.30 * face;
    return col * lerp(face * (1.0 - 0.50 * rim), 0.80 + 0.20 * face, step(0.05, lit));
}
"""
INKS = """    float sw = step(0.5, frac(q10 * 0.5));
    float3 nA = lerp(float3(0.05, 0.90, 1.0), float3(1.0, 0.12, 0.62), sw);
    float3 nB = lerp(float3(1.0, 0.12, 0.62), float3(1.0, 0.85, 0.10), sw);
    float3 nC = lerp(float3(1.0, 0.85, 0.10), float3(0.35, 1.0, 0.40), sw);
    float dropk = step(q30, 3.5);
"""
# whole picture recoloured round the rainbow for the first four flashes after a drop, brightness kept
RAINBOW = """    float cmx = max(col.x, max(col.y, col.z));
    col = lerp(col, bc_hsv(frac(dot(c, float2(1.1, 0.6)) - q11 * 0.35), 0.85, cmx), dropk * 0.85);
"""


# ================================================================= 11 Causeway Slogans
# The causeway x the slogan presets (Slogan Stack, Hazard Halo, Slogan Wormhole). Scenes: the wall face on, the
# approved slogans going past as a marquee in lit LEDs over the rings of light; flying low over the causeway at
# sunset (the striped sun from Salmon of Knowledge), the near columns on the kick, the middle ones on the snare
# and the far ones on the hats; the causeway rolled into a tunnel with a speaker at the
# far end; and a turning kaleidoscope of the wall with a slogan across the middle.
# kick: the cones pump, a white ring runs out. snare: the middle columns. hats: the far columns. drop: rainbow.
@preset("11 Causeway Slogans", nmodes=4, every=12, init=["cw=0; kr=0;"],
        frame=["cw=cw+(0.35+0.6*energy+2.0*flash+3.0*drop)*dt; kr=kr+(0.2+2.0*flash)*dt; q31=cw; q18=kr;"])
def p11c():
    warp = H_SLOGANS + H_HASH + H_HSV + H_ROT + CAUSE + """shader_body
{
""" + C0 + MODEW(4) + INKS + """    float wi = floor(q10 * 0.25) + floor(q12 * 30.0);
    float2 c0 = bc_rot(c, 0.05 * sin(q18 * 0.35));
    float4 h0 = bc_hexc(c0 * 56.0);
    float2 k0 = h0.zw / 56.0;
    float u0 = (k0.x + q31 * 0.12) / 1.3;
    float i0 = wi + floor(u0);
    float sl0 = step(0.45, bc_slogans(float2(frac(u0) - 0.5, k0.y / 0.325), i0 - NSLOG * floor(i0 / NSLOG)));
    float3 s0 = bc_wall(c0, h0, nC * sl0, nA, nB, 8.0, length(c0));
    float hz = -0.06;
    float fy = max(c.y - hz, 0.0015);
    float zd = 0.32 / fy;
    float2 gp = float2(c.x * zd, zd + q31 * 0.9);
    float4 h1 = bc_hexc(gp * 9.0);
    float2 k1 = h1.zw / 9.0;
    float zc = k1.y - q31 * 0.9;
    float band = q1 * smoothstep(2.6, 1.4, zc) + q19 * smoothstep(1.4, 2.6, zc) * smoothstep(5.0, 3.8, zc) + q21 * smoothstep(3.8, 5.0, zc);
    float hit = band * step(0.55, bc_hash(h1.zw + float2(3.0, q20)));
    float lv1 = pow(sin(k1.y * 2.2 - q4 * 5.0) * 0.5 + 0.5, 3.0) * 0.45 + hit * 0.6;
    float3 s1 = bc_column(h1.xy, h1.zw, lv1, lerp(nA, nC, saturate(hit * 2.0)), nB, zc * 0.1);
    s1 = lerp(nA * 0.08 * (0.6 + 0.4 * q3), s1, smoothstep(9.0, 3.5, zc));
    float2 sv = c - float2(0.0, hz);
    float sd = length(sv);
    float3 sky = lerp(float3(0.20, 0.03, 0.25), float3(0.02, 0.01, 0.06), saturate((hz - c.y) * 3.5));
    float sun = smoothstep(0.205, 0.200, sd) * step(0.30, frac(sv.y * 18.0 - q11 * 0.3) + smoothstep(-0.03, -0.16, sv.y));
    sky = lerp(sky, nB * 0.85, sun);
    s1 = lerp(sky, s1, step(hz, c.y));
    float rr = length(c) + 0.0001;
    float aa = atan2(c.y, c.x) + q18 * 0.15;
    float4 h2 = bc_hexc(float2(aa * 3.8197186, -log(rr) * 3.5 + q31 * 1.3));
    float lv2 = pow(sin(h2.w * 1.4 - q4 * 7.0) * 0.5 + 0.5, 2.0) * 0.7 + q1 * 0.8 * step(abs(frac(h2.z / 6.0 + 0.0833) - 0.5), 0.09) + q19 * 0.6 * step(abs(frac(h2.w / 5.196 - q31 * 0.2) - 0.5), 0.10);
    float3 s2 = bc_column(h2.xy, h2.zw, saturate(lv2), nA, nB, rr) * smoothstep(0.0, 0.14, rr);
    float cr = rr / (0.11 + 0.012 * q1);
    float spk = saturate(smoothstep(0.06, 0.0, abs(cr - (0.45 + 0.12 * q1))) + smoothstep(0.05, 0.0, abs(cr - 0.85)) * 0.7 + smoothstep(0.18, 0.0, cr));
    s2 = lerp(s2, nB * (0.5 + 0.6 * q1), spk * step(cr, 1.0));
    float ka = atan2(c.y, c.x) + q18 * 0.2;
    float ks = floor(ka / 1.0471976);
    float ka2 = ka - 1.0471976 * (ks + 0.5);
    float2 kc = float2(cos(ka2), sin(ka2)) * length(c);
    float4 h3 = bc_hexc(kc * 11.0 + float2(q31 * 0.8, 0.0));
    float rk = length((h3.zw - float2(q31 * 0.8, 0.0)) / 11.0);
    float lv3 = pow(sin(rk * 20.0 - q4 * 8.0) * 0.5 + 0.5, 2.0) * 0.8;
    float3 s3 = bc_column(h3.xy, h3.zw, lv3, lerp(nA, nC, step(0.5, frac(ks * 0.5))), nB, length(c));
    float4 h3b = bc_hexc(c * 62.0);
    float2 kb = h3b.zw / 62.0;
    float iw = wi - NSLOG * floor(wi / NSLOG);
    float sl3 = step(0.45, bc_slogans(kb / float2(0.90, 0.225), iw));
    float plate = step(abs(c.y), 0.078) * step(abs(c.x), 0.47);
    s3 = lerp(s3, bc_wall(c, h3b, nC * sl3, nA, nB, 8.0, length(c)), plate);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + RAINBOW + """    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


# ================================================================= 15 Causeway Errortext
# The causeway x Errortext (the teletext presets). The pages shown on the LED wall, one small hexagon to a teletext
# pixel or block. Scenes: the ERRORTEXT block logo; the news headlines going past as the camera pans along each
# line; the weather map of Ireland with rain rings travelling across it and lightning on the snare; and the
# subtitles for the tune, a new caption on every fourth snare. Between the lit LEDs the causeway carries on.
# kick: the cones pump, a white ring runs out. snare: a new caption, lightning on the map. drop: rainbow.
H_TTXPX = """float3 bc_ttxpx(float pg, float2 px)
{
    float row = floor(pg / 4.0 + 0.001);
    float col = pg - row * 4.0;
    float inb = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    float2 q = clamp(px, float2(0.5, 0.5), float2(239.5, 249.5));
    float3 t = tex2D(sampler_pc_bc_ttx, float2((col * 240.0 + q.x) / 960.0, (row * 250.0 + q.y) / 750.0)).xyz * inb;
    float mx = max(t.x, max(t.y, t.z));
    float fl = step(abs(mx - 0.784), 0.03) * step(0.5, frac(q11 * 1.5));
    return t / max(mx, 0.01) * step(0.1, mx) * (1.0 - fl) * step(0.12, abs(mx - 0.235));
}
"""


@preset("15 Causeway Errortext", nmodes=4, every=12, init=["cw=0;"],
        frame=["cw=cw+(0.5+0.8*energy+1.5*flash+2.0*drop)*dt; q31=cw;"])
def p15c():
    warp = H_TTXS + H_HASH + H_HSV + H_ROT + CAUSE + H_TTXPX + """shader_body
{
""" + C0 + MODEW(4) + INKS + """    float4 h0 = bc_hexc(c * 72.0);
    float2 k0 = h0.zw / 72.0;
    float2 lp0 = float2(k0.x * 236.0 + 117.0, k0.y * 236.0 + 28.5);
    float3 led0 = bc_ttxpx(0.0, lp0) * step(10.0, lp0.y) * step(lp0.y, 47.0);
    float3 s0 = bc_wall(c, h0, led0, nA, nB, 8.0, length(c));
    float4 h1 = bc_hexc(c * 80.0);
    float2 k1 = h1.zw / 80.0;
    float hl = floor(q31 / 9.0);
    float hrow = 4.0 + 3.0 * (hl - 6.0 * floor(hl / 6.0));
    float pan = -12.0 + frac(q31 / 9.0) * 260.0;
    float3 led1 = bc_ttxpx(1.0, float2(k1.x * 96.0 + pan, k1.y * 96.0 + hrow * 10.0 + 10.0));
    float3 s1 = bc_wall(c, h1, led1, nA, nB, 6.0, length(c));
    float4 h2 = bc_hexc(c * 55.0);
    float2 k2 = h2.zw / 55.0;
    float2 mp = float2(k2.x * 330.0 + 42.0, k2.y * 330.0 + 125.0);
    float3 led2 = bc_ttxpx(2.0, mp) * step(mp.x, 86.0);
    float isl = step(0.5, led2.y) * step(led2.x, 0.5);
    float rg = length(mp - float2(40.0 + 20.0 * sin(q31 * 0.3), 120.0));
    float rain = pow(sin(rg * 0.22 - q4 * 6.0) * 0.5 + 0.5, 6.0);
    led2 = lerp(led2, float3(0.25, 0.55, 1.0), rain * isl * 0.85);
    float2 bolt = float2(15.0 + 55.0 * frac(q27 * 3.7), 60.0 + 130.0 * frac(q27 * 7.1));
    led2 = lerp(led2, float3(1.0, 1.0, 0.6), step(length(mp - bolt), 9.0) * step(0.3, q19) * isl);
    float3 s2 = bc_wall(c, h2, led2, nA, nB, 7.0, length(c));
    float4 h3 = bc_hexc(c * 140.0);
    float2 k3 = h3.zw / 140.0;
    float ci = floor(q20 * 0.25) + floor(q12 * 24.0);
    ci = ci - 24.0 * floor(ci / 24.0);
    float cpg = 8.0 + step(11.5, ci);
    float crow = (ci - 12.0 * step(11.5, ci)) * 2.0;
    float2 cp3 = float2(k3.x * 210.0 + 120.0, k3.y * 210.0 + crow * 10.0 + 10.0);
    float3 led3 = bc_ttxpx(cpg, cp3) * step(crow * 10.0, cp3.y) * step(cp3.y, crow * 10.0 + 20.0);
    float3 s3 = bc_wall(c, h3, led3, nA, nB, 8.0, length(c));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + RAINBOW + """    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


# ================================================================= 109 Causeway Puca
# The causeway x Puca Morph (the shapeshifter). The eight animals traced from photographs (bc_puca: hare, stag,
# raven, swan, owl, ram, black horse, wild goat) shown on the LED wall in three inks by their own tones. Scenes: one
# big animal, turning into the next every fourth flash, column by column at random; three of them running across
# the causeway; one at the far end of the causeway tunnel; and a turning kaleidoscope of the animal.
# kick: the cones pump, a white ring runs out, the runners bound. drop: rainbow.
H_PUCA = atlas_fn("puca", 4, 2)
PUCA = """float3 bc_beast(float2 p, float k, float3 i1, float3 i2, float3 i3)
{
    float fl = 1.0 - 2.0 * step(0.5, PUCA_FLIP);
    float v = bc_puca(float2(p.x * fl, p.y), k);
    float t = saturate((v - 0.25) / 0.75);
    return step(0.15, v) * lerp(lerp(i3 * 0.55, i1, step(0.36, t)), i2, step(0.68, t));
}
"""
# which cells face left (1) and need flipping so every animal faces right
PUCA_LEFT = [0, 0, 0, 0, 0, 0, 0, 0]


def puca_flip():
    terms = " + ".join("%d.0 * step(abs(k - %d.0), 0.5)" % (f, i) for i, f in enumerate(PUCA_LEFT) if f)
    return "(" + (terms or "0.0") + ")"


@preset("109 Causeway Puca", nmodes=4, every=12, init=["cw=0; lan=0; at=0;"],
        frame=["cw=cw+(0.35+0.6*energy+1.5*flash+3.0*drop)*dt; q31=cw;",
               "an=floor(scount/4); at=if(equal(an,lan),at,time); lan=an; q32=min(1,(time-at)/0.8); q13=an;"])
def p109c():
    warp = H_PUCA + H_HASH + H_HSV + H_ROT + CAUSE + PUCA.replace("PUCA_FLIP", puca_flip()) + """shader_body
{
""" + C0 + MODEW(4) + INKS + """    float k1 = q13 + floor(q12 * 8.0);
    k1 = k1 - 8.0 * floor(k1 / 8.0);
    float k0 = k1 - 1.0 + 8.0 * step(k1, 0.5);
    float4 h0 = bc_hexc(c * 70.0);
    float2 e0 = (h0.zw / 70.0 - float2(0.0, -0.015)) / 0.56;
    float nw = step(bc_hash(h0.zw + float2(7.0, 3.0)), q32);
    float3 led0 = lerp(bc_beast(e0, k0, nA, nC, nB), bc_beast(e0, k1, nA, nC, nB), nw);
    float3 s0 = bc_wall(c, h0, led0, nA, nB, 7.0, length(c));
    float4 h1 = bc_hexc(c * 80.0);
    float2 kc1 = h1.zw / 80.0;
    float3 led1 = float3(0.0, 0.0, 0.0);
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float sz = 0.22 + 0.07 * fi;
        float run = q31 * (0.10 + 0.03 * fi) + fi * 0.37;
        float x = -0.78 + frac(run) * 1.56;
        float ak = floor(run) * 3.0 + fi * 2.0 + k1;
        ak = ak - 8.0 * floor(ak / 8.0);
        float bound = abs(sin(q31 * (3.0 + fi))) * 0.03 + q1 * 0.02;
        float3 b = bc_beast((kc1 - float2(x, 0.16 - sz * 0.42 - bound)) / sz, ak, lerp(nA, nC, step(1.5, fi)), nC, nB);
        led1 = lerp(led1, b, step(0.01, max(b.x, max(b.y, b.z))));
        fi += 1.0;
    }
    led1 = lerp(led1, nB * 0.35 * (0.5 + 0.5 * q1), step(0.175, kc1.y) * step(kc1.y, 0.19));
    float3 s1 = bc_wall(c, h1, led1, nA, nB, 7.0, length(c));
    float rr = length(c) + 0.0001;
    float aa = atan2(c.y, c.x) + q31 * 0.05;
    float4 h2 = bc_hexc(float2(aa * 3.8197186, -log(rr) * 3.5 + q31 * 1.3));
    float lv2 = pow(sin(h2.w * 1.4 - q4 * 7.0) * 0.5 + 0.5, 2.0) * 0.7 + q1 * 0.8 * step(abs(frac(h2.z / 6.0 + 0.0833) - 0.5), 0.09);
    float3 s2 = bc_column(h2.xy, h2.zw, saturate(lv2), nA, nB, rr) * smoothstep(0.10, 0.22, rr);
    float4 h2b = bc_hexc(c * 100.0);
    float3 led2 = bc_beast((h2b.zw / 100.0) / (0.30 + 0.03 * q1), k1, nA, nC, nB);
    s2 = lerp(s2, bc_wall(c, h2b, led2, nA, nB, 14.0, rr), smoothstep(0.20, 0.14, rr));
    float ka = atan2(c.y, c.x) + q31 * 0.08;
    float ks = floor(ka / 1.0471976);
    float ka2 = ka - 1.0471976 * (ks + 0.5);
    float2 kf = float2(cos(ka2), sin(ka2)) * length(c);
    float4 h3 = bc_hexc(kf * 70.0);
    float2 kk = h3.zw / 70.0;
    float3 led3 = bc_beast(bc_rot(kk - float2(0.33, 0.0), 1.5708) / 0.26, k1, nA, nC, nB);
    led3 = lerp(led3, bc_beast(kk / 0.20, k0, nC, nA, nB), step(length(kk), 0.11));
    float3 s3 = bc_wall(kf, h3, led3, nA, nB, 7.0, length(c));
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + RAINBOW + """    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

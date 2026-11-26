"""Bog Couture: two more Causeway Puca presets (26 Nov 2026 evening review, Benji: "Causeway puca is lit, more
variants !!!"; "Puca stampede ... I love this, it's mental"). They take numbers freed by cut presets (12, 14).

The look is 109 Causeway Puca's (build_presets8.py): the tops of the basalt columns as an LED wall, every column a
panel of small LED hexagons, the animals cut out of photographs (photo_beasts.py) lit in the small ones, three inks
by the photograph's own tones, a bright rim and a border of unlit LEDs so each animal reads against the causeway.

Same scene machinery as Vols. 7 and 8 (build_presets6.py). Run with part of a preset's name to build just that one;
BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGANS
from photo_beasts import H_BEAST
from build_presets8 import CAUSE, INKS, RAINBOW, cpuca

V7.PRESETS.clear()                    # this file builds only its own presets

# every fourth snare a new animal (q13), and q32 runs 0..1 over 0.8 s after it for the column-by-column change
FRAME_PUCA = ["cw=cw+(0.35+0.6*energy+1.5*flash+3.0*drop)*dt; q31=cw;",
              "an=floor(scount/4); at=if(equal(an,lan),at,time); lan=an; q32=min(1,(time-at)/0.8); q13=an;"]
KS = """    float k1 = q13 + floor(q12 * 16.0);
    k1 = k1 - 16.0 * floor(k1 / 16.0);
    float k0 = k1 - 1.0 + 16.0 * step(k1, 0.5);
"""
# an LED layer laid over something that is not the wall: lit LEDs as dots, a dark border round the animals
LEDOVER = """float3 bc_ledover(float3 under, float4 h, float3 led, float hal)
{
    float lit = step(0.02, max(led.x, max(led.y, led.z)));
    float dotm = smoothstep(0.47, 0.36, bc_hexd(h.xy));
    return lerp(under * (1.0 - 0.85 * hal), led * (0.30 + 0.70 * dotm), lit);
}
"""


# ================================================================= 12 Causeway Stampede
# 109 Causeway Puca x 41 Puca Stampede. Scenes: the herd pouring out of the causeway tunnel at you, rings of five
# animals growing as they come; the herd galloping along the causeway in three lanes under a marquee of the approved
# slogans in big LEDs; flying low over the columns at sunset with birds crossing the sun (raven, swan, owl, eagle);
# and six animals running round a pumping speaker, the ring changing column by column every fourth snare.
# kick: the cones pump, a white ring runs out, the herd lurches. snare: the near columns. hats: the far ones. drop: rainbow.
@preset("12 Causeway Stampede", nmodes=4, every=12, init=["cw=0; lan=0; at=0;"], frame=FRAME_PUCA)
def p12():
    warp = H_SLOGANS + H_BEAST + H_HASH + H_HSV + H_ROT + CAUSE + cpuca() + LEDOVER + """shader_body
{
""" + C0 + MODEW(4) + INKS + KS + """    float rr = length(c) + 0.0001;
    float th = atan2(c.y, c.x);
    float4 ht = bc_hexc(float2(th * 3.8197186, -log(rr) * 3.5 + q31 * 1.3));
    float lvt = pow(sin(ht.w * 1.4 - q4 * 7.0) * 0.5 + 0.5, 2.0) * 0.5 + q1 * 0.45 * step(abs(frac(ht.z / 6.0 + 0.0833) - 0.5), 0.09);
    float3 s0 = bc_column(ht.xy, ht.zw, saturate(lvt), nA, nB, rr) * smoothstep(0.02, 0.14, rr);
    float4 hl = bc_hexc(c * 100.0);
    float2 kl = hl.zw / 100.0;
    float kr = length(kl) + 0.0001;
    float ka = atan2(kl.y, kl.x) * 0.1591549 + 0.5;
    float3 led0 = float3(0.0, 0.0, 0.0);
    float hal0 = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float pr = q31 * 0.30 + fi * 0.3333;
        float ph = frac(pr);
        float sc = 0.06 + ph * ph * 0.46;
        float seg = (frac((ka + fi * 0.37 + q31 * 0.02 * (fi - 1.0)) * 5.0) - 0.5) * 1.2566;
        float2 lp = float2(kr * sin(seg), 0.03 + ph * ph * 0.40 - kr * cos(seg)) / sc;
        float ak = floor(bc_hash(float2(floor(pr), fi)) * 15.99);
        float3 b = bc_cbeast(lp, ak, lerp(nA, nC, step(0.5, fi) * step(fi, 1.5)), nC, nB) * smoothstep(0.0, 0.18, ph) * smoothstep(1.0, 0.88, ph);
        float bl = step(0.02, max(b.x, max(b.y, b.z)));
        hal0 = max(hal0 * (1.0 - bl), bc_chalo(lp, ak) * smoothstep(0.0, 0.18, ph));
        led0 = lerp(led0, b, bl);
        fi += 1.0;
    }
    s0 = bc_ledover(s0, hl, led0, hal0);
    float4 h1 = bc_hexc(c * 96.0);
    float2 kc1 = h1.zw / 96.0;
    float3 led1 = float3(0.0, 0.0, 0.0);
    float hal1 = 0.0;
    float ln = 2.0;
    for (int j = 0; j < 3; j++)
    {
        float sz = 0.36 - 0.08 * ln;
        float gy = 0.215 - 0.055 * ln;
        float tt = 0.0;
        for (int t = 0; t < 2; t++)
        {
            float run = q31 * (0.075 - 0.012 * ln) + ln * 0.29 + tt * 0.5;
            float x = -0.80 + frac(run) * 1.60;
            float ak = floor(bc_hash(float2(floor(run), ln * 3.0 + tt)) * 15.99);
            float bound = abs(sin(q31 * (2.4 + ln) + tt * 1.7)) * 0.02 + q1 * 0.012;
            float2 bp = (kc1 - float2(x, gy - sz * 0.46 - bound)) / sz;
            float3 b = bc_cbeast(bp, ak, lerp(nA, nC, step(0.5, ln) * step(ln, 1.5)), nC, nB) * (1.0 - 0.22 * ln);
            float bl = step(0.02, max(b.x, max(b.y, b.z)));
            hal1 = max(hal1 * (1.0 - bl), bc_chalo(bp, ak));
            led1 = lerp(led1, b, bl);
            tt += 1.0;
        }
        ln -= 1.0;
    }
    float u1 = (kc1.x + q31 * 0.11) / 0.76;
    float iw = floor(q10 * 0.25) + floor(q12 * 30.0) + floor(u1);
    float sl1 = step(0.45, bc_slogans(float2(frac(u1) - 0.5, (kc1.y + 0.178) / 0.19), iw - NSLOG * floor(iw / NSLOG))) * step(kc1.y, -0.08);
    led1 = lerp(led1, lerp(nC, float3(1.0, 1.0, 1.0), 0.35), sl1);
    float3 s1 = bc_cwall(c, h1, led1, max(hal1, step(kc1.y, -0.08) * smoothstep(-0.29, -0.27, kc1.y) * 0.85), nA, nB, 7.0);
    float hz = -0.04;
    float fy = max(c.y - hz, 0.0015);
    float zd = 0.32 / fy;
    float2 gp = float2(c.x * zd, zd + q31 * 0.9);
    float4 hg = bc_hexc(gp * 9.0);
    float2 kg = hg.zw / 9.0;
    float zc = kg.y - q31 * 0.9;
    float band = q1 * smoothstep(2.6, 1.4, zc) + q19 * smoothstep(1.4, 2.6, zc) * smoothstep(5.0, 3.8, zc) + q21 * smoothstep(3.8, 5.0, zc);
    float hit = band * step(0.55, bc_hash(hg.zw + float2(3.0, q20)));
    float lvg = pow(sin(kg.y * 2.2 - q4 * 5.0) * 0.5 + 0.5, 3.0) * 0.45 + hit * 0.6;
    float3 s2 = bc_column(hg.xy, hg.zw, lvg, lerp(nA, nC, saturate(hit * 2.0)), nB, zc * 0.1);
    s2 = lerp(nA * 0.08 * (0.6 + 0.4 * q3), s2, smoothstep(9.0, 3.5, zc));
    float2 sv = c - float2(0.0, hz);
    float3 sky = lerp(float3(0.20, 0.03, 0.25), float3(0.02, 0.01, 0.06), saturate((hz - c.y) * 3.5));
    float sun = smoothstep(0.185, 0.180, length(sv)) * step(0.30, frac(sv.y * 18.0 - q11 * 0.3) + smoothstep(-0.03, -0.16, sv.y));
    sky = lerp(sky, nB * 0.85, sun);
    float4 hb = bc_hexc(c * 110.0);
    float2 kb = hb.zw / 110.0;
    float3 ledb = float3(0.0, 0.0, 0.0);
    float halb = 0.0;
    float bi = 0.0;
    for (int b2 = 0; b2 < 3; b2++)
    {
        float fl = q31 * (0.05 + 0.012 * bi) + bi * 0.37;
        float bx = -0.78 + frac(fl) * 1.56;
        float bk = lerp(lerp(2.0, 3.0, step(0.5, bi)), 9.0, step(1.5, bi));
        bk = lerp(bk, 4.0, step(0.5, frac(floor(fl) * 0.5)) * step(bi, 0.5));
        float bsz = 0.20 + 0.05 * bi;
        float2 bp = (kb - float2(bx, -0.19 + 0.05 * bi + 0.02 * sin(q31 * 1.7 + bi * 2.0) - 0.008 * q1)) / bsz;
        float3 b = bc_cbeast(bp, bk, lerp(nC, nA, step(0.5, bi)), nC, nB);
        float bl = step(0.02, max(b.x, max(b.y, b.z)));
        halb = max(halb * (1.0 - bl), bc_chalo(bp, bk));
        ledb = lerp(ledb, b, bl);
        bi += 1.0;
    }
    sky = bc_ledover(sky, hb, ledb * step(kb.y, hz - 0.004), halb * step(c.y, hz));
    s2 = lerp(sky, s2, step(hz, c.y));
    float4 h3 = bc_hexc(c * 110.0);
    float2 k3 = bc_rot(h3.zw / 110.0, q31 * 0.06);
    float r3 = length(k3) + 0.0001;
    float a3 = atan2(k3.y, k3.x);
    float sec = floor(a3 / 1.0471976 + 0.5);
    float da = a3 - sec * 1.0471976;
    float2 lp3 = float2(r3 * sin(da), 0.180 - r3 * cos(da)) / 0.205;
    float s0k = sec * 5.0 + k1;
    float s1k = sec * 5.0 + k0;
    s0k = s0k - 16.0 * floor(s0k / 16.0);
    s1k = s1k - 16.0 * floor(s1k / 16.0);
    float nw3 = step(bc_hash(h3.zw + float2(5.0, 1.0)), q32);
    float3 led3 = lerp(bc_cbeast(lp3, s1k, nA, nC, nB), bc_cbeast(lp3, s0k, nA, nC, nB), nw3);
    float hal3 = lerp(bc_chalo(lp3, s1k), bc_chalo(lp3, s0k), nw3);
    float cr = length(c) / (0.075 + 0.010 * q1);
    float spk = saturate(smoothstep(0.06, 0.0, abs(cr - (0.45 + 0.12 * q1))) + smoothstep(0.05, 0.0, abs(cr - 0.85)) * 0.7 + smoothstep(0.18, 0.0, cr));
    led3 = lerp(led3, nB * (0.5 + 0.6 * q1), spk * step(cr, 1.0));
    float3 s3 = bc_cwall(c, h3, led3, hal3, nA, nB, 7.0);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + RAINBOW + """    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


# ================================================================= 14 Causeway Chase
# 109 Causeway Puca, the animals after each other. Every fourth snare a new pair: the wolfhound after the hare,
# the fox after the cockerel, the eagle after the salmon, the cat after the raven. Scenes: the chase across the
# causeway, the hunted one jinking on the snare; a duel, two animals face to face changing in turn on the snare
# with an approved slogan in big LEDs between them; one animal huge, its outline running out across the wall in
# rings of light on the kick; and the chase going round and round the mouth of the causeway tunnel.
# kick: the cones pump, a white ring runs out, the rings of light. snare: the jink, the duel. drop: rainbow.
PAIR = """    float pr = q13 + floor(q12 * 4.0);
    pr = pr - 4.0 * floor(pr / 4.0);
    float hunter = lerp(lerp(12.0, 8.0, step(0.5, pr)), lerp(9.0, 10.0, step(2.5, pr)), step(1.5, pr));
    float hunted = lerp(lerp(0.0, 15.0, step(0.5, pr)), lerp(11.0, 2.0, step(2.5, pr)), step(1.5, pr));
"""


@preset("14 Causeway Chase", nmodes=4, every=12, init=["cw=0; lan=0; at=0; jk=0;"],
        frame=FRAME_PUCA + ["jk=max(jk-dt*2.2,0); jk=if(above(q19,0.6),1,jk); q17=jk;"])
def p14():
    warp = H_SLOGANS + H_BEAST + H_HASH + H_HSV + H_ROT + CAUSE + cpuca() + LEDOVER + """shader_body
{
""" + C0 + MODEW(4) + INKS + KS + PAIR + """    float jump = sin(3.14159 * q17) * 0.07;
    float4 h0 = bc_hexc(c * 96.0);
    float2 k0p = h0.zw / 96.0;
    float run = q31 * 0.085;
    float hx = -0.95 + frac(run) * 2.10;
    float2 pa = (k0p - float2(hx, 0.17 - 0.40 * 0.46 - abs(sin(q31 * 2.3)) * 0.02)) / 0.40;
    float2 pb = (k0p - float2(hx + 0.50, 0.17 - 0.30 * 0.46 - abs(sin(q31 * 3.1)) * 0.03 - jump)) / 0.30;
    float3 la = bc_cbeast(pa, hunter, nA, nC, nB);
    float3 lb = bc_cbeast(pb, hunted, nC, nA, nB);
    float lbl = step(0.02, max(lb.x, max(lb.y, lb.z)));
    float3 led0 = lerp(la, lb, lbl);
    float hal0 = max(bc_chalo(pa, hunter), bc_chalo(pb, hunted));
    float gnd = step(0.178, k0p.y) * step(k0p.y, 0.19) * step(max(led0.x, max(led0.y, led0.z)), 0.01);
    led0 = lerp(led0, nB * 0.35 * (0.5 + 0.5 * q1), gnd);
    float3 s0 = bc_cwall(c, h0, led0, hal0 * (1.0 - gnd), nA, nB, 7.0);
    float4 h1 = bc_hexc(c * 96.0);
    float2 k1p = h1.zw / 96.0;
    float dl = floor((q20 + 1.0) * 0.5) * 3.0 + floor(q12 * 16.0);
    float dr = floor(q20 * 0.5) * 3.0 + floor(q12 * 16.0) + 7.0;
    dl = dl - 16.0 * floor(dl / 16.0);
    dr = dr - 16.0 * floor(dr / 16.0);
    float side = step(0.0, k1p.x);
    float dk = lerp(dl, dr, side);
    float2 e1 = (float2(abs(k1p.x), k1p.y) - float2(0.255, -0.055)) / 0.37 * float2(-1.0, 1.0);
    float fresh = step(0.5, abs(side - step(0.5, frac(q20 * 0.5)))) * q19;
    float3 led1 = bc_cbeast(e1, dk, lerp(nA, nC, side), nC, nB);
    led1 = lerp(led1, lerp(led1, float3(1.0, 1.0, 1.0), 0.6), fresh * step(0.02, max(led1.x, max(led1.y, led1.z))));
    float hal1 = bc_chalo(e1, dk);
    float iw = floor(q10 * 0.25) + floor(q12 * 30.0);
    iw = iw - NSLOG * floor(iw / NSLOG);
    float sl1 = step(0.45, bc_slogans((k1p - float2(0.0, 0.205)) / float2(0.80, 0.20), iw));
    led1 = lerp(led1, lerp(nB, float3(1.0, 1.0, 1.0), 0.30), sl1);
    hal1 = max(hal1, step(0.115, k1p.y) * 0.85);
    float3 s1 = bc_cwall(c, h1, led1, hal1, nA, nB, 7.0);
    float4 h2 = bc_hexc(c * 96.0);
    float2 e2 = (h2.zw / 96.0) / 0.52;
    float nw2 = step(bc_hash(h2.zw + float2(2.0, 8.0)), q32);
    float bk0 = hunter;
    float bk1 = hunted;
    float d2 = lerp(bc_bsdf(e2, bk0), bc_bsdf(e2, bk1), nw2);
    float3 led2 = lerp(bc_cbeast(e2, bk0, nA, nC, nB), bc_cbeast(e2, bk1, nA, nC, nB), nw2);
    float rings = step(0.80, frac(d2 * 9.0 + q4 * 0.9)) * step(d2, 0.40) * step(0.01, d2);
    float rcol = step(0.5, frac(floor(d2 * 9.0 + q4 * 0.9) * 0.5));
    led2 = lerp(led2, lerp(nA, nC, rcol) * (0.55 + 0.45 * q1), rings * step(max(led2.x, max(led2.y, led2.z)), 0.02));
    float3 s2 = bc_cwall(c, h2, led2, bc_chalo(e2, lerp(bk0, bk1, nw2)) * (1.0 - rings), nA, nB, 7.0);
    float rr = length(c) + 0.0001;
    float th = atan2(c.y, c.x) - q31 * 0.08;
    float4 ht = bc_hexc(float2(th * 3.8197186, -log(rr) * 3.5 + q31 * 1.1));
    float lvt = pow(sin(ht.w * 1.4 - q4 * 7.0) * 0.5 + 0.5, 2.0) * 0.6 + q1 * 0.7 * step(abs(frac(ht.z / 6.0 + 0.0833) - 0.5), 0.09);
    float3 s3 = bc_column(ht.xy, ht.zw, saturate(lvt), nA, nB, rr) * smoothstep(0.03, 0.14, rr);
    float4 h3 = bc_hexc(c * 100.0);
    float2 k3 = h3.zw / 100.0;
    float r3 = length(k3) + 0.0001;
    float a3 = atan2(k3.y, k3.x) + q31 * 0.45;
    float3 led3 = float3(0.0, 0.0, 0.0);
    float hal3 = 0.0;
    float wi = 0.0;
    for (int w = 0; w < 2; w++)
    {
        float aw = a3 + wi * 1.9;
        float da = aw - 6.2831853 * floor(aw / 6.2831853 + 0.5);
        float wsz = lerp(0.25, 0.20, wi);
        float2 lp = float2(r3 * sin(da), 0.165 - r3 * cos(da) - wi * jump * 0.5) / wsz * float2(-1.0, 1.0);
        float wk = lerp(hunter, hunted, wi);
        float3 b = bc_cbeast(lp, wk, lerp(nA, nC, wi), nC, nB);
        float bl = step(0.02, max(b.x, max(b.y, b.z)));
        hal3 = max(hal3 * (1.0 - bl), bc_chalo(lp, wk));
        led3 = lerp(led3, b, bl);
        wi += 1.0;
    }
    s3 = bc_ledover(s3, h3, led3, hal3);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
""" + RAINBOW + """    ret = col;
}
"""
    return warp, comp_k(0.55, 0.5, 0.05)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

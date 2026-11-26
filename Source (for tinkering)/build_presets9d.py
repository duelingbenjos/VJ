"""Bog Couture: variants of the Celtic geometry favourites (26 Nov 2026 evening review). Benji: Knotwork Wormhole
"is cool can we get more variants"; Flower of Life Pressure "is cool, more variants, do more with it"; HUD Ceili "is
cool - riff on this and work in some Celtic designs - again trace, geometro"; Aran Hypercolour "needs more
variations & work". The party's theme is a deck of cards, so one wormhole is lined with Celtic card backs.

New presets take numbers freed by the cuts (61, 71, 74, 75, 81, 82) and 115.

Same scene machinery as Vols. 7 and 8 (build_presets6.py): modes() moves to another scene every dozen or so capped
flashes and on every drop; MODEW(n) gives each scene's weight. Run with part of a preset's name to build just that
one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k.

Artwork: bc_celtline (4 x 2 cells of 512 px) holds real Celtic designs traced from public-domain sources, as line
masks (0 background, 1 the drawn line): see the table at H_CELTLINE. bc_celtsdf is the same eight designs as distance
fields (4 x 4 cells of 256 px, cells 0-7; 0.5 on the edge, more inside), for neon outlines that stay sharp at any size.
bc_sdf_cards (make_sdf.swift cards): 0-3 spade, heart, diamond, club; 4 a blank card; 5-8 A K Q J."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGANS, H_KNOT, atlas_fn
from build_presets3 import sdf_fn

V7.PRESETS.clear()                    # this file builds only its own presets

# Real Celtic designs, traced from J. Romilly Allen's drawings in "Celtic Art in Pagan and Christian Times" (1904,
# public domain): 0 the triple spiral at Newgrange, 1 a spiral roundel with a key-pattern border from the Book of
# Kells, 2 and 3 spiral roundels, 4 spiral ornament from an illuminated manuscript, 5 interlace from a cross shaft,
# 6 a high cross, 7 the spiral slab at the entrance to Newgrange. bc_celtline: line masks (1 = the drawn line).
# bc_celtsdf: the same as distance fields (0.5 on the edge of the line, more inside).
H_CELTLINE = atlas_fn("celtline", 4, 2)
H_CELTSDF = atlas_fn("celtsdf", 4, 4)

H_CARDS = sdf_fn("cards")             # bc_cards(p, idx): distance field, 0.5 on the edge
H_CSDF = sdf_fn("celtic")             # bc_celtic(p, idx): the drawn Celtic symbols as distance fields (0 triskele)
H_RBOX = """float bc_rbox(float2 p, float2 b, float r)
{
    float2 d = abs(p) - b + float2(r, r);
    return length(max(d, float2(0.0, 0.0))) + min(max(d.x, d.y), 0.0) - r;
}
"""


# ================================================================= 61 Knotwork Deck
# Knotwork Wormhole x the deck of cards. The tunnel is lined with playing cards: Celtic card backs (bone border,
# knotwork in one ink, a triskele in the oval) and faces (a big pip, the corner index). Half the cards show their
# backs and half their faces, in a chequer, so the screen keeps the same brightness as they turn. Scenes: the
# tunnel; the tunnel twisted into a spiral, dealt into the vortex; the tunnel unrolled flat into a wall of cards
# doing a card stunt; and a six-fold kaleidoscope of the tunnel. An Ace spins at the far end.
# flash (capped): a wave of cards turning over runs away down the tunnel (across the wall). kick: a white ring runs
# down, the cards pump. snare: a sheen across one ring of cards. hats: corner glints. drop: a new ink for the backs,
# rainbow pips, and the speed surges.
@preset("61 Knotwork Deck", nmodes=4, every=12, init=["kd=0; ls=0; sp=0;"],
        frame=["kd=kd+(0.30+0.55*energy+1.6*flash+3.0*drop)*dt; q31=kd; ls=if(isstrobe,time,ls); q32=time-ls;",
               "sp=sp+(0.04+0.5*flash)*dt; q18=sp;"])
def p61():
    warp = H_KNOT + H_CARDS + H_CSDF + H_HASH + H_HSV + H_ROT + H_RBOX + """float4 bc_card(float2 qq, float face, float suit, float rank, float3 backA, float3 rainbow, float dropk)
{
    float3 bone = float3(0.86, 0.82, 0.70);
    float d = bc_rbox(qq, float2(0.5, 0.7), 0.09);
    float inside = smoothstep(0.015, -0.015, d);
    float kn = tex2D(sampler_fw_bc_knot, qq * 0.85 + float2(0.5, 0.5)).x;
    float strand = smoothstep(0.30, 0.70, kn);
    float3 gold = float3(1.0, 0.78, 0.30);
    float3 back = lerp(backA * 1.3, gold * (0.55 + 0.55 * kn), strand);
    back = lerp(bone, back, step(d, -0.075));
    back = lerp(back, backA * 0.5, smoothstep(0.012, 0.0, abs(d + 0.075)));
    float ell = step(length(qq / float2(0.25, 0.30)), 1.0);
    float tri = smoothstep(0.46, 0.54, bc_celtic(qq / 0.50, 0.0));
    back = lerp(back, lerp(bone, backA, tri), ell);
    float red = step(0.5, suit) * step(suit, 2.5);
    float3 ink = lerp(float3(0.07, 0.07, 0.10), float3(0.82, 0.06, 0.10), red);
    ink = lerp(ink, rainbow, dropk);
    float pip = smoothstep(0.45, 0.55, bc_cards(qq / 0.66, suit));
    float2 iq = -qq * sign(qq.y + 0.0001);
    float idx = smoothstep(0.45, 0.55, bc_cards((iq - float2(-0.34, -0.53)) / 0.21, 5.0 + rank));
    idx += smoothstep(0.45, 0.55, bc_cards((iq - float2(-0.34, -0.35)) / 0.14, suit));
    float3 ivory = float3(0.66, 0.63, 0.56);
    float3 fc = lerp(ivory, ink, saturate(pip + idx));
    fc = lerp(fc, ink * 0.6, smoothstep(0.010, 0.0, abs(d + 0.035)) * 0.6);
    float3 col = lerp(back, fc, face);
    col *= 1.0 - 0.6 * smoothstep(-0.03, 0.0, d);
    return float4(col, inside);
}
shader_body
{
""" + C0 + MODEW(4) + """    float dk = floor(q24 + 0.5);
    float di = dk - 4.0 * floor(dk / 4.0);
    float3 backA = lerp(lerp(float3(0.55, 0.03, 0.06), float3(0.05, 0.12, 0.50), step(0.5, di)), lerp(float3(0.02, 0.32, 0.14), float3(0.30, 0.04, 0.42), step(2.5, di)), step(1.5, di));
    float dropk = step(q30, 3.5);
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x);
    float af = abs(frac(a / 1.0471976 + 0.5) - 0.5) * 1.0471976 * 2.0;
    a = lerp(a, af, m3);
    float z = 0.16 / r + q31;
    float zz = z * 2.4;
    float ut = a * 2.2281692 + q18 * 1.5 + m1 * z * 2.2 + floor(zz) * 0.5;
    float2 wc = bc_rot(c, 0.06 * sin(q11 * 0.21));
    float uw = wc.x * 8.0 + 0.5 + q31 * 0.35;
    float zw = wc.y / 0.175 + 0.5;
    float u = lerp(ut, uw, m2);
    float zc = lerp(zz, zw, m2);
    float2 cell = float2(u, zc);
    float2 id = floor(cell);
    id.x = lerp(id.x - 14.0 * floor(id.x / 14.0), id.x, step(0.5, m2));
    float2 f = frac(cell) - float2(0.5, 0.5);
    float pump = 1.0 + 0.035 * q1;
    float2 qq = float2(f.x / 0.84, f.y / 0.90 * 1.4) * pump;
    float nearz = (0.32 + q31) * 2.4;
    float rel = lerp(zc - nearz, (wc.x + 0.5) * 8.0 + (wc.y + 0.28) * 5.0, m2);
    float ph = saturate((q32 * 16.0 - rel) / 1.4);
    float nside = step(0.5, frac((id.x + id.y + q10) * 0.5));
    float face = lerp(1.0 - nside, nside, step(0.5, ph));
    float sq = abs(cos(3.14159 * ph));
    qq.x = qq.x / max(sq, 0.02);
    float suit = floor(bc_hash(id + float2(3.0, dk)) * 3.999);
    float rank = floor(bc_hash(id + float2(9.0, dk)) * 3.999);
    float3 rainbow = bc_hsv(frac(id.x * 0.13 + id.y * 0.07 + q11 * 0.4), 0.9, 0.9);
    float4 cd = bc_card(qq, face, suit, rank, backA, rainbow, dropk);
    cd.w *= step(0.02, sq);
    float ring = floor(zc) - floor(nearz) - 1.0;
    float shs = floor(bc_hash(float2(q20, 5.0)) * 5.0);
    float sheen = smoothstep(0.10, 0.0, abs(qq.x * 0.8 + qq.y * 0.5 - (1.6 - 3.2 * q19))) * step(abs(ring - shs), 0.5) * q19;
    float glint = step(0.92, bc_hash(id + float2(q28, 1.0))) * q21 * smoothstep(0.10, 0.0, length(abs(qq) - float2(0.42, 0.62)));
    float3 bg = float3(0.02, 0.015, 0.035);
    float3 col = lerp(bg, cd.xyz + float3(1.0, 0.97, 0.9) * (sheen * 0.6 + glint), cd.w);
    float fog = lerp(saturate(r * 3.4) * (0.55 + 0.45 * saturate(r * 2.2)), 1.0, m2);
    col *= fog;
    float rp = 0.04 + (1.0 - q9) * 0.6;
    col += float3(1.0, 0.95, 0.8) * smoothstep(0.03, 0.0, abs(r - rp)) * q9 * 0.45 * (1.0 - m2);
    float sa = cos(q11 * 0.9 + q18 * 3.0);
    float2 ap = bc_rot(c, 0.25 * sin(q11 * 0.37)) / (0.13 * (1.0 + 0.20 * q1));
    float2 aq = float2(ap.x / (0.22 + 0.78 * abs(sa)), ap.y);
    float4 ace = bc_card(aq, step(0.0, sa), 0.0, 0.0, backA, rainbow, 0.0);
    ace.w *= 1.0 - m2;
    col = lerp(col, ace.xyz * 1.1, ace.w);
    ret = col;
}
"""
    return warp, comp_k(0.55, 0.45, 0.05)



# ---------------------------------------------------------------- the flower of life on an endless lattice
# Circles of radius 1 on every point of a triangular lattice of spacing 1 (p is in lattice units). bc_hexn finds the
# nearest lattice point; only it and its six neighbours can have a circle passing near p.
H_HEXN = """float4 bc_hexn(float2 p)
{
    float2 r = float2(1.0, 1.7320508);
    float2 h = r * 0.5;
    float2 a = p - r * floor(p / r) - h;
    float2 b = (p - h) - r * floor((p - h) / r) - h;
    float2 gv = lerp(b, a, step(dot(a, a), dot(b, b)));
    return float4(gv.x, gv.y, p.x - gv.x, p.y - gv.y);
}
"""
# x: distance to the nearest drawn circle; y: the same for circles in the newest ring only; z: how many drawn circles
# cover p (4 inside a petal, 3 in the curved triangles between); w: distance from the flower's centre to the nearest
# lattice point. Circles whose centres lie further than G from the flower's centre are not drawn; the newest ring
# (within 0.74 of G) is drawn only as far round as prog (0..1), so it draws itself like a compass.
H_FOL7 = H_HEXN + """float4 bc_fol7(float2 p, float G, float prog)
{
    float4 h = bc_hexn(p);
    float dl = 9.0;
    float dn = 9.0;
    float n = 0.0;
    float fk = 0.0;
    for (int k = 0; k < 7; k++)
    {
        float an6 = fk * 1.0471976;
        float2 C = h.zw + step(0.5, fk) * float2(cos(an6), sin(an6));
        float dc = length(C);
        float vis = step(dc, G);
        float2 v = p - C;
        float lv = length(v);
        float d = abs(lv - 1.0);
        float fresh = step(G - 0.74, dc) * vis;
        float t = frac((atan2(v.y, v.x) - atan2(C.y, C.x + 0.00001)) * 0.1591549 + 1.0);
        float drawn = lerp(1.0, step(t, prog), fresh);
        dl = min(dl, lerp(9.0, d, vis * drawn));
        dn = min(dn, lerp(9.0, d, fresh * drawn));
        n += vis * step(lv, 1.0);
        fk += 1.0;
    }
    return float4(dl, dn, n, length(h.zw));
}
"""


# ================================================================= 74 Metatron Pressure
# Flower of Life Pressure, taken further. Scenes: the flower growing, a ring of circles per flash, each new circle
# drawn round like a compass (seed of life, flower, fruit), with the parent's trails; Metatron's cube, which is a
# cube, an octahedron and two tetrahedra seen straight down a corner: on every flash it snaps flat into the classic
# figure of thirteen circles, then turns away into three dimensions; the endless lattice with pressure waves running
# out through it like sound through a drum skin (a big one on every kick); and a tunnel of the lattice, rolled round
# and zooming in forever.
# kick: lines thicken and the figure swells. snare: one family of lines (the octahedron, the wave colours, a band
# of the tunnel) lights up. hats: the points where circles cross sparkle. drop: a new spin axis and a new colour.
@preset("74 Metatron Pressure", nmodes=4, every=12, init=["mp=0; ls=0; gs=1; mt=0;"],
        frame=["mp=mp+(0.25+0.45*energy+1.2*flash+2.5*drop)*dt; q31=mp; ls=if(isstrobe,time,ls); q32=time-ls;",
               "st=scount-6*floor(scount/6); gg=if(equal(st,0),1.01,if(equal(st,1),1.74,if(equal(st,2),2.01,if(equal(st,3),2.65,if(equal(st,4),3.01,3.47))))); q17=gg;",
               "gs=gs+(gg-gs)*min(1,dt*3); q13=gs; mt=mt+(min(time-ls,2.5)*0.65-mt)*min(1,dt*9); q18=mt;"])
def p74():
    from build_presets4 import H_SEG
    warp = H_FOL7 + H_SEG + H_HASH + H_HSV + H_ROT + """float2 bc_prj(float3 v, float3 k, float cs, float sn)
{
    float3 w = v * cs + cross(k, v) * sn + k * dot(k, v) * (1.0 - cs);
    float dep = dot(w, float3(0.57735, 0.57735, 0.57735));
    float2 q = float2(dot(w, float3(0.70711, -0.70711, 0.0)), dot(w, float3(0.40825, 0.40825, -0.8165)));
    return q / (1.0 + dep * 0.07);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hue = 0.12 + 0.19 * floor(q10 / 4.0) + 0.29 * q24 + 0.04 * sin(q11 * 0.5);
    float3 gold = bc_hsv(hue, 0.80, 1.2);
    float3 teal = bc_hsv(hue + 0.42, 0.90, 1.0);
    float3 rose = bc_hsv(hue + 0.75, 0.85, 1.0);
    float3 col = float3(0.0, 0.0, 0.0);
    float decay = 0.80 * m0 + 0.80 * m1 + 0.0 * m2 + 0.60 * m3;
    float2 pc = bc_rot(c * lerp(0.960, 0.985, m1), 0.006 + 0.006 * sin(q11 * 0.3)) / aspect.xy + float2(0.5, 0.5);
    float3 prev = tex2D(sampler_main, pc).xyz * (decay - 0.06 * q1);
    float spk = 0.0;
    if (m0 > 0.001)
    {
        float s = min(0.25 / (q13 + 1.15), 0.12) * (1.0 + 0.05 * q1);
        float2 p = bc_rot(c, q11 * 0.06) / s;
        float prog = saturate(q32 * 1.4);
        float4 f = bc_fol7(p, q17, prog);
        float w = (0.035 + 0.025 * q1) / (s * 10.0);
        float ln = smoothstep(w, 0.0, f.x);
        float nw = smoothstep(w * 1.6, 0.0, f.y);
        float lp = length(p);
        float rim = smoothstep(w, 0.0, abs(lp - q17 - 1.0)) + 0.6 * smoothstep(w, 0.0, abs(lp - q17 - 1.12));
        float rip = (0.5 + 0.5 * cos(f.x * 60.0 - q4 * 9.0)) * smoothstep(0.16, 0.03, f.x) * step(lp, q17 + 1.0) * 0.6;
        float pet = step(3.5, f.z) * 0.10;
        float sn = q19 * step(abs(f.w - floor(bc_hash(float2(q20, 2.0)) * 3.0) * 1.0), 0.6);
        col += (gold * ln + lerp(gold, float3(1.0, 0.95, 0.85), 0.35) * nw * 0.8 + teal * (rip * 0.30 + rim * 0.8) + rose * pet + rose * ln * sn) * m0;
        float4 hv = bc_hexn(p);
        spk += step(length(hv.xy), 0.10) * step(0.80, bc_hash(hv.zw + float2(q28, 0.0))) * step(length(hv.zw), q17 + 0.01) * m0;
    }
    if (m1 > 0.001)
    {
        float2 p = c / (0.066 * (1.0 + 0.05 * q1));
        float3 kx = normalize(float3(sin(q24 * 1.7 + 0.4), 1.0, cos(q24 * 2.3)));
        float cs = cos(q18);
        float sn = sin(q18);
        float dC = 9.0;
        float dT = 9.0;
        float dO = 9.0;
        float fe = 0.0;
        for (int e = 0; e < 12; e++)
        {
            float ax = floor(fe / 4.0);
            float s1 = step(0.5, frac(fe * 0.5)) * 2.0 - 1.0;
            float s2 = step(0.5, frac(floor(fe * 0.5) * 0.5)) * 2.0 - 1.0;
            float3 A = lerp(lerp(float3(-1.0, s1, s2), float3(s1, -1.0, s2), step(0.5, ax)), float3(s1, s2, -1.0), step(1.5, ax));
            float3 B = lerp(lerp(float3(1.0, s1, s2), float3(s1, 1.0, s2), step(0.5, ax)), float3(s1, s2, 1.0), step(1.5, ax));
            dC = min(dC, bc_seg(p, bc_prj(A, kx, cs, sn), bc_prj(B, kx, cs, sn)));
            float3 FA = lerp(lerp(float3(s1, -1.0, -s2), float3(-1.0, s1, -s2), step(0.5, ax)), float3(-1.0, -s2, s1), step(1.5, ax));
            float3 FB = lerp(lerp(float3(s1, 1.0, s2), float3(1.0, s1, s2), step(0.5, ax)), float3(1.0, s2, s1), step(1.5, ax));
            dT = min(dT, bc_seg(p, bc_prj(FA, kx, cs, sn), bc_prj(FB, kx, cs, sn)));
            float3 OA = lerp(lerp(float3(4.0 * s1, 0.0, 0.0), float3(0.0, 4.0 * s1, 0.0), step(0.5, ax)), float3(0.0, 0.0, 4.0 * s1), step(1.5, ax));
            float3 OB = lerp(lerp(float3(0.0, 4.0 * s2, 0.0), float3(0.0, 0.0, 4.0 * s2), step(0.5, ax)), float3(4.0 * s2, 0.0, 0.0), step(1.5, ax));
            dO = min(dO, bc_seg(p, bc_prj(OA, kx, cs, sn), bc_prj(OB, kx, cs, sn)));
            fe += 1.0;
        }
        float dR = 9.0;
        float fv = 0.0;
        for (int v = 0; v < 14; v++)
        {
            float3 P = float3(step(0.5, frac(fv * 0.5)) * 2.0 - 1.0, step(0.5, frac(floor(fv * 0.5) * 0.5)) * 2.0 - 1.0, step(0.5, frac(floor(fv * 0.25) * 0.5)) * 2.0 - 1.0);
            float oi = fv - 8.0;
            float os = step(0.5, frac(oi * 0.5)) * 8.0 - 4.0;
            float oa = floor(oi * 0.5);
            float3 O = lerp(lerp(float3(os, 0.0, 0.0), float3(0.0, os, 0.0), step(0.5, oa)), float3(0.0, 0.0, os), step(1.5, oa));
            P = lerp(P, O, step(7.5, fv));
            dR = min(dR, abs(length(p - bc_prj(P, kx, cs, sn)) - 0.8165));
            fv += 1.0;
        }
        float w = 0.05 + 0.015 * q1;
        float flt = 1.0 - saturate(q18 * 1.6);
        float3 met = gold * smoothstep(w, 0.0, dC) + teal * smoothstep(w, 0.0, dT) * (0.75 + 0.25 * flt);
        met += lerp(rose, lerp(teal, gold, 0.5), q19) * smoothstep(w, 0.0, dO) * 0.85;
        met += bc_hsv(hue + 0.2, 0.5, 1.0) * smoothstep(w * 0.8, 0.0, dR) * (0.25 + 0.75 * flt);
        met += gold * 0.20 * smoothstep(0.30, 0.0, min(dC, dO));
        col += met * m1;
        spk += step(dR, 0.05) * step(0.85, bc_hash(floor(p * 3.0) + float2(q28, 4.0))) * m1;
    }
    if (m2 > 0.001)
    {
        float r = length(c);
        float wv = sin(r * 38.0 - q4 * 7.0) * 0.5 + sin(r * 17.0 - q4 * 3.1) * 0.5;
        float kr = (1.0 - q9) * 0.65;
        float kw = smoothstep(0.08, 0.0, abs(r - kr)) * q9;
        float pr = 1.0 + 0.07 * wv + 0.25 * kw;
        float2 p1 = bc_rot(c * pr, q11 * 0.03) / 0.050;
        float4 f1 = bc_fol7(p1, 99.0, 1.0);
        float l1 = smoothstep(0.06 + 0.03 * q1, 0.0, f1.x);
        float sw = step(0.5, frac(q20 * 0.5));
        float3 wc = lerp(lerp(rose, teal, sw), lerp(teal, rose, sw), wv * 0.5 + 0.5);
        float3 mo = wc * l1 * (0.55 + 0.45 * smoothstep(-0.2, 1.0, wv)) + float3(1.0, 0.97, 0.9) * l1 * kw * 0.8 + gold * step(3.5, f1.z) * 0.06;
        mo *= 1.0 - 0.8 * dot(c, c);
        col += mo * m2;
        float4 hv = bc_hexn(p1);
        spk += step(length(hv.xy), 0.12) * step(0.90, bc_hash(hv.zw + float2(q28, 7.0))) * m2;
    }
    if (m3 > 0.001)
    {
        float r = length(c) + 0.0001;
        float a = atan2(c.y, c.x) + q11 * 0.08;
        float2 p = float2(a * 1.9098593, log(r) * 1.9098593 + q31 * 1.4);
        float4 f = bc_fol7(p, 99.0, 1.0);
        float ln = smoothstep(0.045 + 0.01 * q1, 0.0, f.x);
        float band = step(abs(frac(p.y / 6.0 - q20 * 0.37) - 0.5), 0.09) * q19;
        float3 tu = lerp(lerp(gold, teal, step(0.5, frac(floor(p.y + 0.5) * 0.5))), rose, band) * ln + rose * step(3.5, f.z) * 0.10;
        col += tu * saturate(r * 4.0) * 0.8 * m3;
        float4 hv = bc_hexn(p);
        spk += step(length(hv.xy), 0.10) * step(0.88, bc_hash(hv.zw + float2(q28, 9.0))) * saturate(r * 4.0) * m3;
    }
    col += float3(1.0, 0.97, 0.9) * spk * q21;
    ret = max(prev, col);
}
"""
    return warp, comp_k(0.6, 0.45, 0.04)



# ================================================================= 75 Flower of Life Dancefloor
# The flower of life as a light-up disco floor: every petal of the pattern (the lens between two circles) is a
# glass tile with a lamp under it, the curved triangles between them dark glass. Scenes: the floor from above; the
# floor in perspective, with a mirror ball's spots wheeling over it; the floor cut into rings that turn like the
# tumblers of a lock, clicking round a sixth on every flash; and the tiles come loose and spin in place, shards of
# the pattern turning over the dark.
# kick: the six tiles round the centre. snare: a ring of light runs out across the floor. hats: random tiles sparkle.
# a chase arm sweeps round all the time. drop: the whole floor goes rainbow for four flashes.
@preset("75 Flower of Life Dancefloor", nmodes=4, every=12, init=["dn=0; sm=0;"],
        frame=["dn=dn+(0.25+0.5*energy+1.5*flash+3.0*drop)*dt; q31=dn; sm=sm+(scount-sm)*min(1,dt*9); q13=sm;"])
def p75():
    warp = H_HEXN + H_HASH + H_HSV + H_ROT + """float3 bc_dance(float2 p, float shard, float3 cA, float3 cB, float3 cC, float dropk)
{
    float4 h = bc_hexn(p);
    float k6 = floor(atan2(h.y, h.x) / 1.0471976 + 0.5);
    float an6 = k6 * 1.0471976;
    float2 dir = float2(cos(an6), sin(an6));
    float2 m = h.zw + dir * 0.5;
    float2 perp = float2(-dir.y, dir.x);
    float2 lp = p - m;
    float hs = bc_hash(floor(m * 2.0 + float2(0.5, 0.5)));
    float sk = lerp(1.0, 0.60 + 0.22 * sin(q11 * 1.3 + hs * 6.28), shard);
    lp = bc_rot(lp, -shard * q11 * (0.6 + hs) * (step(0.5, hs) * 2.0 - 1.0)) / sk;
    float ins = 1.0 - max(length(lp - perp * 0.8660254), length(lp + perp * 0.8660254));
    float pm = smoothstep(0.0, 0.015, ins);
    float rm = length(m);
    float am = atan2(m.y, m.x);
    float kick = q1 * step(rm, 1.05);
    float wave = q19 * smoothstep(0.7, 0.0, abs(rm - 1.0 - (1.0 - q19) * 6.0));
    float hat = q21 * step(0.86, bc_hash(m * 3.1 + float2(q28, 0.0)));
    float chase = step(frac(am * 0.1591549 - q11 * 0.30 + rm * 0.07), 0.06) + step(frac(am * 0.1591549 - q11 * 0.30 + rm * 0.07 + 0.5), 0.06);
    float ci = floor(rm * 0.75 + floor(q10 / 8.0) + step(0.8, hs));
    ci = ci - 3.0 * floor(ci / 3.0);
    float3 tc = lerp(lerp(cA, cB, step(0.5, ci)), cC, step(1.5, ci));
    tc = lerp(tc, bc_hsv(am * 0.1591549 + rm * 0.09 - q11 * 0.5, 0.9, 1.0), dropk);
    float lit = saturate(0.30 + 0.30 * shard + 0.85 * kick + 0.85 * wave + 0.55 * chase);
    float glow = 0.55 + 0.45 * smoothstep(0.0, 0.13, ins);
    float3 tile = tc * lit * glow + float3(1.0, 0.97, 0.9) * hat * 0.9;
    float3 tri = float3(0.025, 0.02, 0.04) + tc * 0.04;
    float edge = smoothstep(0.022, 0.0, abs(ins)) * (1.0 - shard);
    return lerp(tri, tile, pm) + float3(1.0, 0.80, 0.40) * edge * 0.45;
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.83 + 0.23 * q24);
    float3 cA = bc_hsv(hb, 0.85, 1.0);
    float3 cB = bc_hsv(hb + 0.33, 0.85, 1.0);
    float3 cC = bc_hsv(hb + 0.60, 0.80, 1.0);
    float dropk = step(q30, 3.5);
    float3 col = float3(0.0, 0.0, 0.0);
    if (m0 > 0.001)
    {
        float2 p = bc_rot(c, q11 * 0.05) / (0.095 * (1.0 + 0.03 * q1));
        col += bc_dance(p, 0.0, cA, cB, cC, dropk) * m0;
    }
    if (m1 > 0.001)
    {
        float fy = c.y + 0.12;
        float dz = 0.10 / max(fy, 0.002);
        float2 p = float2(c.x * dz, dz + q31 * 0.35) * 13.0;
        float3 fl = bc_dance(p, 0.0, cA, cB, cC, dropk);
        float2 sp = bc_rot(p - float2(0.0, 6.0 + q31 * 4.55), q11 * 0.22);
        float2 sg = frac(sp / 1.9) - float2(0.5, 0.5);
        float spot = smoothstep(0.16, 0.06, length(sg)) * step(0.45, bc_hash(floor(sp / 1.9)));
        fl += float3(1.0, 0.97, 0.9) * spot * 0.45;
        fl *= saturate(fy * 5.0);
        float2 wq = bc_rot(c, q11 * 0.22) * 22.0;
        float2 wg = frac(wq) - float2(0.5, 0.5);
        float3 wall = float3(0.03, 0.02, 0.05) + float3(1.0, 0.95, 0.85) * smoothstep(0.12, 0.04, length(wg)) * step(0.55, bc_hash(floor(wq))) * 0.35 * saturate(-fy * 6.0);
        col += lerp(wall, fl * 1.5, step(0.0, fy)) * m1;
    }
    if (m2 > 0.001)
    {
        float2 p = c / 0.075;
        float rr = length(p);
        float bk = floor(rr / 1.5);
        float dir = step(0.5, frac(bk * 0.5)) * 2.0 - 1.0;
        float spd = lerp(1.0, 0.5, step(0.5, frac(bk * 0.5)));
        float2 pr = bc_rot(p, dir * q13 * spd * 1.0471976);
        float3 tm = bc_dance(pr, 0.0, cA, cB, cC, dropk);
        tm = lerp(tm, float3(1.0, 0.80, 0.40) * 0.8, smoothstep(0.06, 0.0, abs(frac(rr / 1.5 + 0.5) - 0.5) * 1.5) * step(0.75, rr));
        col += tm * m2;
    }
    if (m3 > 0.001)
    {
        float2 p = bc_rot(c, -q11 * 0.04) / (0.085 * (1.0 + 0.04 * q1));
        float3 sh = bc_dance(p, 1.0, cA, cB, cC, dropk);
        sh = sh * 1.5 + float3(0.04, 0.03, 0.08) * (1.0 - length(c));
        col += sh * m3;
    }
    ret = col;
}
"""
    return warp, comp_k(0.6, 0.4, 0.04)



# ================================================================= 71 Kells Wormhole
# Knotwork Wormhole's other variant: the tunnel walls are bands of knotwork in two inks, and every third band is a
# frieze of real Celtic designs traced from Romilly Allen's drawings (the Newgrange triple spiral, Book of Kells
# roundels, cross-shaft interlace) in neon. Scenes: the tunnel writhing like a serpent; a tunnel that changes its
# cross-section (triangle, square, pentagon, hexagon) every second flash; two wormholes orbiting each other, their
# walls meeting in a seam; and the knotwork turned inside out into a ball, spinning in the dark.
# kick: a ring of light runs down the tunnel. snare: the friezes blaze. hats: glints on the knotwork. drop: rainbow
# inks and a surge of speed. The Newgrange spiral turns at the far end.
@preset("71 Kells Wormhole", nmodes=4, every=12, init=["kw=0; ks=0;"],
        frame=["kw=kw+(0.35+0.6*energy+1.8*flash+3.0*drop)*dt; q31=kw; ks=ks+(0.03+0.25*flash)*dt; q18=ks;"])
def p71():
    warp = H_KNOT + H_CELTLINE + H_HASH + H_HSV + H_ROT + """float3 bc_kwall(float u, float z, float3 iA, float3 iB, float3 gold, float zk)
{
    float zb = z * 1.3;
    float b = floor(zb);
    float v = frac(zb);
    float fr = step(2.5, b - 3.0 * floor(b / 3.0));
    float k = tex2D(sampler_fw_bc_knot, float2(u * 4.0, zb * 0.5)).x;
    float kk = smoothstep(0.30, 0.70, k);
    float3 ink = lerp(iA, iB, step(0.5, frac(b * 0.5)));
    float3 knot = lerp(ink * 0.12, ink * (0.45 + 0.55 * k), kk);
    knot += float3(1.0, 0.97, 0.9) * step(0.93, k) * step(0.90, bc_hash(floor(float2(u * 64.0, zb * 8.0)) + float2(q28, 0.0))) * q21;
    float di = floor(u * 8.0) + b;
    di = di - 8.0 * floor(di / 8.0);
    float ln = bc_celtline(float2(frac(u * 8.0) - 0.5, v - 0.5) * 1.08, di);
    float3 fz = ink * 0.06 + lerp(gold, float3(1.0, 1.0, 1.0), 0.4 * q19) * ln * (0.85 + 0.6 * q19);
    float3 col = lerp(knot, fz, fr);
    col = lerp(col, gold * 0.9, smoothstep(0.05, 0.0, min(v, 1.0 - v)));
    col *= lerp(0.55, 1.0, saturate((z - q31 - 0.30) / 1.2));
    col += float3(1.0, 0.95, 0.8) * smoothstep(0.25, 0.0, abs(z - zk)) * q9 * 0.7;
    return col;
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = 0.33 + 0.23 * floor(q10 / 8.0) + 0.31 * q24;
    float3 iA = bc_hsv(hb, 0.85, 1.0);
    float3 iB = bc_hsv(hb + 0.47, 0.80, 1.0);
    float3 lw = float3(0.25, 0.60, 0.15);
    iA = saturate(iA * min(1.6, 0.50 / dot(iA, lw)));
    iB = saturate(iB * min(1.6, 0.50 / dot(iB, lw)));
    float dropk = step(q30, 3.5);
    float3 gold = lerp(float3(1.0, 0.80, 0.35), bc_hsv(q11 * 0.5, 0.8, 1.0), dropk);
    float r = length(c) + 0.0001;
    float z0 = 0.15 / r;
    float zk = q31 + 0.30 + (1.0 - q9) * 4.0;
    float3 col = float3(0.0, 0.0, 0.0);
    if (m0 + m1 > 0.001)
    {
        float2 o = float2(0.20 * sin(z0 * 0.8 + q11 * 0.6), 0.12 * cos(z0 * 0.6 - q11 * 0.5)) * (1.0 - saturate(r * 2.5)) * m0;
        float2 c0 = c - o;
        float a = atan2(c0.y, c0.x);
        float nn = 3.0 + floor(frac(floor(q10 * 0.5) * 0.25) * 4.0 + 0.5);
        float sec = 6.2832 / nn;
        float pd = cos(a - sec * floor(a / sec) - sec * 0.5) / cos(sec * 0.5);
        float rr = length(c0) * lerp(1.0, pd, m1) + 0.0001;
        float z = 0.15 / rr + q31;
        float u = a * 0.1591549 + q18;
        float3 tw = bc_kwall(u, z, iA, iB, gold, zk) * saturate(rr * 3.6);
        float2 sp = bc_rot(c0, -q11 * 0.9) / (0.075 * (1.0 + 0.35 * q1));
        float sl = bc_celtline(sp, 0.0) * smoothstep(0.08, 0.02, rr);
        tw = lerp(tw, gold * 1.2, sl);
        col += tw * (m0 + m1);
    }
    if (m2 > 0.001)
    {
        float2 o1 = float2(0.16 * cos(q11 * 0.5), 0.07 * sin(q11 * 0.5));
        float r1 = length(c - o1) + 0.0001;
        float r2 = length(c + o1) + 0.0001;
        float z1 = 0.11 / r1;
        float z2 = 0.11 / r2;
        float pick = step(z2, z1);
        float2 cc = lerp(c + o1, c - o1, pick);
        float z = max(z1, z2) + q31;
        float u = atan2(cc.y, cc.x) * 0.1591549 + q18 * lerp(-1.0, 1.0, pick);
        float3 tw = bc_kwall(u, z, lerp(iB, iA, pick), lerp(iA, iB, pick), gold, zk) * saturate(min(r1, r2) * 4.0);
        tw += gold * smoothstep(0.035, 0.0, abs(z1 - z2) / max(z1, z2)) * 0.5 * saturate(max(z1, z2) - 0.25);
        col += tw * m2;
    }
    if (m3 > 0.001)
    {
        float R = 0.26 * (1.0 + 0.04 * q1);
        float inb = step(r, R);
        float3 n = float3(c.x, c.y, sqrt(max(R * R - r * r, 0.0))) / R;
        float ca = cos(q11 * 0.4);
        float sa = sin(q11 * 0.4);
        n = float3(n.x * ca + n.z * sa, n.y, -n.x * sa + n.z * ca);
        float cb = cos(0.5);
        float sb = sin(0.5);
        n = float3(n.x, n.y * cb - n.z * sb, n.y * sb + n.z * cb);
        float u = atan2(n.x, n.z) * 0.1591549;
        float z = asin(clamp(n.y, -1.0, 1.0)) * 2.2 + q31 * 0.25;
        float3 ball = bc_kwall(u, z, iA, iB, gold, zk) * (0.35 + 0.75 * saturate(dot(n, float3(-0.3, -0.4, 0.86))));
        float3 outr = bc_kwall(atan2(c.y, c.x) * 0.1591549 - q18, z0 * 0.6 + q31 * 0.5, iA, iB, gold, -9.0) * 0.22 * saturate(r * 2.0);
        float rimg = smoothstep(0.02, 0.0, abs(r - R)) * 0.8;
        col += (lerp(outr, ball, inb) + gold * rimg) * m3;
    }
    ret = col;
}
"""
    return warp, comp_k(0.55, 0.45, 0.05)



# ---------------------------------------------------------------- knitting (for 115; 102 has its own copy in build_presets7b.py)
H_KNIT = """float bc_cable(float u, float y, float amp, float fq)
{
    float s = sin(y * fq);
    float wA = smoothstep(0.42, 0.12, abs(u - amp * s));
    float wB = smoothstep(0.42, 0.12, abs(u + amp * s));
    float over = step(0.0, cos(y * fq));
    float top = lerp(wB, wA, over);
    float bot = lerp(wA, wB, over);
    return max(top, bot * (1.0 - smoothstep(0.0, 0.6, top)) * 0.62);
}
float bc_stitch(float2 f)
{
    return smoothstep(0.46, 0.20, abs(f.y - (abs(f.x) * 1.5 - 0.30)));
}
float bc_aranrel(float2 kid)
{
    float ax = kid.x - 22.0 * floor(kid.x / 22.0);
    float cab = bc_cable((ax - 2.0 + 0.5) / 4.0 * 1.0, kid.y, 0.45, 0.42) * step(ax, 4.5);
    float dl = min(abs(frac((ax + kid.y) / 8.0) - 0.5), abs(frac((ax - kid.y) / 8.0) - 0.5)) * 8.0;
    float dia = (step(dl, 0.9) + 0.30 * step(0.9, dl) * step(0.5, frac((ax + kid.y) * 0.5))) * step(6.0, ax) * step(ax, 13.0);
    float cab2 = bc_cable((ax - 17.0 + 0.5) / 3.0, kid.y + 2.0, 0.45, 0.60) * step(15.0, ax) * step(ax, 19.0);
    float moss = 0.40 * step(0.5, frac((floor(ax * 0.5) + floor(kid.y * 0.5)) * 0.5)) * step(19.5, ax);
    float gut = step(abs(ax - 5.0), 0.6) + step(abs(ax - 14.0), 0.6) + step(abs(ax - 19.5), 0.6);
    return saturate(cab + dia + cab2 + moss) - 0.5 * saturate(gut);
}
"""


# ================================================================= 115 Hypercolour Sleeve
# Aran Hypercolour's variant, from the inside: the same heat-sensitive Aran knitting, as a tunnel. Scenes: down the
# sleeve, the cables spiralling away and warm rings flowing down the tube; the ribbed cuff end-on; a knitting machine
# knitting a Fair Isle panel whose motif is one of the traced Celtic designs (a new one every eight flashes), the new
# rows warm behind the carriage; and a six-fold kaleidoscope of cables. The warmth is kept frame to frame in the warp
# shader (it flows down the sleeve, swirls round the cuff, rises with the knitting) and the comp shader knits.
# kick: a warm ring enters the sleeve (a warm spot at the carriage). snare: a handprint. hats: sparks. rolls: the
# whole tube warms in bands. drop: everything flushes hot in a new pair of colours.
@preset("115 Hypercolour Sleeve", nmodes=4, every=12, init=["kn=0;"],
        frame=["sv=0.035+0.05*energy+0.20*flash+0.4*drop; kn=kn+sv*dt; q31=kn; q32=sv*dt;"])
def p115():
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
""" + C0 + MODEW(4) + """    float2 sc = c * lerp(1.0, 0.972, m0) + float2(0.0, q32 * 0.82 * 1.0) * m2;
    sc = bc_rot(sc, 0.025 * m1);
    float2 su = sc / aspect.xy + float2(0.5, 0.5);
    float heat = tex2D(sampler_main, su).x;
    heat = lerp(heat, GetBlur1(su).x, 0.15);
    float rnd = tex2D(sampler_noise_lq, (floor(uv * texsize.xy) + float2(floor(frac(time * 7.13) * 256.0), floor(frac(time * 3.71) * 256.0)) + float2(0.5, 0.5)) / 256.0).x;
    heat -= 0.022 * step(0.78, rnd);
    float r = length(c);
    float cx = (abs(frac(q11 * 0.21) * 2.0 - 1.0) - 0.5) * 0.9;
    float kick = lerp(smoothstep(0.035, 0.0, abs(r - 0.42)), smoothstep(0.07, 0.02, length(c - float2(cx, 0.20))), m2);
    kick = lerp(kick, smoothstep(0.08, 0.02, r), m3);
    heat = max(heat, kick * q1 * 0.85);
    float2 hc = float2((bc_hash(float2(q20, 1.0)) - 0.5) * 0.8, (bc_hash(float2(q20, 2.0)) - 0.5) * 0.36);
    float2 hq = bc_rot(c - hc, (bc_hash(float2(q20, 3.0)) - 0.5) * 1.2) / 0.18;
    heat = max(heat, bc_hand(hq) * step(0.55, q19) * 0.95);
    heat = max(heat, step(0.9975, bc_hash(floor(c * 62.0) + float2(q28, 0.0))) * step(0.5, q21) * 0.9);
    heat = max(heat, smoothstep(0.02, 0.0, abs(c.y - 0.20)) * smoothstep(0.10, 0.0, abs(c.x - cx)) * 0.75 * m2);
    heat = max(heat, step(0.6, frac(r * 9.0 - q11 * 2.0)) * saturate(q25 - 0.4) * 0.7 * (1.0 - m2));
    heat = max(heat, step(0.93, q23));
    heat = saturate(heat);
    ret = float3(heat, heat, heat);
}
"""
    comp = H_CELTLINE + H_KNIT + H_HASH + H_HSV + H_ROT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + MODEW(4) + """    float pk = q24 - 5.0 * floor(q24 / 5.0) + 2.0;
    pk = pk - 5.0 * floor(pk / 5.0);
    float hcold = lerp(lerp(lerp(0.78, 0.50, step(0.5, pk)), lerp(0.62, 0.36, step(2.5, pk)), step(1.5, pk)), 0.99, step(3.5, pk));
    float hhot = lerp(lerp(lerp(0.92, 0.15, step(0.5, pk)), lerp(0.48, 0.17, step(2.5, pk)), step(1.5, pk)), 0.08, step(3.5, pk));
    float3 cold = bc_hsv(hcold, 0.80, 0.62);
    float3 hot = bc_hsv(hhot, 0.55, 1.0);
    float heat = tex2D(sampler_main, uv).x;
    float3 dye = lerp(cold, hot, smoothstep(0.18, 0.55, heat));
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x);
    float3 col = float3(0.0, 0.0, 0.0);
    if (m0 > 0.001)
    {
        float v = 0.13 / r * 22.0 + q31 * 60.0;
        float2 k = float2(a * 0.1591549 * 66.0 + v * 0.10, v);
        float2 kid = floor(k);
        float2 f = frac(k) - float2(0.5, 0.5);
        float rel = bc_aranrel(kid);
        float3 tu = dye * (0.28 + 0.72 * bc_stitch(f)) * (0.86 + 0.14 * sign(-f.x)) * (0.58 + 0.42 * rel);
        col += tu * saturate(r * 3.2) * m0;
    }
    if (m1 > 0.001)
    {
        float u = a * 0.1591549 * 96.0 + q11 * 0.6;
        float v = r * 95.0;
        float2 k = float2(u, v);
        float2 kid = floor(k);
        float2 f = frac(k) - float2(0.5, 0.5);
        float knitc = step(frac(kid.x * 0.25), 0.4);
        float purl = smoothstep(0.35, 0.05, abs(f.y)) * (0.7 + 0.3 * abs(sin(f.x * 3.14159)));
        float rib = lerp(purl * 0.55, bc_stitch(f) * 1.1, knitc);
        float cuff = step(0.09, r) * step(r, 0.27);
        float moss = 0.5 + 0.4 * step(0.5, frac((kid.x + kid.y) * 0.5));
        float3 cu = dye * (0.25 + 0.75 * lerp(moss * bc_stitch(f), rib, cuff));
        cu *= lerp(0.85, 1.0, cuff) * smoothstep(0.03, 0.10, r);
        cu += dye * 0.25 * smoothstep(0.012, 0.0, abs(r - 0.27));
        col += cu * m1;
    }
    if (m2 > 0.001)
    {
        float N = 44.0;
        float2 k = float2(c.x * N, (c.y + q31) * N * 0.82);
        float2 kid = floor(k);
        float2 f = frac(k) - float2(0.5, 0.5);
        float di = floor(q10 / 8.0);
        di = di - 8.0 * floor(di / 8.0);
        float2 mq = float2(frac((kid.x + 0.5) / 30.0) - 0.5, frac((kid.y + 0.5) / 30.0) - 0.5);
        float motif = step(0.35, bc_celtline(mq * 1.02, di));
        float3 yarnc = lerp(dye, float3(0.93, 0.90, 0.80), motif);
        float3 pan = yarnc * (0.30 + 0.70 * bc_stitch(f)) * (0.86 + 0.14 * sign(-f.x));
        float bed = step(0.20, c.y);
        float2 nf = frac(float2(c.x * N, c.y * N * 0.82)) - float2(0.5, 0.5);
        float3 needles = float3(0.06, 0.06, 0.08) + float3(0.55, 0.57, 0.62) * smoothstep(0.12, 0.04, abs(nf.x)) * step(0.20, c.y) * step(c.y, 0.245);
        float cx = (abs(frac(q11 * 0.21) * 2.0 - 1.0) - 0.5) * 0.9;
        float carr = smoothstep(0.012, 0.0, abs(c.y - 0.215)) * smoothstep(0.08, 0.0, abs(c.x - cx));
        float3 mc = lerp(pan, needles, bed) + float3(1.0, 0.90, 0.70) * carr * 0.9;
        mc += hot * smoothstep(0.08, 0.0, abs(c.x - cx)) * smoothstep(0.05, 0.0, abs(c.y - 0.19)) * 0.35;
        col += mc * m2;
    }
    if (m3 > 0.001)
    {
        float ka = abs(frac((a + q11 * 0.05) / 1.0471976 + 0.5) - 0.5) * 1.0471976;
        float2 kq = float2(cos(ka), sin(ka)) * r;
        float2 k = float2(kq.x * 46.0 - q11 * 2.0, kq.y * 46.0 * 0.82);
        float2 kid = floor(k);
        float2 f = frac(k) - float2(0.5, 0.5);
        float rel = bc_aranrel(kid + float2(0.0, 3.0));
        float3 ka3 = dye * (0.28 + 0.72 * bc_stitch(f)) * (0.86 + 0.14 * sign(-f.x)) * (0.58 + 0.42 * rel);
        col += ka3 * m3;
    }
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp



# Neon from the traced line masks: the line itself (v is bc_celtline's 0..1) and a soft halo round it from the
# distance field (s is bc_celtsdf, 0.5 on the edge of the line).
H_NEON = """float bc_ln(float v)
{
    return smoothstep(0.30, 0.75, v);
}
float bc_halo(float s)
{
    return smoothstep(0.20, 0.50, s) * (1.0 - smoothstep(0.50, 0.60, s)) * 0.40;
}
float bc_box(float2 p, float s, float w)
{
    float d = max(abs(p.x), abs(p.y)) - s;
    return smoothstep(w, 0.0, abs(d));
}
"""


# ================================================================= 81 HUD Kells
# HUD Ceili riffed with real Celtic designs (traced from Romilly Allen's drawings) as the instruments. Scenes: the
# cockpit, the Book of Kells roundel as the gunsight with the Newgrange spiral turning inside it, interlace from a
# cross shaft scrolling up the side panels like data, a compass tape of spirals, lock-on brackets snapping onto a
# spiral target; the radar, a sweep arm leaving the Newgrange slab glowing in green phosphor behind it, blips on the
# kick; the vector scope, one design at a time drawn by a scanning beam like an old vector display; and the parent's
# square tunnel with every frame a band of interlace and the high cross at the far end.
# kick: the sight and brackets pump, blips. snare: the scan line glitches, a panel flares. hats: the LED chase.
# each flash: the brackets jump to a new target, the scope draws the next design. drop: everything goes to white
# phosphor and back in a new colour.
@preset("81 HUD Kells", nmodes=4, every=12, init=["hk=0; ls=0;"],
        frame=["hk=hk+(0.2+0.5*energy+1.5*flash+2.0*drop)*dt; q31=hk; ls=if(isstrobe,time,ls); q32=time-ls;"])
def p81():
    warp = H_CELTLINE + H_CELTSDF + H_NEON + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float base = q11 * 0.05 + floor(q10 / 8.0) * 0.25 + q24 * 0.31;
    float dropk = step(q30, 3.5);
    float3 nA = lerp(bc_hsv(base, 0.85, 1.0), float3(0.85, 1.0, 0.9), dropk * 0.7);
    float3 nB = lerp(bc_hsv(base + 0.45, 0.85, 1.0), float3(0.85, 1.0, 0.9), dropk * 0.7);
    float3 nC = lerp(bc_hsv(base + 0.20, 0.90, 1.0), float3(0.85, 1.0, 0.9), dropk * 0.7);
    float3 col = lerp(bc_hsv(base + 0.75, 0.9, 0.06), bc_hsv(base + 0.55, 0.9, 0.14), smoothstep(0.45, 0.0, length(c)));
    float2 gq = frac((c + float2(0.0, q11 * 0.03)) * 18.0);
    col += bc_hsv(base + 0.6, 0.8, 0.06) * (step(gq.x, 0.05) + step(gq.y, 0.05));
    float2 m = abs(c);
    if (m0 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float sz = 0.36 * (1.0 + 0.05 * q1);
        float2 rp = bc_rot(c, q11 * 0.20) / sz;
        h += nA * (bc_ln(bc_celtline(rp, 1.0)) * 0.75 + bc_halo(bc_celtsdf(rp, 1.0)));
        h += nC * smoothstep(0.004, 0.0, abs(length(c) - 0.012 - 0.01 * q1)) * 1.2;
        float a = atan2(c.y, c.x);
        h += nB * smoothstep(0.003, 0.0, abs(length(c) - 0.205)) * step(0.6, frac(a * 3.0 + q11 * 1.2));
        h += nC * smoothstep(0.003, 0.0, abs(length(c) - 0.225)) * step(0.5, frac(a * 6.0 - q11 * 0.9));
        float pan = step(0.37, m.x) * step(m.x, 0.47) * step(m.y, 0.22);
        float2 sq = float2((m.x - 0.42) / 0.11 * 0.56, frac((c.y + q11 * 0.06 * sign(c.x)) / 0.11) - 0.5);
        float shaft = bc_ln(bc_celtline(sq * float2(1.0, 1.0), 5.0));
        h += lerp(nB, float3(1.0, 1.0, 1.0), 0.5 * q19 * step(0.0, c.x)) * shaft * pan * (0.8 + 0.6 * q19 * step(0.0, c.x));
        h += nB * 0.8 * (step(abs(m.x - 0.365), 0.002) + step(abs(m.x - 0.475), 0.002)) * step(m.y, 0.22);
        float tape = step(abs(c.y + 0.245), 0.025) * step(m.x, 0.30);
        float tx = c.x + q31 * 0.08;
        float2 tq = float2(frac(tx / 0.075) - 0.5, (c.y + 0.245) / 0.075);
        float tk = floor(tx / 0.075);
        h += nC * bc_ln(bc_celtline(tq * 1.1, 2.0 + step(0.5, frac(tk * 0.5)))) * tape;
        h += nC * 0.7 * step(abs(frac(tx / 0.025) - 0.5), 0.06) * step(abs(c.y + 0.212), 0.006) * step(m.x, 0.30);
        float2 tg = float2((bc_hash(float2(q10, 3.0)) - 0.5) * 0.52, (bc_hash(float2(q10, 7.0)) - 0.5) * 0.30);
        float2 tp = c - tg;
        h += nA * (bc_ln(bc_celtline(bc_rot(tp, q11) / 0.07, 3.0)) * 0.9);
        float bs = 0.045 * (1.0 + 1.2 * saturate(1.0 - q32 * 3.0)) * (1.0 + 0.10 * q1);
        float2 bq = abs(tp) - float2(bs, bs);
        float brk = step(abs(bq.y), 0.0025) * step(-0.018, bq.x) * step(bq.x, 0.0025) + step(abs(bq.x), 0.0025) * step(-0.018, bq.y) * step(bq.y, 0.0025);
        h += lerp(nB, float3(1.0, 0.3, 0.3), step(q32, 0.4)) * brk * 1.3;
        float lrow = step(abs(c.y - 0.250), 0.006) * step(0.3, frac(c.x * 40.0)) * step(frac(c.x * 40.0), 0.7);
        float lon = step(0.5, frac(floor(c.x * 40.0) * 0.137 + q28 * 0.31));
        h += bc_hsv(frac(c.x * 0.8 + q11 * 0.3), 0.9, 1.0) * lrow * lon;
        col += h * m0;
    }
    if (m1 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float2 rc = c - float2(-0.10, 0.0);
        float rr = length(rc);
        float R = 0.26;
        float inr = step(rr, R);
        float sw = q11 * 1.6;
        float ra = atan2(rc.y, rc.x);
        float lag = frac((sw - ra) * 0.1591549);
        float glow = exp(-lag * 5.0);
        float2 tq = rc / (2.0 * R) * 1.05;
        float terr = bc_ln(bc_celtline(tq, 7.0)) + 0.6 * bc_ln(bc_celtline(bc_rot(tq, 1.5708) * 1.3, 4.0));
        float3 ph = float3(0.25, 1.0, 0.45);
        ph = lerp(ph, nA, 0.35);
        h += ph * saturate(terr) * (0.12 + 0.95 * glow) * inr;
        h += ph * smoothstep(0.012, 0.0, abs(lag * 6.2832 * rr)) * inr * 0.9;
        h += ph * 0.45 * (smoothstep(0.002, 0.0, abs(rr - R)) + smoothstep(0.0015, 0.0, abs(rr - R * 0.66)) + smoothstep(0.0015, 0.0, abs(rr - R * 0.33))) ;
        h += ph * 0.35 * (step(abs(rc.x), 0.0012) + step(abs(rc.y), 0.0012)) * inr;
        float bl = 0.0;
        float fb = 0.0;
        for (int b = 0; b < 5; b++)
        {
            float2 bp = float2(bc_hash(float2(fb, q2 * 0.0 + floor(q2 / 4.0))) - 0.5, bc_hash(float2(fb + 9.0, floor(q2 / 4.0))) - 0.5) * 0.36;
            float blag = frac((sw - atan2(bp.y, bp.x)) * 0.1591549);
            bl += smoothstep(0.010, 0.0, length(rc - bp)) * (exp(-blag * 3.0) + q1 * 0.6);
            fb += 1.0;
        }
        h += float3(1.0, 0.95, 0.8) * bl * inr;
        float2 d1 = bc_rot(c - float2(0.33, -0.12), q11 * 0.5) / 0.15;
        float2 d2 = bc_rot(c - float2(0.33, 0.12), -q11 * 0.5) / 0.15;
        h += nB * (bc_ln(bc_celtline(d1, 2.0)) + bc_halo(bc_celtsdf(d1, 2.0))) + nC * (bc_ln(bc_celtline(d2, 3.0)) + bc_halo(bc_celtsdf(d2, 3.0))) * (1.0 + 0.8 * q19);
        h += nB * 0.8 * (bc_box(c - float2(0.33, -0.12), 0.085, 0.0025) + bc_box(c - float2(0.33, 0.12), 0.085, 0.0025));
        col += h * m1;
    }
    if (m2 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float dn = floor(q10 * 0.5);
        float dold = floor((q10 - 1.0) * 0.5);
        dn = dn - 8.0 * floor(dn / 8.0);
        dold = dold - 8.0 * floor(dold / 8.0);
        float yb = -0.30 + saturate(q32 * 2.2) * 0.62;
        float row = floor(c.y * 200.0);
        float jit = (bc_hash(float2(row, floor(q11 * 20.0))) - 0.5) * 0.03 * q19;
        float2 vp = float2(c.x + jit, c.y) / 0.54;
        float di = lerp(dold, dn, step(c.y, yb));
        float v = bc_celtline(vp, di);
        float3 ph = lerp(float3(0.30, 1.0, 0.55), nA, 0.4);
        float fresh = 0.75 + 0.35 * smoothstep(0.10, 0.0, yb - c.y) * step(c.y, yb);
        h += (ph * bc_ln(v) * 0.9 + ph * bc_halo(bc_celtsdf(vp, di))) * fresh;
        h += nB * 0.35 * bc_ln(bc_celtline(vp - float2(0.008, 0.0), di));
        h += float3(1.0, 1.0, 1.0) * smoothstep(0.004, 0.0, abs(c.y - yb)) * step(abs(c.x), 0.30) * step(q32, 0.55) * 0.8;
        h *= 0.85 + 0.15 * step(0.5, frac(c.y * 135.0));
        float2 bz = abs(c) - float2(0.40, 0.25);
        float bd = length(max(bz, float2(0.0, 0.0))) + min(max(bz.x, bz.y), 0.0) - 0.02;
        h += nC * smoothstep(0.003, 0.0, abs(bd)) * 0.8;
        col += h * m2;
    }
    if (m3 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float b1 = floor(q2 / 2.0) - 2.0 * floor(q2 / 4.0);
        float fi = 0.0;
        for (int k = 0; k < 6; k++)
        {
            float s = frac(q11 * 0.30 + fi / 6.0) * 0.44;
            float2 rc = bc_rot(c, s * 2.0 * lerp(1.0, -1.0, b1));
            float d = max(abs(rc.x), abs(rc.y));
            float w = 0.10 * s + 0.004;
            float inb = step(abs(d - s - w * 0.5), w * 0.5);
            float along = lerp(rc.y, rc.x, step(abs(rc.x), abs(rc.y))) / max(s, 0.01);
            float acr = (d - s) / w - 0.5;
            float sh = bc_ln(bc_celtline(float2(acr * 0.30, frac(along * 1.5 + q11 * 0.2) - 0.5), 5.0));
            float3 fc = bc_hsv(base + fi * 0.17, 0.9, 1.0);
            h += fc * (sh * inb + bc_box(rc, s, 0.002) * 0.8) * (1.0 - s / 0.44) * (0.7 + 0.6 * q1);
            fi += 1.0;
        }
        float2 xp = c / (0.25 * (1.0 + 0.1 * q1));
        h += nA * (bc_ln(bc_celtline(xp, 6.0)) + bc_halo(bc_celtsdf(xp, 6.0)));
        col += h * m3;
    }
    float sweep = smoothstep(0.012, 0.0, abs(c.x - (-0.5 + frac(q11 * 0.35) * 1.0))) * 0.25;
    col += nB * sweep;
    ret = col;
}
"""
    return warp, comp_k(0.9, 0.4, 0.03)


# ================================================================= 82 Celtic Hologram
# HUD Ceili's geometry made solid: the traced Celtic designs as holograms. Scenes: five glass panels on a carousel,
# each with a design in neon, turning round a hologram of the Newgrange triple spiral; a neon grid floor running to
# the horizon with designs set into it and the Book of Kells roundel as a striped setting sun; one design stacked in
# six layers of colour that spread apart on the kick, a hologram seen from a swaying camera; and the design shattered
# into hexagonal shards that turn and drift, then fall back together.
# kick: the panels and layers pump. snare: one panel flares; the shards jump. hats: sparks on the grid. each flash:
# the carousel steps round. drop: the shards blow apart and the colours go rainbow.
@preset("82 Celtic Hologram", nmodes=4, every=12, init=["ch=0; cr=0;"],
        frame=["ch=ch+(0.25+0.5*energy+1.5*flash+3.0*drop)*dt; q31=ch; cr=cr+(0.15+1.2*strobe)*dt; q18=cr;"])
def p82():
    from build_presets8 import CAUSE
    warp = H_CELTLINE + H_CELTSDF + H_NEON + H_HASH + H_HSV + H_ROT + CAUSE + """shader_body
{
""" + C0 + MODEW(4) + """    float base = q11 * 0.04 + floor(q10 / 8.0) * 0.21 + q24 * 0.37;
    float dropk = step(q30, 3.5);
    float3 nA = bc_hsv(base, 0.85, 1.0);
    float3 nB = bc_hsv(base + 0.40, 0.85, 1.0);
    float3 nC = bc_hsv(base + 0.70, 0.85, 1.0);
    float3 col = bc_hsv(base + 0.62, 0.8, 0.05) * (1.0 + 0.8 * smoothstep(0.5, 0.0, length(c)));
    if (m0 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float3 ro = float3(0.0, -0.42, -2.6);
        float3 rd = normalize(float3(c.x, c.y + 0.10, 1.25));
        float tb = 99.0;
        float3 hit = float3(0.0, 0.0, 0.0);
        float fi = 0.0;
        for (int i = 0; i < 5; i++)
        {
            float th = q18 * 0.9 + fi * 1.2566371;
            float3 n = float3(sin(th), 0.0, cos(th));
            float3 P = n * 0.95;
            float dn = dot(rd, n);
            dn = lerp(dn, 0.0001, step(abs(dn), 0.0001));
            float t = dot(P - ro, n) / dn;
            float3 hp = ro + rd * t;
            float2 lq = float2(dot(hp - P, float3(cos(th), 0.0, -sin(th))), hp.y) / 0.62;
            float inp = step(abs(lq.x), 0.5) * step(abs(lq.y), 0.5) * step(0.0, t);
            float nearer = inp * step(t, tb);
            tb = lerp(tb, t, nearer);
            hit = lerp(hit, float3(lq.x * sign(-dn), lq.y, fi), nearer);
            fi += 1.0;
        }
        float hitp = step(tb, 98.0);
        float di = hit.z + floor(q10 / 4.0);
        di = di - 8.0 * floor(di / 8.0);
        float flare = step(abs(hit.z - floor(bc_hash(float2(q20, 1.0)) * 5.0)), 0.5) * q19;
        float3 pc = bc_hsv(base + hit.z * 0.2, 0.85, 1.0);
        float ln = bc_ln(bc_celtline(hit.xy * 1.05 * (1.0 + 0.05 * q1), di));
        float fr = bc_box(hit.xy, 0.48, 0.012);
        float3 panel = pc * 0.07 + pc * (ln * 1.1 + bc_halo(bc_celtsdf(hit.xy * 1.05, di))) * (1.0 + flare) + pc * fr;
        panel *= 1.0 / (1.0 + max(tb - 2.0, 0.0) * 0.6);
        h += panel * hitp;
        float2 sp = bc_rot(c - float2(0.0, -0.02), q11 * 0.7) / (0.20 * (1.0 + 0.12 * q1));
        float holo = bc_ln(bc_celtline(sp, 0.0)) * (0.75 + 0.25 * step(0.5, frac(c.y * 180.0 - q11 * 3.0)));
        h += nA * holo * 0.9 * (1.0 - hitp * 0.6);
        col += h * m0;
    }
    if (m1 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float hz = -0.03;
        float fy = c.y - hz;
        float dz = 0.12 / max(fy, 0.002);
        float2 gp = float2(c.x * dz, dz + q31 * 1.4) * 5.0;
        float2 gf = abs(frac(gp) - float2(0.5, 0.5));
        float grid = smoothstep(0.035 * dz + 0.01, 0.0, 0.5 - max(gf.x, gf.y));
        float2 gid = floor(gp);
        float isd = step(0.70, bc_hash(gid + float2(3.0, 0.0)));
        float gdi = floor(bc_hash(gid) * 7.99);
        float inlay = bc_ln(bc_celtline((frac(gp) - float2(0.5, 0.5)) * 1.1, gdi)) * isd;
        float spk = step(0.95, bc_hash(gid + float2(q28, 5.0))) * q21;
        float fade = saturate(fy * 6.0);
        float3 fl = (nB * grid * 0.9 + nA * inlay * 0.9 + float3(1.0, 1.0, 1.0) * spk * isd * 0.6) * fade;
        float2 sv = c - float2(0.0, hz - 0.10);
        float sd = length(sv);
        float sun = smoothstep(0.205, 0.198, sd) * step(0.30, frac(sv.y * 22.0 - q11 * 0.4) + smoothstep(-0.02, -0.12, sv.y));
        float3 sky = lerp(bc_hsv(base + 0.8, 0.8, 0.22), bc_hsv(base + 0.6, 0.9, 0.04), saturate((hz - c.y) * 3.0));
        float2 rp = bc_rot(sv, q11 * 0.1) / 0.40;
        float rl = bc_ln(bc_celtline(rp, 1.0));
        sky = lerp(sky, lerp(nC * 0.85, nA, rl), sun);
        sky += nC * 0.35 * smoothstep(0.30, 0.20, sd) * (1.0 - sun) * step(c.y, hz);
        h = lerp(sky, fl, step(hz, c.y));
        col += h * m1;
    }
    if (m2 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float di = floor(q10 / 4.0) + 1.0;
        di = di - 5.0 * floor(di / 5.0);
        di = lerp(di, 7.0, step(4.5, di));
        float2 sway = float2(sin(q11 * 0.6), cos(q11 * 0.45)) * 0.02;
        float spread = 0.012 + 0.03 * q1 + 0.02 * q23;
        float fl = 0.0;
        for (int l = 0; l < 6; l++)
        {
            float2 lp = bc_rot(c - sway * (fl - 2.5) * 2.0 - float2(1.0, 0.6) * spread * (fl - 2.5), 0.03 * (fl - 2.5) * sin(q11 * 0.3)) / (0.52 * (1.0 + 0.02 * fl));
            float sd = bc_celtsdf(lp, di);
            float ring = smoothstep(0.035, 0.0, abs(sd - 0.30)) * step(fl, 4.5);
            float front = bc_ln(bc_celtline(lp, di)) * step(4.5, fl);
            h += bc_hsv(base + fl * 0.11, 0.85, 1.0) * (ring * (0.45 + 0.08 * fl) + front * 0.85);
            fl += 1.0;
        }
        h *= 0.9 + 0.1 * step(0.5, frac(c.y * 160.0 + q11 * 2.0));
        col += h * m2;
    }
    if (m3 > 0.001)
    {
        float3 h = float3(0.0, 0.0, 0.0);
        float di = floor(q10 / 3.0) + 3.0;
        di = di - 5.0 * floor(di / 5.0);
        di = lerp(di, 6.0, step(3.5, di));
        float4 hx = bc_hexc(c * 14.0);
        float2 hid = hx.zw;
        float hs = bc_hash(hid);
        float ex = saturate(0.5 + 0.5 * sin(q11 * 0.5 + length(hid) * 0.15)) * 0.8 + q23 * 1.5 + 0.25 * q19 * step(0.7, hs);
        float2 cen = hid / 14.0;
        float2 off = normalize(cen + float2(0.0001, 0.0)) * ex * 0.05 * (0.5 + hs);
        float2 lp = (bc_rot(hx.xy, ex * (hs - 0.5) * 3.0) / (1.0 - 0.25 * saturate(ex))) / 14.0 + cen;
        float2 sp = (lp - off) / 0.52;
        float lv = bc_ln(bc_celtline(sp, di));
        float edge = smoothstep(0.47, 0.44, bc_hexd(bc_rot(hx.xy, ex * (hs - 0.5) * 3.0) / (1.0 - 0.25 * saturate(ex))));
        float3 sc = lerp(nA, bc_hsv(hs + q11 * 0.2, 0.9, 1.0), dropk);
        h += sc * lv * edge + nB * 0.10 * edge * saturate(ex) + nC * smoothstep(0.02, 0.0, abs(bc_hexd(hx.xy) - 0.46)) * 0.25 * saturate(ex);
        col += h * m3;
    }
    ret = col;
}
"""
    return warp, comp_k(0.8, 0.4, 0.03)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)

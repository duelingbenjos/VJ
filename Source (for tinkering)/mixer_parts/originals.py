"""Mixer SOURCES taken from the pictures of the original presets that the Mixer did not have yet (28 Nov 2026, Benji:
"our sources are missing some elements from the original presets, like the saints and the quarternions").

    saints    28 Saint of the Bog: the saints in real stained glass in the hexagon window, rays turning round it,
              the glass breaking down into leaded pixels and building back up as the next saint
    bridge    59 Hamilton's Bridge: Broom Bridge over the canal at night, the formula cut in the stone lighting up
              a stroke a kick
    chalk     59 Hamilton's Bridge: Hamilton in chalk on a slate, the formula over him, a wire globe beside him
    hopf      121 Flash of Genius: the Hopf torus, rainbow fibres winding round it
    gimbal    121 Flash of Genius: three gimbal rings turning inside each other; on the drop two line up and lock
    slerp     121 Flash of Genius: a grid of wire cubes turning smoothly to a new orientation on every capped flash
    arrows    121 Flash of Genius: Hamilton's portrait as a field of little turning arrows that snap outward on the kick
  and (second batch, below the second NEEDS):
    teapots   65 Flying Teapots        stamps    66 Stamp Album           fireworks 73 Fireworks over the Bog
    fields    77 Forty Shades          postcard  78 Greetings from ...    moonlake  60 Rave Away
    goodroom  22 The Good Room         landmarks 24 Landmarks in Weather  dancefloor 75 Flower of Life Dancefloor
    suits     21 Suit Marquee          canyon    40 Stack Canyon
Skipped on purpose (28 Nov): 04 (the symbol is "celtic", the stones are in "landmarks"), 08 (its item is "heels", and
its lettering is not on the approved list), 10 (four user-logo sheets, over a source's two), 29 (pictures already in
"puca" / "celtic"; the blocks are the "teletext" look), 43 (four sheets; its objects are in "goodroom"), 48 and 52
(their pictures are lettering off the approved list: NO MINK, the wordmark), 46 / 67 / 86 (covered by "errortext" and
the ttx* sources, or captions off the approved list), 88 (the weather is "ttxweather"), 06 (three sheets, and its
NEWGRANGE FASHION WEEK title is off the list).

These keep THE PART CONTRACT at the top of mixer.py: each sets s from c, reads only the shared q-variables, and sits
on near black. The presets' own counters (59's ra / rb / rc, 121's fa / fb / fg and sl) are rebuilt from shared ones:
pictures.py's pic_kaxes() for 59's kick-stepped axes, org_clk() here for 121's clocks, mx_since_flash() for the slerp.
Helper names added here start with org_; builder atlases are reused under their own content (merged by mixer.py).
On-screen text: the formula i2 = j2 = k2 = ijk = -1 (bc_words8 cell 9, the plaque on Broom Bridge); the stamps' EIRE
and 200; the postcard's "Greetings from" and KILKENNY; and the slogan of the visit (bc_slogans) in suits and canyon.
"""
from build_presets6 import H_HEADS, H_W8
from places import H_SAINT_RGB
from mixer import _indent


NEEDS = {
    "org_heads": H_HEADS,        # bc_heads(p, k): traced portraits (7 Hamilton); 0 background, 0.25..1 his tones
    "org_words8": H_W8,          # bc_words8(p, k): cell 9 is the formula
    "org_saint": H_SAINT_RGB,    # bc_saint(p, k): four saints in stained glass, in colour (places.py)
    # 121's clocks (fa, fb, fg there: 0.25 + 0.6 energy + 1.6 flash a second): the time, the bass travel, and a lurch
    # eased in after each capped flash
    "org_clk": """float org_clk()
{
    return q11 * 0.25 + q4 * 0.9 + 0.12 * (q10 - q9);
}
""",
    "org_quat": """float org_tor(float3 p, float R, float r)
{
    return length(float2(length(p.xz) - R, p.y)) - r;
}
float3 org_qrot(float4 q, float3 v)
{
    float3 t = 2.0 * cross(q.xyz, v);
    return v + q.w * t + cross(q.xyz, t);
}
float4 org_qrand(float k)
{
    float3 ax = normalize(float3(bc_hash(float2(k, 1.0)), bc_hash(float2(k, 2.0)), bc_hash(float2(k, 3.0))) - float3(0.5, 0.5, 0.5) + float3(0.001, 0.0, 0.0));
    float an = 1.2 + 2.0 * bc_hash(float2(k, 4.0));
    return float4(ax * sin(an * 0.5), cos(an * 0.5));
}
float4 org_slerp(float4 a, float4 b, float t)
{
    float d = dot(a, b);
    b = lerp(b, -b, step(d, 0.0));
    d = abs(d);
    float th = acos(clamp(d, -1.0, 1.0));
    float sn = sin(th);
    float4 r = lerp(lerp(a, b, t), (a * sin((1.0 - t) * th) + b * sin(t * th)) / max(sn, 0.0001), step(0.001, sn));
    return normalize(r);
}
float2 org_gim(float3 p, float3 an)
{
    float3 q = p;
    q.xz = bc_rot(q.xz, an.x);
    float d0 = org_tor(float3(q.x, q.z, q.y), 1.25, 0.055);
    q.yz = bc_rot(q.yz, an.y);
    float d1 = org_tor(float3(q.x, q.z, q.y), 1.0, 0.055);
    q.xz = bc_rot(q.xz, an.z);
    float d2 = org_tor(float3(q.x, q.z, q.y), 0.75, 0.055);
    float d = min(d0, min(d1, d2));
    return float2(d, lerp(lerp(2.0, 1.0, step(d1, d2)), 0.0, step(d0, min(d1, d2))));
}
float3 org_night(float2 c)
{
    float3 bg = lerp(float3(0.01, 0.01, 0.035), float3(0.04, 0.025, 0.09), saturate(0.4 - c.y * 1.5));
    return bg + float3(0.9, 0.9, 1.0) * step(0.998, bc_hash(floor(c * 260.0))) * (0.25 + 0.7 * q21);
}
""",
}
NEED_DEPS = {"org_quat": ["hash", "rot"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= 28 Saint of the Bog
# The hexagon window, half as big again as in 28 so the saints read: Patrick, Brigid, Brigid again and Columba in
# real stained glass (places.py), dim rays in the window's colours turning round it with the bass (a new set of colours on each drop), the cyan and pink
# frames, a ring of dots and four little diamonds going round. The glass breaks down into big leaded pixels and
# builds back up as the next saint (every 3.5 units of the bass travel, about five seconds while the tune runs); a
# snare knocks it briefly into pixels; the kick lifts the glass and the frame a little. The haze is kept dark and the
# rays dim, so the window carries it.
src("saints", "Saints in glass", "a saint in stained glass in a hexagon window, breaking into leaded pixels and back as the next saint",
    "28 Saint of the Bog", ["org_saint", "hash", "hsv"], """float2 w = c / 1.45;
float hz = tex2D(sampler_noise_hq, w * 0.6 + float2(q11 * 0.015, q11 * 0.01)).x;
float3 o = lerp(float3(0.015, 0.01, 0.08), float3(0.06, 0.05, 0.20), hz * 0.7) * (0.55 + 0.45 * smoothstep(0.5, -0.3, w.y));
float r = length(w);
float a = atan2(w.y, w.x);
float rk = a * 3.8197 + q4 * 0.25;
float ri = floor(rk);
float rlen = 0.40 + 0.04 * q1 + 0.04 * bc_hash(float2(ri, 1.0));
float rays = step(0.50, frac(rk)) * smoothstep(0.16, 0.19, r) * smoothstep(rlen, rlen - 0.02, r);
float3 rc = lerp(bc_hsv(frac(ri * 0.25 + q11 * 0.05 + q24 * 0.125), 0.9, 1.0), float3(1.0, 1.0, 1.0), step(0.75, frac(ri * 0.25)));
o = lerp(o, rc * 0.17, rays * (1.0 - 0.6 * smoothstep(0.2, 0.5, r)));
float2 hq = abs(w);
float hd = max(hq.x * 0.8660254 + hq.y * 0.5, hq.y);
o = lerp(o, float3(0.01, 0.0, 0.03), step(hd, 0.17));
o += float3(0.2, 0.9, 1.0) * smoothstep(0.006, 0.0, abs(hd - 0.172)) * (0.9 + 0.3 * q1);
o += float3(1.0, 0.2, 0.8) * smoothstep(0.005, 0.0, abs(hd - 0.185 - 0.01 * q1)) * 0.9;
o += bc_hsv(frac(a * 0.159 + q11 * 0.1), 0.8, 0.8) * smoothstep(0.006, 0.0, abs(r - 0.45)) * step(0.7, frac(a * 9.549 - q11 * 0.6));
float fi = 0.0;
for (int k = 0; k < 4; k++)
{
    float da = fi * 1.5708 + q11 * 0.8;
    float2 dp = w - float2(cos(da), sin(da)) * 0.36;
    o = lerp(o, bc_hsv(frac(fi * 0.25 + q11 * 0.1), 0.6, 0.9), step(abs(dp.x) + abs(dp.y), 0.016 + 0.008 * q1));
    fi += 1.0;
}
float sph = q4 / 3.5;
float sn = floor(sph + q12 * 7.0);
float tr = smoothstep(0.62, 1.0, frac(sph));
float blk = sin(3.14159 * tr);
float pix = max(lerp(1.0 / 1024.0, 1.0 / 11.0, blk * blk), q19 * q19 / 36.0);
float2 sp = w / (0.40 * (1.0 + 0.04 * q1));
float2 pg = (sp + float2(0.5, 0.5)) / pix;
float2 pq = (floor(pg) + float2(0.5, 0.5)) * pix - float2(0.5, 0.5);
float si = sn - 4.0 * floor(sn / 4.0);
float sj = si + 1.0 - 4.0 * step(2.5, si);
float3 glass = lerp(bc_saint(pq, si), bc_saint(pq, sj), step(0.5, tr));
float2 pf = abs(frac(pg) - float2(0.5, 0.5));
float lead = smoothstep(0.40, 0.47, max(pf.x, pf.y)) * smoothstep(1.0 / 300.0, 1.0 / 60.0, pix);
glass *= (0.62 + 0.10 * q1) * (1.0 - 0.8 * lead);
s = lerp(o, glass, step(hd, 0.165));
""")

# ================================================================= 59 Hamilton's Bridge
# Broom Bridge over the Royal Canal at night, its reflection rippling below, and the plaque's formula cut in the
# stone, lighting up from the left a stroke a kick (all lit on every fifth); a snare flares it, the water shimmers in
# the visit's neon, stars glint on the hats; the colours move on with each drop.
src("bridge", "Broom Bridge", "the bridge over the canal at night, the formula in the stone lighting a stroke a kick",
    "59 Hamilton's Bridge", ["org_words8", "hash", "hsv", "mx_kicks"], """float hb = frac(0.55 + q24 * 0.19);
float3 neon = bc_hsv(hb, 0.75, 1.0);
float3 warm = bc_hsv(hb + 0.52, 0.7, 1.0);
float3 o = lerp(float3(0.015, 0.015, 0.05), float3(0.05, 0.035, 0.11), saturate(0.3 - c.y * 2.0));
o += float3(1.0, 1.0, 1.0) * step(0.9985, bc_hash(floor(c * 240.0))) * (0.3 + 0.8 * q21);
float below = step(0.085, c.y);
float2 bq = float2(c.x + below * 0.008 * sin(c.y * 120.0 + q11 * 3.0), 0.085 - abs(c.y - 0.085));
float arch = step(length(float2(bq.x, (bq.y - 0.085) * 1.5)), 0.17);
float deck = step(-0.15, bq.y) * (1.0 - arch);
float stone = 0.72 + 0.28 * tex2D(sampler_noise_hq, bq * float2(2.0, 5.0)).x;
float3 br = lerp(float3(0.40, 0.38, 0.44), float3(0.46, 0.44, 0.50), step(bq.y, -0.135)) * stone * (1.0 - 0.55 * below);
br *= 0.40 + 0.60 * step(0.06, abs(frac(bq.y * 26.0) - 0.5)) * step(0.03, abs(frac(bq.x * 9.0 + 0.5 * floor(bq.y * 26.0)) - 0.5));
float rr = length(float2(bq.x, (bq.y - 0.085) * 1.5));
float ring = step(rr, 0.215);
br *= 1.0 + ring * (0.12 * step(0.10, abs(frac(atan2(0.085 - bq.y, bq.x) * 4.14) - 0.5)) - 0.30 * step(0.205, rr));
float kk = mx_kicks();
float reveal = saturate((kk - 5.0 * floor(kk / 5.0)) * 0.25 + 0.45 - (c.x + 0.20) * 2.2);
float wd = bc_words8((bq - float2(0.0, -0.088)) / float2(0.40, 0.10), 9.0);
br = lerp(br, warm * (0.06 + 0.95 * reveal) * (1.0 + 0.4 * q19) * (1.0 - 0.5 * below), wd);
o += neon * 0.08 * below * (0.5 + 0.5 * sin(c.y * 300.0 + q11 * 2.0));
o += neon * 0.25 * below * step(0.985 - 0.02 * q21, bc_hash(floor(float2(c.x * 200.0, c.y * 90.0)) + float2(floor(q11 * 6.0), 0.0)));
s = lerp(o, br, deck);
""")

# Hamilton in chalk on a slate (his traced portrait, hatched; the hatching redrawn on each kick), the formula written
# over him, a small wire globe turning beside him about a new axis on every kick, its lines flaring on the snare.
src("chalk", "Hamilton in chalk", "Hamilton in chalk on a slate under the formula, the hatching redrawn on each kick, a globe beside him",
    "59 Hamilton's Bridge", ["org_heads", "org_words8", "pic_kaxes", "pic_hamilton", "hsv"], """float3 ax = pic_kaxes();
float hb = frac(0.55 + q24 * 0.19);
float3 neon = bc_hsv(hb, 0.75, 0.9);
float v = bc_heads((c - float2(-0.20, -0.03)) / 0.50, 7.0);
float2 nz = c * 3.0 + float2(floor(q2) * 0.37, floor(q2) * 0.21);
float hatch = step(frac((c.x + c.y) * 95.0 + 0.3 * tex2D(sampler_noise_lq, nz).x), 0.10 + 0.8 * saturate((v - 0.25) / 0.75)) * step(0.12, v);
float3 o = float3(0.045, 0.065, 0.065) * (0.8 + 0.4 * tex2D(sampler_noise_hq, c * 1.5).x);
o = lerp(o, float3(0.80, 0.82, 0.76), hatch * 0.8);
o += neon * pic_globe((c - float2(0.25, -0.07)) / 0.11, 0.0, 6.0, ax) * (0.8 + 0.5 * q19);
float form = bc_words8((c - float2(0.0, 0.19)) / float2(0.676, 0.169), 9.0);
s = lerp(o, float3(0.90, 0.91, 0.86), form);
""")

# ================================================================= 121 Flash of Genius
# The Hopf torus: the circles quaternions wind round a doughnut, rainbow fibres flowing round it, the camera drifting
# with the clocks. The kick swells it a little, the snare brightens the fibres, a drop fattens it.
# 30 Nov: the march stops once it has reached the surface or gone past everything (tt > 9 is never drawn), same picture.
src("hopf", "Hopf torus", "a doughnut wound with rainbow fibres, swelling on the kick, fibres brightening on the snare",
    "121 Flash of Genius", ["org_quat", "org_clk", "hsv"], """float fa = org_clk();
float fb = fa * 0.73;
float3 bg = org_night(c);
float3 ro = float3(0.0, 0.0, -3.4);
float3 rd = normalize(float3(c.x * 1.6, c.y * 1.6, 1.0));
ro.yz = bc_rot(ro.yz, 0.7 + fa * 0.35);
rd.yz = bc_rot(rd.yz, 0.7 + fa * 0.35);
ro.xz = bc_rot(ro.xz, fb * 0.4);
rd.xz = bc_rot(rd.xz, fb * 0.4);
float tr = 0.42 * (1.0 + 0.08 * q1) + 0.30 * q23;
float tt = 0.0;
for (int i = 0; i < 48; i++)
{
    float td = org_tor(ro + rd * tt, 1.0, tr);
    tt += td;
    if (td < 0.00001 || tt > 9.0)
    {
        break;
    }
}
float3 p = ro + rd * tt;
float got = step(org_tor(p, 1.0, tr), 0.01) * step(tt, 9.0);
float tu = atan2(p.z, p.x);
float tv = atan2(p.y, length(p.xz) - 1.0);
float f1 = (tu + tv) * 0.1591549 * 9.0 + q11 * 0.18;
float f2 = (tu - tv) * 0.1591549 * 9.0 - q11 * 0.10;
float l1 = smoothstep(0.16, 0.06, abs(frac(f1) - 0.5));
float l2 = smoothstep(0.08, 0.02, abs(frac(f2) - 0.5));
float e = 0.003;
float3 n = normalize(float3(org_tor(p + float3(e, 0.0, 0.0), 1.0, tr) - org_tor(p - float3(e, 0.0, 0.0), 1.0, tr), org_tor(p + float3(0.0, e, 0.0), 1.0, tr) - org_tor(p - float3(0.0, e, 0.0), 1.0, tr), org_tor(p + float3(0.0, 0.0, e), 1.0, tr) - org_tor(p - float3(0.0, 0.0, e), 1.0, tr)));
float lam = saturate(dot(n, -normalize(float3(-0.5, -0.7, -0.6))) * 0.5 + 0.5);
float3 tc = float3(0.08, 0.05, 0.15) * (0.35 + lam) + bc_hsv(floor(f1) / 9.0 + q11 * 0.02, 0.85, 1.0) * l1 * (0.45 + 0.6 * lam) * (1.0 + 0.3 * q19) + float3(0.6, 0.7, 1.0) * l2 * 0.35 * lam;
s = lerp(bg + float3(0.12, 0.05, 0.22) * smoothstep(0.45, 0.0, length(c)) * 0.3, tc, got);
""")

# The gimbal: three rings, gold, pink and cyan, turning inside each other (the problem quaternions solve). For the
# first four capped flashes after a drop the middle ring swings flat and two rings lock together; the snare glints on
# them; the formula hangs above.
# 30 Nov: the march stops once it has reached a ring or gone past everything (tt > 9 is never drawn), same picture.
src("gimbal", "Gimbal lock", "three gimbal rings turning inside each other; on the drop two line up and lock, the formula above",
    "121 Flash of Genius", ["org_quat", "org_clk", "org_words8", "mx_dropwin"], """float fa = org_clk();
float drp = mx_dropwin(4.0);
float3 i3 = float3(0.15, 0.85, 1.0);
float3 j3 = float3(1.0, 0.25, 0.70);
float3 k3 = float3(1.0, 0.80, 0.20);
float3 bg = org_night(c);
float3 an = float3(fa * 0.8, lerp(fa * 0.73 * 0.9, 1.5708, drp * smoothstep(0.0, 1.0, 1.0 - q23 * 0.5)), fa * 1.31 * 1.1);
float3 ro = float3(0.0, 0.0, -3.3);
float3 rd = normalize(float3(c.x * 1.6, c.y * 1.6, 1.0));
ro.yz = bc_rot(ro.yz, 0.35);
rd.yz = bc_rot(rd.yz, 0.35);
float tt = 0.0;
for (int i = 0; i < 52; i++)
{
    float td = org_gim(ro + rd * tt, an).x;
    tt += td * 0.95;
    if (td < 0.00001 || tt > 9.0)
    {
        break;
    }
}
float3 p = ro + rd * tt;
float2 gd = org_gim(p, an);
float got = step(gd.x, 0.02) * step(tt, 9.0);
float2 e = float2(0.003, -0.003);
float3 n = normalize(e.xyy * org_gim(p + e.xyy, an).x + e.yyx * org_gim(p + e.yyx, an).x + e.yxy * org_gim(p + e.yxy, an).x + e.xxx * org_gim(p + e.xxx, an).x);
float3 L = normalize(float3(0.5, -0.7, -0.5));
float lam = saturate(dot(n, L));
float spec = pow(saturate(dot(reflect(rd, n), L)), 24.0);
float3 rc = lerp(lerp(k3, j3, step(0.5, gd.y)), i3, step(1.5, gd.y));
float3 o = lerp(bg, rc * (0.18 + 0.80 * lam) + float3(1.0, 1.0, 1.0) * spec * (0.6 + 0.5 * q19), got);
o += rc * 0.10 * smoothstep(0.3, 0.0, gd.x) * (1.0 - got);
s = lerp(o, float3(0.9, 0.86, 0.72), bc_words8((c - float2(0.0, 0.235)) / float2(0.40, 0.10), 9.0));
""")

# Slerp: a grid of wire cubes, all turning smoothly from one orientation to the next on every capped flash, the turn
# running across the grid in a wave; the edges in i, j and k's colours, brightening on the snare.
# 30 Nov: an edge's colour depends only on its axis, so it is worked out 3 times a pixel, not 12; same picture.
src("slerp", "Slerp cubes", "a grid of wire cubes turning smoothly to a new orientation on every flash, in a wave across",
    "121 Flash of Genius", ["org_quat", "mx_since", "hsv"], """float3 i3 = float3(0.15, 0.85, 1.0);
float3 j3 = float3(1.0, 0.25, 0.70);
float3 k3 = float3(1.0, 0.80, 0.20);
float sl = saturate(mx_since_flash() * 1.4);
float2 gq = (c + float2(0.5, 0.25)) / 0.125;
float2 gid = floor(gq);
float2 gl = (frac(gq) - float2(0.5, 0.5)) * 0.125;
float tw = smoothstep(0.0, 1.0, saturate(sl * 1.8 - (gid.x + gid.y) * 0.07));
float4 qq = org_slerp(org_qrand(q10 - 1.0 + floor(q12 * 70.0)), org_qrand(q10 + floor(q12 * 70.0)), tw);
float3 o = org_night(c);
float3 ax = org_qrot(qq, float3(1.0, 0.0, 0.0)) * 0.034;
float3 ay = org_qrot(qq, float3(0.0, 1.0, 0.0)) * 0.034;
float3 az = org_qrot(qq, float3(0.0, 0.0, 1.0)) * 0.034;
float fa = 0.0;
for (int i = 0; i < 3; i++)
{
    float fj = 0.0;
    float3 ec = lerp(lerp(i3, j3, step(0.5, fa)), k3, step(1.5, fa)) * 0.5 + bc_hsv((gid.x + gid.y) * 0.07 + q11 * 0.05 + fa * 0.12, 0.8, 0.7);
    for (int j = 0; j < 4; j++)
    {
        float s1v = step(0.5, frac(fj * 0.5)) * 2.0 - 1.0;
        float s2v = step(1.5, fj) * 2.0 - 1.0;
        float3 A = lerp(lerp(float3(-1.0, s1v, s2v), float3(s1v, -1.0, s2v), step(0.5, fa)), float3(s1v, s2v, -1.0), step(1.5, fa));
        float3 B = lerp(lerp(float3(1.0, s1v, s2v), float3(s1v, 1.0, s2v), step(0.5, fa)), float3(s1v, s2v, 1.0), step(1.5, fa));
        float3 ra3 = ax * A.x + ay * A.y + az * A.z;
        float3 rb3 = ax * B.x + ay * B.y + az * B.z;
        float2 sa = ra3.xy / (1.0 + ra3.z * 3.0);
        float2 sb = rb3.xy / (1.0 + rb3.z * 3.0);
        float2 pa = gl - sa;
        float2 ba = sb - sa;
        float dseg = length(pa - ba * saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001)));
        o += ec * (smoothstep(0.0022, 0.0008, dseg) * (0.85 + 0.6 * q19) + smoothstep(0.010, 0.0, dseg) * 0.10);
        fj += 1.0;
    }
    fa += 1.0;
}
s = o;
""")

# Hamilton's portrait as a field of little arrows, each turned by its own tone and all turning with the clock;
# on the kick they snap outward from the middle, then settle back.
src("arrows", "Arrow portrait", "Hamilton's portrait as a field of little turning arrows that snap outward on each kick",
    "121 Flash of Genius", ["org_heads", "org_quat", "org_clk", "hsv"], """float fa = org_clk();
float2 vg = c * 56.0;
float2 vf = frac(vg) - float2(0.5, 0.5);
float2 cc = (floor(vg) + float2(0.5, 0.5)) / 56.0;
float hv = bc_heads((cc - float2(0.0, 0.02)) / 0.62, 7.0);
float tone = saturate((hv - 0.25) / 0.75) * step(0.12, hv);
float aw = fa * 0.8 + tone * 6.2832 + lerp(0.0, atan2(cc.y, cc.x) - fa * 0.8 - tone * 6.2832, q1 * 0.85);
float2 dir = float2(cos(aw), sin(aw));
float al = dot(vf, dir);
float ac = dot(vf, float2(-dir.y, dir.x));
float ln = 0.12 + 0.26 * tone;
float arw = step(abs(ac), 0.08) * step(abs(al), ln) + step(abs(ac), (ln + 0.14 - al) * 0.75) * step(ln - 0.02, al) * step(al, ln + 0.14);
s = org_night(c) * 0.6 + lerp(bc_hsv(aw * 0.1591549, 0.75, 1.0), float3(1.0, 0.97, 0.9), tone * tone) * saturate(arw) * (0.14 + 1.7 * tone);
""")


# ================================================================= the other originals (28 Nov, second batch)
import textwrap
from build_presets import H_KNOT
from build_presets6 import H_TRACE, H_W9
from build_presets3 import morph
from build_presets9c import INK
from build_presets9d import H_HEXN
from photo_tiles import H_PH_HOME, H_PH_HOME_SDF, H_PH_INK, phmorph
from places import H_PHL, H_PHLSDF, NLAND

# the builders' melts (one photograph into the next through their distance fields), at the parts' own indent
PHMORPH = textwrap.dedent(phmorph("bc_ph_home", "bc_ph_homed", "2.4", "0.0", 16))
LMORPH = textwrap.dedent(morph("bc_ph_landsdf", "4.5", "0.0", NLAND))

NEEDS.update({
    "org_trace": H_TRACE,        # bc_trace(p, k): 2 the brown teapot, 3 the white teapot and sugar bowl
    "org_words9": H_W9,          # bc_words9(p, k): 0 EIRE, 1 200, 13 Greetings from, 14 KILKENNY
    "org_knot": H_KNOT,          # sampler_fw_bc_knot: the knotwork tile
    "org_home": H_PH_HOME + H_PH_HOME_SDF + H_PH_INK,    # the Good Room's sixteen photographed things, their outlines, the china inks
    "org_land": H_PHL + H_PHLSDF,                        # the photographed landmarks and their outlines (10 is the bolt)
    "org_ink": INK,              # bc_ink(suit, dropk): red for hearts and diamonds, bone for spades and clubs
    "org_wing": """float org_wing(float2 p, float flap)
{
    float w = p.x;
    float up = -0.30 * flap * sin(w * 3.14159) - 0.02;
    float lo = up + 0.14 + 0.07 * abs(sin(w * 12.57)) * (1.0 - w);
    return step(0.0, w) * step(w, 1.0) * step(up, p.y) * step(p.y, lo);
}
""",
    # 73's shell: a burst of rays age seconds old (1.6 s of life), its place and colour from the seed
    "org_fire": """float3 org_shell(float2 p, float age, float seed, float scale)
{
    float life = saturate(age / 1.6);
    float2 ctr = float2((bc_hash(float2(seed, 1.0)) - 0.5) * 0.8, -0.14 + (bc_hash(float2(seed, 2.0)) - 0.5) * 0.14) * (1.0 - step(1.5, scale));
    float2 d = (p - ctr - float2(0.0, 0.10 * life * life)) / scale;
    float r = length(d);
    float a = atan2(d.y, d.x) * 0.1591549;
    float n = 30.0 + floor(bc_hash(float2(seed, 3.0)) * 4.0) * 10.0;
    float head = 0.26 * (1.0 - exp(-life * 3.5));
    float ray = smoothstep(0.34, 0.06, abs(frac(a * n + bc_hash(float2(seed, 9.0))) - 0.5));
    float streak = smoothstep(head + 0.004, head - 0.012, r) * smoothstep(head * (0.25 + 0.6 * life), head * 0.9, r);
    float tw = 0.6 + 0.4 * step(0.4, bc_hash(float2(floor(a * n), floor(q11 * 20.0) + q28)));
    float fade = (1.0 - life) * (1.0 - life) * step(age, 1.6);
    float3 c1 = bc_hsv(bc_hash(float2(seed, 5.0)) + q24 * 0.13, 0.75, 1.0);
    return lerp(float3(1.0, 1.0, 1.0), c1, saturate(life * 2.5)) * ray * streak * tw * fade * 1.6 + c1 * smoothstep(head * 0.9, 0.0, r) * fade * 0.20;
}
""",
    # 78's seven little scenes for inside the letters: sunset, sea, fields, rainbow, night sky, fireworks, op-art
    "org_scene": """float3 org_scene(float2 p, float k)
{
    float3 a = lerp(lerp(float3(1.0, 0.75, 0.25), float3(0.85, 0.15, 0.35), saturate(p.y * 2.0 + 0.5)), float3(1.0, 0.95, 0.6), smoothstep(0.16, 0.14, length(p - float2(0.0, 0.05))));
    float3 b = lerp(float3(0.05, 0.35, 0.65), float3(0.75, 0.95, 1.0), step(0.5, frac(p.y * 9.0 + 0.3 * sin(p.x * 14.0 + q11 * 2.0 + p.y * 30.0))));
    float3 d = bc_hsv(0.25 + 0.12 * step(0.5, frac(p.x * 5.0 + p.y * 3.0)), 0.7, 0.45 + 0.4 * step(0.5, frac(p.x * 3.0 - p.y * 6.0 + q11 * 0.1)));
    float3 e = bc_hsv(length(p - float2(0.0, 0.35)) * 3.0 - q11 * 0.15, 0.85, 1.0);
    float3 f = float3(0.12, 0.08, 0.30) + float3(1.0, 1.0, 0.9) * step(0.985, bc_hash(floor(p * 60.0) + float2(floor(q11 * 3.0), 0.0))) + float3(1.0, 0.95, 0.8) * smoothstep(0.07, 0.06, length(p - float2(0.05, -0.08)));
    float3 g = float3(0.10, 0.05, 0.22) + bc_hsv(q2 * 0.13, 0.7, 1.0) * smoothstep(0.45, 0.1, abs(frac(atan2(p.y, p.x) * 3.82) - 0.5)) * smoothstep(0.03, 0.0, abs(length(p) - 0.30 * (1.0 - q1))) * 2.0;
    float3 h = lerp(float3(1.0, 0.9, 0.1), float3(0.05, 0.05, 0.15), abs(step(0.5, frac(atan2(p.y, p.x) * 1.9 + q11 * 0.1)) - step(0.5, frac(length(p) * 9.0 - q4 * 0.5))));
    float kk = k - 7.0 * floor(k / 7.0);
    float3 o = lerp(a, b, step(0.5, kk));
    o = lerp(o, d, step(1.5, kk));
    o = lerp(o, e, step(2.5, kk));
    o = lerp(o, f, step(3.5, kk));
    o = lerp(o, g, step(4.5, kk));
    return lerp(o, h, step(5.5, kk));
}
""",
    # 75's floor: a petal of the flower of life is a lit glass tile, the curved triangles between them dark glass
    "org_dance": H_HEXN + """float3 org_dance(float2 p, float3 cA, float3 cB, float3 cC, float dropk)
{
    float4 h = bc_hexn(p);
    float k6 = floor(atan2(h.y, h.x) / 1.0471976 + 0.5);
    float an6 = k6 * 1.0471976;
    float2 dir = float2(cos(an6), sin(an6));
    float2 m = h.zw + dir * 0.5;
    float2 perp = float2(-dir.y, dir.x);
    float2 lp = p - m;
    float hs = bc_hash(floor(m * 2.0 + float2(0.5, 0.5)));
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
    float lit = saturate(0.20 + 0.60 * kick + 0.45 * wave + 0.5 * chase);
    float glow = 0.55 + 0.45 * smoothstep(0.0, 0.13, ins);
    float3 tile = tc * lit * glow * 0.8 + float3(1.0, 0.97, 0.9) * hat * 0.8;
    float3 tri = float3(0.02, 0.015, 0.03) + tc * 0.03;
    return lerp(tri, tile, pm) + float3(1.0, 0.80, 0.40) * smoothstep(0.022, 0.0, abs(ins)) * 0.35;
}
""",
})
NEED_DEPS.update({"org_fire": ["hash", "hsv"], "org_scene": ["hash", "hsv"], "org_dance": ["hash", "hsv", "rot"],
                  "org_ink": ["hsv"], "org_home": ["hash"]})

# ================================================================= 65 Flying Teapots
# The flying-toasters screensaver with a real brown teapot and a real white one (cut from photographs) on wings, in
# the classic diagonal flight at three depths, faster with the bass. Every wing beats on the kick; on the snare one
# of them loops the loop; steam sparkles on the hats; a drop turns the flight round and they come in colours.
# 30 Nov: an empty cell (no teapot in it at that depth, about 4 in 10) skips the tracing, the wings and the colours;
# everything it worked out was multiplied by 0 before, so the picture is the same.
src("teapots", "Flying teapots", "real teapots on wings flying across at three depths, wings beating on the kick, a loop on the snare",
    "65 Flying Teapots", ["org_trace", "org_wing", "hash", "hsv", "rot"], """float rev = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
float fl = q11 * 0.15 + q4 * 0.30 + 0.03 * (q10 - q9);
float2 w = c + float2(sin(c.y * 31.0 + q11 * 6.0), cos(c.x * 23.0 - q11 * 5.0)) * (0.003 + 0.008 * q1) * q22;
float flap = cos(q2 * 3.14159) * (1.0 - q1) + 0.4 * sin(q11 * 10.0);
float3 o = float3(0.01, 0.01, 0.03) + bc_hsv(0.62 + q24 * 0.3, 0.6, 0.06) * q9 + float3(0.5, 0.5, 0.6) * step(0.9988, bc_hash(floor(w * 200.0))) * (0.5 + q21);
float2 fc = bc_rot(float2(w.x * rev, w.y), -0.50);
float fi = 0.0;
for (int i = 0; i < 6; i++)
{
    float lay = fi - 3.0 * floor(fi / 3.0);
    float sz = 0.20 - lay * 0.05;
    float2 g = float2(fc.x / (sz * 2.2) + fl * (2.0 - lay * 0.5) + fi * 0.37, fc.y / (sz * 1.7) + fi * 0.43);
    float2 id = floor(g);
    float2 p = bc_rot((frac(g) - float2(0.5, 0.5)) * float2(2.2, 1.7), 0.50) * float2(rev, 1.0);
    float show = step(0.42, bc_hash(id + float2(fi, 3.0)));
    if (show > 0.5)
    {
        p = bc_rot(p, step(abs(fi - floor(q27 * 5.99)), 0.5) * (1.0 - q19) * 6.2832 * step(0.02, q19));
        float kind = 2.0 + step(0.5, frac((fi + id.x) * 0.5));
        float v = bc_trace(p, kind);
        float tone = saturate((v - 0.25) / 0.75);
        float wg = org_wing(float2(-p.x * 1.6 - 0.05, p.y * 1.6 + 0.35), flap) * show;
        float3 body = lerp(lerp(float3(0.20, 0.08, 0.03), float3(0.95, 0.80, 0.62), tone), lerp(float3(0.25, 0.25, 0.3), float3(1.0, 1.0, 1.0), tone), step(2.5, kind));
        body = lerp(body, bc_hsv(frac(fi * 0.17 + q24 * 0.31), 0.75, 0.35 + 0.65 * tone), step(0.5, q24) * 0.8);
        float dim = 1.0 - 0.25 * lay;
        o = lerp(o, float3(0.45, 0.48, 0.60) * dim * (0.75 + 0.25 * step(0.0, p.y + 0.3)), wg * (1.0 - step(0.12, v)));
        o = lerp(o, body * dim * (0.70 + 0.12 * q9), step(0.12, v) * show);
        o += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor((p + float2(0.9, 0.2)) * 14.0) + float2(q28, fi))) * q21 * show * step(length(p + float2(-0.75, 0.25)), 0.35);
    }
    fi += 1.0;
}
s = o;
""")

# ================================================================= 66 Stamp Album
# The eight greats as definitive stamps on a dark album page: perforated edges, one ink each, the head cut in
# engraver's lines, EIRE and the value, 200. A torch moves over the page; on each kick a red postmark lands on a
# stamp; on the snare a few print in another ink; a drop reshuffles the sheet and cancels the lot.
src("stamps", "Stamp album", "a sheet of eight portrait stamps under a moving torch, a postmark landing on each kick",
    "66 Stamp Album", ["org_heads", "org_words9", "hash", "hsv", "rot"], """float2 w = c + float2(sin(c.y * 19.0 + q11 * 3.0), cos(c.x * 13.0 - q11 * 2.0)) * 0.005 * q1;
float3 page = float3(0.035, 0.034, 0.04) * (0.7 + 0.6 * tex2D(sampler_noise_hq, w * 2.0).x) + float3(0.05, 0.05, 0.06) * smoothstep(0.004, 0.0, abs(frac(w.y * 3.6 + 0.5) - 0.5) - 0.002);
float2 sg = float2(w.x / 0.224 + 2.0, w.y / 0.28 + 1.0);
float2 id = floor(sg);
float2 f = (frac(sg) - float2(0.5, 0.5)) * 1.12;
float ingrid = step(0.0, sg.x) * step(sg.x, 4.0) * step(0.0, sg.y) * step(sg.y, 2.0);
float who = id.x + id.y * 4.0 + q24 * 3.0;
who = who - 8.0 * floor(who / 8.0);
float neg = step(0.85, bc_hash(id + float2(q20, 2.0))) * step(0.3, q19);
float3 ink = bc_hsv(frac(who * 0.137 + 0.05 + 0.45 * neg), 0.80, 0.34);
float3 gum = float3(0.30, 0.285, 0.24);
float e = max(abs(f.x), abs(f.y));
float hole = step(length(frac(f * 9.0 + float2(0.5, 0.5)) - float2(0.5, 0.5)), 0.30) * step(0.46, e);
float body = step(e, 0.5) * (1.0 - hole) * ingrid;
float2 hp = f / 0.78 + float2(0.0, 0.02);
float v = bc_heads(hp, who);
float tone = saturate((v - 0.25) / 0.75);
float eng = step(frac((hp.y + 0.012 * sin(hp.x * 40.0)) * 52.0), 0.14 + 0.80 * tone);
float inner = step(e, 0.40);
float3 st = lerp(gum, lerp(lerp(ink * 0.55, gum, eng), ink * 1.5, 1.0 - step(0.12, v)), inner);
st = lerp(st, gum, bc_words9((f - float2(-0.22, -0.345)) / float2(0.32, 0.08), 0.0) * inner);
st = lerp(st, gum, bc_words9((f - float2(0.25, 0.345)) / float2(0.24, 0.06), 1.0) * inner);
float3 o = lerp(page, float3(0.0, 0.0, 0.0), 0.35 * step(max(abs(f.x + 0.012), abs(f.y - 0.012)), 0.5) * ingrid * (1.0 - body));
o = lerp(o, st, body);
float2 pmc = (float2(bc_hash(float2(q2, 1.0)), bc_hash(float2(q2, 2.0))) - float2(0.5, 0.5)) * float2(0.7, 0.36);
float2 pm = bc_rot(w - pmc, bc_hash(float2(q2, 5.0)) - 0.5);
float pr = length(pm);
float mark = smoothstep(0.006, 0.002, abs(pr - 0.085)) + smoothstep(0.004, 0.001, abs(pr - 0.060));
mark += smoothstep(0.005, 0.002, abs(frac((pm.y + 0.008 * sin(pm.x * 60.0)) * 40.0) - 0.5) * 0.025) * step(0.09, pm.x) * step(pm.x, 0.30) * step(abs(pm.y), 0.06);
o = lerp(o, float3(0.50, 0.04, 0.06), saturate(mark) * (0.55 + 0.45 * q1) * saturate(0.4 + q1 + step(q30, 3.5)));
float2 tpos = float2(0.30 * sin(q11 * 0.23) + 0.06 * sin(q11 * 1.7), 0.12 * sin(q11 * 0.31 + 1.0));
s = o * (0.40 + 0.70 * smoothstep(0.70, 0.05, length((w - tpos) * float2(0.8, 1.2))));
""")

# ================================================================= 73 Fireworks over the Bog
# Fireworks over dark water: a shell bursts on every kick (four going at once, each fading over 1.6 s), mirrored in
# the rippling water under a black bank; crackle on the snare; a drop sends up one huge one.
src("fireworks", "Fireworks", "a firework shell bursting on every kick over dark water, its reflection rippling, a huge one on the drop",
    "73 Fireworks over the Bog", ["org_fire", "mx_since", "hash", "hsv"], """float hor = 0.10;
float up = step(c.y, hor);
float2 w = float2(c.x + (1.0 - up) * 0.010 * sin(c.y * 110.0 + q11 * 2.5), hor - abs(c.y - hor));
float3 o = lerp(float3(0.015, 0.015, 0.05), float3(0.05, 0.03, 0.09), saturate(w.y * 3.0 + 0.6));
o += float3(1.0, 1.0, 1.0) * step(0.9987, bc_hash(floor(w * 240.0))) * 0.5;
float ka = mx_since_kick();
float3 fw = float3(0.0, 0.0, 0.0);
float fj = 0.0;
for (int j = 0; j < 4; j++)
{
    fw += org_shell(w, ka + fj * 0.47, q2 - fj, 1.0);
    fj += 1.0;
}
fw += org_shell(w, (1.0 - q23) * 1.6 + 0.02, q24 + 50.0, 2.2) * step(0.02, q23) * 1.1;
fw += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(w * 60.0) + float2(q20, floor(q11 * 12.0)))) * q19 * step(w.y, 0.0) * 0.8;
o += fw * 0.8 * (1.0 - 0.45 * (1.0 - up));
float bank = step(hor - 0.012 - 0.018 * tex2D(sampler_noise_hq, float2(w.x * 0.6, 0.2)).x, w.y);
s = lerp(o, float3(0.01, 0.015, 0.01), bank);
""")

# ================================================================= 77 Forty Shades
# The patchwork of fields from the air, drifting past: every field its own green, dark walls between, crop lines,
# sheep (scattering on the snare), farmhouse lights, cloud shadows. Every sixteenth capped flash the fields swap to
# colours they never were, each lighting with its own part of the music (bass, mids or highs). The kick drops the
# camera a little, the hats glint on the walls, a drop lunges in.
src("fields", "Forty shades", "the patchwork of fields from the air, sheep scattering on the snare; every so often each field lights to its own band",
    "77 Forty Shades", ["hash", "hsv", "rot"], """float fy = q11 * 0.03 + q4 * 0.07 + 0.006 * (q10 - q9);
float neonv = step(0.5, frac(floor(q10 / 16.0 + q12 * 2.0) * 0.5));
float2 w = c + float2(sin(c.y * 17.0 + q11 * 2.5), cos(c.x * 11.0 + q11 * 1.9)) * 0.003;
float2 p = bc_rot(w, 0.25 * sin(fy * 0.7)) * 5.0 * (1.0 - 0.25 * q23) + float2(fy * 2.0, fy * 1.3);
float2 ip = floor(p);
float f1 = 9.0;
float f2 = 9.0;
float2 cid = float2(0.0, 0.0);
float fi = 0.0;
for (int i = 0; i < 9; i++)
{
    float2 id = ip + float2(fi - 3.0 * floor(fi / 3.0) - 1.0, floor(fi / 3.0) - 1.0);
    float2 dv = p - id - float2(bc_hash(id), bc_hash(id + float2(17.0, 31.0)));
    float d = max(abs(dv.x), abs(dv.y)) * 0.7 + length(dv) * 0.3;
    float closer = step(d, f1);
    f2 = lerp(min(f2, d), f1, closer);
    cid = lerp(cid, id, closer);
    f1 = min(f1, d);
    fi += 1.0;
}
float h = bc_hash(cid + float2(3.0, 9.0));
float h2 = bc_hash(cid + float2(11.0, 5.0));
float edge = smoothstep(0.07, 0.025, f2 - f1);
float2 rp = bc_rot(p, h2 * 3.14);
float crop = 0.80 + 0.20 * step(0.5, frac(rp.x * (10.0 + 10.0 * h))) * step(0.5, h2);
float3 green = bc_hsv(0.31 + 0.13 * h, 0.40 + 0.30 * h2, 0.24 + 0.30 * frac(h * 7.0)) * crop;
float band = lerp(lerp(q3, q26, step(0.34, h)), q6, step(0.67, h));
float3 neon = bc_hsv(h * 3.0 + q24 * 0.19, 0.8, 0.30 + 0.12 * saturate(band - 0.6)) * crop;
float3 o = lerp(green, neon, neonv);
o = lerp(o, float3(0.008, 0.01, 0.01) + float3(0.7, 0.8, 1.0) * q21 * 0.5 * step(0.7, bc_hash(cid + float2(q28, 0.0))), edge);
float2 sg = p * 9.0 + (float2(bc_hash(floor(p * 9.0) + float2(q20, 0.0)), bc_hash(floor(p * 9.0) + float2(0.0, q20))) - float2(0.5, 0.5)) * 0.6 * q19;
float sheep = smoothstep(0.16, 0.08, length(frac(sg) - float2(0.5, 0.5) - (float2(bc_hash(floor(sg)), bc_hash(floor(sg) + float2(5.0, 1.0))) - float2(0.5, 0.5)) * 0.6)) * step(0.80, bc_hash(floor(sg) + float2(9.0, 9.0))) * step(0.55, h2) * (1.0 - edge);
o = lerp(o, float3(0.50, 0.52, 0.56), sheep * (1.0 - 0.4 * neonv));
float2 hf = floor(p * 4.0);
o += float3(1.0, 0.62, 0.22) * smoothstep(0.16, 0.0, length(frac(p * 4.0) - float2(0.5, 0.5))) * step(0.93, bc_hash(hf + float2(4.0, 7.0))) * (1.0 - edge) * (0.6 + 0.4 * sin(q11 * 3.0 + hf.x)) * (1.0 - neonv);
s = o * (1.0 - 0.35 * smoothstep(0.50, 0.75, tex2D(sampler_noise_hq, p * 0.05 + float2(q11 * 0.006, 0.0)).x) * (1.0 - neonv));
""")

# ================================================================= 78 Greetings from the Bog
# The big-letter postcard: KILKENNY in letters the size of the card, "Greetings from" in red over it, a different
# moving scene inside each letter (a sunset, the sea, fields, a rainbow, a night sky, fireworks, op-art). The kick
# swells the letters, a snare moves the scenes along one letter, a drop puts the rainbow in every letter.
src("postcard", "Big-letter postcard", "KILKENNY in postcard letters the size of the card, a moving scene in each; the scenes move on with the snare",
    "78 Greetings from the Bog", ["org_words9", "org_scene", "hash", "hsv"], """float hb = frac(0.55 + q24 * 0.17);
float2 w = c + float2(sin(c.y * 21.0 + q11 * 4.0), 0.0) * (0.002 + 0.006 * q1);
float2 lp = (w - float2(0.0, 0.045)) / (float2(1.56, 0.39) * (1.0 + 0.04 * q1));
float lm = bc_words9(lp, 14.0);
float3 scn = org_scene(float2(frac((lp.x + 0.5) * 12.0) - 0.5, lp.y * 3.0) * 0.7, lerp(floor((lp.x + 0.5) * 12.0) + q20, 3.0, step(q30, 3.5)));
float3 sky = lerp(bc_hsv(hb, 0.75, 0.10), bc_hsv(hb + 0.08, 0.65, 0.045), step(0.5, frac(atan2(w.y + 0.5, w.x) * 2.2)));
float3 o = lerp(sky, scn * 0.70, lm);
o = lerp(o, float3(0.02, 0.02, 0.05), smoothstep(0.5, 0.0, lm) * smoothstep(0.0, 0.5, bc_words9(lp + float2(0.006, -0.02), 14.0)) * 0.7);
o = lerp(o, float3(0.85, 0.08, 0.12), bc_words9((w - float2(-0.16, -0.165)) / float2(0.50, 0.125), 13.0));
float2 e = abs(c) - float2(0.47, 0.255);
s = lerp(o, float3(0.05, 0.045, 0.04), step(-0.012, max(e.x, e.y)));
""")

# ================================================================= 60 Rave Away
# The Enya shelf: a moonlit lake, the northern lights over the far hills, a choir of soft moons over the water (one
# row each for the bass, the mids and the highs, swelling with its band), mist lying on the water. The kick breathes
# the moon's halo, a snare sends a shooting star, hats glitter on the water; a drop brings a little dawn up.
src("moonlake", "Moonlit lake", "a moonlit lake under the northern lights, a row of soft moons for each band, a shooting star on the snare",
    "60 Rave Away", ["hash", "hsv"], """float dr = q11 * 0.04 + q4 * 0.06;
float dawn = q23 * 0.5;
float hor = 0.03;
float up = step(c.y, hor);
float2 w = float2(c.x + (1.0 - up) * 0.012 * sin(c.y * 90.0 + q11 * 2.0), hor - abs(c.y - hor));
float3 sky = lerp(lerp(float3(0.25, 0.12, 0.33), float3(0.60, 0.37, 0.21), dawn), lerp(float3(0.025, 0.02, 0.10), float3(0.15, 0.12, 0.27), dawn), saturate((hor - w.y) * 3.2));
float star = step(0.9985, bc_hash(floor(w * 260.0))) * (0.4 + 0.9 * q21) * saturate((hor - w.y) * 6.0);
float2 mp = w - float2(0.12 + 0.05 * sin(dr), -0.13);
float md = length(mp);
float3 o = sky + float3(1.0, 1.0, 1.0) * star + float3(0.75, 0.80, 1.0) * smoothstep(0.26 + 0.04 * q1, 0.0, md) * 0.25;
o = lerp(o, float3(1.0, 0.97, 0.88), smoothstep(0.052, 0.048, md));
float hills = step(hor - 0.035 - 0.03 * tex2D(sampler_noise_hq, float2(w.x * 0.35 + 0.2, 0.3)).x - 0.02 * sin(w.x * 5.0 + 1.0), w.y);
float curt = tex2D(sampler_noise_hq, float2(w.x * 0.45 + dr * 0.4, 0.5)).x;
float aur = smoothstep(0.35, 0.75, curt) * smoothstep(0.02, -0.20, w.y - hor + 0.02) * (0.5 + 0.5 * sin(w.x * 60.0 + curt * 20.0 + q11 * 2.0));
o += bc_hsv(0.38 + 0.25 * curt + q24 * 0.2, 0.75, 1.0) * aur * (0.25 + 0.30 * q22) * (1.0 - hills);
o = lerp(o, float3(0.02, 0.02, 0.06), hills);
float sx = frac(q20 * 0.37) - 0.5 + (1.0 - q19) * 0.25;
o += float3(1.0, 1.0, 1.0) * smoothstep(0.004, 0.0, abs(w.y + 0.18 - (w.x - sx) * 0.35)) * step(abs(w.x - sx - 0.03), 0.03) * q19;
float fi = 0.0;
float3 oc = float3(0.0, 0.0, 0.0);
for (int i = 0; i < 3; i++)
{
    float lvl = lerp(lerp(q3, q26, step(0.5, fi)), q6, step(1.5, fi));
    float2 op = float2((frac(w.x * (3.0 + fi) + dr * (fi - 1.0)) - 0.5) / (3.0 + fi), w.y + 0.06 + fi * 0.055);
    oc += bc_hsv(0.60 + fi * 0.10 + q24 * 0.2, 0.45, 1.0) * smoothstep(0.022 + 0.014 * saturate(lvl - 0.5), 0.0, length(op));
    fi += 1.0;
}
o += oc * 0.5;
o = lerp(o, o * float3(0.55, 0.62, 0.85) + float3(0.9, 0.9, 1.0) * step(0.93 - 0.05 * q21, bc_hash(floor(float2(c.x * 300.0, c.y * 120.0)) + float2(floor(q11 * 8.0), 0.0))) * smoothstep(0.10, 0.0, abs(c.x - 0.12 - 0.05 * sin(dr))) * 0.8, 1.0 - up);
float mist = tex2D(sampler_noise_hq, float2(c.x * 0.25 + dr, c.y * 0.9 + 0.3)).x * tex2D(sampler_noise_hq, float2(c.x * 0.4 - dr * 0.7, c.y * 1.4)).y;
s = lerp(o, lerp(float3(0.36, 0.35, 0.47), float3(0.6, 0.5, 0.42), dawn), saturate(mist * 3.2 - 0.25) * smoothstep(0.30, 0.0, abs(c.y - hor - 0.02)) * (0.75 - 0.45 * q22));
""")

# ================================================================= 22 The Good Room
# The good room at night: striped floral wallpaper (three colourways, a new one every sixteen capped flashes) and a
# lace doily turning a step on each kick; on it one of sixteen photographed household things (teapot, mug, sliced
# pan, spud, biscuit tin, milk bottle, decanter, kettle, phone, radio, toaster, clock, ...) printed in china inks,
# melting into the next; the gilt line round it flares on the snare and glints on the hats.
src("goodroom", "The good room", "a photographed teapot, kettle, radio, ... on a lace doily in the good room, melting into the next",
    "22 The Good Room", ["org_home", "hash", "mx_kicks"], """float cw = floor(q10 / 16.0 + q12 * 3.0);
cw = cw - 3.0 * floor(cw / 3.0);
float w1 = step(0.5, cw) * step(cw, 1.5);
float w2 = step(1.5, cw);
float3 wa = float3(0.86, 0.70, 0.38) * (1.0 - w1 - w2) + float3(0.62, 0.66, 0.18) * w1 + float3(1.0, 0.62, 0.72) * w2;
float3 wb = float3(0.74, 0.55, 0.28) * (1.0 - w1 - w2) + float3(0.90, 0.46, 0.10) * w1 + float3(0.16, 0.62, 0.62) * w2;
float3 wf = float3(0.62, 0.16, 0.20) * (1.0 - w1 - w2) + float3(0.36, 0.16, 0.06) * w1 + float3(0.72, 0.10, 0.42) * w2;
float2 wc = c + float2(0.0, q11 * 0.012);
float stripe = step(0.5, frac(wc.x * 9.0));
float3 wall = lerp(wa, wb, stripe);
float2 fl = frac(wc * 9.0) - float2(0.5, 0.5);
float fr = length(fl);
float fa = atan2(fl.y, fl.x);
wall = lerp(wall, wf, smoothstep(0.02, 0.0, fr - (0.16 + 0.03 * q1) * (0.55 + 0.45 * cos(5.0 * fa + q11 * 0.5))) * (1.0 - stripe) * 0.85);
wall = lerp(wall, float3(0.98, 0.88, 0.50), smoothstep(0.05, 0.0, fr) * (1.0 - stripe));
float3 o = wall * 0.20 * (1.0 - 1.2 * dot(c, c));
o = lerp(o, float3(0.10, 0.06, 0.035), step(0.17, c.y));
o = lerp(o, float3(0.07, 0.04, 0.02), step(abs(c.y - 0.17), 0.008));
float2 dc = c - float2(0.0, 0.035);
float dr = length(dc) / (1.0 + 0.04 * q1);
float da = atan2(dc.y, dc.x) + mx_kicks() * 0.30;
float doily = step(dr, 0.222 + 0.011 * cos(da * 24.0));
float lace = step(0.5, frac(dr * 40.0 + 0.5 * cos(da * 12.0)));
o = lerp(o, float3(0.97, 0.95, 0.90) * (0.30 + 0.14 * lace), doily);
float sz = 0.37 * (1.0 + 0.05 * q1);
float2 sp = dc / sz;
""" + PHMORPH + """float2 so = mws - float2(0.035, -0.045);
float shd = smoothstep(0.42, 0.62, lerp(bc_ph_homed(so, mi0), bc_ph_homed(so, mi1), mt));
o *= 1.0 - 0.40 * shd * (1.0 - mfill);
float3 ideep = float3(0.05, 0.07, 0.25) * (1.0 - w1 - w2) + float3(0.20, 0.08, 0.02) * w1 + float3(0.22, 0.04, 0.20) * w2;
float3 imid = float3(0.20, 0.34, 0.82) * (1.0 - w1 - w2) + float3(0.82, 0.42, 0.10) * w1 + float3(0.10, 0.58, 0.60) * w2;
float3 ilight = float3(0.96, 0.95, 0.90) * (1.0 - w1 - w2) + float3(0.98, 0.92, 0.72) * w1 + float3(0.98, 0.92, 0.95) * w2;
o = lerp(o, float3(0.90, 0.66, 0.20) * (0.8 + 0.6 * q19 + 0.4 * q21), mring2 * 0.8);
o = lerp(o, bc_phink(mtone, ideep, imid, ilight) * 0.72, mfill);
s = lerp(o, ideep, mline);
""")

# ================================================================= 24 Landmarks in Weather
# A photographed landmark (Poolbeg, St Canice's, Kilkenny Castle, Hook Head, the Kilmogue dolmen, the cliffs, the
# high cross, ...) melting into the next under the weather, which turns from a storm to sunshine and a rainbow and
# back every fourteen seconds: cyan rain over it, a real lightning bolt (and a glow of it on the landmark) on the
# capped flashes in the storm; in the sun, gold ink and a rim of light. The landmark swells on the kick.
src("landmarks", "Landmarks in weather", "a photographed landmark melting into the next, in a storm with real lightning, then sun and a rainbow",
    "24 Landmarks in Weather", ["org_land", "hash"], """float st = frac(q11 / 14.0);
float rainy = saturate(1.0 - smoothstep(0.24, 0.30, st) + smoothstep(0.72, 0.78, st));
float sunny = smoothstep(0.27, 0.34, st) * (1.0 - smoothstep(0.68, 0.75, st));
float cl = tex2D(sampler_noise_hq, c * 0.7 + float2(q11 * 0.03, 0.0)).x;
float3 sky = lerp(float3(0.14, 0.34, 0.62), float3(0.05, 0.05, 0.26), smoothstep(0.15, 0.85, cl)) * (0.85 + 0.5 * saturate(0.1 - c.y));
float3 fine = lerp(float3(1.0, 0.80, 0.45), float3(0.12, 0.55, 1.0), saturate((0.22 - c.y) * 3.0)) + float3(0.25, 0.25, 0.25) * smoothstep(0.62, 0.7, cl);
sky = lerp(sky, fine, sunny) * 0.36;
float rr = length(c - float2(0.15, 0.35));
float3 bow = float3(0.5, 0.5, 0.5) + 0.5 * cos(6.28318 * (float3(0.0, 0.33, 0.67) + (rr - 0.40) * 9.0));
float3 o = lerp(sky, bow * 0.55, smoothstep(0.065, 0.0, abs(rr - 0.47)) * sunny * step(c.y, 0.2) * 0.9);
float fls = q9 * rainy;
o += float3(0.08, 0.09, 0.16) * fls;
float2 bq = (c - float2(q5 * 0.7 - 0.35, -0.13)) / 0.30;
float bon = step(0.45, fls);
o += float3(0.55, 0.60, 1.0) * smoothstep(0.25, 0.47, bc_ph_landsdf(bq, 10.0)) * bon * 0.35;
o = lerp(o, float3(1.0, 1.0, 0.95), smoothstep(0.15, 0.40, bc_ph_land(bq, 10.0)) * bon);
float sz = 0.46 * (1.0 + 0.04 * q1);
float2 sp = (c - float2(0.0, 0.02)) / sz;
""" + LMORPH + """float pv0 = bc_ph_land(mws, mi0);
float pv1 = bc_ph_land(mws, mi1);
float pt = lerp(saturate((pv0 - 0.25) / 0.75) * step(0.15, pv0), saturate((pv1 - 0.25) / 0.75) * step(0.15, pv1), mt);
float2 hg = frac(float2(c.x + c.y, c.x - c.y) * 130.0) - float2(0.5, 0.5);
float lv = pt * lerp(1.0, 0.85, sunny) + (0.32 - length(hg)) * 0.30;
float3 ink = lerp(lerp(float3(0.02, 0.03, 0.09), float3(0.07, 0.02, 0.05), sunny), lerp(float3(0.26, 0.40, 0.62), float3(0.62, 0.22, 0.10), sunny), smoothstep(0.30, 0.36, lv));
ink = lerp(ink, lerp(float3(0.78, 0.92, 1.0), float3(1.0, 0.80, 0.42), sunny), smoothstep(0.64, 0.70, lv));
ink *= 0.85 + 0.10 * q1 + 0.25 * fls;
o = lerp(o, ink, mfill);
o += float3(0.45, 0.85, 1.0) * (mline * (0.40 + 0.6 * fls + 0.3 * q1) + mring2 * 0.25 * q1) * (1.0 - sunny);
o = lerp(o, float3(0.06, 0.02, 0.04), mline * sunny * 0.85);
o += float3(1.0, 0.75, 0.30) * (mring2 * (0.30 + 0.4 * q1) + mring3 * 0.2) * sunny * (1.0 - mfill);
o = lerp(o, lerp(float3(0.015, 0.08, 0.05), float3(0.04, 0.22, 0.05), sunny), step(0.205, c.y));
float2 rp = float2(c.x + c.y * 0.35, c.y);
float rid = floor(rp.x * 90.0);
float rain = step(frac(rp.x * 90.0), 0.14) * step(0.78, frac(rp.y * 2.5 + q11 * 2.6 + bc_hash(float2(rid, 1.0)) * 7.0));
s = lerp(o, float3(0.45, 0.75, 0.85), rain * rainy * 0.55);
""")

# ================================================================= 75 Flower of Life Dancefloor
# The flower of life as a light-up disco floor seen from above, cut into rings that turn like the tumblers of a
# lock, each clicking round a sixth (one way, the next ring the other) on every snare; the six tiles round the
# middle light on the kick, a ring of light runs out across the floor on the snare, random tiles sparkle on the
# hats, two chase arms sweep round; a drop turns the floor rainbow for four flashes.
src("dancefloor", "Flower of life floor", "the flower of life as a light-up disco floor in rings that click round like a lock on each snare",
    "75 Flower of Life Dancefloor", ["org_dance", "mx_kicks", "mx_dropwin", "hsv"], """float hb = frac(0.83 + 0.23 * q24);
float3 cA = bc_hsv(hb, 0.85, 1.0);
float3 cB = bc_hsv(hb + 0.33, 0.85, 1.0);
float3 cC = bc_hsv(hb + 0.60, 0.80, 1.0);
float dropk = mx_dropwin(4.0);
float2 p = c / 0.075;
float rr = length(p);
float bk = floor(rr / 1.5);
float dir = step(0.5, frac(bk * 0.5)) * 2.0 - 1.0;
float spd = lerp(1.0, 0.5, step(0.5, frac(bk * 0.5)));
float2 pr = bc_rot(p, dir * mx_snares() * spd * 1.0471976);
float3 tm = org_dance(pr, cA, cB, cC, dropk);
s = lerp(tm, float3(1.0, 0.80, 0.40) * 0.6, smoothstep(0.06, 0.0, abs(frac(rr / 1.5 + 0.5) - 0.5) * 1.5) * step(0.75, rr));
""")

# ================================================================= 21 Suit Marquee
# The LED board whose pixels are the four card suits: a giant suit (a new one every sixteen capped flashes and on
# each drop) beating on the kick, the slogan of the visit running through it, cut out where it crosses, over dim
# suits in rings; red pips for hearts and diamonds, bone for spades and clubs. A snare turns a scatter of cards
# right over, the hats glint on the rims, a drop sends a white ring out and four flashes in neon inks.
src("suits", "Suit marquee", "an LED board of card-suit pixels: a giant suit beating on the kick, the slogan running through it",
    "21 Suit Marquee", ["slogans", "cards", "org_ink", "hash", "hsv", "mx_dropwin"], """float mq = q11 * 0.14 + q4 * 0.30 + 0.03 * (q10 - q9);
float G = 56.0;
float2 id = floor(c * G);
float2 f = frac(c * G) - float2(0.5, 0.5);
float2 k = (id + float2(0.5, 0.5)) / G;
float dropk = mx_dropwin(4.0);
float rid = length(k);
float wave = pow(sin(rid * 26.0 - q4 * 8.0) * 0.5 + 0.5, 2.0);
float dim = 0.035 + 0.17 * wave * (0.35 + 0.65 * q22);
float bgs = id.x + id.y * 2.0;
bgs = bgs - 4.0 * floor(bgs / 4.0);
float bi = floor(q10 / 16.0) + q24 * 3.0 + 1.0;
bi = bi - 4.0 * floor(bi / 4.0);
float bsd = bc_cards(k / (0.62 * (1.0 + 0.06 * q1)), bi);
float ins = step(0.5, bsd);
float rim = step(abs(bsd - 0.5), 0.03);
float u1 = (k.x + mq * 0.8) / 1.9;
float tx = step(0.38, bc_slogans(float2(frac(u1) - 0.5, k.y / 0.475), 0.0));
float lv = lerp(lerp(dim, 1.15, tx), lerp(1.1, 0.10, tx), ins);
lv = max(lv, rim * 1.3);
float sidx = lerp(lerp(bgs, 3.0 * step(0.5, bi) * step(bi, 2.5), tx), bi, ins);
float lit = step(0.9, lv);
float sn = step(0.88, bc_hash(id + float2(q20, 4.0))) * step(0.02, q19);
float sph = (1.0 - q19) * sn;
float fx = abs(cos(6.28318 * sph));
float back = step(0.25, sph) * step(sph, 0.75);
float g = bc_cards(float2(f.x / max(fx, 0.04), f.y) * lerp(1.35, 1.02, lit) / (1.0 + 0.06 * q1 * lit), sidx);
float gm = smoothstep(0.44, 0.56, g) * step(0.04, fx);
float3 ink = bc_ink(lerp(sidx, 3.0 - sidx, back), dropk);
float3 o = float3(0.0, 0.03, 0.02) * (1.0 - 1.6 * dot(c, c));
o += ink * 0.08 * lit * step(0.04, fx);
o = lerp(o, ink * lv * 0.75, gm);
o += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(g - 0.5)) * step(0.9, bc_hash(id + float2(3.0, q28))) * q21 * 0.7;
o += float3(1.0, 1.0, 1.0) * (1.0 - fx) * step(abs(f.x), 0.06) * step(abs(f.y), 0.32) * 0.5;
s = o + float3(1.0, 1.0, 1.0) * smoothstep(0.03, 0.0, abs(rid - (1.0 - q23) * 0.7)) * q23 * gm * 0.8;
""")

# ================================================================= 40 Stack Canyon
# A corridor in perspective: both walls are stacks of the visit's slogan, three rows a side, the floor op-art
# checks, the ceiling knotwork, a light at the end. You travel faster with the bass and lurch on each capped flash;
# a snare flashes random wall rows white, the hats glint on the floor seams, rush rolls the corridor; each drop turns
# you round, new inks, and a white wave runs past.
src("canyon", "Slogan canyon", "a corridor whose walls are stacks of the slogan, op-art floor, knotwork ceiling, rows flashing on the snare",
    "40 Stack Canyon", ["slogans", "org_knot", "hash", "hsv", "rot"], """float trv = (q11 * 0.25 + q4 * 0.7 + 0.08 * (q10 - q9)) * lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
float2 w = bc_rot(c, 0.10 * sin(q11 * 0.5) * (0.3 + q25));
float2 p = w - float2(0.10 * sin(q11 * 0.23), -0.02);
float ax = abs(p.x) / 0.20;
float ay = abs(p.y) / 0.11;
float iswall = step(ay, ax);
float zd = 1.0 / max(max(ax, ay), 0.0001);
float side = lerp(-1.0, 1.0, step(0.0, p.x));
float hb = frac(q12 + q24 * 0.33);
float rowv = (p.y * zd / 0.11 + 1.0) * 1.5;
float rowi = floor(rowv);
float uu = -side * (zd / 0.30 + trv);
float wm = bc_slogans(float2(frac(uu) - 0.5, (frac(rowv) - 0.5) * 1.05), 0.0);
float sn = step(0.7, bc_hash(float2(rowi + side * 4.0, q20))) * q19;
float3 rowc = bc_hsv(hb + rowi * 0.11 + side * 0.04, 0.85, 0.85);
float3 wall = lerp(float3(0.015, 0.015, 0.05), lerp(rowc, float3(1.0, 1.0, 1.0), sn), wm);
wall += rowc * smoothstep(0.08, 0.0, min(frac(rowv), 1.0 - frac(rowv))) * 0.4;
float xf = p.x * zd / 0.20;
float fz = zd / 0.30 + trv;
float chk = abs(step(0.5, frac(xf * 2.0)) - step(0.5, frac(fz * 2.0)));
float seam = smoothstep(0.06, 0.0, min(abs(frac(xf * 2.0) - 0.5), abs(frac(fz * 2.0) - 0.5)));
float3 flr = lerp(float3(0.015, 0.015, 0.04), bc_hsv(hb + 0.5, 0.9, 0.35), chk) + float3(1.0, 1.0, 1.0) * seam * q21 * 0.8;
float kn = tex2D(sampler_fw_bc_knot, float2(xf * 1.5, fz * 1.5)).x;
float3 cel = bc_hsv(hb + 0.25, 0.8, 0.45) * kn * kn;
float3 o = lerp(lerp(cel, flr, step(0.0, p.y)), wall, iswall);
o *= saturate(1.5 / zd);
o += bc_hsv(hb + 0.1, 0.5, 1.0) * smoothstep(0.16, 0.0, length(p)) * (0.45 + 0.25 * q1);
s = o + float3(1.0, 1.0, 1.0) * smoothstep(0.5, 0.0, abs(zd - (1.0 - q23) * 7.0)) * q23 * 0.8;
""")

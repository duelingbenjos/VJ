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

These keep THE PART CONTRACT at the top of mixer.py: each sets s from c, reads only the shared q-variables, and sits
on near black. The presets' own counters (59's ra / rb / rc, 121's fa / fb / fg and sl) are rebuilt from shared ones:
pictures.py's pic_kaxes() for 59's kick-stepped axes, org_clk() here for 121's clocks, mx_since_flash() for the slerp.
Helper names added here start with org_; builder atlases are reused under their own content (merged by mixer.py).
On-screen text: only the formula i2 = j2 = k2 = ijk = -1 (bc_words8 cell 9, the plaque on Broom Bridge).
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
# real stained glass (places.py), rays in the window's colours turning round it with the bass, the cyan and pink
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
float rk = a * 3.8197 + q4 * 0.25 + (q10 - q9) * 0.07;
float ri = floor(rk);
float rlen = 0.40 + 0.04 * q1 + 0.04 * bc_hash(float2(ri, 1.0));
float rays = step(0.50, frac(rk)) * smoothstep(0.16, 0.19, r) * smoothstep(rlen, rlen - 0.02, r);
float3 rc = lerp(bc_hsv(frac(ri * 0.25 + q11 * 0.05 + q10 * 0.125), 0.9, 1.0), float3(1.0, 1.0, 1.0), step(0.75, frac(ri * 0.25)));
o = lerp(o, rc * (0.30 + 0.08 * q9), rays * (1.0 - 0.6 * smoothstep(0.2, 0.5, r)));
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
glass *= (0.72 + 0.16 * q1) * (1.0 - 0.8 * lead);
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
float stone = 0.55 + 0.45 * tex2D(sampler_noise_hq, bq * float2(2.0, 5.0)).x;
float3 br = lerp(float3(0.20, 0.19, 0.24), float3(0.30, 0.29, 0.35), step(bq.y, -0.135)) * stone * (1.0 - 0.6 * below);
br *= 0.75 + 0.25 * step(0.06, abs(frac(bq.y * 26.0) - 0.5)) * step(0.03, abs(frac(bq.x * 9.0 + 0.5 * floor(bq.y * 26.0)) - 0.5));
float kk = mx_kicks();
float reveal = saturate((kk - 5.0 * floor(kk / 5.0)) * 0.25 + 0.45 - (c.x + 0.20) * 2.2);
br += warm * bc_words8((bq - float2(0.0, -0.088)) / float2(0.40, 0.10), 9.0) * (0.25 + 0.9 * reveal) * (1.0 + 0.5 * q19) * (1.0 - 0.5 * below);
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
    tt += org_tor(ro + rd * tt, 1.0, tr);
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
for (int i = 0; i < 72; i++)
{
    tt += org_gim(ro + rd * tt, an).x * 0.9;
}
float3 p = ro + rd * tt;
float2 gd = org_gim(p, an);
float got = step(gd.x, 0.02) * step(tt, 9.0);
float e = 0.003;
float3 n = normalize(float3(org_gim(p + float3(e, 0.0, 0.0), an).x - org_gim(p - float3(e, 0.0, 0.0), an).x, org_gim(p + float3(0.0, e, 0.0), an).x - org_gim(p - float3(0.0, e, 0.0), an).x, org_gim(p + float3(0.0, 0.0, e), an).x - org_gim(p - float3(0.0, 0.0, e), an).x));
float3 L = normalize(float3(0.5, -0.7, -0.5));
float lam = saturate(dot(n, L));
float spec = pow(saturate(dot(reflect(rd, n), L)), 24.0);
float3 rc = lerp(lerp(k3, j3, step(0.5, gd.y)), i3, step(1.5, gd.y));
float3 o = lerp(bg, rc * (0.14 + 0.70 * lam) + float3(1.0, 1.0, 1.0) * spec * (0.6 + 0.5 * q19), got);
o += rc * 0.10 * smoothstep(0.3, 0.0, gd.x) * (1.0 - got);
s = lerp(o, float3(0.9, 0.86, 0.72), bc_words8((c - float2(0.0, 0.235)) / float2(0.40, 0.10), 9.0));
""")

# Slerp: a grid of wire cubes, all turning smoothly from one orientation to the next on every capped flash, the turn
# running across the grid in a wave; the edges in i, j and k's colours, brightening on the snare.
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
float fa = 0.0;
for (int i = 0; i < 3; i++)
{
    float fj = 0.0;
    for (int j = 0; j < 4; j++)
    {
        float s1v = step(0.5, frac(fj * 0.5)) * 2.0 - 1.0;
        float s2v = step(1.5, fj) * 2.0 - 1.0;
        float3 A = lerp(lerp(float3(-1.0, s1v, s2v), float3(s1v, -1.0, s2v), step(0.5, fa)), float3(s1v, s2v, -1.0), step(1.5, fa));
        float3 B = lerp(lerp(float3(1.0, s1v, s2v), float3(s1v, 1.0, s2v), step(0.5, fa)), float3(s1v, s2v, 1.0), step(1.5, fa));
        float3 ra3 = org_qrot(qq, A) * 0.034;
        float3 rb3 = org_qrot(qq, B) * 0.034;
        float2 sa = ra3.xy / (1.0 + ra3.z * 3.0);
        float2 sb = rb3.xy / (1.0 + rb3.z * 3.0);
        float2 pa = gl - sa;
        float2 ba = sb - sa;
        float dseg = length(pa - ba * saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001)));
        float3 ec = lerp(lerp(i3, j3, step(0.5, fa)), k3, step(1.5, fa)) * 0.5 + bc_hsv((gid.x + gid.y) * 0.07 + q11 * 0.05 + fa * 0.12, 0.8, 0.7);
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
s = org_night(c) * 0.6 + lerp(bc_hsv(aw * 0.1591549, 0.75, 1.0), float3(1.0, 0.97, 0.9), tone * tone) * saturate(arw) * (0.10 + 1.3 * tone);
""")

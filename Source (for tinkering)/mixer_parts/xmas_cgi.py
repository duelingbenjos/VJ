"""Mixer sources: early ray-traced CGI (5 Dec 2026, xmas: "glitched up psychadelic lofi jungle 90's chique", "90s
NOSTALGIA"). The video's motifs as 1994 rendered computer graphics: the look of a Lawnmower Man / early rave-flyer
render, not modern smooth 3D. Everything is drawn in code (no sheets, no images): low-poly facets, flat and banded
shading, a chunky 320-pixel-wide render grid and a 4x4 ordered (Bayer) dither to a few levels a channel.

  SOURCES
    chromeheart   the heart brooch as a ray-traced chrome heart: a puffy low-poly heart (two octagon lobes on a diamond,
                  cut into flat triangles), spinning, mirroring a rave world, a checkerboard floor in magenta and blue
                  with neon grout and a banded neon sky with laser lines and a striped sun behind you. The same world
                  is the background. Kick: the heart pulses. Hats: star glints on its facets. Snare: it whips round a
                  half turn. Bar: new facets (the triangle mesh changes size and angle). Drop: it shatters into
                  flying polygons that spin out and dim, and reassemble over the next three bars or so.
    baubleplanet  a Christmas bauble the size of a planet, hanging from its chrome cap and hook off the top of the
                  frame. Low-poly faceted glass in one colour a phrase (red, green, gold, magenta, blue), its mirror a
                  warped, spinning fisheye of a light-up dancefloor below and the screen's own last frame above (so
                  the motions and the bauble itself come back in it). Koch snowflakes spiral off it, pushed out a
                  notch on every kick. Drop: it cracks along its facet edges (glowing) and spins up a turn and a
                  half, the cracks fading over about three seconds.

THE PART CONTRACT (mixer.py) holds, with the lit room's exception the brief asked for (as the space sources): they sit on
deep saturated colour, not black, and keep the whole picture's brightness steady. The kick, snare and hats move small
things (a pulse, a turn, glints, snowflakes); the bar changes facets (same brightness); only the drop changes the whole
picture, and that by moving it (shards flying, cracks, a spin), not by lighting it.
Beat clock (bt_*): only in our app (with no tempo yet they count kicks instead).
"""
import re
from mixer import _indent

NEEDS = {
    # the 1994 render grid: cgi_px(c) the centre of c's chunky pixel (320 across), y up; cgi_dither(col, c, lv) the
    # colour cut to lv levels a channel through a 4x4 Bayer matrix on that grid
    "cgi_core": """float2 cgi_px(float2 c)
{
    return (floor(float2(c.x, -c.y) * 320.0) + float2(0.5, 0.5)) / 320.0;
}
float cgi_bayer(float2 a)
{
    float2 b = floor(a * 0.5);
    float d1 = frac(a.x * 0.5 + a.y * a.y * 0.75);
    float d2 = frac(b.x * 0.5 + b.y * b.y * 0.75);
    return d1 + d2 * 0.25 + 0.03125;
}
float3 cgi_dither(float3 col, float2 c, float lv)
{
    float b = cgi_bayer(floor(c * 320.0 + float2(400.0, 400.0))) - 0.5;
    return floor(saturate(col) * lv + float3(0.5, 0.5, 0.5) + float3(b, b, b)) / lv;
}
""",
    # the heart: cgi_ngon(p, r, n) a regular n-gon (r its inradius), cgi_heart(p) the low-poly heart (two octagons on a
    # diamond: the tip at (0, -1), the lobes' tops at y 1.18, about 2.4 wide), a signed distance
    "cgi_heart": """float cgi_ngon(float2 p, float r, float n)
{
    float an = 3.1415927 / n;
    float bn = 2.0 * an * floor((atan2(p.y, p.x) + an) / (2.0 * an));
    float2 q = float2(cos(bn) * p.x + sin(bn) * p.y, cos(bn) * p.y - sin(bn) * p.x);
    float he = r * tan(an);
    return length(float2(q.x - r, q.y - clamp(q.y, -he, he))) * sign(q.x - r);
}
float cgi_heart(float2 p)
{
    float2 q = float2(p.x + p.y, p.y - p.x) * 0.7071068;
    float2 bd = abs(q) - float2(0.7071068, 0.7071068);
    float db = length(max(bd, float2(0.0, 0.0))) + min(max(bd.x, bd.y), 0.0);
    float dl = cgi_ngon(p - float2(-0.5, 0.5), 0.68, 8.0);
    float dr = cgi_ngon(p - float2(0.5, 0.5), 0.68, 8.0);
    return min(db, min(dl, dr));
}
""",
    # the rave world the heart sits in and mirrors: o a point (heart units, y up, the heart at the origin, the camera at
    # z -6 looking +z), r a direction. A checkerboard floor at y -2 (magenta and blue, neon grout, running at you with
    # tr), hazing to the horizon; above it a banded sky (pink, violet, deep blue) with two laser lines and, behind the
    # camera (so only the chrome sees it), a striped sun
    "cgi_world": """float3 cgi_env(float3 o, float3 r, float tr)
{
    float3 hz = float3(0.58, 0.07, 0.36);
    float3 col = hz;
    if (r.y < 0.0) {
        float t = (-2.0 - o.y) / min(r.y, -0.0005);
        float2 h = (o.xz + r.xz * t) * 0.5 + float2(0.0, tr);
        float2 cf = floor(h);
        float k = frac((cf.x + cf.y) * 0.5) * 2.0;
        float2 g = abs(frac(h) - float2(0.5, 0.5));
        col = lerp(float3(0.56, 0.02, 0.44), float3(0.04, 0.09, 0.62), k);
        col = lerp(col, float3(0.10, 0.85, 0.90), smoothstep(0.43, 0.49, max(g.x, g.y)) * 0.8);
        col = lerp(col, hz, saturate(t * 0.05 - 0.15));
    }
    if (r.y >= 0.0) {
        col = lerp(hz, float3(0.32, 0.03, 0.56), saturate(r.y * 3.5));
        col = lerp(col, float3(0.04, 0.07, 0.46), saturate(r.y * 2.0 - 0.45));
        col += float3(0.05, 0.75, 0.85) * (exp(-(r.y - 0.10) * (r.y - 0.10) * 5000.0) + exp(-(r.y - 0.27) * (r.y - 0.27) * 9000.0) * 0.7);
        float sd = dot(r, float3(-0.30, 0.26, -0.918));
        float sun = smoothstep(0.955, 0.96, sd) * step(0.3, frac(r.y * 28.0) + 0.6 * step(0.32, r.y));
        col = lerp(col, lerp(float3(1.0, 0.25, 0.45), float3(1.0, 0.92, 0.25), saturate((r.y - 0.12) * 5.0)), sun);
    }
    return col;
}
float cgi_star(float2 d, float sz)
{
    float2 a = abs(d);
    float arm = exp(-a.y * 900.0 / sz) * saturate(1.0 - a.x / (0.045 * sz)) + exp(-a.x * 900.0 / sz) * saturate(1.0 - a.y / (0.045 * sz));
    return arm + exp(-dot(d, d) * 40000.0 / (sz * sz));
}
""",
    # bauble: cgi_chrome(r) a plain studio chrome (bright sky over a dark floor, a horizon line) for the cap and hook;
    # cgi_koch(p) the Koch snowflake (about 1 across; three folds deep): float2(distance to its outline, 1 inside)
    "cgi_bauble": """float3 cgi_chrome(float3 r)
{
    float3 col = lerp(float3(0.16, 0.06, 0.30), float3(0.95, 0.88, 1.0), smoothstep(-0.08, 0.30, r.y));
    col = lerp(col, float3(0.30, 0.65, 1.0), smoothstep(0.45, 0.9, r.y) * 0.6);
    return col + float3(0.85, 0.95, 1.0) * exp(-r.y * r.y * 900.0) * 0.5;
}
float2 cgi_koch(float2 p)
{
    p = (p - float2(0.0, 0.42)) * 1.25;
    p.x = abs(p.x);
    p.y = p.y + 0.2886751;
    float2 n = float2(0.5, -0.8660254);
    float d = dot(p - float2(0.5, 0.0), n);
    p = p - n * max(0.0, d) * 2.0;
    float sc = 1.0;
    n = float2(0.8660254, -0.5);
    p.x = p.x + 0.5;
    p = p * 3.0 - float2(1.5, 0.0);
    p.x = abs(p.x) - 0.5;
    p = p - n * min(0.0, dot(p, n)) * 2.0;
    p = p * 3.0 - float2(1.5, 0.0);
    p.x = abs(p.x) - 0.5;
    p = p - n * min(0.0, dot(p, n)) * 2.0;
    p = p * 3.0 - float2(1.5, 0.0);
    p.x = abs(p.x) - 0.5;
    p = p - n * min(0.0, dot(p, n)) * 2.0;
    float dd = length(p - float2(clamp(p.x, -1.0, 1.0), 0.0)) / 27.0 / 1.25;
    return float2(dd, step(p.y, 0.0));
}
""",
}
NEED_DEPS = {"cgi_world": ["cgi_core"], "cgi_bauble": ["cgi_core"], "cgi_heart": ["cgi_core"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= chromeheart
# The heart in object units (cgi_heart), drawn hs screen units a unit, at hc. It turns about its upright axis (slowly,
# plus a half turn whipped round on each snare): the face you see is the front or the back (the heart is the same both
# sides), squeezed across by the cosine. It is cut into a triangle lattice (fs object units a side, turned lr, both new
# each bar); each triangle is a flat facet, its normal the puffy heart's at the triangle's middle (a dome over the heart's
# distance field) plus a little jitter, so the chrome breaks into flat mirrors. Each facet mirrors the world from its
# own place (the floor is near, so the checks slide across the facets as it turns).
# The drop (e: 0 at the drop, up to 1 within a tenth of a second, then halving every 0.8 s with q23) blows the lattice
# out (kx times its size about the heart's middle) while each triangle keeps its own size, spun by its own angle and
# tilted: the pixel finds its triangle in the blown-out lattice and reads the heart through it, so the shards fly apart
# and come back together.
src("chromeheart", "Chrome heart", "a 1994 ray-traced chrome heart spinning over a checkerboard and neon sky: kick pulses, hats glint, snare turns it, new facets each bar, the drop shatters it into flying polygons that reassemble",
    "new (xmas cgi): drawn in code", ["cgi_world", "cgi_heart", "cgi_core", "rot", "hash", "mx_kicks"],
    """float2 P = cgi_px(c);
float bars = bt_lock > 0.0 ? floor(bt_bars + 0.001) : floor(q2 * 0.25);
float tr = q4 * 0.9 + mx_kicks() * 0.12;
float3 o = cgi_env(float3(0.0, 0.0, -6.0), normalize(float3(P.x, P.y + 0.075, 0.80)), tr);
float e = q23 * saturate((1.0 - q23) * 12.0) * step(0.5, q24);
float hs = 0.118 * (1.0 + 0.09 * q1);
float2 hc = float2(0.012 * sin(q11 * 0.31), 0.010 + 0.008 * sin(q11 * 0.83));
float hang = 0.85 * sin(q11 * 0.43) + 3.1415927 * (q20 - q19);
float ca = cos(hang);
float sa = sin(hang) * sign(ca + 0.0001);
float ca2 = max(abs(ca), 0.14);
float tl = 0.20 * sin(q11 * 0.41 + 1.0);
float2 po = (P - hc) / hs;
po = float2(po.x / ca2, po.y / cos(tl));
float kx = 1.0 + 2.6 * e;
float fs = 0.55 + 0.25 * frac(bars * 0.618 + q12);
float lr = bars * 0.9 + q12 * 6.0;
float2 pe = bc_rot(po, lr) / (fs * kx);
float2 sk = pe + (pe.x + pe.y) * 0.3660254;
float2 ci = floor(sk);
float up = step(sk.y - ci.y, sk.x - ci.x);
float2 cc = ci + lerp(float2(0.3333333, 0.6666667), float2(0.6666667, 0.3333333), up);
float2 cu = cc - (cc.x + cc.y) * 0.2113249;
float hh = bc_hash(ci + float2(up * 7.0 + 0.5, 3.0));
float hv = frac(hh * 37.3);
float2 ql = cu + bc_rot((pe - cu) * kx, e * (hh - 0.5) * 7.0) * (1.0 - 0.25 * e);
float2 sk2 = ql + (ql.x + ql.y) * 0.3660254;
float2 ci2 = floor(sk2);
float2 cf2 = sk2 - ci2;
float up2 = step(cf2.y, cf2.x);
float same = step(abs(ci2.x - ci.x) + abs(ci2.y - ci.y) + abs(up2 - up), 0.5);
float2 qo = bc_rot(ql * fs, -lr) + float2(0.0, 0.1);
float2 co = bc_rot(cu * fs, -lr) + float2(0.0, 0.1);
float inside = step(cgi_heart(qo), 0.0) * same;
if (inside > 0.5) {
    float dc = cgi_heart(co);
    float2 gd = float2(cgi_heart(co + float2(0.03, 0.0)) - dc, cgi_heart(co + float2(0.0, 0.03)) - dc) / 0.03;
    float sl = 0.50 / sqrt(max(saturate(-dc / 0.65), 0.05));
    float2 jt = (float2(hh, hv) - float2(0.5, 0.5)) * (0.10 + 3.0 * e);
    float3 nn = normalize(float3(gd * sl + jt, -1.0));
    float3 nw = float3(nn.x * ca2 - nn.z * sa, nn.y, nn.x * sa + nn.z * ca2);
    nw = float3(nw.x, nw.y * cos(tl) - nw.z * sin(tl), nw.y * sin(tl) + nw.z * cos(tl));
    float3 rr = reflect(float3(0.0, 0.0, 1.0), normalize(nw));
    float3 wp = float3((P - hc) / hs, 0.0);
    float3 ch = cgi_env(wp, rr, tr);
    float cl = dot(ch, float3(0.30, 0.55, 0.15));
    ch = lerp(float3(cl, cl, cl), ch, 0.75) * float3(0.92, 0.97, 1.10) * (0.55 + 1.3 * smoothstep(-0.25, 0.35, rr.y));
    ch += float3(1.0, 0.95, 1.0) * exp(-rr.y * rr.y * 160.0) * 0.55;
    ch += float3(1.0, 0.92, 1.0) * pow(saturate(dot(rr, float3(-0.42, 0.55, -0.72))), 16.0) * 0.75;
    float ed = up2 > 0.5 ? min(min(cf2.y, 1.0 - cf2.x), cf2.x - cf2.y) : min(min(cf2.x, 1.0 - cf2.y), cf2.y - cf2.x);
    ch *= 0.72 + 0.28 * smoothstep(0.0, 0.05, ed);
    o = lerp(ch, o, 0.5 * e * hv);
}
float gk = floor(q28);
float2 g1 = float2(bc_hash(float2(gk, 1.3)) - 0.5, bc_hash(float2(gk, 2.7)) - 0.4) * float2(1.3, 1.1);
float2 g2 = float2(bc_hash(float2(gk, 4.1)) - 0.5, bc_hash(float2(gk, 5.9)) - 0.4) * float2(1.3, 1.1);
float gl = cgi_star(P - hc - float2(g1.x * ca2, (g1.y - 0.1) * cos(tl)) * hs, 1.0) * step(cgi_heart(g1 + float2(0.0, 0.1)), -0.1);
gl += cgi_star(P - hc - float2(g2.x * ca2, (g2.y - 0.1) * cos(tl)) * hs, 0.7) * step(cgi_heart(g2 + float2(0.0, 0.1)), -0.1);
o += float3(1.0, 0.95, 0.80) * gl * q21 * (1.0 - e);
s = cgi_dither(o, c, 5.0);
""")

# ================================================================= baubleplanet
# The bauble (radius R, centre B, its bottom off the frame) hangs from its cap and hook off the top. Its surface is a
# low-poly UV sphere (nlo facets round, nla from pole to pole) turning about the upright axis (spin; each drop adds a turn
# and a half, front-loaded: 9.42 x (q24 - q23) grows by 9.42 over the few seconds after each drop): each facet's normal
# is halfway between the sphere's and the facet's, so the mirror is a fisheye broken into flat panes. It mirrors a
# room turning with it: below the horizon a dancefloor of light-up tiles (new colours each beat), above it the last frame
# (the screen's own feedback, read through a stereographic fisheye and dimmed), a band of club lights round the horizon.
# The glass is one colour a phrase, banded by a flat light, with a fresnel rim. The cap is fluted chrome with prongs, the
# hook a chrome wire loop and a gold thread up off the frame. Koch snowflakes spiral off the surface in polar cells (a
# spiral of cells, one flake each at most), pushed out a notch on each kick and growing as they go.
# The drop cracks the glass along facet edges (a different set each drop), the cracks glowing ice-blue and the panes
# tilting, fading as q23 halves.
src("baubleplanet", "Bauble planet", "a planet-sized Christmas bauble on a chrome cap and hook, its faceted mirror a spinning fisheye of a dancefloor and the screen's own feedback; Koch snowflakes spiral off it on the kick, the drop cracks it and spins it up",
    "new (xmas cgi): drawn in code", ["cgi_bauble", "cgi_core", "rot", "hash", "hsv", "mx_kicks"],
    """float2 P = cgi_px(c);
float beats = bt_lock > 0.0 ? floor(bt_beats + 0.001) : q2;
float phr = floor(beats / 64.0) + floor(q12 * 5.0);
phr = phr - 5.0 * floor(phr / 5.0);
float3 tint = phr < 0.5 ? float3(0.85, 0.05, 0.10) : (phr < 1.5 ? float3(0.04, 0.62, 0.20) : (phr < 2.5 ? float3(0.88, 0.55, 0.04) : (phr < 3.5 ? float3(0.78, 0.06, 0.62) : float3(0.08, 0.24, 0.92))));
float ec = saturate(q23 * 1.6) * step(0.5, q24);
float spin = q11 * 0.30 + 9.42 * (q24 - q23);
float R = 0.245 * (1.0 + 0.012 * q1);
float2 B = float2(0.0, -0.07);
float2 dq = P - B;
float rl = length(dq) + 0.0001;
float3 o = lerp(float3(0.04, 0.03, 0.30), float3(0.26, 0.02, 0.36), saturate(0.45 - P.y * 1.6));
o += tint * 0.30 * exp(-max(rl / R - 1.0, 0.0) * 5.0);
float lrr = log(rl / R);
float trv = mx_kicks() * 0.20 + q4 * 0.04;
float an = atan2(dq.y, dq.x) * 0.1591549 + 0.5;
float sw = q11 * 0.015 + spin * 0.02;
float gx = (an + lrr * 0.5 - sw) * 9.0;
float ix = floor(gx);
float h1 = bc_hash(float2(ix, 7.0));
float sv = trv * (0.8 + 0.4 * h1);
float gy = (lrr - sv) * 1.8 + h1 * 5.0;
float iy = floor(gy);
float h2 = bc_hash(float2(ix + 3.0, iy));
float lc = (iy + 0.5 - h1 * 5.0) / 1.8 + sv;
float ac = ((ix + 0.5) / 9.0 - lc * 0.5 + sw - 0.5) * 6.2831853;
float rc = R * exp(lc);
float sz = rc * 0.20 * (0.75 + 0.5 * h2);
float2 fq = bc_rot(P - B - float2(cos(ac), sin(ac)) * rc, q11 * (h2 - 0.5) * 2.0 + mx_kicks() * 0.4) / sz;
float2 kf = cgi_koch(fq);
float kd = kf.x * sz;
float fv = step(0.30, h2) * smoothstep(0.0, 0.30, lc) * step(max(abs(fq.x), abs(fq.y)), 1.2);
float3 ice = lerp(float3(0.75, 0.95, 1.0), float3(1.0, 1.0, 1.0) - tint * 0.6, 0.35);
o = lerp(o, lerp(float3(0.45, 0.80, 1.0), ice, 0.4) * 0.8, kf.y * fv * 0.7);
o = lerp(o, ice, smoothstep(0.0022, 0.0006, kd) * fv);
float2 d = dq / R;
float r2 = dot(d, d);
if (r2 < 1.0) {
    float z = sqrt(1.0 - r2);
    float3 n = float3(d.x, d.y, z);
    float lon = atan2(n.x, n.z) + spin;
    float lat = asin(clamp(n.y, -1.0, 1.0));
    float2 fg = float2(lon * 14.0 * 0.1591549, (lat * 0.3183099 + 0.5) * 9.0);
    float2 fi = floor(fg);
    float2 ff = fg - fi;
    fi.x = fi.x - 14.0 * floor(fi.x / 14.0);
    float lq = (fi.x + 0.5) / 14.0 * 6.2831853 - spin;
    float aq = ((fi.y + 0.5) / 9.0 - 0.5) * 3.1415927;
    float3 nf = float3(cos(aq) * sin(lq), sin(aq), cos(aq) * cos(lq));
    float hf = bc_hash(fi + float2(q24 * 3.7, 0.5));
    float3 nm = normalize(lerp(n, nf, 0.6) + (float3(hf, frac(hf * 31.0), frac(hf * 17.0)) - float3(0.5, 0.5, 0.5)) * 0.6 * ec);
    float3 rr = reflect(float3(0.0, 0.0, -1.0), nm);
    float2 rxz = bc_rot(rr.xz, spin * 0.5);
    float3 rf = float3(0.0, 0.0, 0.0);
    if (rr.y < 0.0) {
        float2 th = rxz / max(-rr.y, 0.05) * 1.4;
        float2 ti = floor(th);
        float2 tf = abs(frac(th) - float2(0.5, 0.5));
        float hb = bc_hash(ti + float2(beats * 0.37, 1.0));
        rf = bc_hsv(frac(hb * 3.1 + phr * 0.2), 0.85, 0.25 + 0.65 * step(0.45, hb)) * step(max(tf.x, tf.y), 0.43);
        rf *= saturate(1.2 - length(th) * 0.12);
    }
    if (rr.y >= 0.0) {
        float2 fu = float2(rxz.x, rr.y) / (1.0 + abs(rxz.y));
        float3 fb = tex2D(sampler_main, float2(0.5, 0.5) + float2(fu.x * 0.55, -fu.y * 0.55)).xyz;
        rf = fb * 0.60 + float3(0.10, 0.04, 0.22);
    }
    rf += bc_hsv(floor(atan2(rxz.x, rxz.y) * 1.2732395) * 0.125 + q11 * 0.05, 0.8, 0.9) * exp(-rr.y * rr.y * 400.0) * 0.8;
    float df = floor(saturate(dot(nf, float3(-0.45, 0.55, 0.70))) * 3.0 + 0.5) / 3.0;
    float fr = pow(1.0 - z, 2.0);
    float3 g = tint * (0.16 + 0.34 * df) + rf * (tint * 0.75 + float3(0.25, 0.25, 0.25)) + rf * fr * 0.6;
    g += float3(1.0, 0.95, 0.9) * step(0.93, dot(rr, float3(-0.40, 0.50, 0.77))) * 0.7;
    float fe = min(min(ff.x, 1.0 - ff.x), min(ff.y, 1.0 - ff.y));
    g *= 0.78 + 0.22 * smoothstep(0.0, 0.06, fe);
    float2 cv = bc_rot(d - (float2(bc_hash(float2(q24, 8.1)), bc_hash(float2(q24, 9.3))) - float2(0.5, 0.4)) * 0.8, spin * 0.2);
    float cra = length(cv) + 0.0001;
    float cag = atan2(cv.y, cv.x) * 1.7507044 + 0.4 * (bc_hash(float2(floor(cra * 7.0), q24)) - 0.5);
    float cai = floor(cag);
    float cw = 0.024 / (cra * 0.5711987);
    float ck = step(0.5 - cw, abs(frac(cag) - 0.5)) * step(cra, 0.25 + 1.6 * bc_hash(float2(cai, q24 + 0.5)));
    float cri = floor(cra * 2.6 + 0.3);
    float crg = abs(cra * cos((frac(cag) - 0.5) * 0.5711987) * 2.6 + 0.3 - cri - 0.5);
    ck = max(ck, step(0.5 - 0.05, crg) * step(0.45, bc_hash(float2(cai + 3.0 * cri, q24 + 0.25))) * step(cri, 2.5));
    g *= 1.0 + (bc_hash(float2(cai, cri + q24)) - 0.5) * 0.7 * ec;
    g = lerp(g, float3(0.65, 0.95, 1.0), ck * ec);
    o = lerp(o, g, smoothstep(1.0, 0.985, r2));
}
float ytop = B.y + R * 0.975;
float cx = (P.x - B.x) / 0.05;
float prong = 0.010 * abs(frac(cx * 2.5) - 0.5) * 2.0;
if (abs(cx) < 1.0 && P.y > ytop - 0.014 + prong && P.y < ytop + 0.034) {
    float cq = (floor(cx * 5.0) + 0.5) / 5.0;
    float cy = (P.y - ytop - 0.010) / 0.024;
    float3 cn = normalize(float3(cq, floor(cy * 4.0) * 0.25 * 0.9, sqrt(1.0 - cq * cq)));
    float3 cc = cgi_chrome(reflect(float3(0.0, 0.0, -1.0), cn)) * float3(1.0, 0.90, 0.70);
    o = cc * (0.8 + 0.2 * smoothstep(0.0, 0.25, abs(frac(cx * 5.0) - 0.5)));
}
float2 hk = float2(B.x, ytop + 0.052);
float hl = length(P - hk);
float ht = (hl - 0.017) / 0.0042;
if (abs(ht) < 1.0) {
    float2 hd = (P - hk) / hl;
    o = cgi_chrome(reflect(float3(0.0, 0.0, -1.0), float3(hd * ht, sqrt(1.0 - ht * ht))));
}
if (abs(P.x - B.x) < 0.0022 && P.y > hk.y + 0.016) {
    o = float3(0.95, 0.72, 0.20) * (0.7 + 0.3 * step(0.5, frac(P.y * 160.0)));
}
s = cgi_dither(o, c, 5.0);
""")


# ================================================================= the multiplications
# As viewport.py (see "the multiplications" there): projectM's translator writes every `a * b` as a call that tests for
# 0, and the Mac's driver compiles each, slowly; mul() comes out as a plain product where a side is a scalar. viewport.py's
# rewriter does it (loaded here from its file: the mixer loads parts files as anonymous modules).
def _mul():
    import importlib.util, os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewport.py")
    spec = importlib.util.spec_from_file_location("_cgi_viewport_mul", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m._mul_rewrite


def _split_ifs(code):
    return re.sub(r"(?m)^(\s*)((?:if|else if) \(.*\)) \{$", r"\1\2\n\1{", code)


def _rewrite():
    rw = _mul()
    sym = {"c": "float2", "s": "float3", "sampler_main": "sampler"}
    sym.update({"q%d" % i: "float" for i in range(1, 33)})
    sym.update({n: "float" for n in ("bt_bpm bt_phase bt_beat bt_bar bt_barpos bt_phrasepos bt_beats bt_bars bt_lock "
                                     "bt_beatpulse bt_barpulse bt_phrasepulse").split()})
    fns = {"bc_rot": "float2", "bc_hash": "float", "bc_hsv": "float3", "mx_kicks": "float", "mx_snares": "float"}
    for k in ("cgi_core", "cgi_heart", "cgi_world", "cgi_bauble"):
        NEEDS[k] = rw(_split_ifs(NEEDS[k]), sym, fns)
    for k in SOURCES:
        SOURCES[k]["code"] = rw(_split_ifs(SOURCES[k]["code"]), dict(sym), fns)


_rewrite()

"""Mixer parts for the Xmas video (5 Dec 2026, xmas snow): the cable car, the snow and the fire, as 90s rave visuals
(demo-scene sprites and plasma, fractal tunnels, VHS static), for 2Peng's jungle bootleg of "Last Christmas".

  SOURCES
    gondola       a pixel-sprite cable car (our own drawing: a generic 80s Alpine car, red with a white band, three
                  windows, snow on the roof) riding its rope through a fractal wormhole (a Kali fractal on the tunnel's
                  walls, a deep colour at the far end, never black). The ropes are wireframe lines that sag and ring with
                  the bass; a wireframe pylon passes on every bar, and the car rides up over it. Kick: the car lurches
                  (a swing that dies away). Snare, and the ghost notes (the hats while the tops are in): it stutters, VHS
                  style (jumps a few pixels on a 20 fps grid, a cyan and magenta echo beside it). Drop: it snaps through
                  into a tunnel of a new colour (the new colour comes at you from the far end in half a second, the
                  tunnel rushes on). Light snow falls across it.
    snowspace     hyperspace (mixer_parts/space.py) with snowflakes for stars: six-armed flakes in three depths rushing at
                  you, big dendrite flakes for the near stars, the planets and galaxies still passing, all through VHS
                  snow: tape static that falls like snow, a tracking band rolling down (the picture tears sideways in it,
                  and on the snare), scanlines, the tape's colour cast. Rush: a blizzard (another, denser layer of flakes,
                  more falling static). Drop: the jump to light speed becomes a whiteout: the frame floods with a pale
                  icy colour (blue-violet, never white) as the flakes streak, then clears at the new place.
    snowviewport  the viewport (mixer_parts/viewport.py) with snow: the sideways warp streaks are flakes blown past the
                  window, and every shape that flies past (the formations, the passing solids) is a snow crystal turning
                  in 3D (a six-fold dendrite or plate, its branches by the shape's kind), the same VHS snow over it.
                  Rush: a blizzard (another layer of blown flakes, longer). Drop: as the viewport drops out of warp, a
                  whiteout in pale colour for about two seconds. The crystals are flat, so it is cheaper than viewport.
    acidfire      the chalet fireplace as 303-acid plasma: a demo-scene sine plasma rising as flames out of two logs in a
                  stone fireplace under a beam, posterized in chunky pixels, its palette cycling through acid colours
                  (one turn every 32 beats), the stones lit by it. The treble sharpens the plasma's bands (the filter
                  opening), the bass lifts the flames. Kick: it bubbles (rings rising from the logs, the flames swell a
                  little). Hats: sparks fly up the chimney. Drop: it flares through the whole palette over two seconds.

THE SHEET: textures/bc_xgondola.png (64 x 64, the car in its top-left 32 x 34, read point by point), drawn by
snow_cells/make_gondola.py (our own pixel drawing). The snow sources use no sheets of their own beyond their originals'
(snowspace: bc_spacehyp; snowviewport: none, the geometry sheet is not needed for flat crystals).

DERIVED SOURCES. snowspace and snowviewport are made here from hyperspace's and viewport's code as mixer.py has it when
this file loads (space.py and viewport.py load before xmas_*.py: the loader goes alphabetically), by replacing their
star and shape functions with ours, so a fix to the flight there carries over. Each replacement is asserted: if the
code there changes so that one no longer matches, this file says so on load.

THE PART CONTRACT (mixer.py) holds, with the lit room's exception (as the space sources): every picture sits on colour
(the tunnel's walls, the gas, the stones), never black, saturated so it reads in a lit room for little brightness. The
kick, snare and hats move small things (a swing, a stutter, bubbles, sparks, glints, a tear); the bar and the phrase move
slowly; the drop changes the whole picture over half a second or more, in colour at about the same brightness (the
tunnel colours and the fire's palette are held to a set luminance, the whiteout is a pale colour the gas moves towards,
never a white flash). Beat clock (bt_*): only in our app.
"""
import re
from mixer import _indent, SOURCES as _MIX_SOURCES

NEEDS = {
    # xsn_lum(c, L): c brought to luminance L (Rec. 709 weights on the values as they are), kept within 0..1
    "xsn_lum": """float3 xsn_lum(float3 c, float L)
{
    return saturate(c * (L / max(dot(c, float3(0.2126, 0.7152, 0.0722)), 0.002)));
}
""",
    # xsn_fall(p, n, spd, dens, sd): snow falling down the screen (p the centred screen), n cells across, spd its speed
    # (screen heights a second, about), dens the share of cells with a flake, sd the layer's seed. The cells' row number
    # is wrapped at 512, so the hash stays accurate however long the night runs.
    # xsn_tband(): where the tape's tracking band is (rolls down the screen every 14 s or so).
    # xsn_track(p, amt): the screen position torn sideways for the tracking band, a little all over (amt), and on the
    # snare a few lines (the source draws its picture at the torn position: the tear moves the picture itself).
    # xsn_vhs(p, o, tint, amt, blz): VHS snow over o: static (its brightest grains) that falls like snow, heavier in the
    # tracking band, the tape's colour cast towards tint, alternate scanlines; blz thickens it (the blizzard).
    "xsn_vhs": """float xsn_fall(float2 p, float n, float spd, float dens, float sd)
{
    float2 g = float2(p.x * n + sd * 17.0, (p.y - q11 * spd) * n);
    float2 id = floor(g);
    id.y = id.y - 512.0 * floor(id.y / 512.0);
    float h = bc_hash(id + float2(sd * 3.7, sd * 1.3));
    float2 f = frac(g) - float2(0.5, 0.5) - (float2(h, frac(h * 7.7)) - float2(0.5, 0.5)) * 0.4;
    f.x += 0.16 * sin(q11 * (1.0 + h) + h * 30.0);
    return step(1.0 - dens, frac(h * 13.1)) * smoothstep(0.28, 0.06, length(f)) * (0.55 + 0.45 * h);
}
float xsn_tband()
{
    return frac(q11 * 0.071 + q12) * 0.9 - 0.45;
}
float2 xsn_track(float2 p, float amt)
{
    float fr = floor(q11 * 30.0);
    fr = fr - 997.0 * floor(fr / 997.0);
    float yb = xsn_tband();
    float band = exp(-(p.y - yb) * (p.y - yb) * 2500.0);
    float ln = floor((p.y + 0.3) * 130.0);
    float j = bc_hash(float2(ln, fr * 0.37)) - 0.5;
    float sn = q19 * step(0.82, bc_hash(float2(ln * 0.71, q20 - 64.0 * floor(q20 / 64.0))));
    return float2(p.x + (0.035 * band + 0.003 * amt + 0.030 * sn) * j + 0.0025 * amt * sin(p.y * 31.0 + q11 * 2.3), p.y);
}
float3 xsn_vhs(float2 p, float3 o, float3 tint, float amt, float blz)
{
    float fr = floor(q11 * 30.0);
    fr = fr - 997.0 * floor(fr / 997.0);
    float ln = floor((p.y + 0.3) * 260.0);
    float g = bc_hash(float2(floor(p.x * 300.0) + fr * 0.731, ln * 1.37 + fr * 0.113));
    float yb = xsn_tband();
    float band = exp(-(p.y - yb) * (p.y - yb) * 2500.0);
    float fall = xsn_fall(p, 95.0, 0.05 + 0.10 * blz, 0.06 + 0.18 * blz, 1.0);
    fall = max(fall, xsn_fall(p, 45.0, 0.08 + 0.16 * blz, 0.04 + 0.12 * blz, 2.0));
    float g4 = g * g;
    g4 = g4 * g4;
    float sn = max(g4 * (0.30 + 1.4 * band + 0.25 * blz), fall);
    float3 sc = lerp(tint, float3(0.92, 0.96, 1.0), 0.45 + 0.4 * g);
    o = lerp(o, o * 0.85 + tint * 0.06, amt);
    o += sc * sn * amt * 0.55;
    o *= 1.0 - 0.10 * amt * step(0.5, frac(ln * 0.5));
    return o;
}
""",
    # the flakes for hyperspace's stars. xsn_layer: spc_layer (space.py) with a six-armed flake for each star: the same
    # polar cells and travel, a bigger head, its arms turning slowly, icy white tinted towards the place's colours.
    # xsn_bigflake(q, k): a big dendrite flake (q -1..1 across it; k 0 a fern-like one, 1 a stellar plate) for the near
    # stars: the angle folded six ways, the arm, three side branches at 60 degrees, a hexagonal heart.
    "xsn_flakes": """float3 xsn_layer(float an, float lr, float na, float nl, float tr, float sd, float st, float3 ca, float3 cb)
{
    float gx = an * na;
    float ix = floor(gx);
    float h1 = bc_hash(float2(ix, sd));
    float gy = (lr - tr * (0.75 + 0.5 * h1)) * nl + h1 * 19.0;
    float iy = floor(gy);
    iy = iy - 512.0 * floor(iy / 512.0);
    float h2 = bc_hash(float2(ix + sd, iy));
    float h3 = frac(h2 * 13.73 + h1 * 7.31);
    float2 d = float2(frac(gx) - 0.5 - (h2 - 0.5) * 0.45, frac(gy) - 0.5);
    float sz = 0.085 + 0.085 * h3 * h3;
    float sy = min(sz * (1.0 + st), 0.24);
    float2 e = float2(d.x / sz, d.y / sy);
    float fa = atan2(e.y, e.x) + h2 * 6.2832 + q11 * (h3 - 0.5) * 1.5;
    float arm = pow(abs(cos(3.0 * fa)), 6.0);
    float g = exp(-dot(e, e) * (2.4 - 1.9 * arm)) * (sz / sy);
    float3 tint = lerp(float3(0.88, 0.94, 1.0), lerp(ca, cb, step(0.6, h2)), 0.35 * step(0.45, h3));
    float tw = 1.0 + 0.9 * q21 * step(0.72, frac(h2 * 91.7 + q28 * 0.618));
    return tint * g * step(0.3, h2) * (0.28 + 0.40 * h3) * tw;
}
float xsn_bigflake(float2 q, float k)
{
    float v = 0.0;
    float r = length(q);
    if (r < 1.0) {
        float fan = atan2(q.y, q.x) + k * 0.5236 + q11 * 0.25 * (k - 0.5);
        float fa = abs(frac(fan / 1.0471976 + 0.5) - 0.5) * 1.0471976;
        float2 p = float2(cos(fa), sin(fa)) * r;
        float d = p.x < 0.85 ? abs(p.y) : length(p - float2(0.85, 0.0));
        float sp = k < 0.5 ? 0.20 : 0.28;
        float bq = clamp(floor((p.x - p.y * 0.57735) / sp + 0.5) * sp, sp, 0.70);
        float2 e = p - float2(bq, 0.0);
        float L = (k < 0.5 ? 0.55 : 0.30) * (0.95 - bq);
        d = min(d, length(e - float2(0.5, 0.866) * clamp(dot(e, float2(0.5, 0.866)), 0.0, L)));
        float hd = dot(p, float2(0.866, 0.5)) - (k < 0.5 ? 0.12 : 0.26);
        v = max(smoothstep(0.065, 0.025, d), smoothstep(0.05, 0.02, abs(hd)) * 0.8) + 0.10 * step(hd, 0.0);
        v *= smoothstep(1.0, 0.85, r);
    }
    return v;
}
""",
    # the viewport's warp streaks as blown snow (vp_warp in viewport.py with a flake for a head: rounder and wider, its
    # arms showing in the near rows, a fainter shorter tail; icy white, white and pale pink heads)
    "xsn_blow": """float3 xsn_warp(float an, float lr, float rows, float cl, float tr, float sd, float ln, float wv, float3 tint)
{
    float gy = an * rows + sd * 3.1;
    float iy = floor(gy);
    float h1 = bc_hash(float2(iy, sd));
    float gx = (lr - tr * (0.75 + 0.5 * h1)) / cl + h1 * 31.0;
    float ix = floor(gx);
    ix = ix - 512.0 * floor(ix / 512.0);
    float h2 = bc_hash(float2(ix + sd * 7.0, iy));
    float h3 = frac(h2 * 23.71 + h1 * 3.17);
    float w2 = wv * 1.7;
    float ay = frac(gy) - 0.5 - (h3 - 0.5) * 0.4;
    float ax = (frac(gx) - 0.90) * cl * rows;
    float lr2 = ln * 0.6 * rows * (0.55 + 0.45 * h3);
    float t = saturate(-ax / max(lr2, 0.0001));
    float fa = atan2(ay, ax) + h2 * 6.2832 + q11 * (h3 - 0.5) * 3.0;
    float arm = pow(abs(cos(3.0 * fa)), 6.0) * step(2.5, sd);
    float hd = exp(-(ax * ax + ay * ay) / (w2 * w2) * (1.8 - 1.3 * arm));
    float al = ax > 0.0 ? hd : max((1.0 - t) * (1.0 - t) * 0.45 * exp(-ay * ay / (wv * wv)), hd);
    float v = al * step(sd < 1.5 ? 0.62 : (sd < 2.5 ? 0.52 : 0.42), h2);
    float3 hc = h3 < 0.45 ? float3(0.86, 0.93, 1.0) : (h3 < 0.75 ? float3(1.0, 1.0, 1.0) : float3(1.0, 0.86, 0.95));
    float tw = 1.0 + 1.2 * q21 * step(0.86, frac(h2 * 91.7 + q28 * 0.618));
    return lerp(hc, tint, t) * v * (0.50 + 0.40 * h3) * tw;
}
""",
    # the viewport's shapes as snow crystals: xsn_crystal(q, k, X, Y, ew, cA, cB), float4(light, cover) premultiplied
    # like vp_shape. The crystal lies flat in the plane of the shape's X and Y axes: the pixel is taken into that plane
    # (the 2x2 inverse; an edge-on crystal is held at a thin sliver), the angle folded six ways, then the arm, side
    # branches at 60 degrees (their spacing and length from the kind k, so each family has its own crystals) and a
    # hexagonal plate (a rim and a faint fill). Inks from the family, two fifths of the way to icy white; hats glint.
    "xsn_crystal": """float4 xsn_crystal(float2 q, float k, float3 X, float3 Y, float ew, float3 cA, float3 cB)
{
    float4 o = float4(0.0, 0.0, 0.0, 0.0);
    float det = X.x * Y.y - X.y * Y.x;
    float ad = max(abs(det), 0.12);
    det = det < 0.0 ? -ad : ad;
    float a = (Y.y * q.x - Y.x * q.y) / det;
    float b = (X.x * q.y - X.y * q.x) / det;
    float r = length(float2(a, b));
    if (r < 1.15)
    {
        float fan = atan2(b, a);
        float fa = abs(frac(fan / 1.0471976 + 0.5) - 0.5) * 1.0471976;
        float2 p = float2(cos(fa), sin(fa)) * r;
        float kh = frac(k * 0.618034 + 0.11);
        float sp = 0.15 + 0.12 * kh;
        float bl = 0.35 + 0.35 * frac(kh * 7.0);
        float d = p.x < 1.0 ? abs(p.y) : length(p - float2(1.0, 0.0));
        float bq = clamp(floor((p.x - p.y * 0.57735) / sp + 0.5) * sp, sp, 0.85);
        float2 e = p - float2(bq, 0.0);
        d = min(d, length(e - float2(0.5, 0.866) * clamp(dot(e, float2(0.5, 0.866)), 0.0, bl * (1.0 - bq))));
        float hd = dot(p, float2(0.866, 0.5)) - 0.12 - 0.22 * frac(kh * 3.0);
        float sq = sqrt(ad);
        float core = smoothstep(ew * 1.6, ew * 0.5, d * sq);
        float glow = exp(-d * sq / (ew * 3.5)) * 0.30;
        float rim = smoothstep(ew * 1.4, ew * 0.4, abs(hd) * sq) * 0.6;
        float fill = step(hd, 0.0) * 0.20;
        float3 ink = lerp(lerp(cA, cB, saturate(r)), float3(0.86, 0.93, 1.0), 0.3);
        float hat = 1.0 + 0.8 * q21 * step(0.8, frac(kh * 31.0 + q28 * 0.618));
        float face = 0.6 + 0.4 * sq;
        float fo = smoothstep(1.15, 0.95, r);
        o.rgb = ((ink * (core + glow + rim) + float3(0.85, 0.92, 1.0) * core * 0.25) * face * hat + ink * fill * 0.5) * fo;
        o.a = saturate(core + fill + rim * 0.5) * fo;
    }
    return o;
}
""",
    # the gondola's sprite (bc_xgondola, 64 x 64, the car in the top-left 32 x 34), read at pixel centres
    "xsn_gondola": """sampler sampler_pc_bc_xgondola;
float4 xsn_car(float2 lp)
{
    float4 t = float4(0.0, 0.0, 0.0, 0.0);
    if (lp.x >= 0.0 && lp.x < 32.0 && lp.y >= 0.0 && lp.y < 34.0)
    {
        t = tex2D(sampler_pc_bc_xgondola, (floor(lp) + float2(0.5, 0.5)) / 64.0);
    }
    return t;
}
""",
    # a thin glowing line: d the distance from it
    "xsn_line": """float xsn_line(float d, float w)
{
    return smoothstep(w, w * 0.35, d) + exp(-d * 140.0) * 0.30;
}
""",
}
NEED_DEPS = {"xsn_vhs": ["hash"], "xsn_flakes": ["hash"], "xsn_blow": ["hash"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= gondola
# The tunnel: a vanishing point drifting a little; in polar coordinates (the angle, three times round, and the depth,
# 1/r on from the travel) folded into a Kali fractal (p = |p|/p.p - k, five times; k breathes with the time and the
# bass), its orbit trap and glow picking between the tunnel colour's wall and highlight, fogging to its glow in the
# middle. tun: the tunnel colour, one of six (hues a sixth apart, each colour held to a set luminance so a new one is no
# brighter), a new one on each drop, coming at you from the far end (the wipe) as the travel jumps on 1.6 in 0.55 s.
# The ropes: a track rope and a haul rope, sagging between pylons (a span of 0.62 of the screen, scrolled one span a
# bar: a pylon passes on every bar), the sag deepening with the bass and a standing wave on them with the bass too. The
# pylons: wireframe lattice towers, tapering, cross-braced, a crossarm where the ropes sit. The car: hangs from the track
# rope at xh (drifting slowly), so it rides up over each pylon; swings with a slow sway and a lurch on each kick (a
# damped swing); stutters on the snare and on the hats while the tops are in (the ghost notes): it jumps a few sprite
# pixels on a 20 fps grid, with a cyan or magenta echo of itself beside it. The sprite is 32 x 34 pixels of 0.0048 (the
# car is 15% of the screen wide), turned about its grip.
src("gondola", "Gondola", "a pixel-sprite cable car riding wireframe ropes through a fractal wormhole; a pylon passes each bar, the kick lurches it, the snare stutters it, the drop snaps into a new tunnel colour",
    "new (xmas snow): our own pixel drawing of a generic 80s Alpine cable car (snow_cells/make_gondola.py); a Kali fractal tunnel",
    ["xsn_gondola", "xsn_lum", "xsn_line", "xsn_vhs", "mx_since", "mx_kicks", "rot", "hash", "hsv"],
    """int iz = int(min(q9, 0.0));
float ts = mx_since(q23, 0.8664);
float tk = mx_since_kick();
float bars = bt_beats * 0.25;
float wipe = 0.62 * smoothstep(0.0, 0.55, ts);
float2 vp = float2(0.05 * sin(q11 * 0.19 + q12 * 6.0), 0.035 * sin(q11 * 0.13 + q12 * 2.0));
float2 w = c - vp;
float rr = length(w) + 0.0005;
float tun = floor(q12 * 6.0) + q24 - step(wipe, rr);
tun = tun - 6.0 * floor(tun / 6.0);
float hue = tun * 0.16667 + 0.04;
float3 wa = xsn_lum(bc_hsv(hue, 0.85, 1.0), 0.14);
float3 wb = xsn_lum(bc_hsv(hue + 0.17, 0.65, 1.0), 0.32);
float3 wg = xsn_lum(bc_hsv(hue - 0.09, 0.55, 1.0), 0.40);
float trv = q4 * 0.9 + mx_kicks() * 0.12 + 1.6 * (q24 - 1.0 + smoothstep(0.0, 0.55, ts));
float an = atan2(w.y, w.x) * 0.1591549 + 0.5 + 0.03 * sin(q11 * 0.11);
float z = 0.10 / rr + trv;
float2 fp = float2(abs(frac(an * 3.0 + z * 0.05) - 0.5), abs(frac(z * 0.35) - 0.5)) * 2.2 + float2(0.12, 0.08);
float2 kc = float2(0.80 + 0.06 * sin(q11 * 0.07), 0.64 + 0.04 * min(q8, 2.0));
float trap = 9.0;
float kacc = 0.0;
for (int i = 0; i < 5 + iz; i++)
{
    fp = abs(fp) / max(dot(fp, fp), 0.03) - kc;
    trap = min(trap, abs(fp.x * fp.y));
    kacc += exp(-2.5 * length(fp));
}
float v1 = saturate(kacc * 0.30);
float v2 = smoothstep(0.10, 0.0, trap);
float3 o = lerp(wa * (0.55 + 0.75 * v1), wb, v2 * 0.65);
o *= 0.60 + 0.40 * smoothstep(0.02, 0.35, rr);
o = lerp(o, wg, smoothstep(0.11, 0.0, rr) * 0.85);
float3 ink = lerp(float3(0.86, 0.95, 1.0), wg, 0.25);
float span = 0.62;
float scr = bars * span + q12 * 3.0;
float sag = 0.050 * (0.75 + 0.30 * min(q3, 2.0));
float bv = 0.009 * min(q8, 2.0);
float fx = frac((c.x + scr) / span);
float y1 = -0.180 + sag * 4.0 * fx * (1.0 - fx) + bv * sin(fx * 18.85 - q11 * 9.0) * sin(fx * 3.1416);
float y2 = y1 + 0.013 + 0.005 * sin(fx * 3.1416);
float sl = sag * 4.0 * (1.0 - 2.0 * fx) / span;
float cq = 1.0 / sqrt(1.0 + sl * sl);
float px = span * floor((c.x + scr) / span + 0.5) - scr;
float dx = c.x - px;
float yt = -0.168;
float tt = (c.y - yt) / (0.30 - yt);
float wire = 0.0;
if (abs(dx) < 0.09 && tt > -0.06 && tt < 1.0)
{
    float hw = 0.016 + 0.05 * saturate(tt);
    float sg = frac(saturate(tt) * 5.0);
    float lg = abs(abs(dx) - hw) * step(0.0, tt);
    float br = abs(abs(dx) - abs(sg * 2.0 - 1.0) * hw) * 0.6 + step(hw, abs(dx));
    float rg = sg * 0.095 + step(hw, abs(dx));
    float arm = abs(c.y - yt + 0.004) + max(abs(dx) - 0.040, 0.0) * 8.0;
    wire = xsn_line(min(min(lg, br), min(rg, arm)), 0.0024) * 0.75;
}
wire = max(wire, xsn_line(abs(c.y - y1) * cq, 0.0026));
wire = max(wire, xsn_line(abs(c.y - y2) * cq, 0.0020) * 0.8);
o = lerp(o, ink, saturate(wire) * 0.9);
float xh = -0.04 + 0.035 * sin(q11 * 0.23 + q12 * 4.0);
float fh = frac((xh + scr) / span);
float yh = -0.180 + sag * 4.0 * fh * (1.0 - fh) + bv * sin(fh * 18.85 - q11 * 9.0) * sin(fh * 3.1416);
float lurch = exp(-tk * 3.2) * sin(tk * 10.0) * step(tk, 3.0);
float th = 0.05 * sin(q11 * 1.1 + 0.5 * sin(q11 * 0.37)) + 0.20 * lurch;
float stt = saturate(max(q19, 0.6 * q21 * q29));
float fr = floor(q11 * 20.0);
fr = fr - 997.0 * floor(fr / 997.0);
float jit = bc_hash(float2(fr, 3.1)) - 0.5;
float pxs = 0.0048;
float2 so = floor(float2(jit * 0.06, (bc_hash(float2(fr, 7.3)) - 0.5) * 0.014) * stt / pxs + float2(0.5, 0.5)) * pxs;
float2 hang = float2(xh + 0.012 * lurch, yh);
float2 lp = bc_rot(c - hang - so, -th) / pxs + float2(16.0, 2.5);
float4 car = xsn_car(lp);
float4 gh = xsn_car(lp + float2((jit < 0.0 ? -7.0 : 7.0) * stt, 0.0));
float3 ec = jit < 0.0 ? float3(0.20, 0.95, 1.0) : float3(1.0, 0.25, 0.85);
o = lerp(o, xsn_lum(ec, 0.45) * (0.5 + 0.5 * dot(gh.xyz, float3(0.33, 0.33, 0.33))), gh.w * 0.55 * stt * (1.0 - car.w));
float3 cc = car.xyz * 0.88 + wg * 0.10 * car.w;
o = lerp(o, cc, car.w);
float fl = xsn_fall(c, 70.0, 0.06, 0.07, 3.0) + xsn_fall(c, 34.0, 0.10, 0.04, 4.0);
o += float3(0.80, 0.88, 1.0) * fl * 0.45;
s = o;
""")


# ================================================================= snowspace (from hyperspace)
def _sub(code, old, new, count=None, what=""):
    n = code.count(old)
    if n == 0 or (count is not None and n != count):
        raise SystemExit("mixer_parts/xmas_snow.py: %s: %r found %d times in the original" % (what, old, n))
    return code.replace(old, new)


_C = re.compile(r"(?<![\w.])c(?!\w)")


def _torn(code):
    """The code with c (the screen) replaced by xc, the screen torn by the tape's tracking."""
    return "    float2 xc = xsn_track(c, 0.7 + 0.3 * q25);\n" + _C.sub("xc", code)


def _end(code, new):
    """The last `    s = o;` replaced by new (indented code)."""
    k = code.rstrip().rfind("    s = o;")
    if k < 0 or code[k:].strip() != "s = o;":
        raise SystemExit("mixer_parts/xmas_snow.py: the original no longer ends with s = o;")
    return code[:k] + new


_H = _MIX_SOURCES.get("hyperspace")
_V = _MIX_SOURCES.get("viewport")
if _H is None or _V is None:
    raise SystemExit("mixer_parts/xmas_snow.py: hyperspace and viewport must load first (space.py, viewport.py)")

_h = _sub(_H["code"], "spc_layer(", "xsn_layer(", 3, "hyperspace's star layers")
_h = _sub(_h, "spc_hstar(", "xsn_bigflake(", 1, "hyperspace's near stars")
_h = _sub(_h, "near * (0.70 + 0.20 * q19)", "near * (0.42 + 0.15 * q19) / (1.0 + 2.0 * jmp)", 1, "the near stars' brightness")
_h = _sub(_h, "    float sx = an * 14.0;\n",
          "    if (q25 > 0.01)\n    {\n"
          "        stars += xsn_layer(an, lr, 84.0, 13.0, trv * 1.15, 4.0, st + 1.5 * q25, ca, cb) * 0.40 * q25 * smoothstep(0.02, 0.12, r);\n"
          "    }\n    float sx = an * 14.0;\n", 1, "where the near stars start")
_h = _torn(_h)
# the whiteout: the jump's envelope (0 at the drop, 1 at 0.8 s, gone by about 4 s) floods the frame with a pale icy
# colour (blue-violet towards the place's colour), the flakes and the jump's streaks kept over it; then the tape
_h = _end(_h, _indent("""float wo = 0.45 * jmp;
float3 fog = lerp(float3(0.50, 0.62, 0.86), ca, 0.30) * 0.40;
o = (lerp(o, fog, wo) + stars * wo * 0.25) * 0.80;
s = xsn_vhs(xc, o, lerp(ca, cb, 0.5) * 0.55 + float3(0.05, 0.05, 0.10), 0.50 + 0.25 * q25 + 0.15 * jmp, q25 + 0.35 * jmp);
"""))
SOURCES["snowspace"] = dict(
    label="Snow Space", about="hyperspace with snowflakes for stars, through VHS snow (static falling like snow, a tracking band); rush brings a blizzard, the drop a whiteout in pale colour",
    origin="new (xmas snow), from hyperspace (space.py: its NASA photographs)",
    needs=[n for n in _H["needs"] if n != "spc_fly"] + ["xsn_flakes", "xsn_vhs"], code=_h)

# ================================================================= snowviewport (from viewport)
# viewport's code has been through its _mul_rewrite (viewport.py): its scalar products are mul(); ours are added as
# plain code (no loops of products: the driver's compile time is not at stake).
_v = _sub(_V["code"], "vp_warp(", "xsn_warp(", 4, "viewport's warp streaks")
_v = _sub(_v, "vp_shape(dq / rs, kd, X, Y, Z, an4, pk, ews / rs, ca, cb)", "xsn_crystal(dq / rs, kd, X, Y, ews / rs, ca, cb)", 1,
          "viewport's shapes")
_v = _sub(_v, "    o += st;\n",
          "    if (q25 > 0.01)\n    {\n"
          "        st += xsn_warp(an, lr, 70.0, 0.30, trv * 0.45, 5.0, 0.22 * sl + 0.12 * q25, 0.12, float3(0.70, 0.85, 1.0)) * 0.80 * q25;\n"
          "    }\n    o += st;\n", 1, "where the streaks are added")
_v = _torn(_v)
# the whiteout: from the drop (ts, seconds since it) up over 0.45 s while the warp stops, held, gone by 2.4 s as the
# warp starts again; the gas's colour lifted to a pale icy one, the crystals kept over it
_v = _end(_v, _indent("""float wo = 0.50 * smoothstep(0.0, 0.45, ts) * (1.0 - smoothstep(1.2, 2.4, ts));
float3 fog = lerp(float3(0.52, 0.64, 0.86), ga * 2.2, 0.30) * 0.50;
o = lerp(o, fog, wo) + st * wo * 0.30;
s = xsn_vhs(xc, o, ga * 1.6 + float3(0.06, 0.06, 0.10), 0.50 + 0.25 * q25 + 0.15 * wo, q25 + 0.6 * wo);
"""))
_vneeds = [n for n in _V["needs"] if n != "vp_shape"] + ["vp_geo", "xsn_blow", "xsn_crystal", "xsn_vhs"]
SOURCES["snowviewport"] = dict(
    label="Snow Viewport", about="the viewport's sideways warp as blown snow, its formations and passing shapes as snow crystals turning in 3D, through VHS snow; rush a blizzard, the drop a whiteout in pale colour",
    origin="new (xmas snow), from viewport (viewport.py)", needs=_vneeds, code=_v)


# ================================================================= acidfire
# The fireplace (the picture in chunky pixels, 220 across): a stone wall (courses 0.045 high, stones of random length,
# mortar lines, tinted towards the palette and lit by the fire near the opening), a wooden beam for a mantel, an arched
# opening (0.60 wide) with a hearth slab, a sooty back wall in the palette's deep colour. In it two crossed logs with
# embers in their cracks, and the flames: a sine plasma (four waves, one of them round a wandering centre) scrolled
# upward and wavering, inside a flame body that narrows as it rises; the flame's height follows the bass and swells a
# little on the kick and on the drop. Its value is posterized (7 levels, up to 13 while the tops are in) and rung by a
# resonance (bands round the flame's contours, tighter with the treble: the 303 filter opening). cyc: the palette's turn,
# one every 32 beats; one more on each drop, over two seconds (the flare). Colours from the hue wheel, each held to the
# luminance its flame value asks for, so the cycling never changes the brightness.
# Kick: bubbles (six rings rising out of the logs from each kick, growing and fading over a second). Hats: sparks
# (single chunky pixels in a rising grid, a new scatter each hat, dying in a quarter second).
src("acidfire", "Acid Fire", "the chalet fireplace as 303-acid plasma: chunky-pixel flames cycling through acid colours in a stone fireplace; kick bubbles, hats spark, the drop flares through the palette",
    "new (xmas snow): a demo-scene sine plasma; the fireplace drawn in code",
    ["xsn_lum", "mx_since", "rot", "hash", "hsv"],
    """int iz = int(min(q9, 0.0));
float t = q11;
float2 pq = (floor(c * 220.0) + float2(0.5, 0.5)) / 220.0;
float ts = mx_since(q23, 0.8664);
float tk = mx_since_kick();
float jd = 1.0 - q23 * (2.0 - q23);
float fl = 4.0 * q23 * (1.0 - q23);
float cyc = bt_beats * 0.03125 + q12 + (q24 - 1.0 + jd);
float2 fp = pq - float2(0.0, 0.03);
float ow = 0.30;
float hearth = 0.19;
float xo = saturate(1.0 - (fp.x / ow) * (fp.x / ow));
float arch = -0.15 - 0.07 * sqrt(xo);
float inside = step(abs(fp.x), ow) * step(arch, fp.y) * step(fp.y, hearth);
float dop = max(max(abs(fp.x) - ow, arch - fp.y), fp.y - hearth);
float flk = 0.85 + 0.10 * sin(t * 13.0) + 0.05 * sin(t * 29.0 + 1.0);
float sr = floor((pq.y + 0.5) / 0.045);
float sx = pq.x / 0.075 + bc_hash(float2(sr, 1.0)) * 3.0;
float si = floor(sx);
float2 sf = float2(frac(sx) * 1.667, frac((pq.y + 0.5) / 0.045));
float mort = smoothstep(0.0, 0.10, min(min(sf.x, 1.667 - sf.x), min(sf.y, 1.0 - sf.y)));
float sh = bc_hash(float2(si, sr + 7.0));
float3 sa = xsn_lum(bc_hsv(cyc + 0.55, 0.45, 1.0), 0.13);
float3 sb = xsn_lum(bc_hsv(cyc + 0.70, 0.35, 1.0), 0.19);
float3 warm = xsn_lum(bc_hsv(cyc + 0.05, 0.85, 1.0), 0.40);
float3 o = lerp(sa, sb, sh) * (0.55 + 0.45 * mort);
o += warm * exp(-max(dop, 0.0) * 9.0) * 0.55 * flk * (0.5 + 0.5 * mort);
float beam = step(abs(pq.y + 0.215), 0.022) * step(abs(pq.x), 0.42);
float3 wood = xsn_lum(float3(0.55, 0.30, 0.18), 0.16) * (0.85 + 0.15 * sin(pq.x * 140.0 + sin(pq.y * 90.0) * 2.0));
o = lerp(o, wood + warm * 0.15 * flk, beam);
float slab = step(hearth, fp.y) * step(fp.y, hearth + 0.03) * step(abs(fp.x), ow + 0.05);
o = lerp(o, sb * 1.3 + warm * 0.25 * flk, slab);
float3 deep = xsn_lum(bc_hsv(cyc + 0.80, 0.70, 1.0), 0.06);
float h = hearth - 0.035 - fp.y;
float y2 = fp.y + t * (0.30 + 0.10 * q22);
float x2 = fp.x + 0.025 * sin(y2 * 23.0 + t * 2.1) + 0.015 * sin(y2 * 41.0 - t * 3.3) + 0.012 * q1 * sin(y2 * 70.0 + t * 5.0);
float pl = sin(x2 * 19.0 + t * 1.7) + sin(y2 * 23.0 - t * 0.9) + sin((x2 + y2) * 15.0 + t * 1.3) + sin(length(float2(x2 * 1.3, y2) - float2(0.1 * sin(t * 0.7), 0.0)) * 31.0 - t * 2.0);
pl = pl * 0.125 + 0.5;
float fh = 0.24 + 0.05 * min(q8, 2.0) + 0.06 * q1 + 0.08 * fl;
float wid = 0.04 + 0.20 * (1.0 - 0.7 * saturate(h / fh));
float body = saturate(1.0 - abs(x2) / wid);
float I = saturate(body * 1.5 * (1.0 - h / fh) + (pl - 0.5) * 1.0) * step(-0.02, h);
float lv = 7.0 + 6.0 * saturate(q29);
I = floor(I * lv + 0.5) / lv;
float res = 1.0 + 1.5 * saturate(q6 - 0.6);
float ring = 0.5 + 0.5 * sin(I * 18.85 * res - t * 4.0);
float3 fire = xsn_lum(bc_hsv(frac(I * 0.45 + cyc + ring * 0.06), 0.80, 1.0), 0.07 + 0.50 * I * I + 0.07 * ring * I);
float3 inn = lerp(deep * (0.8 + 0.4 * (1.0 - saturate(-h / 0.3))), fire, smoothstep(0.0, 0.12, I));
float2 l1 = bc_rot(fp - float2(-0.06, hearth - 0.020), -0.15);
float2 l2 = bc_rot(fp - float2(0.07, hearth - 0.026), 0.20);
float d1 = length(float2(max(abs(l1.x) - 0.12, 0.0), l1.y)) - 0.022;
float d2 = length(float2(max(abs(l2.x) - 0.12, 0.0), l2.y)) - 0.021;
float dl = min(d1, d2);
float ember = smoothstep(0.6, 1.0, sin((d1 < d2 ? l1.x : l2.x) * 90.0 + t * 0.7) * 0.5 + 0.5 + 0.3 * sin(t * 3.0 + pq.x * 40.0));
float3 logc = lerp(xsn_lum(float3(0.45, 0.25, 0.30), 0.07), warm, ember * smoothstep(-0.012, -0.002, dl) * 0.8);
inn = lerp(inn, logc, step(dl, 0.0));
float kn = floor(q2);
kn = kn - 256.0 * floor(kn / 256.0);
float bub = 0.0;
float bi = 0.0;
for (int i = 0; i < 6 + iz; i++)
{
    float hb = bc_hash(float2(bi, kn));
    float2 bp = float2((hb - 0.5) * 0.34 + 0.02 * sin(tk * 6.0 + hb * 20.0), hearth - 0.04 - tk * (0.18 + 0.16 * frac(hb * 7.0)));
    float br = (0.010 + 0.016 * frac(hb * 3.3)) * (1.0 + tk * 1.2);
    float bd = length(pq - bp);
    bub = max(bub, (smoothstep(0.006, 0.002, abs(bd - br)) + 0.25 * step(bd, br)) * exp(-tk * 2.2));
    bi += 1.0;
}
inn = lerp(inn, xsn_lum(bc_hsv(cyc + 0.33, 0.75, 1.0), 0.50), saturate(bub) * step(tk, 2.5));
float hn = q28 - 256.0 * floor(q28 / 256.0);
float ha = mx_since(q21, 24.93);
float2 sg = float2(pq.x * 70.0, (pq.y + ha * 0.40) * 70.0);
float spk = step(0.975, bc_hash(floor(sg) + float2(hn * 1.7, hn * 0.37))) * step(length(frac(sg) - float2(0.5, 0.5)), 0.32);
spk *= exp(-ha * 5.0) * step(ha, 1.0) * step(abs(fp.x), ow - 0.02) * smoothstep(hearth - 0.02, 0.0, fp.y);
inn += xsn_lum(bc_hsv(cyc + 0.15, 0.40, 1.0), 0.80) * spk;
o = lerp(o, inn, inside);
s = o;
""")

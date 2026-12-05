"""Bog Couture Xmas: the 1994 jungle rave flyer and the pirate station (5 Dec 2026, for the video to 2Peng's jungle
bootleg of "Last Christmas": "glitched up psychadelic lofi jungle 90's chique", "90s NOSTALGIA").

  SOURCES
    raveflyer  A jungle rave flyer from 1994 come to life. LAST CHRISTMAS in airbrushed chrome 3D type (a bevelled face
               reflecting a sky-and-horizon chrome gradient, a deep extrusion, a black keyline) over a fractal sky (a
               Julia set in deep indigo, violet and ice blue, slowly turning) with fractal snowflakes falling and laser
               beams fanning from the corners. Round it the flyer clutter: a ray-traced chrome robot snowman (the mascot)
               and four slots of flyer bits. The first slot is the headline act, 2PENG (the only act named: Benji,
               5 Dec), a little bigger, in one of two designs; the other three cycle through made-up flyer words:
               starbursts (LIVE PA, MC, LASERS + LIGHTS, + SPECIAL GUESTS), ALL NIGHT LONG, 9PM - 6AM, the XMAS FM
               101.4 badge, BREAKING BEAT, 2PENG IN THE MIX, JUNGLE MASSIVE, STRICTLY JUNGLE, BREAKS + BASS and
               airbrushed sparkles.
               bar: one slot changes each bar (in turn), popping in with a spin
               kick: the type pumps (grows 7% and settles), the snowman bounces
               hats: airbrush glints flash on the chrome (small)
               energy: the lasers sweep slower and dim a little in a breakdown
               drop: the whole flyer reassembles in a new layout (eight: four designs and their mirror images): every
               piece flies apart, spins and lands in its new place over about a second
               The flyer changes no large area's brightness by itself: the type and clutter move, the sky stays.
  POSTS
    pirate     An 8-bit pirate radio broadcast over the picture, on a 320 x 180 grid of square pixels in a 5 x 7 pixel
               font (flyer_cells/make_flyer.py draws it, point-sampled, so the letters stay crisp): the XMAS FM 101.4
               call sign top left with an ON AIR tally and STEREO, a tuning dial top right (88-108) whose needle wobbles
               on the bass and a signal meter that follows it, and a ticker of made-up shout-outs along the bottom.
               drop: the signal goes: half a second of chunky static (it keeps each pixel's brightness, so it is not a
               flash) with NO SIGNAL and a rolling bar, then a BREAKING BEAT newsflash slides across the middle for
               about three seconds and slides off. No blinking: nothing here follows the kick, snare or hats except the
               dial's needle and meter (small).

Both are generic: no place names, no stations, brands or people. The sheets are drawn by flyer_cells/make_flyer.py
(bc_xflyer.png, bc_xpirate.png); its ticker length must match PIRATE_TICKER_PX here.
"""
from mixer import _indent

PIRATE_TICKER_PX = 3318      # make_flyer.py prints it

NEEDS = {
    # ---------------------------------------------------------------- the flyer sheet (flyer_draw.swift lays it out)
    # xfl_cell(q, r): the sheet read at q (-1..1 across the cell, y down) in the cell r = (x0, y0, w, h) in pixels,
    # clamped half a pixel inside so the linear filter never reads the next cell; 0 outside the cell
    "xfl_sheet": """sampler sampler_fw_bc_xflyer;
float4 xfl_cell(float2 q, float4 r)
{
    float4 o = float4(0.0, 0.0, 0.0, 0.0);
    if (max(abs(q.x), abs(q.y)) < 1.0)
    {
        float2 px = r.xy + clamp((q * 0.5 + float2(0.5, 0.5)) * r.zw, float2(1.0, 1.0), r.zw - float2(1.0, 1.0));
        o = tex2D(sampler_fw_bc_xflyer, px / 2048.0);
    }
    return o;
}
float4 xfl_clutter(float k)
{
    float4 r = float4(512.0 * (k - 4.0 * floor(k * 0.25)), 1280.0 + 256.0 * floor(k * 0.25), 512.0, 256.0);
    r = k > 11.5 ? float4(512.0 * (k - 12.0), 1024.0, 512.0, 256.0) : r;
    r = k > 13.5 ? float4(1536.0, 512.0 + 256.0 * (k - 14.0), 512.0, 256.0) : r;
    return r;
}
""",
    # xfl_chrome(t, q, hue): one letter cell's data t (R face, GB normal / extrusion depth and keyline, A the letter)
    # shaded as 90s airbrushed chrome: the face reflects a sky over a hard horizon (set by the height in the letter and
    # the bevel's normal, so the horizon runs through every letter and bends round the bevels), the extrusion runs from
    # magenta to deep blue, the keyline is black. hue 0 silver-blue chrome, 1 gold chrome. float4(colour, alpha)
    "xfl_chrome": """float4 xfl_chrome(float4 t, float2 q, float hue, float sh)
{
    float2 n = t.yz * 2.0 - float2(1.0, 1.0);
    float e = q.y * 0.55 + n.y * 1.9 - 0.06 + 0.05 * sin(q.x * 2.0 + sh);
    float3 sky = lerp(float3(0.92, 0.97, 1.0), float3(0.10, 0.22, 0.78), saturate(-e * 2.2));
    float3 gnd = lerp(float3(0.22, 0.08, 0.16), float3(1.0, 0.62, 0.30), saturate(e * 1.8 - 0.08));
    gnd = lerp(gnd, float3(0.55, 0.16, 0.35), saturate(e * 1.6 - 1.0));
    float3 ch = e < 0.0 ? sky : gnd;
    ch += float3(1.0, 1.0, 1.0) * pow(saturate(1.0 - abs(e + 0.03) * 9.0), 3.0) * 0.6;
    ch += float3(0.9, 0.95, 1.0) * pow(saturate(dot(n, float2(-0.6, -0.7))), 6.0) * 0.8;
    ch *= lerp(float3(1.0, 1.0, 1.0), float3(1.15, 0.85, 0.42), hue);
    float3 side = lerp(lerp(float3(0.95, 0.12, 0.62), float3(0.35, 0.05, 0.75), hue), float3(0.06, 0.02, 0.28), t.y);
    float3 off = lerp(side, float3(0.0, 0.0, 0.02), t.z);
    return float4(lerp(off, ch, saturate(t.x * 1.15)), t.w);
}
""",
    # one transform of a layout: xfl_lay(L, i) = (x, y, scale, turn) of piece i (0 LAST, 1 CHRISTMAS, 2 the snowman,
    # 3-6 the clutter slots) in design L (0-3)
    "xfl_lay": """float4 xfl_pick(float L, float4 a, float4 b, float4 c, float4 d)
{
    return L < 0.5 ? a : (L < 1.5 ? b : (L < 2.5 ? c : d));
}
float4 xfl_lay(float L, float i)
{
    float4 o = xfl_pick(L, float4(-0.17, -0.125, 0.80, -0.09), float4(0.0, -0.14, 0.85, 0.0), float4(-0.16, 0.045, 0.85, 0.06), float4(-0.22, -0.19, 0.75, 0.0));
    o = i > 0.5 ? xfl_pick(L, float4(0.0, 0.0, 0.95, -0.09), float4(0.0, -0.01, 0.98, 0.0), float4(0.0, 0.17, 0.95, 0.06), float4(0.02, -0.065, 0.92, -0.05)) : o;
    o = i > 1.5 ? xfl_pick(L, float4(0.40, -0.15, 0.85, 0.05), float4(-0.41, 0.15, 0.85, -0.06), float4(0.39, -0.10, 1.0, 0.0), float4(-0.38, 0.14, 0.95, 0.08)) : o;
    o = i > 2.5 ? xfl_pick(L, float4(-0.31, 0.19, 0.95, 0.10), float4(-0.33, -0.205, 0.9, -0.06), float4(-0.32, -0.205, 0.9, -0.10), float4(0.02, 0.11, 0.85, 0.04)) : o;
    o = i > 3.5 ? xfl_pick(L, float4(0.05, 0.215, 0.9, -0.04), float4(0.36, -0.225, 0.9, 0.08), float4(0.04, -0.215, 0.85, 0.05), float4(0.36, 0.11, 0.85, -0.08)) : o;
    o = i > 4.5 ? xfl_pick(L, float4(0.37, 0.19, 0.85, 0.12), float4(0.05, 0.20, 0.9, -0.03), float4(-0.38, -0.085, 0.75, 0.25), float4(0.0, 0.225, 0.8, 0.0)) : o;
    o = i > 5.5 ? xfl_pick(L, float4(0.12, -0.225, 0.8, -0.10), float4(0.37, 0.20, 0.85, 0.10), float4(0.12, -0.085, 0.75, -0.08), float4(0.33, 0.225, 0.8, 0.10)) : o;
    return o;
}
""",
    # the fractal sky: a Julia set, smooth-coloured in deep indigo, violet and ice blue (never black: the room is lit)
    "xfl_julia": """float3 xfl_julia(float2 p, float2 k)
{
    int iz = int(min(q9, 0.0));
    float2 z = p;
    float n = 0.0;
    float m = 0.0;
    for (int i = 0; i < 22 + iz; i++)
    {
        z = float2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y) + k;
        m = dot(z, z);
        if (m > 16.0)
        {
            break;
        }
        n += 1.0;
    }
    float sm = n - log2(max(log2(max(m, 1.0001)), 0.0001)) + 4.0;
    float f = saturate(sm / 22.0);
    float3 a = lerp(float3(0.07, 0.03, 0.20), float3(0.30, 0.06, 0.48), smoothstep(0.0, 0.35, f));
    a = lerp(a, float3(0.18, 0.42, 0.78), smoothstep(0.35, 0.75, f));
    a = lerp(a, float3(0.80, 0.92, 1.0), smoothstep(0.75, 1.0, f) * 0.55);
    return n > 21.5 + float(iz) ? float3(0.10, 0.04, 0.26) : a;
}
""",
    # a fractal snowflake (dendrite) at q (its radius about 1): six arms, each with two pairs of side branches
    "xfl_flake": """float xfl_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    return length(pa - ba * saturate(dot(pa, ba) / dot(ba, ba)));
}
float xfl_flake(float2 q)
{
    float r = length(q);
    float an = atan2(q.y, q.x);
    an = an - 1.0471976 * floor(an / 1.0471976 + 0.5);
    float2 p = float2(r * cos(an), abs(r * sin(an)));
    float d = xfl_seg(p, float2(0.0, 0.0), float2(1.0, 0.0));
    d = min(d, xfl_seg(p, float2(0.42, 0.0), float2(0.66, 0.30)));
    d = min(d, xfl_seg(p, float2(0.68, 0.0), float2(0.84, 0.19)));
    d = min(d, xfl_seg(p, float2(0.20, 0.0), float2(0.28, 0.12)));
    return d;
}
""",
    # ---------------------------------------------------------------- the pirate sheet: 1024 x 128, rows of 8 pixels
    # xpr_tx(t): the letter at sheet pixel t, point by point (R); xpr_txg the ticker's colour (G)
    "xpr_sheet": """sampler sampler_pc_bc_xpirate;
float2 xpr_tx(float2 t)
{
    float inb = step(0.0, t.x) * step(t.x, 1023.0) * step(0.0, t.y) * step(t.y, 127.0);
    float2 v = tex2D(sampler_pc_bc_xpirate, (floor(t) + float2(0.5, 0.5)) / float2(1024.0, 128.0)).xy;
    return float2(step(0.5, v.x), v.y) * inb;
}
float xpr_row(float2 g, float2 at, float k, float row, float w)
{
    float2 t = floor((g - at) / k);
    return xpr_tx(float2(t.x, row * 8.0 + t.y)).x * step(0.0, t.x) * step(t.x, w - 1.0) * step(0.0, t.y) * step(t.y, 7.0);
}
float xpr_box(float2 g, float4 r)
{
    return step(r.x, g.x) * step(g.x, r.z) * step(r.y, g.y) * step(g.y, r.w);
}
""",
}

SOURCES = {}
POSTS = {}

# ================================================================= raveflyer
# Clocks: xb the beats (the app's, or the kicks with no tempo yet), bars = whole bars; slot j changes on the bars where
# (bars - j) mod 4 = 0, nj times so far, its age in beats since. ts: seconds since the drop (80 before the first);
# e: the reassembly, 0 at the drop to 1 about 1.1 s later; L the design (and mr its mirror) now, Lp before the drop.
# Slot 0 (piece 3) is always the headline act, 2PENG (cells 5 and 9, by turns); slots 1-3 pick from the other 15 cells,
# 3 j + 7 nj apart (mod 15), so no two slots show the same cell at once.
_FLYER = """float xb = bt_lock > 0.0 ? bt_beats : mx_kicks();
float bars = floor(xb * 0.25 + 0.001);
float bpos = xb - 4.0 * bars;
float ts = mx_since(q23, 0.8664);
float e = saturate(ts / 1.1);
e = e * e * (3.0 - 2.0 * e);
float sw = sin(3.1415927 * e);
float lk = floor(q24 + q12 * 8.0);
float L = lk - 4.0 * floor(lk * 0.25);
float mr = step(0.5, frac(lk * 0.5 + 0.25 * floor(lk * 0.25)));
float lkp = lk - 1.0;
float Lp = lkp - 4.0 * floor(lkp * 0.25);
float mrp = step(0.5, frac(lkp * 0.5 + 0.25 * floor(lkp * 0.25)));
float en = saturate(q22);
float sp = (q12 - 0.5) * 6.0 + q11 * 0.02;
float2 jk = float2(-0.745, 0.12) + 0.06 * float2(cos(sp), sin(sp * 1.3));
float2 jp = bc_rot(c, q11 * 0.015 + q12 * 6.0) * 3.0;
float3 sky = xfl_julia(jp, jk);
sky = lerp(sky, sky * float3(0.85, 0.75, 1.2), saturate(c.y * 2.0 + 0.4));
s = sky;
float nb = 4.0;
float lz = 0.0;
float3 lc = float3(0.0, 0.0, 0.0);
for (int side = 0; side < 2; side++)
{
    float sd = float(side);
    float2 o = float2(lerp(-0.52, 0.52, sd), 0.30);
    float2 d = c - o;
    float a = atan2(-d.y, d.x * (1.0 - 2.0 * sd));
    float sweep = 0.95 + 0.35 * sin(q11 * (0.5 + 0.5 * en) + sd * 2.1 + q12 * 5.0);
    float bi = floor((a - sweep + 0.6) / 1.2 * nb + 0.5);
    float ba = sweep - 0.6 + bi * 1.2 / nb;
    float off = abs(sin(a - ba)) * length(d);
    float on = step(abs(bi - (nb - 1.0) * 0.5), (nb - 1.0) * 0.5 + 0.01);
    float bw = exp(-off * off * 60000.0) + 0.2 * exp(-off * off * 1500.0);
    float3 lcol = lerp(float3(0.25, 1.0, 0.35), float3(1.0, 0.15, 0.3), frac(bi * 0.5 + sd * 0.5 + floor(bars / 8.0) * 0.5));
    lc += lcol * bw * on * (0.55 + 0.25 * q1) * (0.6 + 0.4 * en);
}
s += lc;
float3 snow = float3(0.0, 0.0, 0.0);
for (int ly = 0; ly < 2; ly++)
{
    float lf = float(ly);
    float cs = lerp(0.085, 0.05, lf);
    float2 sc = c / cs + float2(sin(q11 * 0.3 + lf * 2.0) * 0.6, -q11 * lerp(0.9, 1.4, lf) - q4 * 0.3);
    float2 id = floor(sc);
    float h = bc_hash(id + float2(lf * 17.0, 3.0));
    float2 fp = frac(sc) - float2(0.5, 0.5) - (float2(bc_hash(id + float2(5.0, lf)), bc_hash(id + float2(lf, 9.0))) - float2(0.5, 0.5)) * 0.4;
    float fr = lerp(0.22, 0.38, bc_hash(id + float2(2.0, 7.0)));
    float fd = xfl_flake(bc_rot(fp, q11 * (h - 0.5) * 1.5) / fr) * fr;
    float on = step(0.80 - 0.10 * lf, h);
    snow += float3(0.85, 0.93, 1.0) * on * (smoothstep(0.035, 0.012, fd) * 0.85 + 0.12 * smoothstep(0.12, 0.0, fd)) * lerp(1.0, 0.55, lf);
}
s = lerp(s, max(s, snow), 0.9);
float pump = 1.0 + 0.07 * q1;
for (int k = 0; k < 7; k++)
{
    float fi = 6.0 - float(k);
    float4 tn = xfl_lay(L, fi);
    float4 tp = xfl_lay(Lp, fi);
    tn.x *= 1.0 - 2.0 * mr;
    tn.w *= 1.0 - 2.0 * mr;
    tp.x *= 1.0 - 2.0 * mrp;
    tp.w *= 1.0 - 2.0 * mrp;
    float hr = bc_hash(float2(fi, q24));
    float4 tf = lerp(tp, tn, e);
    tf.xy += float2(cos(hr * 6.283 + fi), sin(hr * 6.283 + fi)) * 0.28 * sw;
    tf.w += (hr - 0.5) * 5.0 * sw;
    tf.z *= 1.0 - 0.45 * sw;
    float j = fi - 3.0;
    float nj = floor((bars - j) * 0.25 + 0.001);
    float age = bars - j - 4.0 * nj + bpos * 0.25;
    float pop = saturate(age * 3.0);
    pop = 1.0 + (1.0 - pop) * (pop * 2.2 - 1.0) * step(2.5, fi);
    tf.z *= fi < 1.5 ? pump : (fi < 2.5 ? 1.0 : pop * (1.0 + 0.25 * step(abs(fi - 3.0), 0.5)));
    tf.w += fi > 2.5 ? (1.0 - saturate(age * 3.0)) * 1.6 : 0.0;
    tf.y -= abs(fi - 2.0) < 0.5 ? 0.014 * q1 : 0.0;
    float2 hs = fi < 0.5 ? float2(0.21, 0.105) : (fi < 1.5 ? float2(0.42, 0.105) : (fi < 2.5 ? float2(0.115, 0.1725) : float2(0.15, 0.075)));
    float2 q = bc_rot(c - tf.xy, -tf.w) / (hs * max(tf.z, 0.05));
    if (max(abs(q.x), abs(q.y)) < 1.0)
    {
        float cx = 3.0 * j + 7.0 * nj + floor(q12 * 15.0) + 5.0 * q24;
        cx = cx - 15.0 * floor(cx / 15.0);
        float cell = cx + step(4.5, cx) + step(7.5, cx);
        cell = j < 0.5 ? 5.0 + 4.0 * step(0.5, frac((nj + q24) * 0.5)) : cell;
        float4 r = fi < 0.5 ? float4(0.0, 512.0, 1024.0, 512.0) : (fi < 1.5 ? float4(0.0, 0.0, 2048.0, 512.0) : (fi < 2.5 ? float4(1024.0, 512.0, 512.0, 768.0) : xfl_clutter(cell)));
        float4 t = xfl_cell(q, r);
        float4 v = fi < 1.5 ? xfl_chrome(t, q, step(0.5, frac((lk + fi) * 0.5)), q11 * 0.4 + fi) : t;
        s = lerp(s, v.xyz, v.w);
    }
}
float2 gq = c - xfl_lay(L, 1.0).xy * float2(1.0 - 2.0 * mr, 1.0);
for (int g = 0; g < 2; g++)
{
    float fg = float(g);
    float2 gp = float2(bc_hash(float2(q28, fg)) - 0.5, bc_hash(float2(fg, q28)) - 0.5) * float2(0.7, 0.12);
    float2 gd = abs(gq - gp);
    float gl = q21 * (exp(-gd.x * 900.0) * exp(-gd.y * 60.0) + exp(-gd.y * 900.0) * exp(-gd.x * 60.0) + 0.6 * exp(-dot(gd, gd) * 4000.0));
    s += float3(1.0, 0.97, 0.9) * gl * 0.9;
}
s = saturate(s);
"""

SOURCES["raveflyer"] = dict(
    label="Rave flyer",
    about="a 1994 jungle rave flyer come to life: LAST CHRISTMAS in airbrushed chrome 3D type over a fractal sky, fractal snow and lasers, a chrome robot snowman and flyer clutter (one piece changes each bar); the type pumps on the kick; the drop reassembles the flyer in a new layout",
    origin="new (xmas): the 90s rave flyer; our own chrome type, ray-marched mascot and made-up line-up",
    needs=["xfl_sheet", "xfl_chrome", "xfl_lay", "xfl_julia", "xfl_flake", "mx_kicks", "mx_since", "hash", "rot"],
    code=_indent(_FLYER))

# ================================================================= pirate
# g: the 320 x 180 grid (square pixels; 16:9 fills it). ts: seconds since the drop (80 before the first). st: the static
# (a half-second hit at the drop, gone by 0.65 s); nf: the newsflash's slide (in 0.35-0.6 s, out 3.4-3.7 s).
_PIRATE = """float2 p = (uv - float2(0.5, 0.5)) * aspect.xy;
float2 g = floor((p + float2(0.5, 0.28125)) * 320.0);
float ts = mx_since(q23, 0.8664);
float st = (1.0 - smoothstep(0.35, 0.65, ts)) * step(0.02, q23);
float fr = floor(q11 * 30.0);
float nz = bc_hash(g + float2(fr * 0.37, fr * 0.11));
float lu = dot(col, float3(0.30, 0.59, 0.11));
col = lerp(col, float3(1.0, 1.0, 1.0) * nz * 2.0 * lu, 0.05 + 0.06 * q25);
float roll = step(abs(frac(g.y / 180.0 - q11 * 1.7) - 0.5), 0.06);
float3 sv = float3(0.9, 0.92, 1.0) * nz * 2.0 * max(lu, 0.06) * (1.0 - 0.6 * roll);
col = lerp(col, sv, st);
float3 navy = float3(0.03, 0.03, 0.16);
float3 yel = float3(1.0, 0.86, 0.13);
float3 wht = float3(0.96, 0.96, 0.96);
float onair = 1.0 - step(0.02, st);
float cb = xpr_box(g, float4(4.0, 4.0, 167.0, 25.0));
float cbe = cb * (1.0 - xpr_box(g, float4(6.0, 6.0, 165.0, 23.0)));
col = lerp(col, navy, cb * 0.92);
col = lerp(col, yel, cbe);
col = lerp(col, wht, xpr_row(g, float2(9.0, 8.0), 2.0, 0.0, 78.0));
float tb = xpr_box(g, float4(4.0, 28.0, 43.0, 38.0));
col = lerp(col, lerp(float3(0.25, 0.02, 0.04), float3(0.85, 0.06, 0.08), onair), tb);
col = lerp(col, lerp(float3(0.5, 0.4, 0.4), wht, onair), xpr_row(g, float2(6.0, 30.0), 1.0, 1.0, 36.0));
float sb = xpr_box(g, float4(46.0, 28.0, 85.0, 38.0));
col = lerp(col, navy, sb * 0.92);
col = lerp(col, float3(0.25, 0.95, 0.35), xpr_row(g, float2(48.0, 30.0), 1.0, 6.0, 36.0) * onair);
float db = xpr_box(g, float4(172.0, 4.0, 317.0, 38.0));
float dbe = db * (1.0 - xpr_box(g, float4(174.0, 6.0, 315.0, 36.0)));
col = lerp(col, float3(0.10, 0.06, 0.03), db * 0.93);
col = lerp(col, float3(0.75, 0.50, 0.20), dbe);
float dx = g.x - 186.0;
col = lerp(col, float3(1.0, 0.80, 0.45), xpr_row(g, float2(174.0, 8.0), 1.0, 4.0, 144.0) * step(175.0, g.x) * step(g.x, 314.0));
float tk = step(0.0, dx) * step(dx, 120.0) * step(abs(frac(dx / 6.0 + 0.001) - 0.0), 0.01);
float tl = step(abs(frac(dx / 12.0 + 0.0005)), 0.004);
col = lerp(col, float3(1.0, 0.80, 0.45), tk * step(18.0, g.y) * step(g.y, 20.0 + 2.0 * tl));
col = lerp(col, float3(1.0, 0.80, 0.45), step(0.0, dx) * step(dx, 120.0) * step(abs(g.y - 17.0), 0.1));
float fq = 101.4 + 0.9 * (q8 - 1.0) + 0.35 * sin(q11 * 9.0) * saturate(q3 - 0.5) + 0.25 * q1 * sin(q11 * 31.0) + 2.5 * st * (nz - 0.5);
float nx = 186.0 + floor((fq - 88.0) * 6.0 + 0.5);
col = lerp(col, float3(1.0, 0.12, 0.10), step(abs(g.x - nx), 0.1) * step(7.0, g.y) * step(g.y, 24.0));
col = lerp(col, float3(1.0, 0.80, 0.45), xpr_row(g, float2(178.0, 28.0), 1.0, 5.0, 12.0));
float lv = saturate((q8 - 0.4) * 0.6) * onair;
float mi = floor((g.x - 194.0) / 6.0);
float mon = step(0.0, mi) * step(mi, 15.0) * step(frac((g.x - 194.0) / 6.0), 0.7) * step(27.0, g.y) * step(g.y, 33.0);
float3 mc = mi < 10.0 ? float3(0.2, 0.95, 0.3) : (mi < 13.0 ? yel : float3(1.0, 0.15, 0.1));
col = lerp(col, lerp(float3(0.15, 0.10, 0.06), mc, step(mi, lv * 16.0 - 0.5)), mon);
float kb = step(166.0, g.y) * step(g.y, 177.0);
col = lerp(col, navy, kb * 0.92);
col = lerp(col, yel, step(abs(g.y - 166.0), 0.1));
float tx = g.x + floor(q11 * 32.0 + q12 * 3000.0);
tx = tx - """ + str(PIRATE_TICKER_PX) + """.0 * floor(tx / """ + str(PIRATE_TICKER_PX) + """.0);
float trow = floor(tx / 1024.0);
float2 tt = xpr_tx(float2(tx - trow * 1024.0, 64.0 + trow * 8.0 + g.y - 169.0)) * step(169.0, g.y) * step(g.y, 176.0);
float ci = floor(tt.y * 255.0 / 60.0 + 0.5);
float3 tcol = ci < 0.5 ? float3(1.0, 0.25, 0.2) : (ci < 1.5 ? yel : (ci < 2.5 ? float3(0.35, 0.9, 1.0) : (ci < 3.5 ? float3(1.0, 0.45, 0.85) : float3(0.55, 1.0, 0.3))));
col = lerp(col, tcol, tt.x);
float nf = saturate((ts - 0.35) / 0.25) * (1.0 - saturate((ts - 3.4) / 0.3));
float nx0 = -330.0 + 330.0 * saturate((ts - 0.35) / 0.25) + 330.0 * saturate((ts - 3.4) / 0.3);
float2 ng = g - float2(nx0, 0.0);
float nbx = xpr_box(ng, float4(0.0, 72.0, 319.0, 107.0)) * step(0.001, nf);
float chk = step(0.5, frac((floor(ng.x / 2.0) + floor(ng.y / 2.0)) * 0.5));
float nbe = nbx * (step(ng.y, 75.0) + step(104.0, ng.y));
col = lerp(col, float3(0.62, 0.02, 0.06), nbx);
col = lerp(col, lerp(yel, float3(0.1, 0.02, 0.02), chk), saturate(nbe));
col = lerp(col, yel, xpr_row(ng, float2(43.0, 79.0), 3.0, 2.0, 78.0) * nbx);
float ns = xpr_box(g, float4(100.0, 78.0, 219.0, 101.0)) * step(0.02, st);
col = lerp(col, float3(0.0, 0.0, 0.05), ns);
col = lerp(col, wht, xpr_row(g, float2(106.0, 83.0), 2.0, 3.0, 54.0) * ns);
"""

POSTS["pirate"] = dict(
    label="pirate radio",
    about="an 8-bit pirate radio overlay: XMAS FM 101.4 call sign with ON AIR, a tuning dial whose needle wobbles on the bass, a ticker of made-up shout-outs; the drop loses the signal (static, NO SIGNAL) then a BREAKING BEAT newsflash slides across",
    origin="new (xmas): pirate radio, the news strap's 8-bit Christmas edition",
    needs=["xpr_sheet", "mx_since", "hash"],
    code=_indent(_PIRATE))

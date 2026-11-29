"""Mixer SOURCES from Harry Clarke (1889-1931), the Irish stained-glass artist and illustrator (29 Nov 2026: Benji loves
the stained-glass saints, St Patrick and the like, and asked for Harry Clarke).

    clarkewin   Clarke windows: one of his panels big in the middle, backlit and glowing in a dark bay, two more dim
                at the sides; the light breathes with the bass and lifts a little on the kick, a glint runs across the
                glass after each kick, the hats catch the brightest pieces, and on each drop a new window lights up
                piece by piece, its brightest glass first
    clarkefig   Clarke figures: a figure cut out of his book illustrations (Poe 1919-23, Andersen 1916), big, in ink
                black and jewel colours, in front of one of his windows glowing very dim and huge behind; a new figure every
                eight snares and on each drop
    clarkepan   a whole Clarke window (the Sacred Heart chapel's three lights, or the Clontarf window), the camera
                moving slowly up and down and across it with the bass travel, sunlight drifting behind the glass; the
                other window on each drop

The glass is Clarke's own: photographs of his windows (cropped, levelled, not cut into panes by us), so every lead line
is his. No mosaic or pane overlay (Benji had the "leaded" look removed). The pictures are public-domain or CC0
photographs and scans, listed in "ARTWORK SOURCES.txt"; photo_tools/clarke_sheet.swift crops them into the cells in
clarke_cells/ (the figures are cut out by couture_cut colour), and clarke_cells/make_sheets.py tiles them into one
sheet, textures/bc_clarke.png (2048 x 2048, colour), so each source costs one texture unit, as a front and as a back:
    top half      8 window panels of 512 px, 4 x 2 (0 St Patrick, 1 the Dingle saint, 2 St Brigid, 3 St Dymphna, 4-7
                  the Geneva Window: Brigid, the lovers, the knight, the sleepers)
    bottom left   2 whole windows of 512 x 1024, stretched (0 the Sacred Heart chapel's three lights, 1 the Clontarf
                  window); clk_window puts their shape back
    bottom right  4 cut-out figures of 512 px, 2 x 2 (Ligeia, the Tell-Tale Heart, a Poe plate, the Elf Hill dancers),
                  their colours lifted into 0.25..1 on black, so max(r, g, b) > 0.15 is the silhouette
No text: the crops leave out every inscription and caption in the glass and the plates.
THE PART CONTRACT at the top of mixer.py holds: each sets s from c, reads only the shared q-variables, sits on near
black; the kick, snare and hats move small things (a glint, a nudge, sparks), the bass breathes the light slowly, only
the capped flash and the drop change a large area. No loops, a handful of texture reads: all three run as a BACK too.
"""
from mixer import _indent

NFIG = 4

NEEDS = {
    # clk_pane(p, k): window panel k (0-7), p centred (-0.5..0.5 is the panel, y down), black outside;
    # clk_window(p, k): whole window k (0-1), p in window heights, centred; clk_fig(p, k): cut-out figure k (0-3)
    "clk_sheet": """sampler sampler_fw_bc_clarke;
float3 clk_pane(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(k / 4.0 + 0.001);
    float col = k - row * 4.0;
    return tex2D(sampler_fw_bc_clarke, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).xyz * inb;
}
float clk_aspect(float k)
{
    return lerp(0.614, 0.526, k);
}
float3 clk_window(float2 p, float k)
{
    float2 q = float2(p.x / clk_aspect(k), p.y) + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    return tex2D(sampler_fw_bc_clarke, float2((k + q.x) * 0.25, 0.5 + q.y * 0.5)).xyz * inb;
}
float3 clk_fig(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_clarke, float2((2.0 + col + q.x) * 0.25, (2.0 + row + q.y) * 0.25)).xyz * inb;
}
""",
    # the light through the glass: the bass breathes it slowly, the kick lifts it a little, the capped flash a little
    # more; old glass is never quite even, so a slow grain moves over it
    "clk_light": """float clk_light(float2 p)
{
    float g = tex2D(sampler_noise_lq, p * 1.7 + float2(q11 * 0.011, q11 * 0.007)).x;
    return (0.64 + 0.08 * clamp(q3 - 1.0, -0.6, 1.0) + 0.04 * q1 + 0.07 * q9) * (0.90 + 0.16 * g);
}
""",
}
NEED_DEPS = {}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= clarkewin
# One panel big in the middle (0.52 high), two more at the sides behind dark stone mullions, at a third of the light.
# A new panel on each drop: it lights up piece by piece, the brightest glass first, over the drop's first second.
# After each kick a narrow glint runs across the glass; the hats spark on the brightest pieces; light spills a little
# onto the stone round the window.
src("clarkewin", "Clarke windows", "a Harry Clarke window panel backlit in a dark bay, the light breathing, a new window lighting up on each drop",
    "new (Harry Clarke): photographs of his windows (St Patrick, St Brigid, St Dymphna, Dingle, the Geneva Window)",
    ["clk_sheet", "clk_light", "hash", "mx_since"],
    """float wk = floor(q12 * 8.0) + 3.0 * q24;
wk = wk - 8.0 * floor(wk / 8.0);
float wo = wk + 5.0 - 8.0 * step(2.5, wk);
float wfade = step(0.5, q24) * saturate(q23 * 1.5 - 0.15);
float wsz = 0.52 * (1.0 + 0.008 * q1);
float2 wp = c / wsz;
float3 wa = clk_pane(wp, wk);
float3 wb = clk_pane(wp, wo);
float wla = dot(wa, float3(0.3, 0.55, 0.15));
float3 wg = lerp(wa, wb, step(wla + 0.05, wfade * 1.1));
float wl = clk_light(c);
float wsk = mx_since_kick();
float wgl = smoothstep(0.035, 0.0, abs(wp.x + wp.y * 0.45 - (wsk * 2.4 - 0.7))) * step(wsk, 0.6) * 0.35;
float wlum = dot(wg, float3(0.3, 0.55, 0.15));
float wsp = q21 * step(0.82, wlum) * step(0.85, bc_hash(floor(wp * 60.0) + float2(q28, 3.0))) * 0.4;
float3 wcol = wg * (wl + wgl) + wg * wsp;
float wside = sign(c.x + 0.0001);
float2 sp = (c - float2(wside * 0.555, 0.0)) / (wsz * 0.94);
float sk = wk + 1.5 + 0.5 * wside;
sk = sk - 8.0 * floor(sk / 8.0);
float3 sg = clk_pane(sp, sk) * (0.30 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0));
float2 ed = abs(wp) - float2(0.5, 0.5);
float wout = length(max(ed, float2(0.0, 0.0)));
float3 spill = clk_pane(clamp(wp, float2(-0.49, -0.49), float2(0.49, 0.49)), wk) * 0.16 * wl * exp(-wout * 14.0) * step(0.0, max(ed.x, ed.y));
float3 stone = float3(0.018, 0.016, 0.024) * (0.8 + 0.4 * tex2D(sampler_noise_lq, c * 3.0).x);
float3 o = stone + spill;
o = max(o, sg * step(abs(c.x), 0.60) * step(0.0, max(ed.x, ed.y)));
s = lerp(o, wcol, step(max(ed.x, ed.y), 0.0));
""")

# ================================================================= clarkefig
# A cut-out figure from his illustrations, 0.54 high: his black ink kept black, his colours pushed towards the
# visit's jewel (sapphire, ruby, emerald, amethyst, gold; the next on each drop). Behind it one of the window panels,
# twice the screen's height, very dim and drifting, and a dark shadow of the figure on it. The kick nudges the figure
# a little bigger, the hats spark on its brightest colours, the capped flash lifts a jewel glow behind it. A new
# figure every eight snares and on each drop, its brightest colours first.
src("clarkefig", "Clarke figures", "a figure cut from Harry Clarke's illustrations, big, ink black and jewel colours, a window glowing dim behind",
    "new (Harry Clarke): his illustrations for Poe (1923) and Andersen (1916)",
    ["clk_sheet", "hash"],
    """float fk = floor(q12 * %(n)d.0) + floor(q20 / 8.0) + q24;
fk = fk - %(n)d.0 * floor(fk / %(n)d.0);
float fo = fk - 1.0 + %(n)d.0 * step(fk, 0.5);
float ffade = step(0.5, q20 + q24) * saturate(max(q23, q19 * step(frac(q20 / 8.0), 0.06)) * 1.5 - 0.15);
float fj = floor(q12 * 5.0) + q24;
fj = fj - 5.0 * floor(fj / 5.0);
float3 jew = float3(0.20, 0.35, 1.0);
jew = lerp(jew, float3(1.0, 0.12, 0.22), step(0.5, fj));
jew = lerp(jew, float3(0.10, 0.85, 0.45), step(1.5, fj));
jew = lerp(jew, float3(0.70, 0.25, 1.0), step(2.5, fj));
jew = lerp(jew, float3(1.0, 0.72, 0.20), step(3.5, fj));
float fsz = 0.56 * (1.0 + 0.012 * q1);
float2 fp = (c - float2(0.012 * sin(q11 * 0.23), 0.006 * sin(q11 * 0.31))) / fsz;
float3 fa = clk_fig(fp, fk);
float3 fb = clk_fig(fp, fo);
float fla = max(fa.x, max(fa.y, fa.z));
float3 fv = lerp(fa, fb, step(fla + 0.05, ffade * 1.1));
float fin = smoothstep(0.10, 0.20, max(fv.x, max(fv.y, fv.z)));
float3 ft = saturate((fv - float3(0.25, 0.25, 0.25)) / 0.75);
float flum = dot(ft, float3(0.3, 0.55, 0.15));
float3 fcol = lerp(ft, jew * (flum * 1.3), 0.45) * smoothstep(0.06, 0.30, flum) / (1.0 + 0.7 * flum * flum);
fcol += jew * step(0.80, flum) * q21 * step(0.8, bc_hash(floor(fp * 70.0) + float2(q28, 7.0))) * 0.5;
float2 fsh = (c - float2(0.014, 0.010)) / fsz * 0.985;
float fsd = smoothstep(0.10, 0.20, dot(clk_fig(fsh, fk), float3(0.34, 0.33, 0.33)));
float bk = floor(q12 * 8.0) + 5.0 * q24 + 2.0;
bk = bk - 8.0 * floor(bk / 8.0);
float2 fbp = (c - float2(0.05 * sin(q11 * 0.05), 0.04 * cos(q11 * 0.04))) / 1.1;
float3 fbk = clk_pane(fbp, bk) * (0.13 + 0.02 * clamp(q3 - 1.0, -0.6, 1.0));
fbk *= 1.0 - 0.75 * fsd;
fbk += jew * 0.10 * q9 * exp(-dot(c, c) * 8.0);
fbk += float3(0.010, 0.008, 0.016);
s = lerp(fbk, fcol * 0.95, fin);
""" % {"n": NFIG})

# ================================================================= clarkepan
# A whole window, about two and a half screens high, the camera drifting up and down it and across it with the bass
# travel (about three minutes for the round trip), breathing a little closer with the bass. Sunlight drifts slowly
# behind the glass, so one part of the window glows a little more (slow: never a flash). The brightest glass is held
# down and the capped flash left out of the light: a whole window is a big bright area, and its pop alone would be a
# flash. Hats spark on the brightest pieces; the kick lifts the light a little; on each drop the other window, lighting
# up piece by piece, its brightest glass first.
src("clarkepan", "Clarke window pan", "a slow pan up and across a whole Harry Clarke window, sunlight drifting behind the glass",
    "new (Harry Clarke): photographs of the Sacred Heart chapel window and the Clontarf window",
    ["clk_sheet", "clk_light", "hash"],
    """float pk = floor(q12 * 2.0) + q24;
pk = pk - 2.0 * floor(pk / 2.0);
float pfade = step(0.5, q24) * saturate(q23 * 1.25 - 0.05);
float ph = 1.5 * (1.0 + 0.03 * clamp(q3 - 1.0, -0.6, 1.0));
float pw = clk_aspect(pk) * ph;
float2 pc = float2(max(pw - 0.92, 0.0) * 0.5 * sin(q4 * 0.023 + q12 * 6.0), (ph - 0.50) * 0.5 * sin(q4 * 0.035 + q12 * 9.0));
float2 pp = (c + pc) / ph;
float3 pa = clk_window(pp, pk) * (1.0 + 0.3 * pk);
float3 pb = clk_window(pp, 1.0 - pk) * (1.3 - 0.3 * pk);
float pla = dot(pa, float3(0.3, 0.55, 0.15));
float3 pg = lerp(pa, pb, step(pla + 0.05, pfade * 1.1));
float2 sun = float2(0.35 * sin(q11 * 0.021 + 1.0), 0.40 * sin(q11 * 0.017));
float psun = 0.80 + 0.16 * exp(-dot(pp - sun, pp - sun) * 5.0);
float plum = dot(pg, float3(0.3, 0.55, 0.15));
float psp = q21 * step(0.82, plum) * step(0.85, bc_hash(floor(pp * 160.0) + float2(q28, 5.0))) * 0.4;
s = pg / (1.0 + 0.9 * plum) * ((clk_light(pp) - 0.06 * q9) * psun + psp) + float3(0.012, 0.010, 0.018);
""")

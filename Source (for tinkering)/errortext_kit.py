"""The Errortext teletext toolkit (bc_ttx2.png, the pages of the service), on its own so that something other than
the Errortext builder can use it without importing build_presets9e.py: importing a Vol. 7-style builder clears
build_presets6.PRESETS (each one builds only its own presets), which emptied it under the mixer's pictures.
Used by build_presets9e.py (the pack's Errortext presets) and mixer_parts/pictures.py (the mixer's Errortext
sources, which take out the FLASH blink: see mixer_parts/pictures.py)."""
from build_presets import H_HASH

# ---------------------------------------------------------------- the teletext toolkit
# bc_tx: one pixel of page pg of bc_ttx2 at page pixel px (240 x 250 to a page); flashing text blinks on the capped flash.
# bc_gl: one character of the font row (0-9 digits, 10 : 11 / 12 . 13 - 14 % 15 + 16 space, 40-65 A-Z, 66 ' 67 ! 68 ? 69 &)
# bc_num: a digit of value v printed right-aligned in character columns c0..c1, at column cc (z = 1 keeps leading zeros)
# bc_hd: the header's live fields: page number (columns 1-3; green and counting while the set searches) and the clock
# bc_tc: the seven teletext colours (0 red, 1 green, 2 yellow, 3 blue, 4 magenta, 5 cyan, 6 white, repeating)
# bc_bk / bc_bkc: the mosaic block under a page pixel (80 x 75 blocks, 2 x 3 to a character) and its centre
# bc_scr: the screen to page pixels: wide = 0 is a 4:3 set, 1 fills the width; bulge curves it like the glass
H_T2 = H_HASH + """sampler sampler_pc_bc_ttx2;
float3 bc_tx(float pg, float2 px)
{
    float inb = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    float2 q = clamp(px, float2(0.5, 0.5), float2(239.5, 249.5));
    float row = floor(pg / 4.0 + 0.001);
    float3 t = tex2D(sampler_pc_bc_ttx2, float2(((pg - row * 4.0) * 240.0 + q.x) / 960.0, (row * 250.0 + q.y) / 1750.0)).xyz;
    float mx = max(t.x, max(t.y, t.z));
    float fl = step(mx, 0.9) * step(0.5, frac(q10 * 0.5));
    return t / max(mx, 0.01) * step(0.5, mx) * (1.0 - fl) * inb;
}
float bc_gl(float ch, float2 f)
{
    float r = floor(ch / 40.0 + 0.001);
    float2 px = float2((ch - r * 40.0 + clamp(f.x, 0.02, 0.98)) * 6.0, (r + clamp(f.y, 0.02, 0.98)) * 10.0);
    float inb = step(0.0, f.x) * step(f.x, 1.0) * step(0.0, f.y) * step(f.y, 1.0);
    return step(0.5, tex2D(sampler_pc_bc_ttx2, float2((720.0 + px.x) / 960.0, (1250.0 + px.y) / 1750.0)).x) * inb;
}
float bc_num(float v, float cc, float c0, float c1, float z, float2 f)
{
    float e = max(c1 - cc, 0.0);
    float d = floor(max(v, 0.0) / pow(10.0, e) + 0.001);
    float show = step(c0 - 0.5, cc) * step(cc, c1 + 0.5) * max(z, max(step(0.5, d), step(e, 0.5)));
    return bc_gl(d - 10.0 * floor(d / 10.0), f) * show;
}
float3 bc_hd(float3 col, float2 px, float pn, float nd, float roll)
{
    float inh = step(0.0, px.y) * step(px.y, 10.0) * step(0.0, px.x) * step(px.x, 240.0);
    float cc = floor(px.x / 6.0);
    float2 f = float2(frac(px.x / 6.0), px.y / 10.0);
    float ts = 85620.0 + q11;
    float hh = floor(ts / 3600.0);
    float mm = floor(ts / 60.0);
    float rn = floor(q11 * 23.0);
    float pv = lerp(pn, 100.0 + rn - 800.0 * floor(rn / 800.0), roll);
    float pd = bc_num(pv, cc, 1.0, 3.0, 1.0, f) * step(cc, nd + 0.5);
    float ck = bc_num(hh - 24.0 * floor(hh / 24.0), cc, 32.0, 33.0, 1.0, f) + bc_num(mm - 60.0 * floor(mm / 60.0), cc, 35.0, 36.0, 1.0, f) + bc_num(floor(ts) - 60.0 * mm, cc, 38.0, 39.0, 1.0, f);
    return saturate(col + (lerp(float3(1.0, 1.0, 1.0), float3(0.0, 1.0, 0.0), roll) * pd + float3(1.0, 1.0, 0.0) * ck) * inh);
}
float3 bc_tc(float i)
{
    i = 1.0 + i - 7.0 * floor(i / 7.0);
    return float3(i - 2.0 * floor(i / 2.0), floor(i / 2.0) - 2.0 * floor(i / 4.0), floor(i / 4.0));
}
float2 bc_bk(float2 px)
{
    float cx = floor(px.x / 6.0);
    float ry = px.y - 10.0 * floor(px.y / 10.0);
    return float2(cx * 2.0 + step(3.0, px.x - cx * 6.0), floor(px.y / 10.0) * 3.0 + step(3.0, ry) + step(7.0, ry));
}
float2 bc_bkc(float2 b)
{
    float r = floor(b.y / 3.0 + 0.001);
    return float2(b.x * 3.0 + 1.5, r * 10.0 + 1.5 + (b.y - r * 3.0) * 3.5);
}
float2 bc_scr(float2 c, float wide, float bulge)
{
    float2 p = c / float2(lerp(0.75, 0.97, wide), 0.54);
    p *= 1.0 + bulge * dot(p, p);
    return (p + float2(0.5, 0.5)) * float2(240.0, 250.0);
}
float bc_lit(float3 t)
{
    return step(0.5, max(t.x, max(t.y, t.z)));
}
"""

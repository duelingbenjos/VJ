"""Bog Couture Vol. 2: collision presets 12-21.  Same per-frame beat engine as Vol. 1 (see build_presets.py)."""
from build_presets import (H_ROT, H_HASH, H_HSV, H_CELTIC, H_FASHION, H_KNOT, H_SLOGANS, COMP_POST, atlas_fn, write_preset,
                           fx_frame, fx_echo, kpost, grade)

H_WORDS2 = atlas_fn("words2", 2, 8)


def atlas3_fn(name, cols, rows):
    return """sampler sampler_fw_bc_%(n)s;
float3 bc_%(n)s(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / %(c)s.0 + 0.001);
    float col = idx - row * %(c)s.0;
    return tex2D(sampler_fw_bc_%(n)s, float2((col + q.x) / %(c)s.0, (row + q.y) / %(r)s.0)).xyz * inb;
}
""" % {"n": name, "c": cols, "r": rows}


H_BEASTS = atlas3_fn("beasts", 4, 2)
H_RURAL = atlas3_fn("rural", 4, 2)
H_PAINT = """float3 bc_paint(float3 base, float3 m, float3 cb, float3 ca, float3 cd)
{
    float3 o = lerp(base, cb, m.x);
    o = lerp(o, ca, m.y);
    o = lerp(o, cd, m.z);
    return o;
}
"""

PRESETS = []


def preset(name, finish="full", fx=None):
    def deco(fn):
        PRESETS.append((name, fn, finish, fx))
        return fn
    return deco


RUNWAY_FLOOR = """    float fy = c.y - hz;
    float isfloor = step(0.0, fy);
    float depth = 0.06 / max(fy, 0.002);
    float fx = c.x * depth;
    float run = step(abs(fx), 0.16);
    float k = tex2D(sampler_fw_bc_knot, float2(fx * 2.0, depth - time * 0.6)).x;
    float3 runc = lerp(RUNA, RUNB, 0.5 + 0.5 * sin(depth * 2.0 - time * 3.0)) * (0.32 + 0.50 * k);
    float grid = saturate(step(frac(fx * 3.0), 0.10) + step(frac(depth * 1.5 - time * 0.9), 0.12));
    float3 fcol = lerp(float3(0.05, 0.01, 0.09) + GRIDC * grid, runc, run);
    float lamp = step(abs(abs(fx) - 0.175), 0.008) * step(0.6, frac(depth * 3.0 - time * 2.0));
    fcol += float3(1.0, 0.8, 0.95) * lamp * (0.4 + 1.2 * q1);
    fcol *= saturate(fy * 9.0 + 0.15);
    col = lerp(col, fcol, isfloor);
"""

SPARKLES = """    float2 sg = c * float2(14.0, 14.0);
    float2 scell = floor(sg);
    float2 sfp = frac(sg) - float2(0.5, 0.5);
    float stf = floor(time * 9.0);
    float sfl = step(0.975 - 0.03 * saturate(q6 - 0.9), bc_hash(scell + float2(stf, stf * 1.7)));
    float spark = smoothstep(0.22, 0.0, length(sfp)) + smoothstep(0.05, 0.0, abs(sfp.x)) * smoothstep(0.5, 0.0, abs(sfp.y)) + smoothstep(0.05, 0.0, abs(sfp.y)) * smoothstep(0.5, 0.0, abs(sfp.x));
    col += float3(1.0, 1.0, 1.0) * sfl * SPARKMASK * spark * 1.6;
"""


# ================================================================= 12 Morrígan Fashion Week
@preset("12 Morrigan Fashion Week")
def p12():
    # fixes: the slogan used to sit on top of the white moon (white on white), so the moon is now lower
    # and smaller and the slogan clears it. Lift: violet-to-magenta sky bright enough for the crow flock
    # to read as silhouettes, neon grid beside the runway, runway swaps violet/pink <-> cyan/pink.
    warp = H_CELTIC + H_BEASTS + H_KNOT + H_HASH + H_PAINT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hz = -0.03;
    float3 sky = lerp(float3(0.62, 0.10, 0.55), float3(0.07, 0.02, 0.22), saturate((hz - c.y) * 3.8));
    sky += float3(0.30, 0.12, 0.35) * smoothstep(0.14, 0.0, abs(c.x)) * step(c.y, hz);
    float md = length(c - float2(0.0, -0.115));
    float moonm = smoothstep(0.062, 0.057, md);
    sky += float3(0.55, 0.35, 0.75) * smoothstep(0.02, 0.0, abs(md - 0.075 - 0.02 * q9)) * (0.3 + 0.7 * q9);
    sky = lerp(sky, float3(0.95, 0.9, 1.0) * (0.8 + 0.3 * q9), moonm);
    float2 fp = c + float2(time * 0.06, 0.0);
    float2 fcell = floor(fp / 0.09);
    float2 flp = fp / 0.09 - fcell - float2(0.5, 0.5);
    float fh = bc_hash(fcell);
    float2 bob = float2(0.0, 0.12 * sin(time * 3.0 + fh * 6.28));
    float3 fb = bc_beasts((flp - bob) / 0.75 * float2(-1.0, 1.0), 0.0);
    float flock = fb.x * step(0.6, fh) * step(c.y, hz - 0.04) * step(abs(flp.x), 0.49) * step(abs(flp.y), 0.49);
    sky = lerp(sky, float3(0.0, 0.0, 0.0), flock);
    float3 col = sky;
    float3 runb = lerp(float3(1.0, 0.35, 0.75), float3(0.25, 0.90, 1.0), step(0.5, frac(q10 * 0.25)));
""" + RUNWAY_FLOOR.replace("RUNA", "float3(0.55, 0.15, 0.75)").replace("RUNB", "runb").replace("GRIDC", "float3(0.50, 0.12, 0.85)") + """    float2 spL = (c - float2(-0.36, -0.06)) / float2(0.34, 0.26);
    float2 spR = (c - float2(0.36, -0.06)) / float2(-0.34, 0.26);
    float stn = bc_celtic(spL, 7.0) * step(-0.22, spL.y) + bc_celtic(spR, 7.0) * step(-0.22, spR.y);
    col = lerp(col, float3(0.01, 0.0, 0.02), saturate(stn));
    float m = frac(time * 0.11);
    float ssz = 0.12 + 0.55 * m * m;
    float2 mp = float2(0.0, hz + 0.02 + 0.20 * m * m - ssz * 0.40 - q1 * 0.12 * ssz);
    float dir = lerp(1.0, -1.0, step(0.5, frac(q2 * 0.5)));
    float3 rv = bc_beasts((c - mp) / ssz * float2(dir, 1.0), 0.0);
    float fade = smoothstep(0.0, 0.08, m) * smoothstep(1.0, 0.9, m);
    col = lerp(col, bc_paint(col, rv, float3(0.10, 0.07, 0.18), float3(1.0, 0.25, 0.7), float3(0.75, 0.65, 1.0)), fade);
    ret = col;
}
"""
    comp = H_WORDS2 + H_HASH + """shader_body
{
""" + kpost(0.6, punch=0.04) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + SPARKLES.replace("SPARKMASK", "step(0.17, abs(c.x)) * step(c.y, 0.05) * step(-0.2, c.y)") + """    float ph = q2 - 8.0 * floor(q2 / 8.0);
    float w = bc_words2((c - float2(0.0, -0.232)) / float2(0.80, 0.20), 2.0);
    col = lerp(col, float3(1.0, 0.92, 1.0), w * step(3.5, ph));
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 13 Silage Bale Monogram
@preset("13 Silage Bale Monogram", fx=dict())
def p13():
    # was one brown colourway, nearly static. Now four colourways that change with the phrase (q17):
    # brown/gold, black/hot pink, emerald/gold, purple/cyan; the monogram breathes with the kick spin
    # (q18) and alternate motifs pop on the kick; mint quilting on the bale bag; brighter slogan.
    warp = H_RURAL + H_CELTIC + H_KNOT + H_ROT + H_HASH + H_PAINT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float cw = q17 - 4.0 * floor(q17 / 4.0);
    float w1 = step(0.5, cw) * step(cw, 1.5);
    float w2 = step(1.5, cw) * step(cw, 2.5);
    float w3 = step(2.5, cw);
    float3 cnv = float3(0.30, 0.16, 0.07) * (1.0 - w1 - w2 - w3) + float3(0.04, 0.03, 0.05) * w1 + float3(0.02, 0.24, 0.15) * w2 + float3(0.27, 0.05, 0.40) * w3;
    float3 ink = float3(0.95, 0.76, 0.36) * (1.0 - w1 - w3) + float3(1.0, 0.22, 0.62) * w1 + float3(0.25, 0.95, 1.0) * w3;
    float2 g = bc_rot(c, 0.7854) * (5.0 + 0.5 * sin(q18 * 0.5)) + float2(q10 * 0.5, time * 0.16);
    float2 id = floor(g);
    float2 lp = g - id - float2(0.5, 0.5);
    float alt = frac((id.x + id.y) * 0.5);
    float pop = 1.0 + 0.16 * q1 * step(0.5, frac(id.x * 0.5 + floor(q2 * 0.5) * 0.5));
    float2 sp = bc_rot(lp, -0.7854) / (0.9 * pop);
    float3 bag = bc_rural(sp, 2.0);
    float tri = bc_celtic(sp / 0.8, 1.0);
    float edge = step(abs(lp.x), 0.48) * step(abs(lp.y), 0.48);
    float grain = tex2D(sampler_fw_bc_knot, c * 14.0).x;
    float3 canvas = cnv * (0.92 + 0.22 * grain);
    float isbag = step(alt, 0.25) * edge;
    float3 col = bc_paint(canvas, bag * isbag, lerp(cnv, ink, 0.30), ink, ink);
    col = lerp(col, ink, tri * (1.0 - isbag) * edge * 0.9);
    float sw = 0.22 * sin(time * 1.7) + 0.08 * q1;
    float2 pv = float2(0.0, -0.175);
    float2 hp = bc_rot(c - pv, sw) + pv;
    float sz = 0.46 * (1.0 + 0.10 * q1);
    float shadow = bc_rural((hp - float2(0.025, 0.025)) / sz, 2.0).x;
    col *= 1.0 - 0.5 * shadow;
    float3 hb = bc_rural(hp / sz, 2.0);
    col = bc_paint(col, hb, float3(0.04, 0.05, 0.05), float3(1.0, 0.84, 0.40), float3(0.30, 0.95, 0.62));
    float2 sg = floor(c * 60.0);
    float tw = step(0.993 - 0.012 * saturate(q6 - 1.0), bc_hash(sg + float2(floor(time * 12.0), 0.0)));
    col += float3(1.0, 0.95, 0.8) * tw * 0.9;
    ret = col;
}
"""
    # the bar at the bottom: one of the approved slogans (SLOGANS.txt), a new one every eight kicks
    comp = H_SLOGANS + """shader_body
{
""" + kpost(0.35, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float bar = step(0.205, c.y);
    col = lerp(col, float3(0.0, 0.0, 0.0), bar * 0.9);
    float si = floor(q2 / 8.0) + floor(q12 * 97.0);
    si = si - NSLOG * floor(si / NSLOG);
    float w = bc_slogans((c - float2(0.0, 0.243)) / float2(0.62, 0.155), si);
    col = lerp(col, float3(1.0, 0.93, 0.66), saturate(w * 1.6));
    col *= 1.0 - 0.4 * dot(c, c);
""" + grade(1.2, 1.05) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 14 Ladies' Day at Newgrange
@preset("14 Ladies Day at Newgrange", fx=dict())
def p14():
    # tune-up (composition kept): two-tone sunburst turning behind the sun and lurching with the kick
    # (q18), hotter sky, hats and flutes pop on the kick, quartz wall glints on the strobe, kick punch.
    warp = H_RURAL + H_CELTIC + H_ROT + H_HASH + H_PAINT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hz = 0.10;
    float2 sunP = float2(-0.30, hz - 0.01 - 0.07 * frac(time * 0.02));
    float3 sky = lerp(float3(1.0, 0.50, 0.18), float3(0.30, 0.07, 0.48), saturate((hz - c.y) * 2.6));
    float2 sv = c - sunP;
    float sd = length(sv);
    float rays = step(0.5, frac(atan2(sv.y, sv.x) * 1.9098593 + q18 * 0.12));
    sky = lerp(sky, sky * 1.35 + float3(0.10, 0.02, 0.0), rays * 0.55);
    sky += float3(1.0, 0.75, 0.35) * (smoothstep(0.06, 0.05, sd) + 0.35 * exp(-sd * 9.0));
    sky += float3(1.0, 0.85, 0.5) * smoothstep(0.012, 0.0, abs(sd - 0.075 - 0.25 * (1.0 - q9))) * q9 * 0.7;
    float3 col = sky;
    float2 hg = c * 4.0 + float2(0.0, time * 0.35 + q4 * 0.06);
    float2 hid = floor(hg);
    float2 hl = hg - hid - float2(0.5, 0.5);
    float hh = bc_hash(hid + float2(3.0, 1.0));
    float pick = 4.0 + floor(hh * 2.999);
    float2 hs = bc_rot(hl + float2(0.06 * sin(time + hh * 6.0), 0.0), 0.4 * sin(time * 0.8 + hh * 9.0)) / (0.80 * (1.0 + 0.14 * q1));
    float3 hm = bc_rural(hs, pick) * step(0.5, bc_hash(hid + float2(7.0, 2.0))) * step(abs(hl.x), 0.48) * step(abs(hl.y), 0.48) * step(c.y, hz);
    float3 pastel = lerp(float3(1.0, 0.45, 0.75), float3(0.45, 0.85, 1.0), hh);
    col = bc_paint(col, hm, pastel, float3(1.0, 0.85, 0.4), float3(0.95, 0.95, 1.0));
    float2 mq = (c - float2(0.08, hz)) / float2(0.36, 0.13);
    float mound = step(dot(mq, mq), 1.0) * step(c.y, hz);
    col = lerp(col, float3(0.05, 0.16, 0.06), mound);
    float fac = mound * step(hz - 0.035, c.y) * step(abs(c.x - 0.08), 0.17);
    float speck = step(0.55, frac(sin(dot(floor(c * 140.0), float2(12.9, 78.2))) * 43758.5));
    col = lerp(col, (float3(0.70, 0.72, 0.68) - float3(0.25, 0.25, 0.25) * speck) * (1.0 + 0.4 * q9), fac);
    float door = step(abs(c.x - 0.08), 0.016) * step(hz - 0.04, c.y) * step(c.y, hz);
    col = lerp(col, float3(0.0, 0.0, 0.0), door);
    col = lerp(col, float3(0.03, 0.12, 0.05), step(hz, c.y));
    float2 pa = c - sunP;
    float2 ba = float2(0.08, hz - 0.025) - sunP;
    float hpr = saturate(dot(pa, ba) / dot(ba, ba));
    float bd = length(pa - ba * hpr);
    float beam = smoothstep(0.010 + 0.02 * hpr, 0.0, bd) * (0.35 + 0.8 * q9);
    col += float3(1.0, 0.85, 0.45) * beam;
    float kb = bc_celtic((c - float2(0.08, hz + 0.05)) / (0.075 + 0.012 * q1), 0.0);
    col = lerp(col, float3(1.0, 0.85, 0.5) * (0.6 + 0.5 * q1), kb);
    ret = col;
}
"""
    comp = H_WORDS2 + """shader_body
{
""" + kpost(0.55, punch=0.04) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ph = q2 - 8.0 * floor(q2 / 8.0);
    float w = bc_words2((c - float2(0.0, 0.215)) / float2(0.85, 0.2), 4.0);
    col = lerp(col, float3(1.0, 0.95, 0.85), w * step(3.5, ph));
    col *= 1.0 - 0.4 * dot(c, c);
""" + grade(1.2, 1.0) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 15 Hiace Haute Couture
@preset("15 Hiace Haute Couture")
def p15():
    # was a static van on a tiny, dim wordmark wallpaper. Now the wordmark runs as marquee rows in
    # alternating directions and inks (pink / cyan) with a lit row stepping on the strobe, the road
    # markings run under the van, the van hops harder on the kick, the underglow changes colour.
    warp = H_RURAL + H_WORDS2 + H_PAINT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 bg = c * 1.3;
    float rowi = floor(bg.y / 0.12);
    float odd = step(0.5, frac(rowi * 0.5));
    float dirn = lerp(1.0, -1.0, odd);
    float2 cell = float2((bg.x + dirn * time * 0.09 + rowi * 0.37) / 0.5, bg.y / 0.12);
    float2 cl = cell - floor(cell) - float2(0.5, 0.5);
    float wm = bc_words2(cl * float2(1.15, 1.25), 5.0);
    float lrow = step(0.75, frac((rowi + q10) * 0.25));
    float3 ink = lerp(float3(1.0, 0.22, 0.66), float3(0.20, 0.90, 1.0), odd);
    float3 col = float3(0.05, 0.03, 0.09) + ink * wm * (0.42 + 0.58 * lrow);
    float sweep = sin(time * 0.9);
    float2 sl = c - float2(sweep * 0.3, -0.35);
    float cone = smoothstep(0.10 + 0.25 * saturate(c.y + 0.35), 0.0, abs(sl.x - sl.y * sweep * 0.3)) * step(-0.35, c.y);
    col += float3(0.35, 0.25, 0.4) * cone;
    float fl = step(0.12, c.y);
    col = lerp(col, float3(0.08, 0.06, 0.12) + float3(0.15, 0.05, 0.10) * smoothstep(0.30, 0.12, c.y), fl);
    float dash = step(abs(c.y - 0.238), 0.007) * step(0.5, frac(c.x * 3.0 + time * 1.6));
    col = lerp(col, float3(0.95, 0.90, 0.70), dash);
    float sz = 0.62;
    float2 vc = float2(0.0, 0.02 - 0.045 * q1 + 0.003 * sin(time * 23.0));
    float3 v = bc_rural((c - vc) / sz, 0.0);
    float gk = q10 - 3.0 * floor(q10 / 3.0);
    float3 glowc = float3(1.0, 0.2, 0.7) * step(gk, 0.5) + float3(0.2, 0.95, 1.0) * step(0.5, gk) * step(gk, 1.5) + float3(0.6, 1.0, 0.2) * step(1.5, gk);
    col += glowc * smoothstep(0.05, 0.0, abs(c.y - 0.18)) * smoothstep(0.32, 0.1, abs(c.x)) * (0.5 + 0.35 * q3) * fl;
    col = bc_paint(col, v, float3(0.95, 0.92, 0.96), glowc * (1.0 + 0.8 * q9), float3(0.10, 0.10, 0.14));
    float hx = c.x - 0.263;
    float beamw = 0.015 + hx * 0.35;
    float hb = step(0.0, hx) * smoothstep(beamw, beamw * 0.3, abs(c.y - 0.067 + 0.045 * q1 - hx * 0.08)) * (0.25 + 0.9 * q9) * smoothstep(0.6, 0.0, hx);
    col += float3(1.0, 0.95, 0.8) * hb;
    ret = col;
}
"""
    comp = H_HASH + """shader_body
{
""" + kpost(0.5, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + SPARKLES.replace("SPARKMASK", "step(0.30, abs(c.x)) * step(c.y, 0.10)") + """    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 16 Puca Morph
# Redone in the 26 Nov 2026 review ("the sprites in here are just drawing the obvious thing ... tracing from real
# images or using real images. The Maison Puca theme needs to be just removed"). The eight forms are now the puca's
# own shapes, each cut out of a photograph (bc_puca: 0 hare, 1 stag, 2 raven, 3 swan, 4 owl, 5 ram, 6 black horse,
# 7 wild goat; see ARTWORK SOURCES.txt), printed in three tones of the form's ink from the photograph's own light
# and shade. The heel, the handbag and the MAISON PUCA caption are gone.
H_PUCA = atlas_fn("puca", 4, 2)
FORM = """float3 bc_form(float2 p, float k)
{
    float v = bc_puca(p, k);
    float t = saturate((v - 0.25) / 0.75);
    float s = step(0.15, v);
    return float3(s, s * step(0.64, t), s * step(t, 0.30));
}
"""
MORPH = """    float k1 = q10 - 8.0 * floor(q10 / 8.0);
    float k0 = k1 - 1.0 + 8.0 * step(k1, 0.5);
    float sz = 0.46 * (1.0 + 0.06 * q1);
    float2 sp = (c - float2(0.0, -0.022)) / sz;
    float3 A = bc_form(sp, k1);
    float3 Bm = bc_form(sp, k0);
    float nz = tex2D(sampler_noise_mq, sp * 1.5 + float2(0.3, 0.7)).x;
    float f = saturate(1.0 - q9 * 1.15);
    float3 mm = lerp(Bm, A, step(nz, f));
    float3 fc = bc_hsv(q10 * 0.19 + 0.38, 0.80, 0.95);
"""


@preset("16 Puca Morph", fx=dict(modes=2, zoom=0.020, kick=0.03, spin=0.006, decay=0.955, flip=False))
def p16():
    # was all one green, with the knot ring cut off top and bottom and the slogan running over it.
    # Now every form gets its own ink (hue steps with the strobe that triggers the morph), so the smoke
    # trail behind it is multi-coloured; the ring and creature are scaled to fit the frame; the slogan
    # sits on a bar; ring and creature leave a tunnel of trails that mirrors four ways on alternate phrases
    # (the live creature and the slogan are drawn after the mirror, so they stay the right way round).
    warp = H_PUCA + H_CELTIC + H_ROT + H_HSV + FORM + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 n = tex2D(sampler_noise_hq, uv * 0.7 + float2(time * 0.02, -time * 0.015)).xy - float2(0.5, 0.5);
    float2 ecc = c * q13;
    float2 euv = float2(ecc.x * cos(q14) - ecc.y * sin(q14), ecc.x * sin(q14) + ecc.y * cos(q14)) / aspect.xy + float2(0.5, 0.5) + n * 0.008;
    float3 col = tex2D(sampler_main, euv).xyz * q16 * step(abs(euv.x - 0.5), 0.5) * step(abs(euv.y - 0.5), 0.5);
""" + MORPH + """    float ring = bc_celtic(bc_rot(c - float2(0.0, -0.022), time * 0.1) / 0.50, 6.0);
    col = max(col, bc_hsv(q10 * 0.19 + 0.88, 0.80, 0.50) * ring);
    col = max(col, fc * mm.x * 0.7);
    ret = col;
}
"""
    comp = H_PUCA + H_PAINT + H_HSV + FORM + """shader_body
{
""" + kpost(0.6, punch=0.05, modes=(0, 2)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + MORPH + """    float eg = smoothstep(0.06, 0.0, abs(nz - f)) * step(0.02, f) * step(f, 0.98) * max(A.x, Bm.x);
    col = bc_paint(col, mm, fc, lerp(fc, float3(1.0, 0.97, 0.92), 0.62), float3(0.02, 0.04, 0.06));
    col += float3(1.0, 1.0, 0.9) * eg;
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 17 Giant's Causeway Soundsystem
@preset("17 Giants Causeway Soundsystem", fx=dict())
def p17():
    hexf = """float4 bc_hexc(float2 p)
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
"""
    # was grey on grey. Now the column tops are an LED wall: rings of lit hexagons travel outward with
    # the bass (neon on black basalt), about a third of the columns are speakers
    # whose cones pump on every kick in a second ink, a white ring of columns runs out from the centre
    # on each kick, the whole causeway sways with the kick (q18) and the two inks swap on the strobe.
    warp = H_HASH + H_ROT + hexf + """shader_body
{
    float2 c = bc_rot((uv - float2(0.5, 0.5)) * aspect.xy, 0.22 * sin(q18 * 0.35));
    float2 p = c * 9.0;
    float4 hx = bc_hexc(p);
    float2 gv = hx.xy;
    float2 id = hx.zw;
    float rid = length(id) / 9.0;
    float hgt = bc_hash(id);
    float wave = sin(rid * 22.0 - q4 * 8.0) * 0.5 + 0.5;
    float lvl = wave * wave;
    float d = bc_hexd(gv);
    float face = smoothstep(0.47, 0.44, d);
    float rim = smoothstep(0.37, 0.43, d) * face;
    float cr = length(gv);
    float pump = q3 * 0.22 + q1 * 0.6;
    float spk = step(0.64, hgt);
    float cone = saturate(smoothstep(0.035, 0.0, abs(cr - (0.15 + 0.10 * pump))) + smoothstep(0.03, 0.0, abs(cr - 0.31)) * 0.6 + smoothstep(0.08, 0.0, cr));
    float sw = step(0.5, frac(q10 * 0.5));
    float3 nA = lerp(float3(0.05, 0.90, 1.0), float3(1.0, 0.12, 0.62), sw);
    float3 nB = lerp(float3(1.0, 0.12, 0.62), float3(1.0, 0.85, 0.10), sw);
    float3 top = lerp(float3(0.05, 0.06, 0.10), nA, lvl * 0.9) * (0.70 + 0.45 * hgt);
    float kr = smoothstep(0.06, 0.0, abs(rid - (1.0 - q1) * 0.55)) * q1;
    top += float3(1.0, 1.0, 1.0) * kr * 0.35;
    float3 col = top * face * (1.0 - 0.55 * rim);
    col = lerp(col, nB * (0.50 + 0.60 * pump), cone * spk * face);
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.55, punch=0.07) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.6 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 18 Murmuration Wordmarks
@preset("18 Murmuration Wordmarks", fx=dict())
def p18():
    # the flock was the whole idea and you could not see it (hair-fine dots at ~30% ink). Now the birds
    # are bigger, jittered, fully black, and pack solid inside the letters so the word really forms;
    # a striped sun pulses on the strobe behind them, the sky changes colourway each phrase (q17), a
    # farb flock drifts behind, and the kick startles the flock outward. Since the 26 Nov 2026 review the flock
    # spells the approved slogans (SLOGANS.txt) instead of the Vol. 2 fashion lines.
    warp = H_CELTIC + H_SLOGANS + H_HASH + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hz = 0.17;
    float sk = q17 - 3.0 * floor(q17 / 3.0);
    float3 lowc = float3(1.0, 0.52, 0.22) * step(sk, 0.5) + float3(1.0, 0.36, 0.55) * step(0.5, sk) * step(sk, 1.5) + float3(0.98, 0.80, 0.25) * step(1.5, sk);
    float3 highc = float3(0.36, 0.10, 0.50) * step(sk, 0.5) + float3(0.16, 0.14, 0.62) * step(0.5, sk) * step(sk, 1.5) + float3(0.85, 0.22, 0.42) * step(1.5, sk);
    float3 col = lerp(lowc, highc, saturate((hz - c.y) * 2.3));
    float2 sv = c - float2(-0.20, hz - 0.03);
    float sd = length(sv);
    float sun = smoothstep(0.125, 0.120, sd) * step(0.35, frac(sv.y * 22.0 - time * 0.25) + smoothstep(-0.02, -0.11, sv.y));
    col = lerp(col, float3(1.0, 0.93, 0.62), sun * (0.80 + 0.20 * q9));
    col += lowc * smoothstep(0.014, 0.0, abs(sd - 0.14 - 0.30 * (1.0 - q9))) * q9 * 0.8;
    float2 sp = (c - float2(0.25, 0.115)) / float2(0.5, 0.2);
    float st = bc_celtic(sp, 7.0) * step(-0.22, sp.y);
    float ph = frac(time / 7.0);
    float form = smoothstep(0.12, 0.40, ph) * smoothstep(0.98, 0.74, ph);
    float widx = floor(time / 7.0);
    widx = widx - NSLOG * floor(widx / NSLOG);
    float2 n1 = tex2D(sampler_noise_hq, c * 0.6 + float2(time * 0.03, time * 0.02)).xy - float2(0.5, 0.5);
    float2 n2 = tex2D(sampler_noise_hq, c * 1.3 - float2(time * 0.05, -time * 0.04)).xy - float2(0.5, 0.5);
    float2 flow = (n1 * 1.6 + n2 * 0.6) * (1.0 - form) + c * q1 * 0.10 * (1.0 - 0.6 * form);
    float2 s = c + flow;
    float2 dg = s / 0.0105;
    float2 dcl = floor(dg);
    float2 dj = frac(dg) - float2(0.5, 0.5) - (float2(bc_hash(dcl), bc_hash(dcl + float2(7.0, 3.0))) - float2(0.5, 0.5)) * 0.35;
    float dt = smoothstep(0.40, 0.24, length(dj * float2(0.85, 1.5)));
    float w = bc_slogans((s - float2(0.0, -0.07)) / float2(0.97, 0.245), widx);
    float cloud = smoothstep(0.54, 0.62, tex2D(sampler_noise_hq, s * 0.9 + float2(time * 0.01, 0.0)).z) * (1.0 - form);
    float bird = saturate(dt * cloud + w * (0.55 + 0.45 * dt) * smoothstep(0.0, 0.6, form)) * step(c.y, hz);
    float2 fg = (c + n1 * 0.5 + float2(time * 0.02, 0.0)) / 0.006;
    float farb = smoothstep(0.38, 0.2, length(frac(fg) - float2(0.5, 0.5))) * smoothstep(0.60, 0.68, tex2D(sampler_noise_hq, c * 0.5 + float2(-time * 0.012, 0.3)).y) * step(c.y, hz);
    col = lerp(col, col * 0.45, farb);
    col = lerp(col, float3(0.03, 0.01, 0.05), bird);
    col = lerp(col, float3(0.02, 0.01, 0.03), max(st, step(hz, c.y)));
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.25, punch=0.04) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.45 * dot(c, c);
""" + grade(1.2, 1.0) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 19 Salmon of Knowledge
# Reworked in the 26 Nov 2026 review: the striped sun setting into the water stays; the salmon and the eyewear
# slogan are gone. The approved slogans (SLOGANS.txt) fill the sky instead, in three moves that take turns every
# 10 seconds with a one-second dissolve: two rings of them turning round the sun like a kaleidoscope (turned, not
# mirrored, so every word reads), raining down onto the water, and leaping out of it in arcs the way the salmon
# did. The water reflects whatever the sky is doing. kick: the leaps go higher and the rings lurch round.
SALMON_WORDS = """float bc_salw(float2 c, float wl, float wA, float wB, float wC)
{
    float ink = 0.0;
    float2 d = c - float2(0.0, wl + 0.01);
    float r = length(d);
    float a = atan2(d.y, d.x);
    float fi = 0.0;
    for (int i = 0; i < 2; i++)
    {
        float n = 5.0 + fi * 3.0;
        float seg = 6.28318 / n;
        float aa = a + time * (0.10 - 0.17 * fi) + q18 * (0.12 - 0.20 * fi);
        float sid = floor(aa / seg);
        float a2 = aa - seg * (sid + 0.5);
        float2 k = float2(cos(a2), sin(a2)) * r;
        float R0 = 0.27 + 0.19 * fi;
        float wlen = 0.21 + 0.07 * fi;
        float idx = sid + fi * 7.0 + floor(time / 6.0) + floor(q12 * 20.0);
        ink += bc_slogans(float2(k.y, R0 - k.x) / float2(wlen, wlen * 0.25), idx - NSLOG * floor(idx / NSLOG)) * wA;
        fi += 1.0;
    }
    fi = 0.0;
    for (int j = 0; j < 2; j++)
    {
        float cw = 0.17 - 0.04 * fi;
        float gx = c.x / cw + 7.0 + fi * 0.5;
        float ci = floor(gx);
        float hs = bc_hash(float2(ci, 3.1 + fi * 5.0));
        float t = time * (0.16 + 0.12 * hs) + hs * 7.0;
        float yy = -0.32 + frac(t) * (wl + 0.33);
        float idx = floor(t) * 5.0 + ci * 3.0 + fi * 11.0;
        ink += bc_slogans(float2((frac(gx) - 0.5) * cw, c.y - yy) / float2(cw * 0.88, cw * 0.22), idx - NSLOG * floor(idx / NSLOG)) * wB * (0.75 + 0.25 * fi);
        fi += 1.0;
    }
    fi = 0.0;
    for (int m = 0; m < 3; m++)
    {
        float jt = time * 0.22 + fi * 0.37;
        float u = frac(jt);
        float ht = 0.20 + 0.035 * fi + 0.03 * q1;
        float2 pos = float2(-0.66 + 1.32 * u, wl + 0.02 - ht * sin(3.14159 * u));
        float szf = 0.30 + 0.05 * fi;
        float idx = floor(jt) * 3.0 + fi * 9.0;
        ink += bc_slogans(bc_rot(c - pos, 0.9 * cos(3.14159 * u)) / float2(szf, szf * 0.25), idx - NSLOG * floor(idx / NSLOG)) * wC;
        fi += 1.0;
    }
    return saturate(ink) * step(c.y, wl + 0.012);
}
"""


@preset("19 Salmon of Knowledge", fx=dict())
def p19():
    warp = H_SLOGANS + H_KNOT + H_ROT + H_HASH + SALMON_WORDS + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float wl = 0.10;
    float ph = time / 10.0;
    float mk = floor(ph);
    float fr = smoothstep(0.0, 0.10, frac(ph));
    float mn = mk - 3.0 * floor(mk / 3.0);
    float mo = mn - 1.0 + 3.0 * step(mn, 0.5);
    float wA = step(mn, 0.5) * fr + step(mo, 0.5) * (1.0 - fr);
    float wB = step(abs(mn - 1.0), 0.5) * fr + step(abs(mo - 1.0), 0.5) * (1.0 - fr);
    float wC = step(1.5, mn) * fr + step(1.5, mo) * (1.0 - fr);
    float3 col = lerp(float3(1.0, 0.50, 0.22), float3(0.40, 0.10, 0.58), saturate((wl - c.y) * 2.4));
    float3 ink = lerp(float3(1.0, 0.95, 0.80), float3(1.0, 0.80, 0.92), step(0.5, frac(q10 * 0.25)));
    float wsky = bc_salw(c, wl, wA, wB, wC);
    col = lerp(col, ink, wsky * 0.88);
    float2 sv = c - float2(0.0, wl + 0.01);
    float sd = length(sv);
    float sun = smoothstep(0.165, 0.160, sd) * step(0.30, frac(sv.y * 20.0 - time * 0.3) + smoothstep(-0.03, -0.14, sv.y));
    col = lerp(col, float3(1.0, 0.92, 0.50), sun * (0.85 + 0.15 * q9));
    col += float3(1.0, 0.60, 0.40) * smoothstep(0.014, 0.0, abs(sd - 0.18 - 0.30 * (1.0 - q9))) * q9 * 0.7;
    float wv = c.y - wl - 0.012 * sin(c.x * 18.0 + time * 3.0);
    float k = tex2D(sampler_fw_bc_knot, float2(c.x * 3.0 - time * 0.25, c.y * 6.0)).x;
    float3 water = lerp(float3(0.02, 0.08, 0.30), float3(0.08, 0.80, 0.82), k * 0.85) * (0.80 + 0.15 * q3);
    float2 rc = float2(c.x + 0.010 * sin(c.y * 70.0 + time * 4.0) + 0.006 * (k - 0.5), 2.0 * wl - c.y);
    float wref = bc_salw(rc, wl, wA, wB, wC) * smoothstep(0.20, 0.0, c.y - wl);
    water = lerp(water, ink * 0.75, wref * 0.55);
    water += float3(1.0, 0.85, 0.55) * smoothstep(0.17, 0.0, abs(c.x)) * step(0.5, frac((c.y - wl) * 40.0 + time * 0.8 + 0.3 * sin(c.x * 30.0))) * smoothstep(0.18, 0.0, c.y - wl) * 0.35;
    col = lerp(col, water, step(0.0, wv));
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float u = frac(time * 0.22 + fi * 0.37);
        float spl = smoothstep(0.06, 0.0, u) + smoothstep(0.94, 1.0, u);
        float2 sp2 = (c - float2(-0.66 + 1.32 * step(0.5, u), wl)) * float2(1.0, 2.5);
        col += float3(0.9, 0.95, 1.0) * spl * smoothstep(0.06, 0.0, length(sp2)) * wC;
        float rr = frac(u + 0.06) * 2.2;
        col += float3(0.6, 1.0, 1.0) * smoothstep(0.012, 0.0, abs(length(sp2) - rr)) * smoothstep(0.5, 0.0, rr) * step(wl, c.y) * 0.8 * wC;
        fi += 1.0;
    }
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.3, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.35 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 20 Gabba Gaeilge
@preset("20 Gabba Gaeilge")
def p20():
    warp = H_CELTIC + H_WORDS2 + H_KNOT + H_ROT + H_HASH + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    c += float2(bc_hash(float2(time, 1.0)) - 0.5, bc_hash(float2(time, 2.0)) - 0.5) * q1 * 0.012;
    float3 col = float3(0.04, 0.0, 0.0);
    float tri = bc_celtic(bc_rot(c, time * 0.8 + q10 * 0.4) / 0.95, 0.0);
    col = lerp(col, float3(0.50, 0.02, 0.02), tri);
    float band = step(0.205, abs(c.y));
    float stripes = step(0.5, frac((c.x + c.y) * 7.0 + time * 1.5));
    float k = tex2D(sampler_fw_bc_knot, c * 4.0).x;
    float3 haz = lerp(float3(0.02, 0.02, 0.02), float3(1.0, 0.85, 0.0), stripes) * (0.75 + 0.25 * k);
    col = lerp(col, haz, band);
    float wi = q10 - 4.0 * floor(q10 / 4.0);
    float widx = step(0.5, wi) * step(wi, 1.5) + 11.0 * step(1.5, wi) * step(wi, 2.5) + 14.0 * step(2.5, wi);
    float punch = 1.0 + 0.35 * q9;
    float w = bc_words2(c / float2(0.98 * punch, 0.30 * punch), widx);
    col = lerp(col, float3(1.0, 1.0, 1.0), w);
    ret = col;
}
"""
    comp = H_HASH + """shader_body
{
    float glt = saturate((q6 - 1.15) * 2.0);
    float2 u2 = uv;
    float band = floor(uv.y * 24.0 + floor(time * 16.0));
    u2.x += (bc_hash(float2(band, 3.1)) - 0.5) * 0.10 * glt * step(0.55, bc_hash(float2(band, 9.7)));
    float2 cdir = u2 - float2(0.5, 0.5);
    float ab = 0.004 + 0.02 * q1;
    float3 col;
    col.x = tex2D(sampler_main, u2 - cdir * ab).x;
    col.y = tex2D(sampler_main, u2).y;
    col.z = tex2D(sampler_main, u2 + cdir * ab).z;
    col += GetBlur2(uv) * 0.3;
    float flip = step(0.5, frac(q10 * 0.5)) * step(0.55, q9);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, flip);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 21 Iron Age Hair Gel (breakdown)
@preset("21 Iron Age Hair Gel", fx=dict())
def p21():
    # was a small dim jar on mud. Now a product shot: bigger jar on a two-tone violet sunburst that
    # turns and lurches with the kick (q18), toxic-lime gel, the jar squashes on the kick, a ring of
    # light leaves it on the strobe, both slogans in bright inks. Still the slow one of the volume.
    warp = H_RURAL + H_PAINT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float n = tex2D(sampler_noise_hq, c * 0.8 + float2(time * 0.01, time * 0.013)).x;
    float n2 = tex2D(sampler_noise_hq, c * 1.7 - float2(time * 0.017, time * 0.006)).y;
    float caus = pow(saturate(1.0 - abs(n - n2) * 4.0), 6.0);
    float r = length(c);
    float rays = step(0.5, frac(atan2(c.y, c.x) * 1.5915494 + q18 * 0.10));
    float3 col = lerp(float3(0.20, 0.04, 0.30), float3(0.42, 0.08, 0.50), rays) * (0.55 + 0.6 * smoothstep(0.6, 0.0, r));
    col += float3(0.95, 0.70, 0.25) * caus * 0.30;
    col += float3(0.55, 1.0, 0.30) * smoothstep(0.012, 0.0, abs(r - 0.16 - 0.34 * (1.0 - q9))) * q9 * 0.8;
    float ped = step(abs(c.x), 0.14) * step(0.158, c.y) * step(c.y, 0.19);
    col = lerp(col, float3(0.10, 0.06, 0.14) + float3(0.30, 0.20, 0.36) * smoothstep(0.15, 0.0, abs(c.x)), ped);
    float turn = 0.45 + 0.55 * abs(cos(time * 0.4));
    float bob = -0.008 * sin(time * 1.1) - 0.006 * q3;
    float2 jp = (c - float2(0.0, -0.012 + bob + 0.012 * q1)) / (float2(0.42 * turn, 0.42) * float2(1.0 + 0.07 * q1, 1.0 - 0.06 * q1));
    float3 j = bc_rural(jp, 7.0);
    float sweep = smoothstep(0.06, 0.0, abs(jp.x + jp.y * 0.3 - (frac(time * 0.15) * 2.0 - 1.0)));
    float3 body = float3(0.20, 0.80, 0.52) + float3(1.0, 0.9, 0.7) * sweep * 0.8;
    col = bc_paint(col, j, body, float3(0.62, 1.0, 0.15), float3(1.0, 0.90, 0.55));
    ret = col;
}
"""
    comp = H_WORDS2 + """shader_body
{
""" + kpost(0.8, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float w1 = bc_words2((c - float2(0.0, -0.228)) / float2(0.78, 0.195), 7.0);
    float a = smoothstep(0.45, 0.55, 0.5 + 0.5 * sin(time * 0.785));
    float wA = bc_words2((c - float2(0.0, 0.238)) / float2(0.66, 0.165), 8.0);
    float wB = bc_words2((c - float2(0.0, 0.238)) / float2(0.66, 0.165), 9.0);
    col = lerp(col, float3(1.0, 0.88, 0.40), saturate(w1 * 1.3));
    col = lerp(col, float3(0.75, 1.0, 0.45), saturate(lerp(wA, wB, a) * 1.5));
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


def main(only=None):
    paths = []
    for name, fn, finish, fx in PRESETS:
        if only and not any(o in name for o in only):
            continue
        warp, comp = fn()
        fi, fr = fx_frame(**fx) if fx is not None else ([], [])
        paths.append(write_preset(name, warp, comp, frame_extra=fr, init_extra=fi, finish=finish))
    return paths


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)

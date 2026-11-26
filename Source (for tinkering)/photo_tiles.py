"""Photo cut-outs for the Good Room and the Y2K tech (26 Nov evening review: "can we get proper images traced,
instead of those things you drew"). The landmarks are in places.py (bc_ph_land, the same format).

Every object is cut out of a public-domain or CC0 photograph (ARTWORK SOURCES.txt lists each one) with the
trace tool, and lives twice:
  bc_ph_home.png, bc_ph_tech.png   4 x 4 cells of 512 px, the photograph's own tones: 0 outside, 64..255 inside
  bc_ph_home_sdf.png, bc_ph_tech_sdf.png
                                   the same silhouettes as distance fields (4 x 4 cells of 256 px, made by
                                   make_sdf.swift masks), so two objects can still melt into each other

Cell order (kept the same as the old drawn atlases where a preset picks a cell by number):
  home: 0 teapot, 1 mug, 2 sliced pan, 3 spud, 4 biscuit tin, 5 milk bottle, 6 switch, 7 decanter,
        8 kettle, 9 telephone, 10 radio, 11 toaster, 12 cup and saucer, 13 clock, 14 armchair, 15 lamp
  tech: 0 computer, 1 video cassette, 2 floppy disk, 3 mobile phone, 4 pager, 5 computer mouse, 6 games console,
        7 cassette tape, 8 oil drum, 9 fire extinguisher, 10 cog, 11 girders, 12 spanner, 13 padlock,
        14 cooling towers, 15 hard hat
"""
from build_presets import atlas_fn

H_PH_HOME = atlas_fn("ph_home", 4, 4)
H_PH_TECH = atlas_fn("ph_tech", 4, 4)


def ph_sdf_fn(name):
    """bc_<name>d(p, idx): the distance field of cell idx (0.5 on the edge, higher inside)."""
    return """sampler sampler_fw_bc_%(n)s_sdf;
float bc_%(n)sd(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(idx / 4.0 + 0.001);
    float col = idx - row * 4.0;
    return tex2D(sampler_fw_bc_%(n)s_sdf, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).x * inb;
}
""" % {"n": name}


H_PH_HOME_SDF = ph_sdf_fn("ph_home")
H_PH_TECH_SDF = ph_sdf_fn("ph_tech")

# three-ink print of a photograph's tone: below 0.30 the deep ink, below 0.62 the mid ink, the rest the light ink
H_PH_INK = """float3 bc_phink(float t, float3 inkd, float3 inkm, float3 inkl)
{
    float3 o = lerp(inkd, inkm, smoothstep(0.27, 0.33, t));
    return lerp(o, inkl, smoothstep(0.59, 0.65, t));
}
"""


def ph_tone(fn, p, idx):
    """HLSL expression: the picture's tone 0..1 at p (0 outside the silhouette as well as in the darkest shadow)."""
    return "saturate((%s(%s, %s) - 0.25) / 0.75)" % (fn, p, idx)


def phmorph(tone, sdf, P, lo, cnt, sp="sp", size="sz", salt="37.0"):
    """Like build_presets3.morph(), melting one photograph into the next: md (blended distance) and
    mfill/mline/mring2/mring3/mglow masks, plus mtone, the blended photograph tone 0..1 (0.5 where the melt
    reaches outside both pictures)."""
    return f"""    float mP = {P};
    float mn = floor(q11 / mP);
    float mt = smoothstep(0.55, 1.0, frac(q11 / mP));
    float mi0 = {lo} + floor({cnt}.0 * 0.9999 * bc_hash(float2(mn, q12 * {salt})));
    float mi1 = {lo} + floor({cnt}.0 * 0.9999 * bc_hash(float2(mn + 1.0, q12 * {salt})));
    float mwob = sin(3.14159 * mt);
    float2 mws = {sp} + 0.08 * mwob * float2(sin({sp}.y * 5.0 + q11 * 2.3) + 0.5 * sin({sp}.y * 11.0 - q11 * 3.1), cos({sp}.x * 5.0 - q11 * 1.7) + 0.5 * cos({sp}.x * 9.0 + q11 * 2.6));
    float md = lerp({sdf}(mws, mi0), {sdf}(mws, mi1), mt);
    float aa = 0.006 / {size} + 0.002;
    md += (tex2D(sampler_noise_lq, {sp} * 1.7 + float2(floor(q11 * 10.0) * 0.31, 0.0)).x - 0.5) * 0.02;
    float mfill = smoothstep(0.5 - aa, 0.5 + aa, md);
    float mline = smoothstep(aa * 2.5, 0.0, abs(md - 0.5));
    float mring2 = smoothstep(aa * 2.5, 0.0, abs(md - 0.40));
    float mring3 = smoothstep(aa * 2.5, 0.0, abs(md - 0.30));
    float mglow = smoothstep(0.18, 0.5, md);
    float mtA = {tone}(mws, mi0);
    float mtB = {tone}(mws, mi1);
    float miA = step(0.12, mtA) * (1.0 - mt);
    float miB = step(0.12, mtB) * mt;
    float mtone = (miA * saturate((mtA - 0.25) / 0.75) + miB * saturate((mtB - 0.25) / 0.75) + 0.0005) / (miA + miB + 0.001);
"""

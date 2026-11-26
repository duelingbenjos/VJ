"""The animals cut out of photographs, for every preset with animals in it. 26 Nov 2026 evening review, Benji:
"New puca morph is lit, can we add those images to the rest of the places we have."

Sixteen animals, every one facing right, numbered the same everywhere:
     0 hare        1 stag         2 raven        3 swan         4 barn owl     5 ram          6 black horse  7 wild goat
     8 fox         9 golden eagle 10 black cat   11 salmon      12 wolfhound   13 bull        14 peacock     15 cockerel
They are all in bc_ph_beast.png (4 x 4 cells of 512 px). 0-3 and 5-7 are copies of Puca Morph's own cells
(bc_puca.png); the owl is the flying barn owl from bc_trace2.png, because Puca Morph's long-eared owl, face on,
turns into a blob when it is small. In it, 0 is background and 0.25..1 is the subject's own tones (see trace.swift).
bc_ph_beast_things.png (4 x 1) holds things that are not animals: 0 a carousel horse, 1 the Kilmogue portal tomb
(Co. Kilkenny), 2 Brownshill dolmen, 3 a second carousel horse.
bc_ph_beast_sdf.png holds the silhouettes of all sixteen animals as distance fields (4 x 4 cells of 256 px, 0.5 on
the edge, spread 48 px at 512, drawn by make_sdf masks), so a shape can morph into another, glow, ring and be outlined.
ARTWORK SOURCES.txt lists the photographs.

    bc_bsdf(p, k)    distance field of animal k: > 0.5 inside. p runs -0.5..0.5 over the cell, y down.
    bc_btone(p, k)   the photograph's own tones of animal k (0 outside).
    bc_bthing(p, k)  bc_ph_beast_things.png cell k (0 carousel horse, 1 Kilmogue, 2 Brownshill, 3 carousel horse).
    bc_bprint(v)     a three-level print of a tone: (inside, highlights, shadows)."""

H_BEAST = """sampler sampler_fw_bc_ph_beast;
sampler sampler_fw_bc_ph_beast_things;
sampler sampler_fw_bc_ph_beast_sdf;
float bc_bsdf(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(k / 4.0 + 0.001);
    float col = k - row * 4.0;
    return tex2D(sampler_fw_bc_ph_beast_sdf, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).x * inb;
}
float bc_btone(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(k / 4.0 + 0.001);
    float col = k - row * 4.0;
    return tex2D(sampler_fw_bc_ph_beast, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).x * inb;
}
float bc_bthing(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    return tex2D(sampler_fw_bc_ph_beast_things, float2((k + q.x) * 0.25, q.y)).x * inb;
}
float3 bc_bprint(float v)
{
    float t = saturate((v - 0.25) / 0.75);
    float s = step(0.15, v);
    return float3(s, s * step(0.62, t), s * step(t, 0.32));
}
"""


def beast_morph(P, salt="41.0", sp="sp", size="sz", pool=16):
    """Like build_presets3.morph, but through the photographed animals: emits mi0/mi1/mt/mws, md (the blended
    silhouette distance, > 0.5 inside), mfill/mline/mring2/mring3/mglow, and mtone (the photograph's tones,
    cross-faded) and mpr (bc_bprint of it, cut to the blended silhouette)."""
    return f"""    float mP = {P};
    float mn = floor(q11 / mP);
    float mt = smoothstep(0.55, 1.0, frac(q11 / mP));
    float mi0 = floor({pool}.0 * 0.9999 * bc_hash(float2(mn, q12 * {salt})));
    float mi1 = floor({pool}.0 * 0.9999 * bc_hash(float2(mn + 1.0, q12 * {salt})));
    mi1 = mi1 + step(abs(mi1 - mi0), 0.5) * (1.0 - {pool}.0 * step({pool}.0 - 1.5, mi1));
    float mwob = sin(3.14159 * mt);
    float2 mws = {sp} + 0.10 * mwob * float2(sin({sp}.y * 5.0 + q11 * 2.3) + 0.5 * sin({sp}.y * 11.0 - q11 * 3.1), cos({sp}.x * 5.0 - q11 * 1.7) + 0.5 * cos({sp}.x * 9.0 + q11 * 2.6));
    float md = lerp(bc_bsdf(mws, mi0), bc_bsdf(mws, mi1), mt);
    float aa = 0.006 / {size} + 0.002;
    md += (tex2D(sampler_noise_lq, {sp} * 1.7 + float2(floor(q11 * 10.0) * 0.31, 0.0)).x - 0.5) * 0.02;
    float mfill = smoothstep(0.5 - aa, 0.5 + aa, md);
    float mline = smoothstep(aa * 2.5, 0.0, abs(md - 0.5));
    float mring2 = smoothstep(aa * 2.5, 0.0, abs(md - 0.40));
    float mring3 = smoothstep(aa * 2.5, 0.0, abs(md - 0.30));
    float mglow = smoothstep(0.18, 0.5, md);
    float mtone = lerp(bc_btone(mws, mi0), bc_btone(mws, mi1), smoothstep(0.3, 0.7, mt));
    float3 mpr = bc_bprint(max(mtone, 0.16)) * mfill;
"""

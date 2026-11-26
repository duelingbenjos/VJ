"""Bog Couture Vol. 3 'The Raid': SDF morph presets 22-27.

Morph engine: two SDF lookups per shape, lerped, thresholded at 0.5. A slow noise field wobbles the
lookup coordinates mid-transition so shapes melt/warp into each other rather than cross-fade.
Cheap (2 texture reads per morph), crisp at any size, outlines/glows come free from the distance field."""
from build_presets import H_ROT, H_HASH, H_HSV, COMP_POST, atlas_fn, write_preset, fx_frame, fx_echo, kpost, grade
from photo_tiles import H_PH_HOME, H_PH_TECH, H_PH_HOME_SDF, H_PH_TECH_SDF, H_PH_INK, phmorph

H_WORDS3 = atlas_fn("words3", 2, 8)


def sdf_fn(name):
    return """sampler sampler_fw_bc_sdf_%(n)s;
float bc_%(n)s(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(idx / 4.0 + 0.001);
    float col = idx - row * 4.0;
    return tex2D(sampler_fw_bc_sdf_%(n)s, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).x * inb;
}
""" % {"n": name}


def morph(fn, P, lo, cnt, sp="sp", size="sz", salt="37.0"):
    """Emits md (blended distance) + mfill/mline/mring2/mring3/mglow masks."""
    return f"""    float mP = {P};
    float mn = floor(q11 / mP);
    float mt = smoothstep(0.55, 1.0, frac(q11 / mP));
    float mi0 = {lo} + floor({cnt}.0 * 0.9999 * bc_hash(float2(mn, q12 * {salt})));
    float mi1 = {lo} + floor({cnt}.0 * 0.9999 * bc_hash(float2(mn + 1.0, q12 * {salt})));
    float mwob = sin(3.14159 * mt);
    float2 mws = {sp} + 0.10 * mwob * float2(sin({sp}.y * 5.0 + q11 * 2.3) + 0.5 * sin({sp}.y * 11.0 - q11 * 3.1), cos({sp}.x * 5.0 - q11 * 1.7) + 0.5 * cos({sp}.x * 9.0 + q11 * 2.6));
    float md = lerp({fn}(mws, mi0), {fn}(mws, mi1), mt);
    float aa = 0.006 / {size} + 0.002;
    md += (tex2D(sampler_noise_lq, {sp} * 1.7 + float2(floor(q11 * 10.0) * 0.31, 0.0)).x - 0.5) * 0.03;
    float mfill = smoothstep(0.5 - aa, 0.5 + aa, md);
    float mline = smoothstep(aa * 2.5, 0.0, abs(md - 0.5));
    float mring2 = smoothstep(aa * 2.5, 0.0, abs(md - 0.40));
    float mring3 = smoothstep(aa * 2.5, 0.0, abs(md - 0.30));
    float mglow = smoothstep(0.18, 0.5, md);
"""


PRESETS = []


def preset(name, finish="full", fx=None):
    def deco(fn):
        PRESETS.append((name, fn, finish, fx))
        return fn
    return deco


def words_bar(idx_expr, y, w, h, colour, every="8.0", on_from="3.5", bar=True, barh="0.42", barcol="float3(0.0, 0.0, 0.0)", bara="0.75", boost="1.0"):
    return f"""    float wph = q2 - {every} * floor(q2 / {every});
    float won = step({on_from}, wph);
    float wsel = {idx_expr};
    float wm = saturate(bc_words3((c - float2(0.0, {y})) / float2({w}, {h}), wsel) * {boost});
""" + (f"""    col = lerp(col, {barcol}, step(abs(c.y - {y}), {h} * {barh}) * won * {bara});
""" if bar else "") + f"""    col = lerp(col, {colour}, wm * won);
"""


# ================================================================= 22 The Good Room
@preset("22 The Good Room", fx=dict())
def p22():
    # tune-up: three wallpaper colourways that change with the phrase (q17): the original cream and
    # burgundy, then 70s avocado/orange, then pink/teal; the wallpaper creeps, the doily turns and
    # lurches with the kick (q18) and is a little smaller so the slogan bar (now slimmer) clears it;
    # a gilt line follows the china.
    # 26 Nov evening review ("can we get proper images traced, instead of those things you drew"): the
    # objects are now sixteen photographs (teapot, mug, sliced pan, spud, biscuit tin, milk bottle, switch,
    # cut-glass decanter, kettle, telephone, radio, toaster, cup and saucer, clock, armchair, lamp: see
    # photo_tiles.py), printed in three inks that change with the wallpaper (blue-and-white china, then brown
    # and orange, then teal and plum), melting into each other through their distance fields, with a shadow
    # on the doily. snare: the gilt line flares. hats: the gilt line glints.
    warp = H_HASH + H_PH_HOME + H_PH_HOME_SDF + H_PH_INK + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float cw = q17 - 3.0 * floor(q17 / 3.0);
    float w1 = step(0.5, cw) * step(cw, 1.5);
    float w2 = step(1.5, cw);
    float3 wa = float3(0.86, 0.70, 0.38) * (1.0 - w1 - w2) + float3(0.62, 0.66, 0.18) * w1 + float3(1.0, 0.62, 0.72) * w2;
    float3 wb = float3(0.74, 0.55, 0.28) * (1.0 - w1 - w2) + float3(0.90, 0.46, 0.10) * w1 + float3(0.16, 0.62, 0.62) * w2;
    float3 wf = float3(0.62, 0.16, 0.20) * (1.0 - w1 - w2) + float3(0.36, 0.16, 0.06) * w1 + float3(0.72, 0.10, 0.42) * w2;
    float2 wc = c + float2(0.0, time * 0.012);
    float stripe = step(0.5, frac(wc.x * 9.0));
    float3 wall = lerp(wa, wb, stripe);
    float2 fl = frac(wc * 9.0) - float2(0.5, 0.5);
    float fr = length(fl);
    float fa = atan2(fl.y, fl.x);
    float petal = smoothstep(0.02, 0.0, fr - (0.16 + 0.03 * q1) * (0.55 + 0.45 * cos(5.0 * fa + time * 0.5)));
    wall = lerp(wall, wf, petal * (1.0 - stripe) * 0.85);
    wall = lerp(wall, float3(0.98, 0.88, 0.50), smoothstep(0.05, 0.0, fr) * (1.0 - stripe));
    float3 col = wall;
    col = lerp(col, float3(0.35, 0.20, 0.12), step(0.17, c.y));
    col = lerp(col, float3(0.22, 0.12, 0.07), step(abs(c.y - 0.17), 0.008));
    float2 dc = c - float2(0.0, 0.035);
    float dr = length(dc) / (1.0 + 0.05 * q1);
    float da = atan2(dc.y, dc.x) + q18 * 0.30;
    float doily = step(dr, 0.222 + 0.011 * cos(da * 24.0));
    float lace = step(0.5, frac(dr * 40.0 + 0.5 * cos(da * 12.0)));
    col = lerp(col, float3(0.97, 0.95, 0.90) * (0.78 + 0.22 * lace), doily);
    float sz = 0.37 * (1.0 + 0.08 * q1);
    float2 sp = dc / sz;
""" + phmorph("bc_ph_home", "bc_ph_homed", "2.4", "0.0", 16) + """    float2 so = mws - float2(0.035, -0.045);
    float shd = smoothstep(0.42, 0.62, lerp(bc_ph_homed(so, mi0), bc_ph_homed(so, mi1), mt));
    col *= 1.0 - 0.40 * shd * (1.0 - mfill);
    float3 ideep = float3(0.05, 0.07, 0.25) * (1.0 - w1 - w2) + float3(0.20, 0.08, 0.02) * w1 + float3(0.22, 0.04, 0.20) * w2;
    float3 imid = float3(0.20, 0.34, 0.82) * (1.0 - w1 - w2) + float3(0.82, 0.42, 0.10) * w1 + float3(0.10, 0.58, 0.60) * w2;
    float3 ilight = float3(0.96, 0.95, 0.90) * (1.0 - w1 - w2) + float3(0.98, 0.92, 0.72) * w1 + float3(0.98, 0.92, 0.95) * w2;
    float3 china = bc_phink(mtone, ideep, imid, ilight);
    col = lerp(col, float3(0.90, 0.66, 0.20) * (1.0 + 0.6 * q19 + 0.4 * q21), mring2 * 0.8);
    col = lerp(col, china, mfill);
    col = lerp(col, ideep, mline);
    ret = col;
}
"""
    comp = H_WORDS3 + """shader_body
{
""" + kpost(0.25, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + words_bar("floor(q2 / 8.0) - 4.0 * floor(q2 / 32.0)", "-0.225", "0.92", "0.20", "float3(1.0, 0.95, 0.85)", barh="0.20", bara="0.85") + """    col *= 1.0 - 0.5 * dot(c, c);
""" + grade(1.25, 1.0) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 23 Bog Finds
@preset("23 Bog Finds", fx=dict(modes=2, zoom=0.014, kick=0.03, spin=0.003, decay=0.93))
def p23():
    # was brown on brown. Now the peat is rust / chocolate / moss strata that sink faster with the
    # bass, the find is brighter gold with two pulsing contour rings, it leaves an amber echo that
    # breathes out and in with the phrase (keyed so the peat does not smear), and on alternate phrases
    # the picture mirrors left/right into symmetrical 'artefacts' (label drawn after, so it reads).
    warp = H_HASH + sdf_fn("home") + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo(key=0.50) + """    float dig = q11 * 0.015 + q4 * 0.02;
    float n = tex2D(sampler_noise_hq, float2(c.x * 0.5, (c.y + dig) * 0.3)).x;
    float layer = sin((c.y + dig) * 38.0 + n * 6.0);
    float3 col = lerp(float3(0.10, 0.04, 0.03), float3(0.40, 0.17, 0.05), 0.5 + 0.5 * layer);
    col = lerp(col, float3(0.10, 0.22, 0.08), smoothstep(0.55, 0.9, sin((c.y + dig) * 11.0 + n * 9.0)) * 0.7);
    col *= 0.8 + 0.4 * tex2D(sampler_noise_lq, c * 3.0 + float2(0.0, dig)).x;
    float spot = smoothstep(0.42, 0.0, length((c - float2(0.0, -0.02)) * float2(0.9, 1.2)));
    col += float3(0.22, 0.15, 0.07) * spot;
    float sz = 0.40 * (1.0 + 0.06 * q1);
    float2 sp = (c - float2(0.0, -0.03)) / sz;
""" + morph("bc_home", "2.6", "8.0", 8) + """    float sheen = smoothstep(0.5, 0.78, md);
    float3 gold = lerp(float3(0.80, 0.50, 0.08), float3(1.0, 0.90, 0.50), sheen) + float3(0.30, 0.25, 0.10) * q9;
    col = max(col, echo * float3(1.0, 0.72, 0.30));
    col *= 1.0 - 0.45 * mglow * (1.0 - mfill);
    col += float3(1.0, 0.75, 0.25) * (mring2 * (0.5 + 0.5 * q1) + mring3 * 0.35);
    col = lerp(col, gold, mfill);
    col = lerp(col, float3(0.30, 0.18, 0.04), mline * 0.8);
    ret = col;
}
"""
    comp = H_WORDS3 + """shader_body
{
""" + kpost(0.45, punch=0.06, modes=(0, 1)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + words_bar("4.0 + floor(q2 / 8.0) - 4.0 * floor(q2 / 32.0)", "0.228", "0.74", "0.16", "float3(1.0, 0.90, 0.62)", on_from="-1.0", barh="0.26", bara="0.85", boost="1.5") + """    col *= 1.0 - 0.55 * dot(c, c);
""" + grade(1.2, 1.05) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 24 Landmarks in Weather
@preset("24 Landmarks in Weather")
def p24():
    # was mostly grey. Rain is now a deep-blue storm with cyan streaks, sun is saturated azure with a
    # warm horizon and a full-strength rainbow, the field is properly green, the weather turns over in
    # 14 s instead of 24 s, the landmark gets a rim light (cold in rain, gold in sun) and pulses with
    # the kick. Lightning still only fires on the rate-capped strobe.
    # 26 Nov evening review ("can we get proper traced images"): the landmarks are cut out of real photographs
    # (places.py, bc_ph_land) and printed in three inks with a halftone edge, cold steel in the rain and gold in the
    # sun; they still melt into each other through their distance fields (bc_ph_landsdf). The bolt is a real one.
    from places import H_PHL, H_PHLSDF, NLAND
    warp = H_HASH + H_PHL + H_PHLSDF + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float st = frac(q11 / 14.0);
    float rainy = saturate(1.0 - smoothstep(0.24, 0.30, st) + smoothstep(0.72, 0.78, st));
    float sunny = smoothstep(0.27, 0.34, st) * (1.0 - smoothstep(0.68, 0.75, st));
    float cl = tex2D(sampler_noise_hq, c * 0.7 + float2(q11 * 0.03, 0.0)).x;
    float3 sky = lerp(float3(0.14, 0.34, 0.62), float3(0.05, 0.05, 0.26), smoothstep(0.15, 0.85, cl)) * (0.85 + 0.5 * saturate(0.1 - c.y));
    float3 fine = lerp(float3(1.0, 0.80, 0.45), float3(0.12, 0.55, 1.0), saturate((0.22 - c.y) * 3.0)) + float3(0.25, 0.25, 0.25) * smoothstep(0.62, 0.7, cl);
    sky = lerp(sky, fine, sunny);
    float rr = length(c - float2(0.15, 0.35));
    float3 bow = float3(0.5, 0.5, 0.5) + 0.5 * cos(6.28318 * (float3(0.0, 0.33, 0.67) + (rr - 0.40) * 9.0));
    float bowm = smoothstep(0.065, 0.0, abs(rr - 0.47)) * sunny * step(c.y, 0.2);
    float3 col = lerp(sky, bow * 1.15, bowm * 0.9);
    float flash = q9 * rainy;
    col += float3(0.30, 0.36, 0.60) * flash;
    float2 bq = (c - float2(q5 * 0.7 - 0.35, -0.13)) / 0.30;
    float bon = step(0.45, flash);
    col += float3(0.55, 0.60, 1.0) * smoothstep(0.25, 0.47, bc_ph_landsdf(bq, 10.0)) * bon * 0.45;
    col = lerp(col, float3(1.0, 1.0, 0.95), smoothstep(0.15, 0.40, bc_ph_land(bq, 10.0)) * bon);
    float sz = 0.46 * (1.0 + 0.05 * q1);
    float2 sp = (c - float2(0.0, 0.02)) / sz;
""" + morph("bc_ph_landsdf", "4.5", "0.0", NLAND) + """    float pv0 = bc_ph_land(mws, mi0);
    float pv1 = bc_ph_land(mws, mi1);
    float pt = lerp(saturate((pv0 - 0.25) / 0.75) * step(0.15, pv0), saturate((pv1 - 0.25) / 0.75) * step(0.15, pv1), mt);
    float2 hg = frac(float2(c.x + c.y, c.x - c.y) * 130.0) - float2(0.5, 0.5);
    float lv = pt * lerp(1.0, 0.85, sunny) + (0.32 - length(hg)) * 0.30;
    float3 inkS = lerp(float3(0.02, 0.03, 0.09), float3(0.07, 0.02, 0.05), sunny);
    float3 inkM = lerp(float3(0.26, 0.40, 0.62), float3(0.62, 0.22, 0.10), sunny);
    float3 inkH = lerp(float3(0.78, 0.92, 1.0), float3(1.0, 0.80, 0.42), sunny);
    float3 ink = lerp(inkS, inkM, smoothstep(0.30, 0.36, lv));
    ink = lerp(ink, inkH, smoothstep(0.64, 0.70, lv));
    ink *= 0.80 + 0.35 * q1 + 0.9 * flash;
    col = lerp(col, ink, mfill);
    col += float3(0.45, 0.85, 1.0) * (mline * (0.45 + 1.2 * flash + 0.5 * q1) + mring2 * 0.30 * q1) * (1.0 - sunny);
    col = lerp(col, float3(0.06, 0.02, 0.04), mline * sunny * 0.85);
    col += float3(1.0, 0.75, 0.30) * (mring2 * (0.35 + 0.5 * q1) + mring3 * 0.25) * sunny * (1.0 - mfill);
    col = lerp(col, lerp(float3(0.03, 0.20, 0.12), float3(0.10, 0.55, 0.12), sunny), step(0.205, c.y));
    float2 rp = float2(c.x + c.y * 0.35, c.y);
    float rid = floor(rp.x * 90.0);
    float rain = step(frac(rp.x * 90.0), 0.14) * step(0.78, frac(rp.y * 2.5 + q11 * 2.6 + bc_hash(float2(rid, 1.0)) * 7.0));
    col = lerp(col, float3(0.55, 0.90, 1.0), rain * rainy * 0.65);
    ret = col;
}
"""
    comp = H_WORDS3 + """shader_body
{
""" + kpost(0.35, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + words_bar("8.0 + floor(q2 / 8.0) - 4.0 * floor(q2 / 32.0)", "-0.225", "0.92", "0.20", "float3(1.0, 1.0, 1.0)", barh="0.20", bara="0.80") + """    col *= 1.0 - 0.45 * dot(c, c);
""" + grade(1.2, 1.0) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 25 Y2K Industrial Meltdown
@preset("25 Y2K Industrial Meltdown", fx=dict(zoom=0.016, kick=0.03, spin=0.0, decay=0.90))
def p25():
    # fixes: the system messages used to print straight across the melting object; they now sit in a
    # blue-screen dialog bar that covers it. Lift: darker blue-steel plate so the phosphor reads, the
    # object leaves CRT burn-in trails (keyed echo, out for one phrase and in for the next), hazard
    # tape moved to the comp shader so it frames the picture and never smears into the trails.
    # 26 Nov evening review: the tech and the industrial kit are photographs now (monitor, video cassette,
    # floppy, mobile, pager, personal stereo, games console, cassette, beacon, hazard sign, cog, girder,
    # spanner, chain, cooling tower, hard hat: photo_tiles.py), shown as a phosphor print, one ink in three
    # strengths, still melting into each other.
    warp = H_HASH + H_PH_TECH + H_PH_TECH_SDF + H_PH_INK + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo(key=0.42) + """    float2 pg = frac(c * 6.0) - float2(0.5, 0.5);
    float rivet = smoothstep(0.06, 0.03, length(abs(pg) - float2(0.42, 0.42)));
    float3 col = float3(0.06, 0.08, 0.13) + float3(0.04, 0.05, 0.07) * tex2D(sampler_noise_lq, c * 2.0).x + float3(0.10, 0.12, 0.16) * rivet;
    col += float3(0.05, 0.07, 0.12) * step(max(abs(pg.x), abs(pg.y)), 0.485) * step(0.47, max(abs(pg.x), abs(pg.y)));
    float sz = 0.40 * (1.0 + 0.10 * q1);
    float2 sp = c / sz;
""" + phmorph("bc_ph_tech", "bc_ph_techd", "1.6", "0.0", 16) + """    float3 phos = lerp(float3(0.2, 1.0, 0.45), float3(1.0, 0.35, 0.10), step(0.5, frac(q10 * 0.5)));
    col = max(col, echo * 0.96);
    col = lerp(col, phos * 0.15, mglow * (1.0 - mfill) * 0.7);
    col = lerp(col, bc_phink(mtone, phos * 0.16, phos * 0.62, phos * 1.05 + float3(0.10, 0.10, 0.10)), mfill);
    col += phos * (mring2 * 0.6 + mring3 * 0.35);
    col = lerp(col, float3(1.0, 1.0, 1.0), mline * 0.5);
    ret = col;
}
"""
    comp = H_WORDS3 + H_HASH + """shader_body
{
    float trk = smoothstep(0.03, 0.0, abs(uv.y - frac(q11 * 0.13)));
    float glt = saturate((q6 - 1.15) * 2.0);
    float sl = floor(uv.y * 30.0 + floor(q11 * 14.0));
    float2 u2 = uv + float2(trk * 0.02 * sin(uv.y * 400.0) + (bc_hash(float2(sl, 2.0)) - 0.5) * 0.06 * glt * step(0.6, bc_hash(float2(sl, 5.0))), 0.0);
    float2 cdir = (u2 - float2(0.5, 0.5)) / (1.0 + 0.05 * q1);
    u2 = cdir + float2(0.5, 0.5);
    float ab = 0.003 + 0.015 * q1;
    float3 col;
    col.x = tex2D(sampler_main, u2 - cdir * ab).x;
    col.y = tex2D(sampler_main, u2).y;
    col.z = tex2D(sampler_main, u2 + cdir * ab).z;
    col += GetBlur2(uv) * 0.45;
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float stripes = step(0.5, frac((c.x - c.y) * 6.0 - q11 * 0.8));
    col = lerp(col, lerp(float3(0.03, 0.03, 0.03), float3(1.0, 0.80, 0.0), stripes), step(0.215, abs(c.y)));
    col += float3(0.08, 0.08, 0.08) * trk;
    col *= 0.86 + 0.14 * sin(uv.y * texsize.y * 1.6);
""" + words_bar("12.0 + floor(q2 / 8.0) - 4.0 * floor(q2 / 32.0)", "0.0", "0.95", "0.22", "float3(1.0, 1.0, 1.0)", on_from="5.5", barh="0.30", barcol="float3(0.03, 0.06, 0.62)", bara="0.94") + """    col *= 1.0 - 0.55 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# 26 Neo-Rave Ceili was reworked in the 26 Nov evening review (four scenes, photo props) and moved to
# build_presets9g.py.


# ================================================================= 27 Everything Melts
@preset("27 Everything Melts", fx=dict(modes=3))
def p27():
    # tune-up: tile grounds lifted from 12% to 20% ink, contour rings pulse with the kick, the picture
    # punches on the kick, and each phrase the 3x2 grid is either plain, mirrored four ways, or folded
    # into a six-fold kaleidoscope (no lettering in these atlases, so mirroring is safe).
    # 26 Nov evening review ("cool, but we need traced images"): every shape is a photograph now, sixteen
    # Good Room objects, sixteen pieces of Y2K and industrial kit (photo_tiles.py) and eight landmarks
    # (places.py: Poolbeg, St Canice's, Kilkenny Castle, Hook Head, Kilmogue dolmen, the Spire, the Cliffs of
    # Moher, a high cross), printed in three inks of the tile's neon and still melting through their distance
    # fields. snare: a scatter of tiles prints in negative for the hit. hats: the contour rings glint.
    from places import H_PHL, H_PHLSDF
    warp = H_HASH + H_PH_HOME + H_PH_TECH + H_PHL + H_PH_HOME_SDF + H_PH_TECH_SDF + H_PHLSDF + H_PH_INK + """float bc_anyd(float2 p, float idx, float cat)
{
    if (cat < 0.5) return bc_ph_homed(p, idx);
    if (cat < 1.5) return bc_ph_landsdf(p, idx - 8.0 * floor(idx / 8.0));
    return bc_ph_techd(p, idx);
}
float bc_anyt(float2 p, float idx, float cat)
{
    float v;
    if (cat < 0.5) v = bc_ph_home(p, idx);
    else if (cat < 1.5) v = bc_ph_land(p, idx - 8.0 * floor(idx / 8.0));
    else v = bc_ph_tech(p, idx);
    return v;
}
shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 g = (c + float2(0.5, 0.28125)) / float2(0.333334, 0.28125);
    float2 tid = floor(g);
    float2 tl = g - tid - float2(0.5, 0.5);
    float th = bc_hash(tid + float2(q12 * 13.0, 0.0));
    float cat = floor(frac(th + q10 * 0.37) * 2.999);
    float tsz = 0.85 * (1.0 + 0.08 * q1);
    float2 sp = tl * float2(1.185, 1.0) / tsz;
    float mP = 2.2;
    float tq = q11 + th * 7.0;
    float mn = floor(tq / mP);
    float mt = smoothstep(0.55, 1.0, frac(tq / mP));
    float mi0 = floor(15.999 * bc_hash(float2(mn, th * 91.0)));
    float mi1 = floor(15.999 * bc_hash(float2(mn + 1.0, th * 91.0)));
    float mwob = sin(3.14159 * mt);
    float2 mws = sp + 0.10 * mwob * float2(sin(sp.y * 5.0 + q11 * 2.3 + th * 6.0) + 0.5 * sin(sp.y * 11.0 - q11 * 3.1), cos(sp.x * 5.0 - q11 * 1.7) + 0.5 * cos(sp.x * 9.0 + q11 * 2.6));
    float md = lerp(bc_anyd(mws, mi0, cat), bc_anyd(mws, mi1, cat), mt);
    md += (tex2D(sampler_noise_lq, sp * 1.7 + float2(floor(q11 * 10.0) * 0.31, th)).x - 0.5) * 0.02;
    float aa = 0.02;
    float mfill = smoothstep(0.5 - aa, 0.5 + aa, md);
    float mline = smoothstep(aa * 2.0, 0.0, abs(md - 0.5));
    float mring = smoothstep(aa * 2.0, 0.0, abs(md - 0.38));
    float tA = bc_anyt(mws, mi0, cat);
    float tB = bc_anyt(mws, mi1, cat);
    float iA = step(0.12, tA) * (1.0 - mt);
    float iB = step(0.12, tB) * mt;
    float tone = (iA * saturate((tA - 0.25) / 0.75) + iB * saturate((tB - 0.25) / 0.75) + 0.0005) / (iA + iB + 0.001);
    float neg = step(0.80, bc_hash(tid + float2(q20 * 0.37, 4.0))) * step(0.5, q19);
    tone = lerp(tone, 1.0 - tone, neg);
    float hue = frac(th * 3.7 + q10 * 0.13);
    float3 neon = float3(0.5, 0.5, 0.5) + 0.5 * cos(6.28318 * (float3(0.0, 0.33, 0.67) + hue));
    float3 col = neon.yzx * 0.20;
    col = lerp(col, bc_phink(tone, neon * 0.12, neon * 0.85, lerp(neon, float3(1.0, 1.0, 1.0), 0.75)), mfill);
    col += neon * mring * (0.6 + 0.6 * q1 + 0.5 * q21);
    col = lerp(col, float3(1.0, 1.0, 1.0), mline * 0.8);
    float edge = smoothstep(0.485, 0.5, max(abs(tl.x), abs(tl.y)));
    col = lerp(col, float3(0.0, 0.0, 0.0), edge);
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.4, punch=0.05, modes=(0, 2, 3)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.4 * dot(c, c);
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

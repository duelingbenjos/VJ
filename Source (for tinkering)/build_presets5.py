"""Bog Couture Vol. 5 'Cross-Pollination' (presets 36+): the strongest ideas of Vols 1-4 bred with each other,
and built from the start on the multi-band signals (snare q19, hats q21, energy q22, drop q23/q24/q30, rush q25).

Screen units: c = (uv - 0.5) * aspect.xy runs -0.5..0.5 across and about -0.28..0.28 down on a 16:9 screen.
Rules that carry over: whole-screen changes only from q9/q10 or the drop (q23, q24, q30); snare, hat and rush
reactions stay local. No mirror modes on presets with lettering."""
from build_presets import H_ROT, H_HASH, H_HSV, H_CELTIC, H_KNOT, H_WORDS, H_SLOGANS, H_SLOGAN_LIST, COMP_POST, atlas_fn, write_preset
from build_presets3 import sdf_fn, morph
from photo_tiles import H_PH_HOME, H_PH_TECH, H_PH_HOME_SDF, H_PH_TECH_SDF, H_PH_INK
from photo_beasts import H_BEAST, beast_morph
from build_presets4 import amp_frame, amp_warp, amp_comp

# bc_signs.png (drawn by make_signs.swift): 2x2 cells of full-colour sign artwork with alpha.
# 0 speed roundel "200 BPM", 1 NO MINK roundel, 2 the mink (traced from a photograph) in its own greys, 3 NO MINK plate.
# projectM premultiplies the colour by alpha on load, so composite with: col = col * (1 - s.w) + s.xyz
H_SIGNS = """sampler sampler_fw_bc_signs;
float4 bc_sign(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / 2.0 + 0.001);
    return tex2D(sampler_fw_bc_signs, float2((idx - row * 2.0 + q.x) * 0.5, (row + q.y) * 0.5)) * inb;
}
"""

PRESETS = []


def preset(name, finish="full", amp=None, init=(), frame=()):
    def deco(fn):
        PRESETS.append((name, fn, finish, amp, list(init), list(frame)))
        return fn
    return deco


def comp_std(glow, vig=0.6):
    return """shader_body
{
""" + COMP_POST.replace("GLOW", "%.2f" % glow) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(c, c);
    ret = col;
}
""" % vig


# ================================================================= 36 Slogan Wormhole
# 01 Knotwork Wormhole x 33 Slogan Towers. A log-polar tunnel (rings keep their proportions at every depth,
# so lettering stays 4:1) whose rings alternate between slogans and knotwork, counter-rotating.
# kick: flight lurches, portal swells. snare: a random quarter of the slogan rings turn white.
# hats: the seams between rings glint. rush: rings spin faster. drop: flight reverses, palette jumps, shockwave.
@preset("36 Slogan Wormhole", finish="light", amp=dict(modes=(0,), echo=False, punch=0.05),
        init=["rsp=0;"], frame=["rsp=rsp+(0.04+0.45*rush+0.10*energy)*dt; q31=rsp;"])
def p36():
    # 26 Nov evening (the party's theme is a deck of cards): 52 pickup on the drop. The slogan rings burst into a deck
    # of real cards (bc_cards) that fly out of the tunnel and are dealt back face up, then turn back into the words.
    from cards import H_CARDS, H_PICKUP
    warp = H_SLOGANS + H_KNOT + H_HASH + H_HSV + H_CELTIC + H_ROT + H_CARDS + H_PICKUP + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ptd = -1.1542 * log(max(q23, 0.0001));
    float pvis = bc_pickvis(ptd);
    float2 p = c - float2(0.05 * sin(q11 * 0.37), 0.03 * cos(q11 * 0.29));
    float r = length(p) + 0.0001;
    float a = atan2(p.y, p.x) * 0.1591549 + 0.5;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float z = -log(r) * 2.55 + q4 * 0.45 * dirn;
    float ri = floor(z);
    float rf = frac(z);
    float isw = step(0.5, frac(ri * 0.5));
    float sdir = lerp(1.0, -1.0, step(0.5, frac(ri * 0.25)));
    float tw = a * 4.0 + q31 * sdir + ri * 0.37;
    float wrep = floor(tw) - 4.0 * floor(floor(tw) * 0.25);
    float widx = floor(ri * 0.5) * 3.0 + wrep * 5.0 + floor(q10 * 0.25);
    widx = widx - NSLOG * floor(widx / NSLOG);
    float wm = bc_slogans(float2(frac(tw) - 0.5, (rf - 0.5) * 1.12), widx) * isw * (1.0 - pvis);
    float kn = tex2D(sampler_fw_bc_knot, float2(a * 16.0 + q31 * sdir * 2.0, z)).x;
    float kk = kn * kn * (3.0 - 2.0 * kn);
    float hb = frac(q12 + q24 * 0.37 + floor(q10 / 16.0) * 0.21);
    float3 cw = bc_hsv(hb + ri * 0.07, 0.85, 1.0);
    float3 ck = bc_hsv(hb + 0.5, 0.9, 0.85);
    float sn = step(0.72, bc_hash(float2(ri, q20))) * q19;
    float3 col = lerp(ck * kk * 0.9, float3(0.03, 0.02, 0.07) + cw * 0.10 * sn, isw);
    col = lerp(col, lerp(cw, float3(1.0, 1.0, 1.0), sn), wm);
    float sep = smoothstep(0.06, 0.0, min(rf, 1.0 - rf));
    col += bc_hsv(hb + 0.25, 0.7, 1.0) * sep * (0.35 + 0.9 * q21);
    col *= smoothstep(0.03, 0.16, r);
    float pr = 0.075 * (1.0 + 0.25 * q1);
    col += bc_hsv(hb + 0.5, 0.6, 1.0) * smoothstep(pr * 2.2, pr * 0.6, r) * (0.5 + 0.5 * q22);
    float tri = bc_celtic(bc_rot(p, -q11 * 1.3 * dirn - q2 * 0.5) / (pr * 1.5), 0.0);
    col = lerp(col, float3(0.02, 0.01, 0.04), tri);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.04, 0.0, abs(r - (1.0 - q23) * 0.75)) * q23 * 1.5;
    float4 pk = bc_pickup(c, ptd, q24 * 1.37 + q12, float2(0.0, 0.0), float2(0.40, 0.21), 0.095, 0.0);
    col = lerp(col, pk.xyz, pk.w);
    ret = col;
}
"""
    return warp, comp_std(0.5)


# ================================================================= 37 Turbine Beasts
# 34 Turbine Mandala x 16 Puca Morph x 28 Saint of the Bog. The black / red / bone turbine becomes a full tunnel
# of counter-rotating rings, and the animals shapeshift in the hub.
# kick: rings lurch, beast swells. snare: a contour ring bursts out of the beast and some rings re-cut their teeth.
# hats: spokes flicker. drop: the whole print flips to its negative until the second flash after it, flow reverses.
@preset("37 Turbine Beasts", amp=dict(modes=(0, 3), echo=False, punch=0.06),
        init=["zd=0;"], frame=["zd=zd+(0.04+0.22*energy+0.5*flash)*dt*if(above(dcount*0.5-floor(dcount*0.5),0.4),-1,1); q31=zd;"])
def p37():
    # 26 Nov evening review: "needs real image traces", and the deck-of-cards theme. The beast in the hub is now the
    # sixteen photographed animals (photo_beasts.py) printed in bone, red and ink; about half the rings carry the
    # four suits (bc_sdf_cards) instead of teeth, hearts and diamonds in red, spades and clubs in ink, turning with
    # their ring; a snare flips one suit ring's colours.
    warp = H_ROT + H_HASH + H_HSV + H_BEAST + sdf_fn("cards") + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x) * 0.1591549;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float z = -log(r) * 5.0 + q31;
    float ri = floor(z);
    float rf = frac(z);
    float band = step(0.14, rf) * step(rf, 0.86);
    float segs = 6.0 + floor(bc_hash(float2(ri, 1.7)) * 5.0) * 2.0;
    float rsp = (0.25 + 0.5 * bc_hash(float2(ri, 5.1))) * lerp(1.0, -1.0, step(0.5, frac(ri * 0.5))) * dirn;
    float reroll = floor(q2 / 4.0) + step(0.6, bc_hash(float2(ri, q20))) * q20;
    float pat = step(0.35 + 0.3 * bc_hash(float2(ri, reroll)), frac(a * segs + q4 * rsp));
    float isred = step(0.66, bc_hash(float2(ri, 9.3)));
    float3 bone = float3(0.95, 0.93, 0.88);
    float3 red = float3(0.88, 0.06, 0.08);
    float3 ink = float3(0.02, 0.015, 0.015);
    float3 col = lerp(ink, lerp(bone, red, isred), band * pat);
    col = lerp(col, red * 0.8, band * (1.0 - pat) * (1.0 - isred) * step(0.8, bc_hash(float2(ri, 3.3))));
    col += bone * step(abs(frac(a * 24.0 + q11 * 0.1 * dirn) - 0.5), 0.04) * (1.0 - band) * (0.15 + 0.85 * q21);
    float sring = step(0.45, bc_hash(float2(ri, 4.4))) * step(0.08, rf) * step(rf, 0.92);
    float sx = a * 28.0 + q4 * rsp * 2.0;
    float sk = floor(sx);
    float suit = sk - 4.0 * floor(sk / 4.0);
    float ssel = step(0.5, bc_hash(float2(ri, q20)));
    float sg = smoothstep(0.46, 0.54, bc_cards(float2((frac(sx) - 0.5) * 31.4159 / 28.0, rf - 0.5) / 0.92, suit));
    float3 sbg = lerp(bone, red, isred);
    float3 sfg = lerp(lerp(ink, red, step(0.5, suit) * step(suit, 2.5)), bone, isred * step(0.5, suit) * step(suit, 2.5));
    float3 sui = lerp(sbg, lerp(sfg, lerp(float3(1.0, 0.85, 0.3), ink, isred), ssel * q19), sg);
    col = lerp(col, sui, sring);
    float disc = step(r, 0.165);
    col = lerp(col, ink, disc);
    col += red * smoothstep(0.010, 0.0, abs(r - 0.170));
    float sz = 0.27 * (1.0 + 0.10 * q1);
    float2 sp = c / sz;
""" + beast_morph("2.0") + """    float3 body = lerp(lerp(red, ink, mpr.z), bone, mpr.y);
    col = lerp(col, body, mpr.x * disc);
    col = lerp(col, bone, mline * disc * 0.8);
    col += red * (mring2 + mring3) * disc * (1.0 - mfill);
    col += bone * smoothstep(aa * 3.0, 0.0, abs(md - (0.15 + 0.35 * q19))) * q19 * disc * (1.0 - mfill);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, step(q30, 1.5));
    ret = col;
}
"""
    return warp, comp_std(0.4)


# ================================================================= 38 Hazard Halo
# 20 Gabba Gaeilge x 28 Saint of the Bog x 32 Slogan Stack. A sunburst of hazard-yellow wedges with chevrons
# running outward, a black tape band across the middle and one enormous slogan slammed onto it.
# kick: slogan and band punch. snare: red and cyan ghost copies jump out of the slogan. rush: chevrons race.
# strobe: new slogan every second flash. drop: negative print until the second flash after it, sunburst reverses.
@preset("38 Hazard Halo", amp=dict(modes=(0,), echo=False, punch=0.04),
        init=["chv=0;"], frame=["chv=chv+(0.25+1.6*rush+0.6*energy+1.2*flash)*dt; q31=chv;"])
def p38():
    warp = H_SLOGANS + H_HASH + H_HSV + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x) * 0.1591549;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float wk = a * 14.0 + q4 * 0.30 * dirn;
    float wedge = step(0.5, frac(wk));
    float chev = step(0.5, frac(r * 11.0 - q31 + abs(frac(wk * 2.0) - 0.5) * 0.9));
    float3 yel = float3(1.0, 0.82, 0.05);
    float3 ink = float3(0.03, 0.03, 0.03);
    float3 col = lerp(ink, yel * (0.55 + 0.45 * chev), wedge);
    col = lerp(col, float3(0.85, 0.07, 0.06), (1.0 - wedge) * step(0.86, frac(r * 11.0 - q31 * 0.5)));
    float bh = 0.085 * (1.0 + 0.10 * q1);
    float inband = step(abs(c.y), bh);
    float sy = lerp(-1.0, 1.0, step(0.0, c.y));
    float tape = step(abs(abs(c.y) - bh - 0.016), 0.016);
    float diag = step(0.5, frac((c.x + abs(c.y)) * 14.0 - q11 * 0.5 * sy));
    col = lerp(col, ink, inband);
    col = lerp(col, lerp(ink, yel, diag), tape);
    float wi = floor(q10 * 0.5) * 7.0;
    wi = wi - NSLOG * floor(wi / NSLOG);
    float2 ws = float2(0.92, 0.23) * (1.0 + 0.07 * q1);
    float gx = 0.004 + 0.030 * q19 + 0.015 * q25;
    float w0 = bc_slogans(c / ws, wi);
    float wl = bc_slogans((c + float2(gx, 0.0)) / ws, wi);
    float wr = bc_slogans((c - float2(gx, 0.0)) / ws, wi);
    col = lerp(col, float3(0.95, 0.08, 0.10), wl * inband);
    col = lerp(col, float3(0.05, 0.85, 0.95), wr * inband);
    col = lerp(col, float3(1.0, 1.0, 1.0), w0);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, step(q30, 1.5));
    ret = col;
}
"""
    return warp, comp_std(0.35, 0.5)


# ================================================================= 39 Slogan Meltdown
# 35 Liquid Mosh x 20 Gabba Gaeilge. Three rows of slogans are printed crisp, one row per flash, and melt as
# liquid in between (the newest row is held crisp until the next flash). kick: the liquid jolts. snare: an animal or Celtic symbol is stamped somewhere at random and
# melts with the rest. hats: finer, faster ripples. drop: every row reprints at once, the drip reverses, new inks.
@preset("39 Slogan Meltdown", finish="light", amp=dict(modes=(0,), echo=False, punch=0.04))
def p39():
    # 26 Nov evening review: the snare stamps a Celtic symbol or one of the animals cut out of photographs
    # (photo_beasts.py), no longer the drawn ones.
    warp = H_SLOGANS + H_HASH + H_HSV + sdf_fn("celtic") + H_BEAST + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 fn = tex2D(sampler_noise_hq, uv * 0.45 + float2(q11 * 0.012, -q11 * 0.008)).xy - float2(0.5, 0.5);
    float grav = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float flow = 0.0012 + 0.0016 * q22 + 0.0020 * q21 + 0.0040 * q1;
    float3 prev = tex2D(sampler_main, uv - fn * flow - float2(0.0, (0.0004 + 0.0008 * q22) * grav)).xyz;
    float hb = frac(q12 + q24 * 0.31);
    float3 inkA = bc_hsv(hb, 0.9, 1.0);
    float3 inkB = bc_hsv(hb + 0.5, 0.85, 0.95);
    float ry = (c.y + 0.28125) / 0.1875;
    float rj = floor(ry);
    float par = step(0.5, frac(rj * 0.5));
    float widx = floor(bc_hash(float2(floor(q10 / 3.0), rj)) * (NSLOG - 0.01));
    float wm = bc_slogans(float2(frac(c.x / 0.75 + bc_hash(float2(rj, floor(q10 / 3.0)))) - 0.5, (frac(ry) - 0.5) * 1.05), widx);
    float3 paint = lerp(lerp(inkB * 0.22, inkA * 0.16, par), lerp(inkA, float3(1.0, 1.0, 1.0), par), wm);
    float hitrow = step(abs(rj - (q10 - 3.0 * floor(q10 / 3.0))), 0.5);
    float3 col = lerp(prev, paint, saturate(hitrow * (0.05 + 0.9 * step(0.3, q9)) + 0.92 * step(0.9, q23)));
    float2 sc = float2(q27 - 0.5, frac(q27 * 7.31) - 0.5) * float2(0.70, 0.34);
    float spk = floor(frac(q27 * 13.7) * 15.99);
    float sd = lerp(bc_celtic((c - sc) / 0.24, spk - 7.0 * floor(spk / 7.0)), bc_bsdf((c - sc) / 0.24, spk), step(6.5, spk));
    float son = step(0.6, q19);
    col = lerp(col, float3(1.0, 1.0, 1.0), smoothstep(0.48, 0.52, sd) * son);
    col = lerp(col, inkB, smoothstep(0.06, 0.0, abs(sd - 0.44)) * son);
    ret = col;
}
"""
    return warp, comp_std(0.35, 0.4)


# ================================================================= 40 Stack Canyon
# 32 Slogan Stack x 26 Neo-Rave Ceili x 06 Runway. A corridor in perspective: both walls are stacks of
# slogans (three rows a side) that read the right way round on either side, the floor is op-art checks, the ceiling knotwork, and
# there is a light at the end. kick: you lurch forward. snare: random wall rows flash white. hats: the floor
# seams glint. rush: the corridor rolls and speeds up. drop: you fly backwards, new inks, a white wave runs past.
@preset("40 Stack Canyon", finish="light", amp=dict(modes=(0,), echo=False, punch=0.05),
        init=["trv=0;"],
        frame=["trv=trv+(0.25+0.5*energy+1.2*rush+1.5*flash)*dt*if(above(dcount*0.5-floor(dcount*0.5),0.4),-1,1); q31=trv;"])
def p40():
    warp = H_SLOGANS + H_KNOT + H_HASH + H_HSV + H_ROT + """shader_body
{
    float2 c = bc_rot((uv - float2(0.5, 0.5)) * aspect.xy, 0.10 * sin(q11 * 0.5) * (0.3 + q25));
    float2 p = c - float2(0.10 * sin(q11 * 0.23), -0.02);
    float ax = abs(p.x) / 0.20;
    float ay = abs(p.y) / 0.11;
    float iswall = step(ay, ax);
    float zd = 1.0 / max(max(ax, ay), 0.0001);
    float side = lerp(-1.0, 1.0, step(0.0, p.x));
    float hb = frac(q12 + q24 * 0.33);
    float yw = p.y * zd / 0.11;
    float rowv = (yw + 1.0) * 1.5;
    float rowi = floor(rowv);
    float u = -side * (zd / 0.30 + q31);
    float widx = floor(u) * 3.0 + rowi * 5.0 + side * 2.0 + 32.0;
    widx = widx - NSLOG * floor(widx / NSLOG);
    float wm = bc_slogans(float2(frac(u) - 0.5, (frac(rowv) - 0.5) * 1.05), widx);
    float sn = step(0.7, bc_hash(float2(rowi + side * 4.0, q20))) * q19;
    float3 rowc = bc_hsv(hb + rowi * 0.11 + side * 0.04, 0.85, 1.0);
    float3 wall = lerp(float3(0.02, 0.02, 0.07), lerp(rowc, float3(1.0, 1.0, 1.0), sn), wm);
    wall += rowc * smoothstep(0.08, 0.0, min(frac(rowv), 1.0 - frac(rowv))) * 0.5;
    float xf = p.x * zd / 0.20;
    float fz = zd / 0.30 + q31;
    float chk = abs(step(0.5, frac(xf * 2.0)) - step(0.5, frac(fz * 2.0)));
    float seam = smoothstep(0.06, 0.0, min(abs(frac(xf * 2.0) - 0.5), abs(frac(fz * 2.0) - 0.5)));
    float3 flr = lerp(float3(0.02, 0.02, 0.05), bc_hsv(hb + 0.5, 0.9, 0.9), chk) + float3(1.0, 1.0, 1.0) * seam * q21;
    float kn = tex2D(sampler_fw_bc_knot, float2(xf * 1.5, fz * 1.5)).x;
    float3 cel = bc_hsv(hb + 0.25, 0.8, 0.7) * kn * kn;
    float3 col = lerp(lerp(cel, flr, step(0.0, p.y)), wall, iswall);
    col *= saturate(1.5 / zd);
    col += bc_hsv(hb + 0.1, 0.5, 1.0) * smoothstep(0.20, 0.0, length(p)) * (0.6 + 0.6 * q1);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.5, 0.0, abs(zd - (1.0 - q23) * 7.0)) * q23;
    ret = col;
}
"""
    return warp, comp_std(0.5, 0.5)


# ================================================================= 41 Puca Stampede
# 16 Puca Morph x 26 Neo-Rave Ceili x 31 Mirror Beasts. Rings of five animals fly out of an op-art tunnel at you,
# three rings at a time, each animal shapeshifting as it comes.
# kick: the stampede lurches forward. snare: one ring's outlines go white. hats: outlines sparkle.
# rush: the rings wheel faster. drop: new inks and the whole herd jumps a third of the way forward.
@preset("41 Puca Stampede", finish="light", amp=dict(modes=(0, 2, 3), decay=0.86, zoom=0.012, spin=0.004, hue=0.08),
        init=["stp=0; whl=0;"],
        frame=["stp=stp+(0.10+0.25*energy+0.9*flash)*dt; whl=whl+(0.02+0.25*rush)*dt; q31=stp+dcount*0.37; q32=whl;"])
def p41():
    # 26 Nov evening review: "needs new traced images - I love this, it's mental". The herd is now the sixteen
    # animals cut out of photographs (photo_beasts.py): each one printed in its ring's ink by its own tones (shadow,
    # ink, white highlights) inside the neon outlines, still shapeshifting as it comes.
    warp = H_HASH + H_HSV + H_BEAST + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float hb = frac(q12 + q24 * 0.29);
    float op = abs(step(0.5, frac(a * 8.0 - q32 * 0.5)) - step(0.5, frac(-log(r) * 1.6 + q4 * 0.3)));
    float3 col = lerp(float3(0.02, 0.02, 0.05), bc_hsv(hb + 0.5, 0.85, 0.40), op) * smoothstep(0.02, 0.30, r);
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float ph = frac(q31 + fi * 0.3333);
        float gen = floor(q31 + fi * 0.3333);
        float sc = 0.05 + ph * ph * 0.55;
        float seg = (frac((a + fi * 0.37 + q32 * (fi - 1.0)) * 5.0) - 0.5) * 1.2566;
        float2 lp = float2(r * sin(seg), 0.02 + ph * ph * 0.42 - r * cos(seg)) / sc;
        float i0 = floor(bc_hash(float2(gen, fi)) * 15.99);
        float i1 = floor(bc_hash(float2(gen, fi + 7.0)) * 15.99);
        float mx = smoothstep(0.35, 0.65, ph);
        float d = lerp(bc_bsdf(lp, i0), bc_bsdf(lp, i1), mx);
        float aa = 0.004 / sc + 0.004;
        float al = smoothstep(0.0, 0.12, ph) * smoothstep(1.0, 0.82, ph);
        float3 ink = bc_hsv(hb + fi * 0.33, 0.9, 1.0);
        float hitl = step(abs(fi - floor(q27 * 2.99)), 0.5) * q19;
        float lin = smoothstep(aa * 2.5, 0.0, abs(d - 0.5)) + 0.6 * smoothstep(aa * 2.5, 0.0, abs(d - 0.38));
        float fil = smoothstep(0.5 - aa, 0.5 + aa, d);
        float3 pr = bc_bprint(max(lerp(bc_btone(lp, i0), bc_btone(lp, i1), mx), 0.16));
        float3 body = lerp(lerp(ink * 0.55, ink * 0.10, pr.z), lerp(ink, float3(1.0, 1.0, 1.0), 0.55), pr.y);
        col = lerp(col, body, fil * al);
        col += lerp(ink, float3(1.0, 1.0, 1.0), hitl) * lin * al * (1.0 + 0.8 * q21 * step(0.6, bc_hash(float2(floor(seg * 30.0), q28))));
        fi += 1.0;
    }
    ret = col;
}
"""
    return warp, comp_std(0.6, 0.5)


# ================================================================= 42 Hex Marquee
# 17 Giants Causeway Soundsystem x 29 Pixel Riot x 32 Slogan Stack. The basalt columns become an LED wall of
# hexagonal pixels: a giant slogan scrolls across the middle, written in lit hexagons, with rings of the second
# ink rolling out above and below it. kick: lit pixels swell. snare: a scatter of pixels flashes white.
# hats: pixel rims glint. rush: the marquee races. drop: the whole wall lights with a ring running out, then a
# new slogan in new inks (the wall-of-light ends on the second flash after the drop).
@preset("42 Hex Marquee", finish="light", amp=dict(modes=(0,), echo=False, punch=0.05),
        init=["mq=0;"], frame=["mq=mq+(0.14+0.22*energy+0.9*rush+0.5*flash)*dt; q31=mq;"])
def p42():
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
    warp = H_SLOGANS + H_HASH + H_HSV + H_ROT + hexf + """shader_body
{
    float2 c = bc_rot((uv - float2(0.5, 0.5)) * aspect.xy, 0.06 * sin(q11 * 0.31));
    float4 hx = bc_hexc(c * 46.0);
    float2 id = hx.zw / 46.0;
    float u = (id.x + q31) / 3.2;
    float widx = floor(u) * 3.0 + q24 * 5.0 + floor(q10 / 8.0);
    widx = widx - NSLOG * floor(widx / NSLOG);
    float burst = step(q30, 1.5);
    float lit = max(step(0.5, bc_slogans(float2(frac(u) - 0.5, id.y / 0.80), widx)), burst);
    float rid = length(id);
    float wave = sin(rid * 26.0 - q4 * 8.0) * 0.5 + 0.5;
    float band = step(abs(id.y), 0.20);
    float hb = frac(q12 + q24 * 0.37);
    float3 inkA = bc_hsv(hb, 0.85, 1.0);
    float3 inkB = bc_hsv(hb + 0.45, 0.9, 1.0);
    float d = bc_hexd(hx.xy);
    float sz = 0.36 + 0.10 * q1 * lit;
    float face = smoothstep(sz + 0.02, sz - 0.02, d);
    float3 cell = lerp(inkB * wave * wave * (0.25 + 0.45 * q22) * (1.0 - band) + inkA * 0.05 * band, inkA * (1.25 - d * 1.2), lit);
    cell = lerp(cell, float3(1.0, 1.0, 1.0), step(0.93, bc_hash(hx.zw + float2(q20, 1.0))) * q19);
    cell += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(d - sz + 0.04)) * step(0.9, bc_hash(hx.zw + float2(3.0, q28))) * q21;
    float3 col = cell * face;
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.03, 0.0, abs(rid - (1.0 - q23) * 0.7)) * q23 * face;
    ret = col;
}
"""
    return warp, comp_std(0.55, 0.5)


# ================================================================= 43 Tile Riot
# 27 Everything Melts x 22 The Good Room x 25 Y2K Industrial Meltdown. A sheet of tiles, each melting between a
# Good Room object and a piece of Y2K tech, in three inks. kick: alternate tiles bounce. snare: a scatter of
# tiles swaps ground and shape colour for the length of the hit. hats: outlines brighten. rush: tiles rock.
# drop: the sheet re-cuts itself (3x2, 6x4 or 9x6 tiles) in new inks. Breakdowns dim the grounds, not the shapes.
# 26 Nov evening review ("needs traced images if possible - expand the library"): every object is a photograph
# now (sixteen Good Room objects, sixteen pieces of tech and industrial kit: photo_tiles.py), printed in three
# inks, and each tile deals itself a new pair every eight flashes, so the whole library comes round.
@preset("43 Tile Riot", amp=dict(modes=(0, 1, 2), echo=False, punch=0.05))
def p43():
    warp = H_HASH + H_HSV + H_ROT + H_PH_HOME + H_PH_TECH + H_PH_HOME_SDF + H_PH_TECH_SDF + H_PH_INK + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float lv = q24 + floor(q10 / 16.0);
    float cut = 1.0 + lv - 3.0 * floor(lv / 3.0);
    float2 g = float2(c.x + 0.5, (c.y + 0.28125) / 0.5625) * float2(3.0 * cut, 2.0 * cut);
    float2 id = floor(g);
    float2 f = frac(g) - float2(0.5, 0.5);
    float h1 = bc_hash(id + float2(cut * 7.0, q24));
    float h2 = bc_hash(id + float2(3.3, cut));
    float deal = floor(q10 / 8.0);
    float o1 = floor(bc_hash(id + float2(deal * 1.7, 5.0 + q12)) * 15.99);
    float o2 = floor(bc_hash(id + float2(deal * 2.3, 8.0 + q12)) * 15.99);
    float par = step(0.5, frac((id.x + id.y) * 0.5));
    float bnc = 1.0 + 0.14 * q1 * lerp(par, 1.0 - par, step(0.5, frac(q2 * 0.5)));
    float2 lp = bc_rot(float2(f.x * 1.185, f.y), (h2 - 0.5) * 0.5 * q25 * sin(q11 * 9.0 + h1 * 6.28)) / (0.80 * bnc);
    float mt = 0.5 + 0.5 * sin(q11 * 0.8 + h1 * 6.28);
    mt = mt * mt * (3.0 - 2.0 * mt);
    float d = lerp(bc_ph_homed(lp, o1), bc_ph_techd(lp, o2), mt);
    float tA = bc_ph_home(lp, o1);
    float tB = bc_ph_tech(lp, o2);
    float iA = step(0.12, tA) * (1.0 - mt);
    float iB = step(0.12, tB) * mt;
    float tone = (iA * saturate((tA - 0.25) / 0.75) + iB * saturate((tB - 0.25) / 0.75) + 0.0005) / (iA + iB + 0.001);
    float aa = 0.012 * cut;
    float fill = smoothstep(0.5 - aa, 0.5 + aa, d);
    float edge = smoothstep(aa * 2.5, 0.0, abs(d - 0.5));
    float hb = frac(q12 + q24 * 0.29);
    float pk = floor(h1 * 2.99);
    float3 k0 = bc_hsv(hb + pk * 0.33, 0.85, 0.95);
    float3 k1 = bc_hsv(hb + pk * 0.33 + 0.5, 0.9, 1.0);
    float flip = step(0.85, bc_hash(id + float2(q20, 9.0))) * step(0.5, q19);
    float3 shape = bc_phink(tone, k1 * 0.14, k1, lerp(k1, float3(1.0, 1.0, 1.0), 0.70));
    float3 col = lerp(lerp(k0 * (0.10 + 0.55 * q22), k1, flip), lerp(shape, bc_phink(tone, float3(0.03, 0.02, 0.05), k0 * 0.5, k0), flip), fill);
    col = lerp(col, float3(1.0, 1.0, 1.0), edge * (0.35 + 0.65 * q21));
    col = lerp(col, float3(0.02, 0.02, 0.03), smoothstep(0.47, 0.49, max(abs(f.x), abs(f.y))));
    ret = col;
}
"""
    return warp, comp_std(0.4, 0.5)


# ================================================================= 44 N17 Night Drive
# A new idea, not a cross: the outrun night road, relocated. Yellow dashed edge lines, cat's-eyes, poles and
# wires at the roadside, a striped sun, landmarks sliding along the horizon, a neon grid where the bog should be,
# and speed-limit signs coming up at the roadside: 200 BPM.
# kick: you surge forward, the sun swells. snare: road lines and a ring round the sign flash. hats: cat's-eyes and stars.
# rush: the road swings harder. drop: new colours for the whole night.
@preset("44 N17 Night Drive", finish="light", amp=dict(modes=(0,), echo=False, punch=0.04),
        init=["rd=0;"], frame=["rd=rd+(0.35+0.9*energy+1.6*flash+0.8*rush)*dt; q31=rd;"])
def p44():
    # 26 Nov evening review ("traced images"): the landmarks on the horizon are cut out of real photographs
    # (places.py) and catch the sunset on their sunward side instead of being flat cut-outs.
    from places import H_PHL, H_PHLSDF
    warp = H_SIGNS + H_HASH + H_HSV + H_PHL + H_PHLSDF + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float bend = (0.10 * sin(q11 * 0.21) + 0.05 * sin(q11 * 0.53)) * (1.0 + 0.8 * q25);
    float py = c.y + 0.03;
    float hb = frac(q12 + q24 * 0.41);
    float sk = saturate(-py / 0.26);
    float3 col = lerp(bc_hsv(hb + 0.05, 0.85, 0.80), float3(0.03, 0.01, 0.10), sqrt(sk));
    col += float3(1.0, 1.0, 1.0) * step(0.9985, bc_hash(floor(c * 260.0))) * sk * (0.4 + 0.9 * q21);
    float2 mnp = c - float2(0.34 - bend * 0.3, -0.205);
    float mnv = bc_ph_land(mnp / 0.085, 11.0);
    col += bc_hsv(hb + 0.55, 0.35, 1.0) * smoothstep(0.075, 0.035, length(mnp)) * 0.25;
    col = lerp(col, lerp(bc_hsv(hb + 0.55, 0.25, 0.55), float3(1.0, 0.97, 0.92), saturate((mnv - 0.25) / 0.75)), smoothstep(0.10, 0.18, mnv));
    float2 sp = c - float2(-bend * 0.6, -0.115);
    float sr = 0.13 * (1.0 + 0.06 * q1);
    float sun = smoothstep(sr, sr - 0.004, length(sp)) * step(frac(sp.y * 55.0 - q11 * 0.5), 0.65 - 0.3 * sp.y / sr);
    col = lerp(col, lerp(bc_hsv(hb + 0.12, 0.9, 1.0), bc_hsv(hb + 0.95, 0.9, 1.0), saturate(sp.y / sr * 0.5 + 0.5)), sun);
    float lph = q31 * 0.012 + 0.3;
    float2 lq1 = (c - float2((frac(lph) - 0.5) * 1.6 - bend, -0.105)) / 0.17;
    float2 lq2 = (c - float2((frac(lph + 0.5) - 0.5) * 1.6 - bend, -0.085)) / 0.11;
    float li1 = floor(lph) - 8.0 * floor(floor(lph) / 8.0);
    float li2 = floor(lph + 3.5) - 8.0 * floor(floor(lph + 3.5) / 8.0);
    float ld = bc_ph_landsdf(lq1, li1);
    float ld2 = bc_ph_landsdf(lq2, li2);
    float lv1 = bc_ph_land(lq1, li1);
    float lv2 = bc_ph_land(lq2, li2);
    float lm1 = smoothstep(0.48, 0.52, ld);
    float lm2 = smoothstep(0.48, 0.52, ld2);
    float lm = max(lm1, lm2);
    float lt = lerp(saturate((lv2 - 0.25) / 0.75) * step(0.15, lv2), saturate((lv1 - 0.25) / 0.75) * step(0.15, lv1), lm1);
    float lit = saturate(1.0 - length(c - float2(-bend * 0.6, -0.115)) * 2.2);
    col = lerp(col, float3(0.02, 0.01, 0.05) + bc_hsv(hb + 0.05, 0.75, 1.0) * lt * lt * (0.16 + 0.30 * lit) * (1.0 + 0.5 * q1), lm);
    col += bc_hsv(hb + 0.5, 0.7, 1.0) * (smoothstep(0.05, 0.0, abs(ld - 0.5)) + smoothstep(0.05, 0.0, abs(ld2 - 0.5))) * 0.5;
    float gy = max(py, 0.0005);
    float cxr = c.x + bend * 0.6 * (1.0 - saturate(gy * 5.0));
    float wx = cxr / gy;
    float zt = 0.09 / gy + q31;
    float road = step(abs(wx), 1.0);
    float3 gnd = lerp(float3(0.01, 0.03, 0.03), bc_hsv(hb + 0.45, 0.9, 1.0) * (0.5 + 0.5 * q22), smoothstep(0.05, 0.0, min(abs(frac(wx * 0.7) - 0.5), abs(frac(zt * 0.7) - 0.5))) * (1.0 + 0.8 * q9));
    gnd = lerp(gnd, float3(0.05, 0.05, 0.07), road);
    gnd = lerp(gnd, float3(1.0, 1.0, 1.0), step(abs(wx), 0.035) * step(frac(zt * 1.2), 0.5));
    gnd = lerp(gnd, lerp(float3(1.0, 0.82, 0.05), float3(1.0, 1.0, 1.0), q19), step(abs(abs(wx) - 0.86), 0.03) * step(frac(zt * 2.4), 0.6));
    gnd += float3(1.0, 0.85, 0.5) * step(abs(wx), 0.022) * step(abs(frac(zt * 1.2) - 0.75), 0.05) * (0.5 + 1.5 * q21);
    gnd = lerp(bc_hsv(hb + 0.05, 0.85, 0.80), gnd, saturate(gy * 9.0));
    col = lerp(col, gnd, step(0.0, py));
    float zk = 0.1125 / max(abs(cxr), 0.0005);
    float pf = frac(zk + q31);
    float top = (-0.16 + 0.03 * sin(3.14159 * pf) + 0.012 * q3 * sin(pf * 6.2832 + q11 * 9.0)) / zk;
    float vis = step(zk, 6.0);
    col = lerp(col, float3(0.02, 0.01, 0.04), step(pf, 0.012) * step(-0.17 / zk, py) * step(py, 0.09 / zk) * vis);
    col += bc_hsv(hb + 0.5, 0.6, 1.0) * smoothstep(0.004 / zk + 0.001, 0.0, abs(py - top)) * vis * 0.8;
    float sgo = q31 * 0.11;
    float zs = 0.36 + 5.0 * (1.0 - frac(sgo));
    float side = lerp(-1.0, 1.0, step(0.5, frac(floor(sgo) * 0.5)));
    float2 sc = float2(side * 0.1305 / zs - bend * 0.6 * (1.0 - saturate(0.45 / zs)), -0.09 / zs - 0.03);
    float2 bp = (c - sc) / (0.117 / zs);
    float fadein = saturate((5.0 - zs) / 1.5);
    col = lerp(col, float3(0.25, 0.26, 0.30), step(abs(c.x - sc.x), 0.006 / zs) * step(sc.y, c.y) * step(c.y, 0.09 / zs - 0.03) * fadein);
    col += bc_hsv(hb + 0.05, 0.6, 1.0) * q9 * 0.30 * smoothstep(0.30, 0.0, abs(py));
    col += float3(1.0, 0.97, 0.9) * q23 * smoothstep(0.45, 0.0, length(c - float2(-bend * 0.6, -0.03)));
    float4 sg = bc_sign(bp, 0.0);
    col = col * (1.0 - sg.w * fadein) + sg.xyz * fadein;
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.05, 0.0, abs(length(bp) - 0.48)) * q19 * fadein;
    ret = col;
}
"""
    return warp, comp_std(0.5, 0.4)


# ================================================================= 45 Ogham Matrix
# The digital rain, but the falling characters are ogham: a stem line down every column with one to five
# strokes to the right, the left, across, or as notches. A slogan three screens wide drifts through the rain,
# written in the glyphs that are held lit. kick: the rain lurches. snare: three rows flash white. hats: the
# heads of the streams sparkle. drop: new ink.
@preset("45 Ogham Matrix", finish="light", amp=dict(modes=(0,), echo=False, punch=0.04),
        init=["fl=0;"], frame=["fl=fl+(0.35+0.9*energy+1.2*flash)*dt; q31=fl;"])
def p45():
    warp = H_SLOGANS + H_HASH + H_HSV + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 g = float2((c.x + 0.5) * 44.0, (c.y + 0.28125) * 25.9);
    float2 id = floor(g);
    float2 f = frac(g);
    float hc = bc_hash(float2(id.x, 7.7));
    float tr = frac(q31 * (0.35 + 0.9 * hc) + hc * 9.0 - id.y * 0.045);
    float gh = bc_hash(id + float2(floor(q31 * 1.5 + bc_hash(id) * 8.0), 3.0));
    float grp = floor(gh * 3.99);
    float cnt = 1.0 + floor(frac(gh * 7.13) * 4.99);
    float fx = f.x - 0.5;
    float fy = frac(f.y * 5.0) - 0.5;
    float bar = step(0.0, fx) * step(fx, 0.38) * step(abs(fy), 0.22) * step(grp, 0.5);
    bar += step(fx, 0.0) * step(-0.38, fx) * step(abs(fy), 0.22) * step(0.5, grp) * step(grp, 1.5);
    bar += step(abs(fx), 0.38) * step(abs(fy - fx * 0.7), 0.22) * step(1.5, grp) * step(grp, 2.5);
    bar += step(abs(fx), 0.14) * step(abs(fy), 0.20) * step(2.5, grp);
    float gl = saturate(bar * step(floor(f.y * 5.0), cnt - 0.5) + step(abs(fx), 0.08));
    float2 cc = (id + float2(0.5, 0.5)) / float2(44.0, 25.9) - float2(0.5, 0.28125);
    float u = (cc.x + q11 * 0.07) / 3.0;
    float si = floor(u) * 5.0 + q24 * 3.0;
    float held = step(0.5, bc_slogans(float2(frac(u) - 0.5, cc.y / 0.75), si - NSLOG * floor(si / NSLOG)));
    float hb = frac(0.38 + q24 * 0.29);
    float3 ink = bc_hsv(hb, 0.85, 1.0);
    float3 col = ink * gl * (0.10 + 1.1 * tr * tr) * (1.0 + 1.4 * q9) * (1.0 - held) + ink * (0.03 + 0.22 * q9);
    col += float3(1.0, 1.0, 1.0) * gl * step(0.955, tr) * (0.7 + 0.8 * q21);
    col += bc_hsv(hb + 0.45, 0.7, 1.0) * gl * held * (1.0 + 0.5 * q9);
    col = lerp(col, lerp(ink, float3(1.0, 1.0, 1.0), 0.45) * gl, step(q30, 1.5));
    col = lerp(col, float3(1.0, 1.0, 1.0) * gl, step(abs(id.y - floor(q27 * 24.0)), 1.5) * q19);
    ret = col;
}
"""
    return warp, comp_std(0.6, 0.4)


# ================================================================= 46 Bogtext P303
# A teletext page. Slogans scroll through in chunky mosaic blocks, coloured in vertical teletext stripes; below it a live
# three-band level meter (kick band, mids, highs) drawn in blocks; a blue header with a seven-segment page number
# that goes up by one on every drop and a beat counter; the four coloured buttons along the bottom.
# strobe: the line re-types itself from the left. snare: a scatter of blocks glitch to white. hats: static specks.
# rush: rows of the slogan slip sideways.
@preset("46 Errortext P303", finish="light", amp=dict(modes=(0,), echo=False, punch=0.03))
def p46():
    seg = """float bc_is(float d, float k)
{
    return step(abs(d - k), 0.5);
}
float bc_hb(float2 p, float y0)
{
    return step(0.2, p.x) * step(p.x, 0.8) * step(abs(p.y - y0), 0.07);
}
float bc_vb(float2 p, float x0, float y0)
{
    return step(abs(p.x - x0), 0.08) * step(abs(p.y - y0), 0.19);
}
float bc_seg7(float2 p, float d)
{
    float inb = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float s = bc_hb(p, 0.08) * (1.0 - bc_is(d, 1.0) - bc_is(d, 4.0));
    s += bc_vb(p, 0.8, 0.29) * (1.0 - bc_is(d, 5.0) - bc_is(d, 6.0));
    s += bc_vb(p, 0.8, 0.71) * (1.0 - bc_is(d, 2.0));
    s += bc_hb(p, 0.92) * (1.0 - bc_is(d, 1.0) - bc_is(d, 4.0) - bc_is(d, 7.0));
    s += bc_vb(p, 0.2, 0.71) * (bc_is(d, 0.0) + bc_is(d, 2.0) + bc_is(d, 6.0) + bc_is(d, 8.0));
    s += bc_vb(p, 0.2, 0.29) * (bc_is(d, 0.0) + bc_is(d, 4.0) + bc_is(d, 5.0) + bc_is(d, 6.0) + bc_is(d, 8.0) + bc_is(d, 9.0));
    s += bc_hb(p, 0.5) * (1.0 - bc_is(d, 0.0) - bc_is(d, 1.0) - bc_is(d, 7.0));
    return saturate(s) * inb;
}
"""
    warp = H_SLOGAN_LIST + H_HASH + seg + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 g = float2(c.x + 0.5, c.y + 0.28125) * 80.0;
    float2 id = floor(g);
    float2 f = frac(g);
    float gap = step(0.12, f.x) * step(0.12, f.y);
    float3 col = float3(0.0, 0.0, 0.0);
    float slip = floor((bc_hash(float2(id.y, q20)) - 0.5) * 9.0 * q25);
    float bx = id.x + slip;
    float tk = (bx + 0.5) / 240.0 + q11 * 0.04;
    float wi = floor(tk) * 3.0 + floor(q10 / 8.0);
    float wm = bc_slogans(float2(frac(tk) - 0.5, (id.y + 0.5 - 18.0) / 60.0), wi - NSLOG * floor(wi / NSLOG)) * step(5.5, id.y) * step(id.y, 29.5);
    float typed = step(id.x / 80.0, 1.0 - q9 * 0.9);
    float ck = floor(bx / 10.0) + q24;
    ck = ck - 5.0 * floor(ck / 5.0);
    float3 tc = lerp(float3(0.0, 1.0, 1.0), float3(1.0, 1.0, 0.0), step(0.5, ck));
    tc = lerp(tc, float3(0.0, 1.0, 0.0), step(1.5, ck));
    tc = lerp(tc, float3(1.0, 0.0, 1.0), step(2.5, ck));
    tc = lerp(tc, float3(1.0, 1.0, 1.0), step(3.5, ck));
    col = lerp(col, tc, step(0.5, wm) * typed);
    float row = id.y - 31.0;
    float bk = floor(row / 3.0);
    float lvl = lerp(lerp(q3, q26, step(0.5, bk)), q6, step(1.5, bk)) * 0.42;
    float3 mc = lerp(lerp(float3(1.0, 0.0, 0.0), float3(0.0, 1.0, 0.0), step(0.5, bk)), float3(0.0, 1.0, 1.0), step(1.5, bk));
    float meter = step(0.0, row) * step(row, 8.5) * step(frac(row / 3.0), 0.6) * step(4.0, id.x) * step(id.x, 4.0 + saturate(lvl) * 70.0);
    col = lerp(col, mc, meter);
    float bt = floor(id.x / 20.0);
    float3 fc = lerp(lerp(float3(1.0, 0.0, 0.0), float3(0.0, 1.0, 0.0), step(0.5, bt)), lerp(float3(1.0, 1.0, 0.0), float3(0.0, 1.0, 1.0), step(2.5, bt)), step(1.5, bt));
    col = lerp(col, fc, step(42.0, id.y) * step(1.5, frac(id.x / 20.0) * 20.0) * step(frac(id.x / 20.0) * 20.0, 17.5));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.94, bc_hash(id + float2(q20, 5.0))) * step(0.5, q19) * step(6.0, id.y) * step(id.y, 41.0));
    col += float3(0.25, 0.25, 0.25) * step(0.985, bc_hash(id + float2(q28, 2.0))) * q21 * step(6.0, id.y) * step(id.y, 41.0);
    col *= gap;
    float hdr = step(id.y, 4.5);
    col = lerp(col, float3(0.0, 0.0, 0.75), hdr);
    float pn = 303.0 + q24;
    float2 dp = float2((c.x + 0.47) / 0.030, (c.y + 0.275) / 0.050);
    float dk = floor(dp.x);
    float dv = lerp(lerp(floor(pn / 100.0), floor(pn / 10.0), step(0.5, dk)), pn, step(1.5, dk));
    dv = dv - 10.0 * floor(dv / 10.0);
    float2 bq = float2((c.x - 0.33) / 0.030, (c.y + 0.275) / 0.050);
    float ek = floor(bq.x);
    float ev = lerp(lerp(lerp(floor(q2 / 1000.0), floor(q2 / 100.0), step(0.5, ek)), floor(q2 / 10.0), step(1.5, ek)), q2, step(2.5, ek));
    ev = ev - 10.0 * floor(ev / 10.0);
    float digs = bc_seg7(float2(frac(dp.x), dp.y), dv) * step(0.0, dp.x) * step(dp.x, 3.0) + bc_seg7(float2(frac(bq.x), bq.y), ev) * step(0.0, bq.x) * step(bq.x, 4.0);
    col = lerp(col, float3(1.0, 1.0, 0.0), saturate(digs) * hdr);
    ret = col;
}
"""
    return warp, comp_std(0.45, 0.3)


# ================================================================= 47 Tractor Beam
# A flying saucer over the bog at night, taking the animals. Three of them at a time rise up the beam, turning
# and shrinking as they go, shapeshifting on the way; two portal tombs wait on the horizon.
# kick: the animals jolt upward. snare: the rim lights step round and the beam's edges flash. hats: stars.
# rush: the saucer wobbles. drop: it darts to a new spot and the beam changes colour.
@preset("47 Tractor Beam", finish="light", amp=dict(modes=(0,), echo=False, punch=0.04),
        init=["ux=0; uxt=0; rs=0;"],
        frame=["uxt=if(isdrop,(rand(100)*0.01-0.5)*0.5,uxt); ux=ux+(uxt-ux)*min(1,dt*3); rs=rs+(0.12+0.25*energy+0.6*flash)*dt; q31=ux; q32=rs;"])
def p47():
    # 26 Nov evening review: the animals going up the beam are now the sixteen cut out of photographs
    # (photo_beasts.py), lit by the beam in their own tones, and the drawn stones on the horizon are two real
    # portal tombs, Kilmogue (Leac an Scail, Co. Kilkenny) and Brownshill, rimmed by the beam's light.
    warp = H_HASH + H_HSV + H_ROT + H_BEAST + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hb = frac(q12 + q24 * 0.37);
    float3 beamc = bc_hsv(hb + 0.45, 0.55, 1.0);
    float sk = saturate((0.14 - c.y) / 0.42);
    float3 col = lerp(float3(0.08, 0.30, 0.36), float3(0.03, 0.03, 0.14), sqrt(sk));
    col += float3(1.0, 1.0, 1.0) * step(0.9982, bc_hash(floor(c * 240.0))) * step(c.y, 0.13) * (0.4 + 0.9 * q21);
    float2 u = float2(q31 + 0.03 * sin(q11 * 0.7), -0.17 + 0.008 * sin(q11 * 1.9));
    float2 p = bc_rot(c - u, 0.25 * q25 * sin(q11 * 7.0));
    float cone = smoothstep(0.012, 0.0, abs(p.x) - (0.04 + p.y * 0.44)) * step(0.0, p.y) * step(c.y, 0.20);
    float gnd = step(0.14, c.y);
    col = lerp(col, float3(0.015, 0.03, 0.02) + float3(0.02, 0.05, 0.04) * sin(c.x * 40.0 + q11) * sin(c.y * 160.0), gnd);
    col += beamc * smoothstep(0.22, 0.0, length((c - float2(u.x, 0.19)) / float2(1.0, 0.25))) * gnd * (0.35 + 0.15 * q9);
    float2 dp1 = (c - float2(-0.31, 0.140 - 0.24 * 0.40)) / 0.24;
    float2 dp2 = (c - float2(0.34, 0.140 - 0.16 * 0.40)) / 0.16;
    float dv1 = bc_bthing(dp1, 1.0);
    float dv2 = bc_bthing(dp2, 2.0);
    float ds1 = step(0.15, dv1);
    float ds2 = step(0.15, dv2);
    float de1 = ds1 * (1.0 - step(0.15, bc_bthing(dp1 + float2(0.014, 0.0), 1.0)) * step(0.15, bc_bthing(dp1 - float2(0.014, 0.0), 1.0)) * step(0.15, bc_bthing(dp1 - float2(0.0, 0.014), 1.0)));
    float de2 = ds2 * (1.0 - step(0.15, bc_bthing(dp2 + float2(0.02, 0.0), 2.0)) * step(0.15, bc_bthing(dp2 - float2(0.02, 0.0), 2.0)) * step(0.15, bc_bthing(dp2 - float2(0.0, 0.02), 2.0)));
    col = lerp(col, float3(0.01, 0.015, 0.02) + beamc * 0.16 * saturate((dv1 + dv2 - 0.25) / 0.75), max(ds1, ds2));
    col += beamc * (de1 + de2) * 0.40;
    col += beamc * cone * (0.25 + 0.50 * q9 + 0.10 * q22);
    col += beamc * smoothstep(0.50, 0.0, length(c - u)) * (0.10 + 0.45 * q9);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.004, 0.0, abs(abs(p.x) - (0.04 + p.y * 0.44))) * step(0.0, p.y) * step(c.y, 0.20) * q19 * 0.8;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float ph = frac(q32 + fi * 0.3333);
        float gen = floor(q32 + fi * 0.3333);
        float sz = 0.17 * (1.0 - 0.65 * ph);
        float2 ap = bc_rot(c - float2(u.x + 0.012 * sin(q11 * 2.0 + fi * 2.1), lerp(0.13, u.y + 0.04, ph)), q32 * 4.0 + fi * 2.0) / sz;
        float ia = floor(bc_hash(float2(gen, fi)) * 15.99);
        float ib = floor(bc_hash(float2(gen, fi + 5.0)) * 15.99);
        float mx = smoothstep(0.3, 0.7, ph);
        float d = lerp(bc_bsdf(ap, ia), bc_bsdf(ap, ib), mx);
        float3 pr = bc_bprint(max(lerp(bc_btone(ap, ia), bc_btone(ap, ib), mx), 0.16));
        float al = smoothstep(0.0, 0.10, ph) * smoothstep(1.0, 0.85, ph);
        float3 lit = lerp(lerp(beamc * 0.75, beamc * 0.22, pr.z), lerp(beamc, float3(1.0, 1.0, 1.0), 0.7), pr.y);
        col = lerp(col, lit, smoothstep(0.47, 0.53, d) * al);
        col = lerp(col, float3(0.02, 0.02, 0.06), smoothstep(0.05, 0.0, abs(d - 0.5)) * al);
        fi += 1.0;
    }
    float2 e = p / float2(0.145, 0.029);
    float hull = smoothstep(1.0, 0.9, dot(e, e));
    float dome = smoothstep(0.048, 0.043, length(p - float2(0.0, -0.021))) * step(p.y, -0.016);
    col = lerp(col, lerp(float3(0.55, 0.9, 1.0), float3(0.15, 0.4, 0.6), saturate(-p.y * 30.0 - 0.3)), dome);
    col = lerp(col, lerp(float3(0.75, 0.78, 0.85), float3(0.18, 0.20, 0.28), saturate(e.y * 0.5 + 0.5)), hull);
    float lights = step(abs(e.y - 0.25), 0.3) * step(0.6, frac(e.x * 3.0 + q20 * 0.25)) * hull;
    col = lerp(col, lerp(beamc, float3(1.0, 1.0, 1.0), q19), lights);
    ret = col;
}
"""
    return warp, comp_std(0.6, 0.4)


# ================================================================= 48 No Mink
# Benji's brief: "a NO MINK sign, so the outline of a mink with a red X over it". The sign stands on its pole in the
# middle with its plate underneath; three lanes of mink run past behind it, near ones big and fast, far ones small.
# kick: a red X lands on a new spot in one of the lanes and the sign swells. snare: every second mink hops and the
# sign rocks. hats: mink light up. rush: they run faster. drop: the sign spins on its pole, new colours.
@preset("48 No Mink", finish="light", amp=dict(modes=(0,), echo=False, decay=0.80, zoom=0.008, punch=0.05),
        init=["mk=0;"], frame=["mk=mk+(0.10+0.30*energy+0.9*rush+0.6*flash)*dt; q31=mk;"])
def p48():
    warp = H_SIGNS + H_HASH + H_HSV + H_ROT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hb = frac(q12 + q24 * 0.31);
    float3 col = lerp(bc_hsv(hb + 0.40, 0.85, 0.30), float3(0.01, 0.03, 0.03), smoothstep(0.0, 0.55, length(c)));
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float sk = 0.11 + fi * 0.07;
        float yk = -0.19 + fi * 0.165 + fi * fi * 0.012;
        float dk = lerp(1.0, -1.0, step(0.5, frac(fi * 0.5)));
        float uu = (c.x * dk - q31 * (0.5 + fi * 0.45) + fi * 0.37) / (sk * 1.35);
        float hop = 0.25 * q19 * step(0.5, frac((floor(uu) + q20) * 0.5));
        float4 mk = bc_sign(float2((frac(uu) - 0.5) * 1.35, (c.y - yk) / sk + hop), 2.0);
        float3 tint = bc_hsv(hb + 0.12 + fi * 0.08, 0.35 + 0.2 * fi, 0.55 + 0.22 * fi);
        col = col * (1.0 - mk.w) + tint * mk.xyz * 1.5 * (1.0 + 0.6 * q21 * step(0.7, bc_hash(float2(floor(uu), q28 + fi))));
        fi += 1.0;
    }
    float lane = floor(q5 * 2.99);
    float2 xp = c - float2((frac(q5 * 7.3) - 0.5) * 0.8, -0.19 + lane * 0.165 + lane * lane * 0.012);
    float xs = (0.05 + lane * 0.03) * (1.0 + 0.5 * q9);
    col = lerp(col, float3(0.90, 0.06, 0.10), step(max(abs(xp.x), abs(xp.y)), xs) * step(min(abs(xp.x - xp.y), abs(xp.x + xp.y)), xs * 0.28));
    float3 echo = tex2D(sampler_main, c * q13 / aspect.xy + float2(0.5, 0.5)).xyz * q16;
    col = max(col, echo * float3(0.9, 1.0, 0.95));
    float2 hp = bc_rot(c - float2(0.0, -0.035), 0.10 * sin(q11 * 0.9) + 0.25 * q19 * (q27 - 0.5));
    float hs = 0.34 * (1.0 + 0.06 * q1);
    col = lerp(col, float3(0.30, 0.32, 0.36), step(abs(hp.x), 0.008) * step(0.0, hp.y));
    float4 sg = bc_sign(float2(hp.x / max(0.12, abs(cos(q23 * 9.42))), hp.y) / hs, 1.0);
    col = col * (1.0 - sg.w) + sg.xyz;
    float4 pl = bc_sign((hp - float2(0.0, 0.225)) / 0.30, 3.0);
    col = col * (1.0 - pl.w) + pl.xyz;
    ret = col;
}
"""
    return warp, comp_std(0.45, 0.4)


# ================================================================= 49 Spud Slots
# A three-reel slot machine of Good Room objects (teapot, mug, sliced pan, spud, biscuit tin, milk bottle).
# Every fourth flash the reels spin and settle one after another. kick and hats: the bulbs chase.
# drop: jackpot. Three spuds, the windows turn gold and flash, every bulb lit, until the fourth flash after it.
@preset("49 Spud Slots", amp=None,
        init=["rp0=0; rp1=0; rp2=0; sp0=0; sp1=0; sp2=0;"],
        frame=["go=isstrobe*equal(scount-4*floor(scount/4),0);",
               "sp0=if(go,7,sp0*pow(0.5,dt/0.18)); sp1=if(go,8,sp1*pow(0.5,dt/0.26)); sp2=if(go,9,sp2*pow(0.5,dt/0.34));",
               "rp0=rp0+sp0*dt+if(below(sp0,0.5),(floor(rp0+0.5)-rp0)*min(1,dt*14),0);",
               "rp1=rp1+sp1*dt+if(below(sp1,0.5),(floor(rp1+0.5)-rp1)*min(1,dt*14),0);",
               "rp2=rp2+sp2*dt+if(below(sp2,0.5),(floor(rp2+0.5)-rp2)*min(1,dt*14),0);",
               "q31=rp0; q32=rp1; q13=rp2;"])
def p49():
    # 26 Nov evening review: the symbols on the reels are photographs now (photo_tiles.py), printed in two inks
    # and cream on the reel; the spud is a real spud.
    warp = H_HASH + H_HSV + H_PH_HOME + H_PH_HOME_SDF + H_PH_INK + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy / (1.0 + 0.04 * q1);
    float jack = step(q30, 3.5);
    float3 col = lerp(float3(0.42, 0.03, 0.08), float3(0.10, 0.0, 0.03), smoothstep(0.0, 0.6, length(c)));
    float2 bu = float2(frac((c.x + 0.5) * 24.0) - 0.5, (abs(c.y) - 0.250) * 24.0);
    float lit = max(step(0.5, frac((floor((c.x + 0.5) * 24.0) + q10 + q28) * 0.5)), jack);
    col = lerp(col, lerp(float3(0.30, 0.16, 0.05), float3(1.0, 0.92, 0.55), lit), smoothstep(0.34, 0.26, length(bu)));
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float rp = lerp(lerp(q31, q32, step(0.5, fi)), q13, step(1.5, fi));
        float2 w = float2((c.x - (fi - 1.0) * 0.29) / 0.20, c.y / 0.20);
        float edge = max(abs(w.x) / 0.62, abs(w.y) / 0.98);
        float v = w.y + rp;
        float idx = lerp(floor(bc_hash(float2(floor(v + 0.5), fi * 7.0 + 3.0)) * 5.99), 3.0, jack);
        float2 rq = float2(w.x, frac(v + 0.5) - 0.5) / 0.92;
        float d = bc_ph_homed(rq, idx);
        float tn = saturate((bc_ph_home(rq, idx) - 0.25) / 0.75);
        float3 win = lerp(float3(0.96, 0.93, 0.85), float3(1.0, 0.82, 0.18), jack * (0.6 + 0.4 * q9)) * (1.0 - 0.55 * w.y * w.y);
        float3 sym = bc_phink(tn, float3(0.10, 0.03, 0.05), float3(0.72, 0.08, 0.12), float3(1.0, 0.90, 0.70)) * (1.0 - 0.55 * w.y * w.y);
        win = lerp(win, sym, smoothstep(0.47, 0.53, d));
        win = lerp(win, float3(0.85, 0.05, 0.10), step(abs(w.y), 0.012));
        col = lerp(col, win, step(edge, 1.0));
        col = lerp(col, float3(1.0, 0.80, 0.20), step(abs(edge - 1.035), 0.035));
        fi += 1.0;
    }
    ret = col;
}
"""
    return warp, comp_std(0.4, 0.5)


# ================================================================= 50 Stained Glass Ceili
# A rose window: five rings of jewel-coloured panes in black leading round a gold Celtic medallion, diamond quarry
# glass in the corners. The inner rings glow with the kick band, the middle with the mids, the outer with the highs.
# kick: a bar of light sweeps round and the window brightens on the flash. snare: a scatter of panes flares.
# hats: the leading glints.
# drop: every pane lit until the second flash after it, and the colours turn.
@preset("50 Stained Glass Ceili", finish="light", amp=dict(modes=(0, 3), echo=False, punch=0.04))
def p50():
    warp = H_HASH + H_HSV + H_ROT + sdf_fn("celtic") + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float hb = frac(q12 + q24 * 0.21);
    float ring = floor((r - 0.085) / 0.039);
    float inrose = step(0.085, r) * step(ring, 4.5);
    float nsec = 8.0 + ring * 6.0;
    float sa = a * nsec + ring * 0.37 + q11 * 0.01 * (ring - 2.0);
    float2 pid = float2(ring, floor(sa) - nsec * floor(floor(sa) / nsec));
    float lead = min(min(frac(sa), 1.0 - frac(sa)) / nsec * 6.2832 * r, min(frac((r - 0.085) / 0.039), 1.0 - frac((r - 0.085) / 0.039)) * 0.039);
    float2 dq = float2(c.x + c.y * 1.6, c.x - c.y * 1.6) * 9.0;
    float dlead = min(min(frac(dq.x), 1.0 - frac(dq.x)), min(frac(dq.y), 1.0 - frac(dq.y))) / 12.0;
    pid = lerp(floor(dq) + float2(40.0, 40.0), pid, inrose);
    lead = lerp(dlead, lead, inrose);
    float h1 = bc_hash(pid + float2(q24, 0.0));
    float jewel = floor(h1 * 4.99);
    float3 glass = bc_hsv(hb + jewel * 0.2 + 0.03 * sin(h1 * 40.0), 0.92, 1.0);
    float lvl = lerp(lerp(q3, q26, step(1.5, ring)), q6, step(3.5, ring));
    float streak = 0.75 + 0.5 * tex2D(sampler_noise_lq, c * 3.0 + pid * 0.37).x;
    float glow = (0.44 + 0.07 * saturate(lvl - 0.6)) * lerp(0.45, 1.0, inrose);
    glow += 0.30 * smoothstep(0.06, 0.0, abs(frac(a - q4 * 0.11) - 0.5)) * inrose + 0.30 * q9;
    glow = lerp(glow, 1.0, step(q30, 1.5));
    float3 col = glass * glow * streak;
    col = lerp(col, glass * 1.8, step(0.95, bc_hash(pid + float2(q20, 7.0))) * q19);
    float sz = 0.20 * (1.0 + 0.05 * q1);
    float md = bc_celtic(bc_rot(c, q11 * 0.1) / sz, floor(q24) - 7.0 * floor(q24 / 7.0));
    float med = step(r, 0.085);
    col = lerp(col, lerp(float3(0.10, 0.04, 0.16), float3(1.0, 0.80, 0.25) * (0.8 + 0.3 * q9), smoothstep(0.47, 0.53, md)), med);
    lead = lerp(lead, abs(r - 0.085), step(abs(r - 0.085), 0.006));
    float lm = smoothstep(0.0045, 0.0025, lead);
    col = lerp(col, float3(0.02, 0.02, 0.03) + float3(0.9, 0.9, 1.0) * q21 * 0.35 * step(0.6, bc_hash(pid + float2(q28, 1.0))), lm);
    ret = col;
}
"""
    return warp, comp_std(0.6, 0.5)


# ================================================================= 51 Bodhran Chladni
# The patterns sand makes on a vibrating drum skin (Chladni figures): bright nodal lines on a bodhran, with tacks
# round the rim. Each snare retunes the drum to a new mode and the lines slide into the new figure.
# kick: the skin thumps and a ring leaves the drum. hats: the sand grains jump. drop: new colours.
@preset("51 Bodhran Chladni", finish="light", amp=dict(modes=(0, 2, 3), echo=False, punch=0.05))
def p51():
    warp = H_HASH + H_HSV + """float bc_chl(float2 p, float n, float m)
{
    return cos(n * 3.14159 * p.x) * cos(m * 3.14159 * p.y) - cos(m * 3.14159 * p.x) * cos(n * 3.14159 * p.y);
}
shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float r = length(c) / 0.255;
    float hb = frac(q12 + q24 * 0.27);
    float2 p = c / 0.255 * (1.0 + 0.04 * q1 * cos(r * 9.0));
    float n1 = 1.0 + floor(bc_hash(float2(q20, 1.0)) * 4.99);
    float m1 = n1 + 1.0 + floor(bc_hash(float2(q20, 2.0)) * 3.99);
    float n0 = 1.0 + floor(bc_hash(float2(q20 - 1.0, 1.0)) * 4.99);
    float m0 = n0 + 1.0 + floor(bc_hash(float2(q20 - 1.0, 2.0)) * 3.99);
    float f = lerp(bc_chl(p, n1, m1), bc_chl(p, n0, m0), q19 * q19);
    float grain = tex2D(sampler_noise_hq, c * 9.0 + float2(q28 * 0.37, q28 * 0.61) * q21).x;
    float sand = smoothstep(0.16 + 0.10 * grain, 0.0, abs(f)) * (0.55 + 0.6 * grain);
    float3 skin = bc_hsv(hb + 0.08, 0.45, 0.30) * (0.8 + 0.25 * tex2D(sampler_noise_lq, c * 2.0).x) * (1.0 - 0.35 * r * r);
    float3 drum = skin + bc_hsv(hb + 0.12, 0.35, 1.0) * sand * (1.0 + 0.5 * q9);
    float3 col = bc_hsv(hb + 0.55, 0.7, 0.10) + bc_hsv(hb + 0.6, 0.8, 0.9) * smoothstep(0.03, 0.0, abs(r - 1.1 - (1.0 - q9) * 1.6)) * q9;
    col += bc_hsv(hb + 0.6, 0.8, 0.5) * smoothstep(0.02, 0.0, abs(frac(r * 2.2 - q4 * 0.6) - 0.5)) * step(1.12, r) * (0.25 + 0.5 * q22);
    col = lerp(col, drum, step(r, 1.0));
    float rim = step(1.0, r) * step(r, 1.10);
    col = lerp(col, float3(0.20, 0.10, 0.05) * (0.7 + 0.6 * frac(r * 9.0)), rim);
    float ta = atan2(c.y, c.x) * 0.1591549 * 28.0;
    col = lerp(col, float3(0.95, 0.80, 0.35), smoothstep(0.30, 0.20, length(float2(frac(ta) - 0.5, (r - 1.05) * 9.0))) * rim);
    ret = col;
}
"""
    return warp, comp_std(0.55, 0.5)


# ================================================================= 52 Screensaver at Newgrange
# The bouncing-logo screensaver: a triskele over the MAISON DU BOG wordmark drifts across a dark screen, changes
# colour every time it touches an edge, and leaves a fading trail. In a snare roll three more logos join it.
# kick: it lurches along its path. snare: it flashes white. drop: a ring bursts from wherever it is, new colours.
@preset("52 Screensaver at Newgrange", finish="light", amp=dict(modes=(0,), echo=False, punch=0.03),
        init=["bt=0;"], frame=["bt=bt+(0.35+0.5*energy+1.4*flash+0.6*rush)*dt; q31=bt;"])
def p52():
    # 26 Nov evening review ("anything drawn really, can we get traced images?"): the logo is now the real
    # entrance stone at Newgrange, spirals and all, cut out of a photograph (places.py), printed in the logo colour.
    from places import H_PHL
    warp = H_WORDS + H_HASH + H_HSV + H_PHL + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float3 prev = tex2D(sampler_main, uv).xyz;
    float3 col = lerp(prev, prev.yzx, 0.04) * 0.93;
    col = max(col, float3(0.01, 0.01, 0.03) + float3(0.03, 0.03, 0.06) * step(frac(uv.y * texsize.y * 0.25), 0.5));
    float fi = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float t = q31 * (1.0 + fi * 0.13) + fi * 1.7;
        float2 pos = (float2(abs(frac(t * 0.21) * 2.0 - 1.0), abs(frac(t * 0.29 + 0.3) * 2.0 - 1.0)) - float2(0.5, 0.5)) * float2(0.72, 0.36);
        float hits = floor(t * 0.42) + floor(t * 0.58 + 0.6) + q24;
        float3 lc = lerp(bc_hsv(frac(hits * 0.381 + fi * 0.2), 0.9, 1.0), float3(1.0, 1.0, 1.0), q19 * step(fi, 0.5));
        float2 lp = c - pos;
        float sv = bc_ph_land((lp - float2(0.0, -0.035)) / 0.24, 12.0);
        float stn = smoothstep(0.12, 0.20, sv);
        float st = saturate((sv - 0.25) / 0.75);
        float wm = bc_words(float2(lp.x, lp.y - 0.072) / float2(0.27, 0.0675), 0.0);
        float on = lerp(step(fi, 0.5), 1.0, step(0.45, q25));
        col = lerp(col, lc * (0.22 + 0.95 * smoothstep(0.15, 0.85, st)), stn * on);
        col = lerp(col, lc, wm * on);
        float mk = max(stn, wm);
        col += lc * smoothstep(0.02, 0.0, abs(length(lp) - (1.0 - q23) * 0.5)) * q23 * step(fi, 0.5);
        fi += 1.0;
    }
    ret = col;
}
"""
    return warp, comp_std(0.6, 0.4)


# ================================================================= Bogtext: the teletext pages
# bc_ttx.png (drawn by make_bogtext.swift) holds 40 x 25 character pages in a 4 x 3 atlas; see that file for what is on each.
# bc_page() shows one page (or, while a new page paints in from the top, new above the line and old below it) and
# adds everything that moves: the page number and a running clock in the header, flashing text, rain and lightning
# over the weather map, the four regional gusts (km/h), the six lotto numbers (1-32) and the three signal-strength bars.
# Two texture reads per pixel (the page, and one digit from the font sheet), point-filtered so pixels stay square.
H_TTX = H_HASH + """sampler sampler_pc_bc_ttx;
float3 bc_page(float2 p, float pg, float pgo, float rev)
{
    float2 q = clamp(p, float2(0.002, 0.002), float2(0.998, 0.998));
    float rowf = q.y * 25.0;
    float rowi = floor(rowf);
    float coli = floor(q.x * 40.0);
    float cur = lerp(pgo, pg, step(rowf, rev));
    float3 t = tex2D(sampler_pc_bc_ttx, float2((cur - 4.0 * floor(cur / 4.0) + q.x) * 0.25, (floor(cur / 4.0) + q.y) / 3.0)).xyz;
    float mx = max(t.x, max(t.y, t.z));
    float3 col = t / max(mx, 0.01) * step(0.5, mx) * (1.0 - step(mx, 0.9) * step(0.5, frac(q10 * 0.5)));
    float isw = step(abs(cur - 2.0), 0.5);
    float isl = step(abs(cur - 5.0), 0.5);
    float pn = 100.0 + step(0.5, cur) + step(1.5, cur) * 59.0 + step(2.5, cur) * 40.0 + step(3.5, cur) * 100.0 + step(4.5, cur) * 200.0 - step(5.5, cur) * 388.0;
    float ts = 85620.0 + q11;
    float hh = floor(ts / 3600.0);
    float mm = floor(ts / 60.0);
    float inh = step(rowi, 0.5);
    float f1 = inh * step(0.5, coli) * step(coli, 3.5);
    float f2 = inh * step(31.5, coli) * step(coli, 33.5);
    float f3 = inh * step(34.5, coli) * step(coli, 36.5);
    float f4 = inh * step(37.5, coli);
    float fw = isw * step(9.5, rowi) * step(rowi, 13.5) * step(21.5, coli) * step(coli, 23.5);
    float lk = floor((coli - 2.0) / 6.0);
    float fl = isl * step(5.5, rowi) * step(rowi, 7.5) * step(1.5, coli) * step(coli - 2.0 - lk * 6.0, 2.5) * step(0.5, coli - 2.0 - lk * 6.0) * step(coli, 37.5);
    float wv = 25.0 + floor(bc_hash(float2(rowi, floor(q10 / 8.0))) * 30.0) + 15.0 * step(rowi, 10.5);
    float lv = 1.0 + floor(bc_hash(float2(lk, floor(q10 / 4.0))) * 32.0);
    lv = lerp(lv, floor(bc_hash(float2(coli, floor(q11 * 20.0))) * 999.0), step(0.25, q9) * step(frac(q10 * 0.25), 0.1));
    float fv = pn * f1 + (hh - 24.0 * floor(hh / 24.0)) * f2 + (mm - 60.0 * floor(mm / 60.0)) * f3 + (floor(ts) - 60.0 * mm) * f4 + wv * fw + lv * fl;
    float fr = 3.0 * f1 + 33.0 * f2 + 36.0 * f3 + 39.0 * f4 + 23.0 * fw + (4.0 + lk * 6.0) * fl;
    float dv = floor(fv / pow(10.0, fr - coli) + 0.001);
    dv = dv - 10.0 * floor(dv / 10.0);
    float gy = lerp(frac(rowf), (rowf - 6.0) * 0.5, fl);
    float gm = step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (dv + frac(q.x * 40.0)) / 160.0, 0.33333 + gy / 75.0)).x);
    col = lerp(col, lerp(float3(1.0, 1.0, 0.0), float3(1.0, 1.0, 1.0), saturate(f1 + fw)) * gm, saturate(f1 + f2 + f3 + f4 + fw + fl));
    float onmap = isw * step(q.x * 40.0, 14.0) * step(4.0, rowf) * step(rowf, 21.0);
    float2 bl = floor(q * float2(80.0, 75.0));
    float rs = floor(q11 * 14.0);
    col = lerp(col, float3(0.0, 1.0, 1.0), step(0.90 - 0.08 * q22, bc_hash(float2(bl.x - rs, bl.y - rs))) * onmap);
    col = lerp(col, float3(1.0, 1.0, 0.0), step(abs(bl.x - floor(q27 * 22.0) - 2.0 * step(0.5, frac(bl.y * 0.25))), 0.6) * step(bl.y, 44.0) * step(0.5, q19) * onmap);
    float bk = rowi - 21.0;
    float lvl = saturate(lerp(lerp(q3, q26, step(0.5, bk)), q6, step(1.5, bk)) * 0.42);
    float3 bc3 = lerp(lerp(float3(1.0, 0.0, 0.0), float3(0.0, 1.0, 0.0), step(0.5, bk)), float3(0.0, 1.0, 1.0), step(1.5, bk));
    col = lerp(col, bc3, isl * step(21.0, rowf) * step(rowf, 24.0) * step(0.25, frac(rowf)) * step(frac(rowf), 0.75) * step(2.0, q.x * 40.0) * step(q.x * 40.0, 2.0 + lvl * 36.0) * step(0.15, frac(q.x * 80.0)));
    col *= 0.80 + 0.20 * step(0.35, frac(q.y * 125.0));
    return col * step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
}
"""


# ================================================================= 53 Bogtext P100
# Benji: "lean heavily into the teletext thing ... a proper parody. multiscreens, with animation - do the weather".
# One big 4:3 screen and three small ones beside it. The big one works through the service: index, news, weather,
# sport, TV, lotto. A new page paints in from the top on a flash, at most every 5 seconds; the small screens
# show the three pages coming next. drop: every screen cuts to P112, STATUS RED: RAVE.
# kick: the big screen bumps. snare: lightning on the weather map (and the usual slices). hats: static specks.
@preset("53 Errortext P100", finish="light", amp=None,
        init=["pg=0; pgo=0; pt=time;"],
        frame=["chg=min(1,isstrobe*above(time-pt,5)+isdrop); pgo=if(chg,pg,pgo);",
               "pg=if(chg,if(isdrop,6,if(above(pg,4.5),0,pg+1)),pg); pt=if(chg,time,pt);",
               "q31=pg; q32=pgo; q13=(time-pt)*40;"])
def p53():
    warp = H_TTX + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 sn = float2(c.x + 0.5, c.y / 0.5625 + 0.5);
    float big = step(sn.x, 0.75);
    float mpg = q31 + 1.0 + floor(sn.y * 3.0);
    mpg = lerp(mpg - 6.0 * floor(mpg / 6.0), 6.0, step(5.5, q31));
    float2 p = lerp(float2((sn.x - 0.75) / 0.25, frac(sn.y * 3.0)), float2(sn.x / 0.75, sn.y), big);
    p = (p - float2(0.5, 0.5)) * (1.07 - 0.02 * q1 * big) + float2(0.5, 0.5);
    float3 col = bc_page(p, lerp(mpg, q31, big), lerp(mpg, q32, big), lerp(99.0, q13, big));
    col += float3(0.25, 0.25, 0.25) * step(0.992, bc_hash(floor(sn * float2(320.0, 180.0)) + float2(q28, 0.0))) * q21;
    float2 e = abs(p - float2(0.5, 0.5)) * 2.0;
    col *= 1.0 - 0.30 * dot(e * e, e * e);
    ret = col;
}
"""
    return warp, comp_std(0.5, 0.2)


# ================================================================= 54 Bogtext Wall
# A wall of televisions, all tuned to Bogtext. Three arrangements that swap on a drop or every sixteen flashes:
# twelve small screens; one big screen with a column of three; two medium screens over a row of four. Each screen
# is on its own page and they change at different times, painting in from the top.
# kick: alternate screens bump. snare: a screen or two loses the signal to static for the length of the hit.
# drop: every screen cuts to P112, STATUS RED: RAVE, until the fourth flash after it.
@preset("54 Errortext Wall", finish="light", amp=None)
def p54():
    warp = H_TTX + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 g = float2(c.x + 0.5, c.y / 0.5625 + 0.5) * float2(4.0, 3.0);
    float lay = q24 + floor(q10 / 16.0);
    lay = lay - 3.0 * floor(lay / 3.0);
    float bigb = step(g.x, 3.0);
    float topd = step(g.y, 2.0);
    float2 id = lerp(lerp(floor(g), lerp(float2(3.0, floor(g.y)), float2(7.0, 7.0), bigb), step(0.5, lay)), lerp(float2(floor(g.x), 2.0), float2(floor(g.x / 2.0) + 9.0, 9.0), topd), step(1.5, lay));
    float2 p = lerp(lerp(frac(g), lerp(frac(g), g / 3.0, bigb), step(0.5, lay)), lerp(frac(g), float2(frac(g.x / 2.0), g.y / 2.0), topd), step(1.5, lay));
    float off = floor(bc_hash(id) * 4.0);
    float alarm = step(q30, 3.5);
    float pg = lerp(floor(bc_hash(id + float2(floor((q10 + off) * 0.5), 3.0)) * 5.99), 6.0, alarm);
    float pgo = lerp(floor(bc_hash(id + float2(floor((q10 - 1.0 + off) * 0.5), 3.0)) * 5.99), 6.0, alarm * step(0.5, q30));
    p = (p - float2(0.5, 0.5)) * (1.07 - 0.03 * q1 * step(0.5, frac((id.x + id.y + q2) * 0.5))) + float2(0.5, 0.5);
    float3 col = bc_page(p, pg, pgo, (1.0 - q9) * 30.0);
    float inb = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float sn = bc_hash(floor(p * float2(120.0, 90.0)) + float2(q11 * 60.0, id.x));
    col = lerp(col, float3(sn, sn, sn) * 0.45, step(0.90, bc_hash(id + float2(q20, 11.0))) * step(0.4, q19) * inb * (1.0 - alarm));
    float2 e = abs(p - float2(0.5, 0.5)) * 2.0;
    col *= 1.0 - 0.30 * dot(e * e, e * e);
    ret = col;
}
"""
    return warp, comp_std(0.5, 0.2)


def main(only=None):
    paths = []
    for name, fn, finish, amp, init, frame in PRESETS:
        if only and not any(o in name for o in only):
            continue
        warp, comp = fn()
        fi, fr = [], []
        if amp:
            warp, comp = amp_warp(warp, amp), amp_comp(comp, amp)
            fi, fr = amp_frame(amp)
        paths.append(write_preset(name, warp, comp, frame_extra=fr + frame, init_extra=fi + init, finish=finish))
    return paths


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)

"""The dreamy side of the night (1 Dec 2026, Benji: "more dreamy & upbeat ... not sure. surprise me."). The same places,
cast and photographs as the rest of the Mixer, seen from dusk to dawn: the Nore at Thomastown in the last of the sun,
the moor glowing in the small hours, the garden chairs and the court cards floating loose, first light over the venue's
lane with the starlings up. A toolkit, so any part of the Mixer can go dreamy, and any dreamy part can go dark:

  SOURCES
    goldnore   golden hour on the Nore: Grennan Castle a soft silhouette against a low sun, light through its windows,
               the river doubling it in gold, dust in the light and a column of midges dancing on the kick
    glowmoor   the moor at night glowing: cottongrass lit from inside in mint and violet, a wave of light running through
               it on the kick, two heads close up, glow-worms drifting, a pine marten's eyes in the grass every 4 bars
    chairsky   the monobloc chairs (and the green bench) floating up through a dawn sky of real cumulus, bobbing on the
               beat, turning slowly; the drop spins them once
    cardleaves the court cards falling like leaves through dappled light, rocking and tumbling (plain old backs), a gust
               on the drop
    dawnflock  first light over the Brown Mountain Diamond: the venue's lane, farmhouse and trees as silhouettes, a
               murmuration of starlings turning over them (shimmering pale on the snare), the diamond's lights still
               chasing round, the sun coming up on the drop
  LOOKS (the comp's dreamy counterparts to crt and teletext)
    bloom      soft focus: highlights bloom into wide warm halos (screen-blended, never past white)
    haze       film haze: a faded print, lifted blacks, creamy highlights, red halation, a light leak, grain, gate weave
    sunbeams   light shafts from a sun drifting along the top of the picture, dust motes turning in them
    candyfax   pastel Ceefax: round soft cells in candy colours that breathe in and out instead of snapping
  PALETTES   pastel, golden hour, dawn, Kodak fade, candy (hard steps, for candyfax)

THE LIGHT. Every dreamy look takes the reaction layer's capped pop (build_presets.HM_REACT lifts the picture 30% on each
capped flash and 15% on a drop) back down to 8% (drm_calm): a dreamy picture breathes on the kick instead of hitting.
The drop is a SWELL instead (drm_swell: rising for 0.8 s from the drop, easing off over 3 s), so a soft, bright
picture stays well inside the flash rule. The sources keep the part contract: they sit dark (dusk, night, the blue
before dawn), the bright things are small (a sun, a tuft, a window, a chair) and only the drop swells a large area.

One new sheet, textures/bc_dream.png (dream_cells/make_sheet.py: the cottongrass field, two skies of cumulus, two
cottongrass heads; photographs listed in "ARTWORK SOURCES.txt"); everything else is the Mixer's own: bc_town (Grennan),
bc_bmd (the venue), bc_homeplace (the chairs), bc_courts (the courts). No words anywhere.
"""
from mixer import _indent

NEEDS = {
    # drm_cell(q, k): cell k of bc_dream.png (0 field, 1 puffs, 2 cloud row, 3 heads), q in 0..1 of the cell, 0 outside
    "drm_sheet": """sampler sampler_fw_bc_dream;
float3 drm_cell(float2 q, float k)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_dream, (float2(col, row) + q) * 0.5).xyz * inb;
}
float2 drm_cloud(float2 p, float k)
{
    float ar = lerp(1.553, 1.778, k);
    float x = abs(frac(p.x / ar * 0.5) * 2.0 - 1.0);
    return drm_cell(float2(x, p.y), 1.0 + k).xy;
}
""",
    # the dreamy light: drm_swell() the drop's swell (0 at the drop, 1 at 0.8 s, easing off by 3 s); drm_calm() what
    # a dreamy look multiplies its colour by, so the reaction layer's capped pop lands at 8% instead of 30%
    "drm_light": """float drm_swell()
{
    return saturate((1.0 - q23) * 2.2) * saturate(q23 * 2.5);
}
float drm_calm()
{
    return (1.0 + 0.08 * q9 * q22) / (1.0 + 0.30 * q9 * q22 + 0.15 * q23);
}
""",
    # drm_mote(p, g, t, seed): a speck drifting in each cell of a g grid (about half the cells), twinkling slowly
    "drm_motes": """float drm_mote(float2 p, float g, float t, float sd)
{
    float2 cl = floor(p / g);
    float2 f = p / g - cl;
    float h = bc_hash(cl + float2(sd, sd * 1.7));
    float h2 = bc_hash(cl + float2(3.1 + sd, 7.7));
    float2 at = float2(0.5, 0.5) + 0.32 * float2(sin(t * (0.6 + h) + h * 6.28), cos(t * (0.5 + h2) + h2 * 6.28));
    float d = length(f - at);
    return smoothstep(0.12, 0.0, d) * step(0.5, h) * (0.55 + 0.45 * sin(t * (1.5 + 2.0 * h2) + h * 20.0));
}
""",
}
NEED_DEPS = {"drm_motes": ["hash"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= goldnore
# Grennan Castle (bc_town, the east face) 0.30 high on the Nore at y 0.13, a dark warm silhouette against a low sun just
# behind its right shoulder; the rim the sun catches gold, the sky glowing through its windows and doorways. A thin
# band of cumulus (bc_dream) lit gold along the horizon. The river below doubles it all, darker, rippling (a ring under
# the sun on each kick), a path of glitter under the sun twinkling on the hats. Dust and pollen drift in the light,
# thickest near the sun; a column of midges dances over the water on the left, pulling tight on the kick. The drop:
# the sun swells, its light pouring over everything for a few seconds.
src("goldnore", "Golden hour on the Nore", "Grennan Castle against a low sun, light through its windows, the Nore in gold, dust and midges in the light",
    "new (dreamy): Grennan Castle from bc_town, a cumulus photograph (bc_dream)",
    ["twn_sheet", "twn_water", "drm_sheet", "drm_light", "drm_motes", "hash"],
    """float wy = 0.13;
float sw = drm_swell();
float below = step(wy, c.y);
float2 sun = float2(0.165 + 0.012 * sin(q11 * 0.031), 0.005 + 0.006 * sin(q11 * 0.023));
float2 rp = lerp(c, twn_mirror(c, wy, sun.x), below);
float h = saturate((wy - rp.y) / 0.40);
float3 sky = lerp(float3(0.56, 0.27, 0.11), float3(0.27, 0.11, 0.15), smoothstep(0.0, 0.45, h));
sky = lerp(sky, float3(0.06, 0.035, 0.10), smoothstep(0.40, 1.0, h));
float sd = length((rp - sun) * float2(1.0, 1.15));
float3 sunc = float3(1.0, 0.76, 0.42);
float halo = exp(-sd * 8.0) * (0.34 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.30 * sw) + exp(-sd * 32.0) * (0.45 + 0.12 * q1);
sky += sunc * halo;
float2 cl = drm_cloud(float2(rp.x * 1.3 - q11 * 0.004, (rp.y + 0.25) * 2.4), 1.0);
float3 cloudc = lerp(float3(0.20, 0.09, 0.14), float3(1.0, 0.60, 0.30), cl.x) * (0.45 + 0.55 * exp(-abs(rp.x - sun.x) * 4.0));
sky = lerp(sky, cloudc, cl.y * 0.75 * smoothstep(0.0, 0.05, wy - rp.y));
sky = lerp(sky, float3(1.0, 0.93, 0.78), smoothstep(0.026, 0.020, sd));
float zm = 0.30 * (1.0 + 0.006 * q1);
float2 cx = float2(-0.10 + 0.010 * sin(q11 * 0.043 + q12 * 6.0), wy);
float2 cp = (rp - cx) / zm;
float3 v = twn_grennan(cp);
float fin = twn_in(v);
float op = twn_open(v);
float lm = dot(twn_tone(v), float3(0.3, 0.55, 0.15));
float2 tow = normalize(sun - (cx + float2(0.0, -0.15)));
float rim = fin * (1.0 - twn_in(twn_grennan(cp + tow * 0.06)));
float3 stone = float3(0.060, 0.032, 0.048) + float3(0.20, 0.12, 0.10) * lm * lm;
stone += float3(1.0, 0.66, 0.30) * rim * (0.55 + 0.25 * sw);
stone = lerp(stone, sky * 1.15 + sunc * 0.18, op);
float3 o = lerp(sky, stone, fin);
o *= 1.0 - 0.48 * below;
float gx = abs(c.x - sun.x) / (0.02 + 0.25 * max(c.y - wy, 0.0));
float glit = step(0.975, bc_hash(floor(c * float2(240.0, 700.0)) + float2(floor(q11 * 5.0), 0.0))) * smoothstep(1.0, 0.0, gx) * below;
o += sunc * glit * (0.30 + 0.50 * q21 + 0.30 * sw);
float lit = 0.25 + 0.75 * exp(-length(c - sun) * 3.5);
float dust = drm_mote(c + float2(q11 * 0.004, -q11 * 0.003), 0.030, q11 * 0.5, 1.0) * 0.55 + drm_mote(c + float2(q11 * 0.007, -q11 * 0.002), 0.050, q11 * 0.35, 5.0);
o += float3(1.0, 0.80, 0.50) * dust * lit * 0.30 * (1.0 - below);
float2 mc = float2(-0.27 + 0.02 * sin(q11 * 0.29), 0.02 + 0.015 * sin(q11 * 0.21));
float2 ml = (c - mc) / float2(0.05, 0.11) / (1.0 - 0.25 * q1);
float midg = drm_mote(ml * 0.06, 0.010, q11 * 5.0, 9.0) * smoothstep(1.0, 0.4, length(ml));
o += float3(1.0, 0.85, 0.55) * midg * 0.45;
s = o;
""")

# ================================================================= glowmoor
# The moor at night (the venue's own hill country) glowing from inside. The field of cottongrass (bc_dream: a backlit
# photograph, the tufts keyed off the grass) fills the lower two thirds, swaying in slow waves; each tuft glows mint
# and violet, a wave of light running across the field on each kick (small: the tufts only); a soft halo round them.
# Two heads close up at the right sway in front, glowing. Glow-worm lights drift up and blink on the hats. Every four
# bars a pine marten's eyes shine out of the grass somewhere, blink, and are gone. The drop: a swell of light runs
# through the whole field.
src("glowmoor", "The moor glowing", "cottongrass glowing mint and violet at night, a wave of light on the kick, glow-worms drifting, a pine marten's eyes in the grass",
    "new (dreamy): photographs of cottongrass (bc_dream)",
    ["drm_sheet", "drm_light", "drm_motes", "hash", "mx_kicks", "mx_beat"],
    """float sw = drm_swell();
float3 o = float3(0.006, 0.008, 0.026) + float3(0.010, 0.030, 0.040) * smoothstep(-0.28, 0.0, c.y);
o += float3(0.75, 0.85, 1.0) * step(0.9975, bc_hash(floor(c * 260.0))) * (0.25 + 0.45 * q21) * smoothstep(-0.05, -0.20, c.y);
float wave = sin(c.x * 5.0 + q11 * 0.9) * 0.5 + 0.5;
float2 fq = float2(abs(frac((c.x + 0.81) / 0.63 * 0.5) * 2.0 - 1.0), (c.y - 0.28) / 0.46 + 1.0);
fq.x += 0.012 * sin(q11 * 0.8 + fq.y * 5.0 + c.x * 3.0) * fq.y;
float3 f = drm_cell(fq, 0.0);
float3 fh = drm_cell(fq + float2(0.012, 0.004), 0.0) + drm_cell(fq - float2(0.012, 0.004), 0.0);
float run = frac(c.x * 0.6 - mx_kicks() * 0.25);
float kw = exp(-run * 9.0) * 0.30;
float3 hue = lerp(float3(0.30, 1.0, 0.82), float3(0.72, 0.48, 1.0), saturate(wave * 0.8 + 0.4 * sin(c.y * 9.0 + q11 * 0.3)));
float g = f.x * (0.50 + 0.12 * wave + kw + 0.45 * sw * smoothstep(0.0, 0.3, 1.0 - abs(frac(c.x * 0.5 - (1.0 - q23) * 0.8) - 0.5) * 2.0));
o += hue * g + hue * fh.x * 0.14 * (1.0 + sw);
o += float3(0.010, 0.040, 0.045) * f.y + float3(0.04, 0.16, 0.12) * f.z * f.z * 0.25;
float2 hq = (c - float2(0.30, 0.31)) / 0.46;
hq.x += 0.03 * sin(q11 * 0.6) * (0.5 - hq.y);
float3 hd = drm_cell(hq + float2(0.5, 0.5), 3.0);
float3 hg = lerp(float3(0.70, 1.0, 0.92), float3(0.85, 0.72, 1.0), 0.5 + 0.5 * sin(q11 * 0.4));
o = lerp(o, float3(0.004, 0.012, 0.010) + float3(0.02, 0.12, 0.08) * hd.z, hd.y * 0.75);
o += hg * hd.x * hd.x * (0.75 + 0.10 * q1 + 0.30 * sw) * (1.0 - hd.z) + hg * hd.y * (1.0 - hd.z) * 0.06;
float gw = drm_mote(c + float2(q11 * 0.003, q11 * 0.006), 0.045, q11 * 0.6, 3.0) + drm_mote(c * 1.4 + float2(-q11 * 0.002, q11 * 0.008), 0.040, q11 * 0.5, 8.0);
o += float3(0.70, 1.0, 0.35) * gw * (0.35 + 0.40 * q21);
float mbar = floor(mx_beat() / 16.0);
float mon = smoothstep(0.0, 0.08, frac(mx_beat() / 16.0)) * (1.0 - smoothstep(0.30, 0.40, frac(mx_beat() / 16.0)));
float2 me = float2(-0.38 + 0.55 * bc_hash(float2(mbar, 4.0 + q12)), 0.05 + 0.15 * bc_hash(float2(mbar, 9.0)));
float blink = step(0.06, abs(frac(q11 * 0.37 + q12) - 0.5));
float2 ed = (c - me) * float2(1.0, 1.0 / max(blink, 0.15));
float eyes = exp(-dot(ed - float2(0.012, 0.0), ed - float2(0.012, 0.0)) * 90000.0) + exp(-dot(ed + float2(0.012, 0.0), ed + float2(0.012, 0.0)) * 90000.0);
o += float3(0.85, 1.0, 0.45) * eyes * mon * 0.9;
s = o;
""")

# ================================================================= chairsky
# Monobloc heaven: the white garden chairs (bc_homeplace, the cut-out chair) and the green bench floating up through a
# dawn sky, deep blue at the top to lilac and peach low down, two layers of real cumulus (bc_dream) drifting across,
# lit pink and gold from below. Four chairs at four depths, each rising slowly (about a minute to cross), swaying,
# turning gently, bobbing on the beat and tipping on the kick; the bench far off. The near clouds pass in front of the
# far chairs. The drop spins every chair round once and the low sky swells.
src("chairsky", "Monobloc heaven", "white garden chairs and the green bench floating up through a dawn sky of cumulus, bobbing on the beat, spun round on the drop",
    "new (dreamy): the monobloc chair and bench from bc_homeplace, cumulus photographs (bc_dream)",
    ["hp_sheet", "drm_sheet", "drm_light", "rot", "mx_beat"],
    """float sw = drm_swell();
float h = saturate((0.28 - c.y) / 0.56);
float3 o = lerp(float3(0.50, 0.30, 0.30), float3(0.24, 0.16, 0.32), smoothstep(0.0, 0.45, h));
o = lerp(o, float3(0.03, 0.045, 0.14), smoothstep(0.40, 1.0, h));
o += float3(0.45, 0.28, 0.16) * exp(-length((c - float2(-0.20, 0.34)) * float2(0.7, 1.4)) * 4.0) * (0.35 + 0.35 * sw);
float2 cf = drm_cloud(float2(c.x * 2.2 - q11 * 0.006, (c.y + 0.34) * 2.0), 0.0);
o = lerp(o, lerp(float3(0.18, 0.13, 0.28), float3(0.78, 0.55, 0.52), cf.x) * (0.55 + 0.35 * (1.0 - h)), cf.y * 0.55);
float bt = mx_beat();
float bob = 0.006 * sin(bt * 3.1416);
float spin = 6.2832 * smoothstep(0.0, 1.0, saturate((1.0 - q23) * 1.3)) * step(0.5, q24);
float2 bq = (c - float2(0.30 - frac(q11 * 0.006 + q12) * 1.0 + 0.3, 0.05 - frac(q11 * 0.009 + 0.3) * 0.5 + 0.2)) / 0.09;
float4 bn = hp_cell(bc_rot(bq, 0.2 * sin(q11 * 0.13)), 8.0);
o = lerp(o, bn.xyz * float3(0.45, 0.50, 0.62) * 0.55, bn.w * 0.8);
float4 ch = float4(0.0, 0.0, 0.0, 0.0);
float2 p0 = float2(-0.30, 0.40 - frac(q11 * 0.014 + 0.10) * 0.90);
ch = hp_cell(bc_rot((c - p0 - float2(0.02 * sin(q11 * 0.21), bob)) / 0.085, 0.4 * sin(q11 * 0.17) + spin + 0.15 * q1), 0.0);
o = lerp(o, ch.xyz * float3(0.55, 0.55, 0.72) * 0.75, ch.w * 0.85);
float2 p1 = float2(0.22, 0.40 - frac(q11 * 0.016 + 0.55) * 0.90);
ch = hp_cell(bc_rot((c - p1 - float2(0.03 * sin(q11 * 0.19 + 2.0), -bob)) / 0.11, 0.5 * sin(q11 * 0.15 + 1.0) - spin - 0.15 * q1), 0.0);
o = lerp(o, ch.xyz * float3(0.62, 0.60, 0.76) * 0.80, ch.w * 0.9);
float2 cn = drm_cloud(float2(c.x * 1.1 - q11 * 0.012, (c.y + 0.02) * 1.6), 1.0);
o = lerp(o, lerp(float3(0.22, 0.15, 0.30), float3(1.0, 0.70, 0.58), cn.x) * (0.62 + 0.20 * sw), cn.y * 0.80);
float2 p2 = float2(-0.08 + 0.05 * sin(q11 * 0.05), 0.46 - frac(q11 * 0.020 + 0.80) * 1.00);
ch = hp_cell(bc_rot((c - p2 - float2(0.0, bob * 1.5)) / 0.15, 0.35 * sin(q11 * 0.12 + 2.0) + spin + 0.12 * q1), 0.0);
o = lerp(o, ch.xyz * lerp(float3(0.62, 0.58, 0.78), float3(1.0, 0.86, 0.76), ch.x) * 0.85, ch.w);
float2 p3 = float2(0.36 - 0.04 * sin(q11 * 0.07), 0.52 - frac(q11 * 0.024 + 0.35) * 1.15);
ch = hp_cell(bc_rot((c - p3 - float2(0.0, -bob * 2.0)) / 0.20, 0.30 * sin(q11 * 0.10 + 4.0) - spin - 0.10 * q1), 0.0);
o = lerp(o, ch.xyz * lerp(float3(0.62, 0.58, 0.78), float3(1.0, 0.86, 0.76), ch.x) * 0.88, ch.w);
s = o;
""")

# ================================================================= cardleaves
# The court cards (bc_courts: the Cloisters cards and Jean Dodal's courts) falling like leaves through a garden's
# dappled light. Five cards at five depths, each drifting down (half a minute to a minute to cross), rocking side to
# side like a falling leaf, turning over and over (the plain old backs, paper with a faint marbling, show as they turn).
# A new hand of courts on each drop; the kick flutters them, the drop's gust lifts them all and the light swells.
src("cardleaves", "Courts like leaves", "the old court cards falling like leaves through dappled light, rocking and tumbling, lifted by a gust on the drop",
    "new (dreamy): the courts from bc_courts (the Cloisters cards, Jean Dodal)",
    ["cr_courts", "drm_light", "drm_motes", "rot", "hash"],
    """float sw = drm_swell();
float2 wq = c * float2(0.07, 0.10) + float2(q11 * 0.0006, q11 * 0.0003);
float wn = tex2D(sampler_noise_lq, wq).x * 0.6 + tex2D(sampler_noise_lq, wq * 2.3 + float2(0.3, 0.1)).x * 0.4;
float3 o = float3(0.0, 0.0, 0.0);
o = lerp(float3(0.025, 0.042, 0.034), float3(0.10, 0.095, 0.045), smoothstep(0.15, 0.95, wn));
o += float3(0.10, 0.09, 0.04) * smoothstep(-0.28, 0.28, -c.y) * 0.5;
float bk = drm_mote(c + float2(q11 * 0.002, 0.0), 0.11, q11 * 0.3, 2.0);
o += float3(0.85, 0.80, 0.50) * bk * 0.16 * (1.0 + sw);
float gust = -0.18 * sw;
float hand = floor(q24 + q12 * 8.0);
float fl = 0.0;
float sx = 0.0;
float2 lp = float2(0.0, 0.0);
float kk = 0.0;
float3 cc = float3(0.0, 0.0, 0.0);
float ft = frac(q11 * 0.013 + 0.15);
lp = float2(-0.30 + 0.07 * sin(ft * 9.0), -0.42 + ft * 0.84 + gust);
fl = q11 * 0.23 + 1.0;
sx = cos(fl);
kk = frac((hand + 0.0) / 8.0) * 8.0;
lp = bc_rot(c - lp, -0.45 * sin(ft * 9.0 + 1.2) - 0.10 * q1) / 0.22;
cc = cr_court(float2(lp.x / max(abs(sx), 0.06), lp.y), floor(kk));
o = lerp(o, lerp(float3(0.56, 0.50, 0.40) * (0.80 + 0.20 * tex2D(sampler_noise_lq, lp * 0.05).x) * (1.0 - 0.35 * dot(cc, float3(0.3, 0.55, 0.15))), cc * float3(0.86, 0.80, 0.68), step(0.0, sx)) * (0.55 + 0.30 * abs(sx)), step(0.04, max(cc.x, max(cc.y, cc.z))) * step(abs(lp.x), 0.29 * abs(sx)));
ft = frac(q11 * 0.016 + 0.60);
lp = float2(0.28 + 0.08 * sin(ft * 8.0 + 2.0), -0.45 + ft * 0.90 + gust);
fl = q11 * 0.19 + 3.0;
sx = cos(fl);
kk = frac((hand + 3.0) / 8.0) * 8.0;
lp = bc_rot(c - lp, -0.50 * sin(ft * 8.0 + 3.0) + 0.10 * q1) / 0.28;
cc = cr_court(float2(lp.x / max(abs(sx), 0.06), lp.y), floor(kk));
o = lerp(o, lerp(float3(0.56, 0.50, 0.40) * (0.80 + 0.20 * tex2D(sampler_noise_lq, lp * 0.05).x) * (1.0 - 0.35 * dot(cc, float3(0.3, 0.55, 0.15))), cc * float3(0.86, 0.80, 0.68), step(0.0, sx)) * (0.60 + 0.30 * abs(sx)), step(0.04, max(cc.x, max(cc.y, cc.z))) * step(abs(lp.x), 0.29 * abs(sx)));
ft = frac(q11 * 0.020 + 0.35);
lp = float2(0.0 + 0.10 * sin(ft * 7.0 + 4.0), -0.50 + ft * 1.00 + gust * 1.3);
fl = q11 * 0.16 + 5.0;
sx = cos(fl);
kk = frac((hand + 5.0) / 8.0) * 8.0;
lp = bc_rot(c - lp, -0.55 * sin(ft * 7.0 + 5.0) - 0.08 * q1) / 0.36;
cc = cr_court(float2(lp.x / max(abs(sx), 0.06), lp.y), floor(kk));
o = lerp(o, lerp(float3(0.56, 0.50, 0.40) * (0.80 + 0.20 * tex2D(sampler_noise_lq, lp * 0.05).x) * (1.0 - 0.35 * dot(cc, float3(0.3, 0.55, 0.15))), cc * float3(0.90, 0.84, 0.72), step(0.0, sx)) * (0.62 + 0.30 * abs(sx)), step(0.04, max(cc.x, max(cc.y, cc.z))) * step(abs(lp.x), 0.29 * abs(sx)));
float3 dp = float3(1.0, 0.92, 0.70) * smoothstep(0.50, 0.75, tex2D(sampler_noise_lq, c * 0.11 + float2(q11 * 0.0012, 0.0)).x) * 0.10 * (1.0 + sw);
s = o + dp;
""")

# ================================================================= dawnflock
# First light at the Brown Mountain Diamond (bc_bmd: the venue's own photograph of its lane, farmhouse, wall and trees,
# the sky cut out of it), looking up from the lane: the treetops and the farmhouse dark against a dawn sky, deep blue at
# the top through mauve to peach low down, a little cumulus lit pink. A murmuration of starlings turns over the trees, a
# dark living cloud changing shape, a band of it flashing pale as the birds turn on each snare, startling outward on the
# kick. The diamond of lights by the gate still chases round each bar, paler in the dawn. The drop: the sun comes up
# behind the trees, a swell of light from the low right.
src("dawnflock", "Dawn over the Brown Mountain", "first light over the venue's lane and farmhouse, a murmuration of starlings turning over the trees, the diamond still lit",
    "new (dreamy): the venue's own photograph of its lane (bc_bmd), cumulus (bc_dream)",
    ["twn_bmd", "drm_sheet", "drm_light", "hash", "mx_beat", "mx_kicks"],
    """float sw = drm_swell();
float zoom = 1.0 + 0.06 * (0.5 - 0.5 * cos(q4 * 0.02 + q12 * 6.0));
float2 pc = c / zoom;
float h = saturate((0.20 - c.y) / 0.48);
float3 sky = lerp(float3(0.60, 0.36, 0.30), float3(0.34, 0.22, 0.36), smoothstep(0.0, 0.45, h));
sky = lerp(sky, float3(0.05, 0.06, 0.17), smoothstep(0.45, 1.0, h));
float sd = length((c - float2(0.34, 0.02)) * float2(0.8, 1.5));
sky += float3(1.0, 0.62, 0.36) * exp(-sd * 4.0) * (0.22 + 0.45 * sw) + float3(1.0, 0.85, 0.60) * exp(-sd * 14.0) * 0.6 * sw;
float2 cl = drm_cloud(float2(c.x * 1.4 - q11 * 0.003, (c.y + 0.36) * 2.6), 1.0);
sky = lerp(sky, lerp(float3(0.26, 0.17, 0.30), float3(0.98, 0.62, 0.56), cl.x) * 0.70, cl.y * 0.55 * smoothstep(-0.02, -0.12, c.y));
float2 fc = float2(0.10 + 0.18 * sin(q11 * 0.05 + q12 * 6.0), -0.17 + 0.03 * sin(q11 * 0.083));
float2 fp = (c - fc) * (1.0 + 0.10 * q1) * 1.5;
float fa = atan2(fp.y, fp.x);
float edge = 1.0 + 0.30 * sin(fa * 2.0 + q11 * 0.35) + 0.18 * sin(fa * 3.0 - q11 * 0.27 + q12 * 5.0);
float fr = length(fp * float2(3.4, 7.5) * float2(1.0 + 0.25 * sin(q11 * 0.13), 1.0 - 0.20 * sin(q11 * 0.11)));
float dens = smoothstep(edge, edge * 0.45, fr) * (0.55 + 0.45 * smoothstep(0.0, 0.8, sin(fp.x * 18.0 + fp.y * 9.0 + q11 * 0.6) * 0.5 + 0.5));
float2 bg = c / 0.0052;
float2 bc = floor(bg);
float2 bj = frac(bg) - float2(0.5, 0.5) - (float2(bc_hash(bc), bc_hash(bc + float2(7.0, 3.0))) - float2(0.5, 0.5)) * 0.9;
float bird = smoothstep(0.42, 0.20, length(bj * float2(0.8, 1.6))) * step(bc_hash(bc + float2(1.0, 9.0)), dens);
float shim = smoothstep(0.80, 1.0, sin(dot(fp, float2(26.0, 10.0)) - (q20 - q19) * 2.2 - q11 * 0.8) * 0.5 + 0.5);
float3 bcol = lerp(float3(0.035, 0.025, 0.05), float3(0.78, 0.66, 0.66), shim * 0.85);
sky = lerp(sky, bcol, bird * 0.9);
float2 lq = float2(pc.x + 0.5, (pc.y + 0.14) / 0.75);
float3 v = twn_lane(lq);
float fin = twn_in(v) * (1.0 - twn_open(v)) * smoothstep(0.0, 0.16, lq.y);
float3 t = twn_tone(v);
float lm = dot(t, float3(0.3, 0.55, 0.15));
float3 land = lerp(float3(0.06, 0.06, 0.13), float3(0.42, 0.30, 0.30), lm * lm) * (0.80 + 0.40 * sw);
land = lerp(land, t * 0.30, 0.25);
float3 o = lerp(sky, land, fin);
float2 dscr = float2(-0.175, 0.201) * zoom;
float dsz = 0.205 * zoom * (1.0 + 0.03 * q1);
float2 dq = (c - dscr) / dsz + float2(0.5, 0.485);
float3 led = twn_dia(dq) * 1.6;
float da = atan2(dq.y - 0.485, dq.x - 0.5) / 6.28318 + 0.5;
float head = frac(da - mx_beat() * 0.25);
o = max(o, led * (0.45 + 0.20 * q1) * (0.40 + 0.60 * exp(-head * 7.0)));
s = o;
""")


# ================================================================= LOOKS
# Each multiplies its colour by drm_calm() (the kick's pop at 8%, see THE LIGHT above) and swells on the drop.
LOOKS = {
    # soft focus: a third of the picture's own blur over it, the highlights (above 18% in the small blur, above 10% in
    # the wide one) blooming into halos tinted warm, screen-blended so nothing goes past white; the halo breathes a
    # little on the kick and swells on the drop
    "bloom": dict(label="bloom", about="soft focus: highlights bloom into wide warm halos, breathing on the kick, swelling on the drop",
                  origin="new (dreamy)", needs=["drm_light"], code="""    float3 bsh = lerp(tex2D(sampler_main, u).xyz, GetBlur1(u), 0.30);
    float3 bb1 = GetBlur1(u);
    float3 bb2 = GetBlur2(u);
    float bsw = drm_swell();
    float3 bhal = max(bb1 - float3(0.18, 0.18, 0.18), float3(0.0, 0.0, 0.0)) * 0.8 + max(bb2 - float3(0.10, 0.10, 0.10), float3(0.0, 0.0, 0.0)) * (1.0 + 0.10 * q1 + 0.9 * bsw);
    bhal = saturate(bhal * float3(1.0, 0.86, 0.76));
    col = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - saturate(bsh)) * (float3(1.0, 1.0, 1.0) - bhal);
    col *= drm_calm();
"""),
    # a faded print: the frame weaving a little in the gate, a quarter softened, highlights rolled off, red-orange
    # halation round the bright parts, the blacks lifted to a plum and the whites to cream, a warm light leak drifting
    # along the bottom (swelling on the drop), fine grain
    "haze": dict(label="film haze", about="a faded print: lifted blacks, creamy highlights, red halation, a light leak, grain, gate weave",
                 origin="new (dreamy)", needs=["drm_light", "hash"], code="""    float2 hu = u + float2(0.0012 * sin(q11 * 1.3), 0.0010 * sin(q11 * 0.9 + 1.0));
    float3 hs = lerp(tex2D(sampler_main, hu).xyz, GetBlur1(hu), 0.25);
    float hbl = dot(GetBlur2(hu), float3(0.3, 0.55, 0.15));
    hs = saturate(hs * 1.45 / (float3(1.0, 1.0, 1.0) + 0.45 * hs));
    hs += float3(1.0, 0.36, 0.18) * max(hbl - 0.15, 0.0) * 0.7;
    hs = lerp(float3(0.045, 0.028, 0.050), float3(0.96, 0.92, 0.82), saturate(hs));
    float2 hlp = (uv - float2(0.15 + 0.20 * sin(q11 * 0.045 + q12 * 6.0), 1.02)) * float2(1.0, 2.2);
    hs += float3(1.0, 0.42, 0.22) * exp(-dot(hlp, hlp) * 5.0) * (0.10 + 0.12 * drm_swell());
    hs += float3(1.0, 0.90, 0.80) * drm_swell() * 0.05;
    hs += (bc_hash(floor(uv * texsize.xy * 0.5) + float2(floor(q11 * 24.0), 3.0)) - 0.5) * 0.035;
    col = hs * drm_calm();
"""),
    # light shafts: a sun drifting slowly along the top of the picture, the picture's bright parts streaming towards it
    # (ten taps of the small blur along the line to it), broken into shafts; dust motes turning in the shafts, lit only
    # where the light is. The shafts swell on the drop
    "sunbeams": dict(label="sunbeams", about="light shafts from a sun drifting along the top, dust motes turning in them, swelling on the drop",
                     origin="new (dreamy)", needs=["drm_light", "drm_motes"], code="""    float3 sbs = lerp(tex2D(sampler_main, u).xyz, GetBlur1(u), 0.2);
    float2 sbl = float2(0.5 + 0.28 * sin(q11 * 0.04 + q12 * 6.0), 0.06 + 0.04 * sin(q11 * 0.06));
    float2 sbd = (sbl - u) / 10.0;
    float2 sbu = u;
    float3 sba = float3(0.0, 0.0, 0.0);
    float sbw = 1.0;
    for (int sbi = 0; sbi < 10; sbi++)
    {
        sbu += sbd;
        sba += max(GetBlur1(sbu) - float3(0.10, 0.10, 0.10), float3(0.0, 0.0, 0.0)) * sbw;
        sbw *= 0.86;
    }
    float sbang = atan2((u.y - sbl.y) * 0.75, u.x - sbl.x);
    float sbsh = 0.45 + 0.55 * tex2D(sampler_noise_lq, float2(sbang * 0.9 + q11 * 0.006, 0.3)).x;
    sba *= 0.20 * sbsh * (1.0 + 0.8 * drm_swell());
    float sblum = dot(sba, float3(0.3, 0.55, 0.15));
    float sbm = drm_mote(uv * aspect.xy + float2(q11 * 0.003, -q11 * 0.002), 0.022, q11 * 0.4, 6.0);
    col = sbs + sba * float3(1.0, 0.84, 0.58) + float3(1.0, 0.90, 0.65) * sbm * saturate(sblum * 5.0) * 0.5;
    col *= drm_calm();
"""),
    # pastel Ceefax: the picture in soft round cells (64 x 48), each cell's size following its brightness smoothly
    # (no hard threshold: cells swell and shrink as the picture changes) and breathing in a slow wave across the page;
    # the colours lifted to pastel; a deep violet page between them. Like teletext, the threshold rises with the
    # screen's brightness so a bright picture cannot light the whole page
    "candyfax": dict(label="pastel Ceefax", about="pastel Ceefax: round soft cells in candy colours, breathing in and out instead of snapping",
                     origin="new (dreamy), after 54 Errortext Wall", needs=["drm_light"], code="""    float2 cxg = u * float2(64.0, 48.0);
    float2 cxi = floor(cxg);
    float2 cxf = frac(cxg) - float2(0.5, 0.5);
    float2 cxu = (cxi + float2(0.5, 0.5)) / float2(64.0, 48.0);
    float3 cxs = tex2D(sampler_main, cxu).xyz * 0.6 + GetBlur1(cxu) * 0.6;
    float cxl = max(cxs.x, max(cxs.y, cxs.z));
    float3 cxm = GetBlur2(float2(0.25, 0.3)) + GetBlur2(float2(0.75, 0.3)) + GetBlur2(float2(0.25, 0.7)) + GetBlur2(float2(0.75, 0.7)) + GetBlur2(float2(0.5, 0.5));
    float cxth = 0.08 + 0.7 * max(dot(cxm, float3(0.3, 0.55, 0.15)) / 5.0 - 0.10, 0.0);
    float cxr = saturate((cxl - cxth) * 2.5);
    cxr = cxr * (0.88 + 0.12 * sin(q11 * 1.6 - (cxi.x * 0.7 + cxi.y) * 0.25) + 0.06 * q1);
    float cxk = 0.44 * cxr;
    float cxd = length(max(abs(cxf) - float2(cxk, cxk) * 0.45, float2(0.0, 0.0))) - cxk * 0.55;
    float cxsh = smoothstep(0.05, -0.05, cxd) * step(0.02, cxr);
    float3 cxc = lerp(cxs / max(cxl, 0.02), float3(1.0, 1.0, 1.0), 0.38) * (0.50 + 0.40 * saturate(cxl));
    col = lerp(float3(0.05, 0.03, 0.09) + float3(0.02, 0.01, 0.03) * GetBlur2(u), cxc, cxsh);
    col *= drm_calm();
"""),
}

# ================================================================= PALETTES
# Each stop no brighter than its place on the scale (check_palette), the darkest near black.
PALETTES = {
    "pastel": dict(label="pastel", about="lilac, orchid, rose, peach and mint: sugared almonds", origin="new (dreamy)",
                   stops=[(0.0, 0.0, 0.01), (0.16, 0.12, 0.30), (0.54, 0.29, 0.55), (0.88, 0.44, 0.60), (0.96, 0.75, 0.60), (0.80, 0.98, 0.95)]),
    "golden": dict(label="golden hour", about="dusk rose, amber and gold: the last of the sun", origin="new (dreamy)",
                   stops=[(0.004, 0.001, 0.0), (0.30, 0.10, 0.10), (0.80, 0.38, 0.12), (1.0, 0.70, 0.32), (1.0, 0.95, 0.80)]),
    "dawn": dict(label="dawn", about="the blue before dawn, mauve, apricot and the first light", origin="new (dreamy)",
                 stops=[(0.0, 0.002, 0.018), (0.10, 0.14, 0.42), (0.62, 0.36, 0.58), (1.0, 0.62, 0.52), (1.0, 0.93, 0.78)]),
    "kodak": dict(label="Kodak fade", about="a faded holiday print: teal shadows, rosy mids, creamy yellow highlights", origin="new (dreamy)",
                  mix=0.9, stops=[(0.0, 0.003, 0.006), (0.14, 0.18, 0.20), (0.56, 0.40, 0.38), (0.86, 0.70, 0.50), (0.95, 0.90, 0.74)]),
    "candy": dict(label="candy", about="hard steps in candy colours: grape, periwinkle, candy pink, mint, lemon (pastel Ceefax)",
                  origin="new (dreamy)", steps=True, keep=0.0,
                  stops=[(0.0, 0.0, 0.0), (0.20, 0.10, 0.38), (0.24, 0.30, 0.64), (0.82, 0.31, 0.58), (0.38, 0.80, 0.68), (0.98, 0.80, 0.52)]),
}

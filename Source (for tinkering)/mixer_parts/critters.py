"""Mixer SOURCES: Irish wild animals at night, and the farm (30 Nov 2026, overnight). Benji's must-haves: the red squirrel,
the badger, the mink and the pine marten; then cows and sheep (a Friesian, a beef cow, a blackface ram for Brown
Mountain). He had the sideways walkers (herd, chase) cut, so nothing here walks across the screen: the animals face the
camera, climb, peer round a trunk, come out of a hole, glide towards you, stare out of the fog.

    squirrel   a red squirrel spiralling up an oak trunk at night, a step round per beat, the camera climbing with it; on
               every fourth bar a squirrel peers round the trunk, eyes glinting; on the drop it leaps off, down past you
    sett       a badger sett in a torch beam: the badger comes up out of the hole over the phrase, sniffing on the kick,
               eyes glinting on the hats; on the drop its face right up at the lens; every other eight bars the trail
               camera's own frame in night-vision green
    mink       a mink at the river at night: standing in the shallows facing you, its reflection rippling, a ring out on
               each kick; in the phrase's second half its head glides towards you through the water, a V of wake behind;
               it dives on the drop
    marten     a pine wood at night: eyes in the dark between the trunks, blinking on the beat, and every four bars a
               torch finds the pine marten (peering round a trunk, standing, up on a branch); on the drop it bounds at you
    fogherd    cows and sheep in the fog at night: the herd's eyes in the headlights, and every four bars a face (the
               Friesian, the beef cow, the blackface ram) coming slowly out of the fog to stare; headlights sweep on the drop

The pictures are photographs, cut out (photo_tools/trace_plus.swift) into critter_cells/ and tiled by
critter_cells/make_sheet.sh into textures/bc_critters.png (5 x 4 cells of 512 px, greyscale: 0 background, 64..255 the
photograph's own tones), so each source costs one texture unit, as a front and as a back. ARTWORK SOURCES.txt lists them.
Cells: 0 squirrel climbing (head down; flipped here), 1 leaping, 2 face on, 3 sitting, 4 oak bark, 5 badger face, 6 badger
close up, 7 badger on a night camera, 8 sett entrance, 9 marten peering, 10 mink face, 11 mink in water, 12 mink upright,
13 marten face on, 14 marten on a branch, 15 Friesian, 16 beef cow, 17 blackface ram, 18 blackface ewe, 19 mink swimming.

THE PART CONTRACT at the top of mixer.py holds: each sets s from c, reads only the shared q-variables and the beat clock
(bt_*, falling back on the kick count with no tempo), sits on near black. The kick, snare and hats move small things
(a nudge, a ripple, a glint); only the drop changes a large area. A torch beam or fog moves slowly, never a flash.
"""
from mixer import _indent

NEEDS = {
    # crt_cell(p, k): cell k of bc_critters.png, p centred (-0.5..0.5 is the cell, y down), 0 outside
    "crt_sheet": """sampler sampler_fw_bc_critters;
float crt_cell(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(k / 5.0 + 0.001);
    float col = k - row * 5.0;
    return tex2D(sampler_fw_bc_critters, float2((col + q.x) * 0.2, (row + q.y) * 0.25)).x * inb;
}
float crt_tone(float v)
{
    return saturate((v - 0.25) / 0.75) * step(0.12, v);
}
float crt_tri(float x)
{
    return abs(frac(x * 0.5) * 2.0 - 1.0);
}
float3 crt_bark(float2 p)
{
    float b = crt_cell(float2(crt_tri(p.x) * 0.62 - 0.31, crt_tri(p.y) * 0.84 - 0.42), 4.0);
    return float3(0.42, 0.33, 0.25) * crt_tone(b);
}
""",
    # the beat clock: beats into the phrase (0..64, smooth), and the same eased so it steps on each beat; with no
    # tempo yet, the kick count (eased) stands in
    "crt_beat": """float crt_pb()
{
    float k = q2 - q1;
    return bt_lock > 0.0 ? bt_phrasepos * 4.0 : k - 64.0 * floor(k / 64.0);
}
float crt_step(float x)
{
    return floor(x) + smoothstep(0.0, 0.3, frac(x));
}
float crt_sincedrop()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
""",
    # a glint on a pair of eyes: e1, e2 the eyes in the cell's own coordinates, sp the cell position, sz the glint size
    "crt_eyes": """float crt_eyes(float2 sp, float2 e1, float2 e2, float sz)
{
    float2 d1 = (sp - e1) / sz;
    float2 d2 = (sp - e2) / sz;
    return exp(-dot(d1, d1)) + exp(-dot(d2, d2));
}
""",
}
NEED_DEPS = {"crt_eyes": ["crt_sheet"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= squirrel
# The trunk stands in the middle, a cylinder of oak bark lit from the left by the moon; the camera climbs with the
# squirrel, so the bark slides down. The squirrel (the climbing photograph turned head up) goes a quarter of the way round
# the trunk on every beat and is hidden while it is round the back. In the fourth bar of every four, a squirrel face
# slides out from behind the trunk's right edge, holds and goes back; its eyes glint on the hats. On the drop the climber
# leaps off down to the left, growing as it comes past the camera. Two far trunks stand very dim in the mist.
src("squirrel", "Red squirrel", "a red squirrel spiralling up an oak trunk at night, peering round it, leaping off on the drop",
    "new: photographs of red squirrels (climbing, leaping, face on) and oak bark",
    ["crt_sheet", "crt_beat", "crt_eyes", "hash"],
    """float pb = crt_pb();
float bst = crt_step(pb);
float cdrop = crt_sincedrop();
float sR = 0.105;
float tx = c.x - 0.015 * sin(q11 * 0.07);
float climb = bst * 0.045 + q11 * 0.004;
float sxr = clamp(tx / sR, -1.0, 1.0);
float sth = asin(sxr);
float slit = saturate(0.18 + 0.82 * cos(sth + 0.75));
float3 tr = crt_bark(float2(sth * 0.55, (c.y - climb) * 1.6)) * slit;
tr += float3(0.20, 0.24, 0.32) * smoothstep(0.80, 0.98, -sxr) * 0.25;
float tin = smoothstep(sR + 0.002, sR - 0.002, abs(tx));
float3 o = float3(0.006, 0.008, 0.012) + float3(0.012, 0.014, 0.02) * saturate(0.5 - c.y * 1.5);
float2 fx = float2(c.x + 0.36, c.x - 0.40);
float3 far1 = crt_bark(float2(fx.x * 9.0, (c.y - climb * 0.4) * 1.2)) * 0.22 * smoothstep(0.045, 0.040, abs(fx.x));
float3 far2 = crt_bark(float2(fx.y * 11.0 + 0.3, (c.y - climb * 0.3) * 1.2)) * 0.16 * smoothstep(0.035, 0.030, abs(fx.y));
o += far1 + far2;
o = lerp(o, tr, tin);
float sphi = bst * 1.5708 + q12 * 6.2832;
float scs = cos(sphi);
float ssn = sin(sphi);
float sleap = step(cdrop, 1.4);
float shide = step(scs, 0.0) * tin;
float sw = 0.24 * (0.40 + 0.60 * abs(scs));
float2 sp = (c - float2(sR * ssn * 0.95, 0.02 * sin(bst * 3.1416))) / float2(sw, 0.36 * (1.0 + 0.04 * q1));
sp.y = -sp.y;
sp.x *= sign(scs + 0.001);
float sv = crt_cell(sp, 0.0) * (1.0 - shide) * (1.0 - sleap);
float st = crt_tone(sv);
float3 rust = lerp(float3(0.36, 0.11, 0.04), float3(1.0, 0.55, 0.24), st);
o = lerp(o, rust * st * (0.55 + 0.35 * saturate(scs + 0.5)), step(0.12, sv));
float pbar = pb - 16.0 * floor(pb / 16.0);
float pk = smoothstep(8.0, 8.6, pbar) * (1.0 - smoothstep(15.2, 15.9, pbar));
float2 pp = (c - float2(sR - 0.10 + 0.13 * pk, -0.06 + 0.01 * q1)) / 0.30;
float pv = crt_cell(pp, 2.0) * step(sR, tx) * step(0.01, pk);
float pt = crt_tone(pv);
float3 pcol = lerp(float3(0.25, 0.08, 0.03), float3(0.9, 0.5, 0.25), pt) * pt * 0.8;
pcol += float3(1.0, 0.72, 0.30) * crt_eyes(pp, float2(-0.075, -0.108), float2(0.12, -0.108), 0.018) * (0.25 + 0.5 * q21) * step(0.12, pv);
o = lerp(o, pcol, step(0.12, pv));
float lt = saturate(cdrop / 1.3);
float2 lpos = lerp(float2(0.06, -0.10), float2(-0.75, 0.30), lt * lt);
float lsz = 0.30 + 0.55 * lt;
float2 lp = (c - lpos) / lsz;
float lv = crt_cell(lp, 1.0) * sleap;
float lto = crt_tone(lv);
o = lerp(o, lerp(float3(0.30, 0.09, 0.03), float3(0.95, 0.48, 0.20), lto) * lto * 0.55, step(0.12, lv));
s = o;
""")

# ================================================================= sett
# The sett entrance (a photograph of one) fills the screen, lit only by a torch beam drifting slowly over the bank; the
# camera creeps in on the hole over the phrase. The badger comes up out of the hole over the first bars, hidden below
# the lip, sniffing up a little on each kick, its eyes catching the torch on the hats; it goes back down in the last bar.
# On the drop its face is right at the lens for a second and a half. Every other eight bars (by the visit), the trail
# camera's own frame instead, in night-vision green with its grain, the eyeshine pulsing on the hats.
src("sett", "Badger sett", "a badger coming up out of its sett in a torch beam, eyes glinting; face at the lens on the drop; trail-camera green",
    "new: photographs of a badger (face on, close up, on a trail camera) and a sett entrance",
    ["crt_sheet", "crt_beat", "crt_eyes", "hash"],
    """float pb = crt_pb();
float cdrop = crt_sincedrop();
float bz = 1.15 + 0.35 * smoothstep(0.0, 64.0, pb);
float2 hole = float2(0.040, 0.095);
float2 bp = c / bz + hole * (1.0 - 1.0 / bz) * 0.9;
float bg = crt_tone(crt_cell(bp, 8.0));
float2 tb = float2(0.20 * sin(q11 * 0.13), 0.08 * sin(q11 * 0.21 + 1.0)) + hole * 0.5;
float tl = 0.16 + 0.95 * exp(-dot(c - tb, c - tb) / 0.05);
float3 o = float3(0.34, 0.36, 0.28) * bg * bg * tl;
float be = smoothstep(1.0, 10.0, pb) * (1.0 - smoothstep(60.0, 63.5, pb));
float2 hc = (hole - hole * (1.0 - 1.0 / bz) * 0.9) * bz;
float bsz = 0.30 * bz;
float2 bpp = (c - float2(hc.x, hc.y + bsz * (0.62 - 0.55 * be) - 0.006 * q1)) / bsz;
float bv = crt_cell(bpp, 5.0) * step(c.y, hc.y + 0.040 * bz);
float bt = crt_tone(bv);
float btl = 0.25 + 0.75 * exp(-dot(c - tb, c - tb) / 0.06);
float3 bcol = lerp(float3(0.05, 0.05, 0.05), float3(0.80, 0.80, 0.74), bt * bt) * btl;
bcol += float3(0.75, 1.0, 0.85) * crt_eyes(bpp, float2(-0.275, -0.04), float2(-0.11, -0.05), 0.020) * (0.25 + 0.6 * q21);
o = lerp(o, bcol * 0.85, step(0.12, bv));
float cam = frac(floor(pb / 32.0 + q12 * 2.0) * 0.5);
float2 cp = c / 1.12;
float cv = crt_tone(crt_cell(cp, 7.0));
float cg = tex2D(sampler_noise_lq, c * 5.0 + float2(q11 * 3.1, q11 * 1.7)).x;
float3 ccol = float3(0.10, 0.42, 0.16) * (cv * 0.85 + 0.10 * cg) * (0.85 + 0.15 * step(0.5, frac(c.y * 140.0)));
ccol += float3(0.6, 1.0, 0.7) * crt_eyes(cp, float2(0.025, -0.115), float2(0.18, -0.115), 0.015) * (0.15 + 0.45 * q21);
o = lerp(o, ccol, step(0.25, cam));
float dw = step(cdrop, 1.6);
float dz = 0.80 + 0.20 * saturate(cdrop / 1.6);
float2 dp = (c - float2(0.0, -0.16)) / dz;
float dv = crt_cell(dp, 6.0);
float dt = crt_tone(dv);
float3 dcol = lerp(float3(0.03, 0.03, 0.03), float3(0.55, 0.55, 0.50), dt * dt) * (1.0 - 0.4 * saturate(cdrop / 1.6));
o = lerp(o, dcol, dw * step(0.12, dv));
s = o;
""")

# ================================================================= mink
# The river at night: black bank above the waterline, dark water below with a streak of moonlight broken by the waves.
# In the first half of the phrase the mink stands in the shallows facing you (the standing or the upright photograph, by
# the visit), its reflection rippling under it, a ring spreading on the water at each kick. In the second half only its
# head is above water, gliding at you out of the dark with a V of wake behind it. On the drop it dives: a splash ring and
# an empty river for a second.
src("mink", "Mink at the river", "a mink in the river at night facing you, its reflection rippling; its head gliding at you through the water; a dive on the drop",
    "new: photographs of American mink (standing in water, face, upright)",
    ["crt_sheet", "crt_beat", "crt_eyes", "mx_since"],
    """float pb = crt_pb();
float cdrop = crt_sincedrop();
float wl = 0.06;
float wd = max(c.y - wl, 0.0);
float2 wpp = float2(c.x / (wd + 0.03), 1.0 / (wd + 0.03));
float wn = tex2D(sampler_noise_lq, wpp * float2(0.02, 0.09) + float2(0.0, q11 * 0.08)).x;
float wn2 = tex2D(sampler_noise_lq, wpp * float2(0.03, 0.35) - float2(q11 * 0.01, q11 * 0.13)).x;
float msd = (c.x - 0.12 - (wn - 0.5) * 0.08 * (wd + 0.05) * 6.0) / (0.02 + wd * 0.35);
float mstreak = exp(-msd * msd) * smoothstep(0.50, 0.80, wn2);
float3 water = float3(0.010, 0.016, 0.026) + float3(0.35, 0.42, 0.55) * mstreak * 0.35;
float3 o = lerp(float3(0.004, 0.006, 0.008) + float3(0.01, 0.012, 0.016) * saturate(0.3 + c.y * 3.0), water, step(wl, c.y));
float swim = step(32.0, pb);
float dive = step(cdrop, 1.2);
float mk = 11.0 + step(0.5, frac(q12 * 3.0 + floor(pb / 64.0)));
float msz = 0.27 * (1.0 + 0.03 * q1);
float2 mp = (c - float2(0.0, wl - msz * 0.40)) / msz;
float rip = (wn - 0.5) * 0.06 * step(wl, c.y);
float mv = crt_cell(mp, mk) * step(c.y, wl + 0.004);
float mrv = crt_cell(float2(mp.x + rip, (wl - (c.y - wl) * 1.1 - (wl - msz * 0.40)) / msz), mk) * step(wl, c.y);
float stand = (1.0 - swim) * (1.0 - dive);
float mt = crt_tone(mv);
float3 mcol = lerp(float3(0.06, 0.035, 0.02), float3(0.70, 0.50, 0.36), mt) * mt * 0.9;
o = lerp(o, mcol, step(0.12, mv) * stand);
o += float3(0.25, 0.20, 0.16) * crt_tone(mrv) * 0.55 * stand * (0.6 + 0.4 * wn);
float rk = mx_since_kick();
float2 rq = float2(c.x, (c.y - wl - 0.004) * 5.0);
float rr = abs(length(rq) - (0.04 + rk * 0.28)) ;
o += float3(0.25, 0.30, 0.38) * smoothstep(0.006, 0.0, rr) * saturate(1.0 - rk * 1.2) * step(wl, c.y) * 0.5 * (1.0 - dive);
float gl = saturate((pb - 32.0) / 30.0);
float gsz = lerp(0.05, 0.40, gl * gl);
float2 gpos = float2(0.06 * sin(q11 * 0.21), lerp(wl + 0.004, 0.22, gl * gl));
float2 gp = (c - gpos + float2(0.0, gsz * 0.05)) / gsz;
float gv = crt_cell(gp, 10.0) * step(c.y, gpos.y) * swim * (1.0 - dive);
float gt = crt_tone(gv);
float3 gcol = lerp(float3(0.08, 0.05, 0.03), float3(0.85, 0.62, 0.45), gt) * gt * 1.0;
gcol += float3(1.0, 0.85, 0.6) * crt_eyes(gp, float2(-0.3175, -0.15), float2(-0.03, -0.15), 0.02) * (0.2 + 0.5 * q21);
o = lerp(o, gcol, step(0.12, gv));
float2 wv = c - gpos;
float vdx = abs(wv.x) - (gpos.y - c.y) * 1.6;
float vwk = smoothstep(0.006, 0.0, abs(vdx)) * step(c.y, gpos.y) * step(wl, c.y) * swim * (1.0 - dive) * saturate((gpos.y - c.y) * 12.0) * saturate(1.0 - (gpos.y - c.y) * 6.0);
o += float3(0.25, 0.30, 0.38) * vwk * 0.5;
float2 sq = float2(c.x, (c.y - wl - 0.004) * 4.0);
float sr = abs(length(sq) - cdrop * 0.35);
o += float3(0.30, 0.36, 0.45) * smoothstep(0.010, 0.0, sr) * dive * saturate(1.2 - cdrop) * step(wl, c.y) * 0.6;
s = o;
""")

# ================================================================= marten
# A pine wood at night, four trunks at three depths, very dim. Pairs of eyes in the dark between them (somewhere new each
# bar), each pair blinking on its own beats and brightening on the hats. In the second half of every four bars a torch
# finds the pine marten (by the four-bar: peering round the near trunk, standing on the ground, up on a branch), in its
# chocolate coat and cream bib, its eyes catching the light. On the drop it bounds at the camera.
src("marten", "Pine marten", "a pine wood at night: eyes blinking between the trunks, a torch finding the pine marten; it bounds at you on the drop",
    "new: photographs of pine martens (peering, face on, on a branch) and oak bark",
    ["crt_sheet", "crt_beat", "crt_eyes", "hash"],
    """float pb = crt_pb();
float cdrop = crt_sincedrop();
float3 o = float3(0.004, 0.006, 0.006) + float3(0.008, 0.012, 0.010) * saturate(0.6 - c.y * 2.0);
float mbar = floor(pb / 4.0);
for (int j = 0; j < 6; j++)
{
    float fj = float(j);
    float2 eh = float2(bc_hash(float2(mbar, fj)), bc_hash(float2(fj, mbar + 3.0)));
    float2 ec = float2(eh.x * 0.9 - 0.45, eh.y * 0.30 - 0.12);
    float esz = 0.005 + 0.005 * eh.y;
    float eon = step(0.35, bc_hash(float2(floor(pb) + fj * 7.0, mbar)));
    float2 ed = (c - ec) / esz;
    float eye = exp(-dot(ed - float2(-2.2, 0.0), ed - float2(-2.2, 0.0))) + exp(-dot(ed - float2(2.2, 0.0), ed - float2(2.2, 0.0)));
    o += float3(0.85, 1.0, 0.45) * eye * eon * (0.30 + 0.5 * q21);
}
float2 tA = float2(c.x + 0.33, c.x - 0.39);
o = lerp(o, crt_bark(float2(tA.x * 14.0, c.y * 1.6)) * 0.30, smoothstep(0.024, 0.021, abs(tA.x)));
o = lerp(o, crt_bark(float2(tA.y * 13.0 + 0.4, c.y * 1.5)) * 0.24, smoothstep(0.028, 0.025, abs(tA.y)));
float m4 = pb - 16.0 * floor(pb / 16.0);
float mk = floor(pb / 16.0) + floor(q12 * 3.0);
mk = mk - 3.0 * floor(mk / 3.0);
float mon = smoothstep(3.0, 4.5, m4) * (1.0 - smoothstep(15.0, 15.9, m4));
float nx = 0.12;
float nR = 0.075;
float2 tl = float2(0.03 * sin(q11 * 0.17), 0.0);
float3 nt = crt_bark(float2(asin(clamp((c.x - nx) / nR, -1.0, 1.0)) * 0.5, c.y * 1.3)) * saturate(0.2 + 0.8 * cos(asin(clamp((c.x - nx) / nR, -1.0, 1.0)) + 0.8));
float ntin = smoothstep(nR + 0.002, nR - 0.002, abs(c.x - nx));
float3 mpos = float3(nx + nR + 0.07, -0.02, 0.24);
mpos = lerp(mpos, float3(-0.18, 0.02, 0.30), step(0.5, mk));
mpos = lerp(mpos, float3(-0.15, -0.10, 0.26), step(1.5, mk));
float mcell = 9.0 + 4.0 * step(0.5, mk) + step(1.5, mk);
float2 mp = (c - mpos.xy - float2(0.0, 0.006 * q1)) / (mpos.z * (1.0 + 0.02 * q1));
float mv = crt_cell(mp, mcell) * mon;
mv *= lerp(step(nx + nR * 0.9, c.x), 1.0, step(0.5, mk));
float mt = crt_tone(mv);
float2 tc = mpos.xy + float2(0.02 * sin(q11 * 0.4), 0.015 * cos(q11 * 0.3));
float tlit = 0.25 + 0.85 * exp(-dot(c - tc, c - tc) / (0.05 * mon + 0.002));
float3 mcol = lerp(float3(0.10, 0.05, 0.02), float3(0.42, 0.24, 0.10), smoothstep(0.1, 0.5, mt));
mcol = lerp(mcol, float3(0.95, 0.82, 0.50), smoothstep(0.62, 0.88, mt)) * (0.25 + 0.75 * mt) * tlit * 0.8;
float2 me1 = lerp(float2(0.085, 0.10), float2(0.0675, -0.3125), step(0.5, mk));
float2 me2 = lerp(float2(0.235, 0.125), float2(0.13, -0.3125), step(0.5, mk));
me1 = lerp(me1, float2(0.175, -0.1575), step(1.5, mk));
me2 = lerp(me2, float2(0.3375, -0.1575), step(1.5, mk));
mcol += float3(1.0, 0.95, 0.6) * crt_eyes(mp, me1, me2, 0.016) * (0.3 + 0.5 * q21) * step(0.12, mv);
float brn = step(1.5, mk) * smoothstep(0.022, 0.018, abs(c.y - (mpos.y + mpos.z * 0.13))) * step(c.x, nx);
o += float3(0.03, 0.05, 0.08) * mon * exp(-dot(c - tc, c - tc) / 0.04);
o = lerp(o, mcol, step(0.12, mv));
o = lerp(o, crt_bark(float2(c.x * 1.4, (c.y - mpos.y) * 18.0)) * (0.35 + 0.5 * mon * tlit), brn);
o = lerp(o, nt * 0.75, ntin);
float lt = saturate(cdrop / 0.9);
float2 lp = (c - float2(-0.05, 0.05 - 0.05 * lt)) / (0.30 + 0.9 * lt * lt);
float lv = crt_cell(lp, 13.0) * step(cdrop, 0.9);
float lmt = crt_tone(lv);
float3 lcol = lerp(float3(0.10, 0.05, 0.02), float3(0.42, 0.24, 0.10), smoothstep(0.1, 0.5, lmt));
lcol = lerp(lcol, float3(0.95, 0.82, 0.50), smoothstep(0.62, 0.88, lmt)) * (0.25 + 0.75 * lmt) * 0.55 * (1.0 - lt * 0.5);
o = lerp(o, lcol, step(0.12, lv));
s = o;
""")

# ================================================================= fogherd
# Cows and sheep in a fog at night, at the edge of the headlights. Fog drifts in two layers, a little brighter low down
# where the lights are. Pairs of eyes (the herd) shine in it at three distances, blinking on their own beats. Every four
# bars a face comes slowly out of the fog to stare (the Friesian, the beef cow, the blackface ram), a step nearer on each
# bar, its eyes catching the lights on the hats. On the drop the headlights sweep across: the fog brightens in a band
# moving left to right and every pair of eyes flares as it passes.
src("fogherd", "Herd in the fog", "cows and sheep at night in the fog: the herd's eyes in the headlights, a face coming out of the fog to stare",
    "new: photographs of a Friesian, a beef cow and a blackface ram",
    ["crt_sheet", "crt_beat", "crt_eyes", "hash"],
    """float pb = crt_pb();
float cdrop = crt_sincedrop();
float f1 = tex2D(sampler_noise_lq, c * float2(0.045, 0.07) + float2(q11 * 0.0009, q11 * 0.0002)).x;
float f2 = tex2D(sampler_noise_lq, c * float2(0.10, 0.16) - float2(q11 * 0.0016, 0.0)).x;
float fog = (0.55 * f1 + 0.45 * f2) * (0.5 + 0.8 * saturate(c.y * 2.0 + 0.6));
float swx = -0.8 + cdrop * 1.3;
float swd = (c.x - swx) / 0.18;
float sweep = exp(-swd * swd) * step(cdrop, 1.4);
float3 o = float3(0.075, 0.080, 0.090) * fog * fog * (1.0 + 1.6 * sweep) * (0.6 + 0.8 * exp(-c.x * c.x * 3.0)) + float3(0.004, 0.005, 0.006);
float hbar = floor(pb / 4.0);
for (int j = 0; j < 7; j++)
{
    float fj = float(j);
    float dpt = 0.4 + 0.6 * bc_hash(float2(fj, 11.0));
    float2 ec = float2(bc_hash(float2(fj, 2.0)) * 0.96 - 0.48 + 0.01 * sin(q11 * 0.1 + fj), -0.02 + 0.16 * dpt);
    float esz = 0.0045 * (0.4 + dpt);
    float eon = step(0.3, bc_hash(float2(floor(pb * 0.5) + fj * 5.0, 1.0)));
    float2 ed = (c - ec) / esz;
    float ew = 2.6 + 1.6 * bc_hash(float2(fj, 4.0));
    float eye = exp(-dot(ed - float2(-ew, 0.0), ed - float2(-ew, 0.0))) + exp(-dot(ed - float2(ew, 0.0), ed - float2(ew, 0.0)));
    o += float3(0.70, 1.0, 0.80) * eye * eon * (0.22 + 0.4 * q21 + 0.6 * exp(-(ec.x - swx) * (ec.x - swx) * 44.0) * step(cdrop, 1.4)) * (0.5 + 0.5 * dpt);
}
float h4 = pb - 16.0 * floor(pb / 16.0);
float hk = floor(pb / 16.0) + floor(q12 * 3.0);
hk = hk - 3.0 * floor(hk / 3.0);
float hcell = 15.0 + hk;
float hstep = crt_step(h4 / 4.0);
float hsz = 0.30 + 0.05 * hstep + 0.01 * q1;
float hx = 0.10 * sin(q12 * 20.0 + floor(pb / 16.0) * 2.3);
float2 hp = (c - float2(hx, 0.03)) / hsz;
float hv = crt_cell(hp, hcell);
float hram = step(1.5, hk);
float hfade = smoothstep(lerp(0.45, 0.33, hram), lerp(0.33, 0.18, hram), hp.y) * smoothstep(0.49, 0.40, abs(hp.x));
hfade *= 1.0 - hram * smoothstep(0.24, 0.36, hp.x) * step(0.0, hp.y + 0.05);
float ht = crt_tone(hv);
float hclear = smoothstep(0.0, 8.0, h4) * (1.0 - smoothstep(14.5, 15.9, h4));
float hfog = saturate(fog * 1.2 - hclear * 0.9 + 0.15);
float3 hcol = lerp(float3(0.025, 0.025, 0.03), float3(0.70, 0.68, 0.62), ht * ht) * (1.0 + 0.8 * sweep);
hcol += float3(0.10, 0.11, 0.13) * (1.0 - step(0.12, crt_cell(hp + float2(0.012, 0.010), hcell))) * step(hp.y, 0.30) * step(abs(hp.x), 0.42);
float2 he1 = lerp(float2(-0.10, -0.11), float2(-0.19, -0.225), step(0.5, hk));
float2 he2 = lerp(float2(0.225, -0.13), float2(0.13, -0.24), step(0.5, hk));
he1 = lerp(he1, float2(-0.22, -0.14), step(1.5, hk));
he2 = lerp(he2, float2(0.025, -0.15), step(1.5, hk));
hcol += float3(0.7, 1.0, 0.8) * crt_eyes(hp, he1, he2, 0.02) * (0.15 + 0.45 * q21);
o = lerp(o, lerp(hcol * 0.85, o, hfog), step(0.12, hv) * hclear * hfade);
s = o;
""")


# ================================================================= the hit variants (1 Dec, mixer_hits.py)
# The same animals on the drums, the calm ones left as they were. The camera takes the hits (pushed in on the kick,
# shoved on the snare, a lurch on the drop) and each animal reacts in its own way:
#   squirrel_hit  goes a quarter round the trunk on every kick (not every beat); one peers out round the trunk on every
#                 snare; on the drop five squirrels bolt out from the trunk in all directions, past you
#   sett_hit      the badger pops up out of the hole on the kick and jumps on the snare, eyes glinting hard on the hats
#   mink_hit      the mink rears on the kick, a splash ring goes out somewhere new on every snare
#   marten_hit    the torch catches the marten on every kick, every pair of eyes in the wood opens on the snare, and on
#                 the drop the eyes bolt out to the edges as the marten comes at you
#   fogherd_hit   the headlights sweep the fog on every capped flash (left and right in turn), the face in the fog steps
#                 at you on the kick
import mixer_hits
NEEDS.update(mixer_hits.NEEDS)
NEED_DEPS.update(mixer_hits.NEED_DEPS)
_D = "-1.154 * log(max(q23, 0.0001))"

mixer_hits.hit(SOURCES, "squirrel", "the red squirrel on the drums: round the trunk on every kick, peering out on the snare, five squirrels bolting at you on the drop",
               needs=["mx_kicks"], swaps=[
                   ("float bst = crt_step(pb);", "float bst = crt_step(mx_kicks());"),
                   ("float pk = smoothstep(8.0, 8.6, pbar) * (1.0 - smoothstep(15.2, 15.9, pbar));",
                    "float pk = max(smoothstep(8.0, 8.6, pbar) * (1.0 - smoothstep(15.2, 15.9, pbar)), smoothstep(0.05, 0.45, q19));"),
               ], extra="""
float sct = saturate(cdrop / 1.1);
float sdw = step(0.5, q24) * step(cdrop, 1.1);
for (int j = 0; j < 5; j++)
{
float sfa = float(j) * 1.2566 + q12 * 6.2832 + q24 * 0.7;
float2 sdir = float2(cos(sfa), sin(sfa) * 0.55);
float ssz = 0.14 + 0.32 * sct;
float2 scp = (c - sdir * sct * 0.85) / ssz;
scp.x *= sign(sdir.x + 0.001);
float scv = crt_cell(scp, 1.0) * sdw;
float sco = crt_tone(scv);
o = lerp(o, lerp(float3(0.30, 0.09, 0.03), float3(0.95, 0.48, 0.20), sco) * sco * 0.45, step(0.12, scv));
}
""")

mixer_hits.hit(SOURCES, "sett", "the badger on the drums: popping up out of the sett on the kick, jumping on the snare, eyes flaring on the hats",
               swaps=[
                   ("float be = smoothstep(1.0, 10.0, pb) * (1.0 - smoothstep(60.0, 63.5, pb));",
                    "float be = max(smoothstep(1.0, 10.0, pb) * (1.0 - smoothstep(60.0, 63.5, pb)), 0.75 * smoothstep(0.1, 0.6, q1));"),
                   ("- 0.006 * q1)) / bsz;", "- 0.025 * q1 - 0.05 * q19)) / bsz;"),
                   ("(0.25 + 0.6 * q21);", "(0.25 + 1.4 * q21);"),
               ])

mixer_hits.hit(SOURCES, "mink", "the mink on the drums: rearing on the kick, a splash ring somewhere new on every snare, a dive on the drop",
               needs=["mx_since"], swaps=[
                   ("float msz = 0.27 * (1.0 + 0.03 * q1);", "float msz = 0.27 * (1.0 + 0.12 * q1);"),
               ], extra="""
float rsn = mx_since_snare();
float2 rsq = float2(c.x - (q27 - 0.5) * 0.6, (c.y - wl - 0.004) * 5.0);
float rsr = abs(length(rsq) - (0.02 + rsn * 0.40));
o += float3(0.35, 0.40, 0.50) * smoothstep(0.008, 0.0, rsr) * saturate(1.0 - rsn * 1.5) * step(wl, c.y) * step(0.5, q20) * 0.6;
""")

mixer_hits.hit(SOURCES, "marten", "the pine marten on the drums: the torch catching it on every kick, every pair of eyes opening on the snare, the eyes bolting on the drop",
               swaps=[
                   ("float2 ec = float2(eh.x * 0.9 - 0.45, eh.y * 0.30 - 0.12);",
                    "float2 ec = float2(eh.x * 0.9 - 0.45, eh.y * 0.30 - 0.12) * (1.0 + 2.2 * saturate(cdrop / 1.2) * step(cdrop, 1.2));"),
                   ("float eon = step(0.35, bc_hash(float2(floor(pb) + fj * 7.0, mbar)));",
                    "float eon = max(step(0.35, bc_hash(float2(floor(pb) + fj * 7.0, mbar))), step(0.3, q19));"),
                   ("float mon = smoothstep(3.0, 4.5, m4) * (1.0 - smoothstep(15.0, 15.9, m4));",
                    "float mon = max(smoothstep(3.0, 4.5, m4) * (1.0 - smoothstep(15.0, 15.9, m4)), smoothstep(0.2, 0.6, q1));"),
               ])

mixer_hits.hit(SOURCES, "fogherd", "the herd in the fog on the drums: the headlights sweeping the fog on every capped flash, the face stepping at you on the kick",
               needs=["mx_since"], swaps=[
                   ("float swx = -0.8 + cdrop * 1.3;",
                    "float swt = min(cdrop, mx_since_flash() * 2.0);\nfloat swx = (1.0 - 2.0 * step(0.5, frac(q10 * 0.5))) * (-0.8 + swt * 1.3);"),
                   ("float sweep = exp(-swd * swd) * step(cdrop, 1.4);", "float sweep = exp(-swd * swd) * step(swt, 1.4);"),
                   ("* step(cdrop, 1.4)) * (0.5 + 0.5 * dpt);", "* step(swt, 1.4)) * (0.5 + 0.5 * dpt);"),
                   ("float hsz = 0.30 + 0.05 * hstep + 0.01 * q1;", "float hsz = 0.30 + 0.05 * hstep + 0.06 * q1;"),
               ])

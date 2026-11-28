"""Mixer SOURCES of couture objects (28 Nov 2026): what Benji keeps picking is one strong object, a real photograph cut
out, swarming or kaleidoscoped to the beat (Heel Storm, the heels, Handbag Kaleidoscope), mostly with no motion under
it and the clean / hologram / CRT looks, so each of these carries its own life (a swing, a twist, a tumble, a gust on
every kick) and reads with motion=none.

    tara      the Tara Brooch (Anderson's 1881 engravings, front and back): big in the middle in glowing gold linework,
              its pin swinging like a pendulum on every kick; a kaleidoscope of brooches turning round it
    lipstick  a swarm of lipsticks, each twisting its bullet up out of the case a step on every kick and back down
    bags      a storm of carrier bags blowing across, tumbling, gusting on every kick, printed with an approved slogan
    botanica  falling, swirling leaves (oak, ash, lavender, ... from botanica.txt) round a wreath of the same species
              turning on the kick; a new species every eight snares and on every drop (14 species: oak, ash,
              lavender, hawthorn, holly, foxglove, gorse, heather, mistletoe, ...)
    dandelion dandelion clocks swaying with the bass that blow apart on the drop, seeds drifting on the hats
    lichen    lichen and moss close up, slow and alien, breathing with the bass

The pictures are cut out of public-domain and CC0 photographs and prints ("ARTWORK SOURCES.txt"), by
photo_tools/couture_cut.swift, into the cells in couture_cells/; couture_cells/make_sheets.py tiles them into
textures/bc_couture.png (grey: 0-3 the brooch, 4 the lipstick, 5-7 the bags) and textures/bc_botanica.png (colour,
one species a cell), textures/bc_dandelion.png and textures/bc_lichen.png (colour).
botanica's species count comes from couture_cells/botanica/botanica.txt when this loads, so a
new species is a new cell, a line there and make_sheets.py.

Text on the bags: only the approved slogans (SLOGANS.txt), and of those only BAG_SLOGANS below (short ones, and no
real shop, station or lottery line on a shopping bag), one per visit, moved on by a drop (Benji: one slogan at a time).
THE PART CONTRACT at the top of mixer.py holds: each sets s from c, reads only the shared q-variables, sits on near
black; the kick, snare and hats move small things, a capped flash only lifts a little of the brooch's enamel.
"""
import os
import sys

from build_presets import atlas_fn
from mixer import _indent

_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_SRC, "couture_cells"))
from make_sheets import botanica_cells  # noqa: E402

NBOT = len(botanica_cells())

# the approved slogans a bag may carry (exact wording; any that leave SLOGANS.txt simply drop out)
BAG_SLOGANS = ["ANY CRAIC", "SURE G'WAN", "HUP OUT OF IT", "CLASS", "LET'S GO", "LOVELY DAY", "AMEN LADS",
               "CUP OF SCALD", "SILAGE & SEQUINS", "YER MAN HAS THEM", "FIERCE MILD", "GET STUCK IN", "I'VE NO IDEA",
               "TAKE THE GAMBLE", "20 MINUTES MAX", "STUCK IN", "TRAIN!!!"]


def _approved():
    lines = [l.strip() for l in open(os.path.join(os.path.dirname(_SRC), "SLOGANS.txt"), encoding="utf-8")]
    a = lines.index("== APPROVED SLOGANS ==")
    b = lines.index("== END ==", a)
    return [l for l in lines[a + 1:b] if l and not l.startswith("#")]


_APP = _approved()
_BAG_IDX = [_APP.index(t) for t in BAG_SLOGANS if t in _APP]
assert _BAG_IDX, "none of BAG_SLOGANS is in SLOGANS.txt"
assert not any("BOG" in _APP[i].upper() for i in _BAG_IDX)

NEEDS = {
    # bc_couture(p, idx): the couture sheet's grey cells (0 background, the photograph's tones in 0.25..1)
    "cou_sheet": atlas_fn("couture", 4, 2),
    # cou_leaf(p, idx): a botanica species in its own colours (0 background, colours lifted into 0.25..1)
    "cou_bot": """sampler sampler_fw_bc_botanica;
float3 cou_leaf(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / 8.0 + 0.001);
    float col = idx - row * 8.0;
    return tex2D(sampler_fw_bc_botanica, float2((col + q.x) / 8.0, (row + q.y) / 4.0)).xyz * inb;
}
""",
    # cou_slogan(p, idx): approved slogan number idx from bc_slogans (2 x 24 cells, 4:1), the line asked for
    "cou_slogan": """sampler sampler_fw_bc_slogans;
float cou_slogan(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / 2.0 + 0.001);
    float col = idx - row * 2.0;
    return tex2D(sampler_fw_bc_slogans, float2((col + q.x) / 2.0, (row + q.y) / 24.0)).x * inb;
}
""",
    # the visit's bag slogan: one of BAG_SLOGANS by the visit's seed, moved on by each drop
    "cou_bagline": """float cou_bagline()
{
    float k = floor(q12 * 9973.0) + 5.0 * q24;
    k = k - %(n)d.0 * floor(k / %(n)d.0);
    float idx = 0.0;
%(sum)s    return idx;
}
""" % {"n": len(_BAG_IDX), "sum": "".join("    idx += %d.0 * step(abs(k - %d.0), 0.5);\n" % (v, i)
                                         for i, v in enumerate(_BAG_IDX) if v)},
    # the lipstick (cell 4) with its bullet wound up by ext (cell units): above the case's front rim the cell is read
    # ext further down, and the gap between the bullet and the rim is the inner sleeve (the collar row stretched).
    # x: the cell's tone; y: 1 on the bullet; z: 1 on the sleeve
    "cou_lip": """float3 cou_lip(float2 p, float ext)
{
    float dx = p.x - 0.0215;
    float rim = -0.0176 - 0.082 * (1.0 - sqrt(saturate(1.0 - dx * dx * 24.75)));
    float up = step(p.y, rim);
    float onb = step(p.y + ext, -0.148);
    float ys = lerp(max(p.y, -0.148), p.y + ext, onb);
    float v = bc_couture(float2(p.x, lerp(p.y, ys, up)), 4.0);
    return float3(v, up * onb, up * (1.0 - onb));
}
""",
    # engraving to light: inside the cut-out, the engraver's dark lines glow and the paper goes dark.
    # x: the lines, y: the rest of the inside (for the enamel)
    "cou_lines": """float2 cou_lines(float v)
{
    float inside = smoothstep(0.10, 0.20, v);
    float t = saturate((v - 0.25) / 0.75);
    float ln = inside * smoothstep(0.80, 0.30, t);
    return float2(ln, inside - ln);
}
""",
}
NEED_DEPS = {"cou_lip": ["cou_sheet"]}

NEEDS.update({
    # cou_dand(p, idx): the dandelion sheet's colour cells (0 a clock on its stem, its head about (0, -0.08) radius 0.35;
    # 1 a clock alone, centred, radius 0.45), black around them
    "cou_dand": """sampler sampler_fw_bc_dandelion;
float3 cou_dand(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    return tex2D(sampler_fw_bc_dandelion, float2((idx + q.x) / 2.0, q.y)).xyz * inb;
}
""",
    # a clock blowing apart: blown 0 is the whole head; towards 1 its seeds stream outward in uneven rays (each of 72
    # rays at its own speed) and thin out, leaving the bare middle. ctr / hrad: the head in cell units. xyz the colour.
    "cou_clock": """float3 cou_clock(float2 p, float idx, float2 ctr, float hrad, float blown, float seed)
{
    float2 d = p - ctr;
    float r = length(d) + 0.0001;
    float dang = (atan2(d.y, d.x) + 3.1416) * 11.459;
    float hr = bc_hash(float2(floor(dang), seed));
    float trav = blown * (0.2 + 0.8 * hr) * hrad * 1.2;
    float core = hrad * 0.22;
    float fluff = step(core, r) * step(r, hrad * 1.05 + trav);
    float r0 = max(r - trav, core);
    float2 sp = lerp(p, ctr + d / r * r0, fluff);
    float3 o = cou_dand(sp, idx);
    float streak = lerp(1.0, smoothstep(0.45, 0.10, abs(frac(dang) - 0.5)), saturate(trav * 10.0));
    return o * (1.0 - 0.85 * smoothstep(0.0, 1.0, blown) * fluff) * lerp(1.0, streak, fluff);
}
""",
    # cou_lich(p, k): close-up tile k (0-1 lichen, 2-3 moss) repeated as a mirror image of itself, so it has no seams
    "cou_lich": """sampler sampler_fw_bc_lichen;
float3 cou_lich(float2 p, float k)
{
    float2 m = float2(1.0, 1.0) - abs(frac(p * 0.5) * 2.0 - float2(1.0, 1.0));
    m = clamp(m, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_lichen, float2((col + m.x) / 2.0, (row + m.y) / 2.0)).xyz;
}
""",
})
NEED_DEPS["cou_clock"] = ["cou_dand", "hash"]

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= tara
# The Tara Brooch, Anderson's engravings (front, and the back after each drop), big in the middle: the engraver's lines
# glowing gold on dark enamel, the ring breathing a little on the kick, the pin swinging out from under the head on
# every kick, the other way each time, dying away like a pendulum. A snare runs a glint across it, the hats spark on
# the lines, a capped flash warms the enamel. Behind, the brooch folded six ways (twelve for four flashes after a drop)
# in two rings, each kick turning the kaleidoscope on by a twelfth.
src("tara", "Tara Brooch", "the Tara Brooch in glowing gold linework, its pin swinging on each kick, a kaleidoscope of brooches behind",
    "new (couture): Anderson's 1881 engravings of the Tara Brooch", ["cou_sheet", "cou_lines", "rot", "hash", "mx_kicks", "mx_since", "mx_dropwin"],
    """float tset = floor(q24 + q12 * 2.0);
tset = tset - 2.0 * floor(tset / 2.0);
float tring = tset * 2.0;
float tpin = tring + 1.0;
float3 tgold = float3(1.0, 0.78, 0.34);
float tcw = floor(q10 / 8.0) + floor(q12 * 3.0);
tcw = tcw - 3.0 * floor(tcw / 3.0);
float3 tbk = lerp(lerp(float3(0.85, 0.22, 0.30), float3(0.20, 0.65, 0.70), step(0.5, tcw)), float3(0.55, 0.35, 1.0), step(1.5, tcw));
float tdw = mx_dropwin(4.0) * step(0.5, q24);
float tseg = 6.2831853 / lerp(6.0, 12.0, tdw);
float tr = length(c);
float ta = atan2(c.y, c.x) + 0.2618 * mx_kicks() + q11 * 0.04;
float ta2 = ta - tseg * floor(ta / tseg);
ta2 = abs(ta2 - tseg * 0.5);
float2 tk = float2(cos(ta2), sin(ta2)) * tr;
float2 tb1 = bc_rot(tk - float2(0.33, 0.0), q11 * 0.35) / 0.19;
float2 tb2 = bc_rot(tk - float2(0.56, 0.0), -q11 * 0.25) / 0.26;
float2 tl1 = cou_lines(max(bc_couture(tb1, tring), bc_couture(tb1, tpin)));
float2 tl2 = cou_lines(max(bc_couture(tb2, tring), bc_couture(tb2, tpin)));
float3 ts = float3(0.012, 0.008, 0.02) + float3(0.04, 0.025, 0.012) * smoothstep(0.45, 0.0, tr);
ts += tbk * (tl1.x * 0.30 + tl2.x * 0.20 + (tl1.y + tl2.y) * 0.025) * (0.55 + 0.45 * q22);
float2 tc = c / (0.50 * (1.0 + 0.025 * q1));
float tsk = mx_since_kick();
float tdir = 1.0 - 2.0 * step(0.5, frac(q2 * 0.5));
float tsw = 0.30 * tdir * sin(tsk * 7.5) * exp(-tsk * 2.4) + 0.05 * sin(q11 * 1.1);
float2 tpv = float2(0.0586, -0.152);
float vpin = bc_couture(tpv + bc_rot(tc - tpv, -tsw), tpin);
float vring = bc_couture(tc, tring);
float2 tln = cou_lines(lerp(vpin, vring, step(0.15, vring)));
float tin = tln.x + tln.y;
float3 tenam = lerp(float3(0.30, 0.03, 0.06), float3(0.03, 0.08, 0.30), step(0.5, frac(tc.x * 3.0 + tc.y * 2.0)));
float3 tcol = tgold * tln.x * (0.80 + 0.12 * q1) + tenam * tln.y * (0.18 + 0.45 * q9);
float tgl = smoothstep(0.05, 0.0, abs(tc.x * 0.8 + tc.y * 0.5 - (0.8 - 1.6 * (1.0 - q19)))) * step(0.02, q19);
tcol += float3(1.0, 0.95, 0.85) * tln.x * tgl * 0.5;
tcol += float3(1.0, 1.0, 1.0) * tln.x * q21 * step(0.94, bc_hash(floor(tc * 40.0) + float2(q28, 3.0)));
s = lerp(ts * (1.0 - 0.7 * smoothstep(0.0, 0.6, tin)), tcol, smoothstep(0.0, 0.3, tin));
""")

# ================================================================= lipstick
# A swarm of lipsticks in three layers drifting down and across, small and dim far off, big up close: each one's
# bullet winds up out of its case a step on every kick for four kicks and back down for four (each on its own bar),
# turning a little as it goes; the whole swarm sways a notch on each kick. Crimson, pink, coral and plum bullets in
# gold, silver and black cases (the bullet colours shift on each drop); a scatter of bullets flips to a hot negative
# on the snare, the case rims glint on the hats; a drop twists the swarm into a vortex for six flashes.
src("lipstick", "Lipstick swarm", "a swarm of lipsticks, each bullet twisting up out of its case a step on every kick and back down",
    "new (couture): a CC0 photograph of lipsticks", ["cou_lip", "rot", "hash", "hsv", "mx_kicks"],
    """float2 lc = bc_rot(c, 0.14 * sin(q11 * 0.21 + 0.3 * mx_kicks()));
float lvt = saturate(1.0 - q30 / 6.0) * step(0.5, q24);
lc = bc_rot(lc, lvt * 0.55 * sin(q11 * 0.9) / (length(lc) + 0.18));
float3 ls = float3(0.055, 0.008, 0.03) * (0.5 + 0.5 * smoothstep(0.6, 0.0, length(c)));
float lfl = 0.0;
for (int L = 0; L < 3; L++)
{
    float lnr = lfl * 0.5;
    float lcs = 0.13 + 0.15 * lnr * lnr;
    float2 lpc = lc + float2(q11 * (0.012 + 0.02 * lnr) + lfl * 0.37, -q4 * lerp(0.05, 0.15, lnr) + lfl * 0.61);
    float2 lid = floor(lpc / lcs);
    float2 llp = (lpc / lcs) - lid - float2(0.5, 0.5);
    float lh = bc_hash(lid + float2(lfl * 13.0, 0.0));
    float lh2 = bc_hash(lid + float2(19.1, 7.3 + lfl * 5.0));
    float lkeep = step(lerp(0.50, 0.28, lnr), lh2) * step(abs(llp.x), 0.49) * step(abs(llp.y), 0.49);
    float ltri = abs(frac((mx_kicks() + floor(lh * 8.0)) / 8.0) * 2.0 - 1.0);
    float lext = 0.015 + 0.15 * (1.0 - ltri) + 0.02 * q19 * step(0.5, lh2);
    float ltilt = (lh - 0.5) * 1.3 + 0.25 * sin(q11 * (0.4 + lh2) + lh * 6.3) + (1.0 - ltri) * 0.35 * (lh2 - 0.5);
    float lsz = 0.80 + 0.10 * lh2 + 0.12 * q1 * lnr;
    float2 lp = bc_rot(llp, ltilt) / lsz + float2(0.0, 0.06);
    float3 lv = cou_lip(lp, lext);
    float lcov = smoothstep(0.10, 0.22, lv.x) * lkeep;
    float lt = saturate((lv.x - 0.25) / 0.75);
    float lk = floor(lh2 * 4.0 + q24);
    lk = lk - 4.0 * floor(lk / 4.0);
    float3 lbul = lerp(lerp(float3(0.85, 0.03, 0.10), float3(1.0, 0.12, 0.50), step(0.5, lk)), lerp(float3(1.0, 0.32, 0.20), float3(0.60, 0.04, 0.38), step(2.5, lk)), step(1.5, lk));
    float lm = floor(lh * 3.0);
    float3 lmet = lerp(lerp(float3(1.0, 0.78, 0.36), float3(0.72, 0.76, 0.86), step(0.5, lm)), float3(0.22, 0.20, 0.26), step(1.5, lm));
    float lshe = smoothstep(0.10, 0.0, abs(lp.x + 0.12 - 0.5 * frac(lext * 3.0)));
    float3 lcase = lmet * (0.15 + 0.85 * lt) + float3(1.0, 1.0, 1.0) * lshe * 0.15 * (1.0 - lv.y - lv.z);
    float3 lcol = lerp(lcase, lbul * (0.18 + 1.0 * lt), lv.y);
    lcol = lerp(lcol, float3(0.70, 0.62, 0.66) * (0.10 + 0.55 * lt), lv.z);
    float lneg = step(0.75, bc_hash(lid + float2(q20, 3.0))) * q19 * step(1.5, lfl) * lv.y;
    lcol = lerp(lcol, float3(1.0, 0.95, 0.30) - lcol * 0.8, lneg);
    lcol *= 0.35 + 0.65 * lnr;
    float2 lgp = lp - float2(0.18, -0.03);
    float lstar = saturate(1.0 - abs(lgp.x) * 50.0) * saturate(1.0 - abs(lgp.y) * 8.0) + saturate(1.0 - abs(lgp.y) * 50.0) * saturate(1.0 - abs(lgp.x) * 8.0);
    lcol += float3(1.0, 1.0, 1.0) * lstar * q21 * step(0.5, bc_hash(lid + float2(q28, 1.0))) * lnr;
    ls = lerp(ls, lcol, lcov);
    lfl += 1.0;
}
s = ls;
""")

# ================================================================= bags
# A storm of carrier bags blowing across in three layers (a paper bag, a plastic carrier, a black bin-liner of a bag,
# each cut out of a CC0 photograph, their printing painted out), each one tumbling over and over (the back darker),
# rolling, drifting up; every kick is a gust that shoves the storm along and throws some bags a quarter turn. Bags in
# hot pink, gold, white, mint and black; the front of each carries the visit's slogan (approved list only, see
# BAG_SLOGANS). The snare flips a scatter to a hot negative, the hats glint on the near ones, a drop is a whirlwind.
src("bags", "Bag storm", "a storm of carrier bags blowing and tumbling across, gusting on every kick, printed with the slogan",
    "new (couture): CC0 photographs of shopping bags; 07 Heel Storm", ["cou_sheet", "cou_slogan", "cou_bagline", "rot", "hash", "mx_kicks"],
    """float bline = cou_bagline();
float2 gc = bc_rot(c, 0.10 * sin(q11 * 0.17 + 0.2 * mx_kicks()));
float gvt = saturate(1.0 - q30 / 6.0) * step(0.5, q24);
gc = bc_rot(gc, gvt * 0.7 * sin(q11 * 0.9) / (length(gc) + 0.16));
float3 gs = float3(0.02, 0.02, 0.045) * (0.6 + 0.4 * smoothstep(0.6, 0.0, length(c)));
float gfl = 0.0;
for (int L = 0; L < 3; L++)
{
    float gnr = gfl * 0.5;
    float gcs = 0.12 + 0.20 * gnr * gnr;
    float2 gpc = gc + float2(q4 * lerp(0.06, 0.22, gnr) + 0.035 * mx_kicks() * (0.5 + gnr) + gfl * 0.37, q11 * (0.012 + 0.02 * gnr) + gfl * 0.61);
    float2 gid = floor(gpc / gcs);
    float2 glp = (gpc / gcs) - gid - float2(0.5, 0.5);
    float gh = bc_hash(gid + float2(gfl * 13.0, 0.0));
    float gh2 = bc_hash(gid + float2(19.1, 7.3 + gfl * 5.0));
    float gkeep = step(lerp(0.55, 0.32, gnr), gh2) * step(abs(glp.x), 0.49) * step(abs(glp.y), 0.49);
    float gk = 5.0 + floor(gh * 3.0);
    float gph = gh * 6.2831853 + q11 * (0.6 + 0.9 * gh2) * (0.8 + 0.6 * gnr) + 1.5708 * mx_kicks() * step(0.6, gh2);
    float gcx = cos(gph);
    float groll = (gh - 0.5) * 1.6 + 0.4 * sin(q11 * (0.5 + gh2) + gh * 5.0);
    float gsz = 0.78 + 0.12 * gh2 + 0.10 * q1 * gnr;
    float2 gp = bc_rot(glp, groll) / gsz;
    gp.x = gp.x / ((step(0.0, gcx) * 2.0 - 1.0) * max(abs(gcx), 0.06));
    float gv = bc_couture(gp, gk);
    float gcov = smoothstep(0.10, 0.22, gv) * gkeep;
    float gt = saturate((gv - 0.25) / 0.75);
    float gi = floor(gh2 * 5.0 + 0.5 * q24);
    gi = gi - 5.0 * floor(gi / 5.0);
    float3 gtint = lerp(lerp(float3(1.0, 0.22, 0.62), float3(1.0, 0.82, 0.30), step(0.5, gi)), lerp(float3(0.95, 0.93, 0.88), float3(0.35, 1.0, 0.70), step(2.5, gi)), step(1.5, gi));
    gtint = lerp(gtint, float3(0.16, 0.15, 0.20), step(3.5, gi));
    float gblk = step(6.5, gk);
    gtint = lerp(gtint, float3(0.30, 0.28, 0.36), gblk);
    float3 gcol = gtint * (0.18 + 0.95 * gt) * lerp(0.55, 1.0, step(0.0, gcx));
    float2 gpan = lerp(float2(-0.0137, 0.070), float2(0.0215, 0.119), step(5.5, gk));
    gpan = lerp(gpan, float2(0.0, 0.06), gblk);
    float gtw = lerp(0.42, 0.38, step(5.5, gk));
    float gtx = cou_slogan((gp - gpan) / float2(gtw, gtw * 0.25), bline) * step(0.0, gcx) * step(0.5, gfl);
    float3 gink = lerp(float3(0.04, 0.02, 0.05), float3(1.0, 0.25, 0.65), max(gblk, step(3.5, gi)));
    gcol = lerp(gcol, gink, gtx * 0.92);
    float gneg = step(0.78, bc_hash(gid + float2(q20, 3.0))) * q19 * step(1.5, gfl);
    gcol = lerp(gcol, float3(1.0, 0.95, 0.30) - gcol * 0.8, gneg);
    gcol *= 0.30 + 0.62 * gnr;
    float2 ggp = glp - float2(-0.14, -0.12) * gsz;
    float gstar = saturate(1.0 - abs(ggp.x) * 60.0) * saturate(1.0 - abs(ggp.y) * 9.0) + saturate(1.0 - abs(ggp.y) * 60.0) * saturate(1.0 - abs(ggp.x) * 9.0);
    gcol += float3(1.0, 1.0, 1.0) * gstar * q21 * step(0.5, bc_hash(gid + float2(q28, 1.0))) * gnr;
    gs = lerp(gs, gcol, gcov);
    gfl += 1.0;
}
s = gs;
""")

# ================================================================= botanica
# Nature, alive: leaves and sprigs cut out of real photographs and botanical plates (botanica.txt: oak, ash,
# lavender, ...) in their own colours, falling in three layers through a wind that swirls round a wandering eye
# (harder in a snare roll or a riser, a whirlwind after a drop), each leaf swinging side to side as it falls and
# fluttering over (its underside paler), the near ones swelling on the kick, every kick a gust that shoves them along.
# In the middle a wreath of six of the current species, folded like a kaleidoscope, turning on by a twenty-fourth on
# every kick and breathing with it. The species moves on every eight snares, leaf by leaf (each turns on its own
# snare), and all at once on a drop, when the leaves also turn to autumn for four flashes. The snare flips a scatter of
# leaves over, the hats catch dew on the near ones.
src("botanica", "Botanica", "oak, ash and lavender falling and swirling round a turning wreath; a new species every eight snares and each drop",
    "new (couture): public-domain and CC0 botanical prints and photographs", ["cou_bot", "rot", "hash", "mx_kicks", "mx_dropwin"],
    """float bnb = %(n)d.0;
float bauto = mx_dropwin(4.0) * step(0.5, q24);
float bvt = 0.25 + 0.45 * q25 + 0.9 * saturate(1.0 - q30 / 6.0) * step(0.5, q24);
float2 bce = float2(0.16 * sin(q11 * 0.13), 0.08 * cos(q11 * 0.11));
float2 bd = c - bce;
float2 bw = bce + bc_rot(bd, bvt * sin(q11 * 0.35) / (length(bd) * 6.0 + 1.0));
float bS = floor(q20 / 8.0) + 3.0 * floor(q24 + 0.5) + floor(q12 * bnb);
float bwk = bS - bnb * floor(bS / bnb);
float br = length(c);
float ba = atan2(c.y, c.x) + 0.1309 * mx_kicks() + q11 * 0.03;
float bseg = 1.0471976;
float ba2 = ba - bseg * floor(ba / bseg);
ba2 = abs(ba2 - bseg * 0.5);
float2 bk = float2(cos(ba2), sin(ba2)) * br;
float2 bwp = bc_rot(bk - float2(0.135 + 0.012 * q1, 0.0), 0.6 + 0.15 * sin(q11 * 0.7)) / (0.19 * (1.0 + 0.05 * q1));
float3 bwl = cou_leaf(bwp, bwk);
float bwc = smoothstep(0.12, 0.22, max(bwl.x, max(bwl.y, bwl.z)));
float3 bwcol = saturate((bwl - float3(0.25, 0.25, 0.25)) / 0.75) * (0.62 + 0.10 * q1 + 0.12 * q9);
float3 bs = float3(0.008, 0.022, 0.016) + float3(0.02, 0.035, 0.02) * smoothstep(0.5, 0.0, br);
float bfl = 0.0;
for (int L = 0; L < 3; L++)
{
    bs = lerp(bs, bwcol, bwc * step(1.5, bfl));
    float bnr = bfl * 0.5;
    float bcs = 0.10 + 0.14 * bnr * bnr;
    float2 bpc = bw + float2(0.03 * mx_kicks() * (0.5 + bnr) + q11 * 0.015 + bfl * 0.37, -q4 * lerp(0.05, 0.17, bnr) + bfl * 0.61);
    float2 bid = floor(bpc / bcs);
    float2 blp = (bpc / bcs) - bid - float2(0.5, 0.5);
    float bh = bc_hash(bid + float2(bfl * 13.0, 0.0));
    float bh2 = bc_hash(bid + float2(19.1, 7.3 + bfl * 5.0));
    float bkeep = step(lerp(0.50, 0.40, bnr), bh2);
    blp.x -= 0.16 * sin(q11 * (0.9 + 0.7 * bh2) + bh * 6.2831853);
    float bflip = cos(q11 * (0.6 + 1.2 * bh2) * (1.0 + 0.5 * bnr) + bh * 6.2831853 + 3.1416 * q19 * step(0.75, bc_hash(bid + float2(q20, 5.0))));
    float brot = bh * 6.2831853 + 0.8 * sin(q11 * (0.5 + bh2) + bh * 9.0);
    float bsz = 0.74 + 0.12 * bh2 + 0.16 * q1 * bnr;
    float2 bp = bc_rot(blp, brot) / bsz;
    bp.x = bp.x / ((step(0.0, bflip) * 2.0 - 1.0) * max(abs(bflip), 0.07));
    float bk2 = floor((q20 + 8.0 * bh) / 8.0) + 3.0 * floor(q24 + 0.5) + floor(q12 * bnb) + step(0.82, bh2);
    bk2 = bk2 - bnb * floor(bk2 / bnb);
    float3 bl = cou_leaf(bp, bk2);
    float bcov = smoothstep(0.12, 0.22, max(bl.x, max(bl.y, bl.z))) * bkeep * step(abs(blp.x), 0.5);
    float3 bcol = saturate((bl - float3(0.25, 0.25, 0.25)) / 0.75);
    bcol = lerp(bcol, float3(0.55, 0.62, 0.50) * dot(bcol, float3(0.33, 0.33, 0.33)) * 1.6, step(bflip, 0.0) * 0.55);
    float bau = bauto * (0.5 + 0.5 * bh);
    bcol = lerp(bcol, float3(1.0, 0.50, 0.12) * dot(bcol, float3(0.5, 0.4, 0.1)) * 1.5, bau * 0.75);
    bcol *= 0.28 + 0.55 * bnr;
    float2 bgp = blp - float2(0.08, -0.06);
    float bdew = smoothstep(0.035, 0.0, length(bgp)) * q21 * step(0.6, bc_hash(bid + float2(q28, 1.0))) * bnr;
    bcol += float3(0.9, 1.0, 0.95) * bdew;
    bs = lerp(bs, bcol, bcov);
    bfl += 1.0;
}
s = bs;
""" % {"n": NBOT})


# ================================================================= dandelion
# Dandelion clocks at night (CC0 photographs): a big one on its stem in the middle, two smaller ones either side, all
# swaying with the bass and bobbing on the kick, a few loose seeds drifting across, nudged on by every hat and
# catching the light on it. On a drop the clocks blow apart: the seeds stream out from the heads in uneven rays and
# thin away over five flashes, leaving the bare middles, with far more seeds in the air; ten flashes on they grow
# back.
src("dandelion", "Dandelion clocks", "dandelion clocks swaying with the bass that blow apart on the drop, seeds drifting on the hats",
    "new (nature): CC0 photographs of dandelion seed heads", ["cou_clock", "rot", "hash", "mx_since"],
    """float dbur = step(0.5, q24) * saturate((q30 + mx_since_flash() * 1.6) / 5.0) * (1.0 - saturate((q30 - 10.0) / 6.0));
float3 ds = lerp(float3(0.004, 0.012, 0.03), float3(0.012, 0.03, 0.025), saturate(c.y * 2.0 + 0.5));
float dsw = 0.05 * sin(q11 * 0.6) + 0.06 * (q8 - 1.0) * sin(q11 * 1.7);
float2 dbase = float2(0.0, 0.40);
float2 dp0 = dbase + bc_rot(c - dbase, dsw);
float3 dm = cou_clock((dp0 - float2(0.0, 0.07)) / (0.62 * (1.0 + 0.02 * q1)), 0.0, float2(0.0, -0.08), 0.35, dbur, 1.0);
float2 dp1 = bc_rot(c - float2(-0.34, -0.06), dsw * 1.4 + 0.1) / (0.24 * (1.0 + 0.03 * q1));
float3 dl = cou_clock(dp1, 1.0, float2(0.0, 0.0), 0.45, saturate(dbur * 1.2), 2.0);
float2 dp2 = bc_rot(c - float2(0.35, 0.09), -dsw * 1.2 - 0.2) / (0.20 * (1.0 + 0.03 * q1));
float3 dr = cou_clock(dp2, 1.0, float2(0.0, 0.0), 0.45, saturate(dbur * 0.9), 3.0);
ds = max(ds, dl * 0.45);
ds = max(ds, dr * 0.40);
ds = lerp(ds, dm * 0.60, smoothstep(0.08, 0.2, max(dm.x, max(dm.y, dm.z))));
float dfl = 0.0;
for (int L = 0; L < 2; L++)
{
    float dcs = 0.07 + 0.05 * dfl;
    float2 dpc = c + float2(-q4 * (0.05 + 0.05 * dfl) - (q28 - q21) * 0.006 * (1.0 + dfl) + dfl * 0.37, q11 * (0.012 + 0.01 * dfl) + 0.02 * sin(q11 * 0.4 + c.x * 3.0) + dfl * 0.61);
    float2 did = floor(dpc / dcs);
    float2 dlp = (dpc / dcs) - did - float2(0.5, 0.5);
    float dh = bc_hash(did + float2(dfl * 11.0, 4.0));
    float dkeep = step(lerp(0.90, 0.68, dbur), dh);
    float2 djt = (float2(bc_hash(did + float2(1.3, 7.1)), bc_hash(did + float2(5.9, 2.2))) - float2(0.5, 0.5)) * 0.5;
    float2 dsp = bc_rot(dlp - djt, 0.6 * sin(q11 * (0.5 + dh) + dh * 6.3) + 0.3) / (0.42 + 0.18 * dfl);
    float3 dsd = cou_dand(dsp, 0.0) * dkeep;
    float dgl = q21 * step(0.6, bc_hash(did + float2(q28, 2.0)));
    ds = max(ds, dsd * (0.22 + 0.18 * dfl + 0.35 * dgl));
    dfl += 1.0;
}
s = ds;
""")

# ================================================================= lichen
# Lichen and moss close up (CC0 photographs), so close they stop looking like anything on Earth: the photograph
# repeated as its own mirror image and mirrored left to right like an ink blot, slowly flowing and folding over itself, a second layer of it turning the other
# way beneath; the whole surface breathes in and out with the bass, a ripple runs out from the middle on each kick,
# and the brightest ridges glow in a shifting alien colour that the hats catch. A new close-up fades in every forty
# seconds or so. Dark: the photograph's own colours pushed down and towards the glow.
src("lichen", "Lichen", "lichen and moss close up, slow and alien, flowing and breathing with the bass, ridges glowing",
    "new (nature): CC0 close-up photographs of lichen and moss", ["cou_lich", "rot", "hsv", "mx_since"],
    """float lkk = q11 / 40.0 + floor(q12 * 4.0);
float lka = floor(lkk);
float lkb = lka + 1.0;
lka = lka - 4.0 * floor(lka / 4.0);
lkb = lkb - 4.0 * floor(lkb / 4.0);
float lxf = smoothstep(0.88, 1.0, frac(lkk));
float lbr = 1.0 + 0.14 * clamp(q3 - 1.0, -0.5, 0.8) + 0.05 * sin(q11 * 0.21);
float lsk = mx_since_kick();
float lr = length(c);
float2 lc = c * (1.0 + 0.012 * sin((lr - lsk * 0.5) * 40.0) * exp(-lsk * 3.0));
float2 lp = bc_rot(float2(abs(lc.x), lc.y), q11 * 0.012) * 2.8 / lbr;
lp += 0.10 * float2(sin(lp.y * 3.1 + q11 * 0.11), cos(lp.x * 2.7 - q11 * 0.09)) + float2(q11 * 0.008, q4 * 0.01);
float2 lq = bc_rot(lc, -q11 * 0.02) * 4.1 / lbr + float2(3.7, 1.3) + 0.06 * float2(cos(lc.y * 4.0 - q11 * 0.13), sin(lc.x * 5.0 + q11 * 0.1));
float3 la = lerp(cou_lich(lp, lka), cou_lich(lp, lkb), lxf);
float3 lb = lerp(cou_lich(lq, lka), cou_lich(lq, lkb), lxf);
float3 lt = lerp(la, lb, 0.30 * smoothstep(0.3, 0.7, dot(lb, float3(0.3, 0.5, 0.2))));
float ll = dot(lt, float3(0.30, 0.55, 0.15));
float3 lal = bc_hsv(0.42 + 0.25 * sin(q11 * 0.05) + ll * 0.35 + 0.08 * q24, 0.75, 1.0);
float3 lcol = lerp(lt, lal * ll, 0.55) * ll * 0.55;
lcol += lal * smoothstep(0.72, 0.95, ll) * (0.16 + 0.22 * q21);
lcol *= 1.0 - 0.5 * smoothstep(0.3, 0.7, lr);
s = lcol;
""")

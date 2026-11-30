"""Mixer SOURCES from home in Co. Kilkenny (30 Nov 2026, Benji's ask: garden furniture, hurls, knitting needles, sewing
machines). Each object is a real photograph cut out (homeplace_cells/, "ARTWORK SOURCES.txt"), and each one does its own
thing on the beat rather than drifting across:

    monobloc  a stack of white plastic monobloc chairs on a dark lawn, swaying on the kick; on the drop the stack
              topples, the chairs flying and landing all over the grass, and from the eighth flash on they hop back
              onto the stack a step a flash
    gale      a garden in a storm: chairs and the green bench blowing at you across the lawn, cartwheeling, every kick a
              gust; the rotary clothes line spinning in the wind, faster on the kick; rain on the hats
    hurl      an ash hurl swinging through on every kick and the sliotar flying off it into the camera (three after a drop)
    knitting  two needles over a half-made Aran: the tips click on the hats, a new row of honeycomb stitch every bar
              (the piece grows down the screen for 20 bars, then starts again); the finished cardigan held up on a drop
    singer    a Singer 66 head: the needle hammering the beat, the cloth moving on a stitch each kick and the red thread
              line running away across the screen (it starts again from the needle on a drop)
  quieter ones, for the BACK layer:
    aranwall  Aran honeycomb stitch as a dark wall, a row up every bar, a lamp moving slowly across it
    lawnnight the garden after dark: chairs, the bench and the clothes line, the line turning slowly, the chairs
              rocking on the kick

One sheet: textures/bc_homeplace.png (homeplace_cells/make_sheet.py), colour, 4 x 4 cells of 512 px. Colours were lifted
into 64..255 on black when cut (couture_cut colour), so hp_cell() takes that back off and gives the cover in w.
No words on screen; the photographs' brand names are painted out. THE PART CONTRACT at the top of mixer.py holds: dark
grounds, the kick, snare and hats move small things, only the drop changes a large area (the cardigan, the fall).
"""

NEEDS = {
    # hp_cell(p, idx): cell idx of the homeplace sheet at p (cell units, centred, y down): xyz its colour, w its cover
    "hp_sheet": """sampler sampler_fw_bc_homeplace;
float4 hp_cell(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(idx / 4.0 + 0.001);
    float col = idx - row * 4.0;
    float3 t = tex2D(sampler_fw_bc_homeplace, float2((col + q.x) / 4.0, (row + q.y) / 4.0)).xyz * inb;
    float a = smoothstep(0.12, 0.24, max(t.x, max(t.y, t.z)));
    return float4(saturate((t - float3(0.25, 0.25, 0.25)) / 0.75), a);
}
""",
    # hp_map(c, a, b, ea, eb): the cell position that puts the cell's segment ea..eb onto the screen's segment a..b
    # (turned and scaled to fit, not stretched): one call places a hurl or a knitting needle between two points
    "hp_map": """float2 hp_map(float2 p, float2 a, float2 b, float2 ea, float2 eb)
{
    float2 ds = b - a;
    float ls = max(length(ds), 0.0001);
    float2 us = ds / ls;
    float2 dc = eb - ea;
    float lc = length(dc);
    float2 uc = dc / lc;
    float2 d = p - a;
    float al = dot(d, us);
    float pp = us.x * d.y - us.y * d.x;
    return ea + (uc * al + float2(-uc.y, uc.x) * pp) * (lc / ls);
}
""",
    # hp_lawn(c, hz, sway): a mown lawn at night to the horizon hz (stripes running away, tufts), a near-black sky
    "hp_lawn": """float3 hp_lawn(float2 p, float hz, float sway)
{
    float g = p.y - hz;
    float3 sky = float3(0.006, 0.008, 0.018) + float3(0.008, 0.012, 0.026) * smoothstep(-0.30, hz, p.y);
    float gp = max(g, 0.004);
    float stripe = step(0.5, frac((p.x + sway * 0.015 * gp) / gp * 0.16 + 0.25));
    float tuft = bc_hash(floor(float2(p.x * 300.0 + sway * 3.0 * gp, p.y * 520.0)));
    float pool = 0.55 + 0.45 * smoothstep(0.55, 0.0, length((p - float2(0.0, 0.16)) * float2(0.9, 2.2)));
    float3 grass = float3(0.030, 0.055, 0.024) * (0.72 + 0.28 * stripe) * (0.75 + 0.5 * tuft) * pool;
    return lerp(sky, grass, smoothstep(-0.002, 0.003, g));
}
""",
}
NEED_DEPS = {"hp_lawn": ["hash"]}

SOURCES = {}


def _indent(code):
    return "".join("    " + l + "\n" if l.strip() else "\n" for l in code.strip("\n").split("\n"))


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# The cells (homeplace_cells/make_sheet.py): 0 monobloc chair, 1 hurl, 2 sliotar, 3 knitting needle, 4 Aran honeycomb
# close up, 5 Aran cardigan, 6 Singer 66 head, 7 Singer treadle, 8 green bench, 9 rotary clothes line, 10 Singer
# Spartan, 11 skein with needles, 12 ball of wool with needles. Points measured on the cells (px / 512 - 0.5):
#   hurl: the end of the grip (-0.42, -0.30), the middle of the bas (0.32, 0.145)
#   needle: the end that was in the ball (-0.43, 0.447), the knob (0.434, -0.45)
#   Singer 66: the needle bar under the face plate x -0.297..-0.258, from the plate (-0.034) to the needle's tip (0.227)

# ================================================================= monobloc
# The stack stands in a floodlit pool on the lawn, leaning one way and the other on each kick (more the higher up).
# A drop knocks it: every chair flies off on its own arc (up and out), turning as it goes, lands on its side, its back
# or upside down where its own throw takes it, and bounces. From the eighth flash after the drop the chairs hop back,
# a step on each flash, until the stack is whole again at the twentieth. Each drop throws them somewhere new.
src("monobloc", "Monobloc stack", "a stack of white plastic garden chairs swaying on the kick, knocked flying across the lawn on the drop and hopping back",
    "new (homeplace): a photograph of a white monobloc chair", ["hp_sheet", "hp_lawn", "rot", "hash", "mx_since"],
    """float3 ms = hp_lawn(c, -0.10, 0.0);
float mtd = lerp(99.0, -0.8 * log2(max(q23, 0.00001)), step(0.5, q24));
float mrs = smoothstep(8.0, 20.0, q30);
float mwt = mx_since_kick();
float mwob = exp(-mwt * 4.0) * sin(mwt * 16.0) * (step(0.5, frac(q2 * 0.5)) * 2.0 - 1.0);
ms *= 1.0 - 0.65 * mrs * smoothstep(0.11, 0.0, length((c - float2(0.0, 0.205)) * float2(1.0, 4.5)));
float mk = 0.0;
for (int L = 0; L < 8; L++)
{
    float mh1 = bc_hash(float2(mk, 3.0 + q24));
    float mh2 = bc_hash(float2(mk, 7.0 + q24));
    float mh3 = bc_hash(float2(mk, 11.0 + q24));
    float2 mp0 = float2(mk * mk * 0.0011 * mwob, 0.13 - mk * 0.027);
    float2 mv = float2((mh1 - 0.5) * 1.1 + (mk - 3.5) * 0.04, -0.30 - 0.45 * mh2);
    float mgy = 0.10 + 0.075 * mh3 - 0.025 * step(0.5, abs(mh3 - 0.5));
    float mt = min(mtd, 3.0);
    float mtl = (-mv.y + sqrt(mv.y * mv.y + 4.4 * max(mgy - mp0.y, 0.0))) / 2.2;
    float mtt = min(mt, mtl);
    float2 mpf = mp0 + mv * mtt + float2(0.0, 1.1 * mtt * mtt);
    float mb = max(mt - mtl, 0.0);
    mpf.y -= 0.025 * abs(sin(mb * 11.0)) * exp(-mb * 6.0);
    float mrest = lerp(lerp(1.5708, -1.5708, step(0.25, mh3)), lerp(3.1416, 0.35, step(0.75, mh3)), step(0.5, mh3));
    float mang = mrest * smoothstep(0.0, mtl, mtt);
    float2 mpos = lerp(mpf, mp0, mrs);
    mang = lerp(mang, mk * 0.012 * mwob, mrs);
    float2 mpc = bc_rot(c - mpos, -mang) / 0.16;
    float4 mch = hp_cell(mpc, 0.0);
    float mlit = 0.40 + 0.40 * smoothstep(0.35, -0.25, mpc.x + mpc.y) - 0.012 * mk * mrs;
    ms = lerp(ms, mch.xyz * float3(0.78, 0.80, 0.86) * mlit, mch.w);
    mk += 1.0;
}
s = ms;
""")

# ================================================================= gale
# A storm across the garden: chairs (and now and then the green bench) blowing out of the dark towards you, bouncing
# and cartwheeling over the grass, near ones big and gone past; each kick a gust that throws them all on and turns
# them. The rotary clothes line in the middle distance spinning in the wind, kicked round faster, the grass streaming;
# rain slanting on the hats. Nearer things hide further ones (a depth test per pixel).
src("gale", "Garden in a gale", "monobloc chairs and the green bench blowing at you across a lawn in a storm, the rotary line spinning, a gust on every kick",
    "new (homeplace): photographs of a monobloc chair, a park bench and a rotary clothes line", ["hp_sheet", "hp_lawn", "rot", "hash", "mx_kicks"],
    """float ggu = mx_kicks();
float3 gs = hp_lawn(c, -0.10, q11 * 4.0 + ggu * 3.0);
float gsp = q11 * 0.9 + ggu * 0.8;
float gcs = cos(gsp);
float2 grq = bc_rot(c - float2(0.17, -0.07), 0.05 * sin(q11 * 1.3) + 0.04 * q1) / 0.36;
grq.x = grq.x / ((step(0.0, gcs) * 2.0 - 1.0) * max(abs(gcs), 0.07));
float4 grt = hp_cell(grq + float2(0.0, -0.08), 9.0);
gs = lerp(gs, grt.xyz * float3(0.40, 0.42, 0.48) * (0.55 + 0.45 * abs(gcs)), grt.w);
float gzb = 99.0;
float gk = 0.0;
for (int L = 0; L < 8; L++)
{
    float gh1 = bc_hash(float2(gk, 1.7));
    float gh2 = bc_hash(float2(gk, 5.3));
    float gh3 = bc_hash(float2(gk, 9.1));
    float gf = frac(q11 * (0.045 + 0.03 * gh1) + ggu * 0.03 + gh2);
    float gcyc = floor(q11 * (0.045 + 0.03 * gh1) + ggu * 0.03 + gh2);
    float gh4 = bc_hash(float2(gk, gcyc));
    float gz = lerp(6.0, 0.9, gf);
    float gwx = (gh4 - 0.5) * 1.4 + (gf - 0.5) * (0.5 + 0.5 * gh1);
    float gsz = 0.17 / gz;
    float gben = step(0.75, gh3);
    float gsc = lerp(gsz, gsz * 1.6, gben);
    float gpi = 3.1416 * (6.0 + 4.0 * gh1);
    float ghop = abs(sin(gf * gpi)) * 0.7 * gsz;
    float2 gctr = float2(gwx / gz * 0.55, -0.10 + 0.30 / gz - gsc * 0.42 - ghop);
    float gang = (gf * (7.0 + 6.0 * gh2) + ggu * 0.5 * gh1) * (step(0.5, gh1) * 2.0 - 1.0) * (1.0 - 0.8 * gben);
    float4 gt = hp_cell(bc_rot(c - gctr, -gang) / gsc, lerp(0.0, 8.0, gben));
    float gfd = smoothstep(0.0, 0.15, gf) * smoothstep(1.0, 0.86, gf);
    float ga = gt.w * step(gz, gzb) * step(0.02, gfd);
    gs = lerp(gs, gt.xyz * lerp(float3(0.72, 0.74, 0.80), float3(1.0, 1.0, 1.0), gben) * (0.20 + 0.45 * gfd), ga);
    gzb = lerp(gzb, gz, step(0.5, ga));
    gk += 1.0;
}
float2 gr = float2((c.x - c.y * 0.35) * 150.0, 0.0);
float gcol = floor(gr.x);
float grn = frac(c.y * 4.0 + q11 * (2.6 + bc_hash(float2(gcol, 4.0))) + bc_hash(float2(gcol, 8.0)));
gs += float3(0.05, 0.06, 0.08) * step(0.82, bc_hash(float2(gcol, floor(q28 * 0.5)))) * smoothstep(0.0, 0.05, grn) * smoothstep(0.25, 0.05, grn) * smoothstep(0.5, 0.0, abs(frac(gr.x) - 0.5)) * (0.3 + 0.7 * q21);
s = gs;
""")

# ================================================================= hurl
# A hurley from above the frame, cocked back out of sight; every kick swings it down through the middle of the screen
# and out the other side (ghosts of the swing trailing it), and it comes back up for the next. As the bas passes the
# bottom it hits the sliotar, which flies away from it and into the camera, turning, growing as it comes (and gone
# before it fills the screen). For four flashes after a drop each strike sends three.
src("hurl", "Hurl and sliotar", "an ash hurl swinging through on every kick, the sliotar flying off it into the camera",
    "new (homeplace): a photograph of a hurley and sliotar", ["hp_sheet", "hp_map", "hp_lawn", "rot", "hash", "mx_since", "mx_dropwin"],
    """float3 hs = hp_lawn(c, -0.02, 0.0) * 0.85;
float ht = mx_since_kick();
float hsw = smoothstep(0.0, 0.11, ht);
float hth = lerp(lerp(2.9, -0.35, hsw), 2.9, smoothstep(0.18, 0.60, ht));
float2 hpv = float2(0.05, -0.20);
float hk = 3.0;
for (int L = 0; L < 4; L++)
{
    float hga = hth + hk * 0.16 * step(ht, 0.18);
    float2 hb = hpv + float2(cos(hga), sin(hga)) * 0.42;
    float4 hc = hp_cell(hp_map(c, hpv, hb, float2(-0.42, -0.30), float2(0.32, 0.145)), 1.0);
    float hw = lerp(0.30 / (1.0 + hk) * step(ht, 0.18), 1.0, step(hk, 0.5));
    hs = lerp(hs, hc.xyz * float3(0.80, 0.74, 0.62) * 0.85, hc.w * hw);
    hk -= 1.0;
}
float hn = 1.0 + 2.0 * mx_dropwin(4.0);
float hj = 0.0;
for (int L = 0; L < 3; L++)
{
    float hbt = ht - 0.06 - hj * 0.03;
    float hf = saturate(hbt / 0.55);
    float hz = 1.0 - 0.88 * hf;
    float2 haim = float2((bc_hash(float2(q2, hj)) - 0.5) * 0.55, (bc_hash(float2(q2, hj + 7.0)) - 0.5) * 0.3 - 0.05);
    float2 hpos = haim + (float2(0.05 + 0.02 * hj, 0.21) - haim) * hz;
    hpos.y -= 0.12 * sin(hf * 3.1416) * hz;
    float hr = min(0.020 / hz, 0.14);
    float4 hbl = hp_cell(bc_rot(c - hpos, hbt * 13.0 + hj) / (hr * 2.2), 2.0);
    float hvis = step(0.0, hbt) * smoothstep(0.56, 0.44, hbt) * step(hj, hn - 0.5);
    hs = lerp(hs, hbl.xyz * float3(0.85, 0.83, 0.78) * (0.60 + 0.20 * hf), hbl.w * hvis);
    hj += 1.0;
}
s = hs;
""")

# ================================================================= knitting
# Under a lamp: two needles meeting over the top of a half-made piece of Aran (honeycomb stitch), their tips clicking
# together on the hats, one then the other; the wool running up to them from a skein in the corner. Every bar a new
# row slides off the needles and the piece grows down the screen, for 20 bars, then it starts again. On a drop the
# finished cardigan is held up in front of it for a couple of seconds.
src("knitting", "Aran knitting", "two needles clicking on the hats over a growing piece of Aran, a new row every bar; the finished cardigan held up on a drop",
    "new (homeplace): photographs of a knitting needle, Aran honeycomb stitch, a skein and an Aran cardigan", ["hp_sheet", "hp_map", "hash", "mx_kicks"],
    """float3 ks = float3(0.014, 0.010, 0.010) + float3(0.040, 0.026, 0.014) * smoothstep(0.55, 0.0, length(c - float2(0.0, -0.08)));
float kbr = mx_kicks() / 4.0;
float krw = floor(kbr) + smoothstep(0.75, 1.0, frac(kbr));
krw = krw - 20.0 * floor(krw / 20.0);
float ky0 = -0.165;
float kh = 0.06 + krw * 0.016;
float kx = c.x - 0.012 * sin(q11 * 0.6) * (c.y - ky0) * 4.0;
float kin = step(abs(kx), 0.155 - 0.01 * smoothstep(0.0, 0.02, c.y - ky0 - kh + 0.02)) * step(ky0, c.y) * step(c.y, ky0 + kh);
float kv = (ky0 + kh - c.y) / 0.155 * 0.15;
float ktri = 0.78 - abs(kv - 1.56 * floor(kv / 1.56) - 0.78);
float4 kf = hp_cell(float2(kx / 0.155 * 0.15, 0.39 - ktri), 4.0);
float kfr = 1.0 - smoothstep(0.0, 0.03, c.y - ky0);
float3 kcl = kf.xyz * float3(0.80, 0.74, 0.62) * (0.55 + 0.25 * kfr + 0.15 * smoothstep(0.75, 1.0, frac(kbr))) * (1.0 - 0.35 * smoothstep(0.10, 0.30, c.y));
ks = lerp(ks, kcl, kin);
float4 ksk = hp_cell((c - float2(0.34, 0.185)) / 0.18, 11.0);
ks = lerp(ks, ksk.xyz * float3(0.42, 0.39, 0.35), ksk.w);
float kpr = frac(q28 * 0.5) * 2.0;
float2 ktl = float2(0.05, ky0 + 0.012 - 0.022 * q21 * (1.0 - kpr));
float2 ktr = float2(-0.05, ky0 + 0.012 - 0.022 * q21 * kpr);
float kys = c.x - ktr.x;
float kyx = saturate(kys / (0.29 - ktr.x));
float kyc = lerp(ktr.y + 0.01, 0.15, kyx) + 0.07 * sin(kyx * 3.1416) + 0.006 * sin(kyx * 18.0 + q11 * 2.0) * q21;
float kyn = smoothstep(0.0035, 0.0012, abs(c.y - kyc)) * step(0.0, kys) * step(c.x, 0.29);
ks = lerp(ks, float3(0.46, 0.42, 0.35), kyn * 0.85);
float4 knl = hp_cell(hp_map(c, ktl, float2(-0.36, -0.215), float2(-0.43, 0.447), float2(0.434, -0.45)), 3.0);
ks = lerp(ks, knl.xyz * float3(0.55, 0.53, 0.50), knl.w);
float4 knr = hp_cell(hp_map(c, ktr, float2(0.36, -0.215), float2(-0.43, 0.447), float2(0.434, -0.45)), 3.0);
ks = lerp(ks, knr.xyz * float3(0.55, 0.53, 0.50), knr.w);
float kcd = saturate(q23 * 1.8) * step(0.5, q24);
float4 kcg = hp_cell((c - float2(0.0, 0.01 + 0.06 * (1.0 - kcd))) / 0.50, 5.0);
ks = lerp(ks, kcg.xyz * float3(0.72, 0.68, 0.58) * 0.75, kcg.w * kcd);
s = ks;
""")

# ================================================================= singer
# A Singer 66 head, big, in a dark room under its own lamp: on every kick the needle hammers down into the cloth and
# back up, and the cloth moves on by one stitch. A dark tweed runs under the foot from one side of the screen to the
# other, and the red thread's line of stitches runs away from the needle across it to the edge of the screen. On a
# drop the cloth is new: the line starts again from the needle and grows, a stitch a flash.
src("singer", "Singer stitching", "a Singer sewing machine's needle hammering the beat, the cloth moving a stitch each kick, the red line running away across the screen",
    "new (homeplace): a photograph of a Singer 66 treadle head", ["hp_sheet", "hash", "mx_kicks", "mx_since"],
    """float3 es = float3(0.016, 0.012, 0.014) + float3(0.045, 0.034, 0.022) * smoothstep(0.50, 0.0, length((c - float2(-0.10, 0.02)) * float2(0.8, 1.2)));
float2 em = float2(0.12, -0.02);
float2 epc = (c - em) / 0.52;
float et = mx_since_kick();
float ed = 0.055 * smoothstep(0.0, 0.035, et) * (1.0 - smoothstep(0.07, 0.24, et));
float esl = 0.018;
float exf = c.x + mx_kicks() * esl;
float eyt = em.y + 0.2266 * 0.52;
float exn = em.x - 0.2775 * 0.52;
float eon = step(eyt - 0.010, c.y) * step(c.y, eyt + 0.045 + 0.03 * (c.x - exn));
float etw = bc_hash(floor(float2(exf * 520.0, c.y * 520.0)));
float ehb = step(0.5, frac(exf * 70.0 + abs(frac(c.y * 55.0) - 0.5) * 1.2));
float3 ecl = float3(0.095, 0.075, 0.085) * (0.65 + 0.35 * etw) * (0.8 + 0.2 * ehb) * (0.6 + 0.6 * smoothstep(0.5, 0.0, abs(c.x - exn)));
float elen = lerp(99.0, (q30 + 1.0) * esl * 1.6, step(q30, 60.0));
float edash = step(frac(exf / esl), 0.62) * step(abs(c.y - eyt - 0.008), 0.0030) * step(c.x, exn) * step(exn - c.x, elen);
ecl = lerp(ecl, float3(0.70, 0.07, 0.11), edash);
float4 ehd = hp_cell(epc, 6.0);
float ein = step(-0.300, epc.x) * step(epc.x, -0.255) * step(-0.034, epc.y) * step(epc.y, 0.2266 + ed);
float2 epn = float2(epc.x, lerp(epc.y, max(epc.y - ed, -0.034), ein));
float4 end = hp_cell(epn, 6.0);
float3 ehc = ehd.xyz * 0.80;
float ewh = ehd.w * (1.0 - step(0.205, epc.y) * eon);
es = lerp(es, ecl, eon);
es = lerp(es, ehc, ewh);
es = lerp(es, end.xyz * 0.85, end.w * ein);
s = es;
""")

# ================================================================= aranwall (calm: for the BACK layer)
# A wall of Aran honeycomb stitch, close and dark, rising a row every bar, lit by a lamp that wanders slowly across it.
src("aranwall", "Aran wall", "Aran honeycomb stitch as a dark wall, rising a row every bar, a lamp wandering across it",
    "new (homeplace): a photograph of Aran honeycomb stitch", ["hp_sheet", "mx_kicks"],
    """float2 ap = c / 0.42 * 0.6 + float2(0.0, mx_kicks() / 4.0 * 0.025 + q11 * 0.002);
float2 atr = float2(0.58, 0.78) - abs(ap - float2(1.16, 1.56) * floor(ap / float2(1.16, 1.56)) - float2(0.58, 0.78));
float4 aw = hp_cell(atr - float2(0.29, 0.39), 4.0);
float alp = 0.35 + 0.65 * smoothstep(0.55, 0.0, length(c - float2(0.30 * sin(q11 * 0.11), 0.10 * sin(q11 * 0.07))));
s = aw.xyz * float3(0.42, 0.37, 0.30) * alp;
""")

# ================================================================= lawnnight (calm: for the BACK layer)
# The garden after dark: three monobloc chairs and the green bench left out on the lawn, the rotary line turning
# slowly behind them; the chairs rock a little on the kick.
src("lawnnight", "Lawn at night", "the garden after dark: monobloc chairs and the green bench on the lawn, the rotary line turning slowly",
    "new (homeplace): photographs of a monobloc chair, a park bench and a rotary clothes line", ["hp_sheet", "hp_lawn", "rot", "mx_since"],
    """float3 ls = hp_lawn(c, -0.07, q11 * 0.5);
float lsp = q11 * 0.25;
float lcs = cos(lsp);
float2 lrq = (c - float2(-0.20, -0.07)) / 0.24;
lrq.x = lrq.x / ((step(0.0, lcs) * 2.0 - 1.0) * max(abs(lcs), 0.07));
float4 lrt = hp_cell(lrq + float2(0.0, -0.10), 9.0);
ls = lerp(ls, lrt.xyz * float3(0.30, 0.32, 0.38) * (0.6 + 0.4 * abs(lcs)), lrt.w);
float4 lbn = hp_cell((c - float2(0.20, 0.035)) / 0.26, 8.0);
ls = lerp(ls, lbn.xyz * 0.55, lbn.w);
float lwt = mx_since_kick();
float lrk = exp(-lwt * 5.0) * sin(lwt * 14.0) * 0.06;
float4 lc1 = hp_cell(bc_rot(c - float2(-0.06, 0.115), lrk) / 0.15, 0.0);
ls = lerp(ls, lc1.xyz * float3(0.55, 0.57, 0.62), lc1.w);
float4 lc2 = hp_cell(bc_rot(c - float2(0.36, 0.15), 1.5708 - lrk) / 0.17, 0.0);
ls = lerp(ls, lc2.xyz * float3(0.60, 0.62, 0.68), lc2.w);
float4 lc3 = hp_cell(bc_rot(c - float2(-0.36, 0.19), -lrk * 0.5) / 0.19, 0.0);
ls = lerp(ls, lc3.xyz * float3(0.62, 0.64, 0.70), lc3.w);
s = ls;
""")

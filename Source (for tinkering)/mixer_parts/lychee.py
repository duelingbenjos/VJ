"""The Y2K chrome side (2 Dec 2026, Benji: a hyperpop album-cover look he sent - its STYLE only: none of that record's
lettering, words, logo or its idea). Dusty lilac stucco, mint and cyan neon, an acid lime accent, pearly chrome. All the
3D is drawn ONCE, offline, with SceneKit (lychee_cells/make_lychee.swift, packed by make_sheet.py): the presets only
read pictures, a handful of texture reads a pixel, no raymarching, so it runs on a weak GPU too.

  SOURCES
    lychee      the album cover: one hero object as a product shot (a sliotar in cling film, a barcode and a lime
                sticker), tilted, a hard shadow on lilac stucco, neon chrome barbed spikes radiating behind it, and an
                approved slogan above it in our own spiky pearl-chrome lettering, turning a little and catching the
                light on each kick. The spikes' glow pulses on the kick, the drop swells the light and spins the spikes
    lycheenight the same cover in the dark (the dark one Benji wants for the crowd): the stucco near-black green, lit
                only by the neon, the glow carrying it, the hero lit from the side
    neonspikes  the spikes on their own in the dark: two rings of barbed neon chrome turning against each other, the
                glow pulsing on the kick, the slogan floating in front; the drop punches them out
  LOOKS
    y2kglow     a mint-cyan bloom round the bright parts and a pearly sheen on the highlights; the kick's pop calmed to
                8% (dreamy.py's THE LIGHT), so a bright cover stays inside the flash rule
  POSTS
    bubbles     iridescent soap bubbles drifting up over anything: seven analytic circles (no texture), thin-film
                rainbow rims and a highlight; one pops on every fourth hat and grows back; they swell on the drop
  PALETTES  lychee (anchor green, dusty brick, lilac, mint, pearl), lychee night (the same colours low: lilac turned
            to plum, only the brightest parts reach mint and pearl; the bright cover goes dark under it for free)

HEROES. The hero cells of bc_lychee.png that the cover uses, one per visit (q12). Cell 0 is the sliotar, cell 1 a can
of orange (drawn, not used yet). To try the can too: HEROES = [0, 1]. Another hero: draw it in make_lychee.swift
(renderHero), give it a cell in make_sheet.py, add the cell here.

WORDS. The eight slogans in bc_lyc_words.png are from the APPROVED list in SLOGANS.txt (make_sheet.py checks):
ANY CRAIC, SURE G'WAN, LET'S GO, FIERCE MILD, AMEN LADS, TRAIN!!!, CLASS, GET STUCK IN. One a visit, a new one on each
drop (as the slogan presets do since the 26 Nov review).

FLASH RULE. The bright cover is bright (lilac ground); its mean brightness stays put (the kick lights the spikes' glow
and the word's sheen, small things) and the capped pop is calmed by y2kglow. The drop's swell rises over 0.8 s.
Measured on the rig (mactest/mixtest.sh): see the commit message.
"""
from mixer import _indent

HEROES = [0]

NEEDS = {
    # lyc_cell(p, k): cell k of bc_lychee.png at p (cell units, centred, y down): rgb premultiplied, a cover (0 outside)
    # lyc_stucco(p): the stucco (drawn periodic, so it tiles): x the lit relief, y the height, z grit
    "lyc_sheet": """sampler sampler_fw_bc_lychee;
float4 lyc_cell(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_lychee, (float2(col, row) + q) * 0.5) * inb;
}
float3 lyc_stucco(float2 p)
{
    float2 q = clamp(frac(p), float2(0.001, 0.001), float2(0.999, 0.999));
    return tex2D(sampler_fw_bc_lychee, (float2(1.0, 1.0) + q) * 0.5).xyz;
}
""",
    # lyc_word(p, k, f): slogan k, frame f (0..3, the word turning) of bc_lyc_words.png; p in the 4:1 cell (x -0.5..0.5,
    # y -0.5..0.5, y down). lyc_chrome(p, k, t): the word turning smoothly at t (0..3), two frames blended
    "lyc_words": """sampler sampler_fw_bc_lyc_words;
float4 lyc_word(float2 p, float k, float f)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.004), float2(0.998, 0.996));
    float col = f - 2.0 * floor(f / 2.0 + 0.001);
    float row = 2.0 * k + floor(f / 2.0 + 0.001);
    return tex2D(sampler_fw_bc_lyc_words, float2((col + q.x) / 2.0, (row + q.y) / 16.0)) * inb;
}
float4 lyc_chrome(float2 p, float k, float t)
{
    float f0 = floor(t);
    float f1 = min(f0 + 1.0, 3.0);
    return lerp(lyc_word(p, k, f0), lyc_word(p, k, f1), smoothstep(0.0, 1.0, t - f0));
}
""",
    # the cover, bright (night 0) or dark (night 1): one function, so the two sources compile to the same code
    "lyc_cover": """float3 lyc_cover(float2 c, float night, float hero)
{
    float sw = drm_swell();
    float bt = mx_beat();
    float3 st = lyc_stucco(c * 0.85 + float2(0.37, 0.11));
    float3 lil = lerp(float3(0.50, 0.33, 0.56), float3(0.85, 0.62, 0.82), st.x) - float3(0.06, 0.05, 0.03) * st.z;
    float3 dark = float3(0.030, 0.062, 0.052) * (0.55 + 0.9 * st.x) + float3(0.020, 0.008, 0.026) * st.y;
    float3 g = lerp(lil, dark, night);
    float2 vg = c * float2(1.0, 1.6);
    g *= 1.0 - (0.45 + 0.25 * night) * dot(vg, vg);
    g += lerp(float3(0.10, 0.08, 0.10), float3(0.10, 0.30, 0.26), night) * exp(-dot(vg, vg) * 9.0) * (0.6 + 0.8 * sw);
    float2 sc = float2(0.0, 0.035);
    float sang = q11 * 0.035 + 0.7 * sw * step(0.5, q24);
    float4 sp = lyc_cell(bc_rot((c - sc) / (0.60 * (1.0 + 0.04 * sw)), sang), 2.0);
    float gl = (1.0 - sp.w);
    float pulse = 0.50 + 0.18 * q1 + 0.10 * (1.0 - frac(bt)) + 0.6 * night + 0.3 * sw;
    float3 o = g * (1.0 - sp.w) + sp.xyz * lerp(float3(1.0, 1.0, 1.0), float3(1.0, 1.0, 1.0) * pulse, gl);
    o = lerp(o, o * float3(0.80, 1.05, 1.0), night * sp.w);
    float bob = 0.006 * sin(bt * 3.1416) + 0.010 * sin(q11 * 0.7);
    float2 hp = float2(0.01 + 0.012 * sin(q11 * 0.23), 0.06 + bob);
    float2 hq = bc_rot((c - hp) / (0.52 * (1.0 + 0.025 * q1)), 0.07 * sin(q11 * 0.31 + q12 * 6.0));
    float4 h = lyc_cell(hq, hero);
    float3 hc = h.xyz * lerp(1.0, 0.62, night) + float3(0.05, 0.30, 0.26) * night * h.w * saturate(0.5 - hq.x * 1.6);
    o = o * (1.0 - h.w) + hc;
    float k = floor(frac((q24 + floor(q12 * 8.0)) / 8.0) * 8.0 + 0.001);
    float2 wp = float2(-0.005 + 0.010 * sin(q11 * 0.29), -0.165 + 0.006 * sin(q11 * 0.53 + 1.0));
    float2 wq = bc_rot(c - wp, -0.035 + 0.02 * sin(q11 * 0.41)) / float2(0.62, 0.155);
    float4 w = lyc_chrome(wq, k, 1.5 + 1.5 * sin(q11 * 0.45 + q12 * 6.0));
    float since = mx_since_kick();
    float shx = wq.x + wq.y * 0.35 + 0.7 - since * 3.2;
    float sheen = exp(-shx * shx * 30.0) * saturate(1.0 - since * 2.0);
    float3 wc = w.xyz * (1.0 + (1.0 - w.w) * (0.5 * night + 0.25 * q1)) + float3(1.0, 0.96, 0.92) * w.w * sheen * 0.55;
    o = o * (1.0 - w.w) + wc;
    return o;
}
""",
}
NEED_DEPS = {"lyc_cover": ["lyc_sheet", "lyc_words", "drm_light", "mx_beat", "mx_since", "rot"]}

# the hero for this visit: one of HEROES, picked by the visit's seed
_HERO = "%.1f" % HEROES[0] if len(HEROES) == 1 else "(" + " + ".join(
    "%.1f * step(abs(floor(frac(q12 * 7.13) * %d.0) - %d.0), 0.5)" % (h, len(HEROES), i) for i, h in enumerate(HEROES)) + ")"

SOURCES = {
    "lychee": dict(label="Lychee cover", about="Y2K album cover: a sliotar in cling film on lilac stucco, neon chrome spikes behind, a pearl-chrome slogan turning above",
                   origin="new (Y2K chrome, 2 Dec): pre-rendered SceneKit sheets bc_lychee, bc_lyc_words",
                   needs=["lyc_cover"], code=_indent("s = lyc_cover(c, 0.0, %s);\n" % _HERO)),
    "lycheenight": dict(label="Lychee night", about="the Y2K cover in the dark: near-black green stucco lit only by the neon, the glow carrying it",
                        origin="new (Y2K chrome, 2 Dec): as lychee, dark", needs=["lyc_cover"],
                        code=_indent("s = lyc_cover(c, 1.0, %s);\n" % _HERO)),
    "neonspikes": dict(label="Neon spikes", about="barbed neon chrome spikes turning against each other in the dark, glow on the kick, a chrome slogan floating in front",
                       origin="new (Y2K chrome, 2 Dec): pre-rendered SceneKit sheets bc_lychee, bc_lyc_words",
                       needs=["lyc_sheet", "lyc_words", "drm_light", "mx_beat", "mx_since", "rot"], code=_indent("""float sw = drm_swell();
float bt = mx_beat();
float3 st = lyc_stucco(c * 1.2 + float2(0.21, 0.63));
float3 o = float3(0.022, 0.046, 0.040) * (0.5 + 0.9 * st.x);
float2 vg = c * float2(1.0, 1.6);
o += float3(0.03, 0.11, 0.10) * exp(-dot(vg, vg) * 7.0) * (1.0 + 1.5 * sw);
float pulse = 1.0 + 0.30 * q1 + 0.15 * (1.0 - frac(bt)) + 0.5 * sw;
float punch = 1.0 + 0.10 * sw + 0.02 * q1;
float4 a = lyc_cell(bc_rot(c / (0.92 * punch), q11 * 0.045 + 0.9 * sw * step(0.5, q24)), 2.0);
o = o * (1.0 - a.w) + a.xyz * lerp(0.55, 0.55 * pulse, 1.0 - a.w) * float3(0.85, 1.0, 1.0);
float4 b = lyc_cell(bc_rot(float2(-c.x, c.y) / (0.55 * punch), -q11 * 0.07 + 1.3), 2.0);
o = o * (1.0 - b.w) + b.xyz * lerp(1.0, pulse, 1.0 - b.w);
float k = floor(frac((q24 + floor(q12 * 8.0)) / 8.0) * 8.0 + 0.001);
float2 wp = float2(0.010 * sin(q11 * 0.29), 0.01 * sin(q11 * 0.53 + 1.0) + 0.004 * sin(bt * 3.1416));
float2 wq = bc_rot(c - wp, -0.04 + 0.025 * sin(q11 * 0.37)) / float2(0.80, 0.20);
float4 w = lyc_chrome(wq, k, 1.5 + 1.5 * sin(q11 * 0.5 + q12 * 6.0));
float since = mx_since_kick();
float shx = wq.x + wq.y * 0.35 + 0.7 - since * 3.2;
float sheen = exp(-shx * shx * 30.0) * saturate(1.0 - since * 2.0);
o = o * (1.0 - w.w) + w.xyz * (1.0 + (1.0 - w.w) * (0.5 + 0.25 * q1)) + float3(1.0, 0.96, 0.92) * w.w * sheen * 0.55;
s = o;
""")),
}

LOOKS = {
    # the picture, a little of its small blur, a mint-cyan bloom from the wide blur over the bright parts (screen-blended,
    # never past white) and a pearly hue drift on the highlights; times drm_calm() so the reaction layer's capped pop
    # lands at 8%
    "y2kglow": dict(label="Y2K glow", about="a mint-cyan bloom round the bright parts and a pearly sheen on the highlights, the kick's pop calmed",
                    origin="new (Y2K chrome, 2 Dec)", needs=["drm_light"], code="""    float3 ys = lerp(tex2D(sampler_main, u).xyz, GetBlur1(u), 0.15);
    float3 yb = GetBlur2(u);
    float ylb = dot(yb, float3(0.3, 0.55, 0.15));
    float3 yh = saturate(max(yb - float3(0.55, 0.55, 0.55), float3(0.0, 0.0, 0.0)) * 0.9 + float3(0.10, 0.55, 0.45) * max(ylb - 0.45, 0.0) * (0.8 + 0.6 * drm_swell()));
    float yl = dot(ys, float3(0.3, 0.55, 0.15));
    float3 ypr = float3(0.5, 0.5, 0.5) + 0.5 * cos(6.2832 * (yl * 0.8 + uv.x * 0.3 - uv.y * 0.2 + q11 * 0.03 + float3(0.0, 0.33, 0.67)));
    ys = lerp(ys, ys * (0.80 + 0.40 * ypr), smoothstep(0.55, 0.95, yl) * 0.35);
    col = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - saturate(ys)) * (float3(1.0, 1.0, 1.0) - yh);
    col *= drm_calm();
"""),
}

POSTS = {
    # seven bubbles drifting up and across (about 20-40 s to cross), each a thin-film rim in shifting rainbow colours,
    # a faint body, a window highlight and a small second one; bubble n pops (a ring flying out, gone) on every fourth hat
    # when its turn comes, and grows back in a new place; the drop swells them all for a few seconds
    "bubbles": dict(label="bubbles", about="iridescent soap bubbles drifting up over anything, popping on the hats, swelling on the drop",
                    origin="new (Y2K chrome, 2 Dec)", needs=["drm_light", "hash"], code="""    float2 xb_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xb_sw = drm_swell();
    float xb_turn = floor(q28 / 4.0 + 0.001);
    float xb_on = step(q28 - 4.0 * xb_turn, 0.5);
    float xb_sel = xb_turn - 7.0 * floor(xb_turn / 7.0 + 0.001);
    float3 xb_add = float3(0.0, 0.0, 0.0);
    float xb_dim = 0.0;
    for (int xb_i = 0; xb_i < 7; xb_i++)
    {
        float xb_n = float(xb_i);
        float xb_gen = floor((xb_turn + 7.0 - xb_n) / 7.0 + 0.001);
        float xb_h = bc_hash(float2(xb_n, xb_gen + 0.5));
        float xb_h2 = bc_hash(float2(xb_n + 11.0, xb_gen));
        float xb_t = frac(q11 * (0.025 + 0.02 * xb_h2) + xb_h);
        float xb_pop = step(abs(xb_sel - xb_n), 0.5) * xb_on * saturate(q21);
        float xb_r = (0.028 + 0.045 * xb_h2) * (1.0 + 0.35 * xb_sw) * (1.0 - xb_pop);
        float2 xb_p = float2((xb_h - 0.5) * 0.85 + 0.05 * sin(q11 * (0.3 + 0.2 * xb_h) + xb_n), 0.36 - xb_t * 0.72);
        float2 xb_v = xb_c - xb_p;
        float xb_reach = max(xb_r * 1.05, xb_pop * 0.15);
        if (dot(xb_v, xb_v) < xb_reach * xb_reach)
        {
            float xb_d = length(xb_v) / max(xb_r, 0.001);
            float xb_fade = smoothstep(0.0, 0.12, xb_t) * smoothstep(1.0, 0.85, xb_t);
            float xb_rim = smoothstep(0.78, 0.97, xb_d) * smoothstep(1.03, 0.97, xb_d);
            float xb_hue = atan2(xb_v.y, xb_v.x) * 0.159 + xb_d * 0.6 + q11 * 0.07 + xb_h * 3.0;
            float3 xb_film = float3(0.5, 0.5, 0.5) + 0.5 * cos(6.2832 * (xb_hue + float3(0.0, 0.33, 0.67)));
            float2 xb_hl = xb_v / max(xb_r, 0.001) - float2(-0.38, -0.42);
            float xb_spec = smoothstep(0.24, 0.10, length(xb_hl * float2(1.0, 1.6))) + 0.5 * smoothstep(0.10, 0.03, length(xb_v / max(xb_r, 0.001) - float2(0.45, 0.50)));
            float xb_body = step(xb_d, 1.0) * 0.05;
            xb_add += (xb_film * (xb_rim * 0.55 + xb_body) + float3(1.0, 1.0, 1.0) * xb_spec * 0.6 * step(xb_d, 1.0)) * xb_fade;
            xb_dim = max(xb_dim, xb_rim * 0.25 * xb_fade);
            float xb_rr = length(xb_v) / (0.03 + 0.06 * xb_h2 + 0.05 * (1.0 - q21));
            xb_add += float3(0.85, 1.0, 0.95) * smoothstep(0.86, 0.98, xb_rr) * smoothstep(1.06, 0.98, xb_rr) * xb_pop * 0.7 * step(0.05, q21) * xb_fade;
        }
    }
    col = col * (1.0 - xb_dim);
    col = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - saturate(col)) * (float3(1.0, 1.0, 1.0) - saturate(xb_add));
"""),
}

# Each stop no brighter than its place on the scale (check_palette), the darkest near black.
PALETTES = {
    "lychee": dict(label="lychee", about="Y2K: anchor green, dusty brick, lilac stucco, mint neon and pearl", origin="new (Y2K chrome, 2 Dec)",
                   stops=[(0.0, 0.004, 0.003), (0.34, 0.14, 0.13), (0.47, 0.29, 0.52), (0.69, 0.49, 0.69), (0.44, 0.94, 0.80), (1.0, 0.96, 0.93)]),
    "lycheenight": dict(label="lychee night", about="the lychee colours low: the middle (the stucco) falls to near-black green and plum, brick in the shadows, mint and pearl only at the top",
                        origin="new (Y2K chrome, 2 Dec)",
                        stops=[(0.0, 0.002, 0.001), (0.047, 0.10, 0.082), (0.22, 0.07, 0.07), (0.035, 0.11, 0.09), (0.26, 0.10, 0.31), (0.24, 0.90, 0.76), (0.86, 1.0, 0.95)]),
}

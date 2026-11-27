"""Bog Couture Vol. 7 'The Thirty' (presets 55+): thirty concepts picked from the ninety in CONCEPTS.txt.

Every preset here has several modes. modes(n) adds per-frame code that picks a new mode at random every
`every` capped flashes, and on every drop, and eases a mix value from 0 to 1 over 0.9 s:
    q14 = mode now   q15 = mode before   q16 = eased mix (0 = still the old mode, 1 = fully the new one)
MODEW(n) declares m0..m(n-1) in the shader: each mode's weight, so layouts can be blended and morph.
q13, q17, q18, q31 and q32 are free for a preset's own counters (none of these use the fx or amp layers).

Artwork: bc_heads (portraits traced from public-domain images: 0 Joyce, 1 Wilde, 2 Yeats, 3 Swift, 4 O'Connell,
5 Markievicz, 6 Stoker, 7 Hamilton) and bc_trace (0-1 mink, 2 brown teapot, 3 white teapot and sugar bowl,
4 puffin, 5 mirror ball, 6 harpist, 7 mink). In both, 0 is background and 0.25..1 is the subject's own tones.
Lettering: bc_words5 (90s telly), 6 (Celtic mist), 7 (viewers' letters), 8 (quotes and banknote)."""
from build_presets import H_ROT, H_HASH, H_HSV, H_KNOT, H_WORDS, COMP_POST, atlas_fn, write_preset
from build_presets3 import sdf_fn
from build_presets5 import H_SIGNS, H_TTX
from photo_beasts import H_BEAST
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE

H_HEADS = atlas_fn("heads", 4, 2)
H_TRACE = atlas_fn("trace", 4, 2)
H_W5 = atlas_fn("words5", 2, 8)
H_W6 = atlas_fn("words6", 2, 8)
H_W7 = atlas_fn("words7", 2, 8)
H_W8 = atlas_fn("words8", 2, 8)
H_W9 = atlas_fn("words9", 2, 8)   # 0 EIRE, 1 200, 2 CALLAN POST, 3 PAR AVION, 4 POSTBAG, 5 RETURN TO SENDER, 6 GUNGE!, 7 SOD & CLOD,
#                                   8 KILKENNY ONE, 9 Rave Mashup, 10 do not tape over, 11 SIDE A, 12 REC, 13 Greetings from, 14 KILKENNY, 15 TRACKING
H_TTXS = "sampler sampler_pc_bc_ttx;\n"   # the teletext atlas on its own, for presets that fetch from it directly
# Vol. 8 (build_presets7a/b/c.py). Lettering: 10 screens and telly, 11 home and toys, 12 parish and place, 13 overflow;
# make_words.swift lists every line in order. bc_glyphs: one character per cell (0-9 digits, 10-35 A-Z, then
# ! ? . : / - % & + = EUR GBP ' , * # @ ( ) < > heart star note and four arrows; make_glyphs.swift).
# bc_trace2, cut from CC0 photographs: 0 sheep side-on (facing right), 1 sheep's head, 2 striped lighthouse, 3 donkey, 4 ice-cream cone
# in a hand, 5 gull walking, 6 jellyfish, 7 caravan, 8 barn owl flying, 9 barn owl's face, 10 barn owl perched, 11 jellyfish 2.
H_W10 = atlas_fn("words10", 2, 8)
H_W11 = atlas_fn("words11", 2, 8)
H_W12 = atlas_fn("words12", 2, 8)
H_W13 = atlas_fn("words13", 2, 8)
H_W14 = atlas_fn("words14", 2, 8)   # 0-3 mixtape labels, 4 TAKE THE GAMBLE, 5 I must not drink tea in class, 6 KEEP 'ER LIT, 7 ERRORTEXT
H_GLYPH = atlas_fn("glyphs", 8, 8)
H_TRACE2 = atlas_fn("trace2", 4, 3)

PRESETS = []


def preset(name, finish="light", nmodes=3, every=12, init=(), frame=()):
    def deco(fn):
        PRESETS.append((name, fn, finish, nmodes, every, list(init), list(frame)))
        return fn
    return deco


def modes(n, every):
    import os
    if os.environ.get("BOG_MODE"):      # BOG_MODE=k pins every preset to mode k, for looking at one mode at a time
        return [], ["q14=%s; q15=%s; q16=1;" % (os.environ["BOG_MODE"], os.environ["BOG_MODE"])]
    init = ["md=int(rand(%d)); mdp=md; mdt=time; mdc=0;" % n]
    frame = ["msw=min(1,isstrobe*above(scount-mdc,%g)+isdrop); mdp=if(msw,md,mdp);" % (every - 0.5),
             "md=if(msw,md+1+int(rand(%d)),md); md=md-%d*floor(md/%d); mdc=if(msw,scount,mdc); mdt=if(msw,time,mdt);" % (max(n - 1, 1), n, n),
             "mdx=min(1,(time-mdt)/0.9); q14=md; q15=mdp; q16=mdx*mdx*(3-2*mdx);"]
    return init, frame


def MODEW(n):
    return "".join("    float m%d = lerp(step(abs(q15 - %d.0), 0.5), step(abs(q14 - %d.0), 0.5), q16);\n" % (k, k, k) for k in range(n))


def comp_k(glow=0.5, vig=0.5, punch=0.04):
    return """shader_body
{
    uv = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);
""" % punch + COMP_POST.replace("GLOW", "%.2f" % glow) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(c, c);
    ret = col;
}
""" % vig


C0 = "    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;\n"


def comp_tape(glow=0.4, vig=0.5, punch=0.04, grain=0.05):
    """comp_k on a worn tape, after the Denon test: the shared tape tear on the drop (tape_drop.py), tracking
    noise on the snare, grain, and the night grade that crushes the blacks."""
    return H_TAPE + """shader_body
{
    uv = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);
""" % punch + TAPE_UV + "    uv = tuv;\n" + COMP_POST.replace("GLOW", "%.2f" % glow) + TAPE_POST + NIGHT_GRADE + """    float gn = bc_thash(uv * 917.0 + float2(frac(q11 * 7.31) * 53.0, frac(q11 * 3.17) * 71.0)) - 0.5;
    col = col * (1.0 + gn * 0.35) + gn * %.3f;
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(c, c);
    col = max(col, 0.0);
    ret = col;
}
""" % (grain, vig)


# ================================================================= 55 The Joyce Tenner
# Banknote engraving. Modes: the note itself (guilloche ground, a portrait in the oval cut in engraver's lines,
# CENTRAL BANK OF THE BROWN MOUNTAIN, TWO HUNDRED BPM); close on the turning rosette; a wall of notes, every one a different
# head and ink; and the note held to the light, the portrait as a glowing watermark.
# kick: the rosettes lurch round. every fourth flash: a new head. snare: the foil thread glints. drop: negative inks.
@preset("55 The Joyce Tenner", nmodes=4, every=10)
def p55():
    warp = H_HEADS + H_W8 + H_HASH + H_HSV + """shader_body
{
""" + C0 + MODEW(4) + """    float sc = m0 * 1.0 + m1 * 0.42 + m2 * 3.0 + m3 * 1.0;
    float2 g = c * sc / float2(0.96, 0.53) + float2(0.5, 0.5) + m2 * float2(q11 * 0.03, 0.0);
    float2 id = floor(g);
    float2 p = (frac(g) - float2(0.5, 0.5)) * float2(0.96, 0.53);
    float hi = floor(q10 * 0.25) + floor(bc_hash(id) * 8.0) * m2;
    hi = hi - 8.0 * floor(hi / 8.0);
    float hue = frac(0.30 + hi * 0.11 + q24 * 0.17);
    float3 ink = bc_hsv(hue, 0.75, 0.32);
    float3 paper = lerp(float3(0.93, 0.92, 0.82), bc_hsv(hue + 0.08, 0.35, 0.95), 0.5);
    float2 rp = p - float2(0.30, 0.0);
    float rr = length(rp);
    float ra = atan2(rp.y, rp.x);
    float ros = smoothstep(0.55, 0.95, sin(rr * 260.0 + 7.0 * sin(ra * 9.0 + q4 * 0.6) + 3.0 * sin(ra * 4.0 - q4 * 0.4)));
    float fine = smoothstep(0.6, 0.95, sin((p.x + 0.012 * sin(p.y * 70.0 + q11)) * 330.0)) * 0.5;
    float3 col = lerp(paper, ink, max(ros * smoothstep(0.125, 0.105, rr), fine * 0.6));
    float2 hp = (p - float2(-0.20, 0.005)) / 0.36;
    float oval = smoothstep(1.0, 0.96, length(hp / float2(0.47, 0.60)));
    float v = bc_heads(hp, hi);
    float tone = saturate((v - 0.25) / 0.75);
    float eng = step(frac((hp.y + 0.010 * sin(hp.x * 46.0)) * 62.0), 0.12 + 0.82 * tone);
    float3 face = lerp(ink, paper, lerp(0.92, eng, step(0.12, v)));
    col = lerp(col, face, oval);
    col = lerp(col, ink, smoothstep(0.012, 0.004, abs(length(hp / float2(0.47, 0.60)) - 1.0) * 0.5));
    float thread = step(abs(p.x - 0.03), 0.006) * step(0.5, frac(p.y * 22.0 - q11 * 0.5));
    col = lerp(col, lerp(float3(0.55, 0.55, 0.6), float3(1.0, 1.0, 1.0), q19), thread);
    float t1 = bc_words8((p - float2(0.14, -0.185)) / float2(0.52, 0.13), 13.0);
    float t2 = bc_words8((p - float2(0.14, 0.185)) / float2(0.52, 0.13), 14.0);
    col = lerp(col, ink, saturate(t1 + t2));
    float2 e = abs(p) - float2(0.455, 0.243);
    col = lerp(col, ink, step(abs(max(e.x, e.y)), 0.004) + step(abs(max(e.x, e.y) + 0.012), 0.0015));
    float3 lit = float3(0.05, 0.05, 0.04) + paper * (0.22 + 0.9 * tone * step(0.12, v) * oval) + paper * ros * smoothstep(0.125, 0.105, rr) * 0.35;
    col = lerp(col, lit + paper * saturate(t1 + t2) * 0.5, m3);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, step(q30, 1.5));
    col *= step(max(e.x, e.y), 0.022) + (1.0 - step(max(e.x, e.y), 0.022)) * 0.12;
    ret = col;
}
"""
    return warp, comp_k(0.3, 0.4, 0.03)


# ================================================================= 56 Wilde Pop
# Pop-art screenprints of Wilde: three flat inks and a field of dots, a different colourway in every panel.
# Modes: four panels; one huge Wilde; a wall of twelve; three tall strips sliding against each other.
# kick: alternate panels thump. snare: one panel swaps its inks. a quip runs along the bottom, a new one every
# eight flashes. drop: for four flashes every panel is a different one of the greats.
@preset("56 Wilde Pop", nmodes=4, every=10)
def p56():
    warp = H_HEADS + H_W8 + H_HASH + H_HSV + """shader_body
{
""" + C0 + MODEW(4) + """    float2 n = m0 * float2(2.0, 2.0) + m1 * float2(1.0, 1.0) + m2 * float2(4.0, 3.0) + m3 * float2(3.0, 1.0);
    float2 g = float2(c.x + 0.5, c.y / 0.5625 + 0.5) * n;
    g.y += m3 * q11 * 0.12 * (frac(floor(g.x) * 0.5) * 4.0 - 1.0);
    float2 id = floor(g);
    float2 f = frac(g) - float2(0.5, 0.5);
    float par = step(0.5, frac((id.x + id.y) * 0.5));
    float pal = bc_hash(id + float2(floor(q10 / 4.0), 0.0)) + step(0.8, bc_hash(id + float2(q20, 4.0))) * q27;
    float3 k0 = bc_hsv(pal, 0.9, 1.0);
    float3 k1 = bc_hsv(pal + 0.33, 0.95, 0.85);
    float3 k2 = bc_hsv(pal + 0.62, 0.9, 0.28);
    float asp = (n.y / n.x) * 1.7778;
    float2 hp = float2(f.x * max(asp, 1.0), f.y * max(1.0 / asp, 1.0)) / (0.98 + 0.05 * q1 * lerp(par, 1.0 - par, step(0.5, frac(q2 * 0.5))));
    float who = lerp(1.0, floor(bc_hash(id + float2(q24, 9.0)) * 7.99), step(q30, 3.5));
    float v = bc_heads(hp + float2(0.0, 0.03), who);
    float tone = saturate((v - 0.25) / 0.75);
    float2 dq = float2(c.x + c.y, c.x - c.y) * 60.0;
    float dots = step(length(frac(dq) - float2(0.5, 0.5)), 0.20 + 0.25 * tone);
    float3 fig = lerp(k2, lerp(lerp(k2, k1, dots), float3(1.0, 0.97, 0.9), step(0.62, tone)), step(0.30, tone));
    float3 col = lerp(k0, fig, step(0.12, v));
    col = lerp(col, float3(0.03, 0.02, 0.05), step(0.485, max(abs(f.x), abs(f.y))));
    float qi = floor(q10 / 8.0);
    float bar = step(0.200, c.y);
    float q = bc_words8((c - float2(0.0, 0.241)) / float2(0.98, 0.078), qi - 3.0 * floor(qi / 3.0));
    col = lerp(col, float3(0.03, 0.02, 0.05), bar);
    col = lerp(col, float3(1.0, 1.0, 1.0), q);
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.35, 0.03)


# ================================================================= 57 Yeats' Gyres
# From A Vision: two cones driven through each other, each one's point in the other's base, and the 28 phases of
# the moon round them. Modes: the diagram side-on; looking straight down the gyre; Yeats himself with the
# coils across him; the wheel of moons filling the screen with "Tread softly because you tread on my rave".
# kick: the coils swell. each flash: the bright phase moves on one. hats: the moons glint. drop: the cones swap ends.
@preset("57 Yeats' Gyres", nmodes=4, every=12, init=["gy=0;"], frame=["gy=gy+(0.25+0.6*energy+1.2*flash)*dt; q31=gy;"])
def p57():
    warp = H_HEADS + H_W8 + H_HASH + H_HSV + H_ROT + """float bc_moon(float2 p, float ph)
{
    float d = length(p);
    float lim = cos(ph * 6.2832) * sqrt(max(1.0 - p.y * p.y, 0.0));
    float lit = lerp(step(lim, p.x), step(p.x, -lim), step(0.5, ph));
    return step(d, 1.0) * (0.12 + 0.88 * lit);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.62 + q24 * 0.23);
    float3 deep = bc_hsv(hb, 0.8, 0.10);
    float3 gold = bc_hsv(hb + 0.52, 0.55, 1.0);
    float3 col = deep * (1.0 + 0.6 * smoothstep(0.6, 0.0, length(c)));
    float flip = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float x = c.x * flip / 0.36;
    float wa = (x * 0.5 + 0.5) * 0.19 * (1.0 + 0.10 * q1);
    float wb = (0.5 - x * 0.5) * 0.19 * (1.0 + 0.10 * q1);
    float inx = step(abs(x), 1.0);
    float coilA = smoothstep(0.010, 0.0, abs(c.y - wa * sin(x * 34.0 - q31 * 4.0))) + smoothstep(0.004, 0.0, abs(abs(c.y) - wa));
    float coilB = smoothstep(0.010, 0.0, abs(c.y - wb * sin(x * 34.0 + q31 * 4.0 + 1.6))) + smoothstep(0.004, 0.0, abs(abs(c.y) - wb));
    float3 side = (gold * coilA + bc_hsv(hb + 0.30, 0.6, 1.0) * coilB) * inx;
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549;
    float down = smoothstep(0.35, 0.0, abs(frac(log(r + 0.001) * 2.2 + a * flip - q31 * 0.6) - 0.5)) * smoothstep(0.02, 0.10, r);
    float down2 = smoothstep(0.30, 0.0, abs(frac(log(r + 0.001) * 2.2 - a * flip + q31 * 0.45) - 0.5)) * smoothstep(0.02, 0.10, r);
    float3 top = gold * down * 0.9 + bc_hsv(hb + 0.30, 0.6, 1.0) * down2 * 0.6;
    float v = bc_heads(c / 0.58 + float2(0.0, 0.02), 2.0);
    float tone = saturate((v - 0.25) / 0.75);
    float3 man = lerp(deep * 2.0, gold, tone * tone) * step(0.12, v) + top * 0.55 * (1.0 - 0.6 * step(0.12, v));
    col += side * m0 + top * m1 + man * m2;
    float big = m3;
    float rw = lerp(0.235, 0.20, big);
    float ms = lerp(0.021, 0.030, big);
    float k = floor(a * 28.0 + 14.5);
    float ka = (k - 14.0) / 28.0 * 6.2832;
    float2 mp = (c - float2(cos(ka), sin(ka)) * rw) / ms;
    float ph = frac((k + q10) / 28.0);
    float moon = bc_moon(mp, ph) * (1.0 - m1 * 0.7);
    float cur = step(abs(frac(k / 28.0 - q10 / 28.0 + 0.5) - 0.5), 0.02);
    col = lerp(col, lerp(float3(0.75, 0.78, 0.9), float3(1.0, 1.0, 1.0), cur + q21 * step(0.7, bc_hash(float2(k, q28)))) * moon, step(length(mp), 1.0));
    float qt = bc_words8(c / float2(0.34, 0.085), 3.0 + step(0.5, frac(q10 / 32.0)));
    col = lerp(col, gold, qt * big);
    ret = col;
}
"""
    return warp, comp_k(0.6, 0.5, 0.04)


# ================================================================= 58 Children of the Night
# Stoker. Modes: the castle on its crag under a huge moon with bats crossing; close on the moon, with Stoker's
# face in it; a vortex of bats coming straight at you; and the line itself in blackletter over a wallpaper of bats.
# kick: every wing beats down. hats: stars. snare: the windows of the castle light. drop: the sky goes blood red
# until the second flash after it and the bats double.
@preset("58 Children of the Night", nmodes=4, every=12, init=["bt=0;"], frame=["bt=bt+(0.20+0.5*energy+0.9*flash+0.5*rush)*dt; q31=bt;"])
def p58():
    warp = H_HEADS + H_W8 + H_HASH + H_HSV + """float bc_bat(float2 p, float flap)
{
    float w = abs(p.x);
    float up = -0.22 * flap * sin(w * 3.14159) - 0.04;
    float lo = up + 0.10 + 0.07 * abs(sin(w * 15.7)) * (1.0 - w * 1.2);
    float wing = step(up, p.y) * step(p.y, lo) * step(w, 0.5);
    float head = step(length(p - float2(0.0, -0.06)), 0.055) + step(length(float2(w - 0.035, p.y + 0.115)), 0.022);
    return saturate(wing + head);
}
shader_body
{
""" + C0 + MODEW(4) + """    float red = step(q30, 1.5);
    float flap = cos(q2 * 3.14159) * (1.0 - q1) + sin(q11 * 11.0) * 0.35;
    float3 sky = lerp(lerp(float3(0.10, 0.05, 0.22), float3(0.45, 0.02, 0.04), red), float3(0.02, 0.01, 0.07), saturate(0.25 - c.y * 2.2));
    float3 col = sky + float3(1.0, 1.0, 1.0) * step(0.9984, bc_hash(floor(c * 250.0))) * (0.4 + 0.9 * q21) * step(c.y, 0.1);
    float ms = m0 * 0.13 + m1 * 0.27 + m2 * 0.08 + m3 * 0.05;
    float2 mc = m0 * float2(0.20, -0.10) + m1 * float2(0.0, 0.0) + m2 * float2(0.0, 0.0) + m3 * float2(0.0, -0.17);
    float2 mp = (c - mc) / ms;
    float md = length(mp);
    float v = bc_heads(mp * 0.55 + float2(0.0, 0.04), 6.0);
    float crater = tex2D(sampler_noise_hq, mp * 0.35 + float2(0.3, 0.7)).x;
    float3 moon = lerp(float3(1.0, 0.96, 0.82), float3(0.72, 0.70, 0.62), saturate(crater * 1.6 - 0.5));
    moon = lerp(moon, moon * (0.45 + 0.75 * saturate((v - 0.25) / 0.75)), step(0.12, v) * m1);
    col = lerp(col, moon * (1.0 - 0.25 * md * md), smoothstep(1.0, 0.98, md));
    col += float3(1.0, 0.9, 0.7) * 0.25 * smoothstep(2.2, 1.0, md) * step(1.0, md);
    float cx = c.x + 0.10;
    float crag = 0.20 - 0.10 * smoothstep(0.45, 0.0, abs(cx)) + 0.02 * sin(cx * 40.0) * sin(cx * 13.0);
    float keep = step(abs(cx), 0.060) * step(0.02, c.y) + step(abs(abs(cx) - 0.095), 0.022) * step(-0.03, c.y) + step(abs(cx), 0.11) * step(0.075, c.y);
    float sil = saturate(step(crag, c.y) + keep) * m0;
    col = lerp(col, float3(0.01, 0.005, 0.02), sil);
    float win = step(abs(frac(cx * 28.0) - 0.5), 0.12) * step(abs(frac(c.y * 22.0) - 0.5), 0.2) * step(abs(cx), 0.10) * step(0.03, c.y) * step(c.y, 0.15);
    col = lerp(col, float3(1.0, 0.75, 0.25), win * m0 * step(0.6, bc_hash(floor(float2(cx * 28.0, c.y * 22.0)) + float2(q20, 0.0))) * (0.25 + 0.75 * q19));
    float bats = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float den = (3.0 + fi * 2.0) * (1.0 + red);
        float2 g = float2(c.x * den + q31 * (1.5 + fi) + fi * 0.37, (c.y + 0.06 * sin(c.x * 3.0 + q31 + fi)) * den * 1.3 + fi * 0.5);
        float2 id = floor(g);
        float h = bc_hash(id + float2(fi * 7.0, 1.0));
        float2 bp = (frac(g) - float2(0.5 + 0.2 * (h - 0.5), 0.5 + 0.3 * (bc_hash(id + float2(3.0, fi)) - 0.5))) * 1.6;
        bats = max(bats, bc_bat(bp, flap * (0.6 + 0.8 * h)) * step(0.45, h));
        fi += 1.0;
    }
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float z = frac(-log(r + 0.001) * 0.9 + q31 * 0.5);
    float2 vp = float2((frac(a * 7.0 + floor(-log(r + 0.001) * 0.9 + q31 * 0.5) * 0.31) - 0.5) * 1.4, (z - 0.5) * 1.4);
    float vort = bc_bat(vp, flap) * smoothstep(0.03, 0.12, r);
    float2 wg = c * 9.0 + float2(0.5 * floor(c.y * 9.0 * 1.6), 0.0);
    float wall = bc_bat((frac(float2(wg.x, c.y * 9.0 * 1.6)) - float2(0.5, 0.5)) * 1.5, flap) * 0.55;
    float bm = saturate(bats * (m0 + m1) + vort * m2 + wall * m3);
    col = lerp(col, float3(0.01, 0.005, 0.02), bm);
    float qt = bc_words8((c - float2(0.0, 0.02)) / float2(0.94, 0.235), 7.0 + step(0.5, frac(q10 / 16.0)));
    col = lerp(col, lerp(float3(1.0, 0.92, 0.75), float3(1.0, 0.25, 0.2), red), qt * m3);
    ret = col;
}
"""
    return warp, comp_k(0.6, 0.5, 0.04)


# ================================================================= 59 Hamilton's Bridge
# 16 October 1843: Hamilton scratches i2 = j2 = k2 = ijk = -1 into Broom Bridge. Quaternions turn things in space,
# so the hero is a wire globe that turns about one axis, then another, then the third. Modes: the bridge over the
# canal at night with the formula glowing in the stone; the globe; Hamilton in chalk on a slate with the formula;
# four globes nested inside each other, each turning its own way; (added 26 Nov 2026, "expand that shit") the
# tesseract, a four-dimensional cube turned by two quaternions at once, its edges in the colours of i, j, k and the
# fourth axis; and a quaternion Julia set, a slice through it drifting in four dimensions so its shape keeps melting.
# kick: the globe changes axis. snare: its lines flash. hats: stars. drop: the globe bursts outward and re-forms,
# the tesseract turns inside out.
@preset("59 Hamilton's Bridge", nmodes=6, every=12, init=["ra=0; rb=0; rc=0;"],
        frame=["ax=bcount-3*floor(bcount/3); sp=(0.5+1.0*energy+3.0*flash)*dt;",
               "ra=ra+sp*equal(ax,0); rb=rb+sp*equal(ax,1); rc=rc+sp*equal(ax,2); q31=ra; q32=rb; q13=rc;"])
def p59():
    warp = H_HEADS + H_W8 + H_HASH + H_HSV + H_ROT + """float bc_globe(float2 p, float rot, float lines)
{
    float d2 = dot(p, p);
    float zz = sqrt(max(1.0 - d2, 0.0));
    float3 n = float3(p.x, p.y, zz);
    n.xy = bc_rot(n.xy, q13 + rot);
    n.yz = bc_rot(n.yz, q31 + rot * 0.7);
    n.xz = bc_rot(n.xz, q32 - rot * 0.4);
    float lat = abs(frac(asin(clamp(n.y, -1.0, 1.0)) * lines * 0.3183) - 0.5);
    float lon = abs(frac(atan2(n.z, n.x) * lines * 0.1591549) - 0.5);
    float grid = smoothstep(0.10, 0.02, min(lat, lon * sqrt(max(1.0 - n.y * n.y, 0.0)) * 2.0 + 0.0));
    return (grid * (0.45 + 0.55 * zz) + smoothstep(0.06, 0.0, abs(d2 - 0.96))) * step(d2, 1.0);
}
float2 bc_t4(float4 v, float4 an)
{
    float2 xw = bc_rot(float2(v.x, v.w), an.x);
    v.x = xw.x;
    v.w = xw.y;
    float2 yw = bc_rot(float2(v.y, v.w), an.y);
    v.y = yw.x;
    v.w = yw.y;
    float2 zw = bc_rot(float2(v.z, v.w), an.z);
    v.z = zw.x;
    v.w = zw.y;
    float2 xz = bc_rot(float2(v.x, v.z), an.w);
    v.x = xz.x;
    v.z = xz.y;
    float3 p = v.xyz / (4.0 - v.w);
    return p.xy / (4.5 - p.z) * 6.0;
}
float bc_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    float h = saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001));
    return length(pa - ba * h);
}
shader_body
{
""" + C0 + MODEW(6) + """    float hb = frac(0.55 + q24 * 0.19);
    float3 neon = bc_hsv(hb, 0.75, 1.0);
    float3 warm = bc_hsv(hb + 0.52, 0.7, 1.0);
    float3 col = lerp(float3(0.02, 0.02, 0.07), float3(0.07, 0.05, 0.16), saturate(0.3 - c.y * 2.0));
    col += float3(1.0, 1.0, 1.0) * step(0.9985, bc_hash(floor(c * 240.0))) * (0.4 + 0.9 * q21);
    float form = bc_words8((c - float2(0.0, m0 * -0.015 + m1 * 0.215 + m2 * 0.19 + (m3 + m4 + m5) * 0.225)) / (float2(0.52, 0.13) * (1.0 + 0.3 * m2)), 9.0);
    float below = step(0.085, c.y);
    float2 bq = float2(c.x + below * 0.008 * sin(c.y * 120.0 + q11 * 3.0), 0.085 - abs(c.y - 0.085));
    float arch = step(length(float2(bq.x, (bq.y - 0.085) * 1.5)), 0.17);
    float deck = step(-0.15, bq.y) * (1.0 - arch);
    float stone = 0.55 + 0.45 * tex2D(sampler_noise_hq, bq * float2(2.0, 5.0)).x;
    float3 bridge = lerp(float3(0.30, 0.29, 0.35), float3(0.44, 0.43, 0.50), step(bq.y, -0.135)) * stone * (1.0 - 0.6 * below);
    bridge *= 0.75 + 0.25 * step(0.06, abs(frac(bq.y * 26.0) - 0.5)) * step(0.03, abs(frac(bq.x * 9.0 + 0.5 * floor(bq.y * 26.0)) - 0.5));
    float reveal = saturate((q2 - 5.0 * floor(q2 / 5.0)) * 0.25 + 0.45 - (c.x + 0.20) * 2.2);
    bridge += warm * bc_words8((bq - float2(0.0, -0.088)) / float2(0.40, 0.10), 9.0) * (0.30 + 1.0 * reveal) * (1.0 - 0.5 * below);
    col += neon * 0.10 * below * (0.5 + 0.5 * sin(c.y * 300.0 + q11 * 2.0)) * m0;
    col = lerp(col, bridge, deck * m0);
    float gs = 0.20 * (1.0 + 0.9 * q23);
    float3 globe = neon * bc_globe((c - float2(0.0, -0.035)) / gs, 0.0, 9.0) * (1.0 + 1.2 * q19);
    float3 nest = neon * bc_globe(c / 0.265, 0.0, 6.0) + warm * bc_globe(c / 0.19, 1.3, 6.0) + bc_hsv(hb + 0.3, 0.7, 1.0) * bc_globe(c / 0.125, 2.6, 5.0) + float3(1.0, 1.0, 1.0) * bc_globe(c / 0.07, 3.9, 4.0);
    col += globe * m1 + nest * m3 * (1.0 + 0.8 * q19);
    float v = bc_heads((c - float2(-0.20, -0.03)) / 0.50, 7.0);
    float chalk = step(frac((c.x + c.y) * 95.0 + 0.3 * tex2D(sampler_noise_lq, c * 3.0).x), 0.10 + 0.8 * saturate((v - 0.25) / 0.75)) * step(0.12, v);
    float3 slate = float3(0.07, 0.10, 0.10) * (0.8 + 0.4 * tex2D(sampler_noise_hq, c * 1.5).x);
    slate = lerp(slate, float3(0.92, 0.94, 0.88), chalk * 0.9);
    slate += neon * bc_globe((c - float2(0.25, -0.07)) / 0.11, 0.0, 6.0) * 0.9;
    col = lerp(col, slate, m2);
    float3 i3 = float3(0.15, 0.85, 1.0);
    float3 j3 = float3(1.0, 0.25, 0.70);
    float3 k3 = float3(1.0, 0.80, 0.20);
    float3 tess = float3(0.0, 0.0, 0.0);
    if (m4 > 0.001)
    {
        float4 an4 = float4(q31 * 0.55, q32 * 0.45, q13 * 0.50, q11 * 0.15 + q23 * 3.0);
        float2 tp = (c - float2(0.0, -0.03)) / (0.30 * (1.0 + 0.06 * q1));
        float fv = 0.0;
        for (int i = 0; i < 16; i++)
        {
            float b0 = step(0.5, frac(fv * 0.5));
            float b1 = step(0.5, frac(floor(fv * 0.5) * 0.5));
            float b2 = step(0.5, frac(floor(fv * 0.25) * 0.5));
            float b3 = step(0.5, frac(floor(fv * 0.125) * 0.5));
            float4 v4 = float4(b0, b1, b2, b3) * 2.0 - float4(1.0, 1.0, 1.0, 1.0);
            float2 P = bc_t4(v4, an4);
            float d0 = bc_seg(tp, P, bc_t4(v4 + float4(2.0, 0.0, 0.0, 0.0), an4)) + b0 * 9.0;
            float d1 = bc_seg(tp, P, bc_t4(v4 + float4(0.0, 2.0, 0.0, 0.0), an4)) + b1 * 9.0;
            float d2 = bc_seg(tp, P, bc_t4(v4 + float4(0.0, 0.0, 2.0, 0.0), an4)) + b2 * 9.0;
            float d3 = bc_seg(tp, P, bc_t4(v4 + float4(0.0, 0.0, 0.0, 2.0), an4)) + b3 * 9.0;
            tess += i3 * (smoothstep(0.014, 0.005, d0) + 0.22 * smoothstep(0.07, 0.0, d0));
            tess += j3 * (smoothstep(0.014, 0.005, d1) + 0.22 * smoothstep(0.07, 0.0, d1));
            tess += k3 * (smoothstep(0.014, 0.005, d2) + 0.22 * smoothstep(0.07, 0.0, d2));
            tess += float3(0.9, 0.9, 1.0) * (smoothstep(0.014, 0.005, d3) + 0.22 * smoothstep(0.07, 0.0, d3));
            tess += float3(1.0, 1.0, 1.0) * smoothstep(0.035, 0.012, length(tp - P)) * (0.5 + 1.0 * q19);
            fv += 1.0;
        }
    }
    col += tess * m4 * (1.0 + 0.6 * q19);
    float3 jul = float3(0.0, 0.0, 0.0);
    if (m5 > 0.001)
    {
        float2 jc = bc_rot(c, q11 * 0.05) * 3.2;
        float4 z = float4(jc.x, jc.y, 0.22 * sin(q11 * 0.11), 0.16 * cos(q11 * 0.07));
        float4 qc = float4(-0.74 + 0.07 * sin(q31 * 0.4), 0.13 + 0.07 * cos(q32 * 0.5), 0.10 * sin(q13 * 0.6), 0.05 * q3 + 0.03 * q1);
        float it = 0.0;
        float esc = 0.0;
        float trap = 9.0;
        for (int j = 0; j < 40; j++)
        {
            float3 vz = z.yzw;
            z = float4(z.x * z.x - dot(vz, vz), 2.0 * z.x * vz) + qc;
            esc = max(esc, step(4.0, dot(z, z)));
            it += 1.0 - esc;
            trap = lerp(min(trap, dot(z.xy, z.xy)), trap, esc);
            z = lerp(z, float4(2.0, 0.0, 0.0, 0.0), esc);
        }
        float tj = it / 40.0;
        jul = bc_hsv(tj * 2.2 + hb + q11 * 0.03, 0.80, pow(tj, 0.45)) * esc * (1.0 + 0.6 * q19 * smoothstep(0.1, 0.0, abs(frac(tj * 6.0 - q11 * 0.5) - 0.5)));
        jul += bc_hsv(hb + 0.5 + sqrt(trap) * 1.2 - q11 * 0.04, 0.75, 0.18 + 0.55 * smoothstep(0.6, 0.0, sqrt(trap))) * (1.0 - esc);
    }
    col = lerp(col, jul + col * 0.3, m5);
    col = lerp(col, lerp(warm, float3(0.95, 0.96, 0.9), m2), form * (m1 + m2 + m3 + m4 + m5));
    ret = col;
}
"""
    return warp, comp_k(0.6, 0.5, 0.04)


# ================================================================= 60 Rave Away
# The Enya shelf: a moonlit lake, mist in layers (no lettering since the 26 Nov evening review). Modes: the lake,
# moon and its path on the water; a choir of moons, one row of soft lights per band of the music; under the surface,
# shafts of moonlight and caustics swaying; and the northern lights over the water. Quiet passages thicken the mist.
# kick: the halo breathes. snare: a shooting star. hats: glitter on the water. drop: the mist parts and it is dawn.
@preset("60 Rave Away", nmodes=4, every=14, init=["dr=0;"], frame=["dr=dr+(0.04+0.06*energy)*dt; q31=dr;"])
def p60():
    warp = H_HASH + H_HSV + """shader_body
{
""" + C0 + MODEW(4) + """    float dawn = q23;
    float hor = 0.03;
    float up = step(c.y, hor);
    float yy = hor - abs(c.y - hor);
    float2 w = float2(c.x + (1.0 - up) * 0.012 * sin(c.y * 90.0 + q11 * 2.0), yy);
    float3 sky = lerp(lerp(float3(0.42, 0.20, 0.55), float3(1.0, 0.62, 0.35), dawn), lerp(float3(0.04, 0.03, 0.16), float3(0.25, 0.20, 0.45), dawn), saturate((hor - w.y) * 3.2));
    float star = step(0.9985, bc_hash(floor(w * 260.0))) * (0.4 + 0.9 * q21) * saturate((hor - w.y) * 6.0);
    float2 mp = w - float2(0.12 + 0.05 * sin(q31), -0.13);
    float md = length(mp);
    float moon = smoothstep(0.052, 0.048, md);
    float halo = smoothstep(0.30 + 0.05 * q1, 0.0, md);
    float3 col = sky + float3(1.0, 1.0, 1.0) * star + float3(0.75, 0.80, 1.0) * halo * 0.35;
    col = lerp(col, float3(1.0, 0.97, 0.88), moon);
    float hills = step(hor - 0.035 - 0.03 * tex2D(sampler_noise_hq, float2(w.x * 0.35 + 0.2, 0.3)).x - 0.02 * sin(w.x * 5.0 + 1.0), w.y);
    col = lerp(col, float3(0.03, 0.03, 0.09), hills);
    float sx = frac(q20 * 0.37) - 0.5 + (1.0 - q19) * 0.25;
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.004, 0.0, abs(w.y + 0.18 - (w.x - sx) * 0.35)) * step(abs(w.x - sx - 0.03), 0.03) * q19;
    float curt = tex2D(sampler_noise_hq, float2(w.x * 0.45 + q31 * 0.4, 0.5)).x;
    float aur = smoothstep(0.35, 0.75, curt) * smoothstep(0.02, -0.20, w.y - hor + 0.02) * (0.5 + 0.5 * sin(w.x * 60.0 + curt * 20.0 + q11 * 2.0));
    col += bc_hsv(0.38 + 0.25 * curt + q24 * 0.2, 0.75, 1.0) * aur * m3 * (0.6 + 0.6 * q22);
    float fi = 0.0;
    float orbs = 0.0;
    float3 oc = float3(0.0, 0.0, 0.0);
    for (int i = 0; i < 3; i++)
    {
        float lvl = lerp(lerp(q3, q26, step(0.5, fi)), q6, step(1.5, fi));
        float2 op = float2((frac(w.x * (3.0 + fi) + q31 * (fi - 1.0)) - 0.5) / (3.0 + fi), w.y + 0.06 + fi * 0.055);
        oc += bc_hsv(0.60 + fi * 0.10 + q24 * 0.2, 0.45, 1.0) * smoothstep(0.03 + 0.012 * saturate(lvl - 0.5), 0.0, length(op));
        fi += 1.0;
    }
    col += oc * m1 * 0.9;
    col = lerp(col, col * float3(0.55, 0.62, 0.85) + float3(0.9, 0.9, 1.0) * step(0.93 - 0.05 * q21, bc_hash(floor(float2(c.x * 300.0, c.y * 120.0)) + float2(floor(q11 * 8.0), 0.0))) * smoothstep(0.10, 0.0, abs(c.x - mp.x - 0.12 - 0.05 * sin(q31) + mp.x)) * 0.8, 1.0 - up);
    float ca = tex2D(sampler_noise_hq, c * 0.9 + float2(q11 * 0.02, q11 * 0.013)).x;
    float cb = tex2D(sampler_noise_hq, c * 1.3 - float2(q11 * 0.017, q11 * 0.021)).x;
    float caus = smoothstep(0.08, 0.0, abs(ca - cb));
    float sx2 = c.x + (c.y + 0.28) * 0.35 + 0.02 * sin(q31 * 2.0);
    float shaft = tex2D(sampler_noise_hq, float2(sx2 * 1.6 + q31 * 0.15, 0.37)).x * tex2D(sampler_noise_hq, float2(sx2 * 3.1 - q31 * 0.11, 0.71)).y;
    shaft = smoothstep(0.18, 0.55, shaft) * saturate(0.75 - (c.y + 0.28) * 1.4);
    float3 deep = lerp(float3(0.02, 0.10, 0.22), float3(0.05, 0.35, 0.45), saturate(0.3 - c.y * 1.6)) + float3(0.6, 0.9, 1.0) * caus * (0.45 + 0.20 * q1);
    deep += float3(0.55, 0.80, 1.0) * shaft * (0.55 + 0.25 * q22);
    deep += float3(0.9, 0.95, 1.0) * step(0.997 - 0.004 * q21, bc_hash(floor(float2(c.x * 160.0, c.y * 160.0 + q11 * 6.0)))) * 0.7;
    col = lerp(col, deep, m2);
    float mist = tex2D(sampler_noise_hq, float2(c.x * 0.25 + q31, c.y * 0.9 + 0.3)).x * tex2D(sampler_noise_hq, float2(c.x * 0.4 - q31 * 0.7, c.y * 1.4)).y;
    col = lerp(col, lerp(float3(0.62, 0.60, 0.80), float3(1.0, 0.85, 0.7), dawn), saturate(mist * 3.2 - 0.25) * smoothstep(0.30, 0.0, abs(c.y - hor - 0.02)) * (0.85 - 0.5 * q22) * (1.0 - dawn) * (1.0 - 0.6 * m2));
    ret = col;
}
"""
    return warp, comp_k(0.7, 0.4, 0.02)


# ================================================================= 61 The Hooded Raver
# The Clannad shelf: a wood in fog, light coming down through it in shafts, hooded figures with glowsticks.
# Modes: walking through the trunks; a ring of figures in a clearing; one figure close up, the glowsticks leaving
# trails; and the title in uncial lettering inside a ring of knotwork.
# kick: the glowsticks pump. snare: the shafts of light flare. hats: fireflies. drop: the wood turns ultraviolet
# until the next mode and every figure jumps.
@preset("61 The Hooded Raver", nmodes=4, every=14, init=["wk=0;"], frame=["wk=wk+(0.05+0.10*energy+0.25*flash)*dt; q31=wk;"])
def p61():
    warp = H_W6 + H_KNOT + H_HASH + H_HSV + H_ROT + """float bc_hood(float2 p)
{
    float body = step(abs(p.x), 0.05 + 0.20 * saturate(p.y + 0.30)) * step(-0.30, p.y) * step(p.y, 0.5);
    float head = step(length(float2(p.x, (p.y + 0.33) * 0.85)), 0.085);
    return saturate(body + head);
}
shader_body
{
""" + C0 + MODEW(4) + """    float uvl = step(0.5, frac(q24 * 0.5));
    float3 fog = lerp(float3(0.42, 0.50, 0.46), float3(0.45, 0.20, 0.75), uvl);
    float3 dark = lerp(float3(0.02, 0.05, 0.04), float3(0.04, 0.0, 0.10), uvl);
    float3 col = lerp(fog * 0.9, dark, saturate(0.45 + c.y * 1.4));
    float2 rp = bc_rot(c - float2(-0.35, -0.45), 0.45);
    float ray = tex2D(sampler_noise_hq, float2(atan2(rp.x, rp.y) * 1.2 + q31 * 0.15, 0.4)).x;
    col += lerp(float3(1.0, 0.95, 0.75), float3(0.6, 1.0, 0.9), uvl) * smoothstep(0.45, 0.85, ray) * (0.30 + 0.45 * q19) * smoothstep(1.1, 0.2, length(rp));
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float den = 3.0 + fi * 2.5;
        float gx = c.x * den + q31 * (0.6 + fi * 0.9) * (1.0 - m1 - m3) + fi * 0.37;
        float h = bc_hash(float2(floor(gx), fi));
        float tr = step(abs(frac(gx) - 0.3 - 0.4 * h), 0.05 + 0.07 * h) * step(0.35, h);
        col = lerp(col, lerp(fog * (0.55 - fi * 0.15), dark, 0.35 + fi * 0.30), tr * (1.0 - 0.7 * m2 - 0.6 * m3));
        fi += 1.0;
    }
    float hop = 0.03 * q23 * abs(sin(q11 * 14.0));
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float seg = (frac(a * 7.0 + q31 * 0.3) - 0.5) * 0.8976;
    float2 ringp = float2(r * sin(seg), 0.20 - r * cos(seg)) / 0.16;
    float2 walkp = float2((frac(c.x * 2.2 + q31 * 0.5) - 0.5) / 2.2, c.y - 0.10 + hop) / 0.22;
    float2 closep = (c - float2(0.0, 0.07 - hop)) / 0.55;
    float2 fp = walkp * m0 + ringp * m1 + closep * m2 + (c - float2(0.36, 0.10)) / 0.20 * m3;
    float fig = bc_hood(fp);
    float sw = sin(q11 * 5.0 + floor(c.x * 2.2 + q31 * 0.5) * 2.0) * (0.5 + 0.7 * q1);
    float2 gs = bc_rot(fp - float2(0.20, -0.02), sw) - float2(0.0, -0.16);
    float stick = smoothstep(0.03, 0.0, abs(gs.x)) * step(abs(gs.y), 0.17);
    float3 glo = bc_hsv(frac(q24 * 0.3 + floor(c.x * 2.2 + q31 * 0.5) * 0.37 + a * m1), 0.85, 1.0) * stick * (0.8 + 0.8 * q1);
    float3 prev = tex2D(sampler_main, uv).xyz;
    col = lerp(col, dark * 0.6, fig);
    col += glo + prev * 0.88 * m2 * step(0.30, max(prev.x, max(prev.y, prev.z)) - min(prev.x, min(prev.y, prev.z)));
    float ff = step(0.997, bc_hash(floor(c * 90.0) + float2(floor(q11 * 2.0), q28))) * q21;
    col += float3(0.8, 1.0, 0.5) * ff;
    float kn = tex2D(sampler_fw_bc_knot, float2(a * 12.0 + q31, r * 6.0)).x * smoothstep(0.03, 0.0, abs(r - 0.235) - 0.025);
    float ti = floor(q10 / 12.0);
    float tm = bc_words6((c - float2(-0.06, -0.02)) / float2(0.72, 0.18), 2.0 + ti - 2.0 * floor(ti / 2.0) + 7.0 * step(1.5, ti - 4.0 * floor(ti / 4.0)));
    col = lerp(col, lerp(float3(0.95, 0.90, 0.70), float3(0.7, 1.0, 0.9), uvl), (tm + kn * 0.8) * m3);
    float mist = tex2D(sampler_noise_hq, float2(c.x * 0.3 + q31 * 0.8, c.y * 1.1)).x;
    col = lerp(col, fog, saturate(mist * 1.8 - 0.55) * (0.75 - 0.45 * q22) * smoothstep(-0.25, 0.25, c.y));
    ret = col;
}
"""
    return warp, comp_k(0.65, 0.45, 0.03)


# ================================================================= 62 Harp Strings
# Twenty-six strings. The left third answers the kick band, the middle the mids, the right the highs, each string
# standing in its own wave; a kick, a snare and a hat each pluck one string hard. Modes: the harp with its
# curved neck and the harpist beside it; a wall of strings close up; the strings as spokes of a wheel; two sets
# crossing in a weave. drop: a glissando runs across every string.
@preset("62 Harp Strings", nmodes=4, every=12)
def p62():
    warp = H_TRACE + H_HASH + H_HSV + H_ROT + """float bc_strings(float2 p, float n, float lo, float hi)
{
    float k = floor(p.x * n);
    float acc = 0.0;
    float fj = -1.0;
    for (int j = 0; j < 3; j++)
    {
        float kk = k + fj;
        float t = kk / n;
        float band = lerp(lerp(q3, q26, step(0.34, t)), q6, step(0.67, t));
        float pl = q1 * step(abs(kk - floor(q5 * n * 0.33)), 0.5) + q19 * step(abs(kk - floor(n * (0.34 + q27 * 0.33))), 0.5) + q21 * step(abs(kk - floor(n * (0.67 + bc_hash(float2(q28, 1.0)) * 0.33))), 0.5);
        float gl = q23 * smoothstep(0.12, 0.0, abs(t - (1.0 - q23)));
        float amp = (0.05 * saturate(band - 0.7) + 0.32 * pl + 0.30 * gl) / n;
        float yy = saturate((p.y - lo) / (hi - lo));
        float x0 = (kk + 0.5) / n + amp * sin(3.14159 * yy * (1.0 + floor(bc_hash(float2(kk, 3.0)) * 3.0))) * sin(q11 * (30.0 + kk * 3.0));
        acc += (smoothstep(0.0035, 0.0, abs(p.x - x0)) + 0.5 * smoothstep(0.012, 0.0, abs(p.x - x0)) * (pl + gl)) * step(lo, p.y) * step(p.y, hi) * step(0.0, t) * step(t, 1.0);
        fj += 1.0;
    }
    return acc;
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.36 + q24 * 0.21);
    float3 deep = bc_hsv(hb, 0.85, 0.12);
    float3 gold = bc_hsv(hb + 0.78, 0.55, 1.0);
    float3 col = deep * (1.0 + 0.8 * smoothstep(0.6, 0.0, length(c))) * (1.0 + 1.6 * q9);
    gold *= 1.0 + 0.7 * q9;
    float2 hp = float2((c.x + 0.16) / 0.50, c.y);
    float neck = -0.20 + 0.10 * hp.x + 0.035 * sin(hp.x * 6.5);
    float board = 0.23 - 0.30 * hp.x * hp.x;
    float sA = bc_strings(hp, 26.0, neck, board);
    float fr = smoothstep(0.012, 0.004, abs(c.y - neck)) * step(0.0, hp.x) * step(hp.x, 1.0) + smoothstep(0.014, 0.005, abs(c.y - board)) * step(0.0, hp.x) * step(hp.x, 1.0) + smoothstep(0.012, 0.004, abs(hp.x)) * step(neck, c.y) * step(c.y, 0.23);
    float v = bc_trace((c - float2(-0.33, 0.04)) / 0.42, 6.0);
    float3 harp = gold * sA + bc_hsv(hb + 0.06, 0.6, 0.55) * fr + lerp(deep, gold * 0.9, saturate((v - 0.25) / 0.75)) * step(0.12, v);
    float sB = bc_strings(float2(c.x + 0.5, c.y), 26.0, -0.4, 0.4);
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5 + q11 * 0.01;
    float sC = bc_strings(float2(frac(a), r), 26.0, 0.05, 0.6) * smoothstep(0.03, 0.08, r);
    float2 d1 = bc_rot(c, 0.5);
    float2 d2 = bc_rot(c, -0.5);
    float sD = bc_strings(float2(d1.x + 0.5, d1.y), 26.0, -0.6, 0.6);
    float sE = bc_strings(float2(d2.x + 0.5, d2.y), 26.0, -0.6, 0.6);
    col += harp * m0 + gold * sB * m1 + gold * sC * m2 + (gold * sD + bc_hsv(hb + 0.5, 0.6, 1.0) * sE) * m3;
    ret = col;
}
"""
    return warp, comp_k(0.75, 0.5, 0.03)


# ================================================================= 63 Fairy Lights
# The box on the end of the Christmas lights has eight functions, so this has eight modes: combination, in waves,
# sequential, slo-glo, chasing, slow fade, twinkle, steady on. Four swags of coloured bulbs, stepping on the kick
# where the function steps at all, and bouncing on it always. snare: a few bulbs pop white. hats: twinkle. drop: every bulb full on, then the
# next function; every second drop the swags are re-hung as a zigzag.
@preset("63 Fairy Lights", nmodes=8, every=8)
def p63():
    warp = H_HASH + H_HSV + """shader_body
{
""" + C0 + MODEW(8) + """    float3 col = lerp(float3(0.02, 0.03, 0.08), float3(0.06, 0.03, 0.10), c.y + 0.5);
    float hung = step(0.5, frac(q24 * 0.5));
    float fj = 0.0;
    for (int j = 0; j < 4; j++)
    {
        float y0 = -0.215 + fj * 0.130;
        float sagf = lerp(0.5 - 0.5 * cos((c.x + 0.5) * 18.85 + fj * 1.6), abs(frac((c.x + 0.5) * 2.0 + fj * 0.5) * 2.0 - 1.0), hung);
        float wy = y0 + (0.070 + 0.020 * q1) * sagf;
        col = lerp(col, float3(0.01, 0.10, 0.04), smoothstep(0.0035, 0.0015, abs(c.y - wy)));
        float k = floor((c.x + 0.5) * 22.0);
        float bx = (k + 0.5) / 22.0 - 0.5;
        float bsag = lerp(0.5 - 0.5 * cos((bx + 0.5) * 18.85 + fj * 1.6), abs(frac((bx + 0.5) * 2.0 + fj * 0.5) * 2.0 - 1.0), hung);
        float2 bp = c - float2(bx, y0 + (0.070 + 0.020 * q1) * bsag + 0.016);
        float kk = k + fj * 22.0;
        float grp = kk - 4.0 * floor(kk / 4.0);
        float t = q11;
        float b = m1 * (0.5 + 0.5 * sin(k * 0.6 - q2 * 1.5708 - t * 2.0));
        b += m2 * step(abs(grp - (q2 - 4.0 * floor(q2 / 4.0))), 0.5);
        b += m3 * (0.5 + 0.5 * sin(t * 1.3));
        b += m4 * step(frac(kk * 0.125 - q2 * 0.25 - t * 0.5), 0.3);
        b += m5 * (0.5 + 0.5 * sin(t * 0.9 + grp * 1.5708));
        b += m6 * step(0.55, bc_hash(float2(kk, floor(t * 7.0) + q28)));
        b += m7;
        b += m0 * lerp(step(frac(kk * 0.125 - q2 * 0.25), 0.3), 0.5 + 0.5 * sin(k * 0.6 - t * 3.0), step(0.5, frac(q10 * 0.125)));
        b = saturate(b + step(q30, 0.5) + 0.25 * q21 * step(0.6, bc_hash(float2(kk, q28))));
        float pop = step(0.9, bc_hash(float2(kk, q20))) * q19;
        float3 bc = lerp(bc_hsv(grp * 0.21 + 0.02 + q24 * 0.13, 0.9, 1.0), float3(1.0, 1.0, 1.0), pop);
        float d = length(bp / float2(1.0, 1.35));
        col += bc * (smoothstep(0.011, 0.007, d) * (0.15 + 0.95 * b) + smoothstep(0.075, 0.0, d) * 0.55 * (b + pop));
        col = lerp(col, float3(0.02, 0.12, 0.05), step(abs(bp.x), 0.004) * step(-0.020, bp.y) * step(bp.y, -0.011));
        fj += 1.0;
    }
    ret = col;
}
"""
    return warp, comp_k(0.9, 0.4, 0.03)


# ================================================================= 64 Spirograph
# Three biros in a toothed wheel rolling round the inside of a ring, drawing on cream paper; the picture stays on
# the paper and slowly fades (a pixel at a time: a smooth fade that slow rounds to nothing in the frame buffer).
# The paper is laid down over the first thirty frames.
# Each pen leaves only this frame's stroke, so it really is being drawn.
# Modes: one big figure; three figures side by side; a sixfold figure; and the ring and wheel themselves shown
# turning over the drawing. snare (every eighth): a new wheel. kick: the pens press harder. drop: the paper turns
# black and the inks neon, and the old drawing clears.
@preset("64 Spirograph", nmodes=4, every=12, init=["th=0; thp=0; fc=0;"],
        frame=["thp=th; th=th+(3.0+5.0*energy+6.0*flash)*dt; q31=th; q32=thp; fc=fc+1; q13=fc;"])
def p64():
    warp = H_HASH + H_HSV + H_ROT + """float bc_seg2(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    return length(pa - ba * saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001)));
}
float2 bc_spiro(float t, float r, float d)
{
    float k = (1.0 - r) / r;
    return float2((1.0 - r) * cos(t) + d * cos(k * t), (1.0 - r) * sin(t) - d * sin(k * t));
}
shader_body
{
""" + C0 + MODEW(4) + """    float neg = step(0.5, frac(q24 * 0.5));
    float3 paper = lerp(float3(0.95, 0.93, 0.84), float3(0.02, 0.02, 0.05), neg);
    float3 prev = tex2D(sampler_main, uv).xyz;
    float fade = 0.06 * step(0.95, tex2D(sampler_noise_lq, (floor(uv * texsize.xy) + float2(floor(frac(time * 7.13) * 256.0), floor(frac(time * 3.71) * 256.0)) + float2(0.5, 0.5)) / 256.0).x);
    float3 col = lerp(prev, paper, fade + 0.25 * step(0.9, q23) + 0.25 * step(q13, 30.5) + 0.04 * (1.0 - q16) * step(q16, 0.98));
    float gen = floor(q20 / 8.0) + q24 * 3.0;
    float sc = lerp(0.24, 0.135, m1);
    float2 cf = c;
    float fa = atan2(c.y, c.x);
    float fr = length(c);
    float fw = abs(frac(fa * 0.95493 + 0.5) - 0.5) * 1.0472;
    cf = lerp(cf, float2(cos(fw), sin(fw)) * fr, m2);
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float r = 0.30 + 0.075 * floor(bc_hash(float2(gen, 1.0 + fi * m1)) * 5.99);
        float d = r * (0.45 + 0.75 * bc_hash(float2(gen, 7.0 + fi)));
        float2 ctr = float2((fi - 1.0) * 0.32 * m1, 0.0);
        float2 a = bc_spiro(q32, r, d) * sc + ctr;
        float2 hm = bc_spiro((q31 + q32) * 0.5, r, d) * sc + ctr;
        float2 b = bc_spiro(q31, r, d) * sc + ctr;
        float ds = min(bc_seg2(cf, a, hm), bc_seg2(cf, hm, b));
        float3 ink = lerp(lerp(float3(0.05, 0.12, 0.65), float3(0.80, 0.06, 0.10), step(0.5, fi)), float3(0.02, 0.45, 0.20), step(1.5, fi));
        ink = lerp(ink, bc_hsv(fi * 0.33 + q24 * 0.17, 0.9, 1.0), neg);
        col = lerp(col, ink, smoothstep(0.0046 + 0.002 * q1, 0.0018, ds));
        fi += 1.0;
    }
    ret = col;
}
"""
    comp = H_HASH + H_HSV + H_ROT + """float2 bc_spiro(float t, float r, float d)
{
    float k = (1.0 - r) / r;
    return float2((1.0 - r) * cos(t) + d * cos(k * t), (1.0 - r) * sin(t) - d * sin(k * t));
}
shader_body
{
    float3 col = tex2D(sampler_main, uv).xyz;
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float m3 = lerp(step(abs(q15 - 3.0), 0.5), step(abs(q14 - 3.0), 0.5), q16);
    float gen = floor(q20 / 8.0) + q24 * 3.0;
    float r = 0.30 + 0.075 * floor(bc_hash(float2(gen, 1.0)) * 5.99);
    float d = r * (0.45 + 0.75 * bc_hash(float2(gen, 7.0)));
    float2 wc = float2(cos(q31), sin(q31)) * (1.0 - r) * 0.24;
    float ring = smoothstep(0.004, 0.0015, abs(length(c) - 0.24)) + smoothstep(0.004, 0.0015, abs(length(c) - 0.262)) * step(0.5, frac(atan2(c.y, c.x) * 14.0));
    float2 wl = bc_rot(c - wc, q31 * (1.0 - r) / r);
    float wheel = smoothstep(0.004, 0.0015, abs(length(wl) - r * 0.24)) + step(length(wl), r * 0.24) * step(0.5, frac(atan2(wl.y, wl.x) * 6.0)) * 0.10;
    float pen = smoothstep(0.010, 0.006, length(c - bc_spiro(q31, r, d) * 0.24));
    float3 tool = lerp(float3(0.10, 0.35, 0.85), float3(0.5, 0.9, 1.0), step(0.5, frac(q24 * 0.5)));
    col = lerp(col, tool, saturate(ring + wheel) * 0.75 * m3);
    col = lerp(col, float3(1.0, 0.25, 0.2), pen * m3);
    col *= 1.0 - 0.35 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 65 Flying Teapots
# The flying-toasters screensaver, with a real brown teapot and a real white one (cut from photographs) on wings.
# Modes: the classic diagonal flight in three depths; a V of seven on migration; straight at you out of the dark;
# and six wheeling round one enormous teapot. kick: every wing beats. snare: one of them loops the loop.
# hats: a sparkle of steam. drop: they come in colours, and the flight turns round.
@preset("65 Flying Teapots", nmodes=4, every=12, init=["fl=0;"], frame=["fl=fl+(0.12+0.25*energy+0.6*flash+0.3*rush)*dt; q31=fl;"])
def p65():
    warp = H_TRACE + H_HASH + H_HSV + H_ROT + """float bc_wing(float2 p, float flap)
{
    float w = p.x;
    float up = -0.30 * flap * sin(w * 3.14159) - 0.02;
    float lo = up + 0.14 + 0.07 * abs(sin(w * 12.57)) * (1.0 - w);
    return step(0.0, w) * step(w, 1.0) * step(up, p.y) * step(p.y, lo);
}
shader_body
{
""" + C0 + MODEW(4) + """    float rev = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float3 prev = tex2D(sampler_main, (bc_rot(c, 0.006 * sin(q11 * 0.4)) * (0.988 - 0.018 * q1) + float2(0.005 * rev, -0.003)) / aspect.xy + float2(0.5, 0.5)).xyz;
    c += float2(sin(c.y * 31.0 + q11 * 6.0), cos(c.x * 23.0 - q11 * 5.0)) * (0.004 + 0.012 * q1) * q22;
    float flap = cos(q2 * 3.14159) * (1.0 - q1) + 0.4 * sin(q11 * 10.0);
    float3 col = float3(0.01, 0.01, 0.03) + bc_hsv(0.62 + q24 * 0.3, 0.6, 0.22) * q9 + float3(0.5, 0.5, 0.6) * step(0.9988, bc_hash(floor(c * 200.0))) * (0.5 + q21);
    float2 fc = bc_rot(float2(c.x * rev, c.y), -0.50);
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float fi = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float lay = fi - 3.0 * floor(fi / 3.0);
        float sz = 0.20 - lay * 0.05;
        float2 g = float2(fc.x / (sz * 2.2) + q31 * (2.0 - lay * 0.5) + fi * 0.37, fc.y / (sz * 1.7) + fi * 0.43);
        float2 id = floor(g);
        float2 p0 = bc_rot((frac(g) - float2(0.5, 0.5)) * float2(2.2, 1.7), 0.50) * float2(rev, 1.0);
        float show0 = step(0.42, bc_hash(id + float2(fi, 3.0)));
        float2 vpos = float2((fi - 2.5) * 0.14, abs(fi - 2.5) * 0.06 - 0.09 + 0.012 * sin(q11 * 2.0 + fi));
        float2 p1 = (c - vpos) / 0.12;
        float zz = frac(q31 * 0.6 + fi / 6.0);
        float2 p2 = (c - float2(cos(fi * 2.4 + 1.0), sin(fi * 2.4 + 1.0)) * zz * zz * 0.5) / (0.02 + zz * zz * 0.42);
        float oa = q31 * 1.5 * rev + fi * 1.0472;
        float2 p3 = (c - float2(cos(oa) * 0.33, sin(oa) * 0.17)) / 0.12;
        float2 p = p0 * m0 + p1 * m1 + p2 * m2 + p3 * m3;
        float loop = step(abs(fi - floor(q27 * 5.99)), 0.5) * (1.0 - q19) * 6.2832 * step(0.02, q19);
        p = bc_rot(p, loop);
        float kind = 2.0 + step(0.5, frac((fi + floor(id.x) * m0) * 0.5));
        float v = bc_trace(p, kind);
        float tone = saturate((v - 0.25) / 0.75);
        float show = lerp(1.0, show0, m0) * (1.0 - m2 * (1.0 - smoothstep(0.0, 0.15, zz) * smoothstep(1.0, 0.85, zz)));
        float wg = bc_wing(float2(-p.x * 1.6 - 0.05, p.y * 1.6 + 0.35), flap) * show;
        float3 body = lerp(lerp(float3(0.20, 0.08, 0.03), float3(0.95, 0.80, 0.62), tone), lerp(float3(0.25, 0.25, 0.3), float3(1.0, 1.0, 1.0), tone), step(2.5, kind));
        body = lerp(body, bc_hsv(frac(fi * 0.17 + q24 * 0.31), 0.75, 0.35 + 0.65 * tone), step(0.5, q24) * 0.8);
        col = lerp(col, float3(0.55, 0.58, 0.70) * (0.75 + 0.25 * step(0.0, p.y + 0.3)), wg * (1.0 - step(0.12, v)));
        col = lerp(col, body * (0.75 + 0.4 * q9), step(0.12, v) * show);
        col += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor((p + float2(0.9, 0.2)) * 14.0) + float2(q28, fi))) * q21 * show * step(length(p + float2(-0.75, 0.25)), 0.35);
        fi += 1.0;
    }
    float2 pb = c / (0.42 * (1.0 + 0.05 * q1));
    float vb = bc_trace(pb, 2.0);
    col = lerp(col, lerp(float3(0.20, 0.08, 0.03), float3(0.95, 0.80, 0.62), saturate((vb - 0.25) / 0.75)) * 0.8, step(0.12, vb) * m3);
    col = max(col, prev * float3(0.80, 0.68, 0.92) * (0.84 + 0.08 * q22));
    ret = col;
}
"""
    return warp, comp_tape(0.5, 0.5, 0.04)


# ================================================================= 66 Stamp Album
# The eight greats as definitive stamps: perforated edges, one ink each, the head cut in engraver's lines, EIRE and
# the value, 200. Modes: the sheet of eight; one big stamp; a strip running past; a first-day cover with the stamp
# in the corner, a PAR AVION label and the address in handwriting. kick: a postmark lands on a stamp.
# snare: one stamp prints in negative (in another ink, where the stamps are big). drop: the sheet is reshuffled and every stamp is cancelled at once.
@preset("66 Stamp Album", nmodes=4, every=10)
def p66():
    warp = H_HEADS + H_W9 + H_W7 + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    c += float2(sin(c.y * 19.0 + q11 * 3.0), cos(c.x * 13.0 - q11 * 2.0)) * 0.007 * q1;
    float3 page = float3(0.035, 0.034, 0.04) * (0.7 + 0.6 * tex2D(sampler_noise_hq, c * 2.0).x) + float3(0.05, 0.05, 0.06) * smoothstep(0.004, 0.0, abs(frac(c.y * 3.6 + 0.5) - 0.5) - 0.002);
    float2 n = m0 * float2(4.0, 2.0) + m1 * float2(1.0, 1.0) + m2 * float2(3.0, 1.0) + m3 * float2(1.0, 1.0);
    float2 sz = m0 * float2(0.20, 0.25) + m1 * float2(0.40, 0.50) + m2 * float2(0.30, 0.375) + m3 * float2(0.16, 0.20);
    float2 org = m3 * float2(0.30, -0.13);
    float2 g = (c - org) / (sz * 1.12) + n * 0.5 + float2(m2 * q11 * 0.15, 0.0);
    float2 id = floor(g);
    float2 f = (frac(g) - float2(0.5, 0.5)) * 1.12;
    float ingrid = saturate(step(0.0, g.x) * step(g.x, n.x) + step(0.5, m2)) * step(0.0, g.y) * step(g.y, n.y);
    float who = id.x + id.y * 4.0 + q24 * 3.0 + floor(q10 * 0.125) * (m1 + m3);
    who = who - 8.0 * floor(who / 8.0);
    float hit = step(0.85, bc_hash(id + float2(q20, 2.0))) * step(0.3, q19);
    float neg = hit * (m0 + m3);
    float hue = frac(who * 0.137 + 0.05 + 0.45 * hit * (m1 + m2));
    float3 ink = bc_hsv(hue, 0.80, 0.42);
    float3 gum = float3(0.62, 0.59, 0.50);
    float e = max(abs(f.x), abs(f.y));
    float hole = step(length(frac(float2(f.x, f.y) * 9.0 + float2(0.5, 0.5)) - float2(0.5, 0.5)), 0.30) * step(0.46, e);
    float body = step(e, 0.5) * (1.0 - hole) * ingrid;
    float2 hp = f / 0.78 + float2(0.0, 0.02);
    float v = bc_heads(hp, who);
    float tone = saturate((v - 0.25) / 0.75);
    float eng = step(frac((hp.y + 0.012 * sin(hp.x * 40.0)) * 52.0), 0.14 + 0.80 * tone);
    float inner = step(e, 0.40);
    float3 st = lerp(gum, lerp(ink, lerp(lerp(ink * 0.55, gum, eng), ink * 1.5, 1.0 - step(0.12, v)), 1.0), inner);
    st = lerp(st, gum, bc_words9((f - float2(-0.22, -0.345)) / float2(0.32, 0.08), 0.0) * inner);
    st = lerp(st, gum, bc_words9((f - float2(0.25, 0.345)) / float2(0.24, 0.06), 1.0) * inner);
    st = lerp(st, float3(1.0, 1.0, 1.0) - st, neg);
    float3 env = float3(0.20, 0.15, 0.10) * (0.8 + 0.4 * tex2D(sampler_noise_hq, c * 3.0).y);
    float3 col = lerp(page, env, m3 * step(abs(c.x), 0.46) * step(abs(c.y), 0.25));
    col = lerp(col, float3(0.72, 0.68, 0.56), m3 * saturate(bc_words7((c - float2(-0.12, -0.02)) / float2(0.52, 0.13), 0.0) + bc_words7((c - float2(-0.08, 0.10)) / float2(0.60, 0.15), 2.0)));
    float2 lb = bc_rot(c - float2(-0.30, -0.17), -0.08);
    float lab = step(abs(lb.x), 0.11) * step(abs(lb.y), 0.032);
    col = lerp(col, lerp(float3(0.06, 0.14, 0.42), float3(0.70, 0.70, 0.72), bc_words9(lb / float2(0.20, 0.05), 3.0)), lab * m3);
    col = lerp(col, float3(0.0, 0.0, 0.0), 0.35 * step(max(abs(f.x + 0.012), abs(f.y - 0.012)), 0.5) * ingrid * (1.0 - body));
    col = lerp(col, st, body);
    float2 pmc = (float2(bc_hash(float2(q2, 1.0)), bc_hash(float2(q2, 2.0))) - float2(0.5, 0.5)) * float2(0.7, 0.36) * (1.0 - m1 - m3) + m3 * float2(0.22, -0.11);
    float2 pm = bc_rot(c - pmc, bc_hash(float2(q2, 5.0)) - 0.5);
    float pr = length(pm);
    float mark = smoothstep(0.006, 0.002, abs(pr - 0.085)) + smoothstep(0.004, 0.001, abs(pr - 0.060));
    mark += smoothstep(0.005, 0.002, abs(frac((pm.y + 0.008 * sin(pm.x * 60.0)) * 40.0) - 0.5) * 0.025) * step(0.09, pm.x) * step(pm.x, 0.30) * step(abs(pm.y), 0.06);
    col = lerp(col, float3(0.50, 0.04, 0.06), saturate(mark) * (0.55 + 0.45 * q1) * saturate(0.4 + q1 + step(q30, 3.5)));
    float2 tpos = float2(0.30 * sin(q11 * 0.23) + 0.06 * sin(q11 * 1.7), 0.12 * sin(q11 * 0.31 + 1.0));
    col *= 0.30 + 0.95 * smoothstep(0.62, 0.05, length((c - tpos) * float2(0.8, 1.2)));
    ret = col;
}
"""
    return warp, comp_tape(0.3, 0.5, 0.03)


# ================================================================= 67 Bogtext 888
# Page 888: subtitles. A wholesome early-evening programme (a puffin, a mink, a harpist, a pair of teapots, all
# from real photographs) with the tune captioned underneath in teletext boxes. The captions follow the music:
# [SILENCE, BUT MENACING] in a breakdown, [SNARE ROLL. BRACE.] in a roll, [THE DROP], and so on.
# kick: the subject bobs. drop: the caption doubles in size and the picture goes negative until the second flash.
@preset("67 Errortext 888", nmodes=4, every=12)
def p67():
    warp = H_TRACE + H_W9 + H_TTXS + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float3 skyA = m0 * float3(0.45, 0.70, 0.95) + m1 * float3(0.50, 0.62, 0.35) + m2 * float3(0.55, 0.30, 0.25) + m3 * float3(0.60, 0.52, 0.40);
    float3 skyB = m0 * float3(0.10, 0.35, 0.55) + m1 * float3(0.18, 0.30, 0.12) + m2 * float3(0.20, 0.08, 0.12) + m3 * float3(0.28, 0.20, 0.14);
    float3 col = lerp(skyA, skyB, smoothstep(-0.05, 0.10, c.y + 0.02 * sin(c.x * 9.0 + q11 * 0.7))) * (0.85 + 0.25 * tex2D(sampler_noise_hq, c * 0.8 + float2(q11 * 0.01, 0.0)).x);
    float idx = m0 * 4.0 + m2 * 6.0 + m3 * 2.0;
    float bob = 0.02 * q1;
    float2 sp = bc_rot(c - float2(0.10 * (1.0 - m3), 0.0 - bob), 0.05 * sin(q2 * 3.14159) * q1) / (0.50 + 0.03 * q1);
    float v = bc_trace(sp, floor(idx + 0.5));
    float v2 = bc_trace((c - float2(-0.24, 0.03 - bob * 0.5)) / 0.36, 3.0) * m3;
    float tone = saturate((max(v, v2) - 0.25) / 0.75);
    float3 lo = m0 * float3(0.03, 0.04, 0.08) + m1 * float3(0.12, 0.06, 0.02) + m2 * float3(0.15, 0.08, 0.03) + m3 * float3(0.18, 0.07, 0.02);
    float3 hi = m0 * float3(1.0, 0.98, 0.94) + m1 * float3(0.85, 0.62, 0.40) + m2 * float3(1.0, 0.92, 0.75) + m3 * float3(1.0, 0.90, 0.72);
    col = lerp(col, lerp(lo, hi, tone), step(0.12, max(v, v2)));
    col *= 0.90 + 0.10 * step(0.5, frac(uv.y * texsize.y * 0.25));
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, step(q30, 1.5));
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words9((c - float2(0.37, -0.235)) / float2(0.20, 0.05), 8.0) * 0.75);
    float ci = floor(q10 * 0.25) - 8.0 * floor(q10 / 32.0);
    ci = lerp(ci, 8.0 + floor(q11 * 0.4) - 4.0 * floor(q11 * 0.1), step(q22, 0.4));
    ci = lerp(ci, 12.0 + floor(q11) - 4.0 * floor(q11 * 0.25), step(0.6, q25));
    ci = lerp(ci, 16.0 + q24 - 4.0 * floor(q24 * 0.25), step(q30, 3.5));
    float big = 1.0 + 0.6 * step(q30, 3.5);
    float2 cu = float2(c.x / (0.84 * big) + 0.5, (c.y - 0.205) / (0.07 * big) + 0.5);
    float inb = step(0.0, cu.x) * step(cu.x, 1.0) * step(0.0, cu.y) * step(cu.y, 1.0);
    float cpg = 8.0 + floor(ci / 12.0);
    float crow = ci - 12.0 * floor(ci / 12.0);
    float3 t = tex2D(sampler_pc_bc_ttx, float2((cpg - 8.0 + clamp(cu.x, 0.002, 0.998)) * 0.25, (2.0 + (crow * 2.0 + clamp(cu.y, 0.01, 0.99) * 2.0) / 25.0) / 3.0)).xyz;
    float mx = max(t.x, max(t.y, t.z));
    col = lerp(col, t * step(0.4, mx), step(0.1, mx) * inb);
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.3, 0.02)


# ================================================================= 68 Douze Points
# The song-contest scoreboard, on teletext, voted on by the lads in the chipper. Modes: the board, scores ticking up, the
# country getting points lit in yellow; IRELAND: DOUZE POINTS across the screen in front of green, white and orange
# streamers; and the voting itself, ten countries in a ring sending points down the wires to the middle.
# kick: points travel. each flash: someone scores. drop: twelve more for Ireland, every time.
@preset("68 Douze Points", nmodes=3, every=12)
def p68():
    warp = H_W5 + H_TTXS + H_HASH + H_HSV + H_ROT + """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
shader_body
{
""" + C0 + MODEW(3) + """    float3 col = lerp(float3(0.02, 0.04, 0.25), float3(0.08, 0.02, 0.18), c.y + 0.5) + float3(1.0, 1.0, 1.0) * step(0.9985, bc_hash(floor(c * 220.0))) * (0.4 + 0.8 * q21);
    float r = length(c);
    float a = atan2(c.y, c.x) * 0.1591549 + 0.5;
    float st = frac(a * 3.0 + q4 * 0.05);
    float3 tri = lerp(lerp(float3(0.05, 0.62, 0.25), float3(0.98, 0.98, 0.95), step(0.3333, st)), float3(1.0, 0.50, 0.08), step(0.6667, st));
    col = lerp(col, tri * (0.75 + 0.25 * step(0.5, frac(r * 14.0 - q11 * 1.5))), m1 * smoothstep(0.05, 0.12, r));
    float2 p = float2(c.x / 0.75 + 0.5, c.y / 0.5625 + 0.5);
    float inp = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float2 q = clamp(p, float2(0.002, 0.002), float2(0.998, 0.998));
    float rowf = q.y * 25.0;
    float coli = floor(q.x * 40.0);
    float ri = floor((rowf - 3.0) * 0.5);
    float inrow = step(3.0, rowf) * step(rowf, 23.0);
    float3 t = tex2D(sampler_pc_bc_ttx, float2((2.0 + q.x) * 0.25, (2.0 + q.y) / 3.0)).xyz;
    float lucky = step(abs(ri - floor(bc_hash(float2(q10, 3.0)) * 9.99)), 0.5) * inrow;
    float sc = floor(bc_hash(float2(ri, 1.0)) * 40.0) + floor(q10 * (0.25 + 0.5 * bc_hash(float2(ri, 7.0))));
    sc = lerp(sc, 72.0 + 12.0 * q24 + floor(q10 * 0.9), step(ri, 0.5));
    float dz = inrow * step(33.5, coli) * step(coli, 36.5);
    float dv = floor(sc / pow(10.0, 36.0 - coli) + 0.001);
    float dg = bc_dig(float2(frac(q.x * 40.0), frac((rowf - 3.0) * 0.5)), dv - 10.0 * floor(dv / 10.0)) * dz;
    float3 board = lerp(float3(0.0, 0.0, 0.0), float3(0.35, 0.33, 0.0), lucky * (0.5 + 0.5 * q9));
    board = lerp(board, t, step(0.3, max(t.x, max(t.y, t.z))));
    board = lerp(board, lerp(float3(1.0, 1.0, 0.0), float3(0.0, 1.0, 0.0), step(ri, 0.5)), dg);
    board *= 0.82 + 0.18 * step(0.35, frac(q.y * 125.0));
    col = lerp(col, board, inp * m0);
    float dp = bc_words5(c / (float2(0.94, 0.235) * (1.0 + 0.10 * q1)), 11.0);
    col = lerp(col, float3(0.02, 0.02, 0.10), smoothstep(0.0, 1.0, dp) * m1 + step(abs(c.y), 0.085) * 0.55 * m1);
    col = lerp(col, float3(1.0, 1.0, 1.0), dp * m1);
    float k = floor(a * 10.0);
    float ka = (k + 0.5) / 10.0 * 6.2832 - 3.14159;
    float2 kc = float2(cos(ka), sin(ka)) * 0.22;
    float wire = smoothstep(0.004, 0.001, abs(frac(a * 10.0) - 0.5) * r * 0.628) * step(0.06, r) * step(r, 0.22);
    float pulse = smoothstep(0.035, 0.0, abs(r - 0.22 * (1.0 - frac(q2 * 0.25 + bc_hash(float2(k, 2.0)) + q11 * 0.3)))) * wire;
    float3 ring = float3(0.3, 0.4, 0.9) * wire * 0.5 + float3(1.0, 0.9, 0.3) * pulse * (1.0 + q1);
    ring += bc_hsv(k * 0.1, 0.7, 1.0) * smoothstep(0.022, 0.016, length(c - kc)) + float3(0.05, 0.85, 0.35) * smoothstep(0.065, 0.058, r) * (0.7 + 0.3 * q9);
    float2 dq = float2(c.x / 0.036 + 1.0, c.y / 0.06 + 0.5);
    ring = lerp(ring, float3(1.0, 1.0, 1.0), bc_dig(float2(frac(dq.x), dq.y), lerp(1.0, 2.0, step(1.0, dq.x))) * step(0.0, dq.x) * step(dq.x, 2.0) * step(0.0, dq.y) * step(dq.y, 1.0));
    col = lerp(col, col * 0.4 + ring, m2);
    ret = col;
}
"""
    return warp, comp_k(0.5, 0.4, 0.03)


# ================================================================= 69 Snake
# The phone game, playing itself: the snake works its way along every row of the little green screen, eats, grows.
# Modes: the game full screen; two snakes, one working across and one working down; the snake unravelling into
# a woven Celtic band; and pulled back to show the phone, its screen and its keys.
# kick: the snake lurches a few cells. snare: the food jumps. hats: the screen flickers. drop: new backlight colour,
# and it starts again short.
@preset("69 Snake", nmodes=4, every=12, init=["sn=0;"], frame=["sn=sn+(7+10*energy+2*isbeat*fps)*dt; q31=sn;"])
def p69():
    warp = H_TTXS + H_HASH + H_HSV + H_KNOT + """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.22 + q24 * 0.27);
    float3 lcd = bc_hsv(hb, 0.55, 0.78) * (0.94 + 0.06 * q21 * bc_hash(float2(floor(q11 * 30.0), 1.0)));
    float3 pix = bc_hsv(hb + 0.03, 0.7, 0.10);
    float zoom = lerp(1.0, 0.42, m3);
    float2 sc = c / zoom + float2(0.0, 0.06 * m3);
    float2 g = float2(sc.x + 0.5, sc.y / 0.5625 + 0.5) * float2(32.0, 18.0);
    float2 id = floor(g);
    float2 f = frac(g);
    float ons = step(0.0, g.x) * step(g.x, 32.0) * step(0.0, g.y) * step(g.y, 18.0);
    float n = 32.0 * 17.0;
    float pa = (id.y - 1.0) * 32.0 + lerp(id.x, 31.0 - id.x, step(0.5, frac(id.y * 0.5)));
    float pb = id.x * 17.0 + lerp(id.y - 1.0, 17.0 - id.y, step(0.5, frac(id.x * 0.5)));
    float s = floor(q31);
    float len = 6.0 + floor(s / 23.0) - 28.0 * floor(s / 644.0);
    float da = s - pa - n * floor((s - pa) / n);
    float db = s * 0.7 + 200.0 - pb - n * floor((s * 0.7 + 200.0 - pb) / n);
    float body = step(da, len) * step(1.0, id.y) + step(db, len * 0.6) * step(1.0, id.y) * m1;
    float fa = (floor(s / 23.0) + 1.0) * 23.0 + 7.0 * floor(bc_hash(float2(q20, 2.0)) * 2.0);
    float food = step(abs(fa - n * floor(fa / n) - pa), 0.5) * step(1.0, id.y) * step(0.3, frac(q11 * 3.0));
    float kn = step(0.55, tex2D(sampler_fw_bc_knot, float2(g.x * 0.25 + q31 * 0.02, g.y * 0.25)).x) * step(1.0, id.y);
    float on = saturate(lerp(body + food, kn, m2));
    float sv = len * 10.0;
    float dz = step(id.y, 0.5) * step(id.x, 3.5);
    float dv = floor(sv / pow(10.0, 3.0 - id.x) + 0.001);
    on = lerp(on, bc_dig(f, dv - 10.0 * floor(dv / 10.0)), dz);
    on = max(on, step(abs(g.y - 1.0), 0.06) * (1.0 - dz));
    float cell = step(0.08, f.x) * step(0.08, f.y);
    float3 scr = lerp(lcd, pix, on * lerp(cell, 1.0, dz));
    float3 col = float3(0.03, 0.03, 0.05);
    float2 ph = c - float2(0.0, 0.04 * m3) + float2(0.004, 0.0) * sin(q11 * 80.0) * q1 * m3;
    float shell = step(abs(ph.x), 0.25) * step(abs(ph.y + 0.02), 0.30) * m3;
    col = lerp(col, lerp(float3(0.12, 0.16, 0.30), float3(0.20, 0.26, 0.45), ph.y + 0.5), shell);
    float2 kg = float2(ph.x / 0.14 + 1.5, (ph.y - 0.155) / 0.045);
    float key = step(0.0, kg.x) * step(kg.x, 3.0) * step(0.0, kg.y) * step(kg.y, 3.0) * step(0.12, frac(kg.x)) * step(frac(kg.x), 0.88) * step(0.18, frac(kg.y)) * step(frac(kg.y), 0.82);
    col = lerp(col, float3(0.75, 0.78, 0.85) * (0.8 + 0.2 * step(0.9, bc_hash(floor(kg) + float2(q2, 0.0)))), key * m3);
    col = lerp(col, scr, ons);
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.4, 0.03)


# ================================================================= 70 Defrag
# The disk defragmenter: a grid of little blocks, scattered at first, being read (red), written (yellow) and packed
# into one solid run (blue) from the top left, with the percentage done. Modes: the classic grid; close in on
# the working edge; the same disk drawn as it really is, in rings on a turning platter; and the dark theme.
# kick: a burst of writes. hats: reads flicker ahead of the edge. drop: the disk is scattered again and it restarts.
@preset("70 Defrag", nmodes=4, every=12, init=["dfg=0;"], frame=["dfg=if(isdrop,0,dfg+(0.012+0.03*energy+0.05*flash)*dt); dfg=dfg-floor(dfg); q31=dfg;"])
def p70():
    warp = H_TTXS + H_HASH + H_HSV + """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
shader_body
{
""" + C0 + MODEW(4) + """    float2 gs = lerp(float2(64.0, 30.0), float2(24.0, 11.0), m1);
    float2 p = float2(c.x + 0.5, (c.y + 0.03) / 0.5625 + 0.5);
    float r = length(c + float2(0.0, 0.03));
    float a = frac(atan2(c.y + 0.03, c.x) * 0.1591549 + 0.5 + q11 * 0.03);
    float2 pp = float2(a, (r - 0.04) / 0.21);
    p = lerp(p, pp, m2);
    p.y = lerp(p.y, p.y + q31 - 0.5, m1);
    float2 g = p * gs;
    float2 id = floor(g);
    float2 f = frac(g);
    float ing = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float idx = (id.y * gs.x + id.x) / (gs.x * gs.y);
    float h = bc_hash(id + float2(q24 * 13.0, 5.0));
    float done = step(idx, q31);
    float used = step(0.42, h) * (1.0 - done) + done * step(idx, q31 * 0.58 + 0.02);
    float rd = step(0.93 - 0.05 * q21, bc_hash(id + float2(floor(q11 * 9.0), q28))) * step(q31, idx) * step(idx, q31 + 0.10) * (1.0 - done);
    float wr = step(abs(idx - q31 * 0.58 - 0.01), 0.004 + 0.02 * q1) * done;
    float dark = m3;
    float3 paper = lerp(float3(0.92, 0.92, 0.92), float3(0.03, 0.03, 0.06), dark);
    float3 cu = lerp(float3(0.05, 0.75, 0.85), float3(0.0, 0.55, 0.9), dark);
    float3 cd = lerp(float3(0.0, 0.0, 0.62), float3(0.25, 0.25, 1.0), dark);
    float3 blk = lerp(lerp(float3(1.0, 1.0, 1.0), float3(0.07, 0.07, 0.10), dark), lerp(cu, cd, done), used);
    blk = lerp(blk, float3(0.95, 0.10, 0.10), rd);
    blk = lerp(blk, float3(1.0, 0.90, 0.10), wr);
    float cell = step(0.10, f.x) * step(0.14, f.y);
    float3 col = lerp(paper * 0.82, lerp(paper * 0.65, blk, cell), ing);
    float2 bp = float2((c.x + 0.42) / 0.84, (c.y - 0.262) / 0.022);
    float inbar = step(0.0, bp.x) * step(bp.x, 1.0) * step(abs(bp.y), 0.5);
    col = lerp(col, lerp(paper * 0.55, cd, step(bp.x, q31) * step(0.15, frac(bp.x * 40.0))), inbar);
    float pct = floor(q31 * 100.0);
    float2 dq = float2((c.x + 0.48) / 0.022, (c.y - 0.236) / 0.034 + 0.5);
    float dk = floor(dq.x);
    float dv = lerp(lerp(floor(pct / 10.0), pct - 10.0 * floor(pct / 10.0), step(0.5, dk)), 14.0, step(1.5, dk));
    col = lerp(col, lerp(float3(0.0, 0.0, 0.0), float3(1.0, 1.0, 1.0), dark), bc_dig(float2(frac(dq.x), dq.y), dv) * step(0.0, dq.x) * step(dq.x, 3.0) * step(0.0, dq.y) * step(dq.y, 1.0));
    ret = col;
}
"""
    return warp, comp_k(0.3, 0.3, 0.02)


# ================================================================= 71 Mixtape
# Taped off the telly (do not tape over): each cassette's label is one of Muppet Christmas Carol, Captain Pugwash,
# Zig and Zag or Rave Mashup, picked at random. The cassette: smoked shell, cream label in biro, two reels behind the window, one
# emptying as the other fills, the counter running. Modes: the cassette; close on the window and the reels;
# a rack of six in different colours sliding past; and the tape pulled out in loops, being wound back in.
# kick: the reels jerk. snare: the label gets a biro star. hats: glints on the shell. drop: fast-forward.
@preset("71 Mixtape", nmodes=4, every=12, init=["tp=0;"], frame=["tp=tp+(0.6+0.8*energy+2.5*flash+6.0*drop)*dt; q31=tp;"])
def p71():
    warp = H_W9 + H_W14 + H_TTXS + H_HASH + H_HSV + H_ROT + """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
float3 bc_tape(float2 p, float hue, float turn, float fill, float star, float lbl)
{
    float3 shell = bc_hsv(hue, 0.35, 0.22);
    float e = max(abs(p.x) / 0.50, abs(p.y) / 0.315);
    float3 col = shell * (0.8 + 0.4 * (0.5 - p.y));
    float lab = step(abs(p.x), 0.44) * step(-0.27, p.y) * step(p.y, 0.13);
    col = lerp(col, float3(0.94, 0.91, 0.80), lab);
    col = lerp(col, bc_hsv(hue + 0.5, 0.75, 0.85), lab * step(p.y, -0.215));
    col = lerp(col, float3(0.08, 0.12, 0.45), bc_words14((p - float2(-0.04, -0.160)) / float2(0.52, 0.13), lbl) * lab);
    col = lerp(col, float3(0.08, 0.12, 0.45), bc_words9((p - float2(0.0, 0.098)) / float2(0.36, 0.09), 10.0) * lab);
    col = lerp(col, float3(0.75, 0.10, 0.10), bc_words9((p - float2(-0.33, -0.243)) / float2(0.16, 0.04), 11.0) * lab);
    float2 sp = p - float2(0.36, -0.10);
    col = lerp(col, float3(0.08, 0.12, 0.45), step(abs(frac(atan2(sp.y, sp.x) * 0.7958) - 0.5) * length(sp) * 5.0 + length(sp) * 0.5, 0.05) * star * lab);
    float win = step(abs(p.x), 0.30) * step(abs(p.y + 0.02), 0.085);
    col = lerp(col, float3(0.05, 0.04, 0.05), win);
    float fj = 0.0;
    for (int j = 0; j < 2; j++)
    {
        float2 rp = p - float2((fj * 2.0 - 1.0) * 0.185, -0.02);
        float rr = length(rp);
        float pack = 0.055 + 0.075 * lerp(1.0 - fill, fill, fj);
        float ra = atan2(rp.y, rp.x) + turn / (0.4 + pack * 6.0);
        float3 reel = lerp(float3(0.20, 0.10, 0.05) * (0.8 + 0.3 * frac(rr * 90.0)), float3(0.92, 0.92, 0.88), step(rr, 0.050));
        reel = lerp(reel, float3(0.05, 0.04, 0.05), step(rr, 0.050) * step(0.022, rr) * step(abs(frac(ra * 0.9549) - 0.5), 0.18) + step(rr, 0.018));
        col = lerp(col, reel, step(rr, pack) * win);
        fj += 1.0;
    }
    float trap = step(abs(p.x), 0.34 - (p.y - 0.14) * 0.5) * step(0.14, p.y) * step(p.y, 0.315);
    col = lerp(col, shell * 0.6, trap);
    col = lerp(col, float3(0.02, 0.02, 0.02), step(length(float2(abs(p.x) - 0.12, p.y - 0.255)), 0.018) + step(length(float2(abs(p.x) - 0.44, abs(p.y) - 0.27)), 0.012));
    return col * step(e, 1.0);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.58 + q24 * 0.23);
    float3 col = lerp(bc_hsv(hb, 0.6, 0.30), bc_hsv(hb + 0.1, 0.7, 0.08), length(c) * 1.6);
    float fill = frac(q31 * 0.012);
    float star = step(0.5, frac(q20 * 0.25));
    float2 p0 = c / 0.80;
    float2 p1 = (c - float2(0.0, -0.02)) / 2.0 + float2(0.0, -0.02);
    float2 g = float2(c.x * 3.0 + q31 * 0.10, c.y * 3.3 + 1.0);
    float2 p2 = (frac(g) - float2(0.5, 0.5)) * float2(1.1, 0.78);
    float2 p3 = bc_rot(c - float2(-0.22, 0.10), -0.25) / 0.40;
    float2 p = p0 * m0 + p1 * m1 + p2 * m2 + p3 * m3;
    float hue = hb + 0.5 + bc_hash(floor(g)) * m2;
    float inside = step(max(abs(p.x) / 0.50, abs(p.y) / 0.315), 1.0);
    float lbl = floor(frac(q12 * 3.71 + q24 * 0.37 + q14 * 0.29 + bc_hash(floor(g) + float2(q12 * 5.0, 0.0)) * m2) * 3.999);
    float3 tape = bc_tape(p, hue, q31 * 6.0 + q1 * 0.6, fill, star, lbl);
    float fi = 0.0;
    float rib = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float t = c.x * (5.0 + fi * 2.0) + q31 * 0.4 + fi * 2.0;
        float yy = 0.16 * sin(t) * cos(t * 0.37 + fi) - 0.04 + 0.05 * fi + 0.02 * q1 * sin(t * 3.0);
        rib = max(rib, smoothstep(0.013, 0.009, abs(c.y - yy)) * step(-0.05, c.x));
        fi += 1.0;
    }
    col = lerp(col, float3(0.22, 0.11, 0.05) * (0.7 + 0.6 * frac(c.x * 40.0 + c.y * 25.0)), rib * m3);
    col = lerp(col, tape, inside);
    col += float3(1.0, 1.0, 1.0) * step(0.99, bc_hash(floor(p * 40.0) + float2(q28, 0.0))) * q21 * inside * 0.6;
    float cnt = floor(q31 * 2.0);
    float2 dq = float2((c.x - 0.33) / 0.030, (c.y + 0.262) / 0.046 + 0.5);
    float dk = floor(dq.x);
    float dv = floor(cnt / pow(10.0, 3.0 - dk) + 0.001);
    float dz = step(0.0, dq.x) * step(dq.x, 4.0) * step(0.0, dq.y) * step(dq.y, 1.0);
    col = lerp(col, float3(0.02, 0.02, 0.02), dz * (m0 + m1));
    col = lerp(col, float3(1.0, 0.35, 0.1), bc_dig(float2(frac(dq.x), dq.y), dv - 10.0 * floor(dv / 10.0)) * dz * (m0 + m1));
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.4, 0.03)


# ================================================================= 72 Rain on the Window
# Inside, looking out: the town's lights soft and round behind wet glass. Modes: drops on the pane, the big ones
# running; the glass misted over and a message written in it with a finger, the lights sharp through the letters;
# one huge drop with the whole street upside down inside it; and a windscreen, the wiper keeping time.
# kick: the lights swell. snare: a car goes by. hats: the small drops glint. drop: every drop on the pane runs.
@preset("72 Rain on the Window", nmodes=4, every=14)
def p72():
    warp = H_W7 + H_HASH + H_HSV + H_ROT + """float3 bc_bokeh(float2 p, float sharp)
{
    float3 acc = float3(0.01, 0.015, 0.05) + float3(0.03, 0.02, 0.06) * (0.5 - p.y);
    float fi = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float2 o = float2(fi - 2.0 * floor(fi * 0.5), floor(fi * 0.5));
        float2 id = floor(p * 5.0) + o - float2(0.5, 0.5);
        float h = bc_hash(id);
        float2 ctr = (id + float2(0.5, 0.5) + (float2(h, bc_hash(id + float2(7.0, 3.0))) - float2(0.5, 0.5)) * 0.8) / 5.0;
        float brad = lerp(0.035 + 0.045 * bc_hash(id + float2(1.0, 9.0)), 0.006, sharp) * (1.0 + 0.25 * q1);
        float d = length(p - ctr);
        float3 lc = bc_hsv(floor(h * 5.0) * 0.17 + 0.02 + q24 * 0.21, 0.85, 1.0);
        acc += lc * smoothstep(brad, brad * lerp(0.85, 0.2, sharp), d) * step(0.35, h) * (0.75 + 0.3 * saturate(q3 - 0.6) * step(0.7, h) + 0.7 * q9);
        fi += 1.0;
    }
    float car = smoothstep(0.10, 0.0, length(p - float2((1.0 - q19) * 1.4 - 0.7, 0.12)) * lerp(1.0, 4.0, sharp));
    return acc + float3(1.0, 0.95, 0.8) * car * q19 * 0.9;
}
shader_body
{
""" + C0 + MODEW(4) + """    float2 g = c * 14.0;
    float2 id = floor(g);
    float h = bc_hash(id);
    float2 dp = frac(g) - float2(0.5, 0.5) - (float2(h, bc_hash(id + float2(3.0, 1.0))) - float2(0.5, 0.5)) * 0.5;
    float dr = 0.10 + 0.18 * bc_hash(id + float2(5.0, 5.0));
    float small = step(length(dp), dr) * step(0.45, h);
    float cx = floor(c.x * 9.0);
    float hc = bc_hash(float2(cx, 2.0));
    float run = frac(q11 * (0.10 + 0.25 * hc) + hc * 7.0 + q23 * 0.6 + q2 * 0.05 * step(0.7, hc));
    float2 bp = float2((frac(c.x * 9.0) - 0.5 - 0.25 * (hc - 0.5)) / 9.0 + 0.004 * sin(c.y * 40.0 + hc * 9.0), c.y - (run * 0.8 - 0.4));
    float big = step(length(bp / float2(1.0, 1.4)), 0.016) * step(0.3, hc);
    float trail = step(abs(bp.x), 0.006) * step(bp.y, 0.0) * step(-0.30, bp.y) * step(0.3, hc);
    float2 lp = c / 0.22;
    float lens = step(length(lp), 1.0) * m2;
    float drop = saturate((small + big) * (m0 + m3 * 0.6 + m1 * 0.5) + lens);
    float2 refr = lerp(c - dp * 0.20, -lp * 0.5 * (1.0 + 0.6 * dot(lp, lp)), lens);
    float wa = -1.1 + 1.25 * abs(sin(q2 * 0.7854 + q11 * 0.4));
    float2 wp = bc_rot(c - float2(0.0, 0.42), wa);
    float swept = step(length(c - float2(0.0, 0.42)), 0.62) * step(0.12, length(c - float2(0.0, 0.42))) * step(0.0, -wp.x * sign(cos(q2 * 0.7854 + q11 * 0.4)) + 0.0) * m3;
    float blade = smoothstep(0.010, 0.004, abs(wp.x)) * step(-0.62, wp.y) * step(wp.y, -0.12) * m3;
    float wi = floor(q10 / 12.0);
    float msg = bc_words7((c - float2(0.0, -0.01)) / float2(0.80, 0.20), 4.0 + 2.0 * (wi - 2.0 * floor(wi * 0.5)));
    float clear = saturate(drop + trail * 0.8 + msg * m1 + swept * 0.7 * (1.0 - drop));
    float3 far = bc_bokeh(c, 0.0);
    float3 near = bc_bokeh(lerp(c, refr, saturate(drop)), lerp(0.55, 0.9, m1 * msg) * (1.0 - 0.45 * lens));
    float3 col = lerp(far * (0.75 + 0.25 * m1) + float3(0.10, 0.11, 0.14) * (m1 * 0.9 + 0.15), near * 1.25, clear);
    col += float3(1.0, 1.0, 1.0) * drop * smoothstep(0.05, 0.0, length(dp + float2(0.05, 0.06))) * (0.25 + 0.7 * q21) * (1.0 - lens);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.02, 0.0, abs(length(lp) - 0.97)) * 0.35 * m2;
    col = lerp(col, float3(0.02, 0.02, 0.03), blade);
    ret = col;
}
"""
    return warp, comp_k(0.7, 0.4, 0.02)


# ================================================================= 73 Fireworks over the Bog
# Four shells in the air at a time, one launched on every kick, doubled in the bog pools below. Modes: the display
# from across the bog; right underneath one enormous gold willow; a set piece, KEEP 'ER LIT in fizzing lights;
# and the finale, everything at once in every colour. hats: the sparks crackle. snare: a whistle of small stars.
# drop: the sky goes white for a flash and the biggest shell of the night goes up.
@preset("73 Fireworks over the Bog", nmodes=4, every=12, init=["f0=9; f1=9; f2=9; f3=9;"],
        frame=["sl=bcount-4*floor(bcount/4); f0=if(isbeat*equal(sl,0),0,f0+dt); f1=if(isbeat*equal(sl,1),0,f1+dt);",
               "f2=if(isbeat*equal(sl,2),0,f2+dt); f3=if(isbeat*equal(sl,3),0,f3+dt); q31=f0; q32=f1; q13=f2; q17=f3; q18=bcount;"])
def p73():
    warp = H_W14 + H_HASH + H_HSV + """float3 bc_shell(float2 p, float age, float seed, float scale)
{
    float life = saturate(age / 1.6);
    float2 ctr = float2((bc_hash(float2(seed, 1.0)) - 0.5) * 0.8, -0.14 + (bc_hash(float2(seed, 2.0)) - 0.5) * 0.14) * (1.0 - step(1.5, scale));
    float2 d = (p - ctr - float2(0.0, 0.10 * life * life)) / scale;
    float r = length(d);
    float a = atan2(d.y, d.x) * 0.1591549;
    float n = 30.0 + floor(bc_hash(float2(seed, 3.0)) * 4.0) * 10.0;
    float head = 0.26 * (1.0 - exp(-life * 3.5));
    float ray = smoothstep(0.34, 0.06, abs(frac(a * n + bc_hash(float2(seed, 9.0))) - 0.5));
    float streak = smoothstep(head + 0.004, head - 0.012, r) * smoothstep(head * (0.25 + 0.6 * life), head * 0.9, r);
    float tw = 0.6 + 0.4 * step(0.4, bc_hash(float2(floor(a * n), floor(q11 * 20.0) + q28)));
    float fade = (1.0 - life) * (1.0 - life) * step(age, 1.6);
    float3 c1 = bc_hsv(bc_hash(float2(seed, 5.0)) + q24 * 0.13, 0.75, 1.0);
    float rise = smoothstep(0.004, 0.001, abs(p.x - ctr.x)) * step(ctr.y + 0.30 * (1.0 - saturate(age * 6.0)), p.y) * step(p.y, 0.05) * step(age, 0.17);
    return (lerp(float3(1.0, 1.0, 1.0), c1, saturate(life * 2.5)) * ray * streak * tw * fade * 1.6 + c1 * smoothstep(head * 0.9, 0.0, r) * fade * 0.20);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hor = 0.10;
    float up = step(c.y, hor);
    float2 w = float2(c.x + (1.0 - up) * 0.010 * sin(c.y * 110.0 + q11 * 2.5), hor - abs(c.y - hor));
    float3 col = lerp(float3(0.02, 0.02, 0.07), float3(0.07, 0.04, 0.12), saturate(w.y * 3.0 + 0.6));
    col += float3(1.0, 1.0, 1.0) * step(0.9987, bc_hash(floor(w * 240.0))) * 0.6;
    float sc = lerp(1.0, 2.6, m1);
    float3 fw = bc_shell(w, q31, q18, sc) + bc_shell(w, q32, q18 - 1.0 + 0.5, sc) + bc_shell(w, q13, q18 - 2.0 + 0.25, sc) + bc_shell(w, q17, q18 - 3.0 + 0.75, sc);
    fw = lerp(fw, fw * float3(1.0, 0.8, 0.4) * 1.5, m1);
    fw += bc_shell(w, (1.0 - q23) * 1.6 + 0.02, q24 + 50.0, 2.2) * step(0.02, q23) * 1.3;
    fw += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(w * 60.0) + float2(q20, floor(q11 * 12.0)))) * q19 * step(w.y, 0.0);
    float2 lg = w * float2(64.0, 64.0);
    float lit = bc_words14((w - float2(0.0, -0.11)) / float2(0.90, 0.225), 6.0);
    float lamp = smoothstep(0.42, 0.2, length(frac(lg) - float2(0.5, 0.5))) * bc_words14((floor(lg) + float2(0.5, 0.5)) / 64.0 / float2(0.90, 0.225) - float2(0.0, -0.11) / float2(0.90, 0.225), 6.0);
    fw += lerp(float3(1.0, 0.85, 0.5), bc_hsv(q11 * 0.2 + w.x, 0.6, 1.0), 0.5) * lamp * (0.55 + 0.45 * step(0.3, bc_hash(floor(lg) + float2(floor(q11 * 14.0), q28)))) * m2 * 1.4;
    fw *= 1.0 + 0.8 * m3;
    col += fw * (1.0 - 0.45 * (1.0 - up));
    float bank = step(hor - 0.012 - 0.018 * tex2D(sampler_noise_hq, float2(w.x * 0.6, 0.2)).x, w.y);
    col = lerp(col, float3(0.01, 0.015, 0.01), bank);
    col += float3(1.0, 1.0, 1.0) * step(0.92, q23) * 0.5;
    ret = col;
}
"""
    return warp, comp_k(0.9, 0.4, 0.03)


# ================================================================= 74 Showband Tinsel
# The glitter curtain at the back of the stage, two spotlights, footlights along the front, and the bass drum
# with the band's name on it. Modes: the curtain shimmering; the curtain parted on a sunburst and the drum; a wall
# of sequins flipping in waves; and the curtain in rainbow bands. kick: the curtain shakes. snare: the spots change
# colour. hats: the shimmer quickens. drop: the curtain flies open.
@preset("74 Showband Tinsel", nmodes=4, every=12, init=["sh=0;"], frame=["sh=sh+(4+10*energy+20*hat+6*flash)*dt; q31=sh;"])
def p74():
    warp = H_W9 + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.08 + q24 * 0.19);
    float open = saturate(m1 * 0.85 + q23);
    float sway = 0.006 * sin(c.y * 9.0 + q11 * 1.3) + 0.010 * q1 * sin(c.y * 30.0 + q11 * 20.0);
    float cxs = c.x + sway;
    float col_i = floor(cxs * 150.0);
    float hcol = bc_hash(float2(col_i, 1.0));
    float shim = bc_hash(float2(col_i, floor(c.y * 34.0 + q31 * (0.4 + hcol) + hcol * 9.0)));
    float part = step(open * 0.42 * (1.0 + 0.25 * c.y), abs(cxs));
    float3 base = lerp(float3(0.75, 0.78, 0.85), bc_hsv(hb + floor(hcol * 3.0) * 0.08, 0.55, 1.0), 0.6);
    base = lerp(base, bc_hsv(c.y * 1.2 + cxs * 0.3 + q11 * 0.1, 0.8, 1.0), m3);
    float2 s1 = float2(0.30 * sin(q11 * 0.7), 0.10 * cos(q11 * 0.9) - 0.03);
    float2 s2 = float2(0.30 * sin(q11 * 0.5 + 2.0), 0.10 * sin(q11 * 0.8) - 0.03);
    float sp1 = smoothstep(0.22, 0.05, length(c - s1));
    float sp2 = smoothstep(0.22, 0.05, length(c - s2));
    float3 spc = bc_hsv(hb + 0.5 + 0.25 * step(0.5, frac(q20 * 0.5)), 0.7, 1.0);
    float3 tinsel = base * (0.10 + 0.55 * shim * shim + 1.3 * step(0.93, shim)) * (0.45 + 1.0 * sp1 + 1.0 * sp2) + spc * (sp1 + sp2) * 0.18;
    float r = length(c - float2(0.0, 0.03));
    float a = atan2(c.y - 0.03, c.x) * 0.1591549;
    float3 burst = lerp(bc_hsv(hb + 0.08, 0.85, 0.85), bc_hsv(hb + 0.02, 0.9, 0.45), step(0.5, frac(a * 16.0 + q11 * 0.03))) * (0.7 + 0.3 * q9);
    float2 dp = (c - float2(0.0, 0.07)) / (0.14 * (1.0 + 0.06 * q1));
    float drum = step(length(dp), 1.0);
    float3 dc = lerp(float3(0.95, 0.93, 0.86), float3(0.10, 0.08, 0.10), bc_words9(dp / float2(1.5, 0.375), 14.0));
    dc = lerp(dc, bc_hsv(hb + 0.5, 0.8, 0.7), step(0.90, length(dp)));
    burst = lerp(burst, dc, drum);
    float2 sq = float2(c.x * 26.0 + 0.5 * floor(c.y * 26.0), c.y * 26.0);
    float2 sid = floor(sq);
    float flipv = sin(sid.x * 0.35 + sid.y * 0.22 - q31 * 0.35) * sin(sid.y * 0.5 + q31 * 0.11);
    float disc = smoothstep(0.48, 0.42, length((frac(sq) - float2(0.5, 0.5)) / float2(1.0, 0.35 + 0.65 * abs(flipv))));
    float3 seq = bc_hsv(hb + 0.1 * flipv + sid.y * 0.01, 0.6, 0.25 + 0.75 * saturate(flipv * 1.2 + 0.2) + 0.6 * step(0.96, bc_hash(sid + float2(floor(q31), 0.0)))) * disc * (0.6 + 0.6 * sp1 + 0.6 * sp2);
    float3 col = lerp(burst, tinsel, part);
    col = lerp(col, seq, m2);
    float fl = floor((c.x + 0.5) * 16.0);
    float2 fp = float2(frac((c.x + 0.5) * 16.0) - 0.5, (c.y - 0.262) * 16.0);
    col = lerp(col, float3(0.02, 0.02, 0.03), step(0.235, c.y));
    col += bc_hsv(hb + fl * 0.0625, 0.6, 1.0) * smoothstep(0.42, 0.10, length(fp)) * (0.25 + 0.75 * step(0.5, frac((fl + q2) * 0.25) * 1.0 + 0.0) * 1.0) * 1.2;
    ret = col;
}
"""
    return warp, comp_k(0.8, 0.4, 0.03)


# ================================================================= 75 Ceili Formations
# A set of sixteen dancers seen from the rafters, moving through real figures and gliding from one to the next:
# two lines advancing and retiring; a ring going in to the middle and out; fours passing through each other;
# and eight couples swinging while the whole set goes round. Their trails stay on the floor for a moment.
# kick: the dance clock jumps on. snare: every dancer claps, a ring from each. hats: a glint off each head.
# drop: everyone leaps, and the two sides swap colours.
@preset("75 Ceili Formations", nmodes=4, every=10, init=["dc=0;"], frame=["dc=dc+(1.2+1.6*energy+3.0*flash)*dt; q31=dc;"])
def p75():
    warp = H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float2 pq = float2(c.x * 9.0 + c.y * 2.0, c.y * 9.0 - c.x * 2.0);
    float board = 0.75 + 0.25 * step(0.5, frac(floor(pq.x) * 0.5 + floor(pq.y * 0.25) * 0.5));
    float3 floorc = float3(0.42, 0.25, 0.10) * board * (0.85 + 0.15 * tex2D(sampler_noise_hq, pq * 0.3).x) * (1.0 - 1.3 * dot(c, c));
    float3 prev = tex2D(sampler_main, uv).xyz;
    float3 col = floorc + saturate(prev - floorc - float3(0.03, 0.03, 0.03)) * 0.90;
    float swap = step(0.5, frac(q24 * 0.5));
    float t = q31;
    float leap = 1.0 + 0.5 * q23;
    float fi = 0.0;
    for (int i = 0; i < 16; i++)
    {
        float side = step(7.5, fi);
        float k = fi - 8.0 * side;
        float sg = 1.0 - 2.0 * side;
        float2 p0 = float2((k - 3.5) * 0.085, sg * (0.11 + 0.07 * cos(t * 1.5708)));
        float ra = (fi / 16.0) * 6.2832 + t * 0.4 * sg;
        float2 p1 = float2(cos(ra), sin(ra)) * (0.13 + 0.07 * cos(t * 1.5708) * sg + 0.05 * side);
        float row = floor(k * 0.5);
        float2 p2 = float2(frac(((k - 2.0 * row) * 0.5 + row * 0.25 + t * 0.12 * sg + side * 0.125)) - 0.5, (row - 1.5) * 0.11 + sg * 0.02) * float2(0.90, 1.0);
        float ca = (k / 8.0) * 6.2832 + t * 0.35;
        float2 p3 = float2(cos(ca), sin(ca)) * 0.19 + float2(cos(t * 3.1416 + side * 3.1416 + k), sin(t * 3.1416 + side * 3.1416 + k)) * 0.032;
        float2 dp = c - (p0 * m0 + p1 * m1 + p2 * m2 + p3 * m3);
        float d = length(dp) / leap;
        float3 team = bc_hsv(lerp(0.36, 0.92, abs(side - swap)) + q24 * 0.11, 0.85, 1.0);
        col = lerp(col, float3(0.0, 0.0, 0.0), smoothstep(0.030, 0.020, length(dp - float2(0.006, 0.008))) * 0.35);
        col = lerp(col, team, smoothstep(0.021, 0.017, d));
        col = lerp(col, float3(1.0, 0.95, 0.85) * (0.8 + 0.6 * q21), smoothstep(0.009, 0.006, d));
        col += team * smoothstep(0.006, 0.0, abs(d - 0.022 - (1.0 - q19) * 0.05)) * q19 * 0.9;
        fi += 1.0;
    }
    ret = col;
}
"""
    return warp, comp_k(0.5, 0.3, 0.03)


# ================================================================= 76 Parish Hall Disco
# The parish hall on a Friday: a real mirror ball (cut from a photograph) throwing dots round the walls, bunting,
# the tea urn steaming, and the box of four coloured lamps that flashes to the music, one lamp per part of it.
# Modes: the hall; under the mirror ball looking up; the lamp box close up; just the dots, wheeling over the floor.
# kick: red lamp. snare: yellow. hats: green and blue. drop: the ball spins up and all four lamps go at once.
@preset("76 Parish Hall Disco", nmodes=4, every=12, init=["mb=0;"], frame=["mb=mb+(0.05+0.10*energy+0.25*flash+0.8*drop)*dt; q31=mb;"])
def p76():
    warp = H_TRACE + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float3 wall = lerp(float3(0.16, 0.13, 0.10), float3(0.10, 0.06, 0.04), step(0.12, c.y)) * (0.9 + 0.2 * step(0.5, frac(c.x * 22.0)) * step(0.12, c.y));
    wall = lerp(wall, float3(0.05, 0.035, 0.03), step(0.235, c.y));
    float2 bc2 = m0 * float2(0.0, -0.17) + m1 * float2(0.0, 0.0) + m2 * float2(0.0, -0.9) + m3 * float2(0.0, -0.9);
    float bs = m0 * 0.20 + m1 * 0.62 + m2 * 0.2 + m3 * 0.2;
    float2 sph = c - bc2;
    float sa = atan2(sph.y, sph.x) * 0.1591549;
    float sr = length(sph);
    float dots = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float2 g = float2(frac(sa + q31 * (0.6 + fi * 0.35) * (1.0 - 2.0 * step(0.5, fi - 2.0 * floor(fi * 0.5))) + fi * 0.13) * (14.0 + fi * 6.0), log(sr + 0.02) * (4.0 + fi * 1.5) + fi * 0.5);
        float2 gf = frac(g) - float2(0.5, 0.5);
        dots += smoothstep(0.26, 0.10, length(gf / float2(1.0, 0.7))) * step(0.3, bc_hash(floor(g) + float2(fi, 2.0))) * smoothstep(0.03, 0.10, sr);
        fi += 1.0;
    }
    float3 hb = bc_hsv(frac(q24 * 0.21 + 0.12), 0.25, 1.0);
    float3 col = wall * (1.0 - 0.5 * (m1 + m3)) + hb * dots * (0.35 + 0.15 * q9 + 0.35 * (m1 + m3));
    float bk = floor((c.x + 0.5) * 18.0);
    float2 fp = float2(frac((c.x + 0.5) * 18.0) - 0.5, (c.y + 0.262 - 0.022 * abs(frac((c.x + 0.5) * 3.0) - 0.5) * 2.0 + 0.012) * 18.0);
    float flag = step(abs(fp.x), 0.42 * (1.0 - fp.y * 1.1)) * step(0.0, fp.y) * step(fp.y, 0.9);
    col = lerp(col, bc_hsv(bk * 0.21, 0.8, 0.85) * (0.8 + 0.2 * sin(q11 * 6.0 + bk)), flag * m0);
    float2 up = c - float2(0.33, 0.14);
    float urn = step(abs(up.x), 0.040) * step(abs(up.y), 0.070);
    col = lerp(col, lerp(float3(0.55, 0.57, 0.62), float3(0.95, 0.96, 1.0), smoothstep(0.035, 0.0, abs(up.x + 0.012))), urn * m0);
    col = lerp(col, float3(0.08, 0.08, 0.1), step(abs(up.x), 0.046) * step(abs(up.y + 0.073), 0.006) * m0 + step(length(up - float2(0.0, 0.035)), 0.008) * m0);
    col += float3(0.8, 0.8, 0.85) * smoothstep(0.03, 0.0, abs(up.x - 0.012 * sin(up.y * 40.0 + q11 * 3.0))) * step(up.y, -0.08) * step(-0.19, up.y) * (0.10 + 0.25 * q21) * m0;
    col = lerp(col, float3(0.20, 0.12, 0.06), step(abs(up.x), 0.11) * step(abs(up.y - 0.085), 0.010) * m0);
    float2 lbp = lerp((c - float2(-0.33, 0.06)) / 0.14, c / 0.40, m2);
    float lk = floor(lbp.x * 2.0 + 2.0);
    float2 lf = float2(frac(lbp.x * 2.0) - 0.5, lbp.y * 2.0);
    float lvl = lerp(lerp(q1, q19, step(0.5, lk)), lerp(q21, saturate(q6 - 0.6), step(2.5, lk)), step(1.5, lk));
    lvl = saturate(lvl + step(q30, 1.5) * q9);
    float inbox = step(abs(lbp.x), 1.0) * step(abs(lbp.y), 0.30);
    float3 lc = lerp(lerp(float3(1.0, 0.08, 0.05), float3(1.0, 0.85, 0.05), step(0.5, lk)), lerp(float3(0.1, 1.0, 0.2), float3(0.15, 0.3, 1.0), step(2.5, lk)), step(1.5, lk));
    float lamp = smoothstep(0.42, 0.38, length(lf));
    float show = saturate(m0 + m2);
    col = lerp(col, float3(0.03, 0.03, 0.04), inbox * show);
    col = lerp(col, lc * (0.25 + 0.15 * m2 + (1.0 - 0.25 * m2) * lvl), lamp * inbox * show);
    col += lc * lvl * smoothstep(1.6, 0.0, length(float2(lbp.x * 2.0 + 1.5 - lk, lbp.y * 2.0))) * (0.20 - 0.12 * m2) * show * step(-0.5, lk) * step(lk, 3.5);
    float2 mp = sph / bs;
    float mv = bc_trace(mp + float2(0.0, -0.06), 5.0);
    float mt = saturate((mv - 0.25) / 0.75);
    float glint = step(0.72, bc_hash(floor(mp * 14.0) + float2(floor(q31 * 25.0), 0.0)));
    col = lerp(col, hb * (0.15 + 1.0 * mt * mt + 0.8 * glint * mt), step(0.12, mv) * saturate(m0 + m1));
    col = lerp(col, float3(0.5, 0.5, 0.5), step(abs(sph.x), 0.0025) * step(sph.y, -bs * 0.40) * m0);
    ret = col;
}
"""
    return warp, comp_k(0.75, 0.4, 0.03)


# ================================================================= 77 Forty Shades
# The patchwork of fields from the air: every field its own green, walls between them, crop lines, a few sheep,
# cloud shadows going over. Modes: the fields; the same fields in colours they never were, each one lighting with
# its own part of the music; the map of them, with contours; and from much higher up.
# kick: the camera drops a little. snare: the sheep scatter. hats: field edges glint. drop: the view lunges in.
@preset("77 Forty Shades", nmodes=4, every=12, init=["fy=0;"], frame=["fy=fy+(0.03+0.05*energy+0.10*flash)*dt; q31=fy;"])
def p77():
    warp = H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float3 prev = tex2D(sampler_main, c * (0.975 - 0.03 * q1) / aspect.xy + float2(0.5, 0.5)).xyz;
    c += float2(sin(c.y * 17.0 + q11 * 2.5), cos(c.x * 11.0 + q11 * 1.9)) * (0.003 + 0.010 * q1);
    float zoom = (m0 + m1 + m2) * 5.0 + m3 * 13.0;
    float2 p = bc_rot(c, 0.25 * sin(q31 * 0.7)) * zoom * (1.0 - 0.04 * q1 - 0.25 * q23) + float2(q31 * 2.0, q31 * 1.3);
    float2 ip = floor(p);
    float f1 = 9.0;
    float f2 = 9.0;
    float2 cid = float2(0.0, 0.0);
    float fi = 0.0;
    for (int i = 0; i < 9; i++)
    {
        float2 o = float2(fi - 3.0 * floor(fi / 3.0) - 1.0, floor(fi / 3.0) - 1.0);
        float2 id = ip + o;
        float2 pt = id + float2(bc_hash(id), bc_hash(id + float2(17.0, 31.0)));
        float2 dv = p - pt;
        float d = max(abs(dv.x), abs(dv.y)) * 0.7 + length(dv) * 0.3;
        float closer = step(d, f1);
        f2 = lerp(min(f2, d), f1, closer);
        cid = lerp(cid, id, closer);
        f1 = min(f1, d);
        fi += 1.0;
    }
    float h = bc_hash(cid + float2(3.0, 9.0));
    float h2 = bc_hash(cid + float2(11.0, 5.0));
    float edge = smoothstep(0.06, 0.02, f2 - f1);
    float2 rp = bc_rot(p, h2 * 3.14);
    float crop = 0.85 + 0.15 * step(0.5, frac(rp.x * (10.0 + 10.0 * h))) * step(0.5, h2);
    float3 green = bc_hsv(0.23 + 0.13 * h + 0.08, 0.45 + 0.30 * h2, 0.22 + 0.30 * frac(h * 7.0)) * crop;
    float band = lerp(lerp(q3, q26, step(0.34, h)), q6, step(0.67, h));
    float3 neon = bc_hsv(h * 3.0 + q24 * 0.19, 0.9, 0.20 + 0.45 * saturate(band - 0.45) + 0.25 * q9) * crop;
    float cont = smoothstep(0.06, 0.0, abs(frac(tex2D(sampler_noise_hq, p * 0.03).x * 14.0) - 0.5));
    float3 mapc = lerp(float3(0.03, 0.05, 0.09), float3(0.05, 0.09, 0.08), step(0.6, h)) + float3(0.20, 0.75, 0.70) * cont * (0.5 + 0.5 * q3);
    mapc = lerp(mapc, float3(0.30, 0.30, 0.55), smoothstep(0.03, 0.0, abs(frac(p.x * 0.5) - 0.5) * 2.0) * 0.4 + smoothstep(0.03, 0.0, abs(frac(p.y * 0.5) - 0.5) * 2.0) * 0.4);
    float3 col = green * (m0 + m3) + neon * m1 + mapc * m2;
    float3 wallc = lerp(float3(0.015, 0.02, 0.02), float3(0.10, 0.25, 0.25), m2) + float3(0.7, 0.8, 1.0) * q21 * 0.5 * step(0.7, bc_hash(cid + float2(q28, 0.0)));
    col = lerp(col, wallc, edge);
    float2 sg = p * 9.0 + (float2(bc_hash(floor(p * 9.0) + float2(q20, 0.0)), bc_hash(floor(p * 9.0) + float2(0.0, q20))) - float2(0.5, 0.5)) * 0.6 * q19;
    float sheep = smoothstep(0.16, 0.08, length(frac(sg) - float2(0.5, 0.5) - (float2(bc_hash(floor(sg)), bc_hash(floor(sg) + float2(5.0, 1.0))) - float2(0.5, 0.5)) * 0.6)) * step(0.80, bc_hash(floor(sg) + float2(9.0, 9.0))) * step(0.55, h2) * (1.0 - edge);
    col = lerp(col, float3(0.55, 0.57, 0.62), sheep * (m0 + m1 * 0.6));
    float2 hf = floor(p * 4.0);
    float lamp = smoothstep(0.16, 0.0, length(frac(p * 4.0) - float2(0.5, 0.5))) * step(0.93, bc_hash(hf + float2(4.0, 7.0))) * (1.0 - edge);
    col += float3(1.0, 0.62, 0.22) * lamp * (0.6 + 0.4 * sin(q11 * 3.0 + hf.x)) * (m0 + m3);
    float cloud = smoothstep(0.50, 0.75, tex2D(sampler_noise_hq, p * 0.05 + float2(q11 * 0.006, 0.0)).x);
    col *= 1.0 - 0.45 * cloud * (m0 + m3);
    col = lerp(col, float3(0.16, 0.17, 0.22), smoothstep(0.62, 0.9, tex2D(sampler_noise_hq, p * 0.02 - float2(q11 * 0.01, 0.3)).y) * 0.7 * m3);
    col = max(col, prev * (0.55 + 0.33 * q1));
    ret = col;
}
"""
    return warp, comp_tape(0.4, 0.5, 0.03)


# ================================================================= 78 Greetings from the Bog
# The big-letter postcard: THE BOG in letters the size of the card, a different moving scene inside each one
# (a sunset, the sea, fields, a rainbow, a night sky, fireworks, op-art). Modes: the front of the card; pushed
# right into the letters, panning along them; the scenes outside and the letters dark; and the back of the card,
# written and stamped. kick: the letters swell. snare: the scenes move along one letter. drop: every letter
# gets the rainbow.
@preset("78 Greetings from the Bog", nmodes=4, every=12)
def p78():
    warp = H_W9 + H_W7 + H_HEADS + H_HASH + H_HSV + H_ROT + """float3 bc_scene(float2 p, float k)
{
    float3 a = lerp(lerp(float3(1.0, 0.75, 0.25), float3(0.85, 0.15, 0.35), saturate(p.y * 2.0 + 0.5)), float3(1.0, 0.95, 0.6), smoothstep(0.16, 0.14, length(p - float2(0.0, 0.05))));
    float3 b = lerp(float3(0.05, 0.35, 0.65), float3(0.75, 0.95, 1.0), step(0.5, frac(p.y * 9.0 + 0.3 * sin(p.x * 14.0 + q11 * 2.0 + p.y * 30.0))));
    float3 d = bc_hsv(0.25 + 0.12 * step(0.5, frac(p.x * 5.0 + p.y * 3.0)), 0.7, 0.45 + 0.4 * step(0.5, frac(p.x * 3.0 - p.y * 6.0 + q11 * 0.1)));
    float3 e = bc_hsv(length(p - float2(0.0, 0.35)) * 3.0 - q11 * 0.15, 0.85, 1.0);
    float3 f = float3(0.12, 0.08, 0.30) + float3(1.0, 1.0, 0.9) * step(0.985, bc_hash(floor(p * 60.0) + float2(floor(q11 * 3.0), 0.0))) + float3(1.0, 0.95, 0.8) * smoothstep(0.07, 0.06, length(p - float2(0.05, -0.08)));
    float3 g = float3(0.10, 0.05, 0.22) + bc_hsv(q2 * 0.13, 0.7, 1.0) * smoothstep(0.45, 0.1, abs(frac(atan2(p.y, p.x) * 3.82) - 0.5)) * smoothstep(0.03, 0.0, abs(length(p) - 0.30 * (1.0 - q1))) * 2.0;
    float3 h = lerp(float3(1.0, 0.9, 0.1), float3(0.05, 0.05, 0.15), abs(step(0.5, frac(atan2(p.y, p.x) * 1.9 + q11 * 0.1)) - step(0.5, frac(length(p) * 9.0 - q4 * 0.5))));
    float kk = k - 7.0 * floor(k / 7.0);
    float3 col = lerp(a, b, step(0.5, kk));
    col = lerp(col, d, step(1.5, kk));
    col = lerp(col, e, step(2.5, kk));
    col = lerp(col, f, step(3.5, kk));
    col = lerp(col, g, step(4.5, kk));
    return lerp(col, h, step(5.5, kk));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.55 + q24 * 0.17);
    float3 prev = tex2D(sampler_main, c * (0.985 - 0.02 * q1) / aspect.xy + float2(0.5, 0.5)).xyz;
    c += float2(sin(c.y * 21.0 + q11 * 4.0), 0.0) * (0.002 + 0.012 * q1);
    float zoom = lerp(1.0, 0.36, m1);
    float2 zc = c * zoom + m1 * float2(0.36 * sin(q11 * 0.25), 0.02);
    float2 lp = (zc - float2(0.0, 0.045)) / (float2(1.56, 0.39) * (1.0 + 0.04 * q1));
    float lm = bc_words9(lp, 14.0);
    float3 scn = bc_scene(float2(frac((lp.x + 0.5) * 12.0) - 0.5, lp.y * 3.0) * 0.7, lerp(floor((lp.x + 0.5) * 12.0) + q20, 3.0, step(q30, 3.5)));
    float3 sky = lerp(bc_hsv(hb, 0.75, 0.16), bc_hsv(hb + 0.08, 0.65, 0.07), step(0.5, frac(atan2(zc.y + 0.5, zc.x) * 2.2)));
    float3 col = lerp(sky, scn * 0.85, lm);
    float3 inv = lerp(bc_scene(zc * 1.2, floor(q20 * 0.5)) * 0.45, float3(0.04, 0.03, 0.08), lm);
    col = lerp(col, inv, m2);
    col = lerp(col, float3(0.02, 0.02, 0.05), smoothstep(0.5, 0.0, lm) * smoothstep(0.0, 0.5, bc_words9(lp + float2(0.006, -0.02), 14.0)) * 0.7 * (1.0 - m2));
    float gr = bc_words9((zc - float2(-0.16, -0.165)) / float2(0.50, 0.125), 13.0);
    col = lerp(col, float3(0.85, 0.08, 0.12), gr * (1.0 - m2));
    float2 e = abs(c) - float2(0.47, 0.255);
    col = lerp(col, float3(0.05, 0.045, 0.04), step(-0.012, max(e.x, e.y)) * (1.0 - m1));
    float3 back = float3(0.11, 0.10, 0.09) * (0.75 + 0.5 * tex2D(sampler_noise_hq, c * 2.0).x);
    back = lerp(back, float3(0.25, 0.25, 0.3), step(abs(c.x - 0.02), 0.0015) * step(abs(c.y), 0.21) + step(0.06, c.x) * step(c.x, 0.42) * step(abs(frac(c.y * 14.0 + 0.2) - 0.5), 0.02) * step(-0.02, c.y) * step(c.y, 0.18));
    float wr = bc_words7((c - float2(-0.23, -0.14)) / float2(0.40, 0.10), 0.0) + bc_words7((c - float2(-0.23, -0.03)) / float2(0.42, 0.105), 7.0) + bc_words7((c - float2(-0.23, 0.08)) / float2(0.42, 0.105), 14.0) + bc_words7((c - float2(-0.23, 0.18)) / float2(0.36, 0.09), 12.0);
    back = lerp(back, float3(0.50, 0.62, 0.95), saturate(wr));
    float2 sp = (c - float2(0.36, -0.16)) / 0.15;
    float sv = bc_heads(sp, floor(q10 * 0.125) - 8.0 * floor(q10 / 64.0));
    float sbox = step(max(abs(sp.x), abs(sp.y)), 0.5);
    back = lerp(back, lerp(bc_hsv(hb + 0.3, 0.6, 0.85), bc_hsv(hb + 0.3, 0.8, 0.25), 1.0 - saturate((sv - 0.25) / 0.75) * step(0.12, sv)), sbox * (0.25 + 0.75 * step(0.12, sv)));
    float2 pm = bc_rot(c - float2(0.27, -0.12), 0.3);
    back = lerp(back, float3(0.55, 0.55, 0.6), saturate(smoothstep(0.005, 0.002, abs(length(pm) - 0.07)) + smoothstep(0.004, 0.001, abs(length(pm) - 0.05))) * (0.5 + 0.5 * q1));
    col = lerp(col, back, m3);
    col = max(col, prev * float3(0.62, 0.55, 0.75) * (0.7 + 0.25 * q1));
    ret = col;
}
"""
    return warp, comp_tape(0.4, 0.5, 0.03)


# ================================================================= 79 Book of Kells Rave
# A page of the great gospel book: vellum, a knotwork border, a symbol in the middle built up in rings of colour,
# spiral roundels in the corners, and the animals of the margins. Modes: the carpet page; the animals loose and
# running the border; a page of script with a decorated symbol for its initial; and deep inside the interlace.
# kick: the gold flares. snare: the red dots flicker. hats: the gold leaf glitters. drop: the page turns to night,
# dark vellum and inks that glow, until the next drop turns it back.
@preset("79 Book of Kells Rave", nmodes=4, every=12, init=["bk=0;"], frame=["bk=bk+(0.08+0.12*energy+0.3*flash)*dt; q31=bk;"])
def p79():
    # 26 Nov evening review: "use traced images for the animals". The animals running the border are cut out of
    # photographs (photo_beasts.py): peacock, bull calf, eagle, cat, wolfhound after a hare, salmon, cockerel, as in
    # the margins of the book, coloured by their own tones in verdigris or red, lapis and gold, inked and dotted.
    warp = H_W6 + H_KNOT + H_HASH + H_HSV + H_ROT + sdf_fn("celtic") + H_BEAST + """shader_body
{
""" + C0 + MODEW(4) + """    float night = step(0.5, frac(q24 * 0.5));
    float3 vel = lerp(float3(0.90, 0.82, 0.62), float3(0.07, 0.05, 0.10), night) * (0.88 + 0.16 * tex2D(sampler_noise_hq, c * 1.2).x);
    float3 ink = lerp(float3(0.16, 0.09, 0.05), float3(0.85, 0.80, 0.65), night);
    float3 gold = float3(1.0, 0.78, 0.18) * (0.85 + 0.5 * q1 + 0.5 * q21 * step(0.6, bc_hash(floor(c * 70.0) + float2(q28, 0.0))));
    float3 redl = float3(0.85, 0.16, 0.08);
    float3 lapis = float3(0.12, 0.25, 0.70);
    float3 verd = float3(0.10, 0.55, 0.38);
    float glowk = 1.0 + 0.9 * night;
    float3 col = vel;
    float2 e = abs(c) - float2(0.44, 0.235);
    float bd = max(e.x, e.y);
    float inb = step(abs(bd + 0.022), 0.022);
    float along = lerp(c.x, c.y, step(e.y, e.x));
    float kn = tex2D(sampler_fw_bc_knot, float2(along * 5.0 + q31 * 0.2, (bd + 0.044) * 11.0)).x;
    float3 bcol = lerp(lerp(redl, lapis, step(0.5, frac(along * 2.5))), verd, step(0.5, frac(along * 1.25 + 0.3)));
    col = lerp(col, lerp(ink, bcol * glowk, smoothstep(0.35, 0.6, kn)), inb);
    col = lerp(col, gold, step(abs(bd + 0.046), 0.0025) + step(abs(bd), 0.0025));
    float sz = 0.36 * (1.0 + 0.04 * q1);
    float pk = floor(q31 * 0.25);
    float d0 = bc_celtic(bc_rot(c, 0.0) / sz, pk - 7.0 * floor(pk / 7.0));
    float d1 = bc_celtic(c / sz, pk + 1.0 - 7.0 * floor((pk + 1.0) / 7.0));
    float md = lerp(d0, d1, smoothstep(0.7, 1.0, frac(q31 * 0.25)));
    float3 med = lerp(lerp(lapis, verd, step(0.5, frac(md * 9.0 - q31 * 0.5))), redl, step(0.5, frac(md * 4.5 + 0.25)));
    float3 carpet = lerp(col, med * glowk, smoothstep(0.16, 0.20, md) * step(length(c), 0.21));
    carpet = lerp(carpet, gold, smoothstep(0.47, 0.53, md));
    carpet = lerp(carpet, ink, smoothstep(0.02, 0.0, abs(md - 0.50)) + smoothstep(0.006, 0.002, abs(length(c) - 0.212)));
    float2 rc = float2(abs(c.x) - 0.33, abs(c.y) - 0.16);
    float rr = length(rc);
    float spir = step(0.5, frac(atan2(rc.y, rc.x) * 0.4775 + log(rr + 0.003) * 1.2 - q31 * 0.6 * sign(c.x * c.y)));
    carpet = lerp(carpet, lerp(gold, redl * glowk, spir), step(rr, 0.055));
    carpet = lerp(carpet, ink, smoothstep(0.005, 0.002, abs(rr - 0.055)));
    float trk = frac(atan2(c.y * 1.9, c.x) * 0.1591549 + 0.5 + q31 * 0.05);
    float tk8 = trk * 8.0;
    float kb = floor(tk8);
    float knb = kb + lerp(-1.0, 1.0, step(0.5, frac(tk8)));
    float dotm = step(length(frac(c * 55.0) - float2(0.5, 0.5)), 0.28 + 0.15 * q19);
    float3 loose = col;
    float asel = 0.0;
    for (int ai = 0; ai < 2; ai++)
    {
        float kq = lerp(knb, kb, asel);
        float thc = ((kq + 0.5) / 8.0 - 0.5 - q31 * 0.05) * 6.2831853;
        float2 aq = (c - float2(cos(thc), sin(thc) / 1.9) * 0.33) / 0.21 * float2(1.0 - 2.0 * step(sin(thc), 0.0), 1.0);
        float kt = kq - 8.0 * floor(kq / 8.0);
        float an = lerp(lerp(lerp(14.0, 13.0, step(0.5, kt)), lerp(9.0, 10.0, step(2.5, kt)), step(1.5, kt)), lerp(lerp(12.0, 0.0, step(4.5, kt)), lerp(11.0, 15.0, step(6.5, kt)), step(5.5, kt)), step(3.5, kt));
        float ad = bc_bsdf(aq, an);
        float3 apr = bc_bprint(max(bc_btone(aq, an), 0.16));
        float3 amid = lerp(verd, redl, step(0.5, frac(kt * 0.5)));
        float3 acol = lerp(lerp(amid, lapis, apr.z), gold, apr.y) * glowk;
        loose = lerp(loose, redl * glowk, dotm * smoothstep(0.10, 0.0, abs(ad - 0.40)));
        loose = lerp(loose, acol, smoothstep(0.47, 0.53, ad));
        loose = lerp(loose, ink, smoothstep(0.04, 0.0, abs(ad - 0.5)));
        asel += 1.0;
    }
    float l1 = bc_words6((c - float2(0.08, -0.09)) / float2(0.62, 0.155), 9.0);
    float l2 = bc_words6((c - float2(0.08, 0.06)) / float2(0.62, 0.155), 12.0);
    float id2 = bc_celtic((c - float2(-0.32, -0.02)) / 0.22, 1.0);
    float3 script = lerp(col, ink, saturate(l1 + l2));
    script = lerp(script, lerp(redl, gold, step(0.5, frac(id2 * 8.0 - q31))) * glowk, smoothstep(0.30, 0.34, id2));
    float2 zp = bc_rot(c, 0.4) * 2.2 + float2(q31 * 0.5, q31 * 0.3);
    float zk = tex2D(sampler_fw_bc_knot, zp).x;
    float3 deepk = lerp(vel * 0.6, lerp(lerp(redl, lapis, step(0.5, frac(zp.x * 0.5))), lerp(gold, verd, step(0.5, frac(zp.y * 0.5))), step(0.5, frac((zp.x + zp.y) * 0.25))) * glowk, smoothstep(0.35, 0.6, zk));
    deepk = lerp(deepk, ink, smoothstep(0.08, 0.0, abs(zk - 0.35)));
    col = carpet * m0 + loose * m1 + script * m2 + deepk * m3;
    ret = col;
}
"""
    return warp, comp_k(0.4, 0.35, 0.03)


# ================================================================= 80 Closedown
# The end of transmission. Modes: the test card (a knotwork roundel, eight colour bars that are the tune's
# spectrum, a grey scale, gratings, BOG ONE); the station clock, its second hand moving one tick per kick; the
# colour bars on their own, with an apology for the bass; and the vertical hold gone, the picture rolling
# through snow under NORMAL SERVICE WILL NOT RESUME. The bars show which band is ahead, not how loud the tune
# is, so they dance without the whole screen changing brightness on every hit.
# snare: the picture tears. hats: snow. drop: the set is switched off and on again.
@preset("80 Closedown", nmodes=4, every=12)
def p80():
    warp = H_W5 + H_W9 + H_KNOT + H_HASH + H_HSV + H_ROT + """float3 bc_bars(float2 p, float lo)
{
    float k = floor(p.x * 8.0);
    float w = k / 7.0;
    float band = lerp(lerp(q3, q26, saturate(w * 2.0)), q6, saturate(w * 2.0 - 1.0));
    float lvl = saturate(0.52 + 0.6 * (band - (q3 + q26 + q6) * 0.3333) + (bc_hash(float2(k, floor(q11 * 10.0))) - 0.5) * 0.42 * min(band, 1.4));
    float3 bc = lerp(lerp(lerp(float3(0.9, 0.9, 0.9), float3(0.9, 0.9, 0.0), step(0.5, k)), lerp(float3(0.0, 0.9, 0.9), float3(0.0, 0.9, 0.0), step(2.5, k)), step(1.5, k)), lerp(lerp(float3(0.9, 0.0, 0.9), float3(0.9, 0.0, 0.0), step(4.5, k)), lerp(float3(0.0, 0.0, 0.9), float3(0.08, 0.08, 0.08), step(6.5, k)), step(5.5, k)), step(3.5, k));
    return bc * (lo + (1.0 - lo) * step(1.0 - p.y, lvl)) + float3(1.0, 1.0, 1.0) * step(abs(1.0 - p.y - lvl), 0.008) * step(0.4, lo);
}
shader_body
{
""" + C0 + MODEW(4) + """    float roll = m3 * (q11 * 0.35 + 0.08 * q2);
    float2 p = float2(c.x + 0.012 * q19 * step(0.6, bc_hash(float2(floor(c.y * 30.0), q20))), frac((c.y / 0.5625 + 0.5) + roll) * 0.5625 - 0.28125);
    float3 card = float3(0.42, 0.42, 0.42);
    float2 gq = frac(p * 16.0);
    card = lerp(card, float3(0.95, 0.95, 0.95), step(gq.x, 0.04) + step(gq.y, 0.04));
    card = lerp(card, bc_bars(float2((p.x + 0.33) / 0.66, (p.y + 0.24) / 0.15), 0.28), step(abs(p.x), 0.33) * step(-0.24, p.y) * step(p.y, -0.09));
    float gs = floor((p.x + 0.33) / 0.66 * 8.0) / 7.0;
    card = lerp(card, float3(gs, gs, gs), step(abs(p.x), 0.33) * step(0.16, p.y) * step(p.y, 0.20));
    card = lerp(card, float3(1.0, 1.0, 1.0) * step(0.5, frac((p.x + 0.33) * (20.0 + 90.0 * floor((p.x + 0.33) / 0.165)))), step(abs(p.x), 0.33) * step(0.205, p.y) * step(p.y, 0.24));
    float r = length(p - float2(0.0, 0.035));
    float a = atan2(p.y - 0.035, p.x) * 0.1591549;
    float kn = tex2D(sampler_fw_bc_knot, float2(a * 12.0 + q11 * 0.02, r * 9.0)).x;
    card = lerp(card, lerp(float3(0.04, 0.10, 0.07), float3(0.2, 0.85, 0.5), smoothstep(0.35, 0.6, kn)), step(r, 0.118));
    card = lerp(card, float3(0.98, 0.98, 0.98), step(abs(r - 0.121), 0.004));
    card = lerp(card, float3(0.02, 0.02, 0.02), step(abs(p.x), 0.15) * step(abs(p.y - 0.035), 0.022));
    card = lerp(card, float3(1.0, 1.0, 1.0), bc_words9((p - float2(0.0, 0.035)) / float2(0.26, 0.065), 8.0) * step(abs(p.x), 0.15));
    float3 clockc = lerp(float3(0.02, 0.05, 0.30), float3(0.05, 0.15, 0.55), 0.5 - c.y);
    float cr = length(c - float2(0.0, -0.02)) / 0.19;
    float ca = atan2(c.x, -(c.y + 0.02));
    float ticks = step(abs(frac(ca * 1.9099 + 0.5) - 0.5), 0.04) * step(0.86, cr) * step(cr, 1.0);
    float hands = step(abs(frac((ca - q2 * 0.10472) * 0.1591549 + 0.5) - 0.5) * cr, 0.004) * step(cr, 0.92) + step(abs(frac((ca - q2 * 0.001745 - 1.0) * 0.1591549 + 0.5) - 0.5) * cr, 0.012) * step(cr, 0.75) + step(abs(frac((ca - 2.6 - q2 * 0.00015) * 0.1591549 + 0.5) - 0.5) * cr, 0.016) * step(cr, 0.5);
    clockc = lerp(clockc, float3(1.0, 1.0, 1.0), saturate(ticks + hands + step(cr, 0.03)));
    clockc = lerp(clockc, float3(1.0, 1.0, 1.0), bc_words9((c - float2(0.0, 0.225)) / float2(0.30, 0.075), 8.0));
    float3 barsc = bc_bars(float2(c.x + 0.5, (c.y + 0.28) / 0.44), 0.55);
    barsc = lerp(barsc, float3(0.02, 0.02, 0.02), step(0.165, c.y));
    barsc = lerp(barsc, float3(1.0, 1.0, 1.0), bc_words5((c - float2(0.0, 0.225)) / float2(0.80, 0.20), 8.0));
    float sn = bc_hash(floor(c * float2(240.0, 135.0)) + float2(floor(q11 * 60.0), q28));
    float3 snow = lerp(card * 0.45, float3(sn, sn, sn), 0.55);
    snow = lerp(snow, float3(1.0, 1.0, 1.0), bc_words5(c / float2(0.94, 0.235), 7.0));
    float3 col = card * m0 + clockc * m1 + barsc * m2 + snow * m3;
    col += float3(sn, sn, sn) * 0.10 * q21;
    float off = saturate(q23 * 3.1 - 2.1);
    float band = step(abs(c.y), 0.004 + 0.30 * (1.0 - off) * (1.0 - off)) * step(abs(c.x), 0.5 - 0.45 * off * off);
    col = lerp(col, max(col, float3(1.0, 1.0, 1.0) * step(0.85, off)) * band, step(0.01, off));
    ret = col;
}
"""
    return warp, comp_k(0.45, 0.35, 0.02)


# ================================================================= 81 The Bog Den
# After-school telly, 1992: a set of zigzags, squiggles and triangles, a desk, and behind it two puppets made of
# turf, Sod and Clod, with googly eyes. Sod talks on the kick and Clod on the snare. Modes: the set; the two of
# them close up; the titles, AFTER SCHOOL RAVE, with shapes flying; and competition time, with the prize.
# hats: their eyes jiggle. rush: they shake. drop: GUNGE! It comes down over everything until the second flash.
@preset("81 The Bog Den", nmodes=4, every=12)
def p81():
    warp = H_W5 + H_W9 + H_HASH + H_HSV + H_ROT + """float3 bc_sod(float2 p, float talk, float tint, float look)
{
    float body = step(abs(p.x), 0.30 - 0.05 * p.y) * step(abs(p.y), 0.40);
    float fib = tex2D(sampler_noise_hq, p * float2(1.5, 5.0) + float2(tint, 0.0)).x;
    float3 col = lerp(float3(0.22, 0.12, 0.05), float3(0.42, 0.26, 0.12), fib) * (0.8 + 0.3 * tint);
    col = lerp(col, float3(0.25, 0.45, 0.12), step(p.y, -0.34 - 0.06 * abs(sin(p.x * 30.0))) * step(-0.52, p.y));
    float2 e = float2(abs(p.x) - 0.12, p.y + 0.14);
    col = lerp(col, float3(1.0, 1.0, 1.0), step(length(e), 0.085));
    col = lerp(col, float3(0.02, 0.02, 0.02), step(length(e - float2(0.03 * look * sign(p.x), 0.02 + 0.03 * q21 * sin(q11 * 40.0))), 0.035));
    float mo = step(abs(p.x), 0.14) * step(abs(p.y - 0.14 - 0.04 * talk), 0.012 + 0.07 * talk);
    col = lerp(col, lerp(float3(0.10, 0.02, 0.02), float3(0.85, 0.15, 0.2), step(0.19, p.y)), mo);
    float hair = step(abs(p.x), 0.30) * step(p.y, -0.34) * step(-0.52 + 0.10 * abs(sin(p.x * 30.0)), p.y);
    return lerp(float3(-1.0, -1.0, -1.0), col, saturate(body + hair));
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.12 + q24 * 0.21);
    float2 zz = c * 7.0;
    float zig = step(abs(frac(zz.y + abs(frac(zz.x) - 0.5)) - 0.5), 0.12);
    float2 cid = floor(c * 4.0 + float2(q11 * 0.05, 0.0));
    float2 cf = frac(c * 4.0 + float2(q11 * 0.05, 0.0)) - float2(0.5, 0.5);
    float shp = bc_hash(cid);
    float2 cr = bc_rot(cf, q11 * (shp - 0.5) * 2.0 + q2 * 0.4);
    float tri = step(abs(cr.x), 0.18 - cr.y * 0.6) * step(-0.15, cr.y) * step(cr.y, 0.25) * step(shp, 0.33);
    float dot2 = step(length(cr), 0.16) * step(0.33, shp) * step(shp, 0.66);
    float sq = smoothstep(0.03, 0.015, abs(cr.y - 0.08 * sin(cr.x * 22.0))) * step(abs(cr.x), 0.3) * step(0.66, shp);
    float3 col = lerp(bc_hsv(hb, 0.75, 1.0), bc_hsv(hb + 0.5, 0.85, 0.95), zig);
    col = lerp(col, bc_hsv(hb + 0.25 + shp, 0.9, 1.0), saturate(tri + dot2 + sq));
    float shake = 0.012 * q25 * sin(q11 * 50.0);
    float cl = lerp(0.36, 0.62, m1);
    float2 pa = (c - float2(-0.16 - 0.05 * m1 + shake, lerp(0.07, 0.0, m1) - 0.02 * q1)) / cl;
    float2 pb = (c - float2(0.17 + 0.05 * m1 - shake, lerp(0.09, 0.02, m1) - 0.02 * q19)) / cl;
    float3 sa = bc_sod(pa, q1, 0.2, 1.0);
    float3 sb = bc_sod(pb, q19, 0.9, -1.0);
    float pup = saturate(m0 + m1);
    col = lerp(col, sa, step(0.0, sa.x) * pup);
    col = lerp(col, sb, step(0.0, sb.x) * pup);
    float desk = step(lerp(0.17, 0.215, m1), c.y);
    col = lerp(col, lerp(bc_hsv(hb + 0.6, 0.8, 0.9), float3(1.0, 1.0, 1.0), step(0.5, frac(c.x * 9.0 + c.y * 4.0))), desk * pup);
    float nm = bc_words9((c - float2(0.0, 0.245)) / float2(0.44, 0.11), 7.0);
    col = lerp(col, float3(0.05, 0.03, 0.10), nm * desk * pup);
    float2 lg = bc_rot(c - float2(0.0, lerp(-0.19, 0.0, m2)), 0.05 * sin(q11 * 2.0) + 0.3 * m2 * sin(q11 * 1.3)) / (lerp(float2(0.62, 0.155), float2(0.92, 0.23), m2) * (1.0 + 0.06 * q1));
    float logo = bc_words5(lg + float2(0.004 * sin(q11 * 9.0 + lg.x * 30.0), 0.01 * sin(q11 * 7.0 + lg.x * 20.0)), 15.0);
    float lsh = bc_words5(lg + float2(-0.012, -0.05), 15.0);
    col = lerp(col, float3(0.05, 0.03, 0.10), lsh * (m0 + m2));
    col = lerp(col, float3(1.0, 0.95, 0.2), logo * (m0 + m2));
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words5((c - float2(0.0, 0.17)) / float2(0.70, 0.175), 0.0) * m2);
    float ci = floor(q10 / 6.0);
    float cw = bc_words5(bc_rot(c, 0.06 * sin(q11 * 3.0)) / (float2(0.92, 0.23) * (1.0 + 0.08 * q1)), 3.0 + ci - 3.0 * floor(ci / 3.0));
    float2 stb = bc_rot(c, q11 * 0.3);
    col = lerp(col, lerp(bc_hsv(hb + 0.15, 0.9, 1.0), bc_hsv(hb + 0.65, 0.9, 1.0), step(0.5, frac(atan2(stb.y, stb.x) * 1.9))), m3 * step(length(c), 0.9));
    float2 bq = bc_rot(c, 0.06 * sin(q11 * 3.0)) / (1.0 + 0.08 * q1);
    float ban = step(abs(bq.y), 0.105 + 0.022 * abs(frac(bq.x * 11.0) - 0.5)) * step(abs(bq.x), 0.485);
    col = lerp(col, float3(0.07, 0.03, 0.22), ban * m3);
    col = lerp(col, bc_hsv(hb + 0.4, 0.2, 1.0), ban * step(0.095, abs(bq.y)) * step(abs(bq.y), 0.102) * m3);
    col = lerp(col, float3(1.0, 0.95, 0.25), cw * m3);
    float gun = step(q30, 1.5);
    float gl = 0.62 - 0.45 * (1.0 - step(q30, 0.5)) + 0.10 * tex2D(sampler_noise_hq, float2(c.x * 0.6, q11 * 0.05)).x + 0.05 * sin(c.x * 30.0 + q11 * 3.0);
    float slime = step(c.y + 0.28, gl * 0.9 * (1.0 - q23) + 0.05) * gun;
    col = lerp(col, lerp(float3(0.25, 0.85, 0.10), float3(0.70, 1.0, 0.20), tex2D(sampler_noise_hq, c * 1.5 + float2(0.0, -q11 * 0.2)).x), slime);
    col = lerp(col, float3(0.02, 0.15, 0.02), smoothstep(0.0, 0.5, bc_words9(c / float2(0.80, 0.20) + float2(-0.012, -0.05), 6.0)) * gun);
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words9(c / float2(0.80, 0.20), 6.0) * gun);
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.3, 0.04)


# ================================================================= 82 Bogbag
# The viewers' letters programme. Modes: the postbag, envelopes flying out of it; one letter open on the desk,
# three lines of somebody's handwriting; the sorting wall, a dozen pigeonholes with post sliding in and out; and
# the rubber stamps, RETURN TO SENDER and PAR AVION, all over everything.
# kick: an envelope leaves the bag. snare: the stamp comes down. hats: the letters rustle. drop: it rains envelopes.
@preset("82 Bogbag", nmodes=4, every=12, init=["pb=0;"], frame=["pb=pb+(0.35+0.6*energy+1.5*flash)*dt; q31=pb;"])
def p82():
    warp = H_W7 + H_W9 + H_HEADS + H_HASH + H_HSV + H_ROT + """float3 bc_env(float2 p, float who)
{
    float inb = step(abs(p.x), 0.5) * step(abs(p.y), 0.32);
    float3 col = float3(0.95, 0.93, 0.86) - 0.25 * smoothstep(0.012, 0.0, abs(abs(p.x) * 0.64 + p.y - 0.0)) * step(p.y, 0.0);
    float2 sp = (p - float2(0.36, -0.19)) / 0.20;
    float v = bc_heads(sp, who);
    float sb = step(max(abs(sp.x), abs(sp.y)), 0.5);
    col = lerp(col, lerp(bc_hsv(who * 0.137, 0.7, 0.35), bc_hsv(who * 0.137, 0.5, 0.95), saturate((v - 0.25) / 0.75) * step(0.12, v) + (1.0 - step(0.12, v)) * 0.8), sb);
    col = lerp(col, float3(0.15, 0.17, 0.4), step(abs(p.x + 0.05), 0.25) * step(abs(frac(p.y * 9.0) - 0.5), 0.05) * step(0.0, p.y) * step(p.y, 0.24));
    return lerp(float3(-1.0, -1.0, -1.0), col, inb);
}
shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.07 + q24 * 0.23);
    float3 col = lerp(bc_hsv(hb, 0.55, 0.75), bc_hsv(hb + 0.06, 0.65, 0.35), c.y + 0.5) * (0.9 + 0.1 * step(0.5, frac((c.x + c.y) * 12.0)));
    float rainy = step(q30, 3.5);
    float fi = 0.0;
    for (int i = 0; i < 5; i++)
    {
        float ph = frac(q31 * 0.5 + fi * 0.2);
        float gen = floor(q31 * 0.5 + fi * 0.2);
        float dir = bc_hash(float2(gen, fi)) - 0.5;
        float2 arc = float2(dir * 1.1 * ph, 0.17 - 0.75 * ph + 0.95 * ph * ph);
        float2 rn = float2((bc_hash(float2(fi, gen)) - 0.5) * 0.9, ph * 0.9 - 0.42);
        float2 pos = lerp(arc, rn, rainy);
        float2 ep = bc_rot(c - pos, dir * 6.0 * ph + 0.3 * q21 * sin(q11 * 30.0 + fi)) / (0.20 + 0.10 * sin(3.14159 * ph));
        float3 ev = bc_env(ep, floor(bc_hash(float2(gen, fi + 3.0)) * 7.99));
        col = lerp(col, ev, step(0.0, ev.x) * (m0 + rainy * (1.0 - m0)) * step(0.02, ph));
        fi += 1.0;
    }
    float2 bg = c - float2(0.0, 0.20);
    float sack = step(abs(bg.x), 0.20 - 0.25 * bg.y * bg.y + 0.02 * sin(bg.y * 25.0)) * step(-0.07, bg.y);
    float3 hess = float3(0.55, 0.42, 0.24) * (0.75 + 0.25 * step(0.5, frac(bg.x * 60.0)) * step(0.5, frac(bg.y * 60.0)));
    hess = lerp(hess, float3(0.12, 0.08, 0.05), bc_words9((bg - float2(0.0, 0.03)) / float2(0.34, 0.085), 4.0));
    col = lerp(col, hess, sack * m0);
    float3 paper = float3(0.96, 0.95, 0.90);
    float2 lt = bc_rot(c, -0.04);
    paper = lerp(paper, float3(0.55, 0.70, 0.90), step(abs(frac(lt.y * 7.0 + 0.5) - 0.5), 0.02));
    paper = lerp(paper, float3(0.90, 0.35, 0.35), step(abs(lt.x + 0.36), 0.002));
    float li = floor(q10 / 8.0);
    float wr = bc_words7((lt - float2(-0.16, -0.165)) / float2(0.44, 0.11), 0.0) + bc_words7((lt - float2(0.03, -0.04)) / float2(0.70, 0.175), 1.0 + li - 13.0 * floor(li / 13.0)) + bc_words7((lt - float2(0.06, 0.12)) / float2(0.62, 0.155), 2.0 + 13.0 * step(0.5, frac(li * 0.5)));
    paper = lerp(paper, float3(0.08, 0.10, 0.45), saturate(wr));
    col = lerp(col, paper, step(abs(lt.x), 0.43) * step(abs(lt.y), 0.25) * m1);
    float2 hg = float2(c.x + 0.5, c.y / 0.5625 + 0.5) * float2(4.0, 3.0);
    float2 hid = floor(hg);
    float2 hf = frac(hg) - float2(0.5, 0.5);
    float hh = bc_hash(hid);
    float slide = 0.5 + 0.5 * sin(q31 * (1.0 + hh * 2.0) + hh * 9.0);
    float3 hole = float3(0.10, 0.06, 0.03) * (1.0 - hf.y);
    float3 ev2 = bc_env((hf - float2(0.0, 0.10 + 0.5 * slide * slide)) / 0.62, floor(hh * 7.99));
    hole = lerp(hole, ev2 * (1.0 + 0.5 * q19 * step(0.8, bc_hash(hid + float2(q20, 0.0)))), step(0.0, ev2.x));
    hole = lerp(hole, float3(0.45, 0.30, 0.14), step(0.44, max(abs(hf.x), abs(hf.y))));
    col = lerp(col, hole, m2);
    float2 sg = bc_rot(c, -0.35) * float2(2.2, 4.6) + float2(0.5 * floor(bc_rot(c, -0.35).y * 4.6), 0.0);
    float si = floor(sg.x) + floor(sg.y);
    float stamp = bc_words9((frac(sg) - float2(0.5, 0.5)) * float2(1.0, 0.5) / float2(0.9, 0.225) * 0.9, lerp(5.0, lerp(3.0, 2.0, step(0.5, frac(si * 0.25))), step(0.5, frac(si * 0.5))));
    col = lerp(col, lerp(float3(0.85, 0.08, 0.10), float3(0.10, 0.25, 0.75), step(0.5, frac(si * 0.5))), stamp * m3 * (0.65 + 0.35 * step(0.3, bc_hash(float2(si, 1.0)))));
    float2 rs = bc_rot(c - float2(0.5 * (q27 - 0.5), 0.25 * (frac(q27 * 7.3) - 0.5)), 0.5 * (q27 - 0.5) - 0.12) / (float2(0.46, 0.115) * (1.0 + 0.25 * q19));
    float slam = bc_words9(rs, 5.0) + step(abs(max(abs(rs.x) - 0.48, abs(rs.y) - 0.40)), 0.03) * step(abs(rs.x), 0.52) * step(abs(rs.y), 0.45);
    col = lerp(col, float3(0.85, 0.06, 0.08), saturate(slam) * saturate(q19 * 3.0) * (1.0 - m3));
    ret = col;
}
"""
    return warp, comp_k(0.35, 0.3, 0.03)


# ================================================================= 83 Ident Ceili
# A station ident from the age of flying chrome logos: a St Brigid's cross, the rushes turned to gold, wheeling
# over clouds with BOG ONE underneath. Modes: the cross over the clouds; a wall of little crosses turning against
# each other; and the cross taken apart, its four arms orbiting.
# kick: a quarter turn. snare: a flare sweeps across. hats: glints on the metal. drop: the arms fly out and return.
@preset("83 Ident Ceili", nmodes=3, every=12, init=["qt=0;"], frame=["qt=qt+(0.15+0.2*energy)*dt+isbeat*0.25; q31=qt;"])
def p83():
    warp = H_W9 + H_HASH + H_HSV + H_ROT + """float bc_brigid(float2 p, float apart)
{
    float acc = step(max(abs(p.x), abs(p.y)), 0.13) * step(0.5, frac((p.x + p.y) * 14.0)) * 0.6 + step(max(abs(p.x), abs(p.y)), 0.13) * 0.4;
    float fi = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float2 q = bc_rot(p, fi * 1.5708);
        float2 a = q - float2(0.09 + apart, -0.065);
        float arm = step(0.0, a.x) * step(a.x, 0.36) * step(abs(a.y), 0.062);
        float rush = 0.55 + 0.45 * step(0.5, frac(a.y * 24.0));
        float tie = step(abs(a.x - 0.30), 0.012);
        acc = max(acc, arm * lerp(rush, 0.25, tie));
        fi += 1.0;
    }
    return acc;
}
shader_body
{
""" + C0 + MODEW(3) + """    float hb = frac(0.58 + q24 * 0.17);
    float cl = tex2D(sampler_noise_hq, float2(c.x * 0.35 + q11 * 0.01, c.y * 0.9 + 0.2)).x * tex2D(sampler_noise_hq, float2(c.x * 0.6 - q11 * 0.006, c.y * 1.5)).y;
    float3 col = lerp(bc_hsv(hb, 0.75, 0.85), bc_hsv(hb + 0.05, 0.85, 0.30), saturate(0.5 - c.y * 1.6)) + float3(1.0, 1.0, 1.0) * saturate(cl * 3.0 - 0.35) * 0.75 * saturate(c.y * 2.0 + 0.7);
    float turn = floor(q31) * 1.5708 + smoothstep(0.0, 1.0, frac(q31)) * 1.5708 + m2 * q11 * 0.5;
    float apart = 0.22 * q23 + m2 * (0.13 + 0.09 * sin(q11 * 0.9));
    float2 cp = bc_rot(c - float2(0.0, -0.03), turn) / (0.52 * (1.0 + 0.05 * q1));
    float one = bc_brigid(cp, apart);
    float2 tg = c * 4.5;
    float2 tid = floor(tg);
    float many = bc_brigid(bc_rot(frac(tg) - float2(0.5, 0.5), turn * (1.0 - 2.0 * step(0.5, frac((tid.x + tid.y) * 0.5)))) * 1.3, apart);
    float m = lerp(one, many, m1);
    float sheen = 0.55 + 0.45 * sin((c.x + c.y) * 14.0 - q11 * 1.5) + 0.5 * step(0.985, bc_hash(floor(c * 80.0) + float2(q28, 0.0))) * q21;
    float3 metal = lerp(float3(0.55, 0.38, 0.08), float3(1.0, 0.92, 0.55), saturate(m * sheen));
    col = lerp(col, float3(0.02, 0.03, 0.10), 0.5 * step(0.05, bc_brigid((bc_rot(c - float2(0.012, -0.012), turn) / (0.52 * (1.0 + 0.05 * q1))), apart)) * (1.0 - m1));
    col = lerp(col, metal, step(0.05, m));
    float flare = smoothstep(0.05, 0.0, abs(c.x - (1.0 - q19) * 1.4 + 0.7 + c.y * 0.6)) * q19;
    col += float3(1.0, 1.0, 1.0) * flare * (0.3 + 0.7 * step(0.05, m));
    float wm = bc_words9((c - float2(0.0, 0.225)) / (float2(0.36, 0.09) * (1.0 + 0.04 * q1)), 8.0);
    col = lerp(col, float3(0.02, 0.05, 0.25), smoothstep(0.0, 0.5, bc_words9((c - float2(0.004, 0.229)) / (float2(0.36, 0.09) * (1.0 + 0.04 * q1)), 8.0)) * (1.0 - m1));
    col = lerp(col, float3(1.0, 1.0, 1.0), wm * (1.0 - m1));
    ret = col;
}
"""
    return warp, comp_k(0.6, 0.35, 0.03)


# ================================================================= 84 Rewind
# Taped off the telly. Underneath is video feedback, a camera pointed at its own screen, with a Celtic symbol
# feeding it; on top is everything a worn tape does. Modes: playing clean enough; the tracking going; and taped
# over the weather, with the Bogtext page showing through. PLAY and the counter sit in the corner.
# kick: the picture jumps a line. snare: a band of tracking noise. hats: dropouts. drop: REWIND, the picture
# tearing backwards in bars until the fourth flash, then PLAY again.
@preset("84 Rewind", nmodes=3, every=12)
def p84():
    warp = H_TTX + H_HSV + H_ROT + sdf_fn("celtic") + """shader_body
{
""" + C0 + MODEW(3) + """    float rw = step(q30, 3.5);
    float2 fc = bc_rot(c, 0.035 + 0.02 * sin(q11 * 0.3)) * (1.035 - 0.07 * rw);
    float3 prev = tex2D(sampler_main, fc / aspect.xy + float2(0.5, 0.5)).xyz;
    prev = lerp(prev, prev.yzx, 0.05) * 0.978;
    float pk = floor(q10 / 8.0);
    float sd = bc_celtic(bc_rot(c - float2(0.12 * sin(q11 * 0.7), 0.06 * cos(q11 * 0.9)), q11 * 0.5) / (0.22 * (1.0 + 0.2 * q1)), pk - 7.0 * floor(pk / 7.0));
    float3 col = max(prev, bc_hsv(q11 * 0.07 + q24 * 0.3, 0.85, 1.0) * (smoothstep(0.47, 0.53, sd) + 0.6 * smoothstep(0.04, 0.0, abs(sd - 0.36))));
    col = max(col, bc_hsv(q11 * 0.05 + 0.5, 0.8, 0.5) * smoothstep(0.012, 0.0, abs(length(c) - 0.27 - 0.02 * q1)));
    float3 pg = bc_page(float2(c.x / 0.75 + 0.5, c.y / 0.5625 + 0.5), 2.0, 2.0, 99.0);
    col = lerp(col, max(col * 0.6, pg), m2 * (0.30 + 0.15 * sin(q11 * 0.6)));
    ret = col;
}
"""
    comp = H_W5 + H_HASH + H_TTXS + """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
shader_body
{
    float rw = step(q30, 3.5);
    float m1 = lerp(step(abs(q15 - 1.0), 0.5), step(abs(q14 - 1.0), 0.5), q16);
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float vline = floor(uv.y * 135.0);
    float trk = step(0.90 - 0.22 * m1 - 0.35 * rw, bc_hash(float2(floor(uv.y * 14.0 + q11 * (1.5 + 9.0 * rw)), q20))) * saturate(0.25 + 0.75 * q19 + 0.5 * m1 + rw);
    float skew = (bc_hash(float2(vline, floor(q11 * 30.0))) - 0.5) * 0.07 * trk + 0.004 * q1 * sin(uv.y * 40.0) + 0.02 * rw * sin(uv.y * 9.0 + q11 * 40.0);
    float2 su = float2(uv.x + skew, uv.y);
    float3 col = tex2D(sampler_main, su).xyz;
    col.x = tex2D(sampler_main, su + float2(0.004 + 0.006 * trk, 0.0)).x;
    col += GetBlur1(su) * 0.25;
    float nz = bc_hash(float2(floor(uv.x * 200.0), vline) + float2(floor(q11 * 60.0), 0.0));
    col = lerp(col, float3(nz, nz, nz), saturate(trk * 0.7) * step(0.45, nz));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.992 - 0.015 * q21, bc_hash(float2(floor(uv.x * 30.0 + q11 * 9.0), vline))) * 0.7);
    col = lerp(col, float3(nz, nz, nz) * 0.8, step(0.955, uv.y) * step(0.35, nz));
    float osd = bc_words5((c - float2(-0.36, -0.225)) / float2(0.20, 0.05), lerp(13.0, 14.0, rw)) * step(0.5, lerp(1.0, frac(q11 * 2.0) + 0.3, rw));
    float secs = floor(q11);
    float2 dq = float2((c.x - 0.30) / 0.026, (c.y + 0.245) / 0.040);
    float dk = floor(dq.x);
    float dv = lerp(lerp(floor(secs / 60.0), 10.0, step(0.5, dk)), lerp(floor((secs - 60.0 * floor(secs / 60.0)) / 10.0), secs - 10.0 * floor(secs / 10.0), step(2.5, dk)), step(1.5, dk));
    float dg = bc_dig(float2(frac(dq.x), dq.y), dv) * step(0.0, dq.x) * step(dq.x, 4.0) * step(0.0, dq.y) * step(dq.y, 1.0);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(osd + dg));
    ret = col;
}
"""
    return warp, comp


def main(only=None):
    paths = []
    for name, fn, finish, nmodes, every, init, frame in PRESETS:
        if only and not any(o in name for o in only):
            continue
        warp, comp = fn()
        mi, mf = modes(nmodes, every)
        paths.append(write_preset(name, warp, comp, frame_extra=mf + frame, init_extra=mi + init, finish=finish))
    return paths


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)

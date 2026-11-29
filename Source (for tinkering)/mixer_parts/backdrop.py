"""The BACK layer (29 Nov 2026). Benji: the visuals feel "a little bit flat... not enough dimension and juxtaposition
between the different images... we need another layer behind, which would allow us to bring in source images, source
slogans in another way... allowing more room for humor in the composition".

A scene can now hold a second picture behind the first. Four more slots, all pick-one:

    BACK        what is behind: "none" (the scene as it always was), a slogan board (below), or any source that is cheap
                enough (BACK_HEAVY are left out: their loops cost too much to run a second time a frame)
    BACK STYLE  how the two layers are put together (BACKSTYLES: depth, window, tv in the room, ...)
    BACK SWAP   whether front and back trade places, and when: still, on the drop, on bar 1 of the phrase, or both.
                The trade is an iris wipe from the middle over 1.6 s (never a cut: no full-screen flash), and the layers
                really swap: the back source comes to the front at full size, and the front (with its motion, folds and
                look) goes into the back's place
    BACK COLOUR how the palette treats the back: the same, darker, complementary (the palette's colours turned round
                the grey axis, brightness kept), or faded (washed out, like a photo on the wall)

HOW IT RUNS. The front is made as before: the source and motion in the warp shader leave their picture in the feedback
buffer, and the comp shader's folds and look read it. The back is a source run a second time, in the comp shader, at the
place the style puts it (smaller and slower, tiled, inside a television, ...): no feedback, so it costs one more source
evaluation a pixel and nothing else, and only where the style shows it (inside the television, the diptych's other pane,
the tears of peek). The style then puts the front (col, from the look) over the back. The palette runs on both together,
then the posts, so the posts sit over the whole picture as before.

THE SLOGAN BOARDS. Only the approved lines of SLOGANS.txt, through bc_slogans (one line per visit, moved on by a drop,
as everywhere): no new words. Each board typesets that line in one of the world's styles: teletext double height,
a neon tube, knitted into a jumper, an enamel sign, chalk on a blackboard.

THE FLASH RULE. A back is dimmer than a front (each style keeps it in its place: depth at 50%, wallpaper 42%, ...), it
moves slowly, and nothing in it is driven by the kick, snare or hats over a large area: peek opens small tears on the
snare and small cells on the hats, and only the capped flash (q9) and the drop (q23) open bigger holes. The swap is an
iris wipe over 1.6 s, so the mean brightness changes slowly even when a bright back comes to the front.

IN THE LAB (mixer.py build_lab): the app's choices come through bcx12 (back), bcx13 (style), bcx14 (colour), bcx15
(swap) and bcx16 (how much of the back: the intensity ramp brings it in as a chapter builds, 0-7). Every q is taken, so
they are packed into q13 and q16 with the look and the palette (exact: every value an integer below 2^24):
    q13 = look + 64 x back + 16384 x (swapped x 256 + the wipe's progress 0..255)
    q16 = palette + 64 x (style + 16 x (colour + 4 x (swap + 4 x amount)))
BACK_FRAME (per frame) keeps the swap's state: it flips on the drop (q24 counting on) and/or on bar 1 of the phrase
(bt_phrasepulse, only while the beat is heard), never twice within 2 s (the app puts bar 1 on every drop), and swaps back
when the swap is set to still. A lab preset that loads starts unswapped.
IN A MIX PRESET (mixer.py build, --emit, the group presets) the choices are constants, and the swap state comes from
q17 (on the drop), q18 (on bar 1) or q13 (both), which the Mix presets do not otherwise use.
"""
import sys

# Sources too heavy to run a second time a frame (loops of 16-52 steps a pixel). Measured: see the README.
BACK_HEAVY = {"hopf", "gimbal", "tesseract", "julia"}

# ---------------------------------------------------------------- the slogan boards (back only; they set s from c)
_BOARD_COMMON = "    float2 bp = (c - float2(0.012 * sin(q11 * 0.31), 0.007 * sin(q11 * 0.23))) / (1.0 + 0.02 * q1);\n"

BOARDS = {
    # big teletext double-height blocks: the line sampled on a grid of mosaic cells half as wide as they are tall, with
    # the gaps showing, on a blue band, in the teletext colours (a new colour on each drop)
    "board_ttx": dict(label="Slogan: teletext", about="the approved line in big teletext double-height blocks on a blue band",
                      origin="slogan boards", needs=["slogans"], code=_BOARD_COMMON + """    float2 tp = bp / float2(0.94, 0.30);
    float tin = step(abs(tp.x), 0.5) * step(abs(tp.y), 0.5);
    float2 tg = (tp + float2(0.5, 0.5)) * float2(66.0, 11.0);
    float2 tq = (floor(tg) + float2(0.5, 0.5)) / float2(66.0, 11.0) - float2(0.5, 0.5);
    float ton = step(0.42, bc_slogans(float2(tq.x, tq.y * 1.12), 0.0)) * tin;
    float2 tf = frac(tg);
    float tgap = step(0.10, tf.x) * step(0.07, tf.y);
    float tk = floor(q24 + q12 * 4.0);
    tk = tk - 4.0 * floor(tk / 4.0);
    float3 tink = tk < 0.5 ? float3(0.86, 0.86, 0.0) : (tk < 1.5 ? float3(0.0, 0.82, 0.82) : (tk < 2.5 ? float3(0.86, 0.86, 0.86) : float3(0.0, 0.84, 0.0)));
    float3 tband = float3(0.0, 0.0, 0.42) * tin * step(abs(tp.y), 0.47);
    s = lerp(tband, tink, ton * tgap);
    s += float3(0.0, 0.0, 0.20) * step(abs(abs(tp.y) - 0.53), 0.012) * step(abs(tp.x), 0.5);
"""),
    # a neon tube: the outline of the letters (where the blurred line crosses half), a white-hot core in a coloured
    # glass, a soft halo, on a dark brick wall; the tube hums with the hats (a few percent, on the letters only)
    "board_neon": dict(label="Slogan: neon", about="the approved line bent in neon tube on a dark brick wall, humming with the hats",
                       origin="slogan boards", needs=["slogans", "hsv"], code=_BOARD_COMMON + """    float2 np = bp / float2(0.90, 0.225);
    float2 nd = float2(0.0055, 0.022);
    float nb = bc_slogans(np, 0.0) * 0.2;
    nb += (bc_slogans(np + float2(nd.x, 0.0), 0.0) + bc_slogans(np - float2(nd.x, 0.0), 0.0)) * 0.15;
    nb += (bc_slogans(np + float2(0.0, nd.y), 0.0) + bc_slogans(np - float2(0.0, nd.y), 0.0)) * 0.15;
    nb += (bc_slogans(np + nd, 0.0) + bc_slogans(np - nd, 0.0)) * 0.1;
    float ntube = smoothstep(0.22, 0.04, abs(nb - 0.5));
    float3 nglass = bc_hsv(0.92 + 0.5 * frac(floor(q24 + q12 * 5.0) * 0.618), 0.85, 1.0);
    float nhum = 0.86 + 0.08 * q21 + 0.06 * sin(q11 * 120.0);
    float2 bw = (c + float2(0.0, 0.3)) / float2(0.075, 0.032);
    bw.x += 0.5 * step(0.5, frac(floor(bw.y) * 0.5));
    float2 bf = frac(bw);
    float brick = 0.020 * step(0.06, bf.x) * step(0.10, bf.y);
    s = float3(brick, brick * 0.8, brick * 0.75) + nglass * nb * 0.22;
    s = lerp(s, lerp(nglass, float3(1.0, 1.0, 1.0), 0.45 * ntube * ntube) * nhum, ntube);
"""),
    # knitted into a jumper: stitches (a V each) in bottle-green wool, the line in cream stitches, and a band of red
    # diamonds above and below it
    "board_knit": dict(label="Slogan: knit", about="the approved line knitted into a bottle-green jumper, cream stitches, red diamond bands",
                       origin="slogan boards", needs=["slogans"], code=_BOARD_COMMON + """    float2 kg = bp / float2(0.0105, 0.0125);
    float2 kc = (floor(kg) + float2(0.5, 0.5)) * float2(0.0105, 0.0125);
    float2 kf = frac(kg) - float2(0.5, 0.5);
    float kv = smoothstep(0.30, 0.06, abs(abs(kf.x) - (kf.y + 0.5) * 0.42)) * (0.75 + 0.25 * (0.5 - kf.y));
    float kt = step(0.40, bc_slogans(kc / float2(0.90, 0.24), 0.0)) * step(abs(kc.x), 0.45) * step(abs(kc.y), 0.12);
    float kr = floor((abs(kc.y) - 0.140) / 0.0125);
    float kx = floor(kg.x) - 8.0 * floor(floor(kg.x) / 8.0) - 3.5;
    float kband = step(0.0, kr) * step(kr, 3.0) * step(abs(abs(kx) + abs(kr - 1.5) - 2.0), 0.6);
    float3 kwool = float3(0.010, 0.050, 0.026);
    float3 kyarn = lerp(kwool, float3(0.80, 0.74, 0.58), kt);
    kyarn = lerp(kyarn, float3(0.62, 0.04, 0.05), kband * (1.0 - kt));
    s = kyarn * (0.35 + 0.65 * kv);
"""),
    # a vintage enamel sign: a rounded plate (blue, green or red, a new one on each drop) with a white inset line,
    # white letters, chips knocked out of its edge, four rivets and a glossy band
    "board_enamel": dict(label="Slogan: enamel sign", about="the approved line on a chipped enamel sign with rivets",
                         origin="slogan boards", needs=["slogans", "hash"], code=_BOARD_COMMON + """    float2 ep = bp / float2(0.98, 0.34);
    float2 eq = max(abs(ep) - float2(0.42, 0.36), float2(0.0, 0.0));
    float ed = length(eq) - 0.08;
    float eplate = step(ed, 0.0);
    float eline = step(abs(ed + 0.035), 0.007);
    float ec = step(0.84, bc_hash(floor(bp * 70.0))) * step(-0.05, ed) + step(0.93, bc_hash(floor(bp * 23.0) + float2(3.1, 7.7))) * step(-0.09, ed);
    float etxt = smoothstep(0.35, 0.6, bc_slogans(ep / float2(0.86, 0.62), 0.0)) * step(abs(ep.y), 0.30);
    float ek = floor(q24 + q12 * 3.0);
    ek = ek - 3.0 * floor(ek / 3.0);
    float3 ebase = ek < 0.5 ? float3(0.02, 0.09, 0.36) : (ek < 1.5 ? float3(0.01, 0.20, 0.10) : float3(0.34, 0.02, 0.02));
    float2 er = abs(ep) - float2(0.455, 0.40);
    float eriv = step(length(er), 0.022);
    float egloss = 0.07 * smoothstep(0.05, 0.0, abs(ep.y - 0.18 + 0.25 * ep.x));
    float3 e = lerp(ebase, float3(0.80, 0.80, 0.76), max(etxt, eline));
    e = lerp(e, float3(0.05, 0.045, 0.04), saturate(ec));
    e = lerp(e, float3(0.38, 0.37, 0.34), eriv);
    s = (e + float3(egloss, egloss, egloss)) * eplate;
"""),
    # chalk on a blackboard: slate, the line in grainy chalk on a slightly wobbly baseline, smudged, with the ghost of
    # an old line rubbed out above it
    "board_chalk": dict(label="Slogan: chalk", about="the approved line in grainy chalk on a smudged blackboard",
                        origin="slogan boards", needs=["slogans"], code=_BOARD_COMMON + """    float2 cp = bp / float2(0.88, 0.22);
    cp.y += 0.035 * sin(cp.x * 9.0 + q12 * 6.0);
    float cg = tex2D(sampler_noise_lq, bp * float2(6.0, 9.0)).x * 0.6 + tex2D(sampler_noise_lq, bp * float2(23.0, 31.0)).x * 0.4;
    float ct = bc_slogans(cp, 0.0) * smoothstep(0.30, 0.62, cg);
    float cs = bc_slogans(cp * float2(1.0, 0.9) + float2(0.0, 0.03), 0.0) * 0.06;
    float cr = bc_slogans((bp - float2(0.03, -0.20)) / float2(0.70, 0.16), 0.0) * 0.035 * cg;
    float3 slate = float3(0.016, 0.030, 0.024) * (0.75 + 0.5 * tex2D(sampler_noise_lq, bp * 1.5).x);
    s = slate + float3(0.85, 0.86, 0.82) * ct * 0.85 + float3(0.5, 0.52, 0.5) * (cs + cr);
"""),
}

# ---------------------------------------------------------------- BACK STYLE: how the layers are put together
# Each style has two pieces of comp code:
#   geo   before the folds: reads bkx_c0 (float2: the screen in the sources' c units, centred, no kick punch), uv and
#         the q-variables, and sets bkx_c (where on the back source this pixel shows), bkx_in (0..1: is the back shown
#         here; starts 1), bkx_need (0: no back needed here, so its source is not run; starts 1), bkx_fs (float2: a shift of the front, in
#         u units, when not swapped: the diptych centres the front in its own pane; starts 0) and bkx_opq (the
#         front's brightness from which the style shows none of the back: its source is not run there; starts 9)
#   mix   after the look: reads bf (float3: the front layer), bb (float3: the back layer, already masked by bkx_in and
#         dimmed by the colour and the amount), bkx_c0, bkx_in, and sets col (the two together) and bkx_w (0..1: how
#         much of this pixel is the back, for the complementary colour)
# Under a swap the layers trade places before mix: bf is the back source at full size, bb the front at the back's
# place. One statement a line, locals in their own block (as the parts).
_LUMA = "float3(0.30, 0.55, 0.15)"
BACKSTYLES = {
    "depth": dict(label="depth", about="the back smaller, slower, softened and dimmed, pulling away on the kick as the front punches in",
                  needs=["rot"], geo="""    float2 dp = bc_rot(bkx_c0, 0.05 * sin(q11 * 0.047 + q12 * 6.0));
    bkx_c = dp / (0.70 * (1.0 - 0.03 * q1)) + float2(0.06 * sin(q11 * 0.029 + q12 * 3.0), 0.035 * sin(q11 * 0.041));
    bkx_opq = 0.20;
""", mix="""    float fl = dot(bf, %(L)s);
    float k = smoothstep(0.025, 0.20, fl);
    float bl = dot(bb, %(L)s);
    float3 bd = lerp(bb, float3(bl, bl, bl), 0.30) * 0.50 * saturate(1.0 - 1.4 * dot(bkx_c0, bkx_c0));
    col = bf + bd * (1.0 - k);
    bkx_w = (1.0 - k) * step(0.004, bl);
""" % dict(L=_LUMA)),
    "window": dict(label="window", about="the front keyed out where it is dark, the back showing through its gaps, with a dark rim round the cut",
                   needs=[], geo="""    bkx_c = bkx_c0 * 0.94 + float2(0.03 * sin(q11 * 0.033), 0.02 * sin(q11 * 0.051));
    bkx_opq = 0.13;
""", mix="""    float fl = dot(bf, %(L)s);
    float k = smoothstep(0.07, 0.13, fl);
    float rim = smoothstep(0.012, 0.06, fl) * (1.0 - k);
    col = lerp(bb * 0.80 * (1.0 - 0.9 * rim), bf, k);
    bkx_w = 1.0 - k;
""" % dict(L=_LUMA)),
    "tv": dict(label="tv in the room", about="the back on an old telly in a lower corner of the scene (scanlines, glass glare, the red standby light); only the bright parts of the front pass in front of it",
               needs=[], geo="""    float2 tvc = float2(0.25 * sign(sin(q12 * 6.28 + 1.0)) + 0.02 * sin(q11 * 0.019), 0.07 + 0.012 * sin(q11 * 0.027));
    float2 tp = (bkx_c0 - tvc) / float2(0.19, 0.145);
    tp *= 1.0 + 0.06 * dot(tp, tp);
    float2 tq = max(abs(tp) - float2(0.82, 0.80), float2(0.0, 0.0));
    bkx_in = step(length(tq), 0.18);
    bkx_need = bkx_in;
    bkx_c = tp * float2(0.36, 0.27);
""", mix="""    float2 tvc = float2(0.25 * sign(sin(q12 * 6.28 + 1.0)) + 0.02 * sin(q11 * 0.019), 0.07 + 0.012 * sin(q11 * 0.027));
    float2 tp = (bkx_c0 - tvc) / float2(0.19, 0.145);
    float2 tb = max(abs(tp) - float2(1.04, 1.10), float2(0.0, 0.0));
    float cab = step(length(tb), 0.20);
    float2 tq = max(abs(tp * (1.0 + 0.06 * dot(tp, tp))) - float2(0.82, 0.80), float2(0.0, 0.0));
    float lip = smoothstep(0.30, 0.18, length(tq)) * (1.0 - bkx_in);
    float3 box = float3(0.034, 0.028, 0.022) * cab * (1.0 - 0.7 * lip) + float3(0.04, 0.034, 0.028) * cab * smoothstep(0.07, 0.0, abs(tp.y + 1.22));
    box += float3(0.55, 0.02, 0.01) * smoothstep(0.045, 0.02, length(tp - float2(0.98, 1.17)));
    float scan = 0.70 + 0.30 * sin(uv.y * texsize.y * 2.09);
    float glare = 0.06 * smoothstep(0.75, 0.0, length(tp - float2(-0.45, -0.45))) * bkx_in;
    float3 scr = bb * scan * (1.0 - 0.22 * dot(tp, tp)) + float3(glare, glare, glare * 1.1);
    float3 tv = lerp(box, scr, bkx_in);
    float k = smoothstep(0.30, 0.55, dot(bf, %(L)s)) * cab;
    col = lerp(bf * (1.0 - cab), bf, k) + tv * (1.0 - k);
    bkx_w = bkx_in * (1.0 - k);
""" % dict(L=_LUMA)),
    "silhouette": dict(label="silhouette", about="the front as a dark cut-out with a thin rim of light, over the back lit bright",
                       needs=[], geo="""    bkx_c = bkx_c0 / (1.0 + 0.05 * sin(q11 * 0.11)) + float2(0.02 * sin(q11 * 0.07), 0.01 * sin(q11 * 0.05));
    bkx_opq = 0.15;
""", mix="""    float fl = dot(bf, %(L)s);
    float k = smoothstep(0.05, 0.15, fl);
    float glow = 0.045 * saturate(1.0 - 2.2 * dot(bkx_c0, bkx_c0));
    float3 lit = bb * 0.92 + float3(glow, glow * 0.8, glow * 1.2);
    float rim = k * (1.0 - k) * 4.0;
    col = lit * (1.0 - k) + bf * 0.05 * k + float3(0.30, 0.27, 0.24) * rim * 0.6;
    bkx_w = 1.0 - k;
""" % dict(L=_LUMA)),
    "wallpaper": dict(label="wallpaper", about="the back tiled small, a half-drop repeat crawling slowly, woven like fabric",
                      needs=[], geo="""    float2 wg = (bkx_c0 + float2(q11 * 0.007, q11 * 0.004)) / float2(0.20, 0.1125);
    wg.x += 0.5 * step(0.5, frac(floor(wg.y) * 0.5));
    bkx_c = (frac(wg) - float2(0.5, 0.5)) * float2(1.0, 0.5625);
    bkx_opq = 0.20;
""", mix="""    float weave = 0.80 + 0.20 * sin(uv.x * texsize.x * 0.55) * sin(uv.y * texsize.y * 0.55);
    float k = smoothstep(0.03, 0.20, dot(bf, %(L)s));
    col = bf + bb * 0.42 * weave * (1.0 - k);
    bkx_w = 1.0 - k;
""" % dict(L=_LUMA)),
    "double": dict(label="double exposure", about="the two screened together like two exposures on one frame, the back drifting and turning on its own",
                   needs=["rot"], geo="""    bkx_c = bc_rot(bkx_c0, 0.08 * sin(q11 * 0.037)) * (0.90 + 0.04 * sin(q11 * 0.023)) + float2(0.07 * sin(q11 * 0.043), 0.04 * cos(q11 * 0.031));
""", mix="""    float3 b2 = saturate(bb * 0.46);
    col = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - saturate(bf)) * (float3(1.0, 1.0, 1.0) - b2);
    bkx_w = saturate(dot(b2, %(L)s) / max(dot(col, %(L)s), 0.001));
""" % dict(L=_LUMA)),
    "peek": dict(label="peek", about="the back only through tears on the snare, glitch cells on the hats, a ring running out on each capped flash and a slash on the drop",
                 needs=["hash"], geo="""    bkx_c = bkx_c0 * 0.97 + float2(0.015 * sin(q11 * 0.7), 0.0);
    float tear = step(abs(uv.y - frac(q27 * 7.31 + 0.13)), 0.04 * q19) + step(abs(uv.y - frac(q27 * 3.77 + 0.61)), 0.022 * q19);
    float2 gc = floor(uv * float2(26.0, 15.0));
    float gl = step(0.93, bc_hash(gc + float2(floor(q28) * 1.37, floor(q28) * 0.71))) * step(0.3, q21);
    float2 hp = float2(frac(q5 * 3.17) - 0.5, (frac(q5 * 7.73) - 0.5) * 0.5);
    float hit = step(abs(length(bkx_c0 - hp) - 0.05 - 0.30 * (1.0 - q9)), 0.008 + 0.03 * q9) * step(0.05, q9);
    float slash = step(abs(uv.x - frac(q24 * 0.618 + 0.2) + 0.06 * (uv.y - 0.5)), 0.12 * q23 * q23);
    bkx_in = saturate(tear + gl + hit + slash);
    bkx_need = bkx_in;
""", mix="""    col = lerp(bf, bb * 0.80, bkx_in);
    bkx_w = bkx_in;
"""),
    "diptych": dict(label="diptych", about="split screen, the front centred in its pane and the back in the other, the split jumping to a new place on every beat",
                    needs=["mx_beat"], geo="""    float sp = 0.5 + 0.13 * sin(mx_beat() * 2.39996);
    bkx_in = step(sp, uv.x);
    bkx_need = bkx_in;
    bkx_c = (bkx_c0 - float2(sp * 0.5 * aspect.x, 0.0)) / 0.56;
    bkx_fs = float2(0.5 - sp * 0.5, 0.0);
""", mix="""    float sp = 0.5 + 0.13 * sin(mx_beat() * 2.39996);
    float bar = smoothstep(0.0035, 0.0015, abs(uv.x - sp));
    col = lerp(bf, bb * 0.90, bkx_in) * (1.0 - bar) + float3(0.36, 0.28, 0.10) * bar;
    bkx_w = bkx_in;
"""),
    "giant": dict(label="giant", about="the back huge, dim and turning slowly behind everything, a colossus over the scene",
                  needs=["rot"], geo="""    bkx_c = bc_rot(bkx_c0, q11 * 0.006 + q12 * 6.28) / 2.3 + float2(0.05 * sin(q11 * 0.013), 0.03 * sin(q11 * 0.017));
    bkx_opq = 0.20;
""", mix="""    float k = smoothstep(0.025, 0.20, dot(bf, %(L)s));
    col = bf + bb * 0.36 * (1.0 - k);
    bkx_w = (1.0 - k) * step(0.004, dot(bb, %(L)s));
""" % dict(L=_LUMA)),
}

# ---------------------------------------------------------------- BACK SWAP and BACK COLOUR: data, no code of their own
BACKSWAPS = {
    "still": dict(label="still", about="the layers stay where they are"),
    "drop": dict(label="on the drop", about="front and back trade places on each drop (an iris wipe from the middle)"),
    "phrase": dict(label="on bar 1", about="front and back trade places on bar 1 of each phrase (while the beat is heard)"),
    "both": dict(label="drop + bar 1", about="trade places on each drop and on bar 1 of each phrase"),
}
BACKPALS = {
    "same": dict(label="same", about="the back in the palette's colours, as the front"),
    "dark": dict(label="darker", about="the back at half brightness"),
    "complement": dict(label="complementary", about="the back's colours turned round the grey axis (the opposite hue, the same brightness)"),
    "faded": dict(label="faded", about="the back washed out, nearly grey, like a photo on the wall"),
}


# ---------------------------------------------------------------- code generation (mixer.py calls these)
def _m():
    return sys.modules["mixer"]


def _chain(var, names, table):
    """An if-chain of code over `names` of `table` tested against var (index in the whole table); code from key."""
    return _m()._chain(var, names, table)


def _sub(key, names):
    """The styles' geo or mix code as a table (every style, so the indices are the same as in --list)."""
    return {n: dict(code=BACKSTYLES[n][key]) for n in BACKSTYLES}


def back_table():
    """BACK, in --list order: none, the boards, then every source not in BACK_HEAVY."""
    M = _m()
    t = {"none": dict(label="none", about="no back layer: the scene as it always was", origin="none", code="")}
    t.update(BOARDS)
    for n, p in M.SOURCES.items():
        if n not in BACK_HEAVY and n not in t:
            t[n] = p
    return t


def parts_for(backs, styles):
    """The parts whose helpers the comp shader needs (for mixer._needs)."""
    M = _m()
    return [M.BACKS[n] for n in backs if n != "none"] + [dict(needs=BACKSTYLES[n].get("needs", [])) for n in styles]


DECL = """    float2 bkx_c0 = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 bkx_c = bkx_c0;
    float bkx_in = 1.0;
    float bkx_need = 1.0;
    float bkx_flag = 0.0;
    float bkx_fin = 1.0;
    float bkx_w = 0.0;
    float bkx_opq = 9.0;
    float2 bkx_fs = float2(0.0, 0.0);
"""


def pre(styles):
    """After `float2 u = u0;`, before the folds: the style's geometry, the swap's wipe and (where swapped) the front's
    new place. Needs bkx_src, bkx_sty, bkx_par, bkx_prog declared."""
    M = _m()
    return DECL + "    if (bkx_src > 0.5)\n    {\n" + M._indent(_chain("bkx_sty", styles, _sub("geo", styles)) + """float bkx_pr = 1.0 - (1.0 - bkx_prog) * (1.0 - bkx_prog);
bkx_flag = lerp(1.0 - bkx_par, bkx_par, step(length(bkx_c0), bkx_pr * 0.62));
if (bkx_flag > 0.5)
{
    u = bkx_c / aspect.xy + float2(0.5, 0.5);
    bkx_fin = bkx_in * step(abs(u.x - 0.5), 0.5) * step(abs(u.y - 0.5), 0.5);
}
else
{
    u += bkx_fs;
}
""") + "    }\n"


def mix(backs, styles):
    """After the look (and bright): the back source where it is needed, the swap of roles, the colour and the amount,
    then the style's mix into col. Needs bkx_src, bkx_sty, bkx_bpal, bkx_amt, bkx_par, bkx_prog."""
    M = _m()
    inner = """float3 bkx_s = float3(0.0, 0.0, 0.0);
if (max(bkx_need * step(dot(col, float3(0.30, 0.55, 0.15)), bkx_opq), bkx_flag) > 0.5)
{
    float2 c = lerp(bkx_c, (u0 - float2(0.5, 0.5)) * aspect.xy, bkx_flag);
    float3 s = float3(0.0, 0.0, 0.0);
""" + M._indent(_chain("bkx_src", [n for n in backs if n != "none"], M.BACKS)) + """    bkx_s = s;
}
float3 bf = lerp(col, bkx_s, bkx_flag);
float3 bb = lerp(bkx_s * bkx_in, col * bkx_fin, bkx_flag);
float bkx_bl = dot(bb, float3(0.299, 0.587, 0.114));
bb = lerp(bb, float3(bkx_bl, bkx_bl, bkx_bl) * float3(0.92, 0.95, 1.05), 0.8 * step(2.5, bkx_bpal)) * (1.0 - 0.3 * step(2.5, bkx_bpal));
bb *= (0.55 + 0.45 * bkx_amt) * (1.0 - 0.5 * step(0.5, bkx_bpal) * step(bkx_bpal, 1.5));
""" + _chain("bkx_sty", styles, _sub("mix", styles)) + """float bkx_r = length(bkx_c0) - (1.0 - (1.0 - bkx_prog) * (1.0 - bkx_prog)) * 0.62;
col *= 1.0 - 0.8 * smoothstep(0.008, 0.0, abs(bkx_r)) * step(bkx_prog, 0.995);
"""
    return "    if (bkx_src > 0.5)\n    {\n" + M._indent(inner) + "    }\n"


POST = """    if (bkx_w * step(1.5, bkx_bpal) * step(bkx_bpal, 2.5) > 0.001)
    {
        float bkx_l = dot(col, float3(0.299, 0.587, 0.114));
        float3 bkx_cc = max(float3(bkx_l, bkx_l, bkx_l) * 2.0 - col, float3(0.0, 0.0, 0.0));
        bkx_cc *= min(1.0, bkx_l / max(dot(bkx_cc, float3(0.299, 0.587, 0.114)), 0.0001));
        col = lerp(col, bkx_cc, saturate(bkx_w));
    }
"""

# the lab's decode of q13 and q16 (see the docstring); bkx_look and bkx_pal replace q13 and q16 in the look and palette
LAB_DECODE = """    float bkx_look = q13 - 64.0 * floor(q13 / 64.0);
    float bkx_src = floor(q13 / 64.0) - 256.0 * floor(q13 / 16384.0);
    float bkx_ws = floor(q13 / 16384.0);
    float bkx_par = floor(bkx_ws / 256.0);
    float bkx_prog = (bkx_ws - 256.0 * bkx_par) / 255.0;
    float bkx_pal = q16 - 64.0 * floor(q16 / 64.0);
    float bkx_rest = floor(q16 / 64.0);
    float bkx_sty = bkx_rest - 16.0 * floor(bkx_rest / 16.0);
    float bkx_bpal = floor(bkx_rest / 16.0) - 4.0 * floor(bkx_rest / 64.0);
    float bkx_amt = floor(bkx_rest / 256.0) / 7.0;
"""

# per frame in the lab: the swap's state (see the docstring)
LAB_INIT = ["bkt=-100; bkpar=0; bkq24=-1;"]
LAB_FRAME = [
    "bkm=bcx15; bkdrop=above(q24,bkq24+0.5)*above(bkq24,-0.5); bkq24=q24; bkph=bt_phrasepulse*above(bt_lock,0.4);",
    "bktrig=above(bkdrop*(equal(bkm,1)+equal(bkm,3))+bkph*(equal(bkm,2)+equal(bkm,3))+equal(bkm,0)*bkpar,0.5)*above(time-bkt,2.0)*above(bcx12,0.5);",
    "bkpar=if(bktrig,1-bkpar,bkpar); bkt=if(bktrig,time,bkt); bkprog=min(1,max(0,(time-bkt)/1.6));",
    "q13=bcx4+64*bcx12+16384*(bkpar*256+floor(bkprog*255)); q16=bcx8+64*(bcx13+16*(bcx14+4*(bcx15+4*bcx16)));",
]

# per frame in a Mix preset: q17 swaps on the drop, q18 on bar 1, q13 on both (each: swapped x 256 + progress)
MIX_INIT = ["bkt1=-100; bkp1=0; bkt2=-100; bkp2=0; bkt3=-100; bkp3=0; bkq24=-1;"]
MIX_FRAME = [
    "bkdrop=above(q24,bkq24+0.5)*above(bkq24,-0.5); bkq24=q24; bkph=bt_phrasepulse*above(bt_lock,0.4);",
    "bkg1=bkdrop*above(time-bkt1,2); bkp1=if(bkg1,1-bkp1,bkp1); bkt1=if(bkg1,time,bkt1);",
    "bkg2=bkph*above(time-bkt2,2); bkp2=if(bkg2,1-bkp2,bkp2); bkt2=if(bkg2,time,bkt2);",
    "bkg3=above(bkdrop+bkph,0.5)*above(time-bkt3,2); bkp3=if(bkg3,1-bkp3,bkp3); bkt3=if(bkg3,time,bkt3);",
    "q17=bkp1*256+floor(min(1,(time-bkt1)/1.6)*255); q18=bkp2*256+floor(min(1,(time-bkt2)/1.6)*255); q13=bkp3*256+floor(min(1,(time-bkt3)/1.6)*255);",
]
MIX_SWAP_Q = {"still": None, "drop": "q17", "phrase": "q18", "both": "q13"}


def mix_decode(sc):
    """A Mix scene's choices as constants (the swap's state from MIX_SWAP_Q)."""
    M = _m()
    q = MIX_SWAP_Q[sc.get("backswap", "still")]
    ws = q if q else "255.0"
    return """    float bkx_src = %d.0;
    float bkx_sty = %d.0;
    float bkx_bpal = %d.0;
    float bkx_amt = 1.0;
    float bkx_ws = %s;
    float bkx_par = floor(bkx_ws / 256.0);
    float bkx_prog = (bkx_ws - 256.0 * bkx_par) / 255.0;
""" % (list(M.BACKS).index(sc["back"]), list(BACKSTYLES).index(sc["backstyle"]), list(BACKPALS).index(sc["backpal"]), ws)


def check():
    """The back's own contract: one statement a line, no lab q read by a board or style, the names it may set."""
    M = _m()
    problems = []
    for n, p in BOARDS.items():
        for ln, line in M.split_statements(p["code"]):
            problems.append("board %r line %d runs on to the next line: %s" % (n, ln, line[:80]))
        for q in M.LAB_QS:
            if __import__("re").search(r"\b%s\b" % q, p["code"]):
                problems.append("board %r reads %s, which belongs to the lab" % (n, q))
        own = M.samplers(M._needs([p]) + p["code"])[0] - M.ENGINE_SAMPLERS
        if len(own) > 2:
            problems.append("board %r uses %d textures of its own" % (n, len(own)))
        if n in M.SOURCES:
            problems.append("board %r has the name of a source" % n)
    for n, p in BACKSTYLES.items():
        for key in ("geo", "mix"):
            for ln, line in M.split_statements(p[key]):
                problems.append("back style %r, %s line %d runs on to the next line: %s" % (n, key, ln, line[:80]))
    if len(BACKSTYLES) > 16 or len(BACKPALS) > 4 or len(BACKSWAPS) > 4:
        problems.append("at most 16 back styles, 4 back colours and 4 swaps (q16 packs them)")
    if problems:
        raise SystemExit("the back layer breaks its contract:\n  " + "\n  ".join(problems))


BACKDROP = dict(back_table=back_table, parts_for=parts_for, pre=pre, mix=mix, post=POST, lab_decode=LAB_DECODE,
                lab_init=LAB_INIT, lab_frame=LAB_FRAME, mix_init=MIX_INIT, mix_frame=MIX_FRAME, mix_decode=mix_decode,
                check=check, heavy=BACK_HEAVY)

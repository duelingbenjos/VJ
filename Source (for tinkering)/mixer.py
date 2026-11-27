"""The Mixer: Bog Couture presets put together from interchangeable parts (27 Nov 2026, after the second test:
"lets start with 2" - pictures and treatments as separate pieces, so the winners can be cross-pollinated
without hand-building every combination).

A preset made here is a list of SCENES. Each scene is four choices:

    SOURCE   what is drawn: the Puca animals, an Errortext page, a Celtic symbol, the slogan, ...
    MOTION   what happens to the last frame underneath it: nothing, trails, a tunnel, a melt, ...
    GEOMS    how the finished picture is folded or torn on the way to the screen: kaleidoscope, mirror, tape, ...
    LOOK     how it is shown: clean, the Causeway LED wall, teletext blocks, the barn cam's night vision, ...

The source and motion run in the warp shader and leave their picture in the feedback buffer; the geoms and the
look run in the comp shader and read that picture back (as many times as they like, for free). So any source
works under any treatment, and a fix to a part fixes every preset that uses it.

Scenes change like Vol. 7 (build_presets6.modes): every `every` capped flashes and on every drop, blending over
0.9 s. Only the scenes on screen are computed (each sits in its own `if`), so a preset of six scenes costs
no more than one.

Adding a part: put an entry in SOURCES / MOTIONS / GEOMS / LOOKS. Code is plain HLSL using
    warp parts:  c (centred screen position: x -0.5..0.5 scaled by aspect, y down), s (float3: the source's
                 picture, set by a SOURCE, read by a MOTION), col (float3: the MOTION's result)
    comp parts:  u (float2: where on the buffer to read, 0..1; GEOMS change it), col (float3: set by the LOOK)
and the shared q-variables (build_presets.py header). "needs" names the shared helper code a part calls.

Run:  python3 mixer.py                 builds every preset in MIXES into the pack
      python3 mixer.py "Mix Grid"      builds the grid presets (one per source, a scene per look) for contact sheets
      python3 mixer.py --list          the parts, a line per slot (--list-json: with label, about, origin, requires)
      python3 mixer.py --lab-all DIR   the Mixer Lab as several presets plus lab.json (what Bog Couture.app uses)
      python3 mixer.py --lab-check     fails if a lab preset would use more texture units than the GPU has
      python3 mixer.py --groups-json   mixer_groups.txt and mixer_sets.txt, resolved against the parts
      python3 mixer.py --group-presets one preset per group, into "Mixer groups" (or BOG_OUT)
More parts go in mixer_parts/*.py (see _load_parts below and mixer_parts/_example.txt).
"""
import os
import re
import sys
from build_presets import H_ROT, H_HASH, H_HSV, COMP_POST, H_SLOGANS, write_preset
from build_presets3 import sdf_fn
from build_presets5 import H_TTX
from build_presets6 import modes, MODEW, C0
from photo_beasts import H_BEAST
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE

# ---------------------------------------------------------------- shared helper code, included once each
NEEDS = {
    "rot": H_ROT,
    "hash": H_HASH,
    "hsv": H_HSV,
    "beast": H_BEAST,
    "ttx": H_TTX[len(H_HASH):],          # H_TTX carries its own copy of H_HASH; "ttx" always pulls in "hash" first
    "celtic": sdf_fn("celtic"),
    "slogans": H_SLOGANS,
    "tape": H_TAPE,
}
NEED_DEPS = {"ttx": ["hash"]}
assert H_TTX.startswith(H_HASH)

# ---------------------------------------------------------------- SOURCES (warp): set float3 s from c
SOURCES = {
    # one photographed animal, big, a new one every fourth snare; its own tones in a drop-shifted ink, a
    # glowing rim, and a ring running out from it on each kick
    "puca": dict(label="Puca beasts", about="a photographed animal, big, a new one every fourth snare, with a ring on each kick",
                 origin="109 Causeway Puca, 41 Puca Stampede", needs=["beast", "hsv"], code="""    float pk = floor(q20 / 4.0) + floor(q12 * 16.0);
    pk = pk - 16.0 * floor(pk / 16.0);
    float2 pp = c / (0.50 + 0.04 * q1);
    float pd = bc_bsdf(pp, pk);
    float pt = bc_btone(pp, pk);
    float3 pink = bc_hsv(q11 * 0.03 + q24 * 0.21 + floor(q10 / 8.0) * 0.13, 0.85, 1.0);
    s = lerp(pink * 0.30, lerp(pink, float3(1.0, 1.0, 1.0), 0.45), step(0.55, pt)) * step(0.5, pd);
    s += pink * 0.9 * smoothstep(0.07, 0.0, abs(pd - 0.47));
    s += pink.zxy * q1 * smoothstep(0.012, 0.0, abs(length(c) - 0.55 * (1.0 - q1)));
"""),
    # an Errortext page filling the screen; a new page on each drop
    "errortext": dict(label="Errortext page", about="a teletext page filling the screen, a new page on each drop",
                      origin="53 Errortext P100", needs=["ttx"], code="""    float epg = floor(q24 + q12 * 6.0);
    epg = epg - 6.0 * floor(epg / 6.0);
    s = bc_page(float2(c.x * 0.94 + 0.5, c.y / 0.5625 * 0.94 + 0.5), epg, epg, 99.0);
"""),
    # a Celtic symbol (one of the seven), turning, pumping on the kick; a new one every eighth flash
    "celtic": dict(label="Celtic symbol", about="one of seven Celtic symbols, turning and pumping on the kick",
                   origin="61 Knotwork Deck", needs=["celtic", "rot", "hsv"], code="""    float ck = floor(q10 / 8.0) + floor(q12 * 7.0);
    ck = ck - 7.0 * floor(ck / 7.0);
    float csd = bc_celtic(bc_rot(c, q11 * 0.4) / (0.42 * (1.0 + 0.15 * q1)), ck);
    float3 cink = bc_hsv(q11 * 0.05 + q24 * 0.3, 0.85, 1.0);
    s = cink * (smoothstep(0.47, 0.53, csd) + 0.7 * smoothstep(0.04, 0.0, abs(csd - 0.36)));
"""),
    # the one slogan of this visit (one per visit, from SLOGANS.txt), big across the middle
    "slogan": dict(label="Slogan", about="the one slogan of this visit, big across the middle", origin="32 Slogan Stack",
                   needs=["slogans", "hsv"], code="""    float sw = bc_slogans(c / float2(0.92, 0.20 * (1.0 + 0.12 * q1)), 0.0);
    s = bc_hsv(q11 * 0.04 + q24 * 0.27, 0.6, 1.0) * sw;
"""),
}

# ---------------------------------------------------------------- MOTIONS (warp): set float3 col from s and the last frame
PREV = "    float3 prev = tex2D(sampler_main, fc / aspect.xy + float2(0.5, 0.5)).xyz;\n"
MOTIONS = {
    "none": dict(label="none", about="just the source, no feedback", needs=[], code="    col = s;\n"),
    # the last frame a little smaller and turned, fading: trails behind anything that moves
    "trails": dict(label="trails", about="the last frame a little smaller and turned, fading: trails", needs=["rot"], code="""    float2 fc = bc_rot(c, 0.006 + 0.02 * q1) * (0.985 - 0.01 * q1);
""" + PREV + """    col = max(s, prev * 0.88);
"""),
    # the picture pours away into the middle, turning and shifting colour: a wormhole of copies
    "tunnel": dict(label="tunnel", about="the picture pours into the middle, turning and shifting colour",
                   origin="36 Slogan Wormhole", needs=["rot"], code="""    float2 fc = bc_rot(c, 0.03 + 0.03 * q1) * (1.06 + 0.04 * q1 + 0.05 * q23);
""" + PREV + """    prev = lerp(prev, prev.yzx, 0.08) * 0.94;
    col = max(s, prev);
"""),
    # the last frame dripping down and wobbling: the picture melts
    "melt": dict(label="melt", about="the last frame drips down and wobbles", origin="27 Everything Melts", needs=["hash"], code="""    float mw = sin(c.x * 23.0 + q11 * 1.3) * 0.5 + sin(c.x * 51.0 - q11 * 2.1) * 0.5;
    float2 fc = c + float2(0.004 * sin(c.y * 17.0 + q11), -0.004 - 0.006 * mw * mw - 0.012 * q1);
""" + PREV + """    col = max(s, prev * 0.95);
"""),
}

def _u(code):
    """A shared snippet written for uv, made to read the scene's own u instead."""
    return re.sub(r"\buv\b", "u", code)


# ---------------------------------------------------------------- GEOMS (comp): change u, the place the look reads from
GEOMS = {
    # folded six ways, the folds turning on the kick and drifting slowly across the picture (so a picture in the
    # middle fills the screen rather than shrinking to a rosette)
    "kaleido": dict(label="kaleido", about="folded six ways, turning on the kick", origin="09 Handbag Kaleidoscope", needs=[], code="""    float2 kc = (u - float2(0.5, 0.5)) * aspect.xy;
    float kr = length(kc);
    float ka = atan2(kc.y, kc.x) + q11 * 0.1 + q1 * 0.15;
    float kseg = 1.0471976;
    ka = abs(ka - kseg * floor(ka / kseg) - kseg * 0.5);
    u = (float2(cos(ka), sin(ka)) * kr * 0.42 + float2(0.16 * sin(q11 * 0.21), 0.09 * cos(q11 * 0.27))) / aspect.xy + float2(0.5, 0.5);
"""),
    # left half mirrored onto the right
    "mirror": dict(label="mirror", about="the left half mirrored onto the right", origin="31 Mirror Beasts", needs=[],
                   code="    u.x = 0.5 - abs(u.x - 0.5);\n"),
    # Rewind's worn tape: tracking noise on the snare, the tear on the drop (tape_drop.py). Pair with the "tape" post.
    "tape": dict(label="tape tear", about="worn tape: tracking noise on the snare, the tear on the drop", origin="84 Rewind",
                 needs=["tape"], code=_u(TAPE_UV) + "    u = tuv;\n", lab=(_u(TAPE_UV), "    u = tuv;\n")),
}

# ---------------------------------------------------------------- LOOKS (comp): set float3 col from the buffer at u
LOOKS = {
    # the picture as it is: colour split on the kick and a glow
    "clean": dict(label="clean", about="the picture as it is, colour split on the kick and a glow", needs=[], code=_u(COMP_POST.replace("GLOW", "0.5")).replace("    float3 col;\n", "")),
    # the Causeway LED wall: a hexagon grid of round LEDs, each showing the picture at its centre
    "hexled": dict(label="hex LED wall", about="the Causeway LED wall: round LEDs on a hexagon grid",
                   origin="17 Giants Causeway Soundsystem", needs=[], code="""    float2 hp = (u - float2(0.5, 0.5)) * aspect.xy * 78.0;
    float2 hr = float2(1.0, 1.7320508);
    float2 ha = hp - hr * floor(hp / hr) - hr * 0.5;
    float2 hb = hp - hr * 0.5 - hr * floor((hp - hr * 0.5) / hr) - hr * 0.5;
    float2 hg = lerp(hb, ha, step(dot(ha, ha), dot(hb, hb)));
    float2 hcu = (hp - hg) / 78.0 / aspect.xy + float2(0.5, 0.5);
    float3 led = tex2D(sampler_main, hcu).xyz;
    col = led * smoothstep(0.46, 0.30, length(hg)) * (1.25 + 0.3 * q1) + GetBlur2(u) * 0.25;
"""),
    # teletext blocks: the picture in chunky mosaic cells, eight colours, with the gaps showing
    "teletext": dict(label="teletext", about="chunky mosaic cells in eight colours, gaps showing", origin="54 Errortext Wall",
                     needs=[], code="""    float2 tg = u * float2(80.0, 75.0);
    float2 tcu = (floor(tg) + float2(0.5, 0.5)) / float2(80.0, 75.0);
    float3 tsrc = tex2D(sampler_main, tcu).xyz + GetBlur1(tcu) * 0.3;
    float2 tf = frac(tg);
    col = step(float3(0.35, 0.35, 0.35), tsrc) * step(0.08, tf.x) * step(0.06, tf.y);
"""),
    # the barn cam: green phosphor night vision, grain, scanlines, blooming on the kick
    "nightvis": dict(label="night vision", about="the barn cam: green phosphor, grain, scanlines", origin="90 Owl Cam",
                     needs=["hash"], code="""    float3 nsrc = tex2D(sampler_main, u).xyz + GetBlur1(u) * 0.4;
    float nl = dot(nsrc, float3(0.35, 0.5, 0.15)) * (1.0 + 0.5 * q1);
    float nn = bc_hash(floor(u * texsize.xy * 0.5) + float2(floor(q11 * 30.0), 0.0));
    nl = nl * (0.82 + 0.3 * nn) * (0.9 + 0.1 * sin(u.y * texsize.y * 1.5));
    col = float3(0.25, 1.0, 0.35) * nl + float3(0.04, 0.10, 0.04) * GetBlur2(u).y;
"""),
}

# ---------------------------------------------------------------- POSTS (comp): after the look, on col
POSTS = {
    # needs the "tape" geom in the same scene (requires: turned on with it in the lab, groups and saved mixes)
    "tape": dict(label="tape", about="tape colour slip, tracking noise and dropouts, night grade", origin="84 Rewind",
                 requires=dict(geoms=["tape"]), needs=["tape"], code=_u(TAPE_POST) + NIGHT_GRADE),
    "night": dict(label="night grade", about="crushes the blacks", origin="84 Rewind", needs=[], code=NIGHT_GRADE),
}

# ---------------------------------------------------------------- PALETTES (comp): after the look, before the posts
# A palette is data: colour stops (dark to bright) for a gradient map of the look's brightness, so the posts' tape
# noise and dropouts stay neutral. stops: 3-8 RGB triples, evenly spaced from black (0) to white (1); steps=True for
# hard bands instead of a blend; keep: how much of the look's own colour is kept on top (0 none); mix: how much of the
# mapped picture is used (1 all). Every palette must not raise brightness anywhere (check_palette, below): each stop
# may be no brighter than its place on the scale, so the bright colours sit at the top only, and the darkest is near
# black. "original" (first, and the default) changes nothing and adds no code.
PALETTES = {
    "original": dict(label="original", about="the look's own colours", stops=None),
    "mono": dict(label="mono", about="black to white", keep=0.0, stops=[(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)]),
    "causeway": dict(label="Causeway", about="deep blue, cyan and magenta, the LED wall at night", origin="17 Giants Causeway Soundsystem",
                     stops=[(0.0, 0.0, 0.03), (0.04, 0.08, 0.50), (0.0, 0.62, 0.85), (1.0, 0.42, 0.92)]),
    "tapeblue": dict(label="tape blue", about="Rewind's cool VHS blue", origin="84 Rewind",
                     stops=[(0.0, 0.002, 0.02), (0.07, 0.15, 0.34), (0.42, 0.60, 0.84), (0.88, 0.94, 1.0)]),
    "nightgreen": dict(label="night green", about="the owl cam's green phosphor", origin="90 Owl Cam",
                       stops=[(0.0, 0.006, 0.0), (0.03, 0.33, 0.07), (0.55, 1.0, 0.58)]),
    "amber": dict(label="amber CRT", about="an old amber monitor", origin="30 HUD Ceili",
                  stops=[(0.006, 0.002, 0.0), (0.44, 0.19, 0.0), (1.0, 0.78, 0.34)]),
    "hypercolour": dict(label="hypercolour", about="heat map: black, purple, red, orange, yellow", origin="102 Aran Hypercolour",
                        stops=[(0.0, 0.0, 0.0), (0.34, 0.0, 0.55), (0.85, 0.04, 0.10), (1.0, 0.50, 0.0), (1.0, 0.95, 0.40)]),
    "teletext": dict(label="teletext", about="hard steps through the eight teletext colours", origin="54 Errortext Wall", steps=True,
                     keep=0.0, stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.8, 0.0, 0.0), (0.75, 0.0, 0.75), (0.0, 0.8, 0.0),
                                      (0.0, 0.8, 0.8), (0.85, 0.85, 0.0), (0.87, 0.87, 0.87)]),
    "acid": dict(label="acid", about="black, hot pink and acid green", origin="26 Neo-Rave Ceili",
                 stops=[(0.0, 0.0, 0.0), (0.50, 0.0, 0.30), (1.0, 0.14, 0.60), (0.70, 1.0, 0.14)]),
    "kilkenny": dict(label="Kilkenny", about="black and amber, the county colours", origin="44 N17 Night Drive",
                     stops=[(0.0, 0.0, 0.0), (0.06, 0.03, 0.0), (0.62, 0.38, 0.0), (1.0, 0.70, 0.08)]),
    "closedown": dict(label="closedown", about="washed-out grey-blue, the end of the night's telly", origin="80 Closedown",
                      stops=[(0.003, 0.003, 0.008), (0.24, 0.27, 0.33), (0.60, 0.64, 0.70)]),
    "blood": dict(label="blood", about="black, deep red, white", origin="28 Saint of the Bog",
                  stops=[(0.0, 0.0, 0.0), (0.44, 0.0, 0.02), (0.90, 0.07, 0.06), (1.0, 0.95, 0.92)]),
}
PALETTE_KEEP = 0.15      # a little of the look's own colour on top of the gradient (judged on screenshots)


def _luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def palette_code(name):
    """The comp code of a palette: maps col's brightness through its stops. "" for original."""
    pal = PALETTES[name]
    st = pal.get("stops")
    if not st:
        return ""
    f3 = lambda c: "float3(%.3f, %.3f, %.3f)" % tuple(c)
    n = len(st)
    keep, mix = pal.get("keep", PALETTE_KEEP), pal.get("mix", 1.0)
    out = "    float bcpl = dot(col, float3(0.299, 0.587, 0.114));\n"
    if pal.get("steps"):
        out += "    float bcpt = min(floor(saturate(bcpl) * %d.0), %d.0);\n    float3 bcpg = %s;\n" % (n, n - 1, f3(st[0]))
        for k in range(1, n):
            out += "    bcpg = lerp(bcpg, %s, step(%d.5, bcpt));\n" % (f3(st[k]), k - 1)
    else:
        out += "    float bcpt = saturate(bcpl) * %d.0;\n    float3 bcpg = lerp(%s, %s, saturate(bcpt));\n" % (n - 1, f3(st[0]), f3(st[1]))
        for k in range(2, n):
            out += "    bcpg = lerp(bcpg, %s, saturate(bcpt - %d.0));\n" % (f3(st[k]), k - 1)
    out += "    col = lerp(col, bcpg + (col - float3(bcpl, bcpl, bcpl)) * %.2f, %.2f);\n" % (keep, mix)
    return out


def check_palette(name):
    """Fails if a palette would make any brightness brighter (the flash rule: the picture's mean brightness after a
    palette is never above before), or its darkest colour is not near black."""
    pal = PALETTES[name]
    st = pal.get("stops")
    if not st:
        return
    n = len(st)
    if not 2 <= n <= 8:
        raise SystemExit("palette %r: 2 to 8 stops" % name)
    if _luma(st[0]) > 0.02:
        raise SystemExit("palette %r: the darkest stop must be near black (brightness %.3f)" % (name, _luma(st[0])))
    mix = pal.get("mix", 1.0)
    for i in range(513):
        t = i / 512.0
        if pal.get("steps"):
            g = st[min(int(t * n), n - 1)]
        else:
            x = t * (n - 1)
            k = min(int(x), n - 2)
            g = [a + (b - a) * (x - k) for a, b in zip(st[k], st[k + 1])]
        out = (1 - mix) * t + mix * _luma(g)        # the kept colour adds no brightness (its brightness is 0)
        if out > t + 0.004:
            raise SystemExit("palette %r makes brightness %.3f into %.3f: a stop is too bright for its place" % (name, t, out))


# ---------------------------------------------------------------- more parts: every mixer_parts/*.py, in name order
# A parts file defines any of SOURCES, MOTIONS, GEOMS, LOOKS, POSTS, PALETTES, NEEDS, NEED_DEPS (dicts, same shapes as above).
# Its entries are added after the ones in this file. A name may only be used once per slot, across all the files.
# Besides needs/code (and lab, for a geom that must set something up in the lab even when off), a part may carry:
#   label  the short name shown in the app (default: the key)
#   about  one line: what it looks like
#   origin the pack preset(s) it was taken from
def _load_parts():
    """A parts file may `from mixer import PREV, _u, ...` (everything defined above this point)."""
    import importlib.util, sys
    sys.modules.setdefault("mixer", sys.modules[__name__])
    d =os.path.join(os.path.dirname(os.path.abspath(__file__)), "mixer_parts")
    if not os.path.isdir(d):
        return
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("mixer_parts_" + fn[:-3], os.path.join(d, fn))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for tname, table in (("NEEDS", NEEDS), ("NEED_DEPS", NEED_DEPS), ("SOURCES", SOURCES), ("MOTIONS", MOTIONS),
                             ("GEOMS", GEOMS), ("LOOKS", LOOKS), ("POSTS", POSTS), ("PALETTES", PALETTES)):
            for k, v in getattr(mod, tname, {}).items():
                if k in table and table[k] is not v and table[k] != v:
                    raise SystemExit("mixer_parts/%s: %s %r is already defined" % (fn, tname, k))
                table[k] = v


_load_parts()
assert list(PALETTES)[0] == "original"
for _p in PALETTES:
    check_palette(_p)


# ---------------------------------------------------------------- putting a preset together
def scene(source, motion="none", geoms=(), look="clean", posts=(), palette="original"):
    return dict(source=source, motion=motion, geoms=list(geoms), look=look, posts=list(posts), palette=palette)


def _needs(parts):
    order = []
    for p in parts:
        for n in p["needs"]:
            for d in NEED_DEPS.get(n, []) + [n]:
                if d not in order:
                    order.append(d)
    return "".join(NEEDS[n] for n in order)


def build(scenes, punch=0.05, vig=0.5):
    """Warp and comp shader for a list of scenes (see scene())."""
    n = len(scenes)
    wparts = [p for sc in scenes for p in (SOURCES[sc["source"]], MOTIONS[sc["motion"]])]
    cparts = [p for sc in scenes for p in [GEOMS[g] for g in sc["geoms"]] + [LOOKS[sc["look"]]] + [POSTS[q] for q in sc["posts"]]]
    weight = (lambda k: "m%d" % k) if n > 1 else (lambda k: "1.0")
    warp = _needs(wparts) + "shader_body\n{\n" + C0 + (MODEW(n) if n > 1 else "") + "    float3 acc = float3(0.0, 0.0, 0.0);\n"
    for k, sc in enumerate(scenes):
        body = "    float3 s = float3(0.0, 0.0, 0.0);\n    float3 col = s;\n" + SOURCES[sc["source"]]["code"] + MOTIONS[sc["motion"]]["code"]
        warp += _block(weight(k), body, n)
    warp += "    ret = acc;\n}\n"
    comp = _needs(cparts) + "shader_body\n{\n" + (MODEW(n) if n > 1 else "") + \
        "    float2 u0 = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);\n" % punch + \
        "    float3 acc = float3(0.0, 0.0, 0.0);\n"
    for k, sc in enumerate(scenes):
        body = "    float2 u = u0;\n    float3 col = float3(0.0, 0.0, 0.0);\n" + "".join(GEOMS[g]["code"] for g in sc["geoms"]) + \
            LOOKS[sc["look"]]["code"] + palette_code(sc.get("palette", "original")) + "".join(POSTS[q]["code"] for q in sc["posts"])
        comp += _block(weight(k), body, n)
    comp += """    float2 vc = (uv - float2(0.5, 0.5)) * aspect.xy;
    float3 col = acc * (1.0 - %.2f * dot(vc, vc));
    ret = col;
}
""" % vig
    return warp, comp


def _block(w, body, n):
    body = "\n".join("    " + l if l.strip() else l for l in body.rstrip("\n").split("\n")) + "\n"
    if n == 1:
        return "    {\n" + body + "        acc += col;\n    }\n"
    return "    if (%s > 0.001)\n    {\n%s        acc += %s * col;\n    }\n" % (w, body, w)


# ---------------------------------------------------------------- the presets
MIXES = []      # (name, scenes, every)


def mix(name, scenes, every=12):
    MIXES.append((name, scenes, every))


# The grid: one preset per source, one scene per treatment, for contact sheets to choose from.
# Not for the pack (BOG_OUT is set by the test tools; built only when asked for by name).
GRID = [("clean", "none", [], []), ("clean", "trails", [], []), ("clean", "tunnel", [], []), ("clean", "melt", [], []),
        ("hexled", "none", [], []), ("teletext", "none", [], []), ("nightvis", "trails", [], []), ("clean", "none", ["kaleido"], []),
        ("clean", "trails", ["tape"], ["tape"])]
for _s in SOURCES:
    for _a in range(0, len(GRID), 6):      # modes.sh tiles up to 6 scenes, so the grid comes in pages
        _page = GRID[_a:_a + 6]
        mix("Mix Grid - %s %d" % (_s, _a // 6 + 1), [scene(_s, m, g, lk, po) for lk, m, g, po in _page])

# The tester: one preset per source holding every treatment in GRID as a scene, changing every six flashes (about
# every 3-6 s) and on every drop. "Try the Mixer.command" at the pack root builds these into "Mixer test" and opens them.
for _s in SOURCES:
    mix("Mix Test - %s" % _s, [scene(_s, m, g, lk, po) for lk, m, g, po in GRID], every=6)

PRESETS = []     # the shape the mactest tools expect: (name, fn, finish, nmodes, every, init, frame)
for _name, _scenes, _every in MIXES:
    PRESETS.append((_name, (lambda sc=_scenes: build(sc)), "light", len(_scenes), _every, [], []))


def main(only=None):
    paths = []
    for name, fn, finish, nmodes, every, init, frame in PRESETS:
        if only and not any(o in name for o in only):
            continue
        if not only and name.startswith(("Mix Grid", "Mix Test")):
            continue
        warp, comp = fn()
        mi, mf = modes(nmodes, every) if nmodes > 1 else ([], [])
        paths.append(write_preset(name, warp, comp, frame_extra=mf + frame, init_extra=mi + init, finish=finish))
    return paths


# ---------------------------------------------------------------- the Mixer Lab (Bog Couture.app, "Source (for tinkering)/app")
# One preset holding every part, each in its own `if`, with the choice made by the app through the patched libprojectM's
# external inputs bcx1..bcx16 (per-frame variables): bcx2 source, bcx3 motion, bcx4 look (indices in --list order),
# bcx5 geoms and bcx6 posts (bit k = the k-th in --list order, for the first 24), bcx9 and bcx10 the same for geoms and
# posts 25-48 (in q14 and q15, which only multi-scene presets use), bcx8 the palette (in q16, likewise), bcx7 = 1 for
# a frame fires the drop. Every lab preset holds every palette (they are a few lines of maths each). Nothing reloads
# when a slot changes, so changes are instant and the motion's trails carry over. bcx1 is 1 while the lab is on.
# (A shader's q-variables are 32-bit floats: 24 bits each is all they hold exactly.)
LAB_FRAME = ["q31=bcx2; q32=bcx3; q13=bcx4; q17=bcx5; q18=bcx6; q14=bcx9; q15=bcx10; q16=bcx8; dpend=max(dpend,above(bcx7,0.5));"]
LAB_HIGH = {"q17": "q14", "q18": "q15"}
LAB_MAX_TOGGLES = 48


def _bit(q, k):
    if k >= 24:
        q, k = LAB_HIGH[q], k - 24
    return "frac(floor(%s / %d.0 + 0.001) * 0.5) > 0.25" % (q, 2 ** k)


def _chain(q, names, table, pre=""):
    """An if-chain over the parts `names` of `table`, each tested against its index in the whole table (--list order),
    so a lab preset holding only some of the parts still answers to the same bcx values."""
    idx = list(table)
    out = ""
    for k, n in enumerate(names):
        code = "\n".join("        " + l.strip() if l.strip() else l for l in table[n]["code"].rstrip("\n").split("\n"))
        out += "    %sif (abs(%s - %d.0) < 0.5)\n    {\n%s\n    }\n" % ("" if k == 0 else "else ", q, idx.index(n), code)
    return out


def build_lab(punch=0.05, vig=0.5, S=None, M=None, G=None, L=None, P=None):
    """The lab preset's shaders. With no lists: every part (--lab). Otherwise only the named parts (--lab-all)."""
    S, M, G, L, P = [list(t) if x is None else list(x) for x, t in
                     ((S, SOURCES), (M, MOTIONS), (G, GEOMS), (L, LOOKS), (P, POSTS))]
    gi, pi = list(GEOMS), list(POSTS)
    warp = _needs([SOURCES[n] for n in S] + [MOTIONS[n] for n in M]) + "shader_body\n{\n" + C0 + \
        "    float3 s = float3(0.0, 0.0, 0.0);\n" + _chain("q31", S, SOURCES) + \
        "    float3 col = s;\n" + _chain("q32", M, MOTIONS) + "    ret = col;\n}\n"
    comp = _needs([GEOMS[n] for n in G] + [LOOKS[n] for n in L] + [POSTS[n] for n in P]) + "shader_body\n{\n" + \
        "    float2 u = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);\n" % punch
    for g in G:
        pre, on = GEOMS[g].get("lab", ("", GEOMS[g]["code"]))
        comp += pre + "    if (%s)\n    {\n%s    }\n" % (_bit("q17", gi.index(g)), on)
    comp += "    float3 col = float3(0.0, 0.0, 0.0);\n" + _chain("q13", L, LOOKS)
    pals = [n for n in PALETTES if n != "original"]
    if pals:
        comp += "    if (q16 > 0.5)\n    {\n" + "\n".join("    " + l if l.strip() else l for l in
                                                     _chain("q16", pals, {n: dict(code=palette_code(n)) for n in PALETTES}).rstrip("\n").split("\n")) + "\n    }\n"
    for q in P:
        comp += "    if (%s)\n    {\n%s    }\n" % (_bit("q18", pi.index(q)), POSTS[q]["code"])
    comp += """    float2 vc = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(vc, vc);
    ret = col;
}
""" % vig
    return warp, comp


def _text(name, warp, comp, frame=(), init=()):
    """The .milk text of a preset, without touching the pack."""
    import tempfile, build_presets
    with tempfile.TemporaryDirectory() as d:
        old = build_presets.OUT
        build_presets.OUT = d
        try:
            path = write_preset(name, warp, comp, frame_extra=list(frame), init_extra=list(init), finish="light")
        finally:
            build_presets.OUT = old
        return open(path, newline="").read()


def parse_combo(args):
    """source=puca motion=tunnel geoms=kaleido,tape look=hexled posts=tape palette=amber  ->  scene()"""
    kv = dict(a.split("=", 1) for a in args if "=" in a)
    sp = lambda v: [x for x in (v or "").split(",") if x]
    return scene(kv.get("source", list(SOURCES)[0]), kv.get("motion", "none"), sp(kv.get("geoms")), kv.get("look", "clean"),
                 sp(kv.get("posts")), kv.get("palette", "original"))


SAVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_mixes.txt")
HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
SLOTS = (("sources", SOURCES), ("motions", MOTIONS), ("geoms", GEOMS), ("looks", LOOKS), ("posts", POSTS), ("palettes", PALETTES))


# ---------------------------------------------------------------- texture units (the sampler budget)
# A fragment shader may use at most GL_MAX_TEXTURE_IMAGE_UNITS samplers: 16 on the Radeon Pro 5500M (measured 27 Nov
# 2026) and on Apple silicon. projectM binds one unit per distinct sampler_<name> (and texsize_<name>) the shader
# mentions, "main" always, plus blur1..N for GetBlurN. A shader over the budget fails to link and projectM silently
# shows a blank default instead, so every lab preset and group preset is counted before it is written.
SAMPLER_BUDGET = int(os.environ.get("BOG_SAMPLER_BUDGET") or 16)
LAB_MAX_SOURCES = int(os.environ.get("BOG_LAB_SOURCES") or 8)     # sources per lab preset (compile time grows with each)


def _strip_comments(t):
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", t, flags=re.S))


def samplers(text):
    """(names, blur level) of the samplers a shader's text makes projectM bind, as MilkdropShader.cpp finds them."""
    t = _strip_comments(text)
    names = {"main"}
    for m in re.finditer(r"\b(?:sampler|texsize)_([A-Za-z0-9_]+)", t):
        if m.group(1) != "state":
            names.add(m.group(1))
    blur = [int(b) for b in re.findall(r"GetBlur([123])", t)]
    for n in list(names):
        if n.lower() in ("blur1", "blur2", "blur3"):
            blur.append(int(n[-1]))
            names.discard(n)
    return names, max(blur + [0])


def units(*sets):
    """Texture units used by the union of some (names, blur) pairs."""
    names = set().union(*[n for n, b in sets]) if sets else {"main"}
    return len(names | {"main"}) + max([b for n, b in sets] + [0])


def _shaders(milk):
    """The warp and comp shader text of a .milk file's text."""
    out = {}
    for w in ("warp", "comp"):
        out[w] = "\n".join(l.split("=`", 1)[1] for l in milk.replace("\r\n", "\n").split("\n") if re.match(w + r"_\d+=`", l))
    return out["warp"], out["comp"]


def check_budget(milk, what):
    """Fails if either shader of a preset's text would use more texture units than the budget. Returns (warp, comp)."""
    w, c = _shaders(milk)
    uw, uc = units(samplers(w)), units(samplers(c))
    if max(uw, uc) > SAMPLER_BUDGET:
        raise SystemExit("%s: over the sampler budget (warp %d, comp %d texture units; the budget is %d). Names: warp %s, "
                         "comp %s" % (what, uw, uc, SAMPLER_BUDGET, sorted(samplers(w)[0]), sorted(samplers(c)[0])))
    return uw, uc


def _part_samplers(table, n):
    p = table[n]
    return samplers(_needs([p]) + p["code"] + "".join(p.get("lab", ())))


# ---------------------------------------------------------------- the lab, split to scale (--lab-all)
# One preset cannot hold every part once there are many: each part's textures need texture units and every part adds to
# the shader the driver has to compile. So the lab is a set of presets. Each holds:
#   - a run of sources, as many (in --list order) as fit the warp budget together with every motion, at most
#     LAB_MAX_SOURCES of them;
#   - every motion (if the motions alone outgrow the budget they are split into banks the same way);
#   - every geom, look and post (split into banks only if they outgrow the comp budget: the parts that use nothing but
#     the main picture and blur go in every bank, the ones with their own textures are shared out).
# Switching treatments inside a lab preset is instant (bcx inputs, as before); a source in another lab preset costs one
# preset load. The app reads lab.json to find which preset holds a combination.
def _banks(parts, budget, what):
    """Split [(table, name)] into banks, each under the budget. Parts with no textures of their own go in every bank."""
    ps = [(t, n, _part_samplers(t, n)) for t, n in parts]
    if units(*[x for t, n, x in ps]) <= budget:
        return [[(t, n) for t, n, x in ps]]
    free = [(t, n, x) for t, n, x in ps if not (x[0] - {"main"})]
    banks = []
    for t, n, x in ps:
        if not (x[0] - {"main"}):
            continue
        for b in banks:
            if units(*[y for _, _, y in free + b + [(t, n, x)]]) <= budget:
                b.append((t, n, x))
                break
        else:
            if units(*[y for _, _, y in free + [(t, n, x)]]) > budget:
                raise SystemExit("%s %r alone is over the sampler budget (%d units)" % (what, n, units(x)))
            banks.append([(t, n, x)])
    order = {(id(t), n): k for k, (t, n, x) in enumerate(ps)}
    return [[(t, n) for t, n, x in sorted(free + b, key=lambda e: order[(id(e[0]), e[1])])] for b in banks]


def lab_plan():
    """The lab presets: a list of dicts with the part names each holds, slot by slot."""
    for slot, table in (("geoms", GEOMS), ("posts", POSTS)):
        if len(table) > LAB_MAX_TOGGLES:
            raise SystemExit("%d %s: the lab can switch at most %d" % (len(table), slot, LAB_MAX_TOGGLES))
    base_w, base_c = (samplers(x) for x in _shaders(_text("base", "shader_body\n{\n    float3 col = float3(0.0, 0.0, 0.0);\n    ret = col;\n}\n",
                                                             "shader_body\n{\n    float3 col = float3(0.0, 0.0, 0.0);\n    ret = col;\n}\n", frame=LAB_FRAME)))
    mbanks = _banks([(MOTIONS, m) for m in MOTIONS], SAMPLER_BUDGET - units(base_w) + 1, "motion")
    cbanks = _banks([(GEOMS, g) for g in GEOMS] + [(LOOKS, l) for l in LOOKS] + [(POSTS, p) for p in POSTS],
                    SAMPLER_BUDGET - units(base_c) + 1, "comp part")
    plan = []
    for mb in mbanks:
        mset = [base_w] + [_part_samplers(t, n) for t, n in mb]
        runs, run = [], []
        for src in SOURCES:
            x = _part_samplers(SOURCES, src)
            if units(*(mset + [x])) > SAMPLER_BUDGET:
                raise SystemExit("source %r is over the sampler budget with the motions (%d units)" % (src, units(*(mset + [x]))))
            if run and (len(run) >= LAB_MAX_SOURCES or units(*(mset + [_part_samplers(SOURCES, r) for r in run] + [x])) > SAMPLER_BUDGET):
                runs.append(run)
                run = []
            run.append(src)
        runs.append(run)
        for run in runs:
            for cb in cbanks:
                plan.append(dict(sources=run, motions=[n for t, n in mb], palettes=list(PALETTES),
                                 geoms=[n for t, n in cb if t is GEOMS], looks=[n for t, n in cb if t is LOOKS],
                                 posts=[n for t, n in cb if t is POSTS]))
    return plan


def lab_presets():
    """[(file name, .milk text, plan entry)] for every lab preset, each checked against the budget."""
    out = []
    for k, e in enumerate(lab_plan(), 1):
        w, c = build_lab(S=e["sources"], M=e["motions"], G=e["geoms"], L=e["looks"], P=e["posts"])
        name = "Mixer Lab %02d" % k
        milk = _text(name, w, c, frame=LAB_FRAME)
        e["warp_units"], e["comp_units"] = check_budget(milk, name + " (" + ", ".join(e["sources"]) + ")")
        e["file"] = "lab_%02d.milk" % k
        e["bytes"] = len(milk)
        out.append((e["file"], milk, e))
    return out


def parts_info():
    """Every part, slot by slot, in --list order: name, label, about, origin, requires (the app's view of mixer.py)."""
    out = {slot: [dict(name=n, label=table[n].get("label", n), about=table[n].get("about", ""),
                       origin=table[n].get("origin", ""), requires=table[n].get("requires", {})) for n in table]
           for slot, table in SLOTS}
    for e in out["palettes"]:
        e["stops"] = [list(c) for c in PALETTES[e["name"]].get("stops") or []]
        e["steps"] = bool(PALETTES[e["name"]].get("steps"))
    return out


def _inputs():
    """The files the lab is made from (this file, the builders it imports, mixer_parts/*.py), with their mtimes."""
    files = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and os.path.abspath(f).startswith(HERE + os.sep) and f.endswith(".py"):
            files.add(os.path.abspath(f))
    files.add(os.path.abspath(__file__))
    return [dict(path=f, mtime_ns=str(os.stat(f).st_mtime_ns)) for f in sorted(files)]


def _parts_files():
    d = os.path.join(HERE, "mixer_parts")
    return sorted(f for f in os.listdir(d) if f.endswith(".py") and not f.startswith("_")) if os.path.isdir(d) else []


def _write_if_changed(path, text):
    try:
        with open(path, newline="") as fh:
            if fh.read() == text:
                return False
    except OSError:
        pass
    tmp = path + ".%d.tmp" % os.getpid()
    with open(tmp, "w", newline="") as fh:
        fh.write(text)
    os.replace(tmp, path)
    return True


def lab_all(d):
    """Writes every lab preset and lab.json into d (only the files that changed), and removes old ones."""
    import json
    os.makedirs(d, exist_ok=True)
    labs = lab_presets()
    changed = sum(_write_if_changed(os.path.join(d, f), milk) for f, milk, e in labs)
    keep = {f for f, milk, e in labs}
    for f in os.listdir(d):
        if f.startswith("lab_") and f.endswith(".milk") and f not in keep:
            os.remove(os.path.join(d, f))
    manifest = dict(format=2, budget=SAMPLER_BUDGET, mixer=os.path.abspath(__file__), slots=parts_info(),
                    labs=[e for f, milk, e in labs], inputs=_inputs(), parts_dir=os.path.join(HERE, "mixer_parts"),
                    parts_files=_parts_files())
    _write_if_changed(os.path.join(d, "lab.json"), json.dumps(manifest, indent=1) + "\n")
    return labs, changed


# ---------------------------------------------------------------- groups and named sets (mixer_groups.txt, mixer_sets.txt)
# A GROUP is a name and, per slot, the parts allowed in it (an OR), e.g.
#     Night tape: motion=trails,melt look=nightvis folds=+tape posts=tape
#     Dark anything: source=* motion=tunnel,melt look=*,!teletext
# Slots: source, motion, look (pick one of the allowed), folds (or geoms) and posts (each listed part may be on or
# off, +name is always on, an unlisted one is always off, "folds=" is all off). A slot left out is filled from the
# other active groups (see pick()). * is every part, glob patterns match part names (gabba*), !name or !glob leaves
# parts out. Patterns are matched against the parts there are now, so new parts join a wildcard by themselves.
# A NAMED SET is a name and the groups active together, with its own auto-cycle seconds:
#     Beasts at night: Beasts + Night tape  auto=8
# The app and --group-presets both use these functions (the app through --groups-json).
GROUPS_FILE = os.path.join(HERE, "mixer_groups.txt")
SETS_FILE = os.path.join(HERE, "mixer_sets.txt")
GROUP_SLOTS = {"source": "sources", "sources": "sources", "motion": "motions", "motions": "motions", "look": "looks",
               "looks": "looks", "folds": "geoms", "fold": "geoms", "geoms": "geoms", "geom": "geoms", "posts": "posts",
               "post": "posts", "palette": "palettes", "palettes": "palettes"}
PICK_ONE = ("sources", "motions", "looks", "palettes")
TOGGLES = ("geoms", "posts")


def _resolve(slot, value, problems, where):
    import fnmatch
    table = dict(SLOTS)[slot]
    names = list(table)
    labels = {table[n].get("label", n).lower(): n for n in names}
    inc, exc, always = set(), set(), set()
    toks = [t.strip() for t in value.split(",") if t.strip()]
    for t in toks:
        neg = t.startswith("!")
        plus = t.startswith("+")
        pat = t.lstrip("!+").strip().lower()
        hit = {n for n in names if fnmatch.fnmatchcase(n.lower(), pat)}
        if pat in labels:
            hit.add(labels[pat])
        if not hit and not any(ch in pat for ch in "*?["):
            problems.append("%s: no %s called %r" % (where, slot[:-1], pat))
        if neg:
            exc |= hit
        else:
            inc |= hit
            if plus:
                if slot in PICK_ONE:
                    problems.append("%s: + only means something for folds and posts" % where)
                always |= hit
    if toks and all(t.startswith("!") for t in toks):
        inc = set(names)                       # only exclusions: everything but those
    allowed = [n for n in names if n in inc and n not in exc]
    out = dict(raw=value.strip(), any=value.strip() == "*", allowed=allowed)
    if slot in TOGGLES:
        out["always"] = [n for n in allowed if n in always]
    return out


def _slot_spans(rest):
    """'motion=a,b look = c' -> [('motion', 'a,b'), ('look', 'c')] (values may contain spaces after commas)."""
    ks = list(re.finditer(r"([A-Za-z]+)\s*=", rest))
    return [(m.group(1), rest[m.end():ks[i + 1].start() if i + 1 < len(ks) else len(rest)].strip()) for i, m in enumerate(ks)]


def parse_groups(text):
    """The groups in a mixer_groups.txt text, resolved against the parts there are now, and the problems found."""
    groups, problems, seen = [], [], set()
    for ln, line in enumerate(text.split("\n"), 1):
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        if ":" not in body:
            problems.append("mixer_groups.txt line %d: no ':' after the group's name" % ln)
            continue
        name, rest = (x.strip() for x in body.split(":", 1))
        where = "group %r (line %d)" % (name, ln)
        if name.lower() in seen:
            problems.append("%s: there is already a group of that name" % where)
        seen.add(name.lower())
        slots = {}
        if rest.strip() and not _slot_spans(rest):
            problems.append("%s: expected slot=parts" % where)
        for k, v in _slot_spans(rest):
            slot = GROUP_SLOTS.get(k.lower())
            if not slot:
                problems.append("%s: unknown slot %r (source, motion, look, palette, folds, posts)" % (where, k))
                continue
            slots[slot] = _resolve(slot, v, problems, where)
        groups.append(dict(name=name, line=ln, text=line.rstrip("\r"), slots=slots))
    return groups, problems


def parse_sets(text, groups):
    """The named sets in a mixer_sets.txt text: name, the groups (by name, + between them) and auto=<seconds>/off."""
    sets, problems = [], []
    byname = {g["name"].lower(): g["name"] for g in groups}
    for ln, line in enumerate(text.split("\n"), 1):
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        if ":" not in body:
            problems.append("mixer_sets.txt line %d: no ':' after the set's name" % ln)
            continue
        name, rest = (x.strip() for x in body.split(":", 1))
        auto = None
        m = re.search(r"\bauto\s*=\s*(\S+)\s*$", rest)
        if m:
            v = m.group(1).lower()
            auto = 0.0 if v in ("off", "0", "no") else float(v) if re.match(r"^\d+(\.\d+)?$", v) else None
            if auto is None:
                problems.append("set %r (line %d): auto= wants seconds or off" % (name, ln))
            rest = rest[:m.start()]
        names, missing = [], []
        for g in (x.strip() for x in rest.split("+")):
            if not g:
                continue
            (names if g.lower() in byname else missing).append(byname.get(g.lower(), g))
        for g in missing:
            problems.append("set %r (line %d): no group called %r" % (name, ln, g))
        sets.append(dict(name=name, line=ln, text=line.rstrip("\r"), groups=names, missing=missing, auto=auto))
    return sets, problems


def load_groups():
    """(groups, sets, problems) from mixer_groups.txt and mixer_sets.txt (missing files = none)."""
    read = lambda f: open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    groups, p1 = parse_groups(read(GROUPS_FILE))
    sets, p2 = parse_sets(read(SETS_FILE), groups)
    return groups, sets, p1 + p2


def _toggle_p(n, grouped):
    """Chance of each optional fold or post being on: about one on at a time (the app uses the same rule)."""
    return 0.0 if n == 0 else min(0.5 if grouped else 0.25, 1.0 / n)


def requires_fix(combo):
    """Turns on what the parts that are on need (the tape post needs the tape geom)."""
    for slot in TOGGLES:
        for n in list(combo[slot]):
            for rslot, rnames in dict(SLOTS)[slot][n].get("requires", {}).items():
                for r in rnames:
                    if r in dict(SLOTS)[rslot] and r not in combo[rslot]:
                        combo[rslot].append(r)
    for slot in TOGGLES:
        combo[slot] = [n for n in dict(SLOTS)[slot] if n in combo[slot]]
    return combo


def pick(groups, active, current, rng):
    """One combination by the set rule (the app does the same):
      1. choose one active group at random;
      2. every slot it specifies is drawn from it;
      3. a slot it leaves out is drawn from the union of the other active groups that specify that slot;
      4. a slot no active group specifies stays as it is (with no group active at all: drawn from everything, except
         the palette, which stays: colours change only when a group asks for it).
    Returns (combo, the group's index or None). combo = dict(sources=name, motions=name, looks=name, palettes=name,
    geoms=[..], posts=[..])."""
    combo = dict(current, geoms=list(current["geoms"]), posts=list(current["posts"]))
    combo.setdefault("palettes", "original")
    g = rng.choice(active) if active else None
    for slot, table in SLOTS:
        if g is None:
            if slot == "palettes":
                continue
            spec, grouped = dict(allowed=list(table), always=[]), False
        elif slot in groups[g]["slots"]:
            spec, grouped = groups[g]["slots"][slot], True
        else:
            others = [groups[o]["slots"][slot] for o in active if o != g and slot in groups[o]["slots"]]
            if not others:
                continue
            allowed = set().union(*[set(o["allowed"]) for o in others])
            spec = dict(allowed=[n for n in table if n in allowed],
                        always=[n for n in table if any(n in o.get("always", []) for o in others)])
            grouped = True
        if slot in PICK_ONE:
            if spec["allowed"]:
                combo[slot] = rng.choice(spec["allowed"])
        else:
            maybe = [n for n in spec["allowed"] if n not in spec.get("always", [])]
            p = _toggle_p(len(maybe), grouped)
            on = set(spec.get("always", [])) | {n for n in maybe if rng.random() < p}
            combo[slot] = [n for n in table if n in on]
    return requires_fix(combo), g


def _key(c):
    return (c["sources"], c["motions"], c["looks"], c.get("palettes", "original"), tuple(c["geoms"]), tuple(c["posts"]))


def group_presets(only=None):
    """One preset per group (into BOG_OUT, or "Mixer groups" at the pack root): up to eight combinations drawn from the
    group alone by pick(), seeded by the group's name, as scenes that change like the Mix presets. A slot the group
    leaves out stays as the first draw (seeded, from everything) left it."""
    import random, zlib, build_presets
    groups, sets, problems = load_groups()
    for p in problems:
        print("warning:", p, file=sys.stderr)
    build_presets.OUT = os.environ.get("BOG_OUT") or os.path.join(PACK_ROOT, "Mixer groups")
    paths = []
    for gi, g in enumerate(groups):
        if only and not any(o.lower() in g["name"].lower() for o in only):
            continue
        rng = random.Random(zlib.crc32(g["name"].encode("utf-8")))
        state, _ = pick(groups, [], dict(sources=None, motions=None, looks=None, palettes="original", geoms=[], posts=[]), rng)
        scenes, keys = [], set()
        for attempt in range(60):
            if len(scenes) >= 8:
                break
            c, _ = pick(groups, [gi], state, rng)
            state = c
            if _key(c) in keys:
                continue
            sc = scene(c["sources"], c["motions"], c["geoms"], c["looks"], c["posts"], c["palettes"])
            w, cc = build(scenes + [sc])
            n = len(scenes) + 1
            mi, mf = modes(n, 12) if n > 1 else ([], [])
            try:
                check_budget(_text("x", w, cc, frame=mf, init=mi), "group %r" % g["name"])
            except SystemExit as e:
                if not scenes:
                    raise
                print("warning: %s: leaving out %s (%s)" % (g["name"], "/".join(_key(c)[:4]), e), file=sys.stderr)
                continue
            scenes.append(sc)
            keys.add(_key(c))
        w, cc = build(scenes)
        mi, mf = modes(len(scenes), 12) if len(scenes) > 1 else ([], [])
        name = "Group - " + re.sub(r'[\\/:*?"<>|]', "_", g["name"])
        paths.append(write_preset(name, w, cc, frame_extra=mf, init_extra=mi, finish="light"))
    return paths


def groups_json():
    import json
    groups, sets, problems = load_groups()
    return json.dumps(dict(format=1, groups_file=GROUPS_FILE, sets_file=SETS_FILE, groups=groups, sets=sets,
                           problems=problems), indent=1) + "\n"


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["--list"]:            # the parts, one line per slot, in the order the lab's indices use
        for slot, table in SLOTS:
            print(slot, " ".join(table))
    elif a[:1] == ["--list-json"]:     # the same with each part's label, about, origin and requires, as JSON
        import json
        print(json.dumps(dict(format=1, slots=parts_info()), indent=1))
    elif a[:1] == ["--emit"]:          # one combination as a preset, printed
        sc = parse_combo(a[1:])
        w, c = build([sc])
        pal = "" if sc["palette"] == "original" else " " + sc["palette"]
        sys.stdout.write(_text("Mix - %s %s %s%s" % (sc["source"], sc["motion"], sc["look"], pal), w, c))
    elif a[:1] == ["--lab"]:           # the single lab preset holding every part, printed (the (player) app uses it)
        w, c = build_lab()
        milk = _text("Mixer Lab", w, c, frame=LAB_FRAME)
        try:
            check_budget(milk, "the single lab preset (--lab)")
        except SystemExit as e:
            print("warning: %s. Use --lab-all." % e, file=sys.stderr)
        sys.stdout.write(milk)
    elif a[:1] == ["--lab-all"]:       # the lab as several presets plus lab.json, into a folder (the app's lab)
        d = a[1] if len(a) > 1 else os.environ.get("BOG_OUT")
        if not d:
            raise SystemExit("usage: mixer.py --lab-all <folder>   (or BOG_OUT=<folder>)")
        labs, changed = lab_all(d)
        for f, milk, e in labs:
            print("%s  warp %2d / comp %2d units  %6d bytes  %s" % (f, e["warp_units"], e["comp_units"], e["bytes"], ", ".join(e["sources"])))
        print("%d lab presets (%d rewritten) in %s; the budget is %d texture units" % (len(labs), changed, d, SAMPLER_BUDGET))
    elif a[:1] == ["--lab-check"]:     # counts the texture units of every lab preset; fails if one is over the budget
        labs = lab_presets()
        w = max(e["warp_units"] for f, m, e in labs)
        c = max(e["comp_units"] for f, m, e in labs)
        print("OK: %d lab presets, at most %d (warp) and %d (comp) of %d texture units" % (len(labs), w, c, SAMPLER_BUDGET))
    elif a[:1] == ["--groups-json"]:   # mixer_groups.txt and mixer_sets.txt, resolved against the parts, as JSON
        sys.stdout.write(groups_json())
    elif a[:1] == ["--group-presets"]: # one preset per group (or the named ones), into BOG_OUT or "Mixer groups"
        for p in group_presets(a[1:] or None):
            print(p)
    elif a[:1] == ["--saved"]:         # the mixes saved in the lab (saved_mixes.txt) as presets, into BOG_OUT or "Mixer saved"
        import build_presets
        out = os.environ.get("BOG_OUT") or os.path.join(os.path.dirname(SAVED), "..", "Mixer saved")
        build_presets.OUT = out
        for i, line in enumerate(l for l in open(SAVED) if l.strip() and not l.startswith("#")):
            sc = parse_combo(line.split())
            w, c = build([sc])
            pal = "" if sc["palette"] == "original" else " " + sc["palette"]
            print(write_preset("Mix %02d - %s %s %s%s" % (i + 1, sc["source"], sc["motion"], sc["look"], pal), w, c, finish="light"))
    else:
        for p in main(a or None):
            print(p)

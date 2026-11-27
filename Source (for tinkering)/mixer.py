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
"""
import os
import re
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
    "puca": dict(needs=["beast", "hsv"], code="""    float pk = floor(q20 / 4.0) + floor(q12 * 16.0);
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
    "errortext": dict(needs=["ttx"], code="""    float epg = floor(q24 + q12 * 6.0);
    epg = epg - 6.0 * floor(epg / 6.0);
    s = bc_page(float2(c.x * 0.94 + 0.5, c.y / 0.5625 * 0.94 + 0.5), epg, epg, 99.0);
"""),
    # a Celtic symbol (one of the seven), turning, pumping on the kick; a new one every eighth flash
    "celtic": dict(needs=["celtic", "rot", "hsv"], code="""    float ck = floor(q10 / 8.0) + floor(q12 * 7.0);
    ck = ck - 7.0 * floor(ck / 7.0);
    float csd = bc_celtic(bc_rot(c, q11 * 0.4) / (0.42 * (1.0 + 0.15 * q1)), ck);
    float3 cink = bc_hsv(q11 * 0.05 + q24 * 0.3, 0.85, 1.0);
    s = cink * (smoothstep(0.47, 0.53, csd) + 0.7 * smoothstep(0.04, 0.0, abs(csd - 0.36)));
"""),
    # the one slogan of this visit (one per visit, from SLOGANS.txt), big across the middle
    "slogan": dict(needs=["slogans", "hsv"], code="""    float sw = bc_slogans(c / float2(0.92, 0.20 * (1.0 + 0.12 * q1)), 0.0);
    s = bc_hsv(q11 * 0.04 + q24 * 0.27, 0.6, 1.0) * sw;
"""),
}

# ---------------------------------------------------------------- MOTIONS (warp): set float3 col from s and the last frame
PREV = "    float3 prev = tex2D(sampler_main, fc / aspect.xy + float2(0.5, 0.5)).xyz;\n"
MOTIONS = {
    "none": dict(needs=[], code="    col = s;\n"),
    # the last frame a little smaller and turned, fading: trails behind anything that moves
    "trails": dict(needs=["rot"], code="""    float2 fc = bc_rot(c, 0.006 + 0.02 * q1) * (0.985 - 0.01 * q1);
""" + PREV + """    col = max(s, prev * 0.88);
"""),
    # the picture pours away into the middle, turning and shifting colour: a wormhole of copies
    "tunnel": dict(needs=["rot"], code="""    float2 fc = bc_rot(c, 0.03 + 0.03 * q1) * (1.06 + 0.04 * q1 + 0.05 * q23);
""" + PREV + """    prev = lerp(prev, prev.yzx, 0.08) * 0.94;
    col = max(s, prev);
"""),
    # the last frame dripping down and wobbling: the picture melts
    "melt": dict(needs=["hash"], code="""    float mw = sin(c.x * 23.0 + q11 * 1.3) * 0.5 + sin(c.x * 51.0 - q11 * 2.1) * 0.5;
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
    "kaleido": dict(needs=[], code="""    float2 kc = (u - float2(0.5, 0.5)) * aspect.xy;
    float kr = length(kc);
    float ka = atan2(kc.y, kc.x) + q11 * 0.1 + q1 * 0.15;
    float kseg = 1.0471976;
    ka = abs(ka - kseg * floor(ka / kseg) - kseg * 0.5);
    u = (float2(cos(ka), sin(ka)) * kr * 0.42 + float2(0.16 * sin(q11 * 0.21), 0.09 * cos(q11 * 0.27))) / aspect.xy + float2(0.5, 0.5);
"""),
    # left half mirrored onto the right
    "mirror": dict(needs=[], code="    u.x = 0.5 - abs(u.x - 0.5);\n"),
    # Rewind's worn tape: tracking noise on the snare, the tear on the drop (tape_drop.py). Pair with the "tape" post.
    "tape": dict(needs=["tape"], code=_u(TAPE_UV) + "    u = tuv;\n", lab=(_u(TAPE_UV), "    u = tuv;\n")),
}

# ---------------------------------------------------------------- LOOKS (comp): set float3 col from the buffer at u
LOOKS = {
    # the picture as it is: colour split on the kick and a glow
    "clean": dict(needs=[], code=_u(COMP_POST.replace("GLOW", "0.5")).replace("    float3 col;\n", "")),
    # the Causeway LED wall: a hexagon grid of round LEDs, each showing the picture at its centre
    "hexled": dict(needs=[], code="""    float2 hp = (u - float2(0.5, 0.5)) * aspect.xy * 78.0;
    float2 hr = float2(1.0, 1.7320508);
    float2 ha = hp - hr * floor(hp / hr) - hr * 0.5;
    float2 hb = hp - hr * 0.5 - hr * floor((hp - hr * 0.5) / hr) - hr * 0.5;
    float2 hg = lerp(hb, ha, step(dot(ha, ha), dot(hb, hb)));
    float2 hcu = (hp - hg) / 78.0 / aspect.xy + float2(0.5, 0.5);
    float3 led = tex2D(sampler_main, hcu).xyz;
    col = led * smoothstep(0.46, 0.30, length(hg)) * (1.25 + 0.3 * q1) + GetBlur2(u) * 0.25;
"""),
    # teletext blocks: the picture in chunky mosaic cells, eight colours, with the gaps showing
    "teletext": dict(needs=[], code="""    float2 tg = u * float2(80.0, 75.0);
    float2 tcu = (floor(tg) + float2(0.5, 0.5)) / float2(80.0, 75.0);
    float3 tsrc = tex2D(sampler_main, tcu).xyz + GetBlur1(tcu) * 0.3;
    float2 tf = frac(tg);
    col = step(float3(0.35, 0.35, 0.35), tsrc) * step(0.08, tf.x) * step(0.06, tf.y);
"""),
    # the barn cam: green phosphor night vision, grain, scanlines, blooming on the kick
    "nightvis": dict(needs=["hash"], code="""    float3 nsrc = tex2D(sampler_main, u).xyz + GetBlur1(u) * 0.4;
    float nl = dot(nsrc, float3(0.35, 0.5, 0.15)) * (1.0 + 0.5 * q1);
    float nn = bc_hash(floor(u * texsize.xy * 0.5) + float2(floor(q11 * 30.0), 0.0));
    nl = nl * (0.82 + 0.3 * nn) * (0.9 + 0.1 * sin(u.y * texsize.y * 1.5));
    col = float3(0.25, 1.0, 0.35) * nl + float3(0.04, 0.10, 0.04) * GetBlur2(u).y;
"""),
}

# ---------------------------------------------------------------- POSTS (comp): after the look, on col
POSTS = {
    "tape": dict(needs=["tape"], code=_u(TAPE_POST) + NIGHT_GRADE),      # needs the "tape" geom in the same scene
    "night": dict(needs=[], code=NIGHT_GRADE),
}


# ---------------------------------------------------------------- putting a preset together
def scene(source, motion="none", geoms=(), look="clean", posts=()):
    return dict(source=source, motion=motion, geoms=list(geoms), look=look, posts=list(posts))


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
            LOOKS[sc["look"]]["code"] + "".join(POSTS[q]["code"] for q in sc["posts"])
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
# external inputs bcx1..bcx8 (per-frame variables): bcx2 source, bcx3 motion, bcx4 look (indices in --list order),
# bcx5 geoms and bcx6 posts (bit k = the k-th in --list order), bcx7 = 1 for a frame fires the drop. Nothing reloads
# when a slot changes, so changes are instant and the motion's trails carry over. bcx1 is 1 while the lab is on.
LAB_FRAME = ["q31=bcx2; q32=bcx3; q13=bcx4; q17=bcx5; q18=bcx6; dpend=max(dpend,above(bcx7,0.5));"]


def _bit(q, k):
    return "frac(floor(%s / %d.0 + 0.001) * 0.5) > 0.25" % (q, 2 ** k)


def _chain(q, names, table, pre=""):
    out = ""
    for k, n in enumerate(names):
        code = "\n".join("        " + l.strip() if l.strip() else l for l in table[n]["code"].rstrip("\n").split("\n"))
        out += "    %sif (abs(%s - %d.0) < 0.5)\n    {\n%s\n    }\n" % ("" if k == 0 else "else ", q, k, code)
    return out


def build_lab(punch=0.05, vig=0.5):
    S, M, G, L, P = list(SOURCES), list(MOTIONS), list(GEOMS), list(LOOKS), list(POSTS)
    warp = _needs([SOURCES[n] for n in S] + [MOTIONS[n] for n in M]) + "shader_body\n{\n" + C0 + \
        "    float3 s = float3(0.0, 0.0, 0.0);\n" + _chain("q31", S, SOURCES) + \
        "    float3 col = s;\n" + _chain("q32", M, MOTIONS) + "    ret = col;\n}\n"
    comp = _needs([GEOMS[n] for n in G] + [LOOKS[n] for n in L] + [POSTS[n] for n in P]) + "shader_body\n{\n" + \
        "    float2 u = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * q1) + float2(0.5, 0.5);\n" % punch
    for k, g in enumerate(G):
        pre, on = GEOMS[g].get("lab", ("", GEOMS[g]["code"]))
        comp += pre + "    if (%s)\n    {\n%s    }\n" % (_bit("q17", k), on)
    comp += "    float3 col = float3(0.0, 0.0, 0.0);\n" + _chain("q13", L, LOOKS)
    for k, q in enumerate(P):
        comp += "    if (%s)\n    {\n%s    }\n" % (_bit("q18", k), POSTS[q]["code"])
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
    """source=puca motion=tunnel geoms=kaleido,tape look=hexled posts=tape  ->  scene()"""
    kv = dict(a.split("=", 1) for a in args if "=" in a)
    sp = lambda v: [x for x in (v or "").split(",") if x]
    return scene(kv.get("source", list(SOURCES)[0]), kv.get("motion", "none"), sp(kv.get("geoms")), kv.get("look", "clean"), sp(kv.get("posts")))


SAVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_mixes.txt")


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["--list"]:            # the parts, one line per slot, in the order the lab's indices use
        for slot, table in (("sources", SOURCES), ("motions", MOTIONS), ("geoms", GEOMS), ("looks", LOOKS), ("posts", POSTS)):
            print(slot, " ".join(table))
    elif a[:1] == ["--emit"]:          # one combination as a preset, printed
        sc = parse_combo(a[1:])
        w, c = build([sc])
        sys.stdout.write(_text("Mix - %s %s %s" % (sc["source"], sc["motion"], sc["look"]), w, c))
    elif a[:1] == ["--lab"]:           # the lab preset, printed
        w, c = build_lab()
        sys.stdout.write(_text("Mixer Lab", w, c, frame=LAB_FRAME))
    elif a[:1] == ["--saved"]:         # the mixes saved in the lab (saved_mixes.txt) as presets, into BOG_OUT or "Mixer saved"
        import build_presets
        out = os.environ.get("BOG_OUT") or os.path.join(os.path.dirname(SAVED), "..", "Mixer saved")
        build_presets.OUT = out
        for i, line in enumerate(l for l in open(SAVED) if l.strip() and not l.startswith("#")):
            sc = parse_combo(line.split())
            w, c = build([sc])
            print(write_preset("Mix %02d - %s %s %s" % (i + 1, sc["source"], sc["motion"], sc["look"]), w, c, finish="light"))
    else:
        for p in main(a or None):
            print(p)

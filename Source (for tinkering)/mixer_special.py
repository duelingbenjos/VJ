"""Specialised lab presets: one Mixer combination as a preset that behaves exactly like the lab preset holding it, with
everything the combination does not use taken out.

The lab presets (mixer.py --lab-all) hold many parts each, every one behind an `if` on the app's inputs, so one shader
serves every combination and a change is instant. The price is about 10-12% of GPU time over a preset made for one
combination (the dead branches still cost registers, and the palette, back and style chains are tested every pixel).
A specialised preset is the lab preset with the choices made:
  - the same per-frame code (LAB_FRAME_ALL, LAB_INIT_ALL): it reads the app's inputs bcx1..bcx16 just as the lab does,
    so the drop, the capped flash, the phrase accents, the back's swap and its amount behave the same, and the app
    keeps driving it the same way;
  - the same part code in the same order, each part's code in its own block as the lab runs it;
  - but only the chosen source, motion, look, palette, back and back style, and only the folds and posts that are on,
    with no `if` around any of them, and the back's choices as constants (its swap state and amount still come from
    q13 and q16 per frame, as in the lab).
So it looks the same as the lab showing that combination, frame for frame, and costs what a single preset costs.

Use (the app's hook is described in app/PERF.txt, BACKGROUND SPECIALISATION):
    python3 mixer.py --specialise source=puca motion=tunnel geoms=kaleido look=hexled posts=tape palette=amber back=fields
prints the preset; Bog Couture.app asks for it by the lab's inputs instead (mixer_special.py --bcx 2=5 3=0 ...).
For tests on the rig (mactest/perf.sh), with the app's inputs pinned in its per-frame code so it
plays the combination without the app's lab:
    python3 mixer_special.py --pair <dir> <combo...>     writes "lab.milk" (the lab preset holding it) and "special.milk"
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_main = sys.modules.get("__main__")
if os.path.basename(getattr(_main, "__file__", "") or "") == "mixer.py":
    M = _main                      # called from mixer.py --specialise: use it, rather than loading every part again
else:
    import mixer as M  # noqa: E402


def externals(sc):
    """The app's inputs for a scene, as MixerLab::Push sets them: {bcx number: value}."""
    gi, pi = list(M.GEOMS), list(M.POSTS)
    gbits = sum(1 << gi.index(g) for g in sc["geoms"])
    pbits = sum(1 << pi.index(p) for p in sc["posts"])
    return {1: 1, 2: list(M.SOURCES).index(sc["source"]), 3: list(M.MOTIONS).index(sc["motion"]),
            4: list(M.LOOKS).index(sc["look"]), 8: list(M.PALETTES).index(sc["palette"]),
            5: gbits & 0xFFFFFF, 6: pbits & 0xFFFFFF, 9: gbits >> 24, 10: pbits >> 24,
            12: list(M.BACKS).index(sc["back"]), 13: list(M.BACKSTYLES).index(sc["backstyle"]),
            14: list(M.BACKPALS).index(sc["backpal"]), 15: list(M.BACKSWAPS).index(sc["backswap"]), 16: 7}


def from_externals(v):
    """The scene the app's inputs describe: v = {bcx number: value} (the inverse of externals())."""
    def pick(table, k):
        names = list(table)
        i = int(round(v.get(k, 0)))
        if not 0 <= i < len(names):
            raise SystemExit("bcx%d = %s is not a %s index" % (k, v.get(k), "part"))
        return names[i]

    def bits(table, lo, hi):
        mask = int(round(v.get(lo, 0))) | (int(round(v.get(hi, 0))) << 24)
        return [n for k, n in enumerate(table) if mask >> k & 1]
    return M.scene(pick(M.SOURCES, 2), pick(M.MOTIONS, 3), bits(M.GEOMS, 5, 9), pick(M.LOOKS, 4), bits(M.POSTS, 6, 10),
                   pick(M.PALETTES, 8), pick(M.BACKS, 12), pick(M.BACKSTYLES, 13), pick(M.BACKSWAPS, 15), pick(M.BACKPALS, 14))


def _fixed(p):
    """A part as the lab runs it once its `if` is known to be true: its exports, then its code in its own block."""
    return p.get("exports", "") + "    {\n" + M._indent(p["code"]) + "    }\n"


def _decode(sc):
    """backdrop.LAB_DECODE with the choices as constants; the swap state (q13) and the amount (q16) still per frame."""
    return """    float bkx_src = %d.0;
    float bkx_ws = floor(q13 / 16384.0);
    float bkx_par = floor(bkx_ws / 256.0);
    float bkx_prog = (bkx_ws - 256.0 * bkx_par) / 255.0;
    float bkx_rest = floor(q16 / 64.0);
    float bkx_sty = %d.0;
    float bkx_bpal = %d.0;
    float bkx_amt = floor(bkx_rest / 256.0) / 7.0;
""" % (list(M.BACKS).index(sc["back"]), list(M.BACKSTYLES).index(sc["backstyle"]), list(M.BACKPALS).index(sc["backpal"]))


def specialise(sc, punch=0.05, vig=0.5):
    """(warp, comp) of the specialised preset for a scene (mixer.parse_combo). Mirrors mixer.build_lab line by line."""
    M._check_scene(sc)
    CS, CM, CG = M._calm(M.SOURCES), M._calm(M.MOTIONS), M._calm(M.GEOMS)   # CALM MOTION, as build_lab
    src, mot, look = CS[sc["source"]], CM[sc["motion"]], M.LOOKS[sc["look"]]
    G, P = sc["geoms"], sc["posts"]
    back = M._has_back(sc)
    ST = [sc["backstyle"]]
    warp = M._needs([src, mot, dict(needs=["mx_kick"])]) + "shader_body\n{\n" + M.C0 + \
        "    float mx_k1 = mx_kick();\n    float3 s = float3(0.0, 0.0, 0.0);\n" + _fixed(src) + \
        "    float3 col = s;\n" + _fixed(mot) + M.LAB_TRAIL_WARP + M.LAB_VEIL_WARP + "    ret = col;\n}\n"
    bright = M._uses_bright(G)
    comp = M._needs([CG[n] for n in G] + [look] + [M.POSTS[n] for n in P] +
                    (M.BACKDROP["parts_for"]([sc["back"]], ST) if back else [])) + "shader_body\n{\n" + _decode(sc) + \
        "    float2 u0 = (uv - float2(0.5, 0.5)) / (1.0 + %.3f * mx_k1) + float2(0.5, 0.5);\n    float2 u = u0;\n" % punch + \
        ("    float bright = 1.0;\n" if bright else "") + (M.BACKDROP["pre"](ST) + M.LAB_BACK_PUMP if back else "")
    for g in [n for n in M.GEOMS if n in G]:          # in --list order, as the lab's toggles run
        comp += _fixed(CG[g])
    comp += "    float3 col = float3(0.0, 0.0, 0.0);\n" + _fixed(look) + M.LAB_BLOOM + ("    col *= bright;\n" if bright else "")
    if back:
        comp += M.BACKDROP["mix"](["none", sc["back"]], ST)
    if sc["palette"] != "original":
        comp += "    {\n" + M._indent(M.palette_code(sc["palette"])) + "    }\n"
    if back:
        comp += M.BACKDROP["post"]
    comp += M.LAB_VEIL_COMP
    for q in [n for n in M.POSTS if n in P]:
        comp += _fixed(M.POSTS[q])
    hold = M._hold_fixed(sc)                          # the source's and back's holds (mixer.lab_holds), as constants
    if hold:
        comp += hold + "    float hold_hue = hold_hf;\n    float hold_burn = hold_bf;\n"
    comp += """    float2 vc = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %.2f * dot(vc, vc);
    ret = col;
}
""" % vig
    return warp, comp


def name(sc):
    pal = "" if sc["palette"] == "original" else " " + sc["palette"]
    bk = " over %s %s" % (sc["back"], sc["backstyle"]) if M._has_back(sc) else ""
    return "Mixer Special - %s %s %s%s%s" % (sc["source"], sc["motion"], sc["look"], pal, bk)


def special_milk(sc, pinned=False):
    """The specialised preset's .milk text. pinned: the scene's inputs set in its own per-frame code (for tests)."""
    w, c = specialise(sc)
    return M._text(name(sc), w, c, frame=_pin(sc, pinned) + M.LAB_FRAME_ALL, init=M.LAB_INIT_ALL)


def _pin(sc, pinned):
    if not pinned:
        return []
    return [" ".join("bcx%d=%d;" % kv for kv in sorted(externals(sc).items()))]


def lab_milk(sc, pinned=False):
    """The lab preset (as --lab-all makes it) that holds the scene, as .milk text (for comparing with the special)."""
    for e in M.lab_plan():
        if sc["source"] in e["sources"] and sc["motion"] in e["motions"] and sc["look"] in e["looks"] and \
                all(g in e["geoms"] for g in sc["geoms"]) and all(p in e["posts"] for p in sc["posts"]) and sc["back"] in e["backs"]:
            w, c = M.build_lab(S=e["sources"], M=e["motions"], G=e["geoms"], L=e["looks"], P=e["posts"], B=e["backs"])
            return M._text("Mixer Lab for " + name(sc)[17:], w, c, frame=_pin(sc, pinned) + M.LAB_FRAME_ALL, init=M.LAB_INIT_ALL)
    raise SystemExit("no lab preset holds that combination")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--bcx"]:
        # the app (Bog Couture.app's render loop): --bcx k=v ... with the lab's inputs as it set them; prints the preset
        sc = from_externals({int(k[3:] if k.startswith("bcx") else k): float(x) for k, x in (t.split("=", 1) for t in a[1:])})
        sys.stdout.write(special_milk(sc))
    elif a[:1] == ["--pair"] and len(a) > 2:
        sc = M.parse_combo(a[2:])
        os.makedirs(a[1], exist_ok=True)
        for f, t in (("lab.milk", lab_milk(sc, True)), ("special.milk", special_milk(sc, True))):
            probs = M.lint_milk(t, f)
            if probs:
                raise SystemExit("\n".join(probs))
            open(os.path.join(a[1], f), "w", newline="").write(t)
            print(os.path.join(a[1], f))
    else:
        sys.stdout.write(special_milk(M.parse_combo(a)))

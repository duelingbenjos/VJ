"""HIT variants of the Mixer's new sources (1 Dec 2026, Benji: "react to kick, snare and hats separately, and hit hard on
the drop"). A hit variant is a second source next to the calm one, named <calm>_hit (invaders_hit, sett_hit, ...):
the calm source is left exactly as it was, so a look picks one or the other (source=invaders or source=invaders_hit;
every hit variant at once: source=*_hit). The parts files (mixer_parts/invaders.py, cardroom.py, critters.py,
vehicles.py, thomastown.py) build theirs with hit() below, from the calm source's own code:

    swaps   (old, new) pairs: the calm code's lines with the beat taken off something and the kick, snare or hats put on
            (each old text must be in the code exactly once, so a change to the calm source that moves it fails loudly)
    extra   code added just before the source's last line (s = ...), e.g. the pips thrown in the air on the drop
    cam     the camera taking the hits (HIT_CAM below): (kick punch, snare shove, drop lurch, drop zoom). The calm code's c
            is read through hitc = hit_cam(c, ...), so the whole picture takes them, as a camera on a speaker would.
            Moving the picture changes no brightness, so none of it is a flash.

THE FLASH RULE holds as for every part: the kick, snare and hats move things, light small things; only the capped channel
(q9, mx_since_flash) and the drop light anything large. Checked on the rig with flash.sh on a track with a drop.
"""
import re

NEEDS = {
    # hit_cam(p, kz, sx, dl, dz): the centred position p as a camera taking the hits sees it: pushed in by kz on the kick
    # (q1), shoved sideways by sx on the snare (a random side each snare: q27), and on the drop a lurch of dl that rings
    # down over about a second, with a jolt in of dz (a bus braking, a train passing)
    "hit_cam": """float2 hit_cam(float2 p, float kz, float sx, float dl, float dz)
{
    float ht = -1.154 * log(max(q23, 0.0001));
    float hd = step(0.5, q24) * exp(-ht * 2.6);
    float2 o = p * (1.0 - kz * q1) / (1.0 + dz * hd * (0.6 + 0.4 * cos(ht * 9.0)));
    o.x += sx * q19 * (q27 * 2.0 - 1.0);
    o.y += sx * 0.35 * q19 * (bc_hash(float2(q27, 3.1)) * 2.0 - 1.0);
    o += float2(dl, dl * 0.45) * hd * sin(ht * 19.0);
    return o;
}
""",
}
NEED_DEPS = {"hit_cam": ["hash"]}

_C = re.compile(r"(?<![\w.])c(?!\w)")


def _swap(code, old, new, key):
    n = code.count(old)
    if n != 1:
        raise SystemExit("mixer_hits: %s_hit: %r is in %s's code %d times (wants once): the calm source changed?" % (key, old, key, n))
    i = code.index(old)
    ind = code[code.rfind("\n", 0, i) + 1:i]
    return code.replace(old, new.replace("\n", "\n" + (ind if not ind.strip() else "")))


def hit(SOURCES, key, about, swaps=(), extra="", needs=(), cam=(0.03, 0.012, 0.03, 0.0), label=None):
    """SOURCES[key + "_hit"]: the calm source SOURCES[key] with its swaps made, extra added before its last line and the
    camera taking the hits."""
    base = SOURCES[key]
    code = base["code"]
    for old, new in swaps:
        code = _swap(code, old, new, key)
    if extra:
        lines = code.rstrip("\n").split("\n")
        if not lines[-1].strip().startswith("s ="):
            raise SystemExit("mixer_hits: %s: the last line is not s = ..." % key)
        add = "".join("    " + l.strip() + "\n" for l in extra.strip("\n").split("\n") if l.strip())
        code = "\n".join(lines[:-1]) + "\n" + add + lines[-1] + "\n"
    if cam:
        if re.search(r"\bhitc\b", code):
            raise SystemExit("mixer_hits: %s already uses the name hitc" % key)
        code = _C.sub("hitc", code)
        code = "    float2 hitc = hit_cam(c, %.3f, %.3f, %.3f, %.3f);\n" % tuple(cam) + code
    need = list(base["needs"]) + [n for n in ("hit_cam",) + tuple(needs) if n not in base["needs"] and (n != "hit_cam" or cam)]
    SOURCES[key + "_hit"] = dict(label=label or base["label"] + " (hit)", about=about,
                                 origin=base["origin"] + "; the hit variant (mixer_hits.py)", needs=need, code=code)

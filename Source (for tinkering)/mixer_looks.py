"""Looks: the extra fields a group line (a LOOK, in Bog Couture.app's look editor) may carry, read by mixer.py's
parse_groups (30 Nov 2026). They change nothing in the presets; only the app uses them.

RHYTHM: how the look moves while it plays (the app's README, LOOKS AND RHYTHM):
    rhythm=slowburn | pulse | punchy | hold | float   a preset (below); any of the fields after it changes it
    pace=beat | bar | 2bars | 4bars | 8bars | phrase | none     how often a step comes (on the beat clock)
    size=1 | 2 | 3 | all                            how many rows change at each step
    movers=source,motion,folds,look,palette,posts,back,backstyle,backswap,backpal   which rows may change (all)
    accent=drop:all | drop:2 | drop:swap | drop:palette | drop:swell ,bar1:fold ,last:stutter   extra moves on the drop, on
                                                    bar 1 of the phrase and over the phrase's last bar
    energy=on | off                                 follow the music's energy (faster on builds and drops, holding in
                                                    breakdowns); on unless off
  The presets:
    slowburn   pace=8bars size=1 accent=drop:palette          one row every 8 bars, the palette changes on the drop
    pulse      pace=bar size=1 movers=folds accent=drop:2     the source holds, a fold toggles every bar, 2 rows on the drop
    punchy     pace=bar size=2 accent=drop:all                2 rows every bar, everything on the drop
    hold       pace=none accent=drop:all                      only the drop changes it
    float      pace=4bars size=1 accent=drop:swell             (1 Dec, the dreamy looks) a row every 4 bars, and every change
                                                    dissolves: a soft haze rises over the bar's last beat, the change
                                                    lands under it on the bar and it clears over a second (the warp holds
                                                    the last frame, so a new source fades in). drop:swell: the haze rises
                                                    for 0.8 s and clears over 2.6 s, one row changing at its top - a swell
                                                    of light instead of a hit. In Bog Couture.app only (bcx1 carries the
                                                    haze; mixer.py LAB_VEIL)
NEAR (for the walk between looks): near=Other look,Another,!Not this one   (neighbours by name; ! blocks one)
"""

RHYTHM_KEYS = ("rhythm", "pace", "size", "movers", "mover", "accent", "accents", "energy")
PACES = ("none", "beat", "bar", "2bars", "4bars", "8bars", "phrase")
ROWS = ("source", "motion", "folds", "look", "palette", "posts", "back", "backstyle", "backswap", "backpal")
ROW_ALIASES = dict(sources="source", motions="motion", fold="folds", geoms="folds", geom="folds", looks="look",
                   palettes="palette", post="posts", backs="back", style="backstyle", swap="backswap",
                   backcolour="backpal", backcolor="backpal", colour="backpal")
PRESETS = dict(
    slowburn=dict(pace="8bars", size="1", movers=[], accents=["drop:palette"]),
    pulse=dict(pace="bar", size="1", movers=["folds"], accents=["drop:2"]),
    punchy=dict(pace="bar", size="2", movers=[], accents=["drop:all"]),
    hold=dict(pace="none", size="1", movers=[], accents=["drop:all"]),
    float=dict(pace="4bars", size="1", movers=[], accents=["drop:swell"]),
)
ACCENTS = ("drop:all", "drop:1", "drop:2", "drop:3", "drop:swap", "drop:swell", "bar1:fold", "last:stutter")


def _row(w):
    w = w.strip().lower()
    return ROW_ALIASES.get(w, w)


def parse_field(key, value, look, problems, where):
    """One field of a group line. True if it was a look field (it is then stored in `look`, the group's dict)."""
    k = key.lower()
    v = value.strip()
    if k == "near":
        for t in (x.strip() for x in v.split(",")):
            if t:
                (look.setdefault("near_block", []) if t.startswith("!") else look.setdefault("near", [])).append(t.lstrip("!").strip())
        return True
    if k not in RHYTHM_KEYS:
        return False
    r = look.get("rhythm") or dict(preset="", pace="", size="", movers=[], accents=[], energy=True, raw={})
    look["rhythm"] = r
    r["raw"][k] = v
    lv = v.lower().replace(" ", "")
    if k == "rhythm":
        if lv not in PRESETS and lv != "custom":
            problems.append("%s: no rhythm called %r (%s)" % (where, v, ", ".join(PRESETS)))
        else:
            r["preset"] = lv
    elif k == "pace":
        if lv not in PACES:
            problems.append("%s: pace=%s: wants %s" % (where, v, ", ".join(PACES)))
        else:
            r["pace"] = lv
    elif k == "size":
        if lv not in ("1", "2", "3", "all"):
            problems.append("%s: size=%s: wants 1, 2, 3 or all" % (where, v))
        else:
            r["size"] = lv
    elif k in ("movers", "mover"):
        rows = [_row(w) for w in lv.split(",") if w]
        bad = [w for w in rows if w not in ROWS and w not in ("all", "*")]
        for w in bad:
            problems.append("%s: movers: no row called %r (%s)" % (where, w, ", ".join(ROWS)))
        r["movers"] = [] if any(w in ("all", "*") for w in rows) else [w for w in rows if w in ROWS]
    elif k in ("accent", "accents"):
        acc = []
        for a in (w for w in lv.split(",") if w):
            if a in ("none", "off"):
                continue
            a = {"drop": "drop:all", "bar1": "bar1:fold", "last": "last:stutter", "lastbar:stutter": "last:stutter",
                 "drop:back": "drop:swap"}.get(a, a)
            if a in ACCENTS:
                acc.append(a)
            elif a.startswith("drop:") and _row(a[5:]) in ROWS:
                acc.append("drop:" + _row(a[5:]))
            else:
                problems.append("%s: accent %r: wants drop:all, drop:2, drop:swap, drop:swell, drop:<row>, bar1:fold, last:stutter" % (where, a))
        r["accents"] = acc
    elif k == "energy":
        if lv not in ("on", "off", "yes", "no", "true", "false", "1", "0"):
            problems.append("%s: energy=%s: wants on or off" % (where, v))
        r["energy"] = lv in ("on", "yes", "true", "1")
    return True


def finish(look):
    """The rhythm with its preset filled in (the fields given win over the preset's)."""
    r = look.get("rhythm")
    if not r:
        return
    base = PRESETS.get(r["preset"], dict(pace="bar", size="1", movers=[], accents=[]))
    for f in ("pace", "size"):
        if not r[f]:
            r[f] = base[f]
    if "movers" not in r["raw"] and "mover" not in r["raw"]:
        r["movers"] = list(base["movers"])
    if "accent" not in r["raw"] and "accents" not in r["raw"]:
        r["accents"] = list(base["accents"])

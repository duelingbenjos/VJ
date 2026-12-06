"""The browser designer's extra facts about the parts (app/REMOTE.txt, GET /api/partsmeta): which parts file each part
comes from (its "collection": dreamy, xmas_snow, critters ... or "mixer" for the ones in mixer.py itself), whether it is
a beat-reacting _hit variant, and the pack presets a playlist entry may name. Information only: nothing here steers a
pick. Run by the app's web server (never by the lab build: mixer.py does not import this file, so editing it does not
make the lab stale).

    python3 designer_meta.py          JSON on stdout
"""
import contextlib
import importlib.util
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import mixer
    tables = {"sources": "SOURCES", "motions": "MOTIONS", "geoms": "GEOMS", "looks": "LOOKS", "posts": "POSTS",
              "palettes": "PALETTES", "backs": "BOARDS", "backstyles": "BACKSTYLES", "backswaps": "BACKSWAPS",
              "backpals": "BACKPALS"}
    where = {slot: {} for slot in tables}
    d = os.path.join(HERE, "mixer_parts")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        try:
            spec = importlib.util.spec_from_file_location("designer_meta_" + fn[:-3], os.path.join(d, fn))
            mod = importlib.util.module_from_spec(spec)
            with contextlib.redirect_stdout(io.StringIO()):
                spec.loader.exec_module(mod)
        except Exception:
            continue
        for slot, tname in tables.items():
            for k in getattr(mod, tname, {}) or {}:
                where[slot].setdefault(k, fn[:-3])
    out = {"collections": {}, "presets": []}
    for slot, table in mixer.SLOTS:
        col = {}
        for name in table:
            c = where.get(slot, {}).get(name)
            if c is None and slot == "backs":
                c = "none" if name == "none" else where["sources"].get(name, "mixer")
            col[name] = c or "mixer"
        out["collections"][slot] = col
    try:
        out["presets"] = sorted(mixer.preset_names(mixer.PRESETS_DIR))
    except Exception:
        pass
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()

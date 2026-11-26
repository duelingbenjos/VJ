#!/usr/bin/env python3
"""thumbget.py <tag> <idx> <name> - fetch a stored hit (licence already checked by cs.py) from the thumbnail server at
nearly its own width, to raw/<name>.jpg; record it in meta/chosen.json"""
import json, sys, os, re, time, urllib.request, urllib.error
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, idx, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
h = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]
data = None
for w in (1920, 1280, 960, 500, 330):        # the thumbnail server only makes these standard widths
    if w > int(h["w"]) * 1.15 and w != 330:
        continue
    url = re.sub(r"/\d+px-", "/%dpx-" % w, h["thumb"].split("?")[0])
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
    except urllib.error.HTTPError as e:
        print("  ", w, e.code, file=sys.stderr); time.sleep(3)
if data is None:
    print("FAIL", name); sys.exit(1)
ext = ".png" if url.lower().endswith(".png") else ".jpg"
out = os.path.join(ROOT, "raw", name + ext)
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": h["title"], "licence": h["lic"], "terms": h["terms"], "source": h["desc"], "file": out, "artist": h.get("artist", ""), "w": h["w"], "h": h["h"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", h["title"], "|", h["lic"], "|", len(data), "bytes")

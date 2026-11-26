#!/usr/bin/env python3
"""getthumb.py <tag> <idx> <name> [width]  - download a wide thumbnail of a search hit straight from the thumbnail
server (the API is rate-limited when many sessions search at once). The licence was checked when the hit was stored
by cs.py (CC0 / public domain only); records it in meta/chosen.json."""
import json, sys, os, re, time, urllib.request, urllib.error
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, idx, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 1600
h = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]
low = (h["lic"] + " " + h["terms"]).lower()
if not ("cc0" in low or "public domain" in low) or "cc by" in low or "by-sa" in low:
    print("REJECT licence:", h["lic"]); sys.exit(1)
w = max([x for x in (330, 500, 960, 1280, 1920) if x < h["w"] and x <= width] or [330])
url = re.sub(r"/(\d+)px-", "/%dpx-" % w, h["thumb"].split("?")[0])
for a in range(6):
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
    except urllib.error.HTTPError as e:
        if e.code != 429 or a == 5: raise
        s = int(e.headers.get("Retry-After") or 0) or 15 * (a + 1); print("  429, waiting", s, file=sys.stderr); time.sleep(s)
ext = ".png" if url.lower().endswith(".png") else ".jpg"
out = os.path.join(ROOT, "raw", name + ext)
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": h["title"], "licence": h["lic"], "terms": h["terms"], "source": h["desc"], "file": out,
                "artist": h.get("artist", ""), "w": h["w"], "h": h["h"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", h["title"], "|", h["lic"], "|", len(data), "bytes")

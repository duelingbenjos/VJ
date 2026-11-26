#!/usr/bin/env python3
"""get2.py <tag> <idx> <name> - like get.py, but without a second API call: the licence was checked (CC0 or public
domain only) by cs.py when the hit was stored in meta/<tag>.json; this downloads a 1280 px rendering straight from
the image server and records it in meta/chosen.json."""
import json, sys, os, re, time, urllib.request, urllib.error
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, idx, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
h = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]
low = (h["lic"] + " " + h["terms"]).lower()
if not ("cc0" in low or "public domain" in low) or "cc by" in low or "by-sa" in low:
    print("REJECT licence:", h["lic"]); sys.exit(1)
th = h["thumb"].split("?")[0]
bucket = next((b for b in (1280, 960, 500, 330) if h["w"] > b), None)   # the image server's standard thumbnail widths
if bucket:
    url = re.sub(r"/(\d+)px-([^/]+)$", r"/%dpx-\2" % bucket, th)
else:
    url = re.sub(r"/thumb/(.+)/[^/]+$", r"/\1", th).replace("://thumb.wikimedia.org/", "://upload.wikimedia.org/")
ext = ".png" if url.lower().endswith(".png") else ".jpg"
out = os.path.join(ROOT, "raw", name + ext)
for a in range(8):
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
    except urllib.error.HTTPError as e:
        if e.code not in (429, 503) or a == 7: print("FAIL", e.code, url); sys.exit(1)
        w = int(e.headers.get("Retry-After") or 0) or 10 * (a + 1); print(f"  {e.code}, waiting {w}s", file=sys.stderr); time.sleep(w)
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": h["title"], "licence": h["lic"], "terms": h["terms"], "source": h["desc"], "file": out,
                "artist": h.get("artist", ""), "w": h["w"], "h": h["h"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", h["title"], "|", h["lic"], "|", len(data), "bytes")

"""getthumb.py <tag> <idx> <name> <width>: download a stored hit through its thumbnail URL at a larger width (the API is
rate-limited); the licence is the one cs.py recorded from the API when it searched (CC0 / public domain only)."""
import json, sys, os, re, time, urllib.request, urllib.error
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, idx, name, width = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
h = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]
low = (h["lic"] + " " + h["terms"]).lower()
assert ("cc0" in low or "public domain" in low) and "cc by" not in low and "by-sa" not in low, h["lic"]
t = h["thumb"].split("?")[0]
if h["w"] <= width:
    url = t.replace("/thumb/", "/").rsplit("/", 1)[0].replace("thumb.wikimedia.org", "upload.wikimedia.org")
else:
    url = re.sub(r"/(\d+)px-", "/%dpx-" % width, t)
for a in range(6):
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
    except urllib.error.HTTPError as e:
        if e.code != 429 or a == 5: raise
        time.sleep(20 * (a + 1))
out = os.path.join(ROOT, "raw", name + ".jpg")
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": h["title"], "licence": h["lic"], "terms": h["terms"], "source": h["desc"], "file": out, "artist": h.get("artist", ""), "w": h["w"], "h": h["h"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", h["title"], "|", h["lic"], "|", len(data), "bytes")

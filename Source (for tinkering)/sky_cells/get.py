#!/usr/bin/env python3
"""get.py <tag> <idx> <name> [width]  - download the image (licence already checked by cs.py when it was found, and
stored in meta/<tag>.json) at about <width> px to raw/<name>.jpg, record it in meta/chosen.json.
Uses the thumbnail server, not the API (the API is rate-limited when several workers search at once)."""
import json, sys, os, re, time, urllib.request, urllib.error
UA = "BogCoutureAssetFetch/1.0"
ROOT = "/private/tmp/claude-501/-Users-benji-dev-Bog-Couture-pack-v7/d4f30051-8b3e-4cd3-bf8e-2b52e89f75d7/scratchpad/irish"
tag, idx, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 1920
h = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]
low = (h["lic"] + " " + h.get("terms", "")).lower()
if not ("cc0" in low or "public domain" in low or low.strip().startswith("pd")) or "cc by" in low or "by-sa" in low:
    print("REJECT licence:", h["lic"]); sys.exit(1)
thumb = h["thumb"].split("?")[0]
orig = re.sub(r"/thumb/(.*)/[^/]+$", r"/\1", thumb).replace("://thumb.wikimedia.org/", "://upload.wikimedia.org/")
# Wikimedia throttles originals and odd sizes; it asks for thumbnails in its standard widths (https://w.wiki/GHai)
STD = [3840, 1920, 1280, 960, 500]
urls = [re.sub(r"/\d+px-", "/%dpx-" % w, thumb) for w in STD if w <= min(width, h["w"])]
data = None
for url in urls:
    for attempt in range(6):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 5:
                w = int(e.headers.get("Retry-After") or 0) or 20 * (attempt + 1); print(f"  429, waiting {w}s", file=sys.stderr); time.sleep(w); continue
            print("  ", e.code, url, file=sys.stderr); break
    if data and not (data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n"):
        print("   not an image:", url, file=sys.stderr); data = None
    if data: break
if not data: sys.exit(1)
ext = ".png" if url.lower().endswith(".png") else ".jpg"
out = os.path.join(ROOT, "raw", name + ext)
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": h["title"], "licence": h["lic"], "terms": h.get("terms", ""), "source": h["desc"], "file": out,
                "artist": h.get("artist", ""), "w": h["w"], "h": h["h"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", h["title"], "|", h["lic"], "|", h["w"], "x", h["h"], "|", len(data), "bytes")

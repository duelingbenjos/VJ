#!/usr/bin/env python3
"""get.py <tag> <idx> <name> [width]  - re-check licence via API, download ~2000px image to photos/raw/<name>.jpg,
record it in meta/chosen.json"""
import json, sys, os, re, urllib.parse, urllib.request
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, idx, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 1920
title = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))[idx]["title"]
q = urllib.parse.urlencode({"action": "query", "titles": title, "prop": "imageinfo",
                            "iiprop": "url|size|extmetadata", "iiurlwidth": width, "format": "json"})
req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": UA})
import time as _t, urllib.error as _ue
for _i in range(8):
    try:
        p = list(json.load(urllib.request.urlopen(req, timeout=60))["query"]["pages"].values())[0]; break
    except _ue.HTTPError as e:
        if e.code != 429 or _i == 7: raise
        _w = int(e.headers.get("Retry-After") or 0) or 30 * (_i + 1); print(f"  api 429, waiting {_w}s", file=sys.stderr); _t.sleep(_w)
ii = p["imageinfo"][0]; em = ii["extmetadata"]
strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()
lic = strip(em.get("LicenseShortName", {}).get("value", "")); terms = strip(em.get("UsageTerms", {}).get("value", ""))
low = (lic + " " + terms).lower()
if not ("cc0" in low or "public domain" in low) or "cc by" in low or "by-sa" in low:
    print("REJECT licence:", lic, "|", terms); sys.exit(1)
url = ii["thumburl"] if ii.get("width", 0) > width else ii["url"]
ext = ".png" if url.lower().endswith(".png") else ".jpg"
out = os.path.join(ROOT, "raw", name + ext)
import time, urllib.error
for attempt in range(10):
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read(); break
    except urllib.error.HTTPError as e:
        if e.code != 429 or attempt == 9: raise
        w = max(int(e.headers.get("Retry-After") or 0), 40 * (attempt + 1)); print(f"  429, waiting {w}s", file=sys.stderr); time.sleep(w)
open(out, "wb").write(data)
cp = os.path.join(ROOT, "meta", "chosen.json")
chosen = json.load(open(cp)) if os.path.exists(cp) else {}
chosen[name] = {"title": title, "licence": lic, "terms": terms, "source": ii["descriptionurl"], "file": out,
                "artist": strip(em.get("Artist", {}).get("value", ""))[:80], "w": ii["width"], "h": ii["height"]}
json.dump(chosen, open(cp, "w"), indent=1)
print(name, "<-", title, "|", lic, "|", ii["width"], "x", ii["height"], "|", len(data), "bytes")

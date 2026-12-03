#!/usr/bin/env python3
"""Search Wikimedia Commons files, keep only CC0 / public-domain ones.
usage: cs.py <tag> <limit> <query...>
Prints one line per hit: idx  WxH  licence  title ; writes meta/<tag>.json with preview urls."""
import json, sys, re, urllib.parse, urllib.request, os

UA = "BogCoutureAssetFetch/1.0"
API = "https://commons.wikimedia.org/w/api.php"
META = "/private/tmp/claude-501/-Users-benji-dev-Bog-Couture-pack-v7/d4f30051-8b3e-4cd3-bf8e-2b52e89f75d7/scratchpad/irish/meta"

def api(params):
    import time, urllib.error
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            wait = int(e.headers.get("Retry-After") or 0) or 10 * (attempt + 1)
            print(f"   (429, waiting {wait}s)", file=sys.stderr); time.sleep(wait)
    print("giving up", file=sys.stderr); sys.exit(2)

def ok_licence(lic, terms):
    s = (lic + " " + terms).lower()
    if "cc by" in s or "cc-by" in s or "by-sa" in s or "attribution" in s and "cc0" not in s:
        return False
    return ("cc0" in s) or ("public domain" in s) or s.strip().startswith("pd")

def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()

tag, limit, query = sys.argv[1], int(sys.argv[2]), " ".join(sys.argv[3:])
d = api({"action": "query", "generator": "search", "gsrsearch": query, "gsrnamespace": 6,
         "gsrlimit": limit, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime",
         "iiurlwidth": 330, "format": "json"})
pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
hits = []
for p in pages:
    ii = (p.get("imageinfo") or [{}])[0]
    if not ii.get("mime", "").startswith("image/jpeg") and not ii.get("mime", "").startswith("image/png"):
        continue
    em = ii.get("extmetadata", {})
    lic = strip(em.get("LicenseShortName", {}).get("value", ""))
    terms = strip(em.get("UsageTerms", {}).get("value", ""))
    if not ok_licence(lic, terms):
        continue
    hits.append({"title": p["title"], "w": ii.get("width"), "h": ii.get("height"), "lic": lic, "terms": terms,
                 "thumb": ii.get("thumburl"), "desc": ii.get("descriptionurl"),
                 "artist": strip(em.get("Artist", {}).get("value", ""))[:60]})
prev = []
p = os.path.join(META, tag + ".json")
if os.path.exists(p):
    prev = json.load(open(p))
seen = {h["title"] for h in prev}
for h in hits:
    if h["title"] not in seen:
        prev.append(h); seen.add(h["title"])
json.dump(prev, open(p, "w"), indent=1)
for i, h in enumerate(prev):
    if h in hits:
        print(f'{i:3d} {h["w"]}x{h["h"]} [{h["lic"]}] {h["title"]}')
print(f"-- {len(hits)} free of {len(pages)} results; {len(prev)} stored for {tag}")

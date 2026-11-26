#!/usr/bin/env python3
"""prev.py <tag> [from_idx]  - download 320px previews of stored hits to photos/preview/<tag>/<idx>.jpg"""
import json, sys, os, time, urllib.request
UA = "BogCoutureAssetFetch/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag = sys.argv[1]; want = set(int(x) for x in sys.argv[2:])
hits = json.load(open(os.path.join(ROOT, "meta", tag + ".json")))
d = os.path.join(ROOT, "preview", tag); os.makedirs(d, exist_ok=True)
for i, h in enumerate(hits):
    if (want and i not in want) or not h.get("thumb"):
        continue
    p = os.path.join(d, f"{i:02d}.jpg")
    if os.path.exists(p):
        continue
    req = urllib.request.Request(h["thumb"], headers={"User-Agent": UA})
    try:
        data = urllib.request.urlopen(req, timeout=60).read()
        open(p, "wb").write(data); time.sleep(1.0)
    except Exception as e:
        print("fail", i, e)
print(d)

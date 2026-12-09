#!/usr/bin/env python3
"""Checks the beat gate in a recording made by record.sh: where the picture is on and where it is black, against the
track's real beats (Engine's beat grid, from the test set's manifest.json).

usage: gatecheck.py <video.mp4> <track number in the manifest> <track start in s (BOG_REC_FROM)> [gate length, beats]

The HUD stays on screen over the black, so only the right-hand 60% of the picture below the top 25% is measured.
Video time t is track time FROM + t (record.sh lines the video up with the track)."""
import json, os, subprocess, sys
import numpy as np

vid, n, start = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
length = float(sys.argv[4]) if len(sys.argv) > 4 else None
man = {m["n"]: m for m in json.load(open(os.path.expanduser("~/.cache/bog-couture-test/testset/manifest.json")))}[n]
w, h = 160, 90
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, h // 4:, int(w * 0.4):].astype(np.float32)
ts = np.array([float(x.split(",")[0]) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v",
               "-show_entries", "frame=pts_time", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout.split()
               if x.split(",")[0]])[:len(fr)]
m = min(len(fr), len(ts)); fr, ts = fr[:m], ts[:m]
lum = fr.mean(axis=(1, 2)); peak = np.percentile(fr, 99, axis=(1, 2))
black = peak <= 6                                    # a black frame: nothing above 6/255 outside the HUD
fps = (len(ts) - 1) / (ts[-1] - ts[0])
print(f"{len(ts)} frames at {fps:.1f} fps; black frames {black.mean() * 100:.0f}%; "
      f"black frames' brightest pixel: max {peak[black].max() if black.any() else 0:.0f}/255")
(t0, b0), (t1, b1) = man["engine_grid"][:2]
spb = (t1 - t0) / (b1 - b0)
onsets = start + ts[1:][~black[1:] & black[:-1]]     # track times where the picture comes back
if len(onsets) < 8:
    print("too few gate openings: is the gate on, and the beat locked?"); sys.exit(1)
# where each opening falls against the nearest real beat (+ = after the beat)
k = np.round((onsets - t0) / spb)
err = (onsets - (t0 + k * spb)) * 1000
runs, cur, n0 = [], black[0], 0
for i, b in enumerate(black):
    if b != cur:
        runs.append((cur, (ts[i] - ts[n0]) * 1000)); cur, n0 = b, i
on_ms = np.array([d for b, d in runs[1:] if not b])
beats = np.diff(k)
print(f"Engine grid {60 / spb:.2f} BPM, beat {spb * 1000:.0f} ms; {len(onsets)} openings")
print(f"opening vs real beat: median {np.median(err):+.0f} ms, mean {err.mean():+.0f} ms, spread (sd) {err.std():.0f} ms, "
      f"within one frame ({1000 / fps:.0f} ms): {np.mean(np.abs(err - np.median(err)) <= 1000 / fps) * 100:.0f}%")
print(f"open for: median {np.median(on_ms):.0f} ms" + (f" (expected {length * spb * 1000:.0f} ms)" if length else "") +
      f", p10 {np.percentile(on_ms, 10):.0f}, p90 {np.percentile(on_ms, 90):.0f}")
print(f"beats between openings: {dict(zip(*np.unique(beats, return_counts=True)))}  (1 = every beat)")

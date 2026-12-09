#!/usr/bin/env python3
"""How much a recording moves: the mean absolute change between frames 2 apart (33 ms at 60 fps: motion inside the
beat) and one beat apart (the beat-to-beat change), outside the HUD, skipping frames the beat gate blacked out.

usage: motion.py <video.mp4> <bpm> [from s] [to s]"""
import subprocess, sys
import numpy as np

vid, bpm = sys.argv[1], float(sys.argv[2])
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
w, h = 160, 90
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, h // 4:, int(w * 0.4):].astype(np.float32)
fps = 60.0
ts = np.arange(len(fr)) / fps
keep = (ts >= t0) & (ts < t1)
lit = np.percentile(fr, 99, axis=(1, 2)) > 6            # not a gate-black frame
def change(lag):
    i = np.arange(len(fr) - lag)
    ok = keep[i] & keep[i + lag] & lit[i] & lit[i + lag]
    return float(np.mean([np.abs(fr[a + lag] - fr[a]).mean() for a in i[ok]])) if ok.any() else float("nan")
beat = int(round(fps * 60 / bpm))
print(f"{vid.split('/')[-1]}: change in 2 frames {change(2):.2f}, in one beat ({beat} frames) {change(beat):.2f}, "
      f"lit frames {lit[keep].mean() * 100:.0f}%")

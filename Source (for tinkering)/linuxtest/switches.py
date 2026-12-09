#!/usr/bin/env python3
"""Hard cuts a second in a video: consecutive frames (at 30 fps) whose structure correlates under 0.55. Frames the
beat gate blacked out are skipped. Bangface IMG_6454 (crop 400:300:40:0) gives 4.5/s, a third held one frame.
Thin moving lines also decorrelate, so read it next to motion.py and your eyes.

usage: switches.py <video> [crop w:h:x:y or -] [from s] [to s]   (record with BOG_REC_HUD=0: the HUD never changes)"""
import subprocess, sys
import numpy as np

vid = sys.argv[1]
crop = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
w = 96
if crop:
    cw, ch = (int(v) for v in crop.split(":")[:2])
else:
    cw, ch = (int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
              "stream=width,height", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout.split(",")[:2])
h = int(round(w * ch / cw)); h += h % 2
vf = (f"crop={crop}," if crop else "") + f"fps=30,scale={w}:{h},format=gray"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8)[: len(raw) // (w * h) * w * h].astype(np.float32).reshape(-1, w * h)
ts = np.arange(len(fr)) / 30.0
sel = (ts >= t0) & (ts < t1); fr, ts = fr[sel], ts[sel]
lit = np.percentile(fr, 99, axis=1) > 6
z = fr - fr.mean(1, keepdims=True); z /= z.std(1, keepdims=True) + 1e-6
c = np.r_[1.0, (z[1:] * z[:-1]).mean(1)]
ok = np.r_[False, lit[1:] & lit[:-1]]
sw = np.where(ok & (c < 0.55))[0]
dur = max(ts[-1] - ts[0], 1e-6)
iv = np.round(np.diff(ts[sw]) * 30)
print(f"{vid.split('/')[-1]}: {len(sw) / dur:.1f} cuts/s over {dur:.0f}s; held 1/2/3/4+ frames: "
      f"{[int((iv == k).sum()) for k in (1, 2, 3)] + [int((iv >= 4).sum())]}; lit frames {lit.mean() * 100:.0f}%")

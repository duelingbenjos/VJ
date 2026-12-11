#!/usr/bin/env python3
"""dropcheck.py: the drop detector (build_presets.FRAME) on audio files, through this machine's libprojectM with no
screen and faster than real time (dropcheck.c). Prints the drop times of each detector on each file.

  dropcheck.py [--fps 60] [--rev REV ...] [--manifest manifest.json] audio ...

--rev: also run the detector as it was at a git revision (e.g. --rev vj-1210-bundle), side by side on the same audio.
--manifest: the test set's manifest (a list of tracks with "file" and "drops": [{"t": ...}]): per file, how many of
  its drops got a fire within [t - 0.15, t + 1.0] s, and the other fires.
--phases N: run each file N times, the audio shifted by a third of a frame each time (a fire on the edge of the
  thresholds comes and goes with where the frames fall; the app's frames fall anywhere).

The audio is decoded by ffmpeg to a pipe (nothing is written). One process, niced: run it under gate-slot on bmax.
The app's clock runs about 0.06 s behind the audio (capture latency); these times do not include that.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.dirname(SRC)
W = os.environ.get("BOG_APP_WORK") or os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
                                                    "BogCoutureApp")
BIN = os.path.join(W, "dropcheck")
LIB = os.path.join(W, "install", "lib", "libprojectM-4.a")


def build():
    if not os.path.isfile(LIB):
        sys.exit("Build the app first: app/build_linux.sh")
    c = os.path.join(HERE, "dropcheck.c")
    if os.path.isfile(BIN) and os.path.getmtime(BIN) > max(os.path.getmtime(c), os.path.getmtime(LIB)):
        return
    sdl = lambda a: subprocess.check_output(["pkg-config", a, "sdl2"], text=True).split()
    subprocess.check_call(["g++", "-O2", "-rdynamic", "-o", BIN, "-x", "c", c, "-x", "none", "-I" + os.path.join(W, "install", "include")]
                          + sdl("--cflags") + [LIB] + sdl("--libs") + ["-lGLEW", "-lGL", "-lstdc++", "-lm", "-ldl"])


def detector(rev=None):
    """(HEADER, INIT, FRAME) of build_presets.py, now or at a git revision"""
    ns = {"__file__": os.path.join(SRC, "build_presets.py"), "__name__": "bp_dropcheck"}
    if rev:
        src = subprocess.check_output(["git", "-C", ROOT, "show", "%s:Source (for tinkering)/build_presets.py" % rev], text=True)
    else:
        src = open(ns["__file__"]).read()
    sys.path.insert(0, SRC)
    exec(compile(src, ns["__file__"], "exec"), ns)
    return ns["HEADER"], ns["INIT"], ns["FRAME"]


def preset_text(header, init, frame):
    lines = [header.rstrip("\n")]
    lines += ["per_frame_init_%d=%s" % (i, l) for i, l in enumerate(init, 1)]
    lines += ["per_frame_%d=%s" % (i, l) for i, l in enumerate(frame, 1)]
    return "\r\n".join(lines) + "\r\n"


def run(audio, presets, fps, lead):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", audio, "-ac", "2", "-ar", "44100", "-f", "f32le", "-"], stdout=subprocess.PIPE)
    env = dict(os.environ, SDL_VIDEODRIVER="offscreen")
    out = subprocess.run(["nice", "-n", "19", BIN, "--fps", str(fps), "--lead", "%.6f" % lead] + presets, stdin=dec.stdout,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env).stdout
    dec.wait()
    drops = [[] for _ in presets]
    for line in out.splitlines():
        f = line.split()
        if len(f) == 5 and f[1] == "drop":
            drops[int(f[0])].append(float(f[4]))
    return drops


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--rev", action="append", default=[])
    ap.add_argument("--manifest")
    ap.add_argument("--phases", type=int, default=1)
    ap.add_argument("audio", nargs="+")
    a = ap.parse_args()
    build()
    names = ["now"] + a.rev
    dets = [detector()] + [detector(r) for r in a.rev]
    man = {}
    if a.manifest:
        man = {t["file"]: [d["t"] for d in t.get("drops", [])] for t in json.load(open(a.manifest))}
    tmp = tempfile.mkdtemp(prefix="dropcheck-", dir=W)
    presets = []
    for name, d in zip(names, dets):
        p = os.path.join(tmp, "%s.milk" % name.replace("/", "_"))
        with open(p, "w", newline="") as fh:
            fh.write(preset_text(*d))
        presets.append(p)
    tot = {n: [0, 0, 0] for n in names}   # caught, of, other
    try:
        for f in a.audio:
            want = man.get(os.path.basename(f))
            for ph in range(a.phases):
                drops = run(f, presets, a.fps, 30 + ph / (3.0 * a.fps))
                for name, t in zip(names, drops):
                    line = "%-40s %-16s %s" % (os.path.basename(f)[:40] + ("" if a.phases == 1 else " p%d" % ph), name,
                                               " ".join("%.2f" % x for x in t))
                    if want is not None:
                        hit = [d for d in want if any(d - 0.15 <= x <= d + 1.0 for x in t)]
                        other = sum(1 for x in t if not any(d - 0.15 <= x <= d + 1.0 for d in want))
                        tot[name][0] += len(hit); tot[name][1] += len(want); tot[name][2] += other
                        line += "   | caught %d/%d, other fires %d" % (len(hit), len(want), other)
                    print(line, flush=True)
    finally:
        for p in presets:
            os.remove(p)
        os.rmdir(tmp)
    if man:
        for n in names:
            print("%-16s caught %d of %d manifest drops, other fires %d" % (n, *tot[n]))


if __name__ == "__main__":
    main()

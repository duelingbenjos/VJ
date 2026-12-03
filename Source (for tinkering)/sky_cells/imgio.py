"""Pixels without numpy: ffmpeg decodes to raw RGB (optionally scaled), and encodes raw RGB back to PNG."""
import subprocess


def read(path, w=None, h=None, flags="lanczos"):
    """(bytearray of RGB, w, h). With w and h: scaled to exactly that size."""
    if w is None:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                              "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split("\n")[0]
        w, h = map(int, out.split(",")[:2])
        vf = []
    else:
        vf = ["-vf", "scale=%d:%d:flags=%s" % (w, h, flags)]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path] + vf + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    assert len(raw) == w * h * 3, (path, len(raw), w, h)
    return bytearray(raw), w, h


def write(path, buf, w, h):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-i", "-",
                    "-frames:v", "1", path], input=bytes(buf), check=True)


def lum(buf, i):
    return (0.299 * buf[i] + 0.587 * buf[i + 1] + 0.114 * buf[i + 2]) / 255.0


def centroid(buf, w, h, box, weight):
    """Weighted centroid inside box (x0, y0, x1, y1) with weight(r, g, b) -> float."""
    sx = sy = sw = 0.0
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            i = (y * w + x) * 3
            v = weight(buf[i], buf[i + 1], buf[i + 2])
            sx += v * x; sy += v * y; sw += v
    return sx / sw, sy / sw

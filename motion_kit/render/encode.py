"""Reads framed PNGs from stdin (header: frame u32, nsub u16, sub u16, len u32), averages motion-blur sub-frames
in linear light, and pipes raw RGB into ffmpeg (libx264, yuv420p)."""
import argparse
import io
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--fps", default="24")
ap.add_argument("--crf", default="17")
a = ap.parse_args()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", a.fps, "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-g", "48", "-threads", "2", a.out],
                      stdin=subprocess.PIPE)
inp = sys.stdin.buffer
acc, cur = None, -1
while True:
    h = inp.read(12)
    if len(h) < 12:
        break
    f, n, k, L = struct.unpack("<IHHI", h)
    img = np.asarray(Image.open(io.BytesIO(inp.read(L))).convert("RGB"))
    if n == 1:
        ff.stdin.write(img.tobytes())
        continue
    lin = (img.astype(np.float32) / 255.0) ** 2.2
    acc = lin if k == 0 else acc + lin
    if k == n - 1:
        out = ((acc / n) ** (1 / 2.2) * 255.0 + 0.5).clip(0, 255).astype(np.uint8)
        ff.stdin.write(out.tobytes())
ff.stdin.close()
ff.wait()

"""Render the programme video (no audio) in parallel chunks.
  python3 render5.py op            -> build/op_standin_6s.mp4 (180 frames, stand-in for the supplied OP)
  python3 render5.py body [N]      -> build/chunks/body_XX.mp4 (frames 180 … END), N workers (default 4)
Each output is ffprobe-checked (frame count, size, fps, pix_fmt) and logged to build/render_log.jsonl."""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Process

import cairo

from common5 import ROOT, W, H, FPS, END, OP_DUR

BUILD = os.path.join(ROOT, "build")
CRF = os.environ.get("CRF", "15")


def ffprobe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", p],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def render_range(f0, f1, out):
    import timeline5 as TL
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-tune", "animation",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for f in range(f0, f1):
        ctx.save()
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        TL.frame(ctx, f / FPS)
        ctx.restore()
        surf.flush()
        enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close(); enc.wait()


def check(out, expected, label):
    info = ffprobe(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    rec = dict(file=os.path.relpath(out, ROOT), label=label, frames=int(v["nb_read_packets"]), expected=expected,
               video=f'{v["codec_name"]} {v["width"]}x{v["height"]} {v["pix_fmt"]} {v["r_frame_rate"]}')
    rec["ok"] = rec["frames"] == expected and v["width"] == W and v["height"] == H and v["pix_fmt"] == "yuv420p" and v["r_frame_rate"] == f"{FPS}/1"
    with open(os.path.join(BUILD, "render_log.jsonl"), "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(rec, ensure_ascii=False), flush=True)
    return rec["ok"]


def main():
    what = sys.argv[1]
    if what == "op":
        out = os.path.join(BUILD, "op_standin_6s.mp4")
        n = int(round(OP_DUR * FPS))
        render_range(0, n, out)
        sys.exit(0 if check(out, n, "OP stand-in") else 1)
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    os.makedirs(os.path.join(BUILD, "chunks"), exist_ok=True)
    f_start, f_end = int(round(OP_DUR * FPS)), int(round(END * FPS))
    step = -(-(f_end - f_start) // nw)
    jobs = []
    t0 = time.time()
    for k in range(nw):
        a, b = f_start + k * step, min(f_end, f_start + (k + 1) * step)
        out = os.path.join(BUILD, "chunks", f"body_{k:02d}.mp4")
        p = Process(target=render_range, args=(a, b, out)); p.start()
        jobs.append((p, out, b - a, f"body {a}-{b}"))
    ok = True
    for p, out, n, lab in jobs:
        p.join()
        ok &= check(out, n, lab)
    print(f"rendered {f_end - f_start} frames in {time.time() - t0:.0f}s", flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

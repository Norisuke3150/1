"""Post-export quality gate on the finished MP4.
  - frame sampling: contact sheet (every 2 s) for a human look
  - static picture: 5 s with (almost) no pixel change → WARN
  - audio: clipping (sample ≥ -0.1 dBFS), true peak > -1.0 dBTP, silences > 1.5 s at -50 dB (outside head/tail) → WARN
usage: python3 qa_post.py video.mp4 outdir"""
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
from PIL import Image, ImageDraw
from scipy import signal


def frames(path, fps, w, h, gray=True):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24", "-"],
                         capture_output=True, check=True).stdout
    c = 1 if gray else 3
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, c) if not gray else np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def main(path, od):
    os.makedirs(od, exist_ok=True)
    rep = {"warn": []}
    # ---- static detection at 6 fps
    g = frames(path, 6, 192, 108).astype(np.int16)
    d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    rep["video_seconds"] = round(len(g) / 6, 2)
    moving = d > 0.12
    run, worst = 0, 0
    for i, m in enumerate(moving):
        run = 0 if m else run + 1
        worst = max(worst, run)
        if run == 30:
            rep["warn"].append(f"static picture ≥ 5 s ending near {(i + 1) / 6:.1f}s")
    rep["longest_static_s"] = round(worst / 6, 2)
    rep["mean_motion"] = round(float(d.mean()), 3)
    # ---- contact sheet every 2 s
    rgb = frames(path, 0.5, 384, 216, gray=False)
    cols = 6
    rows = (len(rgb) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 384, rows * 216), (0, 0, 0))
    for i, f in enumerate(rgb):
        im = Image.fromarray(f)
        ImageDraw.Draw(im).text((6, 4), f"{i * 2}s", fill=(255, 255, 0))
        sheet.paste(im, ((i % cols) * 384, (i // cols) * 216))
    sheet.save(os.path.join(od, "contact_sheet.jpg"), quality=86)
    # ---- audio
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    pk = 20 * np.log10(np.abs(x).max() + 1e-12)
    tp = 20 * np.log10(np.abs(signal.resample_poly(x, 4, 1)).max() + 1e-12)
    clip = int((np.abs(x) >= db(-0.1)).sum())
    rep["audio"] = dict(lufs=round(pyln.Meter(48000).integrated_loudness(x), 2), sample_peak=round(pk, 2), true_peak=round(tp, 2), clipped_samples=clip)
    if not np.isfinite(rep["audio"]["lufs"]) or pk < -40:
        rep["warn"].append("no usable audio (silent or invalid track)")
    if clip:
        rep["warn"].append(f"{clip} clipped samples")
    if tp > -1.0:
        rep["warn"].append(f"true peak {tp:.2f} dBTP > -1.0")
    out = subprocess.run(["ffmpeg", "-i", path, "-vn", "-af", "silencedetect=noise=-50dB:d=1.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    sil = []
    for line in out.splitlines():
        if "silence_start" in line:
            sil.append([float(line.split("silence_start:")[1]), None])
        if "silence_end" in line and sil:
            sil[-1][1] = float(line.split("silence_end:")[1].split("|")[0])
    T = len(x) / 48000
    rep["silences"] = sil
    for a, b in sil:
        b = T if b is None else b
        if min(b, T - 2.5) - max(a, 1.0) > 1.5:   # any silence inside the programme (head 1 s / tail 2.5 s excluded)
            rep["warn"].append(f"silence {a:.1f}–{b:.1f}s")
    json.dump(rep, open(os.path.join(od, "qa_post.json"), "w"), ensure_ascii=False, indent=1)
    print("QA-POST", "PASS" if not rep["warn"] else f"WARN ({len(rep['warn'])})",
          json.dumps({k: rep[k] for k in ("longest_static_s", "mean_motion", "audio")}))
    for w in rep["warn"]:
        print("  WARN", w)


def db(x):
    return 10 ** (x / 20)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

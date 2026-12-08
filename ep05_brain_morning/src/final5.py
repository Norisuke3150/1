"""第5講 final assembly.   python3 final5.py
- OP: assets/op/脳科学_第5講_新OP_6秒.mp4 if it exists (the supplied file), else build/op_standin_6s.mp4.
  The first narration (ep05_p01.wav from 00:00) runs under the OP; no silent wait is added.
- Video: one concat *filter* over OP + body chunks, re-encoded once (H.264, yuv420p, 30 fps).
- Audio: narration + quiet action sounds + low pad, 48 kHz stereo, -14 LUFS, true peak ≤ -1.0 dBTP measured
  on the decoded AAC.
- Output: out/ep05_脳科学_第5講_<timestamp>.mp4 (never overwrites)."""
import glob
import json
import os
import subprocess
import sys
import time

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

import audio5 as A
from common5 import ROOT, FPS, END, OP_DUR
from render5 import ffprobe

BUILD = os.path.join(ROOT, "build")
OP_SUPPLIED = os.path.join(ROOT, "assets", "op", "脳科学_第5講_新OP_6秒.mp4")
OP_STANDIN = os.path.join(BUILD, "op_standin_6s.mp4")
CRF = os.environ.get("CRF", "18")
TP_MAX = -1.0


def cues():
    import timeline5 as TL
    TL._load()
    out = []
    pan = {"beep_stop": 0.06, "curtain": 0.22, "cup_down": 0.55}
    for pid in ("p06", "p09", "p10_b"):
        for name, t in getattr(TL._PARTS[pid], "sfx", []):
            out.append((name, t, pan[name]))
    return out


def enc_dec(y, path):
    w = os.path.join(BUILD, "tp_check.wav")
    sf.write(w, y, A.SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", path], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def tp_db(d):
    up = np.abs(signal.resample_poly(d, 4, 1, axis=0))
    return 20 * np.log10(up.max()), up


def main():
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = os.path.join(ROOT, "out", f"ep05_脳科学_第5講_{stamp}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    op = OP_SUPPLIED if os.path.exists(OP_SUPPLIED) else OP_STANDIN
    chunks = sorted(glob.glob(os.path.join(BUILD, "chunks", "body_*.mp4")))
    n_frames = int(round(OP_DUR * FPS)) + sum(int(next(s for s in ffprobe(c)["streams"] if s["codec_type"] == "video")["nb_read_packets"]) for c in chunks)
    dur = n_frames / FPS
    assert abs(dur - END) < 1e-6, (dur, END)

    # ---------------- audio
    y, rep = A.build(cues())
    y = A.master(y)[: int(round(dur * A.SR))]
    m4a = os.path.join(BUILD, "master.m4a")
    for it in range(6):
        d = enc_dec(y, m4a)
        n = min(len(d), len(y))
        tp, up = tp_db(d[:n])
        print(f"AAC guard {it}: decoded true peak {tp:.2f} dBTP", flush=True)
        if tp <= TP_MAX - 0.3:
            break
        pk = up[: n * 4].reshape(n, 4, 2).max(axis=(1, 2))
        g = np.minimum(1.0, A.db(TP_MAX - 0.6) / np.maximum(pk, 1e-9))
        L = int(0.02 * A.SR)
        g = uniform_filter1d(minimum_filter1d(g, size=2 * L + 1), size=L)
        y[:n] *= g[:, None]
    sf.write(os.path.join(BUILD, "master.wav"), y, A.SR, subtype="PCM_24")

    # ---------------- video: one concat filter, one encode
    inputs = [op] + chunks
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = f"scale=1920:1080:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    fc = [f"[0:v]{norm},trim=duration={OP_DUR},setpts=PTS-STARTPTS[v0]"]
    for k in range(1, len(inputs)):
        fc.append(f"[{k}:v]{norm},setpts=PTS-STARTPTS[v{k}]")
    fc.append("".join(f"[v{k}]" for k in range(len(inputs))) + f"concat=n={len(inputs)}:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(inputs)}:a",
            "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-profile:v", "high", "-c:a", "copy", "-movflags", "+faststart", "-t", f"{dur:.3f}", out]
    subprocess.run(cmd, check=True)
    info = ffprobe(out)
    rec = {"file": os.path.relpath(out, ROOT), "op": os.path.relpath(op, ROOT), "duration": float(info["format"]["duration"]),
           "streams": [{k: s.get(k) for k in ("codec_name", "width", "height", "pix_fmt", "r_frame_rate", "nb_read_packets",
                                                "sample_rate", "channels")} for s in info["streams"]],
           "sfx": rep}
    json.dump(rec, open(os.path.join(BUILD, "final_report.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(rec, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

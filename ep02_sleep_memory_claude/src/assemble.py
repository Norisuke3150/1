"""Assemble the 3 deliverables from build/scenes/*.mp4 + build/audio/*.npy.
Video: concat *filter* (re-encode, fps=30, yuv420p, crf 18, +faststart).
Audio: scene mixes concatenated sample-exactly + ambient BGM pad, then loudness-normalised and true-peak limited."""
import json
import os
import re
import subprocess
import sys

import numpy as np

import audio
from common import ROOT, SCRIPT, FPS
from render import ffprobe

OUT = os.path.join(ROOT, "out")
SCN = os.path.join(ROOT, "build", "scenes")
AUD = os.path.join(ROOT, "build", "audio")
CLIPS = SCRIPT["delivery_split"]
CRF = os.environ.get("CRF", "18")
INSPECT = {"S02": [0.55, 0.85], "S06": [0.6, 0.9], "S08": [0.6, 0.9], "S09": [0.6, 0.9], "S12": [0.7, 0.92],
           "S13": [0.3, 0.85], "S16": [0.62, 0.86], "S17": [0.5, 0.95]}


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return i, tp


def build_clip(key):
    spec = CLIPS[key]
    out = os.path.join(OUT, spec["file"])
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    sids = spec["scenes"]
    mix = np.concatenate([np.load(os.path.join(AUD, f"{s}.npy")).astype(np.float64) for s in sids])
    frames = [int(ffprobe(os.path.join(SCN, f"{s}.mp4"))["streams"][0]["nb_read_packets"]) for s in sids]
    assert len(mix) == sum(frames) * audio.SR // FPS, (len(mix), sum(frames))
    mix += audio.bgm_pad(len(mix) / audio.SR)
    mastered = audio.master(mix)
    wav = os.path.join(AUD, f"{key}_master.wav")
    audio.write_wav(wav, mastered)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n"]
    for s in sids:
        cmd += ["-i", os.path.join(SCN, f"{s}.mp4")]
    cmd += ["-i", wav]
    n = len(sids)
    fc = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0,fps={FPS},format=yuv420p[v]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a",
            "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1", "-movflags", "+faststart", "-shortest", out]
    subprocess.run(cmd, check=True)
    return out, sum(frames)


def build_ed():
    out = os.path.join(OUT, "03_ed_narration_S19.wav")
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    sc = next(s for s in SCRIPT["scenes"] if s["id"].startswith("S19"))
    x = audio.read_wav(os.path.join(ROOT, "assets", sc["wav_file"]))
    audio.write_wav(out, audio.master(x))
    return out


def inspection():
    d = os.path.join(OUT, "inspection")
    os.makedirs(d, exist_ok=True)
    files = []
    for sid, fr in INSPECT.items():
        src = os.path.join(SCN, f"{sid}.mp4")
        dur = float(ffprobe(src)["format"]["duration"])
        for f in fr:
            p = os.path.join(d, f"{sid}_{dur * f:06.2f}s.png")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-ss", f"{dur * f:.2f}", "-i", src,
                            "-frames:v", "1", p], check=True)
            files.append(p)
    return files


def main():
    os.makedirs(OUT, exist_ok=True)
    steps = sys.argv[1:] or ["clip_1", "clip_2", "ed", "inspect"]
    report = {}
    for st in steps:
        if st.startswith("clip"):
            out, nf = build_clip(st)
            info = ffprobe(out)
            i, tp = measure(out)
            report[os.path.basename(out)] = {"frames": nf, "duration": float(info["format"]["duration"]), "LUFS": i, "truepeak_dBTP": tp,
                                             "streams": [{k: s.get(k) for k in ("codec_name", "width", "height", "pix_fmt", "r_frame_rate", "sample_rate", "channels")} for s in info["streams"]]}
        elif st == "ed":
            out = build_ed()
            i, tp = measure(out)
            report[os.path.basename(out)] = {"LUFS": i, "truepeak_dBTP": tp}
        elif st == "inspect":
            report["inspection"] = [os.path.basename(p) for p in inspection()]
        print(json.dumps(report, ensure_ascii=False, indent=1), flush=True)
    with open(os.path.join(ROOT, "build", "assemble_report.json"), "a") as f:
        f.write(json.dumps(report, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()

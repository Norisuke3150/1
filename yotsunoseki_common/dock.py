"""Shared OP/ED docking for 四つの席の思考ラボ (approved masters, from 2026-12-08 on, every episode).

dock(...) = SHA-256 gate on both masters -> polished ED (polish_ed.py, cached by master hash) ->
            [scenes before OP] + 四つの席_OP (240 f, as-is) + [scenes after OP] + polished ED (669 f, built-in voice)
            One concat filter, one re-encode (1920x1080 / 30 fps / yuv420p), AAC 24 kHz mono,
            OP/ED audio inserted sample-exactly and untouched, decoded true peak <= -1.8 dBTP.
No extra ED narration is laid on top (the ED carries its own closing voice -> no double reading)."""
import hashlib
import json
import os
import subprocess
import time

import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _sys
_sys.path.insert(0, HERE)
from polish_ed import POLISH_VERSION
MASTERS = {"OP": ("四つの席_OP.mp4", "f67d69acf1e306a8345d3ba733fac4422ff6ffc22120b836b41518b4c964b6b9", 240),
           "ED": ("四つの席_ED.mp4", "31c88c888f3fdfa96696c712ca0c6f9f3b87e54773b1080b4bdb8ac3d7f963e4", 669)}
SR, FPS, W, H = 24000, 30, 1920, 1080
TARGET_TP = -1.8


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def masters(master_dir=os.path.join(HERE, "masters")):
    """returns {'OP': path, 'ED': polished path} or raises SystemExit naming what is missing / mismatched."""
    bad, paths = [], {}
    for k, (name, want, _) in MASTERS.items():
        p = os.path.join(master_dir, name)
        if not os.path.exists(p):
            bad.append(f"{name}（未配置）")
        elif sha256(p).lower() != want.lower():
            bad.append(f"{name}（SHA-256不一致）")
        paths[k] = p
    if bad:
        raise SystemExit("OP/ED 最終結合を停止：" + "、".join(bad))
    pol = os.path.join(HERE, "build", f"四つの席_ED_polished_{MASTERS['ED'][1][:12]}_{POLISH_VERSION}.mp4")
    if not os.path.exists(pol):
        os.makedirs(os.path.dirname(pol), exist_ok=True)
        subprocess.run(["python3", os.path.join(HERE, "polish_ed.py"), paths["ED"], pol], check=True)
    paths["ED"] = pol
    return paths


def nframes(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                          "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout
    return int(out.strip())


def decode(p, n):
    side = p.rsplit(".", 1)[0] + ".wav"            # polished ED keeps a lossless sidecar: avoid a second AAC generation
    if os.path.exists(side):
        p = side
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def write_wav(path, x):
    import wave
    x = np.clip(x, -1, 1 - 1 / 32768)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).round().astype(np.int16).tobytes())


def tp_guard(full, tmp):
    os.makedirs(tmp, exist_ok=True)
    for it in range(6):
        wv, m4a = os.path.join(tmp, "in.wav"), os.path.join(tmp, "a.m4a")
        write_wav(wv, full)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wv, "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "1", m4a], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m4a, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        d = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
        n = min(len(d), len(full)); d = d[:n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: n * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max())
        print(f"guard {it}: decoded true peak {tp:.2f} dBTP", flush=True)
        if tp <= TARGET_TP:
            return m4a, tp
        g = np.minimum(1.0, 10 ** ((TARGET_TP - 0.3) / 20) / np.maximum(up, 1e-9))
        L = int(0.03 * SR)
        g = uniform_filter1d(minimum_filter1d(g, size=2 * L + 1), size=L)
        full[:n] *= g
    raise SystemExit("true-peak guard did not converge")


def dock(before, after, a_before, a_after, out_mp4, work_dir, crf="20", size=(W, H), ed_override=None, preset="slow"):
    """before/after: lists of (label, mp4 path, n_frames). a_before/a_after: mastered programme audio (float, 24 kHz),
    exactly n_frames*SR/FPS samples long each part."""
    if os.path.exists(out_mp4):
        raise SystemExit(f"refusing to overwrite {out_mp4}")
    m = masters()
    if ed_override:
        m["ED"] = ed_override
    ow, oh = size
    seq = list(before) + [("OP", m["OP"], MASTERS["OP"][2])] + list(after) + [("ED", m["ED"], MASTERS["ED"][2])]
    for lab, p, n in seq:
        nf = nframes(p)
        assert nf >= n, (lab, nf, n)
    a_op = decode(m["OP"], MASTERS["OP"][2] * SR // FPS)
    a_ed = decode(m["ED"], MASTERS["ED"][2] * SR // FPS)
    full = np.concatenate([a_before, a_op, a_after, a_ed])
    m4a, tp = tp_guard(full, os.path.join(work_dir, "tp_tmp"))
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n"]
    for _, p, _ in seq:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = f"scale={ow}:{oh}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    up = f"scale={ow}:{oh}:flags=lanczos,unsharp=5:5:0.45:5:5:0.0,setsar=1,fps={FPS},format=yuv420p"   # low-res OP master
    fc = [f"[{k}:v]{up if lab == 'OP' and ow > 1920 else norm},trim=end_frame={n},setpts=PTS-STARTPTS[v{k}]"
          for k, (lab, _, n) in enumerate(seq)]
    fc.append("".join(f"[v{k}]" for k in range(len(seq))) + f"concat=n={len(seq)}:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(seq)}:a",
            "-c:v", "libx264", "-preset", preset, "-tune", "animation", "-crf", crf, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)
    marks, f0 = {}, 0
    for lab, _, n in seq:
        marks[lab] = round(f0 / FPS, 3); f0 += n
    marks["_total"] = round(f0 / FPS, 3)
    info = dict(file=out_mp4, size_MB=round(os.path.getsize(out_mp4) / 1e6, 1), frames=f0, true_peak=round(tp, 2), timeline=marks)
    info["preview"] = preview(out_mp4)
    json.dump(info, open(os.path.join(work_dir, "dock_result.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False), flush=True)
    return info


def preview(src):
    """Light check copy next to every finished master: 1280x720, ~50-80 MB, same timeline and audio."""
    out = os.path.splitext(src)[0] + "_確認用.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src,
                    "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], check=True)
    return out


def stamp():
    return time.strftime("%Y%m%d_%H%M%S")

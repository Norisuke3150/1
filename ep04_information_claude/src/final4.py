"""Episode 4 assembly.  python3 final4.py
Order: S01 S02 | 四つの席_OP (240 f) | S04 … S17 | 四つの席_ED (669 f, closing voice built in — no extra narration).
Gate: both masters must exist at assets/common/ and match the design's SHA-256 (case-insensitive).
  * pass  -> out/ep04_完全版_<ts>.mp4  (OP/ED audio inserted sample-exactly, ED never trimmed or re-timed)
  * fail  -> the final join is NOT made; missing / mismatched names are printed and written to build/oped_gate.json.
             A check version with neutral slates in the OP/ED slots (same frame counts, silent) is written instead:
             out/ep04_本編確認版_OPED未結合_<ts>.mp4
Video: one concat filter, one re-encode (1920x1080, 30 fps, yuv420p).  Audio: -17 LUFS master + BGM pad, AAC 24 kHz mono,
decoded true peak <= -1.8 dBTP."""
import hashlib
import json
import os
import subprocess
import sys
import time

import cairo
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

import audio
import timeline4
from common import ROOT, FPS, W, H, draw_text, rrect, hexc
from render import ffprobe

SR = audio.SR
OUT = os.path.join(ROOT, "out")
SCN = os.path.join(ROOT, "build", "scenes")
AUD = os.path.join(ROOT, "build", "audio")
COMMON = os.path.join(ROOT, "assets", "common")
MASTERS = {"OP": ("四つの席_OP.mp4", "f67d69acf1e306a8345d3ba733fac4422ff6ffc22120b836b41518b4c964b6b9"),
           "ED": ("四つの席_ED.mp4", "31c88c888f3fdfa96696c712ca0c6f9f3b87e54773b1080b4bdb8ac3d7f963e4")}
FR = timeline4.frames()
CRF = os.environ.get("CRF", "20")
TARGET_TP = -1.8


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def gate():
    res = {}
    for k, (name, want) in MASTERS.items():
        p = os.path.join(COMMON, name)
        if not os.path.exists(p):
            res[k] = dict(file=name, status="missing")
        else:
            got = sha256(p)
            res[k] = dict(file=name, status="ok" if got.lower() == want.lower() else "mismatch", sha256=got)
    return res


def n_frames(p):
    v = next(s for s in ffprobe(p)["streams"] if s["codec_type"] == "video")
    return int(v["nb_read_packets"])


def decode(path, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def part_audio(sids):
    segs = []
    for s in sids:
        n = FR[s][1] * SR // FPS
        x = np.load(os.path.join(AUD, f"{s}.npy")).astype(np.float64)
        segs.append(np.pad(x, (0, max(0, n - len(x))))[:n])
    x = np.concatenate(segs)
    return x + audio.bgm_pad(len(x) / SR)[: len(x)]


def slate(kind, out):
    """neutral placeholder for a missing master: same frame count, plain text, no logo."""
    name = MASTERS[kind][0]
    n = FR[kind][1]
    secs = n / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.12, 0.13, 0.15); ctx.paint()
    rrect(ctx, 360, 380, 1200, 320, 28); ctx.set_source_rgb(0.2, 0.21, 0.24); ctx.fill()
    col = hexc("#e8ebf0")
    draw_text(ctx, f"ここに {name}（{secs:.2f}秒）が入ります", 960, 480, 48, col, "B")
    draw_text(ctx, "確認用の仮置き：マスター素材が未着のため未結合", 960, 570, 34, hexc("#b9c0cc"), "M")
    draw_text(ctx, f"{n} フレーム / 無音", 960, 636, 30, hexc("#9aa2ae"), "M")
    surf.flush()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    buf = bytes(surf.get_data())
    for _ in range(n):
        enc.stdin.write(buf)
    enc.stdin.close(); enc.wait()
    return out


def enc_dec(x):
    tmp = os.path.join(AUD, "tp_tmp"); os.makedirs(tmp, exist_ok=True)
    w = os.path.join(tmp, "in.wav"); m = os.path.join(tmp, "a.m4a")
    audio.write_wav(w, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1", m], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
                         capture_output=True, check=True).stdout
    return m, np.frombuffer(raw, np.int16).astype(np.float64) / 32768


def main():
    os.makedirs(OUT, exist_ok=True)
    g = gate()
    json.dump(g, open(os.path.join(ROOT, "build", "oped_gate.json"), "w"), ensure_ascii=False, indent=1)
    final = all(v["status"] == "ok" for v in g.values())
    ts = time.strftime("%Y%m%d_%H%M%S")
    if final:
        out = os.path.join(OUT, f"ep04_完全版_{ts}.mp4")
    else:
        bad = [f'{v["file"]}（{"未配置" if v["status"] == "missing" else "SHA-256不一致"}）' for v in g.values() if v["status"] != "ok"]
        print("OP/ED 最終結合を停止：" + "、".join(bad), flush=True)
        if "--check" not in sys.argv:
            return
        out = os.path.join(OUT, f"ep04_本編確認版_OPED未結合_{ts}.mp4")
    srcs = {}
    for k in ("OP", "ED"):
        srcs[k] = os.path.join(COMMON, MASTERS[k][0]) if final else slate(k, os.path.join(SCN, f"slate_{k}.mp4"))

    before = ["S01", "S02"]
    after = [s for s in timeline4.ORDER if s not in before + ["OP", "ED"]]
    for s in before + after:
        nf = n_frames(os.path.join(SCN, f"{s}.mp4"))
        assert nf == FR[s][1], (s, nf, FR[s][1])

    # ---------------- audio
    a1, a2 = part_audio(before), part_audio(after)
    mm = audio.master(np.concatenate([a1, a2]))
    a1, a2 = mm[: len(a1)], mm[len(a1):]
    n_op, n_ed = FR["OP"][1] * SR // FPS, FR["ED"][1] * SR // FPS
    a_op = decode(srcs["OP"], n_op) if final else np.zeros(n_op)
    a_ed = decode(srcs["ED"], n_ed) if final else np.zeros(n_ed)
    full = np.concatenate([a1, a_op, a2, a_ed])
    for it in range(6):
        m4a, d = enc_dec(full)
        n = min(len(d), len(full)); d = d[:n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: n * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max())
        print(f"guard {it}: decoded true peak {tp:.2f} dBTP", flush=True)
        if tp <= TARGET_TP:
            break
        gg = np.minimum(1.0, audio.db(TARGET_TP - 0.3) / np.maximum(up, 1e-9))
        L = int(0.03 * SR)
        gg = uniform_filter1d(minimum_filter1d(gg, size=2 * L + 1), size=L)
        full[:n] *= gg
    audio.write_wav(os.path.join(AUD, "full_master.wav"), full)

    # ---------------- video
    seq = before + ["OP"] + after + ["ED"]
    inputs = [srcs[s] if s in srcs else os.path.join(SCN, f"{s}.mp4") for s in seq]
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    fc = [f"[{k}:v]{norm},trim=end_frame={FR[s][1]},setpts=PTS-STARTPTS[v{k}]" for k, s in enumerate(seq)]
    fc.append("".join(f"[v{k}]" for k in range(len(seq))) + f"concat=n={len(seq)}:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(seq)}:a",
            "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    info = ffprobe(out)
    marks = {s: round(FR[s][0] / FPS, 3) for s in seq}
    json.dump(marks, open(os.path.join(ROOT, "build", "timeline.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"file": out, "final": final, "size_MB": round(os.path.getsize(out) / 1e6, 1),
                      "duration": info["format"]["duration"],
                      "streams": [(s["codec_name"], s.get("width"), s.get("r_frame_rate"), s.get("nb_read_packets"), s.get("sample_rate"),
                                   s.get("duration")) for s in info["streams"]], "timeline": marks}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

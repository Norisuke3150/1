"""Episode 3 full version.  python3 final3.py
Order: S01 S02 | common OP | S04 … S17 | common ED (+ S18_ED narration and subtitles at the top).
Video: one concat *filter* over the scene renders + OP + ED (scaled to 1920x1080, 30 fps), re-encoded once.
Audio: scene mixes (narration + SFX) + BGM pad, mastered to -17 LUFS with a true-peak limiter, OP/ED audio inserted
sample-exactly, then an AAC encode/decode true-peak guard (<= -1.8 dBTP decoded)."""
import json
import os
import subprocess
import sys

import cairo
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

import audio
from common import ROOT, SCENES, FPS, W, H, wav_path, draw_text, rrect, TEXT, hexc, lin, ease_out, text_size
from render import ffprobe, ORDER_ALL

SR = audio.SR
OUT = os.path.join(ROOT, "out")
SCN = os.path.join(ROOT, "build", "scenes")
AUD = os.path.join(ROOT, "build", "audio")
OP = os.path.join(ROOT, "assets", "common", "common_OP.mp4")
ED = os.path.join(ROOT, "assets", "common", "common_ED.mp4")
ED_PAD = 1.0          # black held after the ED so the closing narration can finish
ED_NARR_AT = 0.3
ED_MUSIC_DB = -4.0
CRF = os.environ.get("CRF", "20")
TARGET_TP = -1.8
BEFORE_OP = ["S01", "S02"]
AFTER_OP = [s for s in ORDER_ALL if s not in BEFORE_OP]


def frames(p):
    v = next(s for s in ffprobe(p)["streams"] if s["codec_type"] == "video")
    return int(v["nb_read_packets"])


def vdur(p):
    v = next(s for s in ffprobe(p)["streams"] if s["codec_type"] == "video")
    num, den = map(int, v["r_frame_rate"].split("/"))
    return int(v["nb_read_packets"]) * den / num


def decode(path, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    n = int(round(dur * SR))
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def part_audio(sids):
    """scene mixes laid end to end at exact frame boundaries + one continuous BGM pad."""
    segs = []
    for s in sids:
        n = frames(os.path.join(SCN, f"{s}.mp4")) * SR // FPS
        x = np.load(os.path.join(AUD, f"{s}.npy")).astype(np.float64)
        segs.append(np.pad(x, (0, max(0, n - len(x))))[:n])
    x = np.concatenate(segs)
    return x + audio.bgm_pad(len(x) / SR)[: len(x)]


def loudness_parts(x):
    return audio.loudness(x)


def ed_subtitle_video(ed_d, out):
    """ED with the closing narration's subtitles placed at the TOP (the ED's own text and button sit low)."""
    sc = SCENES["S18_ED"]
    chunks = sc["subtitle_chunks"]
    from common import phrase_time
    t1 = ED_NARR_AT + phrase_time("S18_ED", "よろしければ")
    nd = audio.read_wav(wav_path("S18_ED")).shape[0] / SR
    subs = [(ED_NARR_AT, t1, chunks[0]), (t1, ED_NARR_AT + nd + 0.15, chunks[1])]
    total = ed_d + ED_PAD
    n = int(round(total * FPS))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", ED, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS},format=bgra",
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out],
                           stdin=subprocess.PIPE)
    fsz = W * H * 4
    last = None
    for i in range(n):
        t = i / FPS
        buf = dec.stdout.read(fsz) if t < ed_d else b""
        if len(buf) == fsz:
            last = bytearray(buf)
            frame = bytearray(buf)
        else:
            frame = bytearray(fsz)        # black hold after the ED
        surf = cairo.ImageSurface.create_for_data(frame, cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        for a, b, text in subs:
            if a <= t < b:
                al = min(lin(t, a, a + 0.2), 1 - lin(t, b - 0.2, b))
                size = 50
                tw, th = text_size(text, size, "B")
                pw, ph = tw + 96, th + 30
                cy = 60 + ph / 2
                rrect(ctx, 960 - pw / 2, cy - ph / 2, pw, ph, 30)
                ctx.set_source_rgba(0.035, 0.05, 0.09, 0.74 * al); ctx.fill()
                draw_text(ctx, text, 960, cy, size, TEXT, "B", alpha=al, stroke=3, stroke_col=hexc("#0a0f18"))
        surf.flush()
        enc.stdin.write(bytes(frame))
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
    return n


def main():
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, "ep03_full_完全版.mp4")
    if os.path.exists(out) and "--force" not in sys.argv:
        raise SystemExit(f"refusing to overwrite {out}")
    op_d = round(vdur(OP) * FPS) / FPS
    ed_d = round(vdur(ED) * FPS) / FPS
    ed_mp4 = os.path.join(SCN, "S18_ED.mp4")
    n_ed = ed_subtitle_video(ed_d, ed_mp4)

    # ---------------- audio
    a1, a2 = part_audio(BEFORE_OP), part_audio(AFTER_OP)
    main_mix = audio.master(np.concatenate([a1, a2]))           # one loudness decision for the whole programme
    a1, a2 = main_mix[: len(a1)], main_mix[len(a1):]
    a_op = decode(OP, op_d)
    ed_music = np.pad(decode(ED, ed_d), (0, int(round(n_ed / FPS * SR)) - int(round(ed_d * SR))))
    narr = audio.read_wav(wav_path("S18_ED"))
    narr *= audio.db(audio.NARR_LUFS - audio.loudness(narr))
    a_ed = ed_music * audio.db(ED_MUSIC_DB)
    i = int(ED_NARR_AT * SR)
    a_ed[i:i + len(narr)] += narr[: len(a_ed) - i]
    a_ed = audio.limiter(a_ed)
    full = np.concatenate([a1, a_op, a2, a_ed])
    print("parts (s):", [round(len(p) / SR, 3) for p in (a1, a_op, a2, a_ed)], flush=True)
    for it in range(6):
        m4a, d = enc_dec(full)
        n = min(len(d), len(full)); d = d[:n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: n * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max())
        print(f"guard {it}: decoded true peak {tp:.2f} dBTP", flush=True)
        if tp <= TARGET_TP:
            break
        g = np.minimum(1.0, audio.db(TARGET_TP - 0.3) / np.maximum(up, 1e-9))
        L = int(0.03 * SR)
        g = uniform_filter1d(minimum_filter1d(g, size=2 * L + 1), size=L)
        full[:n] *= g
    audio.write_wav(os.path.join(AUD, "full_master.wav"), full)

    # ---------------- video: single concat filter, single re-encode
    inputs = [os.path.join(SCN, f"{s}.mp4") for s in BEFORE_OP] + [OP] + [os.path.join(SCN, f"{s}.mp4") for s in AFTER_OP] + [ed_mp4]
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    fc = []
    for k, p in enumerate(inputs):
        trim = f",trim=duration={op_d}" if p == OP else ""
        fc.append(f"[{k}:v]{norm}{trim},setpts=PTS-STARTPTS[v{k}]")
    fc.append("".join(f"[v{k}]" for k in range(len(inputs))) + f"concat=n={len(inputs)}:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(inputs)}:a",
            "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    info = ffprobe(out)
    # chapter start times (for the report / description)
    t, marks = 0.0, {}
    for p, sid in zip(inputs, BEFORE_OP + ["OP"] + AFTER_OP + ["ED"]):
        marks[sid] = round(t, 2)
        t += frames(p) / FPS if p != OP else op_d
    json.dump(marks, open(os.path.join(ROOT, "build", "timeline.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"file": out, "size_MB": round(os.path.getsize(out) / 1e6, 1), "duration": info["format"]["duration"],
                      "streams": [(s["codec_name"], s.get("width"), s.get("r_frame_rate"), s.get("nb_read_packets"), s.get("sample_rate"))
                                  for s in info["streams"]], "timeline": marks}, ensure_ascii=False), flush=True)


def enc_dec(x):
    tmp = os.path.join(AUD, "tp_tmp"); os.makedirs(tmp, exist_ok=True)
    w = os.path.join(tmp, "in.wav"); m = os.path.join(tmp, "a.m4a")
    audio.write_wav(w, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1", m], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], capture_output=True, check=True).stdout
    return m, np.frombuffer(raw, np.int16).astype(np.float64) / 32768


if __name__ == "__main__":
    main()

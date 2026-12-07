"""Full episode: S01-S02 + common OP + S04-S18 + common ED (with S19 ED narration on top).
python3 final.py OP.mp4 ED.mp4
Video: one concat *filter* over the scene renders + OP/ED (scaled to 1920x1080, fps 30), re-encoded once.
Audio: built sample-exactly in numpy from the mastered clip WAVs + OP/ED audio, then an AAC true-peak guard."""
import os
import subprocess
import sys

import numpy as np

import audio
from assemble import OUT, AUD, SCN, CLIPS, CRF, measure
from common import ROOT, SCRIPT, FPS, W, H
from fix_tp import enc_dec, TARGET
from render import ffprobe
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = audio.SR
ED_PAD = 1.0          # seconds of black held after the ED so the ED narration can finish
ED_NARR_AT = 0.3      # narration start inside the ED
ED_MUSIC_DB = -4.0    # ED music under the narration


def decode(path, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    n = int(round(dur * SR))
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def main(op, ed):
    out = os.path.join(OUT, "ep02_full_完全版.mp4")
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    def vdur(p):
        v = next(s for s in ffprobe(p)["streams"] if s["codec_type"] == "video")
        num, den = map(int, v["r_frame_rate"].split("/"))
        return int(v["nb_read_packets"]) * den / num
    op_d = round(vdur(op) * FPS) / FPS
    ed_d = round(vdur(ed) * FPS) / FPS
    ed_total = ed_d + ED_PAD

    # ---------------- audio
    a1 = audio.read_wav(os.path.join(AUD, "clip_1_master.wav"))
    a2 = audio.read_wav(os.path.join(AUD, "clip_2_master.wav"))
    n1 = 3320 * SR // FPS
    s1, s2 = CLIPS["clip_1"]["scenes"], CLIPS["clip_2"]["scenes"]
    f1 = sum(int(ffprobe(os.path.join(SCN, f"{s}.mp4"))["streams"][0]["nb_read_packets"]) for s in s1)
    f2 = sum(int(ffprobe(os.path.join(SCN, f"{s}.mp4"))["streams"][0]["nb_read_packets"]) for s in s2)
    a1 = np.pad(a1, (0, max(0, f1 * SR // FPS - len(a1))))[: f1 * SR // FPS]
    a2 = np.pad(a2, (0, max(0, f2 * SR // FPS - len(a2))))[: f2 * SR // FPS]
    a_op = decode(op, op_d)
    ed_music = np.pad(decode(ed, ed_d), (0, int(round(ED_PAD * SR))))
    sc = next(s for s in SCRIPT["scenes"] if s["id"].startswith("S19"))
    narr = audio.read_wav(os.path.join(ROOT, "assets", sc["wav_file"]))
    narr *= audio.db(audio.NARR_LUFS - audio.loudness(narr))
    a_ed = ed_music * audio.db(ED_MUSIC_DB)
    i = int(ED_NARR_AT * SR)
    a_ed[i:i + len(narr)] += narr[: len(a_ed) - i]
    a_ed = audio.limiter(a_ed)
    full = np.concatenate([a1, a_op, a2, a_ed])
    print("parts (s):", [round(len(p) / SR, 3) for p in (a1, a_op, a2, a_ed)], flush=True)

    # AAC true-peak guard (same procedure as fix_tp.py)
    for it in range(6):
        m4a, d = enc_dec(full)
        n = min(len(d), len(full)); d = d[:n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: n * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max())
        print(f"guard {it}: decoded true peak {tp:.2f} dBTP", flush=True)
        if tp <= TARGET:
            break
        g = np.minimum(1.0, audio.db(TARGET - 0.3) / np.maximum(up, 1e-9))
        L = int(0.03 * SR)
        g = uniform_filter1d(minimum_filter1d(g, size=2 * L + 1), size=L)
        full[:n] *= g
    audio.write_wav(os.path.join(AUD, "full_master.wav"), full)

    # ---------------- video (single concat filter, single re-encode)
    inputs = [os.path.join(SCN, f"{s}.mp4") for s in s1] + [op] + [os.path.join(SCN, f"{s}.mp4") for s in s2] + [ed]
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    fc = []
    for k, p in enumerate(inputs):
        extra = f",tpad=stop_mode=clone:stop_duration={ED_PAD}" if p == ed else ""
        trim = f",trim=duration={op_d if p == op else ed_d}" if p in (op, ed) else ""
        fc.append(f"[{k}:v]{norm}{trim}{extra},setpts=PTS-STARTPTS[v{k}]")
    fc.append("".join(f"[v{k}]" for k in range(len(inputs))) + f"concat=n={len(inputs)}:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(inputs)}:a",
            "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    info = ffprobe(out)
    print({"file": out, "size_MB": round(os.path.getsize(out) / 1e6, 1), "duration": info["format"]["duration"],
           "streams": [(s["codec_name"], s.get("width"), s.get("r_frame_rate"), s.get("nb_read_packets"), s.get("sample_rate")) for s in info["streams"]],
           "loudness": measure(out)})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

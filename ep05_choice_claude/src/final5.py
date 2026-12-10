"""ep05 assembly: pre | OP v3 | main | ED v4.  -> out/ep05_<ts>.mp4 (1080p) + out/ep05_<ts>_確認用.mp4 (720p)."""
import glob, json, os, subprocess, sys, time
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import audio
from common import ROOT, FPS
from scenes5 import Engine, Part, PLAN

SR = audio.SR
B = os.path.join(ROOT, "build"); OUT = os.path.join(ROOT, "out"); CH = os.path.join(B, "chunks")
COMMON = "/home/user/1/yotsunoseki_common/build"
OPED = {"OP": (os.path.join(COMMON, "四つの席_OP_v3_4k.mp4"), 240), "ED": (os.path.join(COMMON, "四つの席_ED_v4_4k.mp4"), 669)}
TARGET_TP = -1.8


def decode(path, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def part_audio(E, part):
    nf = round(PLAN[part]["dur"] * FPS); n = nf * SR // FPS
    x = audio.read_wav(os.path.join(B, "audio", f"{part}.wav"))
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    items = [(t, audio.sfx(nm) * audio.sfx_gain(g)) for t, nm, g in Part(E, part).sfx() if t >= 0]
    fx = audio._place(n / SR + 3, items)[:n]
    return x + fx + audio.bgm_pad(n / SR)[:n], nf


def enc_dec(x):
    w = os.path.join(B, "audio", "full_in.wav"); m = os.path.join(B, "audio", "full.m4a")
    audio.write_wav(w, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1", m], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], capture_output=True, check=True).stdout
    return m, np.frombuffer(raw, np.int16).astype(np.float64) / 32768


def concat_part(part):
    fs = sorted(glob.glob(os.path.join(CH, f"{part}_*.mp4")))
    lst = os.path.join(CH, f"{part}.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in fs))
    out = os.path.join(B, f"{part}_video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    E = Engine()
    a_pre, nf_pre = part_audio(E, "pre"); a_main, nf_main = part_audio(E, "main")
    mm = audio.master(np.concatenate([a_pre, a_main]))
    a_pre, a_main = mm[:len(a_pre)], mm[len(a_pre):]
    n_op, n_ed = OPED["OP"][1] * SR // FPS, OPED["ED"][1] * SR // FPS
    full = np.concatenate([a_pre, decode(OPED["OP"][0], n_op), a_main, decode(OPED["ED"][0], n_ed)])
    for it in range(6):
        m4a, d = enc_dec(full)
        n = min(len(d), len(full)); d = d[:n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: n * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max()); print(f"guard {it}: {tp:.2f} dBTP", flush=True)
        if tp <= TARGET_TP:
            break
        gg = np.minimum(1.0, audio.db(TARGET_TP - 0.3) / np.maximum(up, 1e-9)); L = int(0.03 * SR)
        full[:n] *= uniform_filter1d(minimum_filter1d(gg, size=2 * L + 1), size=L)
    print("LUFS", round(audio.loudness(full), 2), flush=True)

    vids = [concat_part("pre"), OPED["OP"][0], concat_part("main"), OPED["ED"][0]]
    nfs = [nf_pre, OPED["OP"][1], nf_main, OPED["ED"][1]]
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = os.path.join(OUT, f"ep05_{ts}.mp4")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for p in vids:
        cmd += ["-i", p]
    cmd += ["-i", m4a]
    norm = "scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p"
    fc = [f"[{k}:v]{norm},trim=end_frame={nf},setpts=PTS-STARTPTS[v{k}]" for k, nf in enumerate(nfs)]
    fc.append("".join(f"[v{k}]" for k in range(4)) + "concat=n=4:v=1:a=0[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "4:a", "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
            "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    prev = out.replace(".mp4", "_確認用.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "26", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", prev], check=True)
    marks = {"OP": nf_pre / FPS, "main": (nf_pre + 240) / FPS, "ED": (nf_pre + 240 + nf_main) / FPS, "end": sum(nfs) / FPS}
    print(json.dumps({"out": out, "preview": prev, "MB": [round(os.path.getsize(p) / 1e6, 1) for p in (out, prev)], "marks": marks},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

"""ep07 assembly: pre | OP v3red | main | ED v4red.  -> out/ep07_<ts>.mp4 (1080p) + out/ep07_<ts>_確認用.mp4 (720p)."""
import glob, json, os, subprocess, sys, time
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import audio
from common import ROOT, FPS, RS
from engine import Engine
from scenes7 import Part, PLAN

SR = audio.SR
B = os.path.join(ROOT, "build"); OUT = os.path.join(ROOT, "out"); CH = os.path.join(B, "chunks" if RS == 1 else f"chunks_rs{RS:g}")
COMMON = "/home/user/1/yotsunoseki_common/build"
OPED = {"OP": (os.path.join(COMMON, "四つの席_OP_v3red_4k.mp4"), 240), "ED": (os.path.join(COMMON, os.environ.get("ED_FILE", "四つの席_ED_v4red_4k.mp4")), 669)}
TARGET_TP = -1.6
audio.TARGET_LUFS = -17.5
audio.CEIL_DBTP = -2.0
audio.limiter.__defaults__ = (-2.0, 0.004, 0.06)


def master2(x, target=-17.5):
    g = target - audio.loudness(x)
    y = audio.limiter(x * audio.db(g))
    for _ in range(5):
        d = target - audio.loudness(y)
        if abs(d) < 0.05:
            break
        g += d
        y = audio.limiter(x * audio.db(g))
    return y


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
    out = os.path.join(B, f"{part}_video_rs{RS:g}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    E = Engine()
    a_pre, nf_pre = part_audio(E, "pre"); a_main, nf_main = part_audio(E, "main")
    mm = master2(np.concatenate([a_pre, a_main]))
    a_pre, a_main = mm[:len(a_pre)], mm[len(a_pre):]
    print("LUFS pre+main", round(audio.loudness(mm), 2), "TP", round(audio.true_peak_db(mm), 2), flush=True)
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
    print("LUFS full (with OP/ED)", round(audio.loudness(full), 2), flush=True)
    for nm, a, b in (("pre", 0, len(a_pre)), ("main", len(a_pre) + n_op, len(a_pre) + n_op + len(a_main))):
        print("LUFS", nm, round(audio.loudness(full[a:b]), 2), flush=True)

    # video: chunks are copied as-is; only OP/ED are encoded once to the same format, joined as MPEG-TS (no full re-encode)
    w, h = int(1920 * RS), int(1080 * RS)
    crf = os.environ.get("CRF", "17")
    ts_dir = os.path.join(CH, "ts"); os.makedirs(ts_dir, exist_ok=True)
    def to_ts(src, name, nf=None):
        out = os.path.join(ts_dir, name + ".ts")
        if nf is None:
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", out]
        else:
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", f"scale={w}:{h}:flags=lanczos,setsar=1,fps=30,format=yuv420p",
                   "-frames:v", str(nf), "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-f", "mpegts", out]
        subprocess.run(cmd, check=True)
        return out
    order = [to_ts(f, os.path.basename(f)[:-4]) for f in sorted(glob.glob(os.path.join(CH, "pre_*.mp4")))]
    order.append(to_ts(OPED["OP"][0], "OP", OPED["OP"][1]))
    order += [to_ts(f, os.path.basename(f)[:-4]) for f in sorted(glob.glob(os.path.join(CH, "main_*.mp4")))]
    order.append(to_ts(OPED["ED"][0], "ED", OPED["ED"][1]))
    lst = os.path.join(ts_dir, "list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in order))
    nfs = [nf_pre, OPED["OP"][1], nf_main, OPED["ED"][1]]
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = os.path.join(OUT, f"ep07_{ts}" + ("_4K" if RS == 2 else "") + ".mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", m4a,
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out], check=True)
    prev = None
    if not os.environ.get("NO_PREVIEW"):
        prev = out.replace("_4K", "").replace(".mp4", "_確認用.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "27", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", prev], check=True)
    marks = {"OP": nf_pre / FPS, "main": (nf_pre + 240) / FPS, "ED": (nf_pre + 240 + nf_main) / FPS, "end": sum(nfs) / FPS}
    print(json.dumps({"out": out, "preview": prev, "MB": [round(os.path.getsize(p) / 1e6, 1) for p in (out, prev) if p], "marks": marks},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

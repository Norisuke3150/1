"""Post-encode true-peak guard.  python3 fix_tp.py clip_1|clip_2
AAC can overshoot the PCM master. Encode the master, decode it, find where the decoded true peak exceeds
the target, lower the master locally there, repeat; then remux the video stream untouched (-c:v copy)."""
import os
import subprocess
import sys

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

import audio
from assemble import OUT, AUD, CLIPS, measure

TARGET = -1.8      # decoded true peak goal (spec: <= -1.2 dBTP)
TMP = os.path.join(AUD, "tp_tmp")


def enc_dec(x):
    os.makedirs(TMP, exist_ok=True)
    w = os.path.join(TMP, "in.wav"); m = os.path.join(TMP, "a.m4a")
    audio.write_wav(w, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1", m], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], capture_output=True, check=True).stdout
    d = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    return m, d


def main(key):
    wav = os.path.join(AUD, f"{key}_master.wav")
    x = audio.read_wav(wav)
    for it in range(6):
        m, d = enc_dec(x)
        n = min(len(d), len(x))
        # AAC decoder delay: align by cross-correlating the first 30 s
        seg = 24000 * 30
        c = signal.correlate(d[:seg + 4096], x[:seg], mode="valid")
        lag = int(np.argmax(c))
        d = d[lag:lag + n]
        up = np.abs(signal.resample_poly(d, 8, 1))[: len(d) * 8].reshape(-1, 8).max(axis=1)
        tp = 20 * np.log10(up.max())
        print(f"iter {it}: decoded true peak {tp:.2f} dBTP (lag {lag})", flush=True)
        if tp <= TARGET:
            break
        g = np.minimum(1.0, audio.db(TARGET - 0.3) / np.maximum(up, 1e-9))
        L = int(0.03 * audio.SR)
        g = minimum_filter1d(g, size=2 * L + 1)
        g = uniform_filter1d(g, size=L)
        x[:len(g)] *= g
    out = os.path.join(OUT, CLIPS[key]["file"])
    tmp_out = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", m, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-movflags", "+faststart", "-shortest", tmp_out], check=True)
    os.replace(tmp_out, out)
    audio.write_wav(wav, x)
    print(key, "final", measure(out))


if __name__ == "__main__":
    main(sys.argv[1])

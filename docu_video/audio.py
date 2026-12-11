"""音声ロードと無音検出（発声開始点の抽出）."""
import json
import subprocess

import numpy as np

SR = 16000


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def load_mono(path, start=0.0, dur=None, sr=SR):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}"]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def speech_segments(x, sr=SR, hop=0.01, win=0.03, min_sil=0.18, min_speech=0.08, margin_db=14):
    """エネルギーベースの発声区間 [(start, end), ...]（秒）.

    閾値 = ノイズフロア(下位10%) + margin_db。短い無音は連結する。
    """
    h, w = int(sr * hop), int(sr * win)
    n = max(1, (len(x) - w) // h + 1)
    idx = np.arange(n)[:, None] * h + np.arange(w)[None, :]
    idx = np.minimum(idx, len(x) - 1)
    rms = np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    floor = np.percentile(db, 10)
    peak = np.percentile(db, 95)
    thr = max(floor + margin_db, peak - 40)
    voiced = db > thr
    segs, i = [], 0
    while i < n:
        if voiced[i]:
            j = i
            while j < n and voiced[j]:
                j += 1
            segs.append([i * hop, j * hop + win])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_sil:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [(round(a, 3), round(b, 3)) for a, b in merged if b - a >= min_speech], float(thr)


def pauses(segs, min_len=0.25):
    """発声区間の間の無音 [(start, end, length)]."""
    return [(a[1], b[0], b[0] - a[1]) for a, b in zip(segs, segs[1:]) if b[0] - a[1] >= min_len]

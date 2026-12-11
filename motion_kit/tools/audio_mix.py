"""3-layer audio for a motion_kit timeline.

  Track 1  narration : every cue placed at its timeline start, gentle per-cue matching (±3 dB toward the median),
                       whole narration normalised to -14 LUFS.
  Track 2  sfx       : from the runtime's event log (qa_pre.json → events with sfx names), synthesised in sfx.py,
                       same-name hits closer than 120 ms are merged.
  Track 3  bgm       : one bed per chapter mood, cross-faded across chapter boundaries (L-cut: the old mood
                       trails under the new picture), auto-ducked against the narration:
                       -18 dB below the narration level in pauses, -22 dB under speech (attack 120 ms / release 500 ms).
  Mix      : sum → true-peak limiter (-1.5 dBTP, so the AAC file stays under -1.0) → stems + mix (48 kHz).

usage: python3 audio_mix.py --tl timeline.json --root <episode dir> --events qa_pre.json --moods moods.json --outdir build/audio
"""
import argparse
import json
import os
import wave

import numpy as np
import pyloudnorm as pyln
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

import sfx as S

SR = S.SR
meter = pyln.Meter(SR)


def db(x):
    return 10 ** (x / 20)


def lufs(x):
    return meter.integrated_loudness(x)


def read_wav(path):
    w = wave.open(path)
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    x = np.frombuffer(raw, {2: np.int16, 4: np.int32}[sw]).astype(np.float64) / (2 ** (8 * sw - 1))
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g)
    return x


def write_wav(path, x):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()


def true_peak(x):
    return 20 * np.log10(np.max(np.abs(signal.resample_poly(x, 4, 1))) + 1e-12)


def limiter(x, ceil_db=-1.0, look=0.004, release=0.08):
    ceil = db(ceil_db)
    up = np.abs(signal.resample_poly(x, 4, 1))[: len(x) * 4].reshape(-1, 4).max(axis=1)
    g = np.minimum(1.0, ceil / np.maximum(up, 1e-9))
    L, R = max(1, int(look * SR)), max(1, int(release * SR))
    g = minimum_filter1d(g, size=2 * L + R, origin=-(R // 2))
    g = uniform_filter1d(g, size=L)
    g = np.minimum(g, minimum_filter1d(np.minimum(1.0, ceil / np.maximum(up, 1e-9)), size=2 * L + 1))
    return x * g


def narration(tl, root, n):
    xs, L = [], []
    for c in tl["cues"]:
        x = read_wav(os.path.join(root, c["audio"]))
        xs.append(x)
        l = lufs(x) if len(x) > 0.45 * SR else float("nan")
        L.append(l if np.isfinite(l) else float("nan"))
    med = float(np.nanmedian(L))
    out = np.zeros(n)
    for c, x, l in zip(tl["cues"], xs, L):
        g = 0.0 if not np.isfinite(l) else float(np.clip(med - l, -3, 3))
        i = int(round(c["start"] * SR)); j = min(n, i + len(x))
        out[i:j] += x[: j - i] * db(g)
    return out * db(-14.0 - lufs(out))


def sfx_track(events, n, total):
    out = np.zeros(n)
    last = {}
    hits = 0
    for e in sorted(events, key=lambda e: e["t"]):
        name = e.get("sfx")
        if not name or e["t"] < 0 or e["t"] >= total:
            continue
        if e["t"] - last.get(name, -9) < 0.12:
            continue
        last[name] = e["t"]
        x = S.sfx(name) * db(e.get("gain", 0) or 0)
        i = int(e["t"] * SR); j = min(n, i + len(x))
        out[i:j] += x[: j - i]
        hits += 1
    return out, hits


def voice_env(nar):
    """1 where somebody speaks (with 150 ms hangover), 0 in pauses."""
    hop = int(0.02 * SR)
    rms = np.sqrt(np.maximum(uniform_filter1d(nar ** 2, size=hop), 0.0))
    act = (20 * np.log10(rms + 1e-9) > -42).astype(float)
    act = maximum_filter1d(act, size=int(0.15 * SR))
    return act


def bgm_track(tl, moods, nar, n):
    """mood beds per chapter (section → mood), 2.5 s equal-power cross-fades, then ducking against the narration."""
    total = n / SR
    secs = []
    for c in tl["cues"]:
        if not secs or secs[-1][1] != c["section"]:
            secs.append([c["start"] if secs else 0.0, c["section"]])
    beds = {}
    out = np.zeros(n)
    xf = 2.5
    for k, (t0, sec) in enumerate(secs):
        mood = moods.get(sec, moods.get("default", "neutral"))
        if mood not in beds:
            beds[mood] = S.bed(mood, total + 1, seed=3 + len(beds))[:n]
        t1 = secs[k + 1][0] if k + 1 < len(secs) else total
        w = np.zeros(n)
        tt = np.arange(n) / SR
        a = 1 if k == 0 else np.clip((tt - (t0 - xf / 2)) / xf, 0, 1)
        b = 1 if k + 1 == len(secs) else np.clip(((t1 + xf / 2) - tt) / xf, 0, 1)
        w = np.sin(0.5 * np.pi * np.minimum(a, b))  # equal-power
        out += beds[mood] * w
    # level: -18 dB (pauses) / -22 dB (speech) relative to the narration loudness
    nl = lufs(nar)
    act = voice_env(nar)
    target = np.where(act > 0.5, nl - 22.0, nl - 18.0)
    # attack 120 ms (going down), release 500 ms (coming back up): one-pole smoothing in dB
    g = np.empty(n)
    cur = target[0]
    a_dn, a_up = np.exp(-1 / (0.12 * SR)), np.exp(-1 / (0.5 * SR))
    # vectorised-ish: process in 10 ms steps
    step = int(0.01 * SR)
    for i in range(0, n, step):
        tg = target[i]
        k = a_dn ** step if tg < cur else a_up ** step
        nxt = tg + (cur - tg) * k
        g[i:i + step] = np.linspace(cur, nxt, len(g[i:i + step]), endpoint=False)
        cur = nxt
    base = lufs(out)
    out = out * db(g - base)
    fi = int(1.5 * SR)
    out[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    out[-fi:] *= np.linspace(1, 0, fi) ** 2
    return out, act


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tl", required=True); ap.add_argument("--root", required=True)
    ap.add_argument("--events", required=True); ap.add_argument("--moods", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    tl = json.load(open(a.tl, encoding="utf-8"))
    ev = json.load(open(a.events, encoding="utf-8"))["events"]
    moods = json.load(open(a.moods, encoding="utf-8"))
    n = int(round(tl["total"] * SR))
    nar = narration(tl, a.root, n)
    fx, hits = sfx_track(ev, n, tl["total"])
    bgm, act = bgm_track(tl, moods, nar, n)
    mix = limiter(nar + fx + bgm, -1.5)   # 0.5 dB headroom for AAC overshoot (post-QA checks -1.0 dBTP on the encoded file)
    fade = int(tl.get("fade", 1.6) * SR)
    mix[-fade:] *= np.linspace(1, 0, fade) ** 2
    os.makedirs(a.outdir, exist_ok=True)
    for nm, x in (("t1_narration", nar), ("t2_sfx", fx), ("t3_bgm", bgm), ("mix", mix)):
        write_wav(os.path.join(a.outdir, nm + ".wav"), x)
    speech = act > 0.5
    rep = dict(narration_lufs=round(lufs(nar), 2), mix_lufs=round(lufs(mix), 2), mix_tp=round(true_peak(mix), 2),
               sfx_hits=hits, sfx_lufs=round(lufs(fx), 2) if np.any(fx) else None,
               bgm_vs_narration_in_speech_lu=round(lufs(bgm[speech]) - lufs(nar[speech]), 1),
               bgm_vs_narration_in_pauses_lu=round(lufs(bgm[~speech]) - lufs(nar), 1) if (~speech).sum() > SR else None)
    json.dump(rep, open(os.path.join(a.outdir, "audio_report.json"), "w"), indent=1)
    print(json.dumps(rep))


if __name__ == "__main__":
    main()

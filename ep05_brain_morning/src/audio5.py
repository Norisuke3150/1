"""第5講 audio: narration WAVs on the programme clock (from 0.0 s, under the OP) + three quiet action sounds
(Part 6, Part 9, Part 10②) + a very low pad. 48 kHz stereo, mastered to -14 LUFS, true peak ≤ -1.0 dBTP after AAC.
Voice first: every sound effect is moved off word onsets and kept well below the voice."""
import json
import os

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

from common5 import ROOT, AUD, SEG, PARTS, END, OP_DUR

SR = 48000
TARGET_LUFS = -14.0
CEIL = -1.6            # limiter ceiling (dBTP) before AAC; the decoded file is checked against -1.0
_meter = pyln.Meter(SR)
ASR = json.load(open(os.path.join(ROOT, "build", "asr.json"), encoding="utf-8"))


def db(x):
    return 10 ** (x / 20)


def loudness(x):
    return _meter.integrated_loudness(x if x.ndim == 1 else x)


def true_peak_db(x):
    m = x if x.ndim == 1 else np.abs(x).max(axis=1)
    up = np.abs(signal.resample_poly(x if x.ndim == 1 else x[:, 0], 4, 1))
    return 20 * np.log10(max(up.max(), np.abs(m).max(), 1e-9))


def narration_track():
    n = int(round(END * SR))
    y = np.zeros(n)
    for pid in PARTS:
        s = SEG[pid]
        x, sr = sf.read(os.path.join(AUD, s["file"]))
        x = signal.resample_poly(x, SR, sr)
        i = int(round(s["start_sec"] * SR))
        y[i:i + len(x)] += x[: n - i]
    return y


def onsets():
    """programme-clock times of word-ish onsets: first char after any pause >= 0.12 s, plus every char time."""
    ts = []
    for pid in PARTS:
        d = ASR[f"ep05_{pid}.wav"]
        st = SEG[pid]["start_sec"]
        ts.extend(st + t for t in d["t"])
    return np.array(sorted(ts))


def off_onset(t, ons, guard=0.14, search=0.12):
    """move t (≤ ±search s) to the spot farthest from any spoken character onset."""
    best, bd = t, -1
    for dt in np.linspace(-search, search, 13):
        c = t + dt
        d = np.min(np.abs(ons - c))
        if d > bd + 1e-6 or (abs(d - bd) < 1e-6 and abs(dt) < abs(best - t)):
            best, bd = c, d
    return best, bd


# ---------------------------------------------------------------- sound effects (synthesised, short)
def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.004, r=None):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r:
        nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def sfx(name):
    rng = np.random.default_rng(7)
    if name == "beep_stop":      # ピピッ — then stopped (a soft click)
        out = []
        for k in range(2):
            t = _t(0.07)
            out.append(np.sin(2 * np.pi * 2350 * t) * _env(len(t), 0.003, 0.02))
            out.append(np.zeros(int(0.05 * SR)))
        click = rng.standard_normal(int(0.012 * SR)) * np.linspace(1, 0, int(0.012 * SR)) ** 3
        click = signal.lfilter(*signal.butter(2, [800 / (SR / 2), 4000 / (SR / 2)], "band"), click)
        x = np.concatenate(out + [np.zeros(int(0.04 * SR)), click * 1.6])
        return x * 0.30
    if name == "curtain":        # シャーッ — rings sliding on the rod, a soft cloth swish
        n = int(0.75 * SR)
        x = rng.standard_normal(n)
        x = signal.lfilter(*signal.butter(2, [1800 / (SR / 2), 7000 / (SR / 2)], "band"), x)
        env = np.sin(np.linspace(0, np.pi, n)) ** 1.5
        rings = np.zeros(n)
        for k in range(6):
            i = int((0.05 + 0.1 * k) * SR)
            tt = _t(0.03)
            rings[i:i + len(tt)] += np.sin(2 * np.pi * (3100 + 150 * k) * tt) * np.exp(-tt * 120)
        return (x * env * 0.10 + rings * 0.05)
    if name == "cup_down":       # コトッ — a ceramic cup set on a wooden table
        t = _t(0.22)
        body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 38) + 0.5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 55)
        tick = rng.standard_normal(len(t)) * np.exp(-t * 220)
        tick = signal.lfilter(*signal.butter(2, [1500 / (SR / 2), 6000 / (SR / 2)], "band"), tick)
        return (body * 0.45 + tick * 0.35) * _env(len(t), 0.001)
    raise KeyError(name)


SFX_DB = -9.0      # relative trim; the effects stay well under the voice


def pad(dur):
    """a very low warm pad (two slow chords), fades in after the OP and out at the end."""
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for f, a in ((110.0, 1.0), (164.8, 0.6), (220.0, 0.45), (277.2, 0.3)):
        y += a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.05 * t))
    y *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 23.0) ** 2
    y = signal.lfilter(*signal.butter(2, 900 / (SR / 2)), y)
    fi = np.clip((t - OP_DUR) / 4.0, 0, 1)
    fo = np.clip((dur - 1.2 - t) / 3.0, 0, 1)
    return y * fi * fo


def limiter(x, ceil_db=CEIL, look=0.003, release=0.08):
    ceil = db(ceil_db)
    mono = np.abs(x).max(axis=1) if x.ndim == 2 else np.abs(x)
    src = x[:, 0] if x.ndim == 2 else x
    up = np.abs(signal.resample_poly(src, 4, 1))[: len(src) * 4].reshape(-1, 4).max(axis=1)
    pk = np.maximum(up, mono)
    g = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    L = max(1, int(look * SR)); R = max(1, int(release * SR))
    g = minimum_filter1d(g, size=2 * L + R, origin=-(R // 2))
    g = uniform_filter1d(g, size=L)
    g = np.minimum(g, minimum_filter1d(np.minimum(1.0, ceil / np.maximum(pk, 1e-9)), size=2 * L + 1))
    return x * (g[:, None] if x.ndim == 2 else g)


def build(cues):
    """cues: [(name, time, pan)] → (stereo float array, report)."""
    narr = narration_track()
    n = len(narr)
    ons = onsets()
    L = narr.copy(); R = narr.copy()
    rep = []
    for name, t, pan in cues:
        t2, gap = off_onset(t, ons)
        x = sfx(name) * db(SFX_DB)
        i = int(round(t2 * SR))
        m = min(len(x), n - i)
        gl, gr = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        L[i:i + m] += x[:m] * gl * 1.414; R[i:i + m] += x[:m] * gr * 1.414
        rep.append(dict(sfx=name, asked=round(t, 3), placed=round(t2, 3), clear_of_onset_s=round(float(gap), 3)))
    p = pad(n / SR) * db(-37)
    y = np.stack([L + p, R + p], axis=1)
    return y, rep


def master(y):
    g = TARGET_LUFS - loudness(y)
    z = limiter(y * db(g))
    for _ in range(3):
        g += TARGET_LUFS - loudness(z)
        z = limiter(y * db(g))
    return z

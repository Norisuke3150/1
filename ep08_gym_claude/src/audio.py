"""Audio: narration levelling, synthesized soft SFX, ambient BGM pad, mastering (loudness + true-peak limiter)."""
import functools
import os
import wave

import numpy as np
import pyloudnorm as pyln
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

from common import SCRIPT, FPS, ROOT, wav_path

SR = 24000
NARR_LUFS = -17.0
TARGET_LUFS = -17.0
CEIL_DBTP = -2.8          # limiter ceiling (spec max -1.2 dBTP; extra margin for AAC overshoot)
BGM_DB = -28        # ep03: -28 (pad RMS)
SFX_DB = -18        # -18
_rng = np.random.default_rng(7)


def db(x):
    return 10 ** (x / 20)


def read_wav(path):
    with wave.open(path) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2, path
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    return x


def write_wav(path, x, bits=16):
    x = np.clip(x, -1, 1 - 1 / 32768)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).round().astype(np.int16).tobytes())


# ------------------------------------------------------------------ SFX synthesis
def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.005, r=None, shape=4.0):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-shape * t / (n / SR)) if r is None else np.exp(-t / r)
    return att * dec


def _noise(d):
    return _rng.standard_normal(int(d * SR))


def _bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, min(hi, SR / 2 - 200)], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, fs=SR, output="sos"), x)


def _sweep(f0, f1, d):
    t = _t(d)
    f = np.geomspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _bell(freqs, d, decay, amps=None):
    t = _t(d)
    amps = amps or [1.0] * len(freqs)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / (decay * (1 - 0.15 * i))) for i, (f, a) in enumerate(zip(freqs, amps)))
    return x * np.clip(t / 0.004, 0, 1)


def _cat(*parts, gap=0.0):
    out = []
    for p in parts:
        out.append(p); out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


def _place(total, items):
    """items: (time, array)."""
    out = np.zeros(int(total * SR))
    for t0, a in items:
        i = int(t0 * SR); j = min(len(out), i + len(a))
        out[i:j] += a[: j - i]
    return out


def _scribble(d, rate=9):
    t = _t(d)
    x = _bp(_noise(d), 1800, 6500)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * rate * t + 2 * np.sin(2 * np.pi * 2.3 * t))
    return x * am ** 2 * np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.08, 0, 1)


@functools.lru_cache(None)
def sfx(name):
    if name == "pop":
        x = _sweep(720, 330, 0.09) * _env(int(0.09 * SR), 0.002)
    elif name == "soft_pop":
        x = _sweep(460, 260, 0.12) * _env(int(0.12 * SR), 0.004)
    elif name in ("drop", "thud"):
        d = 0.22
        x = _sweep(150, 70, d) * _env(int(d * SR), 0.002, shape=6) + 0.25 * _lp(_noise(d), 900) * _env(int(d * SR), 0.001, shape=20)
    elif name == "stamp":
        d = 0.25
        x = _sweep(180, 80, d) * _env(int(d * SR), 0.001, shape=7) + 0.4 * _bp(_noise(d), 800, 3000) * _env(int(d * SR), 0.001, shape=30)
    elif name == "book_close":
        d = 0.3
        x = _sweep(130, 60, d) * _env(int(d * SR), 0.002, shape=6) + 0.6 * _lp(_noise(d), 2500) * _env(int(d * SR), 0.001, shape=18)
    elif name == "paper":
        d = 0.32
        t = _t(d)
        x = _bp(_noise(d), 2000, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d) ** 1.5
    elif name == "page":
        d = 0.42
        t = _t(d)
        x = _bp(_noise(d), 1200, 6000) * np.sin(np.pi * t / d) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 17 * t))
    elif name == "card":
        d = 0.09
        x = _bp(_noise(d), 2500, 8000) * _env(int(d * SR), 0.002, shape=5)
    elif name == "crumple":
        d = 0.7
        parts = [(_rng.uniform(0, d - 0.05), _bp(_noise(0.03), 1500, 7000) * _env(int(0.03 * SR), 0.001)) for _ in range(28)]
        x = _place(d, parts) * np.sin(np.pi * _t(d) / d)
    elif name in ("draw", "write"):
        x = _scribble(0.65 if name == "draw" else 1.3)
    elif name == "draw_down":
        d = 0.5
        x = _bp(_noise(d), 600, 3000) * np.sin(np.pi * _t(d) / d) ** 2 * 0.8 + 0.3 * _sweep(500, 220, d) * _env(int(d * SR), 0.01)
    elif name == "chime_soft":
        x = _bell([880, 1320, 1760], 1.4, 0.45, [1, 0.4, 0.15])
        x *= np.clip(_t(1.4) / 0.02, 0, 1)
    elif name == "chime":
        x = _cat(_bell([1046.5, 2093], 0.25, 0.4, [1, 0.25])[: int(0.14 * SR)], _bell([1568, 3136], 1.4, 0.5, [1, 0.2]))
    elif name == "desk_bell":
        x = _cat(_bell([2093, 3140, 4186], 1.2, 0.5, [1, 0.45, 0.2]))
    elif name == "send":
        x = _sweep(600, 1500, 0.16) * _env(int(0.16 * SR), 0.004, shape=3)
    elif name == "buzz":
        tt = _t(0.5); x = np.sin(2 * np.pi * 150 * tt) * (np.sin(2 * np.pi * 12 * tt) > 0) * 0.6
    elif name == "thud":
        x = _lp(_noise(0.18), 300) * _env(int(0.18 * SR), 0.002, shape=6)
    elif name == "ding":
        x = _bell([1318.5, 2637], 1.0, 0.35, [1, 0.2])
    elif name == "chapter":
        d = 1.2
        w = _bp(_noise(d), 300, 2500) * np.sin(np.pi * _t(d) / d) ** 2 * 0.5
        x = _place(1.8, [(0, w), (0.35, 0.8 * _bell([659.3, 987.8, 1318.5], 1.4, 0.5, [1, 0.6, 0.25]))])
    elif name == "sparkle":
        notes = [1568, 2093, 2637, 3136]
        x = _place(0.9, [(i * 0.06, _bell([f], 0.6, 0.18) * 0.7) for i, f in enumerate(notes)])
    elif name == "whoosh":
        d = 0.5
        t = _t(d)
        n = _noise(d)
        sos_lo = _bp(n, 400, 1600); sos_hi = _bp(n, 1500, 5000)
        k = t / d
        x = (sos_lo * (1 - k) + sos_hi * k) * np.sin(np.pi * k) ** 2
    elif name == "whoosh_low":
        d = 0.75
        x = _lp(_noise(d), 700) * np.sin(np.pi * _t(d) / d) ** 2
    elif name in ("tick", "switch"):
        c = _bp(_noise(0.012), 2000, 6000) * _env(int(0.012 * SR), 0.0005)
        x = _cat(c, c * 0.7, gap=0.06) if name == "switch" else c
    elif name == "clink":
        x = _bell([2490, 3720, 5100], 0.5, 0.12, [1, 0.6, 0.3])
    elif name == "sip":
        d = 0.35
        x = _bp(_noise(d), 300, 1500) * np.sin(np.pi * _t(d) / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * _t(d)))
    elif name == "squeeze":
        d = 0.32
        t = _t(d)
        x = np.sin(2 * np.pi * np.cumsum(520 + 120 * np.sin(2 * np.pi * 6 * t)) / SR) * np.sin(np.pi * t / d) * 0.6
        x += 0.3 * _lp(_noise(d), 1200) * np.sin(np.pi * t / d)
    elif name == "tighten":
        d = 0.35
        t = _t(d)
        x = _bp(_noise(d), 1500, 5000) * np.sin(np.pi * t / d) ** 2 * 0.7 + 0.3 * _sweep(700, 1100, d) * np.sin(np.pi * t / d)
    elif name == "flutter":
        d = 0.7
        t = _t(d)
        x = _bp(_noise(d), 900, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * np.sin(np.pi * t / d)
    elif name == "fade_down":
        d = 1.0
        x = _sweep(620, 210, d) * np.sin(np.pi * _t(d) / d) * 0.7
    elif name == "question":
        x = _cat(_sweep(520, 520, 0.12) * _env(int(0.12 * SR), 0.01, shape=3), _sweep(560, 820, 0.22) * _env(int(0.22 * SR), 0.01, shape=3), gap=0.03)
    elif name == "rewind":
        d = 0.6
        x = _sweep(300, 1400, d) * np.sin(np.pi * _t(d) / d) * 0.5 + 0.3 * _bp(_noise(d), 1000, 4000) * np.sin(np.pi * _t(d) / d)
    elif name == "grid":
        c = _bp(_noise(0.01), 2500, 7000) * _env(int(0.01 * SR), 0.0005)
        x = _place(0.9, [(i * 0.07, c * (0.5 + 0.5 * _rng.random())) for i in range(12)])
    elif name == "alarm":
        b = np.sin(2 * np.pi * 1760 * _t(0.07)) * np.sin(np.pi * _t(0.07) / 0.07)
        x = _place(1.3, [(i * 0.1 + (0.3 if i >= 4 else 0), b) for i in range(8)]) * 0.6
    elif name == "timer":          # kitchen timer: three double-beeps
        b = np.sin(2 * np.pi * 2350 * _t(0.06)) * np.sin(np.pi * _t(0.06) / 0.06)
        x = _place(1.5, [(k * 0.5 + i * 0.11, b) for k in range(3) for i in range(2)]) * 0.55
    elif name == "timer_set":      # dial clicks
        c = _bp(_noise(0.012), 2200, 6500) * _env(int(0.012 * SR), 0.0005)
        x = _place(0.7, [(i * 0.07, c * (0.7 + 0.3 * (i % 2))) for i in range(9)])
    elif name == "zipper":
        d = 0.55
        t = _t(d)
        teeth = (np.sin(2 * np.pi * (70 + 60 * t / d) * t) > 0.6).astype(float)
        x = _bp(_noise(d), 1500, 7000) * (0.35 + 0.65 * teeth) * np.sin(np.pi * t / d) ** 0.8
    elif name == "vibe":
        tt = _t(0.6); x = np.sin(2 * np.pi * 170 * tt) * ((tt % 0.3) < 0.22) * 0.5 * np.sin(np.pi * tt / 0.6)
    elif name == "clock_tick":
        c = _bp(_noise(0.015), 1500, 5000) * _env(int(0.015 * SR), 0.0005)
        x = _place(4.1, [(i * 1.0, c * (1.0 if i % 2 == 0 else 0.8)) for i in range(5)])
    elif name == "train":
        d = 3.0
        t = _t(d)
        x = _lp(_noise(d), 600) * np.sin(np.pi * t / d) ** 1.5 * (0.7 + 0.3 * (np.sin(2 * np.pi * 3.2 * t) > 0.7))
    elif name == "sigh":
        d = 0.9
        t = _t(d)
        x = _bp(_noise(d), 250, 1400) * np.sin(np.pi * t / d) ** 1.5 * np.exp(-t * 1.2)
    else:
        raise KeyError(name)
    x = np.asarray(x, dtype=np.float64)
    fade = min(len(x), int(0.01 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)
    return x / (np.max(np.abs(x)) + 1e-9)


def sfx_gain(g):
    """Scene gains are relative (-4 … -9); map them around the spec's SFX level."""
    return db(SFX_DB + 0.6 * (g + 7))


# ------------------------------------------------------------------ narration
_meter = pyln.Meter(SR)


def loudness(x):
    return _meter.integrated_loudness(x)


@functools.lru_cache(None)
def narration(sid):
    x = read_wav(wav_path(sid))
    return x * db(NARR_LUFS - loudness(x))




def scene_audio(scene, n_frames):
    n = n_frames * SR // FPS
    out = np.zeros(n)
    if scene.wav:
        x = narration(scene.sid)
        i = int(round(scene.pb * SR))
        j = min(n, i + len(x))
        out[i:j] += x[: j - i]
    for t0, name, g in scene.sfx:
        a = sfx(name) * sfx_gain(g)
        i = int(max(0, t0) * SR)
        if i >= n:
            continue
        j = min(n, i + len(a))
        out[i:j] += a[: j - i]
    return out


# ------------------------------------------------------------------ BGM
def bgm_pad(dur, seed=3):
    """Quiet ambient pad: two slowly alternating chords, detuned sines, gentle low-pass, RMS at BGM_DB."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    chords = [[110.0, 164.81, 261.63, 329.63, 493.88],   # Am(add9)-ish
              [87.31, 130.81, 261.63, 329.63, 440.0]]     # Fmaj7
    period = 12.0
    ph = (t % (2 * period)) / (2 * period)
    w0 = 0.5 + 0.5 * np.cos(2 * np.pi * ph)               # smooth crossfade
    x = np.zeros_like(t)
    for ci, ch in enumerate(chords):
        w = w0 if ci == 0 else 1 - w0
        for k, f in enumerate(ch):
            for det in (-0.6, 0.6):
                p = rng.uniform(0, 2 * np.pi)
                lfo = 0.75 + 0.25 * np.sin(2 * np.pi * rng.uniform(0.03, 0.08) * t + p)
                x += w * lfo * np.sin(2 * np.pi * (f + det) * t + p) / (1 + 0.35 * k)
    x = _lp(x, 1400)
    x *= db(BGM_DB) / np.sqrt(np.mean(x ** 2))
    fi = int(2.0 * SR)
    x[:fi] *= np.linspace(0, 1, fi); x[-fi:] *= np.linspace(1, 0, fi)
    return x


# ------------------------------------------------------------------ mastering
def true_peak_db(x):
    up = signal.resample_poly(x, 8, 1)
    return 20 * np.log10(np.max(np.abs(up)) + 1e-12)


def limiter(x, ceil_db=CEIL_DBTP, look=0.004, release=0.06):
    ceil = db(ceil_db)
    up = np.abs(signal.resample_poly(x, 8, 1))
    pk = up[: len(x) * 8].reshape(-1, 8).max(axis=1)
    pk = np.maximum(pk, np.abs(x))
    g = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    L = max(1, int(look * SR)); R = max(1, int(release * SR))
    g = minimum_filter1d(g, size=2 * L + R, origin=-(R // 2))
    g = uniform_filter1d(g, size=L)
    g = np.minimum(g, minimum_filter1d(np.minimum(1.0, ceil / np.maximum(pk, 1e-9)), size=2 * L + 1))
    return x * g


def master(x):
    g = TARGET_LUFS - loudness(x)
    y = limiter(x * db(g))
    g += 0.8 * (TARGET_LUFS - loudness(y))      # compensate the level the limiter took away
    y = limiter(x * db(g))
    for _ in range(2):
        if true_peak_db(y) <= CEIL_DBTP + 0.05:
            break
        y = limiter(y)
    return y

"""Synthesised SFX + chapter BGM beds (48 kHz, no external samples, deterministic).

SFX names used by the runtime components:
  type_click marker count card pop rise draw zoom tick whoosh whoosh_deep stamp subbass riser sting
"""
import functools

import numpy as np
from scipy import signal

SR = 48000
_rng = np.random.default_rng(11)


def db(x):
    return 10 ** (x / 20)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.003, r=None, shape=4.0):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na) ** 2
    if r is None:
        e *= np.exp(-shape * np.linspace(0, 1, n))
    else:
        nr = min(n, int(r * SR))
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def _noise(d, seed=0):
    return np.random.default_rng(seed).standard_normal(int(d * SR))


def _bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], "band")
    return signal.lfilter(b, a, x)


def _lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def _hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def _sweep_noise(d, f0, f1, q=0.35, seed=0):
    """band-pass noise whose centre glides f0→f1 (whoosh). processed in short blocks."""
    n = _noise(d, seed)
    out = np.zeros_like(n)
    B = 512
    for i in range(0, len(n), B):
        u = i / len(n)
        fc = f0 * (f1 / f0) ** (0.5 - 0.5 * np.cos(np.pi * u))
        lo, hi = max(40, fc * (1 - q)), min(SR / 2 - 100, fc * (1 + q))
        b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
        seg = n[max(0, i - 2048): i + B]
        out[i:i + B] = signal.lfilter(b, a, seg)[-len(n[i:i + B]):]
    return out


def _norm(x, peak_db):
    return x / (np.max(np.abs(x)) + 1e-12) * db(peak_db)


# peak level (dBFS) of each effect before the event's own gain
LEVEL = dict(type_click=-30, marker=-27, count=-33, card=-26, pop=-27, rise=-31, draw=-31, zoom=-27, tick=-29,
             whoosh=-21, whoosh_deep=-20, stamp=-15, subbass=-14, riser=-24, sting=-20)


@functools.lru_cache(None)
def sfx(name):
    t = None
    if name == "type_click":          # soft key/tick for a phrase landing
        d = 0.05; x = _bp(_noise(d, 1), 1800, 5200) * _env(int(d * SR), 0.0008, shape=18)
        x += 0.5 * np.sin(2 * np.pi * 950 * _t(d)) * _env(int(d * SR), 0.0005, shape=30)
    elif name == "marker":            # felt-tip swipe
        d = 0.42; x = _sweep_noise(d, 2600, 4200, 0.25, 2) * _env(int(d * SR), 0.05, r=0.15)
    elif name == "count":             # fast run of tiny ticks that slows down (count-up)
        d = 1.0; x = np.zeros(int(d * SR)); tt = 0.0; k = 0
        while tt < 0.95:
            i = int(tt * SR); c = _bp(_noise(0.012, 10 + k), 3000, 7000) * _env(int(0.012 * SR), 0.0003, shape=20)
            x[i:i + len(c)] += c * (1 - 0.6 * tt); tt += 0.028 + 0.11 * tt ** 2; k += 1
    elif name == "card":              # card slide / flip
        d = 0.32; x = _sweep_noise(d, 900, 2600, 0.5, 3) * _env(int(d * SR), 0.02, r=0.12)
    elif name == "pop":
        d = 0.12; tt = _t(d); f = 520 * np.exp(-tt * 18) + 260
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(int(d * SR), 0.001, shape=9)
    elif name == "rise":              # bar growing
        d = 0.8; tt = _t(d); f = 180 + 260 * (tt / d) ** 1.5
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(int(d * SR), 0.15, r=0.3) * 0.6 + 0.3 * _sweep_noise(d, 400, 1600, 0.4, 5) * _env(int(d * SR), 0.2, r=0.3)
    elif name == "draw":              # pen line / border draw
        d = 1.0; x = _sweep_noise(d, 1500, 2400, 0.3, 6) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * _t(d)) ** 2) * _env(int(d * SR), 0.08, r=0.3)
    elif name == "zoom":              # map zoom: airy rising whoosh
        d = 1.6; x = _sweep_noise(d, 300, 2200, 0.4, 7) * _env(int(d * SR), 0.6, r=0.6)
    elif name == "tick":
        d = 0.03; x = _bp(_noise(d, 8), 2500, 6000) * _env(int(d * SR), 0.0005, shape=25)
    elif name == "whoosh":            # 3D camera move
        d = 0.85; x = _sweep_noise(d, 350, 3000, 0.45, 9) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.5
        x = x + 0.5 * _sweep_noise(d, 180, 700, 0.5, 19) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2
    elif name == "whoosh_deep":
        d = 1.1; x = _sweep_noise(d, 120, 1400, 0.5, 12) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.4
    elif name == "stamp":             # thud + paper slap
        d = 0.45; tt = _t(d); f = 95 * np.exp(-tt * 9) + 48
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(int(d * SR), 0.001, shape=7)
        slap = 0.35 * _bp(_noise(0.06, 13), 700, 3500) * _env(int(0.06 * SR), 0.0005, shape=10)
        x[:len(slap)] += slap
    elif name == "subbass":           # tension sub drop
        d = 1.8; tt = _t(d); f = 62 * np.exp(-tt * 0.9) + 30
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(int(d * SR), 0.01, r=0.9)
    elif name == "riser":
        d = 2.0; x = _sweep_noise(d, 400, 6000, 0.3, 14) * np.linspace(0, 1, int(d * SR)) ** 2.5 * _env(int(d * SR), 0.01, r=0.05)
    elif name == "sting":             # title sting: soft chord hit
        d = 2.4; tt = _t(d); x = sum(np.sin(2 * np.pi * f * tt) / (1 + i) for i, f in enumerate((146.8, 220.0, 293.7, 440.0, 587.3)))
        x = _lp(x, 2500) * _env(int(d * SR), 0.004, shape=3.2)
    else:
        raise KeyError(name)
    x = np.asarray(x, dtype=np.float64)
    fo = min(len(x), int(0.004 * SR))
    x[-fo:] *= np.linspace(1, 0, fo)
    return _norm(x, LEVEL.get(name, -26))


# ------------------------------------------------------------------ BGM beds per mood
MOODS = {
    # chords (Hz), pulse bpm (0 = none), low-pass, sub drone level
    "tension": dict(chords=[[73.4, 110.0, 146.8, 174.6, 220.0], [69.3, 103.8, 138.6, 164.8, 207.7]], period=8.0, bpm=64, lp=1100, sub=0.55),
    "neutral": dict(chords=[[110.0, 164.8, 261.6, 329.6, 493.9], [87.3, 130.8, 261.6, 329.6, 440.0]], period=12.0, bpm=0, lp=1500, sub=0.0),
    "drive": dict(chords=[[98.0, 146.8, 196.0, 246.9, 293.7], [87.3, 130.8, 174.6, 220.0, 261.6]], period=6.0, bpm=96, lp=1800, sub=0.25),
    "reflect": dict(chords=[[130.8, 196.0, 261.6, 329.6, 392.0], [110.0, 164.8, 220.0, 277.2, 329.6]], period=14.0, bpm=0, lp=1300, sub=0.0),
}


def bed(mood, dur, seed=3):
    m = MOODS[mood]
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    P = m["period"]
    w0 = 0.5 + 0.5 * np.cos(2 * np.pi * (t % (2 * P)) / (2 * P))
    x = np.zeros_like(t)
    for ci, ch in enumerate(m["chords"]):
        w = w0 if ci == 0 else 1 - w0
        for k, f in enumerate(ch):
            for det in (-0.5, 0.5):
                p = rng.uniform(0, 2 * np.pi)
                lfo = 0.75 + 0.25 * np.sin(2 * np.pi * rng.uniform(0.03, 0.08) * t + p)
                x += w * lfo * np.sin(2 * np.pi * (f + det) * t + p) / (1 + 0.35 * k)
    x = _lp(x, m["lp"])
    if m["sub"]:
        x += m["sub"] * 2.2 * np.sin(2 * np.pi * m["chords"][0][0] / 2 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    if m["bpm"]:      # soft muted pulse (heartbeat-like in tension)
        beat = 60 / m["bpm"]
        pulse = np.zeros_like(t)
        k = _lp(np.sin(2 * np.pi * 55 * _t(0.25)) * _env(int(0.25 * SR), 0.004, shape=9), 400)
        for i in range(int(dur / beat)):
            j = int(i * beat * SR)
            seg = pulse[j:j + len(k)]
            seg += k[:len(seg)] * (1.0 if i % 2 == 0 else 0.6)
        x += 1.4 * pulse
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 0.1

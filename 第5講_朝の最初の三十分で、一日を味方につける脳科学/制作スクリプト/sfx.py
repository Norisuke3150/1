# -*- coding: utf-8 -*-
"""Part 6 SFX only: alarm beep-stop / curtain swish / mug set down. Writes 48k stereo track + events."""
import os, sys, json, wave, numpy as np
os.environ.setdefault('EP05_ASR', '/tmp/claude-0/s/559726090534/scratchpad/ep05/asr.json')
sys.path.insert(0, os.path.dirname(__file__))
import scenes, lib
SR = 48000
rng = np.random.default_rng(5)


def env(n, a=0.002, d=0.08):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def beep():          # ピピッ (two short beeps, then silence = stopped)
    out = np.zeros(int(0.32 * SR))
    for st in (0.0, 0.13):
        n = int(0.08 * SR); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * 2093 * t) * np.minimum(1, t / 0.003) * np.minimum(1, (0.08 - t) / 0.01)
        i = int(st * SR); out[i:i + n] += s
    return out


def swish():         # シャーッ (filtered noise, rising then falling)
    n = int(0.75 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    y = np.zeros(n); a = 0.0
    for i in range(n):                       # one-pole low-pass with moving cutoff
        k = 0.08 + 0.25 * (t[i] / 0.75)
        a += k * (x[i] - a); y[i] = a
    y = y - np.convolve(y, np.ones(30) / 30, 'same')   # remove rumble
    e = np.sin(np.pi * np.clip(t / 0.75, 0, 1)) ** 1.5
    return y * e


def thud():          # コトッ
    n = int(0.22 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (230 - 80 * t) * t) * env(n, 0.002, 0.04)
    s += rng.standard_normal(n) * env(n, 0.0005, 0.006) * 0.35
    return s


PEAK = dict(beep=-24, swish=-26, thud=-20)


def make(k):
    s = dict(beep=beep, swish=swish, thud=thud)[k]()
    return s / np.max(np.abs(s)) * 10 ** (PEAK[k] / 20)


if __name__ == '__main__':
    TL = json.load(open('/tmp/claude-0/s/559726090534/scratchpad/ep05/src/z1/ep05_audio_timeline.json'))
    st = {s['file']: s['start_sec'] for s in TL['segments']}
    for p in scenes.PARTS:
        p['draw'](lib.Canvas(dry=True), 10.0)
    total = TL['total_body_sec']
    tr = np.zeros(int(round(total * SR)) + SR)
    ev = []
    for clip, lst in scenes.SFX.items():
        for t, k in lst:
            g = st[clip] + t
            s = make(k); i = int(round(g * SR))
            tr[i:i + len(s)] += s
            ev.append((round(g, 2), k, clip, round(t, 2), round(len(s) / SR, 2)))
    tr = tr[:int(round(total * SR))]
    st2 = np.stack([tr, tr], 1)
    w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st2, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(sorted(ev), open(sys.argv[1] + '.events.json', 'w'), ensure_ascii=False)
    print(sorted(ev))

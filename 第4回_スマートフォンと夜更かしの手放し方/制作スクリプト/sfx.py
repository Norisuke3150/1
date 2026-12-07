# -*- coding: utf-8 -*-
"""Synthesise the 4 allowed SFX (notification / plug click / phone set down / clock tick) and write a 48k stereo track."""
import os, sys, json, wave, numpy as np
os.environ.setdefault('EP04_ASR', '/tmp/claude-0/s/559726090534/scratchpad/ep04/asr.json')
sys.path.insert(0, os.path.dirname(__file__))
import scenes, lib
SR = 48000
rng = np.random.default_rng(4)


def env(n, a=0.002, d=0.08):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def pop():
    out = np.zeros(int(0.32 * SR))
    for f, st in ((988, 0.0), (1319, 0.11)):
        n = int(0.16 * SR); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * t) * env(n, 0.003, 0.05)
        i = int(st * SR); out[i:i + n] += s
    return out * 0.22


def click():
    n = int(0.05 * SR)
    s = rng.standard_normal(n) * env(n, 0.0005, 0.006)
    s += np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * env(n, 0.0005, 0.01) * 0.6
    return s * 0.28


def thud():
    n = int(0.22 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (170 - 60 * t) * t) * env(n, 0.002, 0.045)
    s += rng.standard_normal(n) * env(n, 0.0005, 0.008) * 0.3
    return s * 0.35


def tick():
    out = np.zeros(int(1.0 * SR))
    for i, st in enumerate((0.0, 0.5)):
        n = int(0.03 * SR)
        s = rng.standard_normal(n) * env(n, 0.0003, 0.003) + np.sin(2 * np.pi * (3200 if i == 0 else 2700) * np.arange(n) / SR) * env(n, 0.0003, 0.004)
        out[int(st * SR):int(st * SR) + n] += s
    return out * 0.14


PEAK = dict(pop=-16, click=-18, thud=-16, tick=-22)   # dBFS sample peak of each effect


def norm(name, f):
    def g():
        s = f()
        return s / np.max(np.abs(s)) * 10 ** (PEAK[name] / 20)
    return g


KIND = {k: norm(k, f) for k, f in dict(pop=pop, click=click, thud=thud, tick=tick).items()}

if __name__ == '__main__':
    TL = json.load(open('/tmp/claude-0/s/559726090534/scratchpad/ep04/src/z1/ep04_audio_timeline.json'))
    st = {s['file']: s['start_sec'] for s in TL['segments']}
    for p in scenes.PARTS:
        p['draw'](lib.Canvas(dry=True), 0.0)
    total = TL['total_body_sec']
    tr = np.zeros(int(round(total * SR)) + SR)
    ev = []
    for clip, lst in scenes.SFX.items():
        for t, k in lst:
            g = st[clip] + t
            s = KIND[k](); i = int(round(g * SR))
            tr[i:i + len(s)] += s
            ev.append((round(g, 2), k, clip))
    tr = tr[:int(round(total * SR))]
    st2 = np.stack([tr, tr], 1)
    w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st2, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(sorted(ev), open(sys.argv[1] + '.events.json', 'w'), ensure_ascii=False)
    print(sorted(ev))

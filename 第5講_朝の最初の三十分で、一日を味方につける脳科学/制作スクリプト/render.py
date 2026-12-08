# -*- coding: utf-8 -*-
"""usage: render.py preview <outdir> | render.py part <i> <out.mp4> | render.py check"""
import sys, os, json, subprocess, itertools
os.environ.setdefault('EP05_ASR', '/tmp/claude-0/s/559726090534/scratchpad/ep05/asr.json')
import lib
from lib import *
import scenes

TL = json.load(open('/tmp/claude-0/s/559726090534/scratchpad/ep05/src/z1/ep05_audio_timeline.json'))
FPS = 30
TOTAL = TL['total_body_sec']
STARTS = [s['start_sec'] for s in TL['segments']]
HALFGAP = TL['gap_sec'] / 2


def seg_frames(i):
    a = 0 if i == 0 else round((STARTS[i] - HALFGAP) * FPS)
    b = round(TOTAL * FPS) if i == len(STARTS) - 1 else round((STARTS[i + 1] - HALFGAP) * FPS)
    return a, b


def draw(i, t, dry=False):
    pt = scenes.PARTS[i]
    c = Canvas(dry=dry)
    lib.REC.clear(); lib.OPS.clear()
    res = pt['draw'](c, t) or {}
    if res.get('base', True):
        frame_base(c, pt['heading'], pt['sub'], res.get('ha', 1.0), res.get('sa', 1.0), res.get('lec', True))
    return c, (tuple(lib.REC), hash(repr(lib.OPS)))


ZONES = {'h': (0, 0, 1920, 150), 's': (0, SEP_Y, 1920, 1080), 'c': (100, 150, 1820, SEP_Y - 6)}


def check_texts(c, i, t, log):
    bs = c.texts
    for (b, s, z, sz, sz0) in bs:
        zx0, zy0, zx1, zy1 = ZONES[z]
        if b[0] < zx0 or b[1] < zy0 or b[2] > zx1 or b[3] > zy1:
            log.append(f'P{i} t={t:.1f} OUT-OF-ZONE[{z}] {s} {tuple(round(v) for v in b)}')
        if sz < sz0:
            log.append(f'P{i} t={t:.1f} SHRUNK {s} {sz0}->{sz}')
    for (b1, s1, *_), (b2, s2, *_) in itertools.combinations(bs, 2):
        if b1[0] < b2[2] - 1 and b2[0] < b1[2] - 1 and b1[1] < b2[3] - 1 and b2[1] < b1[3] - 1:
            log.append(f'P{i} t={t:.1f} OVERLAP "{s1}" x "{s2}"')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'preview':
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        which = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(len(scenes.PARTS))
        for i in which:
            a, b = seg_frames(i)
            dur = (b - a) / FPS
            fr = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else (0.12, 0.5, 0.995)
            for frac in fr:
                t = (a / FPS + dur * frac) - STARTS[i] if frac <= 1 else frac
                frac = frac if frac <= 1 else frac / 1000
                c, _ = draw(i, t)
                c.final().save(f'{out}/p{i:02d}_{t:07.2f}.png')
            print('preview', i)
    elif mode == 'check':
        log = []
        for i in range(len(scenes.PARTS)):
            a, b = seg_frames(i)
            for f in range(a, b, 15):
                t = f / FPS - STARTS[i]
                c, _ = draw(i, t, dry=True)
                check_texts(c, i, t, log)
        seen = set()
        for l in log:
            k = l.split(' ', 2)[2]
            if k not in seen:
                seen.add(k); print(l)
        print('check done, issues:', len(seen))
    elif mode == 'part':
        i = int(sys.argv[2]); out = sys.argv[3]
        a, b = seg_frames(i)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
               '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-tune', 'animation', '-pix_fmt', 'yuv420p',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=60',
               '-r', str(FPS), out]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        last_key, last_bytes, uniq = None, None, 0
        for f in range(a, b):
            t = f / FPS - STARTS[i]
            c, key = draw(i, t, dry=True)
            if key != last_key or last_bytes is None:
                c, key = draw(i, t)
                last_bytes = c.final().tobytes(); last_key = key; uniq += 1
            pr.stdin.write(last_bytes)
        pr.stdin.close(); pr.wait()
        print(f'part {i}: frames {b-a} unique {uniq} rc={pr.returncode}')

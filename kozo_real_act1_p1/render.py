"""usage: render.py IMG_DIR PDF FONT_DIR WORK_DIR [--stills 1.0,2.0 out.jpg]"""
import subprocess, sys
from multiprocessing import Process
import scenes, lib
from lib import *
img, pdf, fonts, WD = sys.argv[1:5]
scenes.ASSETS.update(img=img, pdf=pdf); lib.FONTS['dir'] = fonts
N = round(DUR * FPS)
def fin(i):
    f = scenes.frame(i); r = np.random.default_rng(i)                 # 微細な粒子 (縞防止も兼ねる)
    if f.max() > 0: g = r.normal(0, 1.5, (H // 2, W // 2)).astype(np.float32); f = f + cv2.resize(g, (W, H))[..., None] * np.clip(f.mean(2, keepdims=True) / 40, 0, 1)
    return np.clip(f + .5, 0, 255).astype(np.uint8)
def seg(k, a, b):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-threads', '1', f'{WD}/seg{k}.mkv'], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(fin(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
if '--stills' in sys.argv:
    j = sys.argv.index('--stills'); T = [float(x) for x in sys.argv[j + 1].split(',')]
    L = [cv2.resize(fin(int(t * FPS)), (800, 450), interpolation=cv2.INTER_AREA) for t in T]
    while len(L) % 3: L.append(L[0] * 0)
    cv2.imwrite(sys.argv[j + 2], np.vstack([np.hstack(L[k:k + 3]) for k in range(0, len(L), 3)]), [1, 88]); sys.exit()
K = 4; c = [round(N * k / K) for k in range(K + 1)]
P = [Process(target=seg, args=(k, c[k], c[k + 1])) for k in range(K)]
[p.start() for p in P]; [p.join() for p in P]
assert all(p.exitcode == 0 for p in P), [p.exitcode for p in P]
open(f'{WD}/list.txt', 'w').write(''.join(f"file 'seg{k}.mkv'\n" for k in range(K)))
print('frames', N)

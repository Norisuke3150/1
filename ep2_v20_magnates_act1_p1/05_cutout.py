"""05_cutout.py  C04用: 実写写真を「空」と「被写体」に分ける(画素は写真のまま。生成はしない)
使い方: python 05_cutout.py  → assets/cut/<id>.png(被写体) と <id>_bg.jpg(空だけ。被写体の裏は周囲の空の色で埋めてぼかす)"""
import json
from pathlib import Path
import cv2, numpy as np
D = Path(__file__).resolve().parent; (D/'assets/cut').mkdir(exist_ok=True)
CUT = {'hospital': dict(hue=(95, 125), smin=40, vmin=110), 'street2': dict(smax=30, vmin=150)}
for i, c in CUT.items():
    im = cv2.imread(str(D/f'assets/photos/{i}.jpg')); im = cv2.resize(im, (2560, round(2560*im.shape[0]/im.shape[1])), interpolation=cv2.INTER_AREA); h, w = im.shape[:2]
    H, S, V = cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2HSV))
    m = ((V > c['vmin']) & ((H > c['hue'][0]) & (H < c['hue'][1]) & (S > c['smin']) if 'hue' in c else (V > c['vmin']) & (S < c['smax']))).astype(np.uint8)
    n, lab = cv2.connectedComponents(m, connectivity=4); top = set(np.unique(lab[:4]))-{0}; sky = np.isin(lab, list(top)).astype(np.uint8)   # 画面上端につながる空だけ
    sky[int(h*0.62):] = 0; raw = sky.copy(); sky = cv2.morphologyEx(sky, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(1-sky); keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 900]).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(keep, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.1)
    cv2.imwrite(str(D/f'assets/cut/{i}.png'), np.dstack([im, (a*255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    s = (480, round(480*h/w)); ho = cv2.dilate(cv2.resize((1-raw).astype(np.float32), s, interpolation=cv2.INTER_AREA).__gt__(0.02).astype(np.uint8), np.ones((13, 13), np.uint8)); bg = cv2.resize(im, s, interpolation=cv2.INTER_AREA).astype(np.float32)
    o = (1-ho).astype(np.float32); num = bg*o[..., None]; f = num.copy(); acc = o.copy()                               # 近い空の色で広げて埋める
    for sg in (6, 14, 30, 70, 160):
        q = cv2.GaussianBlur(num, (0, 0), sg); r = cv2.GaussianBlur(o, (0, 0), sg)[..., None]; miss = acc < 0.5; ok = miss & (r[..., 0] > 0.02); f[ok] = (q/np.maximum(r, 1e-6))[ok]; acc[ok] = 1
    f = cv2.GaussianBlur(f, (0, 0), 3); cv2.imwrite(str(D/f'assets/cut/{i}_bg.jpg'), cv2.resize(f, (1280, round(1280*h/w)), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 95]); print(i, w, h, '空', round(sky.mean(), 3))

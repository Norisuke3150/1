# -*- coding: utf-8 -*-
"""Thumbnail 1280x720: specimen-like brain (procedural gyri + lighting) left, phrase right, '4' top-right."""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
PAPER = (0xF6, 0xF4, 0xEE); INK = (0x18, 0x33, 0x2E); TEAL = (0x13, 0x65, 0x5D); MUST = (0xCF, 0x9B, 0x55)
rng = np.random.default_rng(7)


def blur(a, r):
    im = Image.fromarray(((a - a.min()) / (np.ptp(a) + 1e-9) * 255).astype(np.uint8))
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float64) / 255.0
    return b


# --- silhouette (lateral view, front = left) ---
BW, BH = 760, 600
cx, cy = 380, 270
mask = Image.new('L', (BW, BH), 0)
d = ImageDraw.Draw(mask)
pts = []
for i in range(200):
    a = 2 * math.pi * i / 200
    rx, ry = 330, 215
    x = math.cos(a) * rx
    y = math.sin(a) * ry
    if math.sin(a) > 0:               # flatter underside, temporal lobe bulge
        y *= 0.78 + 0.18 * math.exp(-((math.cos(a) + 0.35) ** 2) / 0.08)
    if math.cos(a) < -0.6:            # frontal pole a bit rounder/narrower
        x *= 0.97
    pts.append((cx + x, cy + y))
d.polygon(pts, fill=255)
cer = Image.new('L', (BW, BH), 0)
ImageDraw.Draw(cer).ellipse([cx + 110, cy + 60, cx + 300, cy + 200], fill=255)   # cerebellum
stem = Image.new('L', (BW, BH), 0)
ImageDraw.Draw(stem).polygon([(cx + 90, cy + 110), (cx + 160, cy + 110), (cx + 165, cy + 215), (cx + 130, cy + 250), (cx + 115, cy + 240)], fill=255)
m = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)), dtype=np.float64) / 255
mc = np.asarray(cer.filter(ImageFilter.GaussianBlur(2)), dtype=np.float64) / 255
ms = np.asarray(stem.filter(ImageFilter.GaussianBlur(2)), dtype=np.float64) / 255

# --- gyri: labyrinth from iterated blur + sharpen ---
def gray_scott(h, w, n=4200, F=0.029, k=0.057):
    U = np.ones((h, w)); V = np.zeros((h, w))
    r = rng.random((h, w)) < 0.02
    V[r] = 0.5; U[r] = 0.5
    V += 0.02 * rng.random((h, w))
    lap = lambda Z: np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1) - 4 * Z
    for _ in range(n):
        uvv = U * V * V
        U += 0.16 * lap(U) - uvv + F * (1 - U)
        V += 0.08 * lap(V) + uvv - (F + k) * V
    return V
v = gray_scott(BH // 3, BW // 3)
v = np.asarray(Image.fromarray((np.clip(v / v.max(), 0, 1) * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC), dtype=np.float64) / 255
gyri = blur(1 - v, 2.0)
ao = blur(gyri, 5)                       # ambient occlusion: sulci darker
# cerebellum: fine horizontal folia
yy = np.arange(BH)[:, None] * np.ones((1, BW))
fol = 0.5 + 0.5 * np.sin(yy / 2.6 + 2.2 * np.sin(np.arange(BW)[None, :] / 37) + 0.8 * blur(rng.standard_normal((BH, BW)), 6))
# lateral (Sylvian) fissure & central sulcus as dark grooves
groove = np.zeros((BH, BW))
gi = Image.new('L', (BW, BH), 0); g = ImageDraw.Draw(gi)
g.line([(cx - 120, cy + 70), (cx - 10, cy + 40), (cx + 110, cy + 10), (cx + 170, cy - 20)], fill=255, width=9)
g.line([(cx + 10, cy - 205), (cx + 40, cy - 120), (cx + 20, cy - 40), (cx + 50, cy + 30)], fill=255, width=6)
groove = np.asarray(gi.filter(ImageFilter.GaussianBlur(3)), dtype=np.float64) / 255

height = np.where((mc > 0.5) & (m < 0.5), fol * 0.55, gyri) - 0.9 * groove
height = blur(height, 1.2)
gy, gx = np.gradient(height)
lx, ly, lz = -0.55, -0.65, 0.52
nrm = np.sqrt(gx ** 2 * 900 + gy ** 2 * 900 + 1)
lam = (-gx * 30 * lx - gy * 30 * ly + lz) / nrm
# global sphere shading
X = (np.arange(BW)[None, :] - cx) / 330; Y = (np.arange(BH)[:, None] - cy) / 215
sph = np.clip(1 - 0.55 * (X ** 2 + Y ** 2), 0, 1) * (0.9 - 0.25 * Y - 0.15 * X)
shade = np.clip(0.10 + 0.55 * lam + 0.30 * sph + 0.45 * height * (0.6 + 0.6 * ao), 0, 1.2)
base = np.array([226, 214, 196]) / 255.0          # fixed-specimen beige
dark = np.array([92, 72, 62]) / 255.0
col = dark[None, None, :] + (base - dark)[None, None, :] * np.clip(shade, 0, 1)[..., None]
alpha = np.clip(np.maximum(m, mc * 0.98), 0, 1)
sx = np.clip((np.arange(BW)[None, :] - (cx + 90)) / 75.0, 0, 1)
stem_col = (np.array([200, 186, 168]) / 255.0) * (0.55 + 0.4 * np.sin(np.pi * sx)[..., None] * np.ones((BH, 1, 1)))
# composite stem below brain
rgb = stem_col * ms[..., None] * (1 - alpha[..., None]) + col * alpha[..., None]
a_all = np.clip(alpha + ms * (1 - alpha), 0, 1)
brain = Image.fromarray((np.clip(rgb / np.maximum(a_all[..., None], 1e-6), 0, 1) * 255).astype(np.uint8))
brain_a = Image.fromarray((a_all * 255).astype(np.uint8))

# --- background ---
bg = Image.new('RGB', (W, H))
grad = np.zeros((H, W, 3))
c0 = np.array([0x0E, 0x4C, 0x47]); c1 = np.array([0x0A, 0x2A, 0x27])
for i in range(3):
    gx2 = np.linspace(0, 1, W)[None, :]; gy2 = np.linspace(0, 1, H)[:, None]
    t = np.clip(0.55 * gx2 + 0.45 * gy2, 0, 1)
    grad[..., i] = c0[i] + (c1[i] - c0[i]) * t
bg = Image.fromarray(grad.astype(np.uint8))
# soft spotlight behind brain
sp = Image.new('L', (W, H), 0); ImageDraw.Draw(sp).ellipse([40, 110, 700, 650], fill=90)
bg = Image.composite(Image.new('RGB', (W, H), (0x1E, 0x7A, 0x70)), bg, sp.filter(ImageFilter.GaussianBlur(90)))
# shadow
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([120, 560, 640, 620], fill=120)
bg = Image.composite(Image.new('RGB', (W, H), (0x06, 0x18, 0x16)), bg, sh.filter(ImageFilter.GaussianBlur(18)))
bs = 0.78
b2 = brain.resize((int(BW * bs), int(BH * bs)), Image.LANCZOS); a2 = brain_a.resize(b2.size, Image.LANCZOS)
bg.paste(b2, (40, 120), a2)

d = ImageDraw.Draw(bg)
f4 = ImageFont.truetype(FB, 210, index=0)
d.text((1235, 10), '4', font=f4, fill=MUST, anchor='ra')
fp = ImageFont.truetype(FB, 132, index=0)
d.text((690, 395), '時間、', font=fp, fill=PAPER, anchor='ls')
d.text((690, 560), '見ただけ。', font=fp, fill=PAPER, anchor='ls')
d.rectangle([696, 598, 840, 606], fill=MUST)
out = sys.argv[1]
bg.save(out)
bg.resize((320, 180), Image.LANCZOS).save(out.replace('.png', '_small.png'))
print('ok', out)

"""Pillow 描画プリミティブ（フォントキャッシュ・影付き文字・背景など）."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import FONTS, PALETTE, W, H


@lru_cache(maxsize=256)
def font(name="sans", size=40):
    for path, idx in FONTS[name]:
        if path.exists():
            return ImageFont.truetype(str(path), size, index=idx)
    return ImageFont.load_default()


def text_size(txt, fnt):
    l, t, r, b = fnt.getbbox(txt)
    return r - l, b - t


def rgba(c, a=1.0):
    return (c[0], c[1], c[2], int(255 * max(0.0, min(1.0, a))))


@lru_cache(maxsize=4)
def background(kind="navy"):
    """縦グラデーション背景（キャッシュ）."""
    if kind == "black":
        return Image.new("RGB", (W, H), PALETTE.black)
    top = np.array(PALETTE.bg_top, np.float32)
    bot = np.array(PALETTE.bg_bottom, np.float32)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    grad = top + (bot - top) * y
    arr = np.broadcast_to(grad, (H, W, 3)).copy()
    # 中央をわずかに明るく
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.8)) ** 2)
    arr += (np.clip(1 - d, 0, 1) ** 2 * 10)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


@lru_cache(maxsize=1)
def vignette_mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = 1 - 0.45 * np.clip((d - 0.55) / 0.85, 0, 1) ** 1.6
    return m[..., None]


def apply_vignette(img):
    arr = np.asarray(img, dtype=np.float32) * vignette_mask()
    return Image.fromarray(arr.astype(np.uint8))


def draw_text(layer, xy, txt, fnt, fill, alpha=1.0, anchor="la", shadow=True,
              shadow_alpha=0.6, tracking=0):
    """RGBA レイヤーに文字を描く。tracking>0 で字間を広げる."""
    d = ImageDraw.Draw(layer)
    if alpha <= 0:
        return
    if tracking and len(txt) > 1:
        widths = [fnt.getlength(ch) for ch in txt]
        total = sum(widths) + tracking * (len(txt) - 1)
        x, y = xy
        if anchor[0] == "m":
            x -= total / 2
        elif anchor[0] == "r":
            x -= total
        a2 = "l" + anchor[1]
        for ch, w in zip(txt, widths):
            draw_text(layer, (x, y), ch, fnt, fill, alpha, a2, shadow, shadow_alpha, 0)
            x += w + tracking
        return
    if shadow:
        blur_shadow(layer, xy, txt, fnt, anchor, int(255 * shadow_alpha * alpha))
    d.text(xy, txt, font=fnt, fill=rgba(fill, alpha), anchor=anchor)


def rounded_rect(layer, box, radius, fill=None, alpha=1.0, outline=None, width=2):
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, radius, fill=rgba(fill, alpha) if fill else None,
                        outline=rgba(outline, alpha) if outline else None, width=width)


def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def flatten(base_rgb, layer):
    out = base_rgb.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def fmt_int(n):
    return f"{int(round(n)):,}"


def blur_shadow(layer, xy, txt, fnt, anchor, a255, off=(2, 3), radius=4):
    """文字周辺だけの小さなバッファでぼかし影を作って合成（全画面ぼかしを避ける）."""
    l, t, r, b = ImageDraw.Draw(layer).textbbox((xy[0] + off[0], xy[1] + off[1]), txt, font=fnt, anchor=anchor)
    pad = radius * 3
    x0, y0 = int(l) - pad, int(t) - pad
    w, h = int(r - l) + 2 * pad, int(b - t) + 2 * pad
    if w <= 0 or h <= 0:
        return
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + off[0] - x0, xy[1] + off[1] - y0), txt, font=fnt,
                            fill=(0, 0, 0, a255), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    layer.alpha_composite(sh, (max(0, x0), max(0, y0)),
                          (max(0, -x0), max(0, -y0), w, h))

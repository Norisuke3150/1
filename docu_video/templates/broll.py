import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from ..anim import ease_out_cubic, fade, lerp, progress
from ..config import H, PALETTE, W
from ..draw import apply_vignette, draw_text, flatten, fmt_int, font, new_layer, rgba, rounded_rect
from .base import Template, register
from .placeholder import Placeholder

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def find_source(broll_dir, cut_id, explicit=None):
    d = Path(broll_dir)
    if explicit:
        p = d / explicit
        return p if p.exists() else None
    if not d.exists():
        return None
    for p in sorted(d.rglob("*")):
        if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT and p.stem.upper().startswith(cut_id.upper()):
            return p
    return None


class _VideoReader:
    """ffmpeg で 1 フレームずつ順に読む（短ければループ）. cover で OVERxW サイズに整形."""

    def __init__(self, path, fps, dur, size):
        self.w, self.h = size
        vf = (f"scale={self.w}:{self.h}:force_original_aspect_ratio=increase,"
              f"crop={self.w}:{self.h},fps={fps},format=rgb24")
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", str(path), "-t", f"{dur + 1:.3f}",
             "-vf", vf, "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.n = self.w * self.h * 3
        self.last = None

    def next(self):
        buf = self.proc.stdout.read(self.n)
        if len(buf) == self.n:
            self.last = Image.frombuffer("RGB", (self.w, self.h), buf)
        return self.last

    def close(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait()


@register("broll")
class BRoll(Template):
    """実写 Bロール + Ken Burns + 暗転オーバーレイ + 補助テキスト.

    params:
      source       assets/b_roll 内のファイル名（省略時は <cut_id>* を探索）
      zoom         [開始倍率, 終了倍率]  既定 [1.0, 1.08]
      pan          [dx, dy] 画面比の移動量 既定 [0.02, -0.01]
      darken       0..1 暗転の強さ 既定 0.42
      label        補助テキストの見出し（例 "2017.2"）
      items        [{label, value, unit, prefix, accent, count}]
      caption      控えめな説明字幕（任意・画面上部）
    """
    OVER = 1.15

    def __init__(self, cut, ctx):
        super().__init__(cut, ctx)
        self.src = find_source(ctx["broll_dir"], cut.cut_id, self.p.get("source"))
        self.reader = None
        self.still = None
        self.dur = max(0.1, cut.end - cut.start)
        if self.src is None:
            self.is_placeholder = True
            self.ph = Placeholder(cut, ctx, reason=f"Bロール素材未配置: assets/b_roll/{cut.cut_id}.*")
        elif self.src.suffix.lower() in VIDEO_EXT:
            self.reader = _VideoReader(self.src, ctx["fps"], self.dur + 1,
                                       (int(W * self.OVER) // 2 * 2, int(H * self.OVER) // 2 * 2))
        else:
            im = Image.open(self.src).convert("RGB")
            s = max(W * self.OVER / im.width, H * self.OVER / im.height)
            self.still = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

    def _kenburns(self, src, t):
        z0, z1 = self.p.get("zoom", [1.0, 1.08])
        dx, dy = self.p.get("pan", [0.02, -0.01])
        p = t / self.dur
        z = lerp(z0, z1, p)
        sw, sh = src.size
        cw, ch = sw / self.OVER / z, sh / self.OVER / z    # 切り出し幅
        cx = sw / 2 + lerp(-dx, dx, p) * sw / 2
        cy = sh / 2 + lerp(-dy, dy, p) * sh / 2
        cx = min(max(cx, cw / 2), sw - cw / 2)
        cy = min(max(cy, ch / 2), sh - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return src.transform((W, H), Image.EXTENT, box, Image.BILINEAR)

    def frame(self, t, dur):
        if self.src is None:
            img = self.ph.frame(t, dur)
        else:
            src = self.reader.next() if self.reader else self.still
            img = self._kenburns(src, t)
            dk = float(self.p.get("darken", 0.42))
            arr = np.asarray(img, dtype=np.float32) * (1 - dk)
            # わずかに寒色寄りのグレーディング
            arr[..., 2] *= 1.04
            arr[..., 0] *= 0.97
            img = apply_vignette(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))
        L = new_layer()
        self._aux(L, t)
        return flatten(img, L)

    def _aux(self, L, t):
        label, items = self.p.get("label"), self.p.get("items", [])
        if not label and not items:
            return
        p = ease_out_cubic(progress(t, 0.5, 0.8))
        if p <= 0:
            return
        x0 = 120 - 40 * (1 - p)
        y = 120
        ImageDraw.Draw(L).rectangle((x0, y, x0 + 6, y + (70 if label else 0) + 118 * len(items) + 10), fill=rgba(PALETTE.amber, p))
        if label:
            draw_text(L, (x0 + 34, y + 28), label, font("sans_bold", 44), PALETTE.text, p, "lm", tracking=2)
            y += 70
        for i, it in enumerate(items):
            ip = ease_out_cubic(progress(t, 0.9 + 0.25 * i, 0.7))
            acc = getattr(PALETTE, it.get("accent", "red"))
            xl = x0 + 34
            draw_text(L, (xl, y + 62), it.get("label", ""), font("sans", 34), PALETTE.text_dim, p * ip, "ls")
            xl += font("sans", 34).getlength(it.get("label", "")) + 22
            if it.get("prefix"):
                draw_text(L, (xl, y + 92), it["prefix"], font("sans", 40), PALETTE.text, p * ip, "ls")
                xl += font("sans", 40).getlength(it["prefix"]) + 8
            val = it.get("value", "")
            if it.get("count", True) and isinstance(val, (int, float)):
                cp = ease_out_cubic(progress(t, 1.0 + 0.25 * i, 1.4))
                vs = fmt_int(val * cp)
                vw = font("sans_bold", 88).getlength(fmt_int(val))
            else:
                vs = str(val)
                vw = font("sans_bold", 88).getlength(vs)
            draw_text(L, (xl, y + 100), vs, font("sans_bold", 88), acc, p * ip, "ls")
            draw_text(L, (xl + vw + 8, y + 100), it.get("unit", ""), font("sans_bold", 46), acc, p * ip, "ls")
            y += 118
        cap = self.p.get("caption")
        if cap:
            draw_text(L, (W - 120, 130), cap, font("sans", 30), PALETTE.text_dim, p, "rm")

    def close(self):
        if self.reader:
            self.reader.close()

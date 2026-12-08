"""第5講 shared constants: palette, easing, text (Pillow -> cairo), phrase timing from ASR."""
import json
import math
import os

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
AUD = os.path.join(ROOT, "assets", "audio")
TL = json.load(open(os.path.join(AUD, "ep05_audio_timeline.json"), encoding="utf-8"))
SEG = {s["file"].replace("ep05_", "").replace(".wav", ""): s for s in TL["segments"]}   # p01 … p10_c
PARTS = list(SEG.keys())
OP_DUR = 6.0
VOICE_END = SEG["p10_c"]["start_sec"] + SEG["p10_c"]["duration_sec"]     # 693.47
END = round(VOICE_END + 2.03, 2)                                         # 695.50: closing hold after the last word


def part_span(pid):
    """[start, end) of a part on the programme clock; a part owns the gap after it."""
    i = PARTS.index(pid)
    a = SEG[pid]["start_sec"] if pid != "p01" else OP_DUR
    b = SEG[PARTS[i + 1]]["start_sec"] if i + 1 < len(PARTS) else END
    return a, b


# ---------- series palette (fixed) ----------
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


TEAL = hexc("#13655D")      # 深い青緑
PAPER = hexc("#F6F4EE")     # 温かい白
BRASS = hexc("#CF9B55")     # 真鍮色
INK = hexc("#18332E")       # 濃い墨
INK2 = hexc("#0F2420")
TEAL_D = hexc("#0D4842")
TEAL_L = hexc("#3E8C82")
BRASS_D = hexc("#9C6F35")
MUTE = hexc("#8FA8A2")
WARN = hexc("#B5563F")      # muted brick, used sparingly for "×"


def mix(c1, c2, t):
    t = clamp(t)
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def with_a(c, a):
    return (c[0], c[1], c[2], a)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lin(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


def fade(t, a, b, d=0.35):
    """1 inside [a, b], eased ramps of d at both ends."""
    return min(ease(lin(t, a, a + d)), 1 - ease(lin(t, b - d, b)))


def lerp(a, b, t):
    return a + (b - a) * t


# ---------- shapes ----------
def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def circle(ctx, x, y, r):
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)


def set_col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], c[3] * a)


def fill(ctx, c, a=1.0):
    set_col(ctx, c, a); ctx.fill()


def stroke(ctx, c, lw, a=1.0):
    set_col(ctx, c, a); ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def glow(ctx, x, y, r, c, a):
    if a <= 0:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); circle(ctx, x, y, r); ctx.fill()


# ---------- text ----------
_SANS = "/home/user/1/ep03_communication_claude/assets/fonts/"
FONT = {
    "serif": ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
    "serifR": ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
    "B": (os.path.join(ROOT, "assets", "fonts", "NotoSansJP_700Bold.ttf"), 0),
    "M": (os.path.join(ROOT, "assets", "fonts", "NotoSansJP_500Medium.ttf"), 0),
}
_fc, _tc, _keep = {}, {}, []


def _font(w, size):
    k = (w, size)
    if k not in _fc:
        p, i = FONT[w]
        _fc[k] = ImageFont.truetype(p, size, index=i)
    return _fc[k]


def _to_surface(img):
    a = np.asarray(img.convert("RGBA"), dtype=np.uint16)
    al = a[..., 3:4]
    pre = (a[..., :3] * al + 127) // 255
    bgra = np.concatenate([pre[..., ::-1], al], axis=2).astype(np.uint8)
    h, w = bgra.shape[:2]
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, st), np.uint8)
    buf[:, :w * 4] = bgra.reshape(h, w * 4)
    s = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, st)
    _keep.append(buf)
    return s


def text_surface(text, size, col, weight, spacing=None, align="c", track=0):
    k = (text, size, col, weight, spacing, align, track)
    if k in _tc:
        return _tc[k]
    f = _font(weight, size)
    lines = text.split("\n")
    sp = spacing if spacing is not None else int(size * 0.32)
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))

    def lw_(l):
        if not track:
            b = d0.textbbox((0, 0), l or " ", font=f)
            return b[2] - b[0], b[0]
        return sum(f.getlength(c) for c in l) + track * max(0, len(l) - 1), 0
    ws = [lw_(l) for l in lines]
    asc, desc = f.getmetrics()
    lh = asc + desc
    wm = int(max(w for w, _ in ws)) + 6
    ht = lh * len(lines) + sp * (len(lines) - 1) + 6
    img = Image.new("RGBA", (wm, ht), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fc = tuple(int(c * 255) for c in col[:3]) + (int(col[3] * 255),)
    for i, l in enumerate(lines):
        w, ox = ws[i]
        x = {"c": (wm - w) / 2, "l": 3, "r": wm - w - 3}[align] - ox
        y = 3 + i * (lh + sp)
        if track:
            for c in l:
                d.text((x, y), c, font=f, fill=fc); x += f.getlength(c) + track
        else:
            d.text((x, y), l, font=f, fill=fc)
    s = _to_surface(img)
    _tc[k] = s
    return s


def text(ctx, s, x, y, size, col=INK, weight="B", anchor="c", alpha=1.0, spacing=None, align=None, track=0):
    """anchor: c, l, r, t, tl, tr, b, bl. Returns (w, h) in user units."""
    if alpha <= 0.002 or not s:
        return 0, 0
    m = ctx.get_matrix()
    rs = max(1.0, min(3.0, round(math.hypot(m.xx, m.yx) * 2) / 2))
    al = align or {"l": "l", "tl": "l", "bl": "l", "r": "r", "tr": "r"}.get(anchor, "c")
    surf = text_surface(s, int(round(size * rs)), col, weight, None if spacing is None else int(spacing * rs), al,
                        int(track * rs))
    w, h = surf.get_width() / rs, surf.get_height() / rs
    ox = {"c": -w / 2, "l": 0, "r": -w, "t": -w / 2, "tl": 0, "tr": -w, "b": -w / 2, "bl": 0}[anchor]
    oy = {"c": -h / 2, "l": -h / 2, "r": -h / 2, "t": 0, "tl": 0, "tr": 0, "b": -h, "bl": -h}[anchor]
    ctx.save(); ctx.translate(x + ox, y + oy); ctx.scale(1 / rs, 1 / rs)
    ctx.set_source_surface(surf, 0, 0); ctx.paint_with_alpha(alpha); ctx.restore()
    return w, h


def text_size(s, size, weight="B", spacing=None, track=0):
    surf = text_surface(s, size, INK, weight, spacing, "c", track)
    return surf.get_width(), surf.get_height()


# ---------- phrase timing (ASR) ----------
_ASR = json.load(open(os.path.join(ROOT, "build", "asr.json"), encoding="utf-8"))


def ph(pid, phrase, which="start", occ=0):
    """Programme-clock time of a spoken phrase (as it appears in the ASR text of part pid)."""
    d = _ASR[f"ep05_{pid}.wav"]
    i, k = -1, 0
    while True:
        i = d["text"].find(phrase, i + 1)
        if i < 0:
            raise KeyError(f"{pid}: phrase not found: {phrase}")
        if k == occ:
            break
        k += 1
    j = i if which == "start" else i + len(phrase) - 1
    t = d["t"][j] + (0.18 if which == "end" else 0.0)
    return SEG[pid]["start_sec"] + t


def part_voice(pid):
    s = SEG[pid]
    return s["start_sec"], s["start_sec"] + s["duration_sec"]

"""Shared constants and drawing helpers (pycairo + Pillow text cache)."""
import os, math, json
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
RS = float(os.environ.get("RS", "1"))  # render scale: 2 -> native 3840x2160
SCRIPT = json.load(open(os.path.join(ROOT, "script.json"), encoding="utf-8"))
SCENES = {}
_IDS = {"リョウ": "ryo", "アキラ": "akira", "ミホ": "miho", "タクヤ": "takuya"}


def wav_path(sid):
    p = os.path.join(ROOT, "assets", "audio", f"{sid}.wav")
    return p if os.path.exists(p) else None

FONT = {
    "M": os.path.join(ROOT, "assets/fonts/NotoSansJP_500Medium.ttf"),
    "B": os.path.join(ROOT, "assets/fonts/NotoSansJP_700Bold.ttf"),
    "K": os.path.join(ROOT, "assets/fonts/NotoSansJP_900Black.ttf"),
}

# ---------- palette ----------
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def shade(c, f):
    """f<1 darker, f>1 lighter (towards white)"""
    if f <= 1:
        return (c[0] * f, c[1] * f, c[2] * f, c[3])
    t = f - 1
    return (c[0] + (1 - c[0]) * t, c[1] + (1 - c[1]) * t, c[2] + (1 - c[2]) * t, c[3])


BG = hexc("#1b2638"); WALL1 = hexc("#22314a"); WALL2 = hexc("#2c3d5a")
PANEL = hexc("#121c2d"); TEXT = hexc("#F8FAFC"); MUTED = hexc("#CBD5E1")
INK = hexc("#0e1522")          # outline colour
SKIN = hexc("#f3cfae"); SKIN_SH = hexc("#dfae8a")
WOOD = hexc("#8a5a36"); WOOD_TOP = hexc("#a87146"); WOOD_DARK = hexc("#5e3b22")
PAPER = hexc("#f4efe3"); LAMP = hexc("#ffd98a")
ACC_DATA = hexc("#7cc4ff")     # chart accent
WARN = hexc("#ff8f70")

CHAR = {_IDS[c["name"]]: dict(c, id=_IDS[c["name"]]) for c in SCRIPT["characters"]}
COL = {k: hexc(v["color"]) for k, v in CHAR.items()}
COL["senpai"] = hexc("#7a6fb0")
COL["receptionist"] = hexc("#3f8f8a")
SEAT_X = {"ryo": 372, "akira": 772, "miho": 1168, "takuya": 1560}
ORDER = ["ryo", "akira", "miho", "takuya"]

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lin(t, a, b):
    """0..1 progress of t across [a,b]"""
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


def back_out(x, s=1.6):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def pulse(t, a, b):
    """0 ->1 ->0 bell across [a,b]"""
    x = lin(t, a, b)
    return math.sin(math.pi * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


# ---------- cairo helpers ----------
def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def fill_stroke(ctx, fill, stroke=INK, lw=4.0):
    if fill is not None:
        ctx.set_source_rgba(*fill)
        if stroke is not None:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if stroke is not None:
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(lw)
        ctx.stroke()


def circle(ctx, x, y, r):
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)


def ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def radial_glow(ctx, x, y, r, col, alpha):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], alpha)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    circle(ctx, x, y, r)
    ctx.fill()


def line(ctx, pts, col, lw, cap=cairo.LINE_CAP_ROUND):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*col); ctx.set_line_width(lw); ctx.set_line_cap(cap)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


# ---------- text (Pillow -> cairo surface, cached) ----------
_font_cache, _text_cache, _keep = {}, {}, []


def _font(w, size):
    k = (w, size)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(FONT[w], size)
    return _font_cache[k]


def pil_to_surface(img):
    a = np.asarray(img.convert("RGBA"), dtype=np.uint16)
    al = a[..., 3:4]
    pre = (a[..., :3] * al + 127) // 255
    bgra = np.concatenate([pre[..., ::-1], al], axis=2).astype(np.uint8)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride), np.uint8)
    buf[:, :w * 4] = bgra.reshape(h, w * 4)
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _keep.append(buf)  # keep alive
    return surf


def text_surface(text, size, col=TEXT, weight="B", stroke=0, stroke_col=INK, spacing=None):
    k = (text, size, col, weight, stroke, stroke_col)
    if k in _text_cache:
        return _text_cache[k]
    f = _font(weight, size)
    lines = text.split("\n")
    sp = spacing if spacing is not None else int(size * 0.28)
    dummy = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    bbs = [dummy.textbbox((0, 0), l or " ", font=f, stroke_width=stroke) for l in lines]
    lw = [b[2] - b[0] for b in bbs]
    asc, desc = f.getmetrics()
    lh = asc + desc
    wmax = max(lw) + 4 + 2 * stroke
    htot = lh * len(lines) + sp * (len(lines) - 1) + 4 + 2 * stroke
    img = Image.new("RGBA", (int(wmax), int(htot)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fc = tuple(int(c * 255) for c in col[:3]) + (int(col[3] * 255),)
    sc = tuple(int(c * 255) for c in stroke_col[:3]) + (int(stroke_col[3] * 255),)
    for i, l in enumerate(lines):
        x = (wmax - lw[i]) / 2 - bbs[i][0]
        y = 2 + stroke + i * (lh + sp)
        d.text((x, y), l, font=f, fill=fc, stroke_width=stroke, stroke_fill=sc)
    s = pil_to_surface(img)
    _text_cache[k] = s
    return s


def draw_text(ctx, text, x, y, size, col=TEXT, weight="B", anchor="c", alpha=1.0, stroke=0,
              stroke_col=INK, scale=1.0, spacing=None):
    """anchor: c (center), l (left-middle), r (right-middle), tl (top-left), t (top-center)"""
    m = ctx.get_matrix()
    rs = max(1.0, min(3.0, round(math.hypot(m.xx, m.yx) * scale * 2) / 2))
    s = text_surface(text, int(round(size * rs)), col, weight, int(round(stroke * rs)), stroke_col,
                     None if spacing is None else int(spacing * rs))
    w, h = s.get_width() / rs, s.get_height() / rs
    ox = {"c": -w / 2, "l": 0, "r": -w, "tl": 0, "t": -w / 2, "b": -w / 2}[anchor]
    oy = {"c": -h / 2, "l": -h / 2, "r": -h / 2, "tl": 0, "t": 0, "b": -h}[anchor]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale / rs, scale / rs)
    ctx.set_source_surface(s, ox * rs, oy * rs)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return w * scale, h * scale


def text_size(text, size, weight="B"):
    s = text_surface(text, size, TEXT, weight)
    return s.get_width(), s.get_height()


# ---------- timing ----------
_CTP = os.path.join(ROOT, "build", "chartimes.json")
_CT = json.load(open(_CTP, encoding="utf-8")) if os.path.exists(_CTP) else {}


def scene_audio_dur(sid):
    return _CT[sid]["dur"]


def phrase_time(sid, phrase, which="start", snap=True, occurrence=0):
    """Time (s, relative to narration WAV start) at which `phrase` is spoken."""
    d = _CT[sid]
    narr = d["narr"]
    i = -1
    for _ in range(occurrence + 1):
        i = narr.find(phrase, i + 1)
    if i < 0:
        raise KeyError(f"{sid}: phrase not found: {phrase}")
    if which == "end":
        j = i + len(phrase) - 1
        return d["t"][j] + 0.12
    t = d["t"][i]
    if snap:
        prev = [s for s in d["sils"] if t - 1.0 <= s[1] <= t + 0.25]
        if prev:
            a, b = prev[-1]
            t = max((a + b) / 2, b - 0.3)
    return t

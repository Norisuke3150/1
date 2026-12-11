#!/usr/bin/env python3
"""ネタ①（五重塔）YouTube ショート最終ビルド。

  python3 retime.py   # （任意）ナレーションから境界を取り直して script.json / audio_mapping.txt を再生成
  python3 build.py    # out/neta1_final.mp4（1080x1920 30fps）と out/neta1_final_確認用.mp4（720p）

clips/ に script.json の file 名でクリップが無いショットは、ショットIDを書いた仮映像で埋める
（テロップ・図解・音のタイミング確認用）。se/ に無い効果音は簡易合成して se/ に書き出す。
"""
import json, math, re, subprocess, sys, wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT / "script.json").read_text())
W, H, FPS = S["output"]["width"], S["output"]["height"], S["output"]["fps"]
TOTAL = S["output"]["duration"]
NFR = int(round(TOTAL * FPS))
SR = 48000
FONT = ROOT / "fonts" / "NotoSansCJKjp-Black.otf"
FONT_URL = "https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/Japanese/NotoSansCJKjp-Black.otf"
ST = S["style"]
SIZES = ST["sizes_px"]
XFADE = 0.30  # B5-B -> B6-A のクロスディゾルブ


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode())


# ───────────────────────────── 効果音（無ければ合成）
def _bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _lp(x, f, order=4):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


def _norm(x, peak=0.89):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def synth(name, rng):
    t = lambda d: np.arange(int(d * SR)) / SR
    if name == "earth_rumble_boom":
        tt = t(4.0)
        rum = _lp(rng.standard_normal(tt.size), 90) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * tt) ** 2)
        rum *= np.minimum(tt / 0.15, 1)
        f = 55 * np.exp(-tt * 0.6) + 30
        boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6)
        crack = _bp(rng.standard_normal(tt.size), 200, 1500) * np.exp(-tt * 9) * 0.5
        return _norm(rum * 0.8 + boom * 1.2 + crack)
    if name == "wood_creak":
        tt = t(3.0)
        out = np.zeros(tt.size)
        for st, ln, f0 in [(0.05, 0.55, 180), (0.75, 0.45, 240), (1.35, 0.7, 150), (2.2, 0.5, 210)]:
            n = int(ln * SR); s = int(st * SR)
            u = np.arange(n) / SR
            f = f0 * (1 + 0.35 * np.sin(2 * np.pi * (1.3 / ln) * u)) * (1 + 0.04 * rng.standard_normal(n).cumsum() / 300)
            ph = 2 * np.pi * np.cumsum(f) / SR
            stick = (np.sin(ph) > 0.6).astype(float) * (0.6 + 0.4 * rng.random(n))  # stick-slip パルス
            g = _bp(stick, 250, 2500) * np.sin(np.pi * u / ln) ** 0.7
            out[s:s + n] += g[: out.size - s]
        return _norm(out)
    if name == "rumble_fadeout":
        tt = t(1.2)
        rum = _lp(rng.standard_normal(tt.size), 100) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.5 * tt) ** 2)
        return _norm(rum * np.clip(1 - tt / 1.0, 0, 1) ** 2)
    if name == "birds_soft":
        tt = t(6.0)
        out = np.zeros(tt.size)
        for k in range(14):
            s = rng.uniform(0.1, 5.6); n = int(rng.uniform(0.06, 0.13) * SR)
            u = np.arange(n) / SR
            f = rng.uniform(3000, 4600) + rng.uniform(-1500, 900) * u / u[-1]
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / u[-1]) ** 2
            i = int(s * SR); out[i:i + n] += ch[: out.size - i] * rng.uniform(0.4, 1.0)
        return _norm(out)
    if name == "discover_ping":
        tt = t(0.6)
        out = np.zeros(tt.size)
        for st, f in [(0.0, 1318.5), (0.07, 1975.5)]:
            u = np.clip(tt - st, 0, None)
            out += (tt >= st) * (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2 * f * u)) * np.exp(-u * 9)
        return _norm(out)
    if name == "sway_rumble_low":
        tt = t(7.0)
        rum = _lp(rng.standard_normal(tt.size), 80) * (0.55 + 0.45 * np.sin(2 * np.pi * tt / 1.2) ** 2)
        return _norm(rum * np.minimum(tt / 0.4, 1))
    if name == "soft_whoosh_decay":
        tt = t(1.4)
        noise = rng.standard_normal(tt.size)
        out = np.zeros(tt.size)
        # 帯域を下げながら（1800→300Hz）
        for i0 in range(0, tt.size, 2400):
            seg = slice(i0, min(i0 + 2400 + 600, tt.size))
            fc = 1800 * (300 / 1800) ** (i0 / tt.size)
            out[seg] += _bp(noise[seg], fc * 0.6, fc * 1.6) * np.hanning(seg.stop - seg.start)
        env = np.minimum(tt / 0.25, 1) * np.exp(-np.maximum(tt - 0.25, 0) * 3.2)
        return _norm(out * env)
    if name == "city_ambience":
        tt = t(4.0)
        br = np.cumsum(rng.standard_normal(tt.size)); br -= _lp(br, 20, 2)
        amb = _lp(br, 700) + 0.15 * np.sin(2 * np.pi * 100 * tt)
        return _norm(amb * np.minimum(tt / 0.5, 1))
    if name == "ending_reverb_tail":
        tt = t(3.0)
        out = np.zeros(tt.size)
        for f, a in [(220, 1.0), (329.6, 0.7), (440, 0.5), (659.3, 0.25)]:
            out += a * np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * (1 + 0.003 * np.sin(2 * np.pi * 4 * tt))
        ir = rng.standard_normal(int(1.5 * SR)) * np.exp(-np.arange(int(1.5 * SR)) / SR * 3)
        wet = signal.fftconvolve(out * np.exp(-tt * 6), ir)[: tt.size]
        env = np.minimum(tt / 0.05, 1) * np.exp(-tt * 1.4)
        return _norm(out * env * 0.5 + _norm(wet) * 0.6)
    raise KeyError(name)


def read_wav(p):
    """任意の音声 → 48k mono float"""
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR),
                                   "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)


def write_wav(p, x, ch=1):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def parse_se():
    txt = (ROOT / "audio_mapping.txt").read_text()
    sec = txt.split("[SE]", 1)[1].split("\n[", 1)[0]
    rows = []
    for ln in sec.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        t, shot, f, desc, vol, du = [c.strip() for c in ln.split(",", 5)]
        t = float(t)
        m = re.match(r"until\s+([\d.]+)", du)
        d = (float(m.group(1)) - t) if m else (None if du == "shot" else float(du))
        rows.append(dict(t=t, shot=shot, file=f, desc=desc, vol=float(vol), dur=d))
    return rows


def build_audio(out_wav):
    narr = read_wav(ROOT / S["audio"]["narration"])
    n = int(round(TOTAL * SR))
    narr = np.pad(narr, (0, max(0, n - narr.size)))[:n]
    # 発話区間（-6dB ダッキング用）
    win = int(0.03 * SR)
    rms = np.sqrt(np.convolve(narr ** 2, np.ones(win) / win, "same"))
    speech = (rms > 10 ** (-38 / 20)).astype(float)
    speech = np.convolve(speech, np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")  # 前後をなめらかに
    duck = 10 ** (-6 * np.clip(speech * 2, 0, 1) / 20)

    se_bus = np.zeros(n)
    rng = np.random.default_rng(7)
    made = []
    for r in parse_se():
        p = ROOT / r["file"]
        if not p.exists():
            p.parent.mkdir(exist_ok=True)
            write_wav(p, synth(p.stem, rng))
            made.append(p.name)
        x = read_wav(p)
        if r["dur"] is not None:
            x = x[: int(r["dur"] * SR)]
            fo = min(int(0.15 * SR), x.size)
            x[-fo:] *= np.linspace(1, 0, fo)
        i = int(round(r["t"] * SR))
        seg = x[: max(0, n - i)] * 10 ** (r["vol"] / 20)
        se_bus[i:i + seg.size] += seg
    mix = narr + se_bus * duck
    peak = np.max(np.abs(mix))
    if peak > 0.97:
        mix *= 0.97 / peak
    write_wav(out_wav, mix)
    if made:
        print("合成したSE:", ", ".join(made))


# ───────────────────────────── 文字・図形
if not FONT.exists():
    FONT.parent.mkdir(exist_ok=True)
    run(["curl", "-sSL", "-o", str(FONT), FONT_URL])
_fonts = {}


def font(px):
    if px not in _fonts:
        _fonts[px] = ImageFont.truetype(str(FONT), px)
    return _fonts[px]


def text_img(text, px, fill="#FFFFFF", stroke=None, stroke_w=None):
    stroke = stroke or ST["telop_stroke"]["color"]
    sw = ST["telop_stroke"]["width"] if stroke_w is None else stroke_w
    f = font(px)
    l, t, r, b = f.getbbox(text, stroke_width=sw)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


MARGIN = 48


def telop_img(tp):
    """テロップ画像。画面からはみ出す場合は「（よみ）」を小さく2行目へ、それでも無理なら縮小。"""
    px = SIZES[tp["size"]]
    txt = tp["text"]
    cx = tp["pos"]["x"] * W
    room = 2 * min(cx - MARGIN, W - MARGIN - cx)
    im = text_img(txt, px)
    if im.width > room:
        m = re.match(r"^(.*?)（(.+)）$", txt)
        if m:
            a, b = text_img(m.group(1), px), text_img(m.group(2), SIZES["M"] if px > SIZES["M"] else int(px * .6))
            im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height - 6), (0, 0, 0, 0))
            im.alpha_composite(a, ((im.width - a.width) // 2, 0))
            im.alpha_composite(b, ((im.width - b.width) // 2, a.height - 6))
        while im.width > W - 2 * MARGIN:
            px = int(px * 0.92)
            im = text_img(txt, px)
    return im


def place(im, pos, anchor="center"):
    x = pos["x"] * W - im.width / 2
    y = pos["y"] * H - im.height / 2
    x = min(max(x, MARGIN), W - MARGIN - im.width)  # 画面外にはみ出さない
    return int(round(x)), int(round(y))


def paste(layer, im, xy, alpha=1.0):
    """layer: RGBA float32 [0,1] (H,W,4)。premultiplied でなく通常の over 合成"""
    if alpha <= 0:
        return
    a = np.asarray(im, np.float32) / 255.0
    x, y = xy
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + im.width, W), min(y + im.height, H)
    if x1 <= x0 or y1 <= y0:
        return
    src = a[y0 - y:y1 - y, x0 - x:x1 - x]
    sa = src[..., 3:4] * alpha
    dst = layer[y0:y1, x0:x1]
    da = dst[..., 3:4]
    oa = sa + da * (1 - sa)
    rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[..., :3] = rgb
    dst[..., 3:4] = oa


class Canvas:
    """cv2 でアンチエイリアス描画 → RGBA。色ごとに描いて over 合成する。"""

    def __init__(self):
        self.layer = np.zeros((H, W, 4), np.float32)

    def stroke(self, fn, color, alpha=1.0):
        """fn(mask) で 255 を描く。mask の AA を alpha として color を重ねる"""
        m = np.zeros((H, W), np.uint8)
        fn(m)
        a = (m.astype(np.float32) / 255.0 * alpha)[..., None]
        if not a.any():
            return
        c = np.array(hex2rgb(color) if isinstance(color, str) else color, np.float32) / 255.0
        L = self.layer
        da = L[..., 3:4]
        oa = a + da * (1 - a)
        L[..., :3] = (c * a + L[..., :3] * da * (1 - a)) / np.maximum(oa, 1e-6)
        L[..., 3:4] = oa


def P(pt):
    return int(round(pt["x"] * W)), int(round(pt["y"] * H))


def draw_arrow(cv, p0, p1, color, prog, alpha=1.0, th=16):
    (x0, y0), (x1, y1) = p0, p1
    xe, ye = x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog
    ang = math.atan2(ye - y0, xe - x0)
    hl = min(56, 0.45 * math.hypot(xe - x0, ye - y0) + 1)
    base = (xe - hl * 0.8 * math.cos(ang), ye - hl * 0.8 * math.sin(ang))
    head = np.array([[xe, ye],
                     [xe - hl * math.cos(ang - 0.5), ye - hl * math.sin(ang - 0.5)],
                     [xe - hl * math.cos(ang + 0.5), ye - hl * math.sin(ang + 0.5)]])
    S4 = 16  # サブピクセル精度

    def shape(w_extra):
        def f(m):
            cv2.line(m, (int(x0 * S4), int(y0 * S4)), (int(base[0] * S4), int(base[1] * S4)), 255,
                     th + w_extra, cv2.LINE_AA, shift=4)
            hh = head.copy()
            if w_extra:
                c = hh.mean(0); hh = c + (hh - c) * (1 + w_extra / hl * 0.9)
            cv2.fillConvexPoly(m, (hh * S4).astype(np.int32), 255, cv2.LINE_AA, shift=4)
        return f
    cv.stroke(shape(10), (0, 0, 0), 0.75 * alpha)
    cv.stroke(shape(0), color, alpha)


def draw_circle(cv, c, r, color, prog, alpha=1.0, th=10):
    ang = 360 * prog

    def f(w):
        return lambda m: cv2.ellipse(m, (c[0] * 16, c[1] * 16), (r * 16, r * 16), -90, 0, ang, 255, th + w,
                                     cv2.LINE_AA, shift=4)
    cv.stroke(f(8), (0, 0, 0), 0.6 * alpha)
    cv.stroke(f(0), color, alpha)


def draw_waveforms(cv, g, lt):
    rg = g["region"]
    x0, y0, w, h = rg["x"] * W, rg["y"] * H, rg["w"] * W, rg["h"] * H
    show = ease((lt - g["appear_at"]) / 0.4)
    if show <= 0:
        return
    # 下地パネル
    cv.stroke(lambda m: cv2.rectangle(m, (int(x0), int(y0)), (int(x0 + w), int(y0 + h)), 255, -1), (6, 10, 24),
              0.62 * show)
    cy = y0 + h * 0.56
    cv.stroke(lambda m: cv2.line(m, (int(x0 + 30), int(cy)), (int(x0 + w - 30), int(cy)), 255, 2, cv2.LINE_AA),
              (255, 255, 255), 0.35 * show)
    T = g["period_sec"]
    lam = w / 2.4                      # 画面内に約2.4周期
    amp = g["amplitude"] * h
    xs = np.arange(x0 + 30, x0 + w - 30, 2.0)
    xr = x0 + 30 + (w - 60) * show      # 右から左に描き込む…ではなく左から出す
    xs = xs[xs <= xr]
    for wv in g["waves"]:
        ph = math.radians(wv["phase_deg"])
        # right_to_left: 時間とともに模様が左へ流れる
        y = cy - amp * np.sin(2 * np.pi * ((xs - x0) / lam + lt / T) + ph)
        pts = (np.stack([xs, y], 1) * 16).astype(np.int32)[None]
        cv.stroke(lambda m: cv2.polylines(m, pts, False, 255, 22, cv2.LINE_AA, shift=4), wv["color"], 0.25 * show)
        cv.stroke(lambda m: cv2.polylines(m, pts, False, 255, 9, cv2.LINE_AA, shift=4), wv["color"], show)
    return show


def legend_imgs(g):
    out = []
    for wv in g["waves"]:
        out.append((wv["color"], text_img(wv["label"], 44, stroke_w=4)))
    return out


# ───────────────────────────── 映像ソース
def clip_frames(shot, n_frames):
    p = ROOT / shot["file"]
    need = n_frames / FPS
    if not p.exists():
        return None
    d = probe_dur(p)
    speed = 1.0 if d >= need else d / need
    if speed < 1.0:
        print(f"  {shot['id']}: クリップ {d:.2f}s < 必要 {need:.2f}s → {speed:.2f}倍速スロー"
              + ("（0.9倍より遅い）" if speed < 0.9 else ""))
    vf = (f"setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H},format=rgb24")
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-vf", vf, "-frames:v", str(n_frames),
                                   "-an", "-f", "rawvideo", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < n_frames:  # 端数フレーム不足のみ（数フレーム）
        fr = np.concatenate([fr, np.repeat(fr[-1:], n_frames - len(fr), 0)])
    return fr


def placeholder(shot, n_frames):
    yy = np.linspace(0, 1, H)[:, None, None]
    base = (np.array([10, 16, 34]) * (1 - yy) + np.array([22, 40, 70]) * yy).astype(np.float32)
    bg = np.broadcast_to(base, (H, W, 3)).copy()
    im = Image.fromarray(bg.astype(np.uint8))
    d = ImageDraw.Draw(im)
    lab = text_img(shot["id"], 150, fill="#2B3A55", stroke="#2B3A55", stroke_w=0)
    im.paste(lab, ((W - lab.width) // 2, int(H * 0.18)), lab)
    sub = text_img(f"{Path(shot['file']).name}  未配置", 40, fill="#4A5D80", stroke_w=0)
    im.paste(sub, ((W - sub.width) // 2, int(H * 0.18) + lab.height + 10), sub)
    for i in range(0, H, 120):
        d.line([(0, i), (W, i)], fill=(30, 44, 70), width=1)
    arr = np.asarray(im)
    return np.repeat(arr[None], n_frames, 0)


# ───────────────────────────── 本体
def main():
    out = ROOT / S["output"]["file"]
    out.parent.mkdir(exist_ok=True)
    mix = out.parent / "mix.wav"
    print("音声ミックス…")
    build_audio(mix)

    shots = S["shots"]
    starts = [int(round(s["start"] * FPS)) for s in shots] + [NFR]
    # テロップ・凡例などの静止画を先に作る
    for s in shots:
        s["_tel"] = [(tp, telop_img(tp)) for tp in s["telops"]]
        for g in s["graphics"]:
            if g["type"] == "waveform_pair":
                g["_leg"] = legend_imgs(g)
            if g.get("label"):
                g["_lab"] = text_img(g["label"], SIZES["M"])

    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(mix), "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
         "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-af", "alimiter=limit=0.95:level=false",
         "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)

    missing = []
    prev_tail = None
    for k, s in enumerate(shots):
        n = starts[k + 1] - starts[k]
        nx = int(round(XFADE * FPS)) if k + 1 < len(shots) and shots[k + 1].get("transition_in") else 0
        fr = clip_frames(s, n + nx)
        if fr is None:
            missing.append(s["file"])
            fr = placeholder(s, n + nx)
        tail = fr[n:] if nx else None
        rng = np.random.default_rng(k)
        ph = rng.uniform(0, 6, 4)
        for i in range(n):
            lt = i / FPS
            f = fr[i]
            # 画面揺れ
            for g in s["graphics"]:
                if g["type"] == "screen_shake" and lt >= g["appear_at"]:
                    amp = {"low": 7, "mid": 14, "high": 24}[g.get("intensity", "low")]
                    dx = amp * (math.sin(2 * math.pi * 5.3 * lt + ph[0]) + 0.5 * math.sin(2 * math.pi * 11.7 * lt + ph[1]))
                    dy = amp * 0.7 * (math.sin(2 * math.pi * 6.1 * lt + ph[2]) + 0.5 * math.sin(2 * math.pi * 13.3 * lt + ph[3]))
                    z = 1 + 2.2 * amp / W
                    M = np.array([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]], np.float32)
                    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            # クロスディゾルブ（前ショットの続きを重ねる）
            if s.get("transition_in") and prev_tail is not None and i < len(prev_tail):
                a = (i + 1) / (len(prev_tail) + 1)
                f = (f.astype(np.float32) * a + prev_tail[i].astype(np.float32) * (1 - a)).astype(np.uint8)

            cv = Canvas()
            used = False
            for g in s["graphics"]:
                t0 = g.get("appear_at", 0)
                if lt < t0 or g["type"] == "screen_shake":
                    continue
                if g["type"] == "arrow":
                    vis = 1.0
                    if "duration" in g:
                        vis = 1 - ease((lt - t0 - g["duration"]) / 0.2) if lt > t0 + g["duration"] else 1.0
                    if vis <= 0:
                        continue
                    pr = ease((lt - t0) / 0.4)
                    draw_arrow(cv, P(g["from"]), P(g["to"]), g["color"], pr, vis)
                    if "_lab" in g:
                        lab = g["_lab"]
                        (ax, ay), (bx, by) = P(g["from"]), P(g["to"])
                        paste(cv.layer, lab, (int(min(ax, bx) - lab.width - 14), int((ay + by) / 2 - lab.height / 2)),
                              vis * ease((lt - t0) / 0.25))
                    used = True
                elif g["type"] == "circle":
                    c = P(g["center"]); r = int(g["radius"] * W)
                    draw_circle(cv, c, r, g["color"], ease((lt - t0) / 0.4))
                    used = True
                elif g["type"] == "divider_line":
                    x = int(g["x"] * W)
                    a = g.get("opacity", 1) * ease((lt - t0) / 0.3)
                    cv.stroke(lambda m: cv2.line(m, (x, int(g["y_from"] * H)), (x, int(g["y_to"] * H)), 255, 4,
                                                 cv2.LINE_AA), g["color"], a)
                    used = True
                elif g["type"] == "waveform_pair":
                    show = draw_waveforms(cv, g, lt)
                    if show and g.get("show_legend"):
                        rg = g["region"]
                        lx, ly = int(rg["x"] * W + 36), int(rg["y"] * H + 22)
                        for col, im in g["_leg"]:
                            cv.stroke(lambda m: cv2.line(m, (lx, ly + im.height // 2), (lx + 56, ly + im.height // 2),
                                                         255, 10, cv2.LINE_AA), col, show)
                            paste(cv.layer, im, (lx + 70, ly), show)
                            lx += 70 + im.width + 48
                    used = True
            for tp, im in s["_tel"]:
                t0 = tp["appear_at"]
                if lt < t0:
                    continue
                p = ease((lt - t0) / 0.25)
                x, y = place(im, tp["pos"])
                paste(cv.layer, im, (x, y + int(round(28 * (1 - p)))), p)
                used = True
            if used:
                L = cv.layer
                f = (f.astype(np.float32) * (1 - L[..., 3:4]) + L[..., :3] * 255 * L[..., 3:4] + 0.5).astype(np.uint8)
            enc.stdin.write(np.ascontiguousarray(f).tobytes())
        prev_tail = tail
        print(f"  {s['id']} {s['start']:6.2f}-{s['end']:6.2f}  {n}f" + ("  (仮映像)" if s["file"] in missing else ""))
    enc.stdin.close()
    enc.wait()
    assert enc.returncode == 0

    chk = out.with_name(out.stem + "_確認用.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "26",
         "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(chk)])
    print("完成:", out, f"({out.stat().st_size / 1e6:.1f} MB)")
    print("確認用:", chk, f"({chk.stat().st_size / 1e6:.1f} MB)")
    if missing:
        print(f"\n未配置クリップ {len(missing)} 本（仮映像で代用）:")
        for m in missing:
            print("  ", m)


if __name__ == "__main__":
    main()

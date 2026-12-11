"""字幕: narration_text を 1 画面（最大 2 行）単位に分割し、発話区間に比例配分して描画する."""
import re

from PIL import ImageDraw, ImageFilter, Image

from .config import H, PALETTE, W
from .draw import blur_shadow, font, rgba

NO_HEAD = set("、。，．・：；？！ー）」』】〕ゃゅょっぁぃぅぇぉャュョッァィゥェォ々")
NO_TAIL = set("（「『【〔")


def _wrap(s, n):
    lines, cur = [], ""
    for ch in s:
        if len(cur) >= n and ch not in NO_HEAD and (not cur or cur[-1] not in NO_TAIL):
            lines.append(cur)
            cur = ""
        cur += ch
    if cur:
        lines.append(cur)
    return lines


def _balanced(s, n, max_lines):
    """行長を均等に近づけた折り返し（読点の直後を優先）."""
    k = max(1, -(-len(s) // n))
    target = -(-len(s) // k)
    lines, cur = [], ""
    for i, ch in enumerate(s):
        cur += ch
        rest = s[i + 1:]
        if not rest or len(lines) == k - 1:
            continue
        good_break = ch in "、。" and len(cur) >= target * 0.6
        if (len(cur) >= target or good_break) and rest[0] not in NO_HEAD and ch not in NO_TAIL:
            lines.append(cur)
            cur = ""
    if cur:
        lines.append(cur)
    return lines if all(len(l) <= n + 1 for l in lines) else _wrap(s, n)


def split_chunks(text, max_chars, max_lines):
    """[[line, line], ...]"""
    text = re.sub(r"\s+", "", text or "")
    if not text:
        return []
    cap = max_chars * max_lines
    sentences = [s for s in re.split(r"(?<=[。！？])", text) if s]
    pieces = []
    for s in sentences:
        if len(s) <= cap:
            pieces.append(s)
            continue
        buf = ""
        for part in re.split(r"(?<=、)", s):
            if len(buf) + len(part) <= cap:
                buf += part
            else:
                if buf:
                    pieces.append(buf)
                while len(part) > cap:
                    pieces.append(part[:cap])
                    part = part[cap:]
                buf = part
        if buf:
            pieces.append(buf)
    # 短すぎる断片は前と結合
    merged = []
    for p in pieces:
        if merged and len(merged[-1]) + len(p) <= cap and len(p) < max_chars * 0.5:
            merged[-1] += p
        else:
            merged.append(p)
    return [_balanced(p, max_chars, max_lines) for p in merged]


def schedule(chunks, t0, t1):
    """チャンクを文字数比例で [t0, t1] に配分 → [(start, end, lines)]."""
    if not chunks:
        return []
    lens = [sum(len(l) for l in c) for c in chunks]
    tot = sum(lens)
    out, t = [], t0
    for c, n in zip(chunks, lens):
        d = (t1 - t0) * n / tot
        out.append((t, t + d, c))
        t += d
    return out


def render(layer, lines, alpha, size=46):
    """画面下部に半透明帯＋影付き白文字."""
    if alpha <= 0 or not lines:
        return
    f = font("sans_bold", size)
    lh = int(size * 1.45)
    widths = [f.getlength(l) for l in lines]
    bw = max(widths) + 72
    bh = lh * len(lines) + 34
    cx = W // 2
    by1 = H - 70
    by0 = by1 - bh
    ImageDraw.Draw(layer).rounded_rectangle((cx - bw / 2, by0, cx + bw / 2, by1), 10,
                                            fill=(6, 9, 15, int(150 * alpha)))
    d = ImageDraw.Draw(layer)
    for i, l in enumerate(lines):
        y = by0 + 17 + lh * i + lh / 2
        blur_shadow(layer, (cx, y), l, f, "mm", int(200 * alpha), off=(2, 2), radius=3)
        d.text((cx, y), l, font=f, fill=rgba(PALETTE.text, alpha), anchor="mm")

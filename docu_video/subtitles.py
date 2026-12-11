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


def _char_class(ch):
    if re.match(r"[ァ-ヴー・]", ch):
        return "kata"
    if re.match(r"[0-9０-９,，.%A-Za-zＡ-Ｚａ-ｚ&/]", ch):
        return "alnum"
    return "other"


def _break_cost(s, i):
    """s[:i] / s[i:] で改行する場合のペナルティ（小さいほど良い）."""
    a, b = s[i - 1], s[i]
    if b in NO_HEAD or a in NO_TAIL:
        return 1e9
    if _char_class(a) == _char_class(b) and _char_class(a) in ("kata", "alnum"):
        return 1e6                       # 語の途中（カタカナ・数字の連続）は割らない
    if a in "、。":
        return 0
    if a in "はがをにでとのもへや" and _char_class(b) != "other" or (a in "はがをにでとのもへや" and b not in "はがをにでとのもへや"):
        return 3
    return 12


def _balanced(s, n, max_lines):
    """1〜2 行に収める。2 行のときは読点・助詞の後で、長さが近くなる位置を選ぶ."""
    if len(s) <= n:
        return [s]
    best, bi = None, None
    for i in range(max(1, len(s) - n), min(len(s), n + 1)):
        c = _break_cost(s, i) + abs(len(s) - 2 * i) * 0.6
        if best is None or c < best:
            best, bi = c, i
    if bi is None or best >= 1e6:
        return _wrap(s, n)
    return [s[:bi], s[bi:]]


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


def schedule(chunks, t0, t1, onsets=None, snap=1.0):
    """チャンクを文字数比例で [t0, t1] に配分し、境界を最寄りの発声開始（−0.05 秒）に吸着 → [(start, end, lines)]."""
    if not chunks:
        return []
    lens = [sum(len(l) for l in c) for c in chunks]
    tot = sum(lens)
    bounds, acc = [t0], 0
    for n in lens[:-1]:
        acc += n
        b = t0 + (t1 - t0) * acc / tot
        if onsets:
            cand = [o for o in onsets if t0 + 0.5 < o < t1 - 0.5 and abs(o - b) <= snap]
            if cand:
                b = min(cand, key=lambda o: abs(o - b)) - 0.05
        bounds.append(max(b, bounds[-1] + 0.5))
    bounds.append(t1)
    return [(bounds[i], bounds[i + 1], c) for i, c in enumerate(chunks)]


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

"""Episode-3 props. World coords; (x, y) is the bottom-centre on the desk unless noted."""
import math
from common import *

RED = hexc("#d8443a")
BLUE_PEN = hexc("#2f6fd0")
NAVY_TXT = hexc("#2c3d5a")
CARD_W, CARD_H = 124, 80


def _grp(ctx, alpha):
    if alpha < 1:
        ctx.push_group()


def _end(ctx, alpha):
    if alpha < 1:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(max(0.0, alpha))


def notice(ctx, x, y, w=118, h=86, alpha=1.0, rot=-0.04):
    """赤印の変更通知書."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 6); fill_stroke(ctx, PAPER, INK, 3.5)
    draw_text(ctx, "変更通知", -w / 2 + 12, -h + 18, 17, NAVY_TXT, "K", anchor="l")
    for i in range(3):
        line(ctx, [(-w / 2 + 12, -h + 40 + i * 13), (w / 2 - 34 - (i % 2) * 14, -h + 40 + i * 13)], hexc("#b8c2d6"), 3)
    circle(ctx, w / 2 - 22, -h + 26, 15); ctx.set_source_rgba(*RED[:3], 0.9); ctx.set_line_width(4); ctx.stroke()
    draw_text(ctx, "変", w / 2 - 22, -h + 26, 15, RED, "K")
    _end(ctx, alpha); ctx.restore()


def card(ctx, x, y, w=CARD_W, h=CARD_H, alpha=1.0, rot=0.0, scale=1.0, red=0.0, red_text="",
         blue=0.0, blue_text="", fold=0.0, check=0.0, label="", text_size=17):
    """白い連絡カード. red: progress of thick red writing; blue: progress of calm blue writing."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    ctx.move_to(-w / 2, -h); ctx.line_to(w / 2 - 22 * fold, -h); ctx.line_to(w / 2, -h + 22 * fold)
    ctx.line_to(w / 2, 0); ctx.line_to(-w / 2, 0); ctx.close_path(); fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
    if fold > 0:
        ctx.move_to(w / 2 - 22 * fold, -h); ctx.line_to(w / 2 - 22 * fold, -h + 22 * fold); ctx.line_to(w / 2, -h + 22 * fold)
        ctx.close_path(); fill_stroke(ctx, hexc("#d9dde6"), INK, 3)
    if label:
        draw_text(ctx, label, -w / 2 + 10, -h + 15, 13, MUTED_DARK, "B", anchor="l")
    if red > 0:
        _write(ctx, red_text, -w / 2 + 10, -h / 2 + 4, w - 20, red, RED, text_size, thick=True)
    if blue > 0:
        _write(ctx, blue_text, -w / 2 + 10, -h / 2 + 6, w - 20, blue, BLUE_PEN, text_size)
    if check > 0:
        k = clamp(check)
        pts = [(w / 2 - 34, -22), (w / 2 - 24, -12), (w / 2 - 6, -36)]
        n = 1 + k * 2
        seg = [pts[0], lerp2(pts[0], pts[1], min(1, n - 1))] if n <= 2 else [pts[0], pts[1], lerp2(pts[1], pts[2], n - 2)]
        line(ctx, seg, hexc("#2f9a5e"), 6)
    _end(ctx, alpha); ctx.restore()


MUTED_DARK = hexc("#6b7a93")


def _write(ctx, text, x0, yc, wmax, k, col, size, thick=False):
    """Reveal text left-to-right like handwriting (clip grows)."""
    if not text:
        n = int(3 * k + 0.999)
        for i in range(n):
            kk = clamp(k * 3 - i)
            yy = yc - 14 + i * 14
            line(ctx, [(x0, yy), (x0 + wmax * kk * (0.9 - 0.15 * (i % 2)), yy + (1 if thick else 0))], col, 7 if thick else 4)
        return
    lines = text.split("\n")
    tot = sum(len(l) for l in lines)
    shown = k * tot
    for i, l in enumerate(lines):
        yy = yc + (i - (len(lines) - 1) / 2) * (size + 4)
        tw, th = text_size(l, size, "K" if thick else "B")
        sc = min(1.0, wmax / max(1, tw))
        frac = clamp(shown / max(1, len(l)))
        shown -= len(l)
        if frac <= 0:
            break
        ctx.save()
        ctx.rectangle(x0 - 2, yy - size, (tw * sc) * frac + 4, size * 2); ctx.clip()
        ctx.translate(x0, yy); ctx.scale(sc, sc)
        draw_text(ctx, l, 0, 0, size, col, "K" if thick else "B", anchor="l")
        ctx.restore()


def bell(ctx, x, y, s=1.0, ring=0.0, t=0.0, alpha=1.0, press=0.0):
    """呼び出しベル (desk service bell)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); _grp(ctx, alpha)
    ellipse(ctx, 0, -8, 38, 10); fill_stroke(ctx, hexc("#3b3f4a"), INK, 3)
    ctx.rectangle(-38, -14, 76, 8); ctx.set_source_rgba(*hexc("#4b505c")); ctx.fill()
    ctx.move_to(-32, -14); ctx.curve_to(-32, -52, 32, -52, 32, -14); ctx.close_path()
    g = cairo.LinearGradient(-30, -50, 30, -14)
    g.add_color_stop_rgba(0, *hexc("#fff0b3")); g.add_color_stop_rgba(0.5, *hexc("#e7b93c")); g.add_color_stop_rgba(1, *hexc("#a9781c"))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
    py = -50 + 6 * press
    ctx.rectangle(-4, py, 8, 10 - 6 * press); fill_stroke(ctx, hexc("#c9cdd6"), INK, 2.5)
    ellipse(ctx, 0, py, 10, 4); fill_stroke(ctx, hexc("#e6e9ef"), INK, 2.5)
    if ring > 0:
        for i in range(3):
            ph = (t * 2.2 + i / 3) % 1
            r = 40 + ph * 50
            a = ring * (1 - ph)
            ctx.arc(0, -34, r, -math.pi * 0.85, -math.pi * 0.15)
            ctx.set_source_rgba(1, 0.92, 0.55, a); ctx.set_line_width(4); ctx.stroke()
    _end(ctx, alpha); ctx.restore()


def pen(ctx, x, y, ang=-0.15, col=RED, L=96, alpha=1.0):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); _grp(ctx, alpha)
    rrect(ctx, -L / 2, -7, L, 14, 7); fill_stroke(ctx, col, INK, 3)
    ctx.move_to(L / 2, -6); ctx.line_to(L / 2 + 16, 0); ctx.line_to(L / 2, 6); ctx.close_path(); fill_stroke(ctx, hexc("#f1e2c7"), INK, 2.5)
    rrect(ctx, -L / 2 + 6, -9, 26, 6, 3); ctx.set_source_rgba(*shade(col, 0.7)); ctx.fill()
    _end(ctx, alpha); ctx.restore()


def phone(ctx, x, y, w=96, h=168, alpha=1.0, rot=0.0, msgs=(), typed="", sent=0.0, t=0.0, scale=1.0):
    """Smartphone, face up, (x,y)=centre. msgs: list of (text, side 'me'/'them', k appear)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h / 2, w, h, 14); fill_stroke(ctx, hexc("#20242d"), INK, 4)
    sx0, sy0, sw, sh = -w / 2 + 6, -h / 2 + 14, w - 12, h - 28
    rrect(ctx, sx0, sy0, sw, sh, 8); ctx.set_source_rgba(*hexc("#eef3fa")); ctx.fill()
    ctx.save(); rrect(ctx, sx0, sy0, sw, sh, 8); ctx.clip()
    ctx.rectangle(sx0, sy0, sw, 14); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    yy = sy0 + 24
    for text, side, k in msgs:
        if k <= 0:
            continue
        k = ease_out(clamp(k))
        fs = 11
        lines = text.split("\n")
        bw = min(sw - 10, max(text_size(l, fs, "B")[0] for l in lines) + 12)
        bh = len(lines) * (fs + 3) + 8
        bx = sx0 + sw - bw - 4 if side == "me" else sx0 + 4
        col = hexc("#9fd0ff") if side == "me" else (hexc("#ffffff") if side == "them" else hexc("#ffe2dc"))
        ctx.save(); ctx.translate(bx + bw / 2, yy + bh / 2); ctx.scale(k, k)
        rrect(ctx, -bw / 2, -bh / 2, bw, bh, 6); fill_stroke(ctx, col, hexc("#5b6b88"), 1.5)
        for i, l in enumerate(lines):
            draw_text(ctx, l, -bw / 2 + 6, -bh / 2 + 4 + fs / 2 + 2 + i * (fs + 3), fs, hexc("#1d2a40"), "B", anchor="l")
        ctx.restore()
        yy += (bh + 5) * k
    if typed:
        rrect(ctx, sx0 + 3, sy0 + sh - 24, sw - 6, 20, 6); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        draw_text(ctx, typed, sx0 + 8, sy0 + sh - 14, 10, hexc("#1d2a40"), "B", anchor="l")
    ctx.restore()
    rrect(ctx, -14, -h / 2 + 5, 28, 5, 2.5); ctx.set_source_rgba(*hexc("#0b0d12")); ctx.fill()
    _end(ctx, alpha); ctx.restore()


def phone_down(ctx, x, y, w=96, h=150, alpha=1.0, rot=0.06):
    """Face-down phone lying on the desk, seen from above-front (flat). (x,y) bottom-centre."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    ctx.scale(1, 0.42)
    rrect(ctx, -w / 2, -h, w, h, 16); fill_stroke(ctx, hexc("#39404f"), INK, 6)
    rrect(ctx, -w / 2 + 10, -h + 10, 30, 40, 9); fill_stroke(ctx, hexc("#232833"), INK, 4)
    circle(ctx, -w / 2 + 25, -h + 22, 6); ctx.set_source_rgba(*hexc("#0b0d12")); ctx.fill()
    _end(ctx, alpha); ctx.restore()


def phone_flat_up(ctx, x, y, w=96, h=150, alpha=1.0, rot=0.06, glow=0.0):
    """Face-up phone lying flat; screen glow."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    ctx.scale(1, 0.42)
    rrect(ctx, -w / 2, -h, w, h, 16); fill_stroke(ctx, hexc("#20242d"), INK, 6)
    rrect(ctx, -w / 2 + 7, -h + 10, w - 14, h - 20, 10); ctx.set_source_rgba(*mix(hexc("#5d7fb0"), hexc("#d8ecff"), glow)); ctx.fill()
    _end(ctx, alpha); ctx.restore()


def plate(ctx, x, y, flip=0.0, alpha=1.0, s=1.0, front_text="小休止"):
    """Tent plate 'small pause'. flip 0 = blank back, 1 = front text. (x,y) bottom-centre."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); _grp(ctx, alpha)
    w, h = 132, 70
    ang = flip * math.pi
    sx = abs(math.cos(ang))
    front = flip > 0.5
    ctx.save(); ctx.scale(max(sx, 0.04), 1)
    ctx.move_to(-w / 2, 0); ctx.line_to(-w / 2 + 6, -h); ctx.line_to(w / 2 - 6, -h); ctx.line_to(w / 2, 0); ctx.close_path()
    fill_stroke(ctx, hexc("#fff8e1") if front else hexc("#b9c1cf"), INK, 4)
    if front:
        rrect(ctx, -w / 2 + 12, -h + 8, w - 24, 8, 4); ctx.set_source_rgba(*COL["takuya"]); ctx.fill()
        draw_text(ctx, front_text, 0, -h / 2 + 6, 24, hexc("#7a5a10"), "K")
    else:
        line(ctx, [(-30, -h / 2), (30, -h / 2)], hexc("#8a93a5"), 5)
    ctx.restore()
    ellipse(ctx, 0, 0, w / 2 + 4, 6); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()
    _end(ctx, alpha); ctx.restore()


SBAR = [("S", "状況"), ("B", "背景"), ("A", "見立て"), ("R", "提案")]


def sbar_sheet(ctx, x, y, w=170, h=112, fill=0.0, circle_k=0.0, alpha=1.0, rot=0.0, scale=1.0, labels=True):
    """4マス整理シート. fill 0..4 boxes filled (fractional), circle_k: red circle on R."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 6); fill_stroke(ctx, hexc("#fffdf6"), INK, 3.5)
    cw, ch = (w - 12) / 2, (h - 12) / 2
    for i, (k, nm) in enumerate(SBAR):
        cx = -w / 2 + 6 + (i % 2) * cw; cy = -h + 6 + (i // 2) * ch
        ctx.rectangle(cx + 2, cy + 2, cw - 4, ch - 4)
        ctx.set_source_rgba(*COL["takuya"][:3], 0.18); ctx.fill_preserve()
        ctx.set_source_rgba(*shade(COL["takuya"], 0.6)[:3], 0.9); ctx.set_line_width(2); ctx.stroke()
        if labels:
            draw_text(ctx, k, cx + 12, cy + 13, 14, shade(COL["takuya"], 0.55), "K")
            draw_text(ctx, nm, cx + 24, cy + 13, 11, NAVY_TXT, "B", anchor="l")
        kk = clamp(fill - i)
        if kk > 0:
            for j in range(2):
                kj = clamp(kk * 2 - j)
                yy = cy + 28 + j * 10
                if yy < cy + ch - 4:
                    line(ctx, [(cx + 8, yy), (cx + 8 + (cw - 18) * kj * (0.95 - 0.25 * j), yy)], BLUE_PEN, 3)
    if circle_k > 0:
        cx = -w / 2 + 6 + cw + cw / 2; cy = -h + 6 + ch + ch / 2
        ctx.new_path()
        ctx.arc(cx, cy, min(cw, ch) * 0.55 + 6, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(circle_k))
        ctx.set_source_rgba(*RED); ctx.set_line_width(4.5); ctx.stroke()
    _end(ctx, alpha); ctx.restore()


def memo_card(ctx, x, y, text, col=hexc("#dff0ff"), txt_col=BLUE_PEN, w=150, h=92, alpha=1.0, rot=-0.04, title="", size=17,
              title_col=None, k_write=1.0, scale=1.0):
    """Small memo with a title strip and handwritten text."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 6); fill_stroke(ctx, col, INK, 3.5)
    if title:
        rrect(ctx, -w / 2, -h, w, 24, 6); ctx.set_source_rgba(*(title_col or txt_col)[:3], 0.9); ctx.fill()
        draw_text(ctx, title, 0, -h + 12, 14, hexc("#ffffff"), "K")
    _write(ctx, text, -w / 2 + 10, -h / 2 + (12 if title else 0), w - 20, k_write, txt_col, size)
    _end(ctx, alpha); ctx.restore()


def red_wall(ctx, x0, x1, y_bottom, height, k, t=0.0):
    """赤い対立の壁 rising from y_bottom. k 0..1 growth."""
    if k <= 0:
        return
    hh = height * ease_out(clamp(k))
    yt = y_bottom - hh
    ctx.save()
    ctx.move_to(x0, y_bottom)
    n = 9
    for i in range(n + 1):
        xx = lerp(x0, x1, i / n)
        ctx.line_to(xx, yt + (10 if i % 2 else -6) + math.sin(t * 3 + i) * 2)
    ctx.line_to(x1, y_bottom); ctx.close_path()
    g = cairo.LinearGradient(0, yt, 0, y_bottom)
    g.add_color_stop_rgba(0, 0.95, 0.28, 0.22, 0.85); g.add_color_stop_rgba(1, 0.62, 0.1, 0.1, 0.65)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(0.35, 0.05, 0.05, 0.9); ctx.set_line_width(4); ctx.stroke()
    # bricks
    bh = 26
    rows = int(hh / bh)
    for r in range(rows):
        yy = y_bottom - (r + 1) * bh
        line(ctx, [(x0 + 4, yy), (x1 - 4, yy)], (0.45, 0.06, 0.06, 0.55), 2.5)
        off = 0 if r % 2 else 34
        xx = x0 + off
        while xx < x1:
            line(ctx, [(xx, yy), (xx, yy + bh)], (0.45, 0.06, 0.06, 0.45), 2.5)
            xx += 68
    ctx.restore()


def q_mark(ctx, x, y, s=1.0, alpha=1.0, col=hexc("#ffd84d")):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    circle(ctx, 0, 0, 26); ctx.set_source_rgba(0.1, 0.14, 0.22, 0.92 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], alpha); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, "？", 0, 1, 30, col, "K", alpha=alpha)
    ctx.restore()


# ----------------------------------------------------------------------------- counterpart (相手)
CP_COL = hexc("#7d8aa3")


def counterpart(ctx, x, y, s=1.0, mood="neutral", arms=0.0, lean=0.0, alpha=1.0, t=0.0, look=-1, label=True, mouth_open=0.0):
    """Generic conversation partner (grey, no accessory), seated, seen from the front-side, facing left (look=-1).
    (x, y) = bottom-centre (desk line). arms: 0 hands down, 1 arms crossed. lean: >0 pulls back."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.translate(lean * 18, -lean * 6)
    c = CP_COL
    # torso
    ctx.move_to(-78, -150); ctx.curve_to(-104, -140, -110, -100, -112, -40); ctx.line_to(-116, 20); ctx.line_to(116, 20)
    ctx.line_to(112, -40); ctx.curve_to(110, -100, 104, -140, 78, -150); ctx.curve_to(36, -166, -36, -166, -78, -150)
    ctx.close_path(); fill_stroke(ctx, c, INK, 5)
    ctx.rectangle(-17, -186, 34, 38); fill_stroke(ctx, SKIN_SH, INK, 4)
    ellipse(ctx, 0, -154, 36, 13); fill_stroke(ctx, shade(c, 0.75), INK, 3.5)
    # head
    hy = -246
    circle(ctx, 0, hy, 78); fill_stroke(ctx, SKIN, INK, 5)
    ctx.move_to(-80, hy + 4); ctx.curve_to(-86, hy - 70, -30, hy - 92, 8, hy - 88); ctx.curve_to(60, hy - 86, 88, hy - 56, 80, hy + 2)
    ctx.curve_to(66, hy - 34, 30, hy - 46, -10, hy - 40); ctx.curve_to(-40, hy - 36, -64, hy - 22, -80, hy + 4); ctx.close_path()
    fill_stroke(ctx, hexc("#4a4f5c"), INK, 5)
    ex = look * 9
    br = {"angry": 0.32, "guard": 0.2, "confused": -0.25, "relieved": -0.1, "calm": 0.0, "neutral": 0.0}.get(mood, 0)
    for sx in (-1, 1):
        circle(ctx, sx * 28 + ex, hy + 8, 8); ctx.set_source_rgba(*INK); ctx.fill()
        ang = br * (-sx) if mood != "confused" else (0.25 if sx < 0 else -0.05)
        ctx.save(); ctx.translate(sx * 28 + ex, hy - 18); ctx.rotate(ang)
        line(ctx, [(-14, 0), (14, 0)], INK, 5); ctx.restore()
    my = hy + 40
    if mood in ("angry", "guard"):
        ctx.move_to(-16 + ex, my + 4); ctx.curve_to(-6 + ex, my - 6, 6 + ex, my - 6, 16 + ex, my + 4)
        ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    elif mood == "confused":
        ctx.move_to(-14 + ex, my); ctx.curve_to(-6 + ex, my - 6, 2 + ex, my + 6, 12 + ex, my)
        ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    elif mood in ("relieved", "calm"):
        ctx.move_to(-16 + ex, my - 4); ctx.curve_to(-6 + ex, my + 8, 6 + ex, my + 8, 16 + ex, my - 4)
        ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    else:
        line(ctx, [(-12 + ex, my), (12 + ex, my)], INK, 4)
    if mouth_open > 0:
        ellipse(ctx, ex, my + 2, 9, 7 * mouth_open); ctx.set_source_rgba(*hexc("#7a2e2e")); ctx.fill()
    if mood == "relieved":
        for sx in (-1, 1):
            ellipse(ctx, sx * 46 + ex, hy + 26, 12, 7); ctx.set_source_rgba(1, 0.6, 0.6, 0.45); ctx.fill()
    # arms
    if arms > 0.5:
        for sx in (-1, 1):
            pts = [(sx * 84, -132), (sx * 96, -60), (-sx * 52, -74)]
            line(ctx, pts, INK, 36); line(ctx, pts, shade(c, 0.92), 27)
        line(ctx, [(-70, -78), (60, -66)], INK, 34); line(ctx, [(-70, -78), (60, -66)], shade(c, 1.05), 25)
    else:
        for sx in (-1, 1):
            pts = [(sx * 84, -132), (sx * 104, -50), (sx * 56, -12)]
            line(ctx, pts, INK, 36); line(ctx, pts, c, 27)
            circle(ctx, sx * 56, -12, 16); fill_stroke(ctx, SKIN, INK, 4)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    if label:
        tw, th = text_size("相手", 22, "K")
        ly = -372
        rrect(ctx, -tw / 2 - 16, ly, tw + 32, th + 12, (th + 12) / 2)
        ctx.set_source_rgba(0.3, 0.35, 0.45, 0.95 * alpha); ctx.fill()
        draw_text(ctx, "相手", 0, ly + (th + 12) / 2, 22, TEXT, "K", alpha=alpha)
    ctx.restore()


def tension(ctx, x, y, k, t=0.0):
    """Zig-zag tension marks."""
    if k <= 0:
        return
    for i in range(3):
        a = -0.9 + i * 0.6
        r0, r1 = 30, 58
        pts = []
        for j in range(5):
            rr = lerp(r0, r1, j / 4)
            off = (6 if j % 2 else -6)
            pts.append((x + math.cos(a) * rr + math.sin(a) * off, y + math.sin(a) * rr - math.cos(a) * off))
        line(ctx, pts, (1, 0.45, 0.35, k * (0.7 + 0.3 * math.sin(t * 9 + i))), 5)

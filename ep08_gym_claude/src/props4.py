"""Episode-4 props (world coords unless noted). (x, y) = bottom-centre on the desk.
Common four items on every desk: 速報チラシ (flyer), タブレット, 白いノート＋鉛筆, 共有スタンプ."""
import math
from common import *
from props3 import _grp, _end, _write, RED, BLUE_PEN, NAVY_TXT, MUTED_DARK

STAMP_RED = hexc("#d23b2f")
FLYER_DX, TAB_DX, NOTE_DX, STAMP_DX = -106, 14, 132, -184
HEADLINE = "この習慣だけで\n結果が劇的に変わる"


# ----------------------------------------------------------------------------- flyer
def flyer(ctx, x, y, w=112, h=92, alpha=1.0, rot=-0.03, scale=1.0, mark=0.0, glow=0.0, tap=0.0):
    """衝撃の見出しがついた速報ニュースのチラシ. mark: red share stamp (0..1). tap: highlight on the bold headline."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    if glow > 0:
        radial_glow(ctx, 0, -h / 2, w, hexc("#ffd84d"), 0.5 * glow)
    rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, hexc("#fbf6ea"), INK, 3.5)
    rrect(ctx, -w / 2 + 6, -h + 6, 30, 13, 3); ctx.set_source_rgba(*hexc("#d8443a")); ctx.fill()
    draw_text(ctx, "速報", -w / 2 + 21, -h + 12.5, 9, hexc("#ffffff"), "K")
    if tap > 0:
        rrect(ctx, -w / 2 + 4, -h + 21, w - 8, 30, 4); ctx.set_source_rgba(1, 0.85, 0.2, 0.55 * tap); ctx.fill()
    draw_text(ctx, HEADLINE, 0, -h + 36, 11, hexc("#1c2333"), "K", spacing=1)
    # tidy little bar graph (decor only, no values)
    for i, bh in enumerate((10, 16, 24)):
        ctx.rectangle(-w / 2 + 12 + i * 12, -10 - bh, 8, bh); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    for i in range(3):
        line(ctx, [(-w / 2 + 56, -30 + i * 8), (w / 2 - 10 - (i % 2) * 10, -30 + i * 8)], hexc("#c3c9d6"), 2.5)
    if mark > 0:
        k = back_out(clamp(mark))
        ctx.save(); ctx.translate(w / 2 - 24, -24); ctx.rotate(-0.25); ctx.scale(k, k)
        circle(ctx, 0, 0, 17); ctx.set_source_rgba(*STAMP_RED[:3], 0.92); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, "共有", 0, 0, 11, STAMP_RED, "K")
        ctx.restore()
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- stamp
def stamp(ctx, x, y, alpha=1.0, s=1.0, lift=0.0, face_down=0.0, rot=0.0):
    """赤い共有スタンプ. lift: raised off the desk (px). face_down: 0 upright … 1 laid upside-down (red face hidden)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y - lift); ctx.rotate(rot); ctx.scale(s, s); _grp(ctx, alpha)
    fd = ease(clamp(face_down))
    if fd < 0.5:
        sq = 1 - 2 * fd
        ctx.scale(1, max(0.05, sq))
        rrect(ctx, -20, -14, 40, 14, 3); fill_stroke(ctx, STAMP_RED, INK, 3)          # rubber base
        rrect(ctx, -14, -24, 28, 11, 3); fill_stroke(ctx, hexc("#e9dccb"), INK, 3)   # wood block
        ctx.move_to(-7, -24); ctx.curve_to(-9, -40, -4, -50, 0, -50); ctx.curve_to(4, -50, 9, -40, 7, -24); ctx.close_path()
        fill_stroke(ctx, hexc("#8c5a3c"), INK, 3)
        circle(ctx, 0, -52, 9); fill_stroke(ctx, hexc("#a8714a"), INK, 3)
    else:
        sq = 2 * fd - 1
        ctx.scale(1, max(0.05, sq))
        # handle down / base up: the red face points to the ceiling and is covered by a grey cap
        circle(ctx, 0, -9, 9); fill_stroke(ctx, hexc("#a8714a"), INK, 3)
        ctx.move_to(-7, -14); ctx.curve_to(-9, -20, -6, -26, -5, -28); ctx.line_to(5, -28); ctx.curve_to(6, -26, 9, -20, 7, -14)
        ctx.close_path(); fill_stroke(ctx, hexc("#8c5a3c"), INK, 3)
        rrect(ctx, -14, -38, 28, 11, 3); fill_stroke(ctx, hexc("#e9dccb"), INK, 3)
        rrect(ctx, -20, -50, 40, 13, 3); fill_stroke(ctx, hexc("#6b7489"), INK, 3)
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- notebook
def notebook(ctx, x, y, w=92, h=64, alpha=1.0, rot=0.03, pencil=True):
    """Closed white notebook + pencil."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
    ctx.rectangle(-w / 2 + 4, -h, 8, h); ctx.set_source_rgba(*hexc("#c9d1df")); ctx.fill()
    for i in range(3):
        line(ctx, [(-w / 2 + 20, -h + 16 + i * 14), (w / 2 - 10, -h + 16 + i * 14)], hexc("#dfe5ef"), 2)
    if pencil:
        ctx.save(); ctx.translate(6, -h * 0.35); ctx.rotate(-0.5)
        rrect(ctx, -38, -4, 66, 8, 3); fill_stroke(ctx, hexc("#f2c14e"), INK, 2.5)
        ctx.move_to(28, -4); ctx.line_to(40, 0); ctx.line_to(28, 4); ctx.close_path(); fill_stroke(ctx, hexc("#f1e2c7"), INK, 2)
        ctx.restore()
    _end(ctx, alpha); ctx.restore()


def open_notebook(ctx, x, y, w=190, h=96, alpha=1.0, fold=1.0, k_left=0.0, k_right=0.0, circle_k=0.0, rot=0.0, scale=1.0,
                  left="記事・AIの\n主張", right="反証・\n別資料"):
    """Takuya's two-page 'balance' notebook (world)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    ww = lerp(w * 0.5, w, ease(fold))
    rrect(ctx, -ww / 2, -h, ww, h, 5); fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
    if fold > 0.3:
        a = lin(fold, 0.3, 1)
        line(ctx, [(0, -h + 4), (0, -4)], hexc("#7c879c")[:3] + (a,), 3)
        draw_text(ctx, "賛成側", -ww / 4, -h + 12, 9, hexc("#a46a12"), "K", alpha=a)
        draw_text(ctx, "反対側", ww / 4, -h + 12, 9, hexc("#2f6fd0"), "K", alpha=a)
    if k_left > 0:
        _write(ctx, left, -ww / 2 + 8, -h / 2 + 6, ww / 2 - 14, k_left, hexc("#a46a12"), 11)
    if k_right > 0:
        _write(ctx, right, 6, -h / 2 + 6, ww / 2 - 14, k_right, BLUE_PEN, 11)
    if circle_k > 0:
        ctx.save(); ctx.translate(ww / 4, -h / 2 + 4); ctx.scale(1, 0.8)
        ctx.new_sub_path(); ctx.arc(0, 0, ww / 4 - 4, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(circle_k))
        ctx.restore(); ctx.set_source_rgba(*hexc("#d8443a")); ctx.set_line_width(3.5); ctx.stroke()
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- tablet (small, on desk)
def tablet(ctx, x, y, w=124, h=84, alpha=1.0, rot=0.0, mode="off", glow=0.0, scale=1.0, tabs_k=0.0, stopped=0.0, redline=0.0):
    """mode: off | article | tabs | ai.  Drawn as a flat tablet seen from the front."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    if glow > 0:
        radial_glow(ctx, 0, -h / 2, w * 0.9, hexc("#8cc8ff"), 0.45 * glow)
    rrect(ctx, -w / 2, -h, w, h, 9); fill_stroke(ctx, hexc("#1f2430"), INK, 3.5)
    sx, sy, sw, sh = -w / 2 + 6, -h + 6, w - 12, h - 12
    if mode == "off" and glow <= 0:
        rrect(ctx, sx, sy, sw, sh, 5); ctx.set_source_rgba(*hexc("#2c3446")); ctx.fill()
    else:
        rrect(ctx, sx, sy, sw, sh, 5); ctx.set_source_rgba(*hexc("#eef3fa")); ctx.fill()
        if mode in ("article", "off"):
            ctx.rectangle(sx, sy, sw, 9); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
            draw_text(ctx, "96%", sx + 22, sy + 30, 14, hexc("#d8443a"), "K")
            for i in range(4):
                line(ctx, [(sx + 44, sy + 22 + i * 10), (sx + sw - 8 - (i % 2) * 12, sy + 22 + i * 10)], hexc("#b8c2d6"), 2.5)
            if redline > 0:
                line(ctx, [(sx + 8, sy + 40), (sx + 8 + 30 * clamp(redline), sy + 40)], hexc("#d8443a"), 3)
            if stopped > 0:
                rrect(ctx, sx + sw - 9, sy + 12, 5, sh - 18, 2); ctx.set_source_rgba(0.3, 0.45, 0.7, stopped); ctx.fill()
        elif mode == "tabs":
            k = ease(clamp(tabs_k))
            half = lerp(sw, sw / 2 - 2, k)
            for j, (cx, col) in enumerate(((sx, hexc("#3f7fc4")), (sx + sw / 2 + 2, hexc("#4fa37a")))):
                if j == 1 and k <= 0:
                    continue
                ww = half if j == 0 else sw / 2 - 2
                xx = cx if j == 0 else lerp(sx + sw, cx, k)
                ctx.rectangle(xx, sy, ww, sh); ctx.set_source_rgba(*hexc("#f8fbff")); ctx.fill()
                ctx.rectangle(xx, sy, ww, 8); ctx.set_source_rgba(*col); ctx.fill()
                for i in range(4):
                    line(ctx, [(xx + 5, sy + 16 + i * 9), (xx + ww - 6 - (i % 2) * 8, sy + 16 + i * 9)], hexc("#b8c2d6"), 2.2)
            if k > 0:
                line(ctx, [(sx + sw / 2, sy + 2), (sx + sw / 2, sy + sh - 2)], hexc("#7c879c"), 1.5)
        elif mode == "ai":
            ctx.rectangle(sx, sy, sw, 9); ctx.set_source_rgba(*hexc("#7a5bd0")); ctx.fill()
            draw_text(ctx, "AI解説", sx + 18, sy + 20, 9, hexc("#7a5bd0"), "K")
            for i in range(3):
                line(ctx, [(sx + 6, sy + 32 + i * 9), (sx + sw - 8 - (i % 2) * 14, sy + 32 + i * 9)], hexc("#b8c2d6"), 2.2)
            for i in range(3):
                draw_text(ctx, f"[{i + 1}]", sx + 14 + i * 22, sy + sh - 8, 8, hexc("#7a5bd0"), "K")
    rrect(ctx, -10, -h + 2, 20, 3, 1.5); ctx.set_source_rgba(*hexc("#0b0d12")); ctx.fill()
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- cards / sticky
SEAT_CARD = {
    "ryo": ("誰のデータかを見る", hexc("#3f7fc4"), hexc("#dceafa")),
    "akira": ("まず一呼吸置く", hexc("#d9603b"), hexc("#ffffff")),
    "miho": ("外から裏を取る", hexc("#4fa37a"), hexc("#e0f3e8")),
    "takuya": ("反対の根拠も並べる", hexc("#e0b13e"), hexc("#fff3cf")),
}


def one_line_card(ctx, x, y, cid, alpha=1.0, k_write=1.0, rot=-0.04, scale=1.0, w=None, size=12):
    """The 1-line card each seat ends with (world). Akira's is a white memo with a red-orange edge."""
    if alpha <= 0:
        return
    text, col, bg = SEAT_CARD[cid]
    w = w or (len(text) * size + 22)
    h = 34
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, bg, INK, 3)
    ctx.rectangle(-w / 2 + 2, -h + 2, 6, h - 4); ctx.set_source_rgba(*col); ctx.fill()
    _write(ctx, text, -w / 2 + 12, -h / 2, w - 18, k_write, shade(col, 0.7) if cid != "akira" else hexc("#2c3d5a"), size)
    _end(ctx, alpha); ctx.restore()


def q_memo(ctx, x, y, alpha=1.0, rot=0.06, text="元の出典は？", scale=1.0):
    """The counterpart's question memo."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    w, h = 108, 40
    rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, hexc("#eef1f7"), INK, 3)
    draw_text(ctx, text, 0, -h / 2, 13, hexc("#4a5674"), "K")
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- screen-space tablet (close-up insert)
def tablet_insert(ctx, x, y, w, h, alpha=1.0, k=1.0, src=None):
    """Big tablet frame in screen space; returns the screen rect (sx, sy, sw, sh) for content. Grows out of src."""
    kk = ease_out(clamp(k))
    if src:
        x, y = lerp(src[0], x, kk), lerp(src[1], y, kk)
        w, h = lerp(src[2], w, kk), lerp(src[3], h, kk)
    ctx.save(); ctx.push_group()
    rrect(ctx, x + 8, y + 12, w, h, 30); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    rrect(ctx, x, y, w, h, 30); fill_stroke(ctx, hexc("#1f2430"), INK, 5)
    sx, sy, sw, sh = x + 22, y + 22, w - 44, h - 44
    rrect(ctx, sx, sy, sw, sh, 12); ctx.set_source_rgba(*hexc("#f4f7fc")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha * min(1, k * 3)); ctx.restore()
    return sx, sy, sw, sh


def connector(ctx, a, b, col=hexc("#cbd5e1"), alpha=1.0):
    """thin dotted line from world prop (screen point a) to insert (screen point b)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.set_dash([6, 8]); ctx.move_to(*a); ctx.line_to(*b)
    ctx.set_source_rgba(*col[:3], 0.6 * alpha); ctx.set_line_width(3); ctx.stroke(); ctx.restore()
    circle(ctx, a[0], a[1], 6); ctx.set_source_rgba(*col[:3], 0.8 * alpha); ctx.fill()

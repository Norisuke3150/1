"""Episode 5 — cut-driven scenes.  Every cut of script.json has a draw function; times come from build/plan.json
(line start/end on the assembled audio).  Parts: 'pre' (導入, before the OP) and 'main' (第1章〜終盤)."""
import json
from base3 import bubble, box, text_lines, arrow, ink_mark, poses_default, cam_path, world_to_screen
from engine import *
from props5 import *
from props3 import counterpart, q_mark, tension, RED, NAVY_TXT

PLAN = json.load(open(os.path.join(ROOT, "build", "plan.json")))
SEC = {s["section_id"]: s for s in SCRIPT["sections"]}
CUTS = {c["cut_id"]: dict(c, sec=s["section_id"]) for s in SCRIPT["sections"] for c in s["cuts"]}
LINE = {l["line_id"]: l for c in CUTS.values() for l in c["lines"]}
SPK = {"リョウ": "ryo", "アキラ": "akira", "ミホ": "miho", "タクヤ": "takuya"}
GOLD = hexc("#ffd84d")
ORANGE_TINT = (1.0, 0.52, 0.18, 0.13)

CITE = {
    "s0_c02": "出典：Danziger, Levav & Avnaim-Pesso 2011（PNAS）",
    "s0_c03": "出典：Danziger, Levav & Avnaim-Pesso 2011（PNAS）",
    "s1_c03": "出典：Linder et al. 2014（JAMA Internal Medicine）",
    "s2_c03": "出典：Iyengar & Lepper 2000（J. Personality and Social Psychology）",
    "s2_c05": "出典：Iyengar, Huberman & Jiang 2004（Pension Design and Structure）",
    "s4_c05": "出典：Vohs et al. 2008（J. Personality and Social Psychology）",
    "s5_c01": "出典：Chernev, Böckenholt & Goodman 2015（J. Consumer Psychology）",
}


# ============================================================================ timeline
class Seg:
    def __init__(self, part, kind, key, t0, t1):
        self.part, self.kind, self.key, self.t0, self.t1 = part, kind, key, t0, t1
        self.dur = (t1 - t0) if t1 is not None else 0.0
        self.lines = [l for l in PLAN[part]["lines"] if l["cut"] == key] if kind == "cut" else []

    def L(self, i, which=None):
        l = self.lines[i]
        a, b = l["t0"] - self.t0, l["t1"] - self.t0
        return a if which == "a" else b if which == "b" else (a, b)


def segments(part):
    P = PLAN[part]
    starts = []
    for l in P["lines"]:
        if not starts or starts[-1][0] != l["cut"]:
            starts.append((l["cut"], l["t0"]))
    segs, cards = [], {c[0]: (c[1], c[2]) for c in P["cards"]}
    for i, (cut, t0) in enumerate(starts):
        sec = CUTS[cut]["sec"]
        if sec in cards and (i == 0 or CUTS[starts[i - 1][0]]["sec"] != sec):
            a, b = cards[sec]
            segs.append(Seg(part, "card", sec, a, b))
            s0 = b
        else:
            s0 = 0.0 if i == 0 else max(segs[-1].t0 + 0.5, t0 - 0.30)
        if segs and segs[-1].kind == "cut":
            segs[-1].t1 = s0; segs[-1].dur = s0 - segs[-1].t0
        segs.append(Seg(part, "cut", cut, s0, None))
        nxt = starts[i + 1] if i + 1 < len(starts) else None
    segs[-1].t1 = P["dur"]; segs[-1].dur = P["dur"] - segs[-1].t0
    for i in range(len(segs) - 1):
        if segs[i].kind == "cut" and segs[i + 1].kind == "card":
            segs[i].t1 = segs[i + 1].t0; segs[i].dur = segs[i].t1 - segs[i].t0
    return segs


# ============================================================================ subtitles (with speaker tag)
def _sub_chunks(part):
    out = []
    lines = PLAN[part]["lines"]
    for k, l in enumerate(lines):
        chunks = LINE[l["line_id"]]["subtitle_chunks"]
        texts = ["\n".join(c["lines"]) for c in chunks]
        n = [max(1, len(x.replace("\n", ""))) for x in texts]
        dur = l["t1"] - l["t0"]
        t = l["t0"]
        nxt = lines[k + 1]["t0"] if k + 1 < len(lines) else l["t1"] + 1.0
        for j, (tx, m) in enumerate(zip(texts, n)):
            a = t; b = t + dur * m / sum(n)
            end = b if j < len(texts) - 1 else min(max(l["t1"] + 0.35, l["t0"] + 1.2), nxt - 0.06)
            out.append((a - 0.05, end, tx, l["speaker"]))
            t = b
    return out


SUBS = {p: _sub_chunks(p) for p in PLAN}


def draw_subtitle(E, ctx, part, t):
    for a, b, text, spk in SUBS[part]:
        if a <= t < b:
            al = min(lin(t, a, a + 0.12), 1 - lin(t, b - 0.10, b))
            size = 48
            tw, th = text_size(text, size, "B")
            pw, ph = min(1640, tw + 96), th + 34
            cy = 965
            rrect(ctx, 960 - pw / 2, cy - ph / 2, pw, ph, 28)
            ctx.set_source_rgba(0.035, 0.05, 0.09, 0.76 * al); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.10 * al); ctx.set_line_width(2); ctx.stroke()
            draw_text(ctx, text, 960, cy, size, TEXT, "B", alpha=al, stroke=3, stroke_col=hexc("#0a0f18"))
            if spk != "ナレーション":
                cid = SPK.get(spk.replace("（電話）", ""))
                col = COL[cid] if cid else hexc("#7d8798")
                name = spk.replace("（電話）", "") + ("（電話）" if "電話" in spk else "")
                nw, nh = text_size(name, 28, "K")
                x0 = 960 - pw / 2 + 18
                rrect(ctx, x0, cy - ph / 2 - nh - 14, nw + 36, nh + 16, (nh + 16) / 2)
                ctx.set_source_rgba(*shade(col, 0.85)[:3], 0.97 * al); ctx.fill_preserve()
                ctx.set_source_rgba(*INK[:3], al); ctx.set_line_width(3); ctx.stroke()
                draw_text(ctx, name, x0 + 18 + nw / 2, cy - ph / 2 - nh / 2 - 6, 28, TEXT, "K", alpha=al)
            return


# ============================================================================ helpers
def speaking(seg, t):
    """cid currently speaking in this cut (characters only)."""
    for i, l in enumerate(seg.lines):
        a, b = seg.L(i)
        if a - 0.05 <= t <= b + 0.05:
            return SPK.get(l["speaker"]), l["speaker"]
    return None, None


def talk_poses(seg, t, base=None, expr=None):
    ps = base or poses_default()
    for c in ORDER:
        ps[c]["bob"] = idle(t, c)
    cid, _ = speaking(seg, t)
    if cid:
        p = ps[cid]
        p["mouth"] = "o" if int(t * 7) % 2 == 0 else "flat_smile"
        if expr:
            p["expr"] = expr
    return ps


def sig(ps, cid, t, t0, d=1.6):
    signature(cid, ps[cid], lin(t, t0, t0 + d))


def chip(E, ctx, text, k, y=262, col=hexc("#2c3d5a"), size=38, x=960):
    if k > 0:
        E.chip(ctx, text, x, y, col, alpha=k, size=size, anchor="c")


def kin(t, a, b=None, d=0.35):
    """fade in at a (and out at b)."""
    k = ease_out(lin(t, a, a + d))
    if b is not None:
        k *= 1 - lin(t, b - 0.3, b)
    return k


def statement(ctx, text, k, y=200, size=54, col=GOLD):
    """the one-sentence screen text (画面（1文）) — big, top centre."""
    if k <= 0:
        return
    tw, th = text_size(text, size, "K")
    rrect(ctx, 960 - tw / 2 - 40, y - th / 2 - 22 + (1 - k) * 12, tw + 80, th + 44, 24)
    ctx.set_source_rgba(0.04, 0.06, 0.11, 0.86 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    draw_text(ctx, text, 960, y + (1 - k) * 12, size, col, "K", alpha=k)


def clock_chip(E, ctx, text, k, x=1700, y=262):
    if k <= 0:
        return
    tw, th = text_size(text, 40, "K")
    rrect(ctx, x - tw / 2 - 26, y - th / 2 - 12, tw + 52, th + 24, 18)
    ctx.set_source_rgba(0.04, 0.06, 0.11, 0.85 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*MUTED[:3], 0.8 * k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x, y, 40, TEXT, "K", alpha=k)


def hours(s):
    h, m = s.split(":")
    return int(h) + int(m) / 60


# ----------------------------------------------------------------------------- desk states
def desk(**over):
    d = {c: dict(cat="closed", st=0, red=0.0, board=0, full=0.0, hold=0.0, note=0, q=0.0, phone=0.0, ring=0.0, wrap=0.0, sticky=None,
                 checks=0, cat_a=1.0) for c in ORDER}
    for k, v in over.items():
        cid, key = k.split("__")
        d[cid][key] = v
    return d


def D_EVENING(**o):
    base = dict(ryo__cat="open", ryo__st=3, ryo__note=2, akira__cat="open", akira__st=2, akira__red=1.0, akira__board=4, akira__full=1.0,
                miho__cat="closed", takuya__cat="open", takuya__st=12, takuya__phone=1.0)
    base.update(o)
    return desk(**base)


def D_MORNING_OPEN(**o):
    base = dict(ryo__cat="open", akira__cat="open", akira__red=1.0, miho__cat="open", takuya__cat="open")
    base.update(o)
    return desk(**base)


def draw_desk(cx, D, t, hide=()):
    for cid in ORDER:
        if cid in hide:
            continue
        x, s = SEAT_X[cid], D[cid]
        catalog(cx, x + CAT_DX, DESK_Y + 14, s["cat"], stickies=s["st"], red=s["red"], seed=ORDER.index(cid), alpha=s["cat_a"])
        if s["board"] or s["full"]:
            choice_board(cx, x + 118, DESK_Y + 14, n=s["board"], full=s["full"], hold=s["hold"])
        if s["note"]:
            compare_note(cx, x + 128 - (40 if s["note"] > 1 else 0), DESK_Y + 16, pages=s["note"], q=s["q"])
        if s["phone"] or s["ring"]:
            desk_phone(cx, x + 128, DESK_Y + 12, ring=s["ring"], t=t, glow=s["ring"])
        if s["wrap"]:
            onigiri_wrap(cx, x + 64, DESK_Y + 16, alpha=s["wrap"])
        if s["sticky"]:
            desk_sticky(cx, x - 140, DESK_Y + 16, s["sticky"], checks=s["checks"])


def wide(E, ctx, seg, t, D, tod="morning", clock=9.0, poses=None, glow=None, seats=None, extra=None, top=None, cam=CAM_FULL):
    ps = poses or talk_poses(seg, t)
    sp, raw = speaking(seg, t)
    gl = dict(glow or {})
    if sp:
        gl[sp] = max(gl.get(sp, 0), 0.6)

    def behind(cx):
        for c, k in gl.items():
            if k > 0:
                radial_glow(cx, SEAT_X[c], DESK_Y - 250, 280, COL[c], 0.4 * k)

    def on_desk(cx):
        draw_desk(cx, D, t)
        if extra:
            extra(cx)

    night = 0.85 if tod == "night" else 0.0
    E.world(ctx, cam, t, poses=ps, seats=ORDER if seats is None else seats, behind=behind, on_desk=on_desk, top=top, clock=clock,
            night=night, lights=[(x, DESK_Y - 40, 420, 1.0) for x in LAMP_X] if night else (), plates=0.0)
    if tod == "evening":
        ctx.set_source_rgba(*ORANGE_TINT); ctx.rectangle(0, 0, W, H); ctx.fill()


def focus_cam(cid, z=1.7, sx=480, sy=540, dx=0):
    return (z, SEAT_X[cid] + dx, 560, sx, sy)


def two_cam(c1, c2, z=1.45):
    return (z, (SEAT_X[c1] + SEAT_X[c2]) / 2, 560, 960, 560)


def insert_panel(ctx, k, title="", accent=ACC_DATA, box=RIGHT_BOX):
    """right-hand insert card (screen space). returns (x, y, w, h) of the content area."""
    x, y, w, h = box
    if k <= 0:
        return x, y, w, h
    dx = (1 - ease_out(k)) * 80
    rrect(ctx, x + dx, y, w, h, 26); ctx.set_source_rgba(*PANEL[:3], 0.94 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(PANEL, 1.3)[:3], k); ctx.set_line_width(3); ctx.stroke()
    if title:
        rrect(ctx, x + dx + 22, y + 26, 10, 48, 5); ctx.set_source_rgba(*accent[:3], k); ctx.fill()
        draw_text(ctx, title, x + dx + 48, y + 50, 34, TEXT, "K", anchor="l", alpha=k)
    return x + dx, y, w, h


def full_bg(ctx, k=1.0, title="", accent=ACC_DATA, tag="研究"):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#16213a")); g.add_color_stop_rgba(1, *hexc("#22314a"))
    ctx.set_source(g); ctx.paint()
    x, y, w, h = FULL_BOX
    rrect(ctx, x, y, w, h, 26); ctx.set_source_rgba(*PANEL[:3], 0.9); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(PANEL, 1.3)); ctx.set_line_width(3); ctx.stroke()
    if tag:
        E_chip_static(ctx, tag, x + 30, y + 46, accent)
    if title:
        draw_text(ctx, title, x + 30 + (text_size(tag, 26, "K")[0] + 70 if tag else 0), y + 46, 34, TEXT, "K", anchor="l")


def E_chip_static(ctx, text, x, y, col):
    tw, th = text_size(text, 26, "K")
    rrect(ctx, x, y - th / 2 - 8, tw + 40, th + 16, (th + 16) / 2)
    ctx.set_source_rgba(*shade(col, 0.6)[:3], 1); ctx.fill_preserve(); ctx.set_source_rgba(*col[:3], 1); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x + 20 + tw / 2, y, 26, TEXT, "K")


def label(ctx, text, x, y, size=30, col=TEXT, k=1.0, anchor="c", weight="K"):
    if k > 0:
        draw_text(ctx, text, x, y + (1 - k) * 10, size, col, weight, anchor=anchor, alpha=k)


def bust(E, ctx, cid, x, y, s, t, pose=None):
    p = pose or default_pose()
    p["bob"] = idle(t, cid)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    E.C[cid].draw_body(ctx, 0, p, t, y=0); E.C[cid].draw_arms(ctx, 0, p, t, y=0)
    ctx.restore()


def scene_bg(ctx, top, bottom, floor_y=None, floor=None):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bottom)
    ctx.set_source(g); ctx.paint()
    if floor_y:
        ctx.rectangle(0, floor_y, W, H - floor_y); ctx.set_source_rgba(*floor); ctx.fill()


# ============================================================================ research graphics
def band(ctx, x, y, w, h, k, left="約65%", right="ほぼ0%", lk=1.0, rk=1.0):
    """one session: high on the left, falling to ~0 on the right (shape only, no axis values)."""
    ctx.save()
    ctx.rectangle(x, y - h - 10, w * clamp(k), h + 20); ctx.clip()
    ctx.move_to(x, y); ctx.line_to(x, y - h)
    for i in range(1, 41):
        u = i / 40
        ctx.line_to(x + w * u, y - h * (1 - u) ** 1.25)
    ctx.line_to(x + w, y); ctx.close_path()
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgba(0, *hexc("#7cc4ff")); g.add_color_stop_rgba(1, *hexc("#3d5a86"))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()
    if lk > 0 and left:
        draw_text(ctx, left, x + 6, y - h - 30, 40, GOLD, "K", anchor="l", alpha=lk)
    if rk > 0 and right:
        draw_text(ctx, right, x + w - 6, y - 34, 32, hexc("#ff9e7a"), "K", anchor="r", alpha=rk)


def tray_icon(ctx, x, y, s=1.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -40, -10, 80, 20, 6); fill_stroke(ctx, hexc("#cbd5e1"), INK, 3)
    circle(ctx, -14, -20, 12); fill_stroke(ctx, hexc("#ffffff"), INK, 3)
    rrect(ctx, 6, -30, 24, 20, 4); fill_stroke(ctx, hexc("#f7c873"), INK, 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def court(ctx, x, y, s=1.0, alpha=1.0):
    """simplified courtroom: bench, gavel, stack of files (no realistic people)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -200, -120, 400, 120, 10); fill_stroke(ctx, WOOD, INK, 4)
    rrect(ctx, -220, -140, 440, 26, 8); fill_stroke(ctx, WOOD_TOP, INK, 4)
    circle(ctx, 0, -60, 30); fill_stroke(ctx, hexc("#d9b25a"), INK, 4)
    for i in range(6):
        rrect(ctx, 120 - i * 2, -170 - i * 14, 90, 14, 3); fill_stroke(ctx, PAPER, INK, 2.5)
    ctx.save(); ctx.translate(-130, -165); ctx.rotate(-0.5)
    rrect(ctx, -8, -4, 70, 12, 4); fill_stroke(ctx, WOOD_DARK, INK, 3); rrect(ctx, -26, -18, 30, 40, 6); fill_stroke(ctx, WOOD_DARK, INK, 3)
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def clinic(ctx, x, y, s=1.0, alpha=1.0, n=5):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -260, -40, 520, 18, 6); fill_stroke(ctx, hexc("#7d8aa3"), INK, 3)
    for i in range(n):
        px = -220 + i * 110
        circle(ctx, px, -110, 26); fill_stroke(ctx, hexc("#9aa7bd"), INK, 3)
        rrect(ctx, px - 32, -84, 64, 50, 18); fill_stroke(ctx, hexc("#9aa7bd"), INK, 3)
        draw_text(ctx, "ゴホ", px + 36, -146, 18, hexc("#ffffff", 0.7), "B")
    rrect(ctx, 190, -260, 120, 70, 10); fill_stroke(ctx, hexc("#e8f1fb"), INK, 3)
    line(ctx, [(250, -250), (250, -200)], RED, 8); line(ctx, [(225, -225), (275, -225)], RED, 8)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def jar(ctx, x, y, col, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -16, -40, 32, 40, 6); fill_stroke(ctx, col, INK, 2.5)
    rrect(ctx, -18, -48, 36, 10, 3); fill_stroke(ctx, hexc("#e9dccb"), INK, 2.5)
    ctx.rectangle(-12, -28, 24, 12); ctx.set_source_rgba(*hexc("#fff6e6")); ctx.fill()
    ctx.restore()


JAMC = [hexc("#c0392b"), hexc("#8e44ad"), hexc("#e67e22"), hexc("#d35400"), hexc("#c2185b"), hexc("#6d4c41")]


def shelf(ctx, x, y, n, cols, k=1.0, s=1.0):
    rows = (n + cols - 1) // cols
    w = cols * 46 * s + 30
    for r in range(rows):
        yy = y - r * 70 * s
        rrect(ctx, x - w / 2, yy, w, 12, 4); fill_stroke(ctx, WOOD_TOP, INK, 3)
        for c in range(cols):
            i = r * cols + c
            if i < n * clamp(k):
                jar(ctx, x - w / 2 + 38 * s + c * 46 * s, yy, JAMC[i % len(JAMC)], s)


def office(ctx, x, y, s=1.0, alpha=1.0, pen_stop=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -240, -20, 480, 24, 6); fill_stroke(ctx, hexc("#7d8aa3"), INK, 3)
    for i, px in enumerate((-130, 120)):
        circle(ctx, px, -170, 30); fill_stroke(ctx, hexc("#9aa7bd"), INK, 3)
        rrect(ctx, px - 46, -140, 92, 120, 24); fill_stroke(ctx, hexc("#9aa7bd"), INK, 3)
        ctx.save(); ctx.translate(px + 40, -50); ctx.rotate(-0.4)
        rrect(ctx, -70, -40, 120, 80, 4); fill_stroke(ctx, PAPER, INK, 3); ctx.restore()
        line(ctx, [(px + 10, -60), (px + 30, -96)], NAVY_TXT, 5)
        draw_text(ctx, "…", px + 70, -210, 34, hexc("#ffffff", 0.8), "K")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def lab_table(ctx, x, y, s=1.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -300, -20, 600, 26, 6); fill_stroke(ctx, hexc("#dfe6ef"), INK, 3)
    for i, kind in enumerate(("mug", "beans", "album", "blanket", "tumbler", "drip")):
        item_icon(ctx, kind, -250 + i * 100, -50, 0.9)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def dial(ctx, x, y, r, level, label_text, col, k=1.0, lit=0.0):
    if k <= 0:
        return
    ctx.save(); ctx.push_group()
    if lit > 0:
        radial_glow(ctx, x, y, r * 2.0, col, 0.5 * lit)
    circle(ctx, x, y, r); fill_stroke(ctx, hexc("#1d2a40"), INK, 4)
    ctx.arc(x, y, r - 10, math.pi * 0.75, math.pi * 0.75 + math.pi * 1.5 * clamp(level))
    ctx.set_source_rgba(*col); ctx.set_line_width(10); ctx.stroke()
    ang = math.pi * 0.75 + math.pi * 1.5 * clamp(level)
    line(ctx, [(x, y), (x + math.cos(ang) * (r - 22), y + math.sin(ang) * (r - 22))], TEXT, 6)
    circle(ctx, x, y, 8); ctx.set_source_rgba(*TEXT); ctx.fill()
    tw, th = text_size(label_text, 26, "K")
    rrect(ctx, x - tw / 2 - 16, y + r + 12, tw + 32, th + 14, 12); fill_stroke(ctx, shade(col, 0.7), INK, 3)
    draw_text(ctx, label_text, x, y + r + 19 + th / 2, 26, TEXT, "K")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


# ============================================================================ cuts
CUT_FN = {}
SFX = {}


def cut(cid_, *sfx):
    def deco(fn):
        CUT_FN[cid_] = fn
        return fn
    return deco


def ring_k(seg, t, idxs):
    return max([pulse(t, seg.L(i, "a") - 0.4, seg.L(i, "b") + 0.2) for i in idxs] + [0.0])


# ----------------------------------------------------------------------------- 導入
@cut("s0_c01")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__ring=ring_k(seg, t, (0, 2)))
    ps = talk_poses(seg, t)
    a = ps["akira"]
    a["expr"] = "tired"
    # hand to the headband knot, stops without retying
    k = ease(lin(t, seg.L(1, "b") + 0.1, seg.L(1, "b") + 0.6)) * (1 - ease(lin(t, seg.dur - 0.6, seg.dur)))
    a["hr"] = lerp2(REST["r"], (90, HEAD_Y - 18), k)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:40"), poses=ps, glow={"akira": 0.5})
    clock_chip(E, ctx, "16:40", kin(t, 0.2))
    chip(E, ctx, "締切 17:00", kin(t, 0.6), x=1700, y=330, col=hexc("#8a3a2c"), size=30)


@cut("s0_c02")
def _(E, ctx, seg, t):
    full_bg(ctx, title="裁判官の仮釈放判断")
    court(ctx, 470, 760, 1.15)
    x, y, w, h = 980, 700, 760, 360
    kb = ease(lin(t, seg.L(2, "a"), seg.L(3, "b")))
    band(ctx, x, y, w, h, max(kb, 0.02), lk=kin(t, seg.L(2, "a") + 1.0), rk=kin(t, seg.L(3, "a") + 0.8))
    line(ctx, [(x, y), (x + w, y)], MUTED, 3)
    kl = kin(t, seg.L(3, "b") + 0.2)
    label(ctx, "対象＝経験豊富な裁判官の連続した仮釈放判断", x + w / 2, y + 50, 24, MUTED, kl)
    label(ctx, "比較＝区切りの開始時と終盤", x + w / 2, y + 88, 24, MUTED, kl)
    label(ctx, "認める判断", x, 260, 26, MUTED, kin(t, seg.L(2, "a") + 1.0), anchor="l", weight="B")


@cut("s0_c03")
def _(E, ctx, seg, t):
    full_bg(ctx, title="1日は、2回の食事休憩で3つに区切られていた")
    x0, y, w, h = 150, 720, 1620, 380
    gap = 120
    sw = (w - 2 * gap) / 3
    for i in range(3):
        a = seg.L(0, "a") + i * 1.1 if i else -1
        k = 1.0 if i == 0 else ease(lin(t, a, a + 1.0))
        band(ctx, x0 + i * (sw + gap), y, sw, h, k, lk=(1.0 if i == 0 else kin(t, seg.L(1, "a") + 0.6 * i)), rk=k)
        if i:
            tray_icon(ctx, x0 + i * (sw + gap) - gap / 2, y - 40, 1.1, alpha=kin(t, a - 0.3))
            label(ctx, "食事休憩", x0 + i * (sw + gap) - gap / 2, y + 40, 24, MUTED, kin(t, a - 0.3), weight="B")
    line(ctx, [(x0, y), (x0 + w, y)], MUTED, 3)
    for i, txt in enumerate(["同じ裁判官", "同じ部屋"]):
        chip(E, ctx, txt, kin(t, seg.L(2, "a") + i * 0.9, seg.L(3, "a")), x=760 + i * 400, y=270, size=34)
    statement(ctx, "判断は「何件目か」ですり減る", kin(t, seg.L(3, "a") + 0.4), y=270)


@cut("s0_c04")
def _(E, ctx, seg, t):
    D = D_EVENING()
    cam = cam_path(t, [(0.0, 1.2, focus_cam("akira", z=1.8, sx=520))])
    ps = talk_poses(seg, t); ps["akira"]["expr"] = "tired"; ps["akira"]["look"] = (0, 6)

    def ex(cx):
        pass
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:40"), poses=ps, cam=cam, seats=["ryo", "akira", "miho"])
    x, y, w, h = insert_panel(ctx, kin(t, 1.0), "アキラの机", COL["akira"])
    k = kin(t, 1.0)
    if k > 0:
        # morning red circle page, lunch bread bag, coloured stickies
        catalog(ctx, x + 250, y + 330, "open", stickies=0, red=1.0, scale=2.3, alpha=k)
        tb = seg.L(2, "a")
        kb = back_out(lin(t, tb, tb + 0.45)) if t > tb else 0
        if kb > 0:
            bread_bag(ctx, x + 610, y + 250 - 30 * (1 - min(1, kb)), s=1.7 * min(1.05, kb), alpha=k * min(1, kb))
        for i, (tx, col) in enumerate([("ランチ", STICKY[0]), ("返信", STICKY[2]), ("付箋の色", STICKY[1])]):
            t0 = tb + 0.35 + i * 0.8
            kk = back_out(lin(t, t0, t0 + 0.35)) if t > t0 else 0
            if kk <= 0:
                continue
            if i == 0:   # the lunch sticky lands on the bread bag
                big_sticky(ctx, x + 640, y + 310, tx, col, alpha=k * min(1, kk), rot=0.08, w=150, h=56, size=26)
            else:
                big_sticky(ctx, x + 170 + (i - 1) * 250, y + 560, tx, col, alpha=k * min(1, kk), rot=(0.04, -0.03)[i - 1], w=210)
    statement(ctx, "削るべきは「数」か、「回数」か", kin(t, seg.L(4, "a") + 0.2), y=820 - 40, size=50)


# ----------------------------------------------------------------------------- 第1章 アキラ
@cut("s1_c01")
def _(E, ctx, seg, t):
    t_open = seg.L(2, "a") + 0.8
    ko = t > t_open
    D = desk(**{f"{c}__cat": ("open" if ko else "closed") for c in ORDER}, akira__red=lin(t, seg.L(4, "a") + 0.8, seg.L(4, "a") + 1.4),
             akira__sticky="先輩のメモ" if not ko else None)
    ps = talk_poses(seg, t)
    sig(ps, "akira", t, seg.L(3, "a"))
    for c in ORDER:
        if ko:
            ps[c]["look"] = (0, 6)
    wide(E, ctx, seg, t, D, tod="morning", clock=9.0, poses=ps)
    clock_chip(E, ctx, "9:00", kin(t, 0.3))
    k = kin(t, seg.L(4, "a") + 0.6, seg.L(7, "a"))
    if k > 0:
        x, y = 1380, 360
        screen_card(ctx, x, y, 420, 300, k)
        mug_icon(ctx, x + 130, y + 150, 2.2)
        ctx.arc(x + 130, y + 150, 95, 0, 2 * math.pi); ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(7); ctx.stroke()
        draw_text(ctx, "山用の\n保温マグ", x + 320, y + 150, 30, NAVY_TXT, "K", alpha=k)


@cut("s1_c02")
def _(E, ctx, seg, t):
    times = ["10:00", "11:00", "12:00", "14:00"]
    idx = max([i for i in range(4) if t >= seg.L(i, "a") - 0.2] + [0])
    n = sum(1 for i in range(4) if t > seg.L(i, "a") + 0.6)
    full = ease(lin(t, seg.L(5, "a"), seg.L(5, "b")))
    D = D_MORNING_OPEN(akira__board=n, akira__full=full)
    ps = talk_poses(seg, t); ps["akira"]["expr"] = "determined"
    ps["akira"]["hr"] = (60 + 10 * math.sin(t * 9), -30) if n > 0 else None
    wide(E, ctx, seg, t, D, tod="morning", clock=hours(times[idx]), poses=ps, cam=focus_cam("akira", z=1.75, sx=470),
         seats=["ryo", "akira", "miho"])
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "今日の選択", COL["akira"])
    labels = ["席", "返信", "ランチ", "付箋の色"]
    for i, tx in enumerate(labels):
        kk = back_out(lin(t, seg.L(i, "a") + 0.5, seg.L(i, "a") + 0.9)) if t > seg.L(i, "a") + 0.5 else 0
        if kk > 0:
            big_sticky(ctx, x + 150 + (i % 2) * 300, y + 190 + (i // 2) * 120, tx, STICKY[i], alpha=min(1, kk), w=240, h=86, size=34,
                       rot=(-0.05, 0.04, 0.03, -0.04)[i])
    if full > 0:
        rng = np.random.default_rng(5)
        for j in range(int(30 * full)):
            big_sticky(ctx, x + 120 + rng.uniform(0, 700), y + 440 + rng.uniform(0, 260), "", STICKY[j % 5], alpha=1, w=110, h=56,
                       rot=rng.uniform(-0.3, 0.3))
    clock_chip(E, ctx, times[idx], kin(t, 0.2), x=W - 220, y=150)


@cut("s1_c03")
def _(E, ctx, seg, t):
    full_bg(ctx, title="診療所の医師の処方")
    clinic(ctx, 470, 700, 1.0)
    x = 980
    rows = [("23の診療所・17か月", 3), ("成人の急性呼吸器感染症の受診 21,000件以上", 4), ("4時間枠の開始時と終わりの比較", 5),
            ("抗生物質を処方された患者 約5%増", 6)]
    for i, (tx, li) in enumerate(rows):
        k = kin(t, seg.L(li, "a") + 0.6)
        rrect(ctx, x, 200 + i * 120, 800, 90, 16)
        ctx.set_source_rgba(*(hexc("#3b2a26") if i == 3 else hexc("#1d2a40"))[:3], 0.95 * k); ctx.fill()
        draw_text(ctx, tx, x + 30, 245 + i * 120, 30, GOLD if i == 3 else TEXT, "K", anchor="l", alpha=k)
        if 0 < i:
            arrow(ctx, x + 400, 200 + i * 120 - 28, x + 400, 200 + i * 120 - 4, MUTED, alpha=k, lw=4, head=12)
    # base-switch band: whole visits -> the end-of-slot part spreads to full width
    kb = ease(lin(t, seg.L(5, "a"), seg.L(5, "b")))
    by = 760
    if kin(t, seg.L(4, "a") + 0.6) > 0:
        rrect(ctx, x, by, 800 * (1 - 0.0 * kb), 40, 10); ctx.set_source_rgba(*hexc("#3d5a86")); ctx.fill()
        ex = x + 800 * (1 - 0.25 * (1 - kb))
        rrect(ctx, x + 600 * (1 - kb), by, 200 + 600 * kb, 40, 10); ctx.set_source_rgba(*hexc("#7cc4ff")); ctx.fill()
        label(ctx, "受診 21,000件以上", x + 10, by - 26, 22, MUTED, 1 - kb, anchor="l", weight="B")
        label(ctx, "枠の終わり", x + 400, by + 20, 24, NAVY_TXT, kb)
    statement(ctx, "終盤は「考えなくて済むほう」へ", kin(t, seg.L(9, "a") + 0.3), y=880 - 60, size=48)


@cut("s1_c04")
def _(E, ctx, seg, t):
    D = D_EVENING()
    ps = talk_poses(seg, t); ps["akira"]["expr"] = "puzzled"; ps["akira"]["look"] = (0, 6)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:40"), poses=ps, glow={"akira": 0.4})
    clock_chip(E, ctx, "16:40", kin(t, 0.2))
    k = kin(t, seg.L(1, "a"))
    if k > 0:
        x, y = 1380, 330
        screen_card(ctx, x, y, 420, 300, k)
        mug_icon(ctx, x + 130, y + 150, 2.2)
        ctx.arc(x + 130, y + 150, 95, 0, 2 * math.pi); ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(7); ctx.stroke()
        kx = kin(t, seg.L(3, "a") + 0.5)
        if kx > 0:
            ctx.save(); ctx.translate(x + 300, y + 150); ctx.rotate(-0.2)
            draw_text(ctx, "却下", 0, 0, 64 * (0.8 + 0.2 * kx), RED, "K", alpha=kx * k); ctx.restore()


@cut("s1_c05")
def _(E, ctx, seg, t):
    full_bg(ctx, title="形は違う。向きは同じ", tag="")
    items = [("裁判官", "「認めない」", hexc("#7d8aa3")), ("医師", "「出しておく」", hexc("#7d8aa3")), ("アキラ", "「いつもので」", COL["akira"])]
    times = [seg.L(0, "a") + 0.1, seg.L(0, "a") + 1.6, seg.L(0, "a") + 3.2]
    for i, ((who, what, col), t0) in enumerate(zip(items, times)):
        k = kin(t, t0)
        x = 340 + i * 620
        rrect(ctx, x - 250, 330, 500, 230, 24); ctx.set_source_rgba(*shade(col, 0.45)[:3], 0.95 * k); ctx.fill_preserve()
        ctx.set_source_rgba(*col[:3], k); ctx.set_line_width(4); ctx.stroke()
        label(ctx, who, x, 390, 36, TEXT, k)
        label(ctx, what, x, 480, 44, GOLD, k)
    ka = ease(lin(t, seg.L(1, "a") + 0.8, seg.L(1, "a") + 1.6))
    if ka > 0:
        arrow(ctx, 160, 680, 160 + 1600 * ka, 680, GOLD, lw=10, head=34)
        label(ctx, "考えなくて済むほうへ", 960, 740, 36, GOLD, ka)


@cut("s1_c06")
def _(E, ctx, seg, t):
    t_tie = seg.L(1, "a") - 0.2
    t_eat = seg.L(2, "a") + 0.5
    t_hold = seg.L(4, "a")
    D = D_EVENING(akira__hold=lin(t, t_hold + 0.3, t_hold + 0.8))
    ps = talk_poses(seg, t)
    a = ps["akira"]
    a["expr"] = "tired" if t < t_tie else "calm"
    sig(ps, "akira", t, t_tie, d=2.4)
    ps["miho"]["look"] = (-6, 0)

    def extra(cx):
        k = pulse(t, t_eat, seg.L(3, "b") + 0.3)
        if k > 0:
            onigiri(cx, SEAT_X["akira"] + 40, DESK_Y + 4, bite=lin(t, t_eat + 1.0, seg.L(3, "b")), alpha=k)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:40") + lin(t, t_eat, seg.L(3, "b")) * 5 / 60, poses=ps,
         cam=two_cam("akira", "miho"), seats=["akira", "miho"], extra=extra)
    clock_chip(E, ctx, "16:40" if t < seg.L(3, "b") else "16:45", kin(t, 0.2), x=W - 200, y=150)
    k = kin(t, seg.L(4, "a") - 0.2)
    if k > 0:
        x, y = 1480, 240
        screen_card(ctx, x, y, 380, 250, k)
        mug_icon(ctx, x + 100, y + 125, 1.8)
        ctx.arc(x + 100, y + 125, 78, 0, 2 * math.pi); ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(6); ctx.stroke()
        ctx.save(); ctx.translate(x + 270, y + 90); ctx.rotate(-0.2)
        draw_text(ctx, "却下", 0, 0, 46, RED, "K", alpha=k); ctx.restore()
        ks = ease(lin(t, t_hold + 0.1, t_hold + 0.5))
        line(ctx, [(x + 215, y + 80), (x + 215 + 115 * ks, y + 104)], INK[:3] + (k,), 6)
        label(ctx, "保留", x + 280, y + 180, 46, BLUE_PEN, kin(t, t_hold + 0.5))


@cut("s1_c07")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0)
    glow = {"ryo": pulse(t, seg.dur - 2.2, seg.dur + 1)}
    ps = talk_poses(seg, t)
    if t > seg.dur - 2.4:
        ps["ryo"]["look"] = (0, 6); sig(ps, "ryo", t, seg.dur - 2.2)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:45"), poses=ps, glow=glow)
    statement(ctx, "気合より先に、区切り", kin(t, seg.L(2, "a") + 0.3, seg.dur - 2.2))


# ----------------------------------------------------------------------------- 第2章 リョウ
@cut("s2_c01")
def _(E, ctx, seg, t):
    D = D_MORNING_OPEN(ryo__note=1 if t > seg.L(1, "b") else 0)
    ps = talk_poses(seg, t)
    sig(ps, "ryo", t, seg.L(1, "b") - 0.4)
    if t > seg.L(1, "b"):
        ps["ryo"]["hr"] = (90 + 20 * math.sin(t * 3), -24); ps["ryo"]["look"] = (4, 6)
    wide(E, ctx, seg, t, D, tod="morning", clock=9.0, poses=ps, glow={"ryo": 0.5, "akira": 0.25 * pulse(t, 0.2, seg.L(0, "b"))})
    clock_chip(E, ctx, "9:00", kin(t, 0.2))


def table_insert(ctx, seg, t, x, y, w, h, cols=4, rows=0, circ=None, extra_col=0.0, q=0.0, hl=()):
    names = ["値段", "大きさ", "持ち運び", "口コミ", "喜びそう度"]
    nc = cols + (1 if extra_col > 0 else 0)
    cw = (w - 150) / 5
    x0, y0 = x + 120, y + 100
    draw_text(ctx, "候補", x + 70, y0 + 10, 26, TEXT, "K")
    for j in range(nc):
        k = extra_col if j == 4 else 1.0
        draw_text(ctx, names[j], x0 + cw * (j + 0.5), y0 + 10, 24, GOLD if j == 4 else TEXT, "K", alpha=k)
    line(ctx, [(x + 30, y0 + 36), (x + w - 30, y0 + 36)], MUTED, 2)
    nshow = int(rows)
    rh = min(34, (h - 170) / 15)
    for r in range(min(nshow, 15)):
        yy = y0 + 54 + r * rh
        num = r + 1 if nshow <= 15 else r * 2 + 1
        hlit = num in hl
        if hlit:
            rrect(ctx, x + 30, yy - rh / 2, w - 60, rh, 6); ctx.set_source_rgba(1, 0.85, 0.2, 0.25); ctx.fill()
        draw_text(ctx, f"{num}番", x + 70, yy, 20, MUTED, "B")
        for j in range(nc):
            mk = "○" if (num * 7 + j * 3) % 5 < 2 else "△"
            draw_text(ctx, mk, x0 + cw * (j + 0.5), yy, 20, hexc("#9fd0ff") if mk == "○" else MUTED, "B",
                      alpha=(extra_col if j == 4 else 1.0))
    if nshow > 15:
        draw_text(ctx, "…（30行）", x + w / 2, y + h - 40, 22, MUTED, "B")
    if circ is not None:
        num, k = circ
        r = (num - 1) // 2 if nshow > 15 else num - 1
        yy = y0 + 54 + r * rh
        ctx.save(); ctx.translate(x + 70, yy); ctx.scale(1.6, 1)
        ctx.arc(0, 0, 26, 0, 2 * math.pi * clamp(k)); ctx.restore()
        ctx.set_source_rgba(*RED); ctx.set_line_width(4); ctx.stroke()
        if q > 0:
            draw_text(ctx, "？", x + 140, yy, 36, RED, "K", alpha=q)


@cut("s2_c02")
def _(E, ctx, seg, t):
    show_miho = seg.L(3, "a") - 0.2 < t < seg.L(6, "a") + 0.2
    D = D_MORNING_OPEN(ryo__note=1, miho__cat="folded")
    ps = talk_poses(seg, t)
    ps["ryo"]["hr"] = (90 + 20 * math.sin(t * 3), -24); ps["ryo"]["look"] = (4, 6)
    if show_miho:
        ps["ryo"]["look"] = (6, 2); ps["ryo"]["hr"] = None
        sig(ps, "miho", t, seg.L(5, "b"))
    cam = cam_path(t, [(seg.L(3, "a") - 0.4, seg.L(3, "a") + 0.6, two_cam("ryo", "akira", 1.3)),
                       (seg.L(6, "a"), seg.L(6, "a") + 0.8, focus_cam("ryo", z=1.75, sx=470))], start=focus_cam("ryo", z=1.75, sx=470))
    wide(E, ctx, seg, t, D, poses=ps, cam=cam, seats=ORDER)
    kp = kin(t, 0.2) * (1 - pulse(t, seg.L(3, "a") - 0.2, seg.L(6, "a") + 0.4))
    if kp > 0:
        x, y, w, h = insert_panel(ctx, kp, "リョウの比較表", COL["ryo"])
        cols = sum(1 for i, d in ((0, 0.4), (1, 0.4), (1, 1.4), (1, 2.4)) if t > seg.L(i, "a") + d)
        rows = lin(t, seg.L(2, "a"), seg.L(3, "a")) * 12 + (lin(t, seg.L(6, "a"), seg.dur) * 3)
        ctx.save(); ctx.push_group()
        table_insert(ctx, seg, t, x, y, w, h, cols=cols, rows=rows)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kp); ctx.restore()
    km = pulse(t, seg.L(3, "a") + 0.4, seg.L(6, "a") + 0.2)
    if km > 0:
        x, y = 1300, 300
        screen_card(ctx, x, y, 520, 330, km)
        catalog(ctx, x + 260, y + 290, "folded", scale=2.6, alpha=km)
        label(ctx, "ミホのカタログ：見えるのは6つだけ", x + 260, y - 30, 26, TEXT, km)


@cut("s2_c03")
def _(E, ctx, seg, t):
    full_bg(ctx, title="並べる数を変えると")
    shelf(ctx, 480, 640, 6, 3, k=kin(t, seg.L(2, "a") + 0.2), s=1.3)
    shelf(ctx, 1320, 640, 30, 6, k=ease(lin(t, seg.L(2, "a") + 1.4, seg.L(2, "a") + 2.6)), s=1.1)
    lk = kin(t, seg.L(2, "b") + 0.2)
    label(ctx, "6種類", 480, 720, 40, TEXT, lk)
    label(ctx, "24種類または30種類", 1320, 720, 40, TEXT, lk)
    ka = kin(t, seg.L(4, "a") + 0.3)
    if ka > 0:
        arrow(ctx, 480, 330, 480, 230, hexc("#7be0a0"), alpha=ka, lw=12, head=30)
        label(ctx, "買った人・手をつけた人", 480, 190, 28, hexc("#7be0a0"), ka)
    kb = kin(t, seg.L(5, "b"))
    label(ctx, "選んだ後の満足・レポートの出来も、6つが上", 480, 790, 26, MUTED, kb, weight="B")
    label(ctx, "売り場と実験室で、3つの実験", 1320, 790, 26, MUTED, kin(t, seg.L(5, "b") + 0.6), weight="B")
    statement(ctx, "並べるほど、手が止まる", kin(t, seg.L(6, "a") + 0.3), y=860 - 40, size=48)


@cut("s2_c04")
def _(E, ctx, seg, t):
    D = D_MORNING_OPEN(ryo__note=2)
    ps = talk_poses(seg, t); ps["ryo"]["expr"] = "puzzled"; ps["ryo"]["look"] = (4, 6)
    wide(E, ctx, seg, t, D, poses=ps, clock=13.0, cam=focus_cam("ryo", z=1.75, sx=470), seats=ORDER)
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "リョウの比較表（13:00）", COL["ryo"])
    sw = (t - seg.L(2, "a")) % 2.0
    num = 14 if (t < seg.L(1, "a") + 1.6 or sw < 1.0) else 7
    table_insert(ctx, seg, t, x, y, w, h, cols=4, rows=30, circ=(num if num == 14 else 7, 1.0),
                 extra_col=lin(t, seg.L(4, "a") + 0.8, seg.L(4, "a") + 1.4), hl=(7, 13, 19))


@cut("s2_c05")
def _(E, ctx, seg, t):
    full_bg(ctx, title="アメリカの401(k)退職年金プラン")
    office(ctx, 450, 760, 1.0)
    x, y = 960, 260
    rows = ["米国の401(k)退職年金プラン", "従業員 約80万人分"]
    for i, tx in enumerate(rows):
        label(ctx, tx, x + 400, y + i * 60, 32 if i else 28, TEXT if i else MUTED, kin(t, seg.L(4, "a") + 0.4 * i))
    ks = ease(lin(t, seg.L(5, "a"), seg.L(5, "a") + 1.0))
    by = 460
    if kin(t, seg.L(4, "a")) > 0:
        rrect(ctx, x, by - 30 * ks - 22, 800, 44, 12); ctx.set_source_rgba(*hexc("#3d5a86")); ctx.fill()
        if ks > 0:
            rrect(ctx, x, by + 90 * ks - 22, 800, 44, 12); ctx.set_source_rgba(*hexc("#5a3d3d")); ctx.fill()
            label(ctx, "ファンド数種類のプラン", x + 30, by - 30 * ks, 26, TEXT, ks, anchor="l")
            label(ctx, "10種類以上のプラン", x + 30, by + 90 * ks, 26, TEXT, ks, anchor="l")
            ka = kin(t, seg.L(5, "a") + 1.0)
            arrow(ctx, x + 860, by - 10, x + 860, by - 70, hexc("#7be0a0"), alpha=ka, lw=10, head=26)
            arrow(ctx, x + 860, by + 70, x + 860, by + 130, hexc("#ff9e7a"), alpha=ka, lw=10, head=26)
            label(ctx, "選択肢が増えるほど加入率が低下", x + 400, by + 220, 30, GOLD, ka)
    statement(ctx, "多すぎると、後回し", kin(t, seg.L(6, "a") + 0.3), y=860 - 40, size=48)


@cut("s2_c06")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0)
    ps = talk_poses(seg, t); ps["ryo"]["look"] = (4, 6)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:55"), poses=ps, glow={"ryo": 0.5})
    clock_chip(E, ctx, "16:55", kin(t, 0.2))
    k = kin(t, seg.L(2, "b"))
    if k > 0:
        phone_screen(ctx, 1450, 300, 360, 520, k, title="先輩", lines=[("14番のブランケットにします", "me", lin(t, seg.L(2, "b"), seg.L(2, "b") + 0.4))])


@cut("s2_c07")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0, ryo__ring=ring_k(seg, t, (0,)), ryo__q=lin(t, seg.L(4, "a"), seg.L(4, "a") + 0.6))
    ps = talk_poses(seg, t); ps["ryo"]["expr"] = "puzzled" if t > seg.L(1, "a") else "happy"; ps["ryo"]["look"] = (4, 6)
    sig(ps, "ryo", t, seg.L(0, "b"))
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:55"), poses=ps, cam=focus_cam("ryo", z=1.75, sx=470), seats=ORDER)
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "残りの29個", COL["ryo"])
    hl = (7, 19) if t > seg.L(1, "a") else ()
    table_insert(ctx, seg, t, x, y, w, h, cols=4, rows=30, circ=(14, 1.0), extra_col=1.0, hl=hl, q=lin(t, seg.L(4, "a"), seg.L(4, "a") + 0.6))
    kk = ease(lin(t, seg.L(3, "a"), seg.L(3, "b")))
    if kk > 0:
        rng = np.random.default_rng(3)
        for j in range(int(29 * kk)):
            draw_text(ctx, "👀" if False else "・", x + 60 + rng.uniform(0, w - 120), y + 140 + rng.uniform(0, h - 200), 40, RED, "K", alpha=0.6)


@cut("s2_c08")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0, ryo__q=1.0)
    glow = {"takuya": pulse(t, seg.dur - 2.2, seg.dur + 1)}
    ps = talk_poses(seg, t)
    if t > seg.dur - 2.4:
        sig(ps, "takuya", t, seg.dur - 2.2); ps["takuya"]["expr"] = "happy"
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:58"), poses=ps, glow=glow)
    statement(ctx, "全部見た人ほど、選んだあとで負ける", kin(t, seg.L(2, "a") + 0.3, seg.L(3, "a") + 0.2))


# ----------------------------------------------------------------------------- 第3章 タクヤ
@cut("s3_c01")
def _(E, ctx, seg, t):
    D = desk(akira__cat="open", akira__red=1.0, takuya__cat="open",
             takuya__sticky="今夜：問題集10p" if t > seg.L(3, "a") else None)
    ps = talk_poses(seg, t)
    sig(ps, "takuya", t, seg.L(1, "b"))
    ps["takuya"]["expr"] = "happy"
    wide(E, ctx, seg, t, D, tod="morning", clock=9.0, poses=ps, glow={"takuya": 0.5})
    clock_chip(E, ctx, "9:00", kin(t, 0.2))
    k = kin(t, seg.L(3, "a") + 0.4)
    if k > 0:
        big_sticky(ctx, 1500, 380, "今夜：問題集10ページ", hexc("#fff3a8"), alpha=k, w=420, h=110, size=36, rot=-0.04)


def takuya_focus(E, ctx, seg, t, D, clock=9.5, expr="happy", **kw):
    ps = talk_poses(seg, t); ps["takuya"]["expr"] = expr; ps["takuya"]["look"] = (-4, 6)
    wide(E, ctx, seg, t, D, poses=ps, clock=clock, cam=focus_cam("takuya", z=1.75, sx=470), seats=["miho", "takuya"], **kw)
    return ps


@cut("s3_c02")
def _(E, ctx, seg, t):
    n = int(lin(t, 0, seg.L(3, "a") + 0.5) * 7)
    D = desk(takuya__cat="open", takuya__st=n)
    takuya_focus(E, ctx, seg, t, D)
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "タクヤの候補", COL["takuya"])
    items = [("beans", "コーヒー豆", 0), ("album", "寄せ書きアルバム", 0), ("mug", "山用マグ", 2), ("tumbler", "タンブラー", 3),
             ("blanket", "ブランケット", 3), ("drip", "ドリップ", 3), ("beans", "紅茶", 3)]
    for i, (kind, nm, li) in enumerate(items):
        t0 = seg.L(li, "a") + (0.4 + 0.8 * i if li == 0 else 0.3 + 0.3 * (i - 3) if li == 3 else 0.5)
        if li == 0:
            t0 = seg.L(0, "a") + 0.4 + 1.6 * i
        k = kin(t, t0)
        if k > 0:
            cx, cy = x + 130 + (i % 4) * 220, y + 220 + (i // 4) * 260
            item_icon(ctx, kind, cx, cy, 1.6)
            big_sticky(ctx, cx + 40, cy - 80, "", STICKY[i % 5], alpha=k, w=40, h=60, rot=0.2)
            label(ctx, nm, cx, cy + 80, 24, TEXT, k)
    label(ctx, "候補：7つ", x + w / 2, y + h - 50, 36, GOLD, kin(t, seg.L(3, "a") + 0.5))


@cut("s3_c03")
def _(E, ctx, seg, t):
    times = ["10:00", "11:00", "12:00"]
    idx = max([i for i in range(3) if t >= seg.L(i, "a") - 0.2] + [0])
    D = desk(takuya__cat="open", takuya__st=7, takuya__phone=1.0)
    ps = takuya_focus(E, ctx, seg, t, D, clock=hours(times[idx]), expr="happy")
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "タクヤの午前", COL["takuya"])
    icons = [("ペンの色", "pen"), ("壁紙", "phone"), ("ランチ", "bowl")]
    for i, (nm, kind) in enumerate(icons):
        k = back_out(lin(t, seg.L(i, "a") + 0.3, seg.L(i, "a") + 0.7)) if t > seg.L(i, "a") + 0.3 else 0
        if k > 0:
            cx, cy = x + 170 + i * 300, y + 300
            ctx.save(); ctx.translate(cx, cy); ctx.scale(min(1, k), min(1, k))
            if kind == "pen":
                for j, c in enumerate((RED, BLUE_PEN, hexc("#2f9e58"))):
                    ctx.save(); ctx.rotate(-0.3 + j * 0.3); rrect(ctx, -8, -80, 16, 130, 6); fill_stroke(ctx, c, INK, 3); ctx.restore()
            elif kind == "phone":
                rrect(ctx, -50, -90, 100, 180, 16); fill_stroke(ctx, hexc("#20242d"), INK, 4)
                rrect(ctx, -40, -76, 80, 152, 8); ctx.set_source_rgba(*hexc("#7cc4ff")); ctx.fill()
            else:
                ctx.move_to(-80, -20); ctx.curve_to(-70, 70, 70, 70, 80, -20); ctx.close_path(); fill_stroke(ctx, hexc("#f2e6cf"), INK, 4)
                ellipse(ctx, 0, -20, 80, 22); fill_stroke(ctx, hexc("#fff6e6"), INK, 4)
            ctx.restore()
            label(ctx, nm, cx, cy + 140, 30, TEXT, min(1, k))
    for i in (5,):
        label(ctx, "選ぶの、楽しい！", x + w / 2, y + h - 70, 44, GOLD, kin(t, seg.L(i, "a")))
    chip(E, ctx, "店員さん ×3", kin(t, seg.L(4, "a") + 0.5, seg.L(5, "a")), x=x + w / 2, y=y + h - 70, size=32)


@cut("s3_c04")
def _(E, ctx, seg, t):
    times = ["13:00", "14:00", "14:00", "15:00", "15:00", "16:00", "16:00"]
    idx = max([i for i in range(7) if t >= seg.L(i, "a") - 0.2] + [0])
    st = [7, 3, 5, 5, 5, 11, 11][idx]
    D = desk(takuya__cat="open", takuya__st=st, takuya__phone=1.0, akira__cat="open", akira__board=4)
    ps = takuya_focus(E, ctx, seg, t, D, clock=hours(times[idx]), expr="tired" if idx >= 5 else "puzzled")
    if t > seg.L(6, "b"):
        sig(ps, "takuya", t, seg.L(6, "b"), d=2.6)
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "", COL["takuya"])
    if t < seg.L(3, "a") - 0.2:
        n = 7 if t < seg.L(0, "a") + 1.5 else (3 if t < seg.L(1, "a") + 0.8 else 5)
        label(ctx, f"候補：{['七', '三', '五'][[7, 3, 5].index(n)]}つ", x + w / 2, y + 90, 48, GOLD, 1)
        for i in range(n):
            big_sticky(ctx, x + 140 + (i % 4) * 220, y + 260 + (i // 4) * 200, "", STICKY[i % 5], w=150, h=120, rot=(i % 3 - 1) * 0.1)
        if t > seg.L(2, "a"):
            item_icon(ctx, "tumbler", x + 140 + 4 % 4 * 220 + 0, y + 460, 1.4)
    else:
        cols = [("白", "#f4f4f4"), ("黒", "#222831"), ("緑", "#3f8f55"), ("赤", "#c0392b"), ("青", "#3f7fc4"), ("灰", "#8a94a6")]
        phone_screen(ctx, x + w / 2 - 200, y + 20, 400, h - 60, 1.0, title="スニーカー")
        for i, (nm, c) in enumerate(cols):
            cx, cy = x + w / 2 - 90 + (i % 2) * 180, y + 200 + (i // 2) * 160
            ctx.save(); ctx.translate(cx, cy)
            ctx.move_to(-60, 20); ctx.line_to(-60, -10); ctx.curve_to(-30, -14, -10, -40, 10, -40); ctx.line_to(30, -10)
            ctx.curve_to(50, -6, 64, 4, 64, 20); ctx.close_path(); fill_stroke(ctx, hexc(c), INK, 3)
            ctx.restore()
            if nm == "緑" and t > seg.L(4, "a") + 1.0:
                label(ctx, "限定", cx, cy + 46, 22, GOLD, 1)
    if t > seg.L(5, "a"):
        rng = np.random.default_rng(int(t * 2))
    for i, tt in enumerate(times):
        pass
    clock_chip(E, ctx, times[idx], kin(t, 0.2), x=W - 200, y=150)


@cut("s3_c05")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0, ryo__q=1.0, takuya__ring=ring_k(seg, t, (1,)) + pulse(t, seg.L(0, "b"), seg.L(1, "a")))
    ps = talk_poses(seg, t); ps["takuya"]["expr"] = "happy"
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:50"), poses=ps, glow={"takuya": 0.5})
    clock_chip(E, ctx, "16:50", kin(t, 0.2))
    k = kin(t, seg.L(2, "a"))
    for i, (kind, nm) in enumerate([("mug", "マグ"), ("beans", "豆"), ("album", "アルバム")]):
        kk = kin(t, seg.L(2, "a") + 1.3 + i * 0.6)
        if kk > 0:
            cx = 1340 + i * 170
            screen_card(ctx, cx - 75, 330, 150, 190, kk)
            item_icon(ctx, kind, cx, 410, 1.3)
            label(ctx, nm, cx, 485, 26, NAVY_TXT, kk)


@cut("s3_c06")
def _(E, ctx, seg, t):
    t_drop = seg.L(4, "a") + 0.2
    D = D_EVENING(akira__hold=1.0, akira__wrap=1.0, ryo__q=1.0, takuya__ring=ring_k(seg, t, (0, 5, 6)))
    ps = talk_poses(seg, t)
    p = ps["takuya"]
    p["expr"] = "puzzled" if t < seg.L(5, "a") else ("puzzled" if t < seg.L(7, "a") else "happy")
    if seg.L(1, "a") < t < seg.L(2, "b"):
        p["hr"] = (52, HEAD_Y - 18); p["brim_dy"] = 4; p["look"] = (-6 + 12 * math.sin(t * 4), 4)
    wide(E, ctx, seg, t, D, tod="evening", clock=hours("16:52"), poses=ps, cam=focus_cam("takuya", z=1.75, sx=470), seats=["miho", "takuya"])
    x, y, w, h = insert_panel(ctx, kin(t, 0.2), "マグか、豆か、アルバムか", COL["takuya"])
    pick = None
    if seg.L(1, "a") < t < seg.L(1, "b") + 0.2:
        u = (t - seg.L(1, "a")) / max(0.1, seg.L(1, "b") - seg.L(1, "a"))
        pick = 0 if u < 0.33 else (1 if u < 0.66 else 2)
    for i, (kind, nm) in enumerate([("mug", "マグ"), ("beans", "豆"), ("album", "アルバム")]):
        cx, cy = x + 170 + i * 300, y + 330
        drop = ease(lin(t, t_drop, t_drop + 0.8)) if i == 0 else 0.0
        a = 1 - lin(t, t_drop + 0.6, t_drop + 1.0) if i == 0 else 1.0
        if a <= 0:
            continue
        ctx.save(); ctx.translate(cx, cy + 360 * drop); ctx.rotate(0.6 * drop)
        if pick == i:
            radial_glow(ctx, 0, 0, 150, GOLD, 0.5)
        screen_card(ctx, -110, -130, 220, 260, a)
        item_icon(ctx, kind, 0, -20, 2.0)
        draw_text(ctx, nm, 0, 90, 32, NAVY_TXT, "K", alpha=a)
        ctx.restore()
    kb = kin(t, t_drop - 0.3)
    if kb > 0:
        ctx.save(); ctx.translate(x + 170, y + h - 60)
        ctx.move_to(-70, -70); ctx.line_to(70, -70); ctx.line_to(55, 40); ctx.line_to(-55, 40); ctx.close_path()
        fill_stroke(ctx, hexc("#5b6b88")[:3] + (kb,), INK[:3] + (kb,), 4); ctx.restore()
    chip(E, ctx, "やっぱこっち ×3", kin(t, seg.L(2, "a"), seg.L(4, "a")), x=x + w / 2, y=y + h - 60, size=34, col=hexc("#8a3a2c"))
    chip(E, ctx, "締切 → 明日の朝", kin(t, seg.L(6, "a") + 1.0), x=x + w / 2 + 120, y=y + h - 60, size=34, col=hexc("#8a3a2c"))


@cut("s3_c07")
def _(E, ctx, seg, t):
    scene_bg(ctx, hexc("#0e1630"), hexc("#1c2742"), floor_y=820, floor=hexc("#2a2f3a"))
    # shop front
    rrect(ctx, 260, 220, 1400, 600, 12); fill_stroke(ctx, hexc("#3a3346"), INK, 5)
    rrect(ctx, 300, 340, 760, 480, 8); ctx.set_source_rgba(*hexc("#ffe6a8")); ctx.fill()
    for i in range(12):
        rrect(ctx, 340 + (i % 6) * 118, 620 + (i // 6) * 90, 96, 76, 10); fill_stroke(ctx, hexc("#c0392b") if i % 2 else hexc("#d35400"), INK, 3)
    rrect(ctx, 260, 220, 1400, 100, 12); fill_stroke(ctx, hexc("#c0392b"), INK, 5)
    draw_text(ctx, "福袋", 960, 270, 64, hexc("#fff6e6"), "K")
    rrect(ctx, 1130, 400, 170, 120, 10); fill_stroke(ctx, hexc("#fff3c4"), INK, 4)
    draw_text(ctx, "福袋", 1215, 445, 40, RED, "K"); draw_text(ctx, "中身はお楽しみ", 1215, 490, 18, NAVY_TXT, "B")
    # Takuya walking in with a paper bag later
    k_bag = ease(lin(t, seg.L(3, "a"), seg.L(3, "b")))
    p = default_pose(); p["expr"] = "happy" if t > seg.L(2, "a") else "tired"
    if t > seg.L(4, "a") - 0.4:
        signature("takuya", p, lin(t, seg.L(4, "a") - 0.4, seg.L(4, "a") + 1.4))
    bust(E, ctx, "takuya", 1500, 980, 1.25, t, p)
    if k_bag > 0:
        ctx.save(); ctx.translate(1340, 860)
        rrect(ctx, -60, -110, 120, 120, 8); fill_stroke(ctx, hexc("#c49a6c")[:3] + (k_bag,), INK[:3] + (k_bag,), 4)
        draw_text(ctx, "福", 0, -50, 44, RED, "K", alpha=k_bag); ctx.restore()
    clock_chip(E, ctx, "18:30", kin(t, 0.2), x=W - 200, y=150)
    ctx.set_source_rgba(0.02, 0.04, 0.12, 0.25); ctx.paint()


def night_room(ctx, accent):
    scene_bg(ctx, hexc("#141c30"), hexc("#1f2a40"), floor_y=820, floor=hexc("#2a2433"))
    rrect(ctx, 1260, 140, 420, 300, 10); fill_stroke(ctx, hexc("#0b1022"), INK, 5)
    for i in range(14):
        circle(ctx, 1290 + (i * 97) % 390, 170 + (i * 53) % 250, 2.2); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.fill()
    rrect(ctx, 200, 640, 1300, 40, 8); fill_stroke(ctx, WOOD_TOP, INK, 4)
    rrect(ctx, 230, 680, 30, 200, 6); fill_stroke(ctx, WOOD, INK, 3); rrect(ctx, 1440, 680, 30, 200, 6); fill_stroke(ctx, WOOD, INK, 3)
    radial_glow(ctx, 520, 520, 380, LAMP, 0.25)


@cut("s3_c08")
def _(E, ctx, seg, t):
    night_room(ctx, COL["takuya"])
    # workbook (closed) with the fukubukuro junk on top, sticky next to it
    rrect(ctx, 360, 560, 260, 80, 6); fill_stroke(ctx, hexc("#3f7fc4"), INK, 4)
    draw_text(ctx, "問題集", 490, 600, 30, TEXT, "K")
    for i, c in enumerate(("#c0392b", "#8e44ad", "#e0b13e")):
        rrect(ctx, 380 + i * 70, 500 - i * 18, 90, 60, 10); fill_stroke(ctx, hexc(c), INK, 3)
    desk_sticky(ctx, 720, 640, "今夜：問題集10p", w=150, size=16)
    p = default_pose(); p["expr"] = "tired" if t < seg.L(3, "a") else "surprise"; p["look"] = (6, 4)
    if t > seg.L(3, "b"):
        p["expr"] = "puzzled"
    bust(E, ctx, "takuya", 1000, 980, 1.25, t, p)
    scroll = (t * 260) % 160 if t < seg.L(3, "a") else 0
    lines_ = [("▶ おすすめ動画", "them", 1), ("▶ おすすめ動画", "them", 1), ("▶ おすすめ動画", "them", 1), ("▶ おすすめ動画", "them", 1)]
    notif = ("ミホ「今日のぶん、終わった！」", lin(t, seg.L(2, "b") + 0.3, seg.L(2, "b") + 0.7))
    phone_screen(ctx, 1420, 300 - scroll * 0, 380, 560, 1.0, title="動画", lines=lines_, notif=notif)
    clock_chip(E, ctx, "21:00", kin(t, 0.2), x=W - 200, y=150)


@cut("s3_c09")
def _(E, ctx, seg, t):
    D = desk(ryo__cat="open", ryo__note=2, ryo__q=1.0, akira__cat="open", akira__red=1.0, akira__board=4, akira__full=1.0, akira__hold=1.0,
             miho__cat="folded", takuya__cat="open", takuya__st=12, takuya__sticky="マグ")
    cam = cam_path(t, [(seg.L(2, "a"), seg.dur, (2.6, SEAT_X["miho"] + CAT_DX, DESK_Y - 30, 960, 560))])
    wide(E, ctx, seg, t, D, tod="night", clock=21.0 + 5 / 60, poses=poses_default(), seats=[], cam=cam)
    clock_chip(E, ctx, "9:05", kin(t, seg.L(2, "a") + 0.6), x=960, y=200)


# ----------------------------------------------------------------------------- 第4章 ミホ
@cut("s4_c01")
def _(E, ctx, seg, t):
    night_room(ctx, COL["miho"])
    rrect(ctx, 380, 540, 280, 100, 6); fill_stroke(ctx, hexc("#ffffff"), INK, 4)
    draw_text(ctx, "計算ドリル", 520, 570, 26, NAVY_TXT, "K")
    for i in range(4):
        ink_mark(ctx, 430 + i * 60, 612, True, alpha=kin(t, seg.L(2, "a") + 0.4 * i), s=0.9)
    desk_sticky(ctx, 760, 640, "今夜：走る・ドリル", w=190, size=16, checks=int(lin(t, seg.L(4, "a"), seg.L(4, "a") + 1) * 2))
    p = default_pose(); p["expr"] = "calm"
    if t > seg.L(3, "a"):
        signature("miho", p, lin(t, seg.L(3, "a"), seg.L(3, "a") + 1.6))
    bust(E, ctx, "miho", 1080, 980, 1.25, t, p)
    phone_screen(ctx, 1420, 300, 380, 560, kin(t, seg.L(3, "a") + 0.5), title="タクヤ",
                 lines=[("今日のぶん、終わった！", "me", lin(t, seg.L(3, "a") + 1.2, seg.L(3, "a") + 1.6))])
    clock_chip(E, ctx, "20:55", kin(t, 0.2), x=W - 200, y=150)
    statement(ctx, "違いは、朝のほんの数分", kin(t, seg.L(4, "b") - 1.2), y=200, size=46)


@cut("s4_c02")
def _(E, ctx, seg, t):
    fold = t > seg.L(2, "a") + 0.8
    D = D_MORNING_OPEN(miho__cat="folded" if fold else "open", miho__st=0)
    ps = talk_poses(seg, t); ps["miho"]["expr"] = "calm"; ps["miho"]["look"] = (0, 6)
    cam = cam_path(t, [(0.0, 1.0, focus_cam("miho", z=1.75, sx=470))])
    wide(E, ctx, seg, t, D, poses=ps, clock=9.0 + 5 / 60 + 7 / 60 * lin(t, seg.L(5, "a"), seg.L(6, "a")), cam=cam, seats=["akira", "miho", "takuya"])
    kp = kin(t, 1.0)
    x, y, w, h = insert_panel(ctx, kp, "基準はひとつ：先輩が毎日使えるもの", COL["miho"])
    if kp > 0:
        k6 = ease(lin(t, seg.L(2, "a") + 0.8, seg.L(3, "a")))
        for i in range(30):
            r, c = divmod(i, 6)
            keep = i in (0, 3, 8, 14, 21, 27)
            cx, cy = x + 120 + c * 135, y + 150 + r * 115
            a = 1 if keep else 1 - 0.85 * k6
            rrect(ctx, cx - 55, cy - 42, 110, 84, 10)
            ctx.set_source_rgba(*(hexc("#d9efd9") if keep and k6 > 0.5 else hexc("#f4efe3"))[:3], a); ctx.fill()
        if t > seg.L(5, "a"):
            radial_glow(ctx, x + 120 + 3 * 135, y + 150, 90, GOLD, 0.6)
            item_icon(ctx, "drip", x + 120 + 3 * 135, y + 150, 1.0)
    k = kin(t, seg.L(5, "b"))
    if k > 0:
        phone_screen(ctx, 1500, 300, 340, 480, k, title="先輩", lines=[("ドリップセットにします", "me", 1.0), ("9:12", "me", 0.0)])
    clock_chip(E, ctx, "9:05" if t < seg.L(6, "a") else "9:12", kin(t, 0.2), x=W - 200, y=150)


@cut("s4_c03")
def _(E, ctx, seg, t):
    full_bg(ctx, title="そのあとの一日", tag="")
    for j, (nm, cid) in enumerate([("タクヤが選んだ", "takuya"), ("ミホが選んだ", "miho")]):
        x = 140 + j * 860
        rrect(ctx, x, 180, 780, 600, 24); ctx.set_source_rgba(*shade(COL[cid], 0.35)[:3], 0.9); ctx.fill_preserve()
        ctx.set_source_rgba(*COL[cid]); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, nm, x + 390, 230, 40, TEXT, "K")
    big_sticky(ctx, 1000 + 160, 340, "ギフト", STICKY[2], w=200, h=80, size=34, rot=-0.04)
    left = [("席", 1), ("ペン", 2), ("ランチ", 3), ("壁紙", 5), ("スニーカー", 5), ("ギフト", 5), ("ギフト", 5), ("ギフト", 5)]
    cnt = {}
    for i, (tx, li) in enumerate(left):
        cnt[li] = cnt.get(li, -1) + 1
        t0 = seg.L(li, "a") + 0.5 + cnt[li] * 0.5
        k = back_out(lin(t, t0, t0 + 0.35)) if t > t0 else 0
        if k > 0:
            big_sticky(ctx, 140 + 160 + (i % 3) * 230, 340 + (i // 3) * 140, tx, STICKY[i % 5], alpha=min(1, k), w=200, h=80, size=32,
                       rot=((i * 37) % 7 - 3) * 0.03)


@cut("s4_c04")
def _(E, ctx, seg, t):
    D = D_EVENING(akira__hold=1.0, ryo__q=1.0, miho__cat="closed")
    ps = talk_poses(seg, t)
    ps["takuya"]["look"] = (-6, 0)
    if t > seg.L(2, "a"):
        sig(ps, "takuya", t, seg.L(2, "a")); ps["takuya"]["expr"] = "puzzled"
        sig(ps, "miho", t, seg.L(2, "b"))
    ps["miho"]["expr"] = "calm"; ps["miho"]["look"] = (0, 6)
    wide(E, ctx, seg, t, D, tod="noon", clock=15.0, poses=ps, cam=two_cam("miho", "takuya"), seats=["akira", "miho", "takuya"])
    chip(E, ctx, "10回目", kin(t, 0.3), x=1700, y=200, col=hexc("#8a3a2c"), size=34)
    statement(ctx, "夜に使う力を、手元に残す", kin(t, seg.L(4, "a") + 0.4), y=270, size=44)


@cut("s4_c05")
def _(E, ctx, seg, t):
    full_bg(ctx, title="選ぶ人と、眺めるだけの人")
    lab_table(ctx, 480, 420, 0.95)
    for j, (nm, col) in enumerate([("自分で選んだ人", COL["akira"]), ("眺めて考えるだけの人", hexc("#7d8aa3"))]):
        k = kin(t, seg.L(1 + j, "a"))
        rrect(ctx, 200 + j * 300, 470, 260, 60, 16); ctx.set_source_rgba(*shade(col, 0.6)[:3], k); ctx.fill()
        label(ctx, nm, 330 + j * 300, 500, 22, TEXT, k)
    rows = [("持久力", "↓", 4), ("粘り", "↓", 5), ("計算の量と質", "↓", 6), ("先延ばし", "↑", 8)]
    label(ctx, "自分で選んだ人のその後", 1340, 230, 32, TEXT, kin(t, seg.L(7, "a")))
    for i, (nm, ar, li) in enumerate(rows):
        k = kin(t, seg.L(li, "a") + (0.3 if i < 3 else seg.L(8, "b") - seg.L(8, "a") - 1.5))
        if i < 3:
            k = kin(t, seg.L(7, "a") + 0.8 + i * 0.7)
        yy = 310 + i * 110
        rrect(ctx, 1040, yy - 40, 600, 80, 16); ctx.set_source_rgba(*hexc("#1d2a40")[:3], 0.95 * k); ctx.fill()
        label(ctx, nm, 1080, yy, 34, TEXT, k, anchor="l")
        label(ctx, ar, 1580, yy, 54, hexc("#ff9e7a") if ar == "↓" else GOLD, k)
    label(ctx, "実験室で4つの実験＋買い物客で1つの調査", 960, 790, 26, MUTED, kin(t, seg.L(9, "b")), weight="B")
    statement(ctx, "すり減るのは「自分で選ぶ」一回ごと", kin(t, seg.L(12, "a") + 0.3), y=860 - 40, size=46)


@cut("s4_c06")
def _(E, ctx, seg, t):
    full_bg(ctx, title="", tag="")
    L = seg.L
    tk = COL["takuya"]

    def frame(i, t0, title):
        k = back_out(lin(t, t0, t0 + 0.45)) if t > t0 else 0.0
        if k <= 0:
            return 0.0, 0
        cx = 340 + i * 620
        ctx.save(); ctx.translate(cx, 360); ctx.scale(min(1.04, 0.6 + 0.4 * k), min(1.04, 0.6 + 0.4 * k))
        a = min(1, k)
        rrect(ctx, -270, -200, 540, 400, 24); ctx.set_source_rgba(*shade(tk, 0.32)[:3], 0.96 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*tk[:3], a); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, title, 0, -160, 36, TEXT, "K", alpha=a)
        ctx.restore()
        return a, cx

    # 1) 選ぶの、楽しい！ — clock runs 9→16, stickies pile up, the "選ぶ力" gauge drains
    a, cx = frame(0, L(0, "a"), "選ぶの、楽しい！")
    if a > 0:
        u = ease(lin(t, L(1, "a"), L(1, "b")))
        circle(ctx, cx - 170, 300, 50); fill_stroke(ctx, hexc("#f4efe3")[:3] + (a,), INK[:3] + (a,), 4)
        clock_hands(ctx, cx - 170, 300, 50, 9 + 7 * u)
        n = 1 + int(10 * u)
        for j in range(n):
            big_sticky(ctx, cx - 60 + (j % 4) * 60, 270 + (j // 4) * 50, "", STICKY[j % 5], alpha=a, w=52, h=40, rot=((j * 37) % 7 - 3) * 0.05)
        draw_text(ctx, "選ぶ力", cx - 180, 450, 24, MUTED, "K", alpha=a)
        rrect(ctx, cx - 120, 438, 330, 26, 13); ctx.set_source_rgba(1, 1, 1, 0.15 * a); ctx.fill()
        lv = 1 - 0.85 * u
        rrect(ctx, cx - 120, 438, 330 * lv, 26, 13)
        ctx.set_source_rgba(*(hexc("#4fbf72") if lv > 0.35 else hexc("#ff9e7a"))[:3], a); ctx.fill()
        label(ctx, "うそじゃない。でも削られる", cx, 520, 28, GOLD, kin(t, L(1, "a") + 0.6))

    # 2) 福袋 — bag drops and bounces, tag sways, stamp
    a, cx = frame(1, L(2, "a") - 0.2, "夜の福袋")
    if a > 0:
        td = L(2, "a")
        dy = -260 * (1 - ease_in(lin(t, td, td + 0.5)))
        bounce = abs(math.sin(lin(t, td + 0.5, td + 1.1) * math.pi * 2)) * 24 * (1 - lin(t, td + 0.5, td + 1.1))
        ctx.save(); ctx.rectangle(cx - 268, 190, 536, 396); ctx.clip()
        ctx.save(); ctx.translate(cx - 40, 360 + dy - bounce)
        rrect(ctx, -80, -90, 160, 170, 10); fill_stroke(ctx, hexc("#c49a6c"), INK, 4)
        ctx.move_to(-40, -90); ctx.curve_to(-40, -140, 40, -140, 40, -90); ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.stroke()
        draw_text(ctx, "福", 0, -5, 70, RED, "K")
        ctx.restore()
        sw = math.sin(t * 3.2) * 0.18
        ctx.save(); ctx.translate(cx + 100, 300 + dy - bounce); ctx.rotate(sw)
        line(ctx, [(0, -40), (0, 0)], INK, 3)
        rrect(ctx, -60, 0, 120, 60, 8); fill_stroke(ctx, hexc("#fff3c4"), INK, 3)
        draw_text(ctx, "中身は\nお楽しみ", 0, 30, 18, NAVY_TXT, "B")
        ctx.restore(); ctx.restore()
        ks = lin(t, L(3, "a") - 0.4, L(3, "a"))
        if ks > 0:
            sc = 1.6 - 0.6 * ease_out(ks)
            ctx.save(); ctx.translate(cx, 500); ctx.rotate(-0.08); ctx.scale(sc, sc)
            tw, th = text_size("中身を選ばなくていい", 28, "K")
            rrect(ctx, -tw / 2 - 16, -th / 2 - 10, tw + 32, th + 20, 8)
            ctx.set_source_rgba(*RED[:3], ks); ctx.set_line_width(4); ctx.stroke()
            draw_text(ctx, "中身を選ばなくていい", 0, 0, 28, RED, "K", alpha=ks)
            ctx.restore()

    # 3) 開かなかった問題集 — the day's stickies rain onto the closed book, battery nearly empty
    a, cx = frame(2, L(4, "a") - 0.2, "開かなかった問題集")
    if a > 0:
        workbook(ctx, cx - 40, 400, 1.3, alpha=a)
        rng = np.random.default_rng(11)
        for j in range(9):
            t0 = L(4, "a") + 0.2 + j * 0.22
            u = ease_in(lin(t, t0, t0 + 0.4))
            if u <= 0:
                continue
            tx, ty = cx - 100 + rng.uniform(0, 120), 360 + rng.uniform(-30, 20)
            big_sticky(ctx, tx, 220 + (ty - 220) * u, "", STICKY[j % 5], alpha=a, w=46, h=36, rot=rng.uniform(-0.5, 0.5))
        blink = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 8))
        battery(ctx, cx + 170, 300, 0.12, alpha=a, blink=blink)
        label(ctx, "怠けではなく、残りの力", cx, 520, 28, GOLD, kin(t, L(4, "a") + 1.8))

    # 4) Miho: 30 → 6, then the real cut is the number of times she chose
    k5 = kin(t, L(5, "a"))
    if k5 > 0:
        dim = 1 - 0.35 * k5
        u = ease(lin(t, L(5, "a") + 0.4, L(5, "a") + 1.6))
        keep = (0, 3, 8, 14, 21, 27)
        gx, gy = 330, 640
        for i in range(30):
            r, c = divmod(i, 10)
            kp = i in keep
            if not kp and u >= 1:
                continue
            x0, y0 = gx - 225 + c * 50, gy - 45 + r * 46
            if kp:
                j = keep.index(i)
                x1, y1 = gx - 125 + j * 50, gy
                x0, y0 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rrect(ctx, x0 - 18, y0 - 16, 36, 32, 6)
            ctx.set_source_rgba(*(hexc("#9fd8a8") if kp else hexc("#f4efe3"))[:3], k5 * (1 if kp else 1 - u)); ctx.fill()
        label(ctx, "選択肢の数", gx, 760, 36, MUTED, k5)
        kx = ease(lin(t, L(6, "a") + 0.5, L(6, "a") + 1.0))
        if kx > 0:
            line(ctx, [(gx - 100, 760), (gx - 100 + 200 * kx, 760)], RED, 6)
        k6 = kin(t, L(6, "a") + 0.3)
        if k6 > 0:
            arrow(ctx, 640, 690, 820, 690, MUTED, alpha=k6, lw=6, head=18)
            m = ease(lin(t, L(6, "a") + 1.2, L(6, "a") + 2.4))
            # tally of every small choice in a day collapses into one morning choice
            for j in range(20):
                tx0, ty0 = 900 + (j % 10) * 40, 620 + (j // 10) * 70
                tx1, ty1 = 1180, 650
                xx, yy = tx0 + (tx1 - tx0) * m, ty0 + (ty1 - ty0) * m
                line(ctx, [(xx, yy - 26), (xx + 6, yy + 26)], TEXT[:3] + (k6 * (1 - m if j else 1),), 5)
            if m > 0.6:
                kk = lin(m, 0.6, 1.0)
                radial_glow(ctx, 1180, 650, 160, GOLD, 0.5 * kk)
                label(ctx, "朝の1回", 1180, 650, 54, GOLD, kk)
            label(ctx, "自分で選ぶ回数", 1180, 760, 44, GOLD if m > 0.6 else TEXT, k6)


# ----------------------------------------------------------------------------- 終盤
DIALS = [("ryo", "選択肢がややこしい", 6), ("miho", "決めることが難しい", 7), ("takuya", "好みがはっきりしない", 8), ("akira", "とにかく楽に済ませたい", 9)]


def D_NEXT(**o):
    base = dict(ryo__cat="open", ryo__note=2, ryo__q=1.0, akira__cat="open", akira__red=1.0, akira__board=4, akira__full=1.0, akira__hold=1.0,
                akira__wrap=1.0, miho__cat="closed", takuya__cat="open", takuya__st=12)
    base.update(o)
    return desk(**base)


def draw_dials(ctx, seg, t, done=False, turn=0.0):
    for cid, nm, li in DIALS:
        k = 1.0 if done else kin(t, seg.L(li, "a"))
        lit = 0 if done else pulse(t, seg.L(li, "a"), seg.L(li, "b") + 0.2)
        dial(ctx, SEAT_X[cid], 250, 62, 0.25 + 0.6 * turn, nm, COL[cid], k, lit)


@cut("s5_c01")
def _(E, ctx, seg, t):
    D = D_NEXT()
    turn = ease(lin(t, seg.L(10, "a"), seg.L(10, "b")))
    glow = {cid: pulse(t, seg.L(li, "a"), seg.L(li, "b") + 0.2) * 0.8 for cid, _, li in DIALS}
    ps = talk_poses(seg, t)
    wide(E, ctx, seg, t, D, poses=ps, clock=9.0, glow=glow)
    clock_chip(E, ctx, "翌朝 9:00", kin(t, 0.2, seg.L(5, "a")))
    kt = kin(t, seg.L(3, "a"))
    if kt > 0 and t < seg.L(6, "a"):
        statement(ctx, "多すぎて止まる、4つの条件", kt, y=200, size=46, col=TEXT)
        label(ctx, "99の結果・計7,202名をまとめた分析", 960, 290, 28, MUTED, kin(t, seg.L(4, "b")), weight="B")
    if t >= seg.L(6, "a") - 0.3:
        draw_dials(ctx, seg, t, turn=turn)
    # four signs, one per seat
    signs = [("ryo", "自信がない：？"), ("ryo", "後悔：捨てた29個"), ("takuya", "先送り：締切延長"), ("takuya", "乗り換え：やっぱこっち")]
    a, b = seg.L(12, "a"), seg.L(12, "b")
    for i, (cid, tx) in enumerate(signs):
        t0 = a + (b - a) * i / 4
        k = pulse(t, t0, t0 + (b - a) / 4 + 0.4)
        if k > 0:
            chip(E, ctx, tx, k, x=SEAT_X[cid] + (0 if i % 2 == 0 else 0), y=560, col=shade(COL[cid], 0.6), size=30)
    statement(ctx, "数は、条件がそろうと牙をむく", kin(t, seg.L(13, "a") + 0.3), y=470 if t < seg.L(6, "a") else 470, size=46)


@cut("s5_c02")
def _(E, ctx, seg, t):
    q = 1 - lin(t, seg.L(4, "a"), seg.L(4, "a") + 0.6)
    st = 12 if t < seg.L(5, "a") else 2 if t < seg.L(8, "a") else 1
    D = D_NEXT(akira__red=1.0, ryo__q=q, takuya__st=st, miho__sticky="今夜：走る・ドリル" if t > seg.L(5, "a") else None)
    ps = talk_poses(seg, t)
    sig(ps, "akira", t, seg.L(0, "b"))
    sig(ps, "ryo", t, seg.L(3, "b"))
    sig(ps, "miho", t, seg.L(6, "b"))
    if t > seg.L(7, "b"):
        sig(ps, "takuya", t, seg.L(7, "b"), d=1.0)
    groups = [("akira", 0, 2, "食べてから、決めていい？"), ("ryo", 2, 5, "6つまで。残りは見ない"), ("miho", 5, 7, "朝決めたやつで"),
              ("takuya", 7, 9, "好き？ 迷ってるだけ？")]
    glow = {}
    for cid, a, b, _ in groups:
        glow[cid] = pulse(t, seg.L(a, "a") - 0.3, seg.L(b - 1, "b") + 0.3) * 0.7
    wide(E, ctx, seg, t, D, poses=ps, clock=9.1, glow=glow)
    for cid, a, b, tx in groups:
        k = pulse(t, seg.L(b - 1, "a"), seg.L(b - 1, "b") + 1.0) if cid != "akira" else pulse(t, seg.L(1, "a"), seg.L(1, "b") + 0.8)
        statement(ctx, tx, k, y=200, size=48)


@cut("s5_c03")
def _(E, ctx, seg, t):
    full_bg(ctx, title="", tag="")
    # left: yesterday evening catalogue full of stickies (memory), right: now one sticky and closed
    kk = kin(t, 0.2)
    rrect(ctx, 140, 200, 760, 560, 24); ctx.set_source_rgba(0.2, 0.17, 0.12, 0.6 * kk); ctx.fill()
    label(ctx, "昨日の夕方", 520, 250, 34, MUTED, kk)
    catalog(ctx, 520, 650, "open", stickies=14, scale=3.0, alpha=kk, seed=3)
    rrect(ctx, 1020, 200, 760, 560, 24); ctx.set_source_rgba(*shade(COL["takuya"], 0.35)[:3], 0.9 * kk); ctx.fill()
    label(ctx, "今", 1400, 250, 34, TEXT, kk)
    catalog(ctx, 1400, 650, "closed", stickies=1, scale=3.0, alpha=kk, seed=3)
    counterpart(ctx, 1650, 790, s=0.9, mood="happy" if t > seg.L(1, "a") else "neutral", alpha=kin(t, 0.3), t=t)
    k = kin(t, seg.L(1, "b"))
    if k > 0:
        rrect(ctx, 1080, 300, 260, 200, 12); fill_stroke(ctx, hexc("#ffffff")[:3] + (k,), INK[:3] + (k,), 3)
        for i, (cid, g) in enumerate([("ryo", "ブランケット"), ("akira", "山用マグ"), ("miho", "ドリップ"), ("takuya", "アルバム")]):
            draw_text(ctx, CHAR[cid]["name"] + "：" + g, 1100, 330 + i * 42, 20, NAVY_TXT, "B", anchor="l", alpha=k)


@cut("s5_c04")
def _(E, ctx, seg, t):
    D = desk(**{f"{c}__cat": "closed" for c in ORDER}, **{f"{c}__st": 1 for c in ORDER})
    ps = talk_poses(seg, t)
    wide(E, ctx, seg, t, D, poses=ps, clock=9.2)
    draw_dials(ctx, seg, t, done=True, turn=0.0)
    statement(ctx, "明日、朝の自分に回す決断は？", kin(t, seg.L(2, "a") + 0.2), y=470, size=50)


# ============================================================================ chapter cards
CARD = {"s1": ("akira", "1", "アキラの席", "七時間四十分、巻き戻す"), "s2": ("ryo", "2", "リョウの席", "三十行の比較表"),
        "s3": ("takuya", "3", "タクヤの席", "選ぶの、楽しい！"), "s4": ("miho", "4", "ミホの席", "朝の、一回だけ"),
        "s5": (None, "", "終盤", "四つのダイヤル")}


def chapter_card(E, ctx, sec, t, dur):
    cid, num, title, sub = CARD[sec]
    col = COL[cid] if cid else hexc("#7d8aa3")
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgba(0, *BG); g.add_color_stop_rgba(1, *shade(WALL1, 1.1))
    ctx.set_source(g); ctx.paint()
    ki = ease_out(lin(t, 0.0, 0.55)); ko = ease_in(lin(t, dur - 0.35, dur))
    ctx.save(); ctx.translate((1 - ki) * -W + ko * W, 0)
    ctx.move_to(0, 330); ctx.line_to(W, 250); ctx.line_to(W, 640); ctx.line_to(0, 720); ctx.close_path()
    ctx.set_source_rgba(*shade(col, 0.85)); ctx.fill()
    ctx.restore()
    a = lin(t, 0.25, 0.6) * (1 - ko)
    draw_text(ctx, f"CHAPTER {num}" if num else "FINAL", 200, 380, 40, hexc("#ffffff", 0.85), "K", anchor="l", alpha=a)
    draw_text(ctx, f"第{num}章" if num else "終盤", 200, 456, 64, TEXT, "K", anchor="l", alpha=a, stroke=5, stroke_col=shade(col, 0.5))
    kt = ease_out(lin(t, 0.4, 0.9))
    draw_text(ctx, title if num else sub, 200 + (1 - kt) * 60, 556, 84, TEXT, "K", anchor="l", alpha=kt * (1 - ko), stroke=6, stroke_col=shade(col, 0.45))
    if num:
        ks = ease_out(lin(t, 0.7, 1.2))
        draw_text(ctx, "― " + sub, 206 + (1 - ks) * 60, 650, 40, hexc("#ffffff", 0.95), "B", anchor="l", alpha=ks * (1 - ko), stroke=4,
                  stroke_col=shade(col, 0.4))
    if cid:
        p = default_pose(); p["expr"] = "focus"
        signature(cid, p, lin(t, 0.6, 2.1))
        p["bob"] = idle(t, cid)
        ctx.save(); ctx.translate(1520, 820 + (1 - ki) * 400 + ko * 400); ctx.scale(1.25, 1.25)
        E.C[cid].draw_body(ctx, 0, p, t, y=0); E.C[cid].draw_arms(ctx, 0, p, t, y=0)
        ctx.restore()
    else:
        for i, c in enumerate(ORDER):
            ctx.save(); ctx.translate(1180 + i * 170, 900 + (1 - ki) * 400 + ko * 400); ctx.scale(0.62, 0.62)
            p = default_pose(); p["bob"] = idle(t, c)
            E.C[c].draw_body(ctx, 0, p, t, y=0); E.C[c].draw_arms(ctx, 0, p, t, y=0)
            ctx.restore()
    g = cairo.LinearGradient(0, 860, 0, 1080)
    g.add_color_stop_rgba(0, *BG[:3], 0); g.add_color_stop_rgba(1, *BG[:3], 1)
    ctx.set_source(g); ctx.rectangle(0, 860, W, 220); ctx.fill()


# ============================================================================ frame
class Part:
    def __init__(self, E, part):
        self.E, self.part = E, part
        self.segs = segments(part)
        self.dur = PLAN[part]["dur"]

    def seg_at(self, t):
        for s in self.segs:
            if s.t0 <= t < s.t1:
                return s
        return self.segs[-1]

    def render(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * RS), int(H * RS))
        ctx = cairo.Context(surf); ctx.scale(RS, RS)
        ctx.set_source_rgba(*BG); ctx.paint()
        s = self.seg_at(t)
        tl = t - s.t0
        if s.kind == "card":
            chapter_card(self.E, ctx, s.key, tl, s.dur)
        else:
            CUT_FN[s.key](self.E, ctx, s, tl)
            if s.key in CITE:
                self.E.citation(ctx, CITE[s.key], kin(tl, 0.3))
        # short dip between segments
        d = min(lin(tl, 0, 0.18), 1 - lin(tl, s.dur - 0.12, s.dur)) if s.kind == "cut" else 1
        if self.part == "pre" and s is self.segs[0]:
            d = min(1 - lin(tl, s.dur - 0.12, s.dur), 1.0)
        if d < 1:
            ctx.set_source_rgba(0, 0, 0, 0.55 * (1 - d)); ctx.rectangle(0, 0, W, H); ctx.fill()
        draw_subtitle(self.E, ctx, self.part, t)
        return surf

    def sfx(self):
        """(time, name, gain) for the whole part."""
        out = []
        for s in self.segs:
            if s.kind == "card":
                out.append((s.t0 + 0.05, "chapter", -4))
            for (tl, nm, g) in SFX.get(s.key, []):
                out.append((s.t0 + tl, nm, g))
        # phone rings and statement chimes derived from the script
        for s in self.segs:
            for i, l in enumerate(s.lines):
                if "電話" in l["speaker"] and (i == 0 or "電話" not in s.lines[i - 1]["speaker"]):
                    out.append((l["t0"] - 0.6, "buzz", -10))
        return out

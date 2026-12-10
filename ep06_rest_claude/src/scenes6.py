"""Episode 6「休憩の取り方」 — cut-driven scenes.  Every cut of script.json has a draw function; times come from build/plan.json
(line start/end on the assembled audio).  Parts: 'pre' (導入, before the OP) and 'main' (第1章〜終盤 + 2.5 s tail)."""
import json
from base3 import bubble, box, arrow, cam_path, world_to_screen
from engine import *
from props import alarm_clock, sparkle
from props3 import phone_down, phone_flat_up, RED, NAVY_TXT
from props4 import open_notebook
from props5 import screen_card, desk_sticky, big_sticky
from world6 import *

PLAN = json.load(open(os.path.join(ROOT, "build", "plan.json")))
SEC = {s["section_id"]: s for s in SCRIPT["sections"]}
CUTS = {c["cut_id"]: dict(c, sec=s["section_id"]) for s in SCRIPT["sections"] for c in s["cuts"]}
LINE = {l["line_id"]: l for c in CUTS.values() for l in c["lines"]}
SPK = {"リョウ": "ryo", "アキラ": "akira", "ミホ": "miho", "タクヤ": "takuya", "先輩": "senpai"}
ACCENT = hexc("#e0b13e")            # diagram accent (script: yellow #e0b13e)
GOLD = hexc("#ffd84d")
ORANGE_TINT = (1.0, 0.52, 0.18, 0.13)
MORNING_TINT = (1.0, 0.97, 0.85, 0.05)

CITE = {
    "s2_c05": "出典：Albulescu et al. (2022), PLOS ONE",
    "s2_c06": "出典：Kang & Kurtzberg (2019), Journal of Behavioral Addictions",
    "s4_c08": "出典：Berman, Jonides & Kaplan (2008), Psychological Science",
    "s5_c02": "出典：Wendsche & Lohmann-Haislah (2017), Frontiers in Psychology",
    "s5_c04": "出典：Kang & Kurtzberg (2019), Journal of Behavioral Addictions",
}
SENPAI = Character("senpai")


# ============================================================================ timeline
class Seg:
    def __init__(self, part, key, t0, t1):
        self.part, self.key, self.t0, self.t1 = part, key, t0, t1
        self.dur = (t1 - t0) if t1 is not None else 0.0
        self.lines = [l for l in PLAN[part]["lines"] if l["cut"] == key]
        self.kind = "cut"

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
    segs = []
    for i, (cut, t0) in enumerate(starts):
        s0 = 0.0 if i == 0 else max(segs[-1].t0 + 0.5, t0 - 0.30)
        if segs:
            segs[-1].t1 = s0; segs[-1].dur = s0 - segs[-1].t0
        segs.append(Seg(part, cut, s0, None))
    segs[-1].t1 = P["dur"]; segs[-1].dur = P["dur"] - segs[-1].t0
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
SUB_SIZE, SUB_MAXW, SUB_CY = 48, 1640, 965


def spk_info(spk):
    base = spk.replace("（心の声）", "")
    cid = SPK.get(base)
    return (COL[cid] if cid else hexc("#7d8798")), spk


def sub_geom(text):
    tw, th = text_size(text, SUB_SIZE, "B")
    return tw, th, min(SUB_MAXW, tw + 96), th + 34


def draw_subtitle(E, ctx, part, t):
    for a, b, text, spk in SUBS[part]:
        if a <= t < b:
            al = min(lin(t, a, a + 0.12), 1 - lin(t, b - 0.10, b))
            tw, th, pw, ph = sub_geom(text)
            cy = SUB_CY
            inner = "（心の声）" in spk
            rrect(ctx, 960 - pw / 2, cy - ph / 2, pw, ph, 28)
            ctx.set_source_rgba(0.035, 0.05, 0.09, 0.76 * al); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.10 * al); ctx.set_line_width(2)
            if inner:
                ctx.set_dash([10, 8])
            ctx.stroke(); ctx.set_dash([])
            draw_text(ctx, text, 960, cy, SUB_SIZE, TEXT, "B", alpha=al, stroke=3, stroke_col=hexc("#0a0f18"))
            if spk != "ナレーション":
                col, name = spk_info(spk)
                nw, nh = text_size(name, 28, "B")
                x0 = 960 - pw / 2 + 18
                rrect(ctx, x0, cy - ph / 2 - nh - 14, nw + 36, nh + 16, (nh + 16) / 2)
                ctx.set_source_rgba(*shade(col, 0.85)[:3], 0.97 * al); ctx.fill_preserve()
                ctx.set_source_rgba(*INK[:3], al); ctx.set_line_width(3); ctx.stroke()
                draw_text(ctx, name, x0 + 18 + nw / 2, cy - ph / 2 - nh / 2 - 6, 28, TEXT, "B", alpha=al)
            return


# ============================================================================ helpers
def speaking(seg, t):
    for i, l in enumerate(seg.lines):
        a, b = seg.L(i)
        if a - 0.05 <= t <= b + 0.05:
            return SPK.get(l["speaker"].replace("（心の声）", "")), l["speaker"]
    return None, None


def talking(seg, t, cid):
    sp, raw = speaking(seg, t)
    return sp == cid and "心の声" not in (raw or "")


def mouth(t):
    return "o" if int(t * 7) % 2 == 0 else "flat_smile"


def talk_poses(seg, t, expr=None):
    ps = {c: default_pose() for c in ORDER}
    for c in ORDER:
        ps[c]["bob"] = idle(t, c)
    sp, raw = speaking(seg, t)
    if sp in ps and "心の声" not in raw:
        ps[sp]["mouth"] = mouth(t)
    if expr:
        for c, e in expr.items():
            ps[c]["expr"] = e
    return ps


def sig(ps, cid, t, t0, d=1.6):
    signature(cid, ps[cid], lin(t, t0, t0 + d))


def kin(t, a, b=None, d=0.35):
    k = ease_out(lin(t, a, a + d))
    if b is not None:
        k *= 1 - lin(t, b - 0.3, b)
    return k


def chip(E, ctx, text, k, y=262, col=hexc("#2c3d5a"), size=38, x=960):
    if k > 0:
        E.chip(ctx, text, x, y, col, alpha=k, size=size, anchor="c")


def statement(ctx, text, k, y=200, size=52, col=GOLD):
    if k <= 0:
        return
    tw, th = text_size(text, size, "K")
    rrect(ctx, 960 - tw / 2 - 40, y - th / 2 - 22 + (1 - k) * 12, tw + 80, th + 44, 24)
    ctx.set_source_rgba(0.04, 0.06, 0.11, 0.88 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    draw_text(ctx, text, 960, y + (1 - k) * 12, size, col, "K", alpha=k)


def clock_chip(E, ctx, text, k, x=1720, y=262):
    if k <= 0:
        return
    tw, th = text_size(text, 40, "K")
    rrect(ctx, x - tw / 2 - 26, y - th / 2 - 12, tw + 52, th + 24, 18)
    ctx.set_source_rgba(0.04, 0.06, 0.11, 0.85 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*MUTED[:3], 0.8 * k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x, y, 40, TEXT, "K", alpha=k)


def q_chip(ctx, text, x, y, k, col=hexc("#2c3d5a")):
    """'21問目' chip floating over a seat (screen)."""
    if k <= 0:
        return
    tw, th = text_size(text, 30, "K")
    ctx.save(); ctx.translate(x, y + (1 - k) * 10)
    rrect(ctx, -tw / 2 - 18, -th / 2 - 9, tw + 36, th + 18, (th + 18) / 2)
    ctx.set_source_rgba(*col[:3], 0.95 * k); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, 0, 0, 30, TEXT, "K", alpha=k)
    ctx.restore()


def hours(s):
    h, m = s.split(":")
    return int(h) + int(m) / 60


def label(ctx, text, x, y, size=30, col=TEXT, k=1.0, anchor="c", weight="K"):
    if k > 0:
        draw_text(ctx, text, x, y + (1 - k) * 10, size, col, weight, anchor=anchor, alpha=k)


def cite(ctx, text, k=1.0, box=FULL_BOX):
    """small citation, always at the bottom of the panel (right-aligned, clear of speaker tags)."""
    if not text or k <= 0:
        return
    x, y, w, h = box
    draw_text(ctx, text, x + w - 30, y + h - 26, 22, MUTED, "M", anchor="r", alpha=0.95 * k)


def panel(ctx, k=1.0, title="", tag="", box=FULL_BOX, accent=ACCENT, bg=True):
    """navy diagram panel (white text, yellow accent)."""
    if bg:
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, *hexc("#16213a")); g.add_color_stop_rgba(1, *hexc("#22314a"))
        ctx.set_source(g); ctx.paint()
    x, y, w, h = box
    rrect(ctx, x, y, w, h, 26); ctx.set_source_rgba(*PANEL[:3], 0.94 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(PANEL, 1.35)[:3], k); ctx.set_line_width(3); ctx.stroke()
    xx = x + 30
    if tag:
        tw, th = text_size(tag, 26, "K")
        rrect(ctx, xx, y + 46 - th / 2 - 8, tw + 40, th + 16, (th + 16) / 2)
        ctx.set_source_rgba(*shade(accent, 0.55)[:3], k); ctx.fill_preserve(); ctx.set_source_rgba(*accent[:3], k); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, tag, xx + 20 + tw / 2, y + 46, 26, TEXT, "K", alpha=k)
        xx += tw + 70
    if title:
        draw_text(ctx, title, xx, y + 46, 34, TEXT, "K", anchor="l", alpha=k)


def insert_panel(ctx, k, title="", accent=ACCENT, box=RIGHT_BOX):
    x, y, w, h = box
    if k <= 0:
        return x, y, w, h
    dx = (1 - ease_out(k)) * 80
    rrect(ctx, x + dx, y, w, h, 26); ctx.set_source_rgba(*PANEL[:3], 0.95 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(PANEL, 1.35)[:3], k); ctx.set_line_width(3); ctx.stroke()
    if title:
        rrect(ctx, x + dx + 22, y + 26, 10, 48, 5); ctx.set_source_rgba(*accent[:3], k); ctx.fill()
        draw_text(ctx, title, x + dx + 48, y + 50, 34, TEXT, "K", anchor="l", alpha=k)
    return x + dx, y, w, h


def dim(ctx, a):
    if a > 0:
        ctx.set_source_rgba(0.02, 0.03, 0.06, a); ctx.rectangle(0, 0, W, H); ctx.fill()


# ----------------------------------------------------------------------------- 先輩 (bust, screen space)
def senpai_span(seg):
    idx = [i for i, l in enumerate(seg.lines) if l["speaker"] == "先輩"]
    if not idx:
        return None
    return seg.L(idx[0], "a") - 0.7, seg.L(idx[-1], "b") + 1.4


def senpai(ctx, seg, t, x=190, y=1000, s=1.0, expr="calm", always=False, tilt=0.0, pose=None, side=-1):
    sp = senpai_span(seg)
    if always:
        k = kin(t, 0.0, seg.dur + 10)
    elif sp:
        k = ease_out(lin(t, sp[0], sp[0] + 0.45)) * (1 - ease_in(lin(t, sp[1], sp[1] + 0.45)))
    else:
        return
    if k <= 0:
        return
    p = pose or default_pose()
    p["expr"] = expr; p["bob"] = idle(t, "senpai"); p["tilt"] = tilt
    if talking(seg, t, "senpai"):
        p["mouth"] = mouth(t)
    ctx.save()
    g = cairo.RadialGradient(x, y - 260 * s, 20, x, y - 260 * s, 420 * s)
    g.add_color_stop_rgba(0, 0.03, 0.05, 0.1, 0.55 * k); g.add_color_stop_rgba(1, 0.03, 0.05, 0.1, 0)
    ctx.set_source(g); ctx.paint()
    ctx.translate(x + side * (1 - k) * 380, y); ctx.scale(s, s)
    ctx.push_group()
    SENPAI.draw_body(ctx, 0, p, t, y=0); SENPAI.draw_arms(ctx, 0, p, t, y=0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    ctx.restore()


def bust(E, ctx, cid, x, y, s, t, pose=None, k=1.0, talk=False):
    if k <= 0:
        return
    p = pose or default_pose()
    if p.get("bob", 0) == 0:
        p["bob"] = idle(t, cid)
    if talk:
        p["mouth"] = mouth(t)
    C = E.C[cid] if cid in E.C else SENPAI
    ctx.save(); ctx.translate(x, y + (1 - k) * 60); ctx.scale(s, s); ctx.push_group()
    C.draw_body(ctx, 0, p, t, y=0); C.draw_arms(ctx, 0, p, t, y=0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


# ----------------------------------------------------------------------------- desks
def desk(**over):
    d = {c: dict(sheet=1.0, label="後半", blanks=0, filled=0, flip=0.0, phone="down", glow=0.0, note=0.0, sticky=0.0, bag=0.0,
                 zip=1.0, phone_in=0.0, pages=3) for c in ORDER}
    d["ryo"]["note"] = 1.0
    d["akira"]["phone"] = "none"
    d["miho"]["sticky"] = 1.0
    for k, v in over.items():
        cid, key = k.split("__")
        d[cid][key] = v
    return d


def plain_note(ctx, x, y, alpha=1.0):
    """Ryo's open notebook lying on the desk: ruled lines and a short 3-box plan."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.55); ctx.push_group()
    for sd in (-1, 1):
        rrect(ctx, -72 if sd < 0 else 0, -110, 72, 110, 4); fill_stroke(ctx, PAPER, INK, 3)
        for j in range(5):
            line(ctx, [(sd * 8 + (-62 if sd < 0 else 0), -92 + j * 18), (sd * 8 + (-8 if sd < 0 else 54), -92 + j * 18)], hexc("#a9b3c6"), 2.5)
    for j in range(3):
        rrect(ctx, 6 + j * 20, -40, 14, 12, 2); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


TIMER = dict(x=915, y=DESK_Y + 26, r=24, remain=15.0, ring=0.0, label=None, a=1.0)


def draw_desk(cx, D, t, timer=None, hide=()):
    for cid in ORDER:
        if cid in hide:
            continue
        x, s = SEAT_X[cid], D[cid]
        if s["sheet"] > 0:
            sheet(cx, x + 8, DESK_Y + 24, 0.95, alpha=s["sheet"], label=s["label"], blanks=s["blanks"], filled=s["filled"], flip=s["flip"],
                  pages=s["pages"], rot=(-0.03, 0.02, -0.02, 0.03)[ORDER.index(cid)])
        ph = s["phone"]
        if ph == "down":
            phone_down(cx, x + 150, DESK_Y + 22, w=60, h=100)
        elif ph == "up":
            phone_flat_up(cx, x + 150, DESK_Y + 22, w=60, h=100, glow=0.6 + 0.4 * s["glow"])
            if s["glow"] > 0:
                radial_glow(cx, x + 150, DESK_Y, 90, hexc("#bfe0ff"), 0.25 * s["glow"])
        if s["note"]:
            plain_note(cx, x - 140, DESK_Y + 24, alpha=s["note"])
        if s["sticky"] and cid == "miho":
            desk_sticky(cx, x - 132, DESK_Y + 22, "休憩ルール", alpha=s["sticky"], col=YELLOW, w=86, size=11)
        if s["bag"]:
            bag(cx, x + 178, DESK_Y + 26, s=0.8, zip_k=s["zip"], phone_in=s["phone_in"], alpha=s["bag"])
    if timer:
        T = dict(TIMER); T.update(timer)
        kitchen_timer(cx, T["x"], T["y"], r=T["r"], remain=T["remain"], ring=T["ring"], t=t, alpha=T["a"], label=T["label"])


def pose_phone(p, cid=None):
    """both hands up holding a phone at chest height; eyes down."""
    p["hl"] = (-22, -112); p["hr"] = (22, -116); p["look"] = (0, 8)


def pose_write(p, t, speed=1.0, stop=False):
    p["hr_shape"] = "pen"
    if stop:
        p["hr"] = (34, -30)
    else:
        p["hr"] = (30 + 8 * math.sin(t * 9 * speed), -28 + 3 * math.sin(t * 17 * speed))
    p["look"] = (0, 7)


def wide(E, ctx, seg, t, D, tod="day", clock=15.0, poses=None, glow=None, seats=None, extra=None, top=None, behind_x=None,
         cam=CAM_FULL, timer=None, hide=()):
    ps = poses or talk_poses(seg, t)
    sp, raw = speaking(seg, t)
    gl = dict(glow or {})
    if sp in ORDER:
        gl[sp] = max(gl.get(sp, 0), 0.55)

    def behind(cx):
        class_windows(cx, t, "evening" if tod == "evening" else "morning" if tod == "morning" else "night" if tod == "night" else "day")
        for c, k in gl.items():
            if k > 0:
                radial_glow(cx, SEAT_X[c], DESK_Y - 250, 280, COL[c], 0.4 * k)
        if behind_x:
            behind_x(cx)

    def on_desk(cx):
        draw_desk(cx, D, t, timer=timer, hide=hide)
        if extra:
            extra(cx)

    night = 0.85 if tod == "night" else 0.0
    E.world(ctx, cam, t, poses=ps, seats=ORDER if seats is None else seats, behind=behind, on_desk=on_desk, top=top, clock=clock,
            night=night, lights=[(x, DESK_Y - 40, 420, 1.0) for x in LAMP_X] if night else (), plates=0.0)
    if tod == "evening":
        ctx.set_source_rgba(*ORANGE_TINT); ctx.rectangle(0, 0, W, H); ctx.fill()
    elif tod == "morning":
        ctx.set_source_rgba(*MORNING_TINT); ctx.rectangle(0, 0, W, H); ctx.fill()


def focus_cam(cid, z=1.7, sx=480, sy=540, dx=0):
    return (z, SEAT_X[cid] + dx, 560, sx, sy)


def two_cam(c1, c2, z=1.45, sy=560):
    return (z, (SEAT_X[c1] + SEAT_X[c2]) / 2, 560, 960, sy)


def screen_of(cam, cid, dy=-420):
    return world_to_screen(cam, SEAT_X[cid], DESK_Y + dy)


# ----------------------------------------------------------------------------- phone UI (screen space)
def sneaker(ctx, x, y, s=1.0, col=hexc("#e0b13e")):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-60, 10); ctx.curve_to(-62, -20, -40, -36, -20, -34); ctx.curve_to(0, -32, 10, -14, 30, -10)
    ctx.curve_to(52, -6, 64, 0, 64, 12); ctx.line_to(64, 20); ctx.line_to(-60, 20); ctx.close_path(); fill_stroke(ctx, col, INK, 3.5)
    ctx.rectangle(-60, 12, 124, 10); fill_stroke(ctx, hexc("#f4f6fa"), INK, 3)
    for i in range(3):
        line(ctx, [(-22 + i * 12, -28 + i * 4), (-12 + i * 12, -20 + i * 4)], INK, 3)
    ctx.restore()


def phone_frame(ctx, x, y, w, h, alpha=1.0):
    rrect(ctx, x, y, w, h, 40); fill_stroke(ctx, hexc("#1d222c"), INK, 5)
    rrect(ctx, x + w / 2 - 40, y + 16, 80, 10, 5); ctx.set_source_rgba(*hexc("#0b0d12")); ctx.fill()
    sx, sy, sw, sh = x + 16, y + 42, w - 32, h - 84
    rrect(ctx, sx, sy, sw, sh, 20); ctx.set_source_rgba(*hexc("#f3f6fb")); ctx.fill()
    return sx, sy, sw, sh


def app_bar(ctx, sx, sy, sw, title, col=hexc("#3f7fc4")):
    ctx.save(); rrect(ctx, sx, sy, sw, 56, 20); ctx.clip()
    ctx.rectangle(sx, sy, sw, 56); ctx.set_source_rgba(*col); ctx.fill(); ctx.restore()
    draw_text(ctx, title, sx + sw / 2, sy + 28, 24, TEXT, "K")


def phone_ui(ctx, x, y, w, h, mode, t=0.0, alpha=1.0, k=1.0, n=0, typed="", rows=None, notif=0.0, notif_text="", tap=None):
    """big phone (screen). modes: sns, shop, cart, chat, search, plan."""
    if alpha <= 0:
        return
    ctx.save(); ctx.push_group()
    sx, sy, sw, sh = phone_frame(ctx, x, y, w, h)
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 20); ctx.clip()
    if mode == "sns":
        app_bar(ctx, sx, sy, sw, "タイムライン", hexc("#5b6b88"))
        yy = sy + 76
        for i in range(2):
            cy0 = yy + i * 330 - (1 - k) * 0
            rrect(ctx, sx + 14, cy0, sw - 28, 300, 16); fill_stroke(ctx, hexc("#ffffff"), hexc("#c5cedd"), 2)
            circle(ctx, sx + 50, cy0 + 40, 22); fill_stroke(ctx, (COL["akira"] if i else hexc("#8a96ab")), INK, 2)
            line(ctx, [(sx + 84, cy0 + 32), (sx + 190, cy0 + 32)], hexc("#c5cedd"), 8)
            if i == 0:
                draw_text(ctx, "新作スニーカー出た", sx + 34, cy0 + 96, 26, hexc("#1d2a40"), "K", anchor="l")
                rrect(ctx, sx + 34, cy0 + 126, sw - 68, 120, 12); ctx.set_source_rgba(*hexc("#e6edf7")); ctx.fill()
                sneaker(ctx, sx + sw / 2, cy0 + 196, 1.4)
                kk = clamp(n)
                if kk > 0:
                    rrect(ctx, sx + 34, cy0 + 256, sw - 68, 34, 10); ctx.set_source_rgba(*hexc("#3f7fc4")[:3], kk); ctx.fill()
                    draw_text(ctx, "お店を見る ›", sx + sw / 2, cy0 + 273, 20, TEXT, "K", alpha=kk)
            else:
                for j in range(4):
                    line(ctx, [(sx + 34, cy0 + 96 + j * 40), (sx + sw - 60 - 40 * (j % 2), cy0 + 96 + j * 40)], hexc("#d5dce8"), 10)
    elif mode == "shop":
        app_bar(ctx, sx, sy, sw, "SHOP", hexc("#2c3d5a"))
        rrect(ctx, sx + 20, sy + 76, sw - 40, 200, 14); ctx.set_source_rgba(*hexc("#e6edf7")); ctx.fill()
        cols = [hexc("#e0b13e"), hexc("#3f7fc4"), hexc("#d9603b")]
        sel_c = int(clamp(n * 3, 0, 2.99)) if n > 0.33 else 0
        sneaker(ctx, sx + sw / 2, sy + 186, 2.0, cols[sel_c])
        draw_text(ctx, "サイズ", sx + 26, sy + 310, 22, hexc("#1d2a40"), "K", anchor="l")
        for i, sz in enumerate(("25", "26", "27", "28")):
            bx = sx + 26 + i * ((sw - 52) / 4)
            on = i == 2 and n > 0.15
            rrect(ctx, bx + 4, sy + 334, (sw - 52) / 4 - 8, 48, 10)
            fill_stroke(ctx, hexc("#3f7fc4") if on else hexc("#ffffff"), hexc("#8a96ab"), 2)
            draw_text(ctx, sz, bx + (sw - 52) / 8, sy + 358, 22, TEXT if on else hexc("#1d2a40"), "K")
        draw_text(ctx, "色", sx + 26, sy + 414, 22, hexc("#1d2a40"), "K", anchor="l")
        for i, c in enumerate(cols):
            circle(ctx, sx + 80 + i * 70, sy + 460, 24); fill_stroke(ctx, c, INK, 3)
            if i == sel_c and n > 0.33:
                circle(ctx, sx + 80 + i * 70, sy + 460, 32); ctx.set_source_rgba(*hexc("#1d2a40")); ctx.set_line_width(4); ctx.stroke()
        kc = clamp((n - 0.7) / 0.3)
        rrect(ctx, sx + 26, sy + sh - 110, sw - 52, 70, 16)
        fill_stroke(ctx, mix(hexc("#8a96ab"), hexc("#d9603b"), kc), INK, 3)
        draw_text(ctx, "カートに入れる", sx + sw / 2, sy + sh - 75, 26, TEXT, "K")
    elif mode == "cart":
        app_bar(ctx, sx, sy, sw, "カート", hexc("#2c3d5a"))
        cols = [hexc("#e0b13e"), hexc("#7a6fb0"), hexc("#4fa37a")]
        for i in range(3):
            kk = clamp(n - i)
            if kk <= 0:
                continue
            ry = sy + 80 + i * 130
            ctx.save(); ctx.translate((1 - ease_out(kk)) * 120, 0)
            rrect(ctx, sx + 16, ry, sw - 32, 112, 14); fill_stroke(ctx, hexc("#ffffff"), hexc("#c5cedd"), 2)
            sneaker(ctx, sx + 90, ry + 60, 0.9, cols[i])
            line(ctx, [(sx + 180, ry + 40), (sx + sw - 50, ry + 40)], hexc("#c5cedd"), 9)
            line(ctx, [(sx + 180, ry + 74), (sx + sw - 110, ry + 74)], hexc("#dde3ec"), 9)
            ctx.restore()
        nn = int(clamp(n, 0, 3) + 0.001)
        circle(ctx, sx + sw - 46, sy + 28, 20); fill_stroke(ctx, hexc("#d9603b"), INK, 2)
        draw_text(ctx, str(nn), sx + sw - 46, sy + 28, 22, TEXT, "K")
    elif mode == "chat":
        app_bar(ctx, sx, sy, sw, "クラスのグループ", hexc("#4fa37a"))
        msgs = [("明日なに着てく？", "them"), ("まだ決めてない", "me"), ("スニーカー買った？", "them"), ("見てるだけｗ", "me")]
        yy = sy + 80
        for i, (tx, side) in enumerate(msgs):
            kk = clamp(n - i)
            if kk <= 0:
                continue
            kk = ease_out(kk)
            bw = text_size(tx, 24, "B")[0] + 36
            bx = sx + sw - bw - 16 if side == "me" else sx + 16
            ctx.save(); ctx.translate(bx + bw / 2, yy + 30); ctx.scale(kk, kk)
            rrect(ctx, -bw / 2, -30, bw, 60, 16)
            fill_stroke(ctx, hexc("#9fd0ff") if side == "me" else hexc("#ffffff"), hexc("#5b6b88"), 2)
            draw_text(ctx, tx, 0, 0, 24, hexc("#1d2a40"), "B")
            ctx.restore()
            yy += 80 * kk
        if typed:
            rrect(ctx, sx + 12, sy + sh - 70, sw - 24, 56, 16); fill_stroke(ctx, hexc("#ffffff"), hexc("#8a96ab"), 2)
            draw_text(ctx, typed + ("|" if int(t * 3) % 2 else ""), sx + 30, sy + sh - 42, 22, hexc("#1d2a40"), "B", anchor="l")
    elif mode == "search":
        app_bar(ctx, sx, sy, sw, "検索", hexc("#3f7fc4"))
        rrect(ctx, sx + 16, sy + 74, sw - 32, 56, 28); fill_stroke(ctx, hexc("#ffffff"), hexc("#8a96ab"), 2)
        draw_text(ctx, typed, sx + 40, sy + 102, 22, hexc("#1d2a40"), "B", anchor="l")
        for i in range(3):
            kk = clamp(n - i)
            if kk <= 0:
                continue
            ry = sy + 150 + i * 150
            rrect(ctx, sx + 16, ry, sw - 32, 132, 14); fill_stroke(ctx, hexc("#ffffff"), hexc("#c5cedd"), 2)
            line(ctx, [(sx + 36, ry + 34), (sx + sw - 70, ry + 34)], hexc("#3f7fc4"), 10)
            for j in range(3):
                line(ctx, [(sx + 36, ry + 64 + j * 22), (sx + sw - 50 - 30 * j, ry + 64 + j * 22)], hexc("#d5dce8"), 8)
            if kk >= 1:
                ink = hexc("#e0b13e")
                circle(ctx, sx + sw - 44, ry + 34, 14); ctx.set_source_rgba(*ink); ctx.fill()
    elif mode == "plan":
        app_bar(ctx, sx, sy, sw, "明日の予定", hexc("#3f7fc4"))
        rows = rows or []
        for i, (tm, tx) in enumerate(rows):
            ry = sy + 80 + i * 96
            line(ctx, [(sx + 16, ry + 84), (sx + sw - 16, ry + 84)], hexc("#d5dce8"), 2)
            draw_text(ctx, tm, sx + 28, ry + 42, 22, hexc("#5b6b88"), "K", anchor="l")
            kk = clamp(n - i)
            if kk > 0:
                rrect(ctx, sx + 110, ry + 12, (sw - 130) * ease_out(kk), 60, 12); ctx.set_source_rgba(*hexc("#cfe3fb")); ctx.fill()
                draw_text(ctx, tx, sx + 126, ry + 42, 24, hexc("#1d2a40"), "K", anchor="l", alpha=kk)
    ctx.restore()
    if notif > 0:
        kk = ease_out(clamp(notif))
        ny = sy + 12 - (1 - kk) * 100
        rrect(ctx, sx + 10, ny, sw - 20, 84, 16); fill_stroke(ctx, hexc("#ffffff"), hexc("#5b6b88"), 2)
        circle(ctx, sx + 46, ny + 42, 18); fill_stroke(ctx, hexc("#4fa37a"), INK, 2)
        draw_text(ctx, notif_text, sx + 76, ny + 42, 22, hexc("#1d2a40"), "B", anchor="l")
    if tap:
        tx, ty, kk = tap
        if kk > 0:
            circle(ctx, tx, ty, 18 + 22 * kk); ctx.set_source_rgba(0.25, 0.5, 0.77, 0.45 * (1 - kk)); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


# ----------------------------------------------------------------------------- answer-sheet close-ups (screen)
def heavy_sheet(ctx, x, y, w, h, k=1.0, filled=0.0, blanks=0.0, t=0.0, title="38〜40問目"):
    """38-40: long text + figure problems with answer boxes. filled: 0..3 boxes written; blanks: red-outline empty boxes."""
    if k <= 0:
        return
    ctx.save(); ctx.translate(0, (1 - ease_out(k)) * 40); ctx.push_group()
    rrect(ctx, x + 8, y + 10, w, h, 14); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    rrect(ctx, x, y, w, h, 14); fill_stroke(ctx, PAPER, INK, 4)
    draw_text(ctx, title, x + 30, y + 40, 26, hexc("#2c3d5a"), "K", anchor="l")
    rh = (h - 80) / 3
    for i in range(3):
        ry = y + 70 + i * rh
        draw_text(ctx, f"{38 + i}.", x + 30, ry + 26, 24, hexc("#2c3d5a"), "K", anchor="l")
        for j in range(4):
            line(ctx, [(x + 80, ry + 22 + j * 22), (x + w * 0.56 - (40 if j == 3 else 0), ry + 22 + j * 22)], hexc("#a9b3c6"), 6)
        fx = x + w * 0.6
        rrect(ctx, fx, ry + 6, w * 0.17, rh - 26, 8); fill_stroke(ctx, hexc("#ffffff"), hexc("#7d8798"), 2)
        for b in range(4):
            bh = [30, 52, 22, 42][(b + i) % 4] * (rh - 40) / 80
            ctx.rectangle(fx + 14 + b * (w * 0.17 - 28) / 4, ry + rh - 26 - bh, (w * 0.17 - 28) / 4 - 6, bh)
            ctx.set_source_rgba(*hexc("#7cc4ff")); ctx.fill()
        bx = x + w * 0.81
        rrect(ctx, bx, ry + rh / 2 - 34, w * 0.15, 56, 8)
        fk = clamp(filled - i)
        if fk > 0:
            fill_stroke(ctx, hexc("#ffffff"), hexc("#2c3d5a"), 3)
            ctx.save(); rrect(ctx, bx, ry + rh / 2 - 34, (w * 0.15) * fk, 56, 8); ctx.clip()
            draw_text(ctx, ("7.5", "B", "12")[i], bx + w * 0.075, ry + rh / 2 - 6, 30, hexc("#1d3f7a"), "K")
            ctx.restore()
        elif blanks > 0:
            ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve()
            ctx.set_source_rgba(*RED[:3], clamp(blanks)); ctx.set_line_width(5); ctx.stroke()
        else:
            fill_stroke(ctx, hexc("#ffffff"), hexc("#7d8798"), 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def answer_row(ctx, x, y, w, k, num="26", digits="48", wk=1.0):
    """single answer field close-up: only the written number (no ○×)."""
    if k <= 0:
        return
    ctx.save(); ctx.push_group()
    rrect(ctx, x, y, w, 300, 14); fill_stroke(ctx, PAPER, INK, 4)
    draw_text(ctx, f"{num}.", x + 34, y + 50, 30, hexc("#2c3d5a"), "K", anchor="l")
    for j in range(3):
        line(ctx, [(x + 100, y + 44 + j * 28), (x + w - 60 - 80 * (j == 2), y + 44 + j * 28)], hexc("#a9b3c6"), 7)
    draw_text(ctx, "答え", x + 34, y + 210, 28, hexc("#2c3d5a"), "K", anchor="l")
    rrect(ctx, x + 120, y + 170, 260, 84, 10); fill_stroke(ctx, hexc("#ffffff"), hexc("#2c3d5a"), 3)
    ctx.save(); ctx.rectangle(x + 120, y + 170, 260 * clamp(wk), 84); ctx.clip()
    draw_text(ctx, digits, x + 250, y + 213, 48, hexc("#1d3f7a"), "K")
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def timer_close(E, ctx, seg, t, remain=15.0, ring=0.0, s=1.0, label_text=None, bg=True):
    """kitchen-timer close-up over a dimmed classroom."""
    if bg:
        D = desk(takuya__phone="up")
        wide(E, ctx, seg, t, D, tod="day", clock=15.0, poses=talk_poses(seg, t), timer=dict(a=0.0))
        dim(ctx, 0.55)
    radial_glow(ctx, 960, 470, 420, hexc("#ffe7a8"), 0.25 + 0.2 * ring)
    kitchen_timer(ctx, 960, 690, r=190 * s, remain=remain, ring=ring, t=t, label=label_text)


# ============================================================================ cuts
CUT_FN = {}
SFX = {}


def cut(cid_):
    def deco(fn):
        CUT_FN[cid_] = fn
        return fn
    return deco


def sfx_at(cut_id, *items):
    """items: (line_index | None, 'a'|'b'|abs_seconds, offset, name, gain)"""
    SFX[cut_id] = list(items)


# ----------------------------------------------------------------------------- 導入
@cut("s0_c01")
def _(E, ctx, seg, t):
    t_go = seg.L(2, "a")
    D = desk(takuya__phone="up", takuya__glow=1.0 if t > seg.L(3, "a") else 0.0, miho__phone="down")
    if t < t_go - 0.25:
        # timer close-up: rings, then 先輩 resets it to 15:00
        ring = pulse(t, 0.0, 1.6)
        remain = 0.0 if t < 1.6 else 15.0
        timer_close(E, ctx, seg, t, remain=remain, ring=ring)
        label(ctx, "前半 20問　終了", 960, 236, 40, TEXT, kin(t, 0.4))
        senpai(ctx, seg, t, x=1600, y=1010, s=1.05, side=1)
        return
    # quick moves to the four seats, then wide
    tl = t - t_go
    keys = [(seg.L(2, "a") - 0.2, seg.L(2, "a") + 0.35, focus_cam("takuya", z=1.9, sx=720)),
            (seg.L(4, "a") - 0.35, seg.L(4, "a") + 0.1, focus_cam("akira", z=1.9, sx=960)),
            (seg.L(6, "a") - 0.35, seg.L(6, "a") + 0.1, focus_cam("ryo", z=1.9, sx=1050)),
            (seg.L(8, "a") - 0.35, seg.L(8, "a") + 0.1, focus_cam("miho", z=1.6, sx=760)),
            (seg.L(9, "a") - 0.4, seg.L(9, "a") + 0.6, CAM_FULL)]
    cam = cam_path(t, keys, start=focus_cam("takuya", z=1.9, sx=720))
    ps = talk_poses(seg, t)
    tk = ps["takuya"]
    if t > seg.L(3, "a") - 0.2:
        pose_phone(tk); tk["expr"] = "happy"
    sig(ps, "akira", t, seg.L(4, "a"))
    a = ps["akira"]; a["expr"] = "determined"
    if t > seg.L(5, "a"):
        pose_write(a, t, 1.3)
    sig(ps, "ryo", t, seg.L(6, "a"))
    r = ps["ryo"]
    if t > seg.L(7, "a") - 0.4:
        pose_phone(r); r["expr"] = "focus"
    m = ps["miho"]
    t_flip, t_walk = seg.L(8, "a") + 0.3, seg.L(8, "a") + 2.2
    sig(ps, "miho", t, seg.L(8, "a") - 0.6, 1.0)
    if t > t_flip - 0.4 and t < t_walk:
        m["hr"] = (130, -10); m["look"] = (6, 8)
    D["miho"]["phone"] = "down"
    walk = ease(lin(t, t_walk, t_walk + 1.6))
    m["alpha"] = 1 - walk; m["turn"] = 0.6 * walk
    D["akira"]["flip"] = clamp((t - seg.L(5, "a")) / 0.6) * (1 - lin(t, seg.L(5, "a") + 0.8, seg.L(5, "a") + 1.0))

    def bx(cx):
        if walk > 0:
            back_view(cx, "miho", lerp(SEAT_X["miho"] + 40, 1330, walk), 610, 0.8, t, alpha=walk)

    def top(cx):
        if t > seg.L(3, "a") - 0.2:
            hand_phone(cx, SEAT_X["takuya"], DESK_Y - 132, s=0.9, glow=1.0)
        if t > seg.L(7, "a") - 0.4:
            hand_phone(cx, SEAT_X["ryo"], DESK_Y - 132, s=0.9, glow=1.0)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0, poses=ps, cam=cam, behind_x=bx, top=top, timer=dict(remain=15.0 - tl / 60))
    clock_chip(E, ctx, "15:00", kin(tl, 0.2))
    # unlock flash (takuya), search box (ryo)
    k = kin(t, seg.L(3, "a"), seg.L(4, "a"))
    if k > 0:
        x, y = world_to_screen(cam, SEAT_X["takuya"], DESK_Y - 132)
        draw_text(ctx, "ロック解除", x, y - 130, 30, GOLD, "K", alpha=k, stroke=4, stroke_col=INK)
    k = kin(t, seg.L(7, "a"), seg.L(8, "a") - 0.2)
    if k > 0:
        x, y = world_to_screen(cam, SEAT_X["ryo"], DESK_Y - 132)
        rrect(ctx, x - 230, y - 200, 460, 64, 32); ctx.set_source_rgba(1, 1, 1, 0.95 * k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
        typed = "後半　解き順　コツ"[: int(clamp((t - seg.L(7, "a")) / 1.2) * 9)]
        draw_text(ctx, "検索：" + typed, x - 205, y - 168, 26, NAVY_TXT, "B", anchor="l", alpha=k)
    for i, txt in enumerate(["同じ机", "同じテスト", "同じ15分"]):
        a0 = seg.L(9, "a") + i * 1.1
        q_chip(ctx, txt, 560 + i * 400, 250, kin(t, a0, seg.dur + 1), col=hexc("#2c3d5a"))


sfx_at("s0_c01", (None, 0.05, 0, "timer", -4), (None, 1.8, 0, "timer_set", -8), (2, "a", 0.2, "soft_pop", -9),
       (3, "a", 0.0, "switch", -8), (4, "a", 0.3, "tighten", -8), (5, "a", 0.2, "page", -8), (6, "a", 0.1, "tighten", -10),
       (8, "a", 0.3, "card", -6))


@cut("s0_c02")
def _(E, ctx, seg, t):
    D = desk(takuya__phone="up", takuya__label="後半")
    ps = talk_poses(seg, t)
    tk = ps["takuya"]
    stop = t > seg.L(2, "a") - 0.6
    pose_write(tk, t, 1.0, stop=stop)
    tk["expr"] = "happy" if t < seg.L(2, "a") else ("puzzled" if t < seg.L(3, "a") else "tired")
    if stop:
        tk["look"] = (0, 8); tk["tilt"] = -0.05
    for c in ("ryo", "akira", "miho"):
        pose_write(ps[c], t + ORDER.index(c), 0.9)
    cam = cam_path(t, [(seg.L(1, "a") - 0.5, seg.L(1, "a") + 0.8, focus_cam("takuya", z=1.75, sx=520))], start=two_cam("miho", "takuya", 1.35))
    wide(E, ctx, seg, t, D, tod="day", clock=hours("15:15"), poses=ps, cam=cam, glow={"takuya": 0.4})
    clock_chip(E, ctx, "15:15", kin(t, 0.2))
    senpai(ctx, seg, t, x=1700, y=1010, side=1)
    # 気分 / 頭のキレ (illustration of the narration, no data)
    kp = kin(t, seg.L(4, "a"))
    if kp > 0:
        x, y, w, h = insert_panel(ctx, kp, "休んだあと", box=(1000, 300, 840, 470))
        rows = [("だるさ", 1.0 - 0.7 * ease(lin(t, seg.L(4, "a") + 0.5, seg.L(4, "b"))), hexc("#8a96ab")),
                ("気分", 0.3 + 0.65 * ease(lin(t, seg.L(5, "a") + 0.5, seg.L(5, "b"))), ACCENT),
                ("頭のキレ", 0.3 + 0.08 * ease(lin(t, seg.L(6, "a") + 0.5, seg.L(6, "b"))), hexc("#7cc4ff"))]
        for i, (nm, v, col) in enumerate(rows):
            kk = kin(t, seg.L(4 + i, "a") + 0.2) * kp
            ry = y + 140 + i * 100
            label(ctx, nm, x + 50, ry, 32, TEXT, kk, anchor="l")
            rrect(ctx, x + 250, ry - 22, 520, 44, 22); ctx.set_source_rgba(1, 1, 1, 0.12 * kk); ctx.fill()
            rrect(ctx, x + 250, ry - 22, max(44, 520 * v), 44, 22); ctx.set_source_rgba(*col[:3], 0.95 * kk); ctx.fill()
            if i == 2 and kk > 0:
                draw_text(ctx, "？", x + 250 + 520 * v + 40, ry, 40, GOLD, "K", alpha=kin(t, seg.L(6, "a") + 1.0))
    statement(ctx, "「気分が戻る」と「解ける」は別物", kin(t, seg.L(7, "b") + 0.15), y=200)


sfx_at("s0_c02", (2, "a", -0.5, "thud", -9), (7, "b", 0.15, "ding", -7))


@cut("s0_c03")
def _(E, ctx, seg, t):
    D = desk(akira__blanks=3, takuya__phone="up", miho__label="後半")
    ps = talk_poses(seg, t, expr={"akira": "tired", "takuya": "happy", "ryo": "focus", "miho": "calm"})
    wide(E, ctx, seg, t, D, tod="evening", clock=17.0, poses=ps)
    clock_chip(E, ctx, "17:00", kin(t, 0.2))
    # four answer sheets, all different (no scores)
    for i, c in enumerate(ORDER):
        k = pop(t, seg.L(1, "a") + 0.6 + i * 0.35)
        if k <= 0:
            continue
        x = SEAT_X[c]; y = 250
        ctx.save(); ctx.translate(x, y); ctx.scale(min(1, k), min(1, k))
        rrect(ctx, -90, -110, 180, 230, 10); fill_stroke(ctx, PAPER, INK, 4)
        for j in range(6):
            yy = -80 + j * 34
            line(ctx, [(-70, yy), (20, yy)], hexc("#a9b3c6"), 5)
            rrect(ctx, 34, yy - 12, 40, 24, 4)
            blank = (c == "akira" and j >= 3) or (c == "takuya" and j in (2, 4))
            if blank:
                ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgba(*RED); ctx.set_line_width(3); ctx.stroke()
            else:
                ctx.set_source_rgba(*hexc("#2c3d5a")); ctx.fill()
        ctx.restore()
    kd = ease(lin(t, seg.L(2, "a") + 0.2, seg.L(2, "a") + 1.6))
    dim(ctx, 0.7 * kd)
    if kd > 0:
        draw_text(ctx, "本当の差が出たのは――翌朝", 960, 480, 64, TEXT, "K", alpha=kd, stroke=5, stroke_col=INK)


sfx_at("s0_c03", (1, "a", 0.6, "card", -8), (1, "a", 0.95, "card", -8), (1, "a", 1.3, "card", -8), (1, "a", 1.65, "card", -8),
       (2, "a", 0.3, "whoosh_low", -6))


# ----------------------------------------------------------------------------- 第1章 タクヤ
TIME_BAND = [("SNS", 2.0, hexc("#7a6fb0")), ("お店", 3.0, hexc("#3f7fc4")), ("カート", 3.0, hexc("#d9603b")), ("グループの返信", 4.0, hexc("#4fa37a"))]


def time_band(ctx, x, y, w, h, ks, k12, k5=1.0):
    """白紙の時間の帯: segments placed one at a time; 5-min dashed mark; '12分' at the right end."""
    frame_box(ctx, x - 30, y - 120, w + 60, h + 260, 1.0)
    total = sum(d for _, d, _ in TIME_BAND)
    xx = x
    for i, (nm, d, col) in enumerate(TIME_BAND):
        sw = w * d / total
        k = clamp(ks[i])
        if k > 0:
            rrect(ctx, xx + 3, y, (sw - 6) * ease_out(k), h, 14); ctx.set_source_rgba(*col[:3], 0.95); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
            draw_text(ctx, nm, xx + sw / 2, y + h / 2, 30 if len(nm) < 5 else 26, TEXT, "K", alpha=k)
        xx += sw
    x5 = x + w * 5 / total
    if k5 > 0:
        ctx.set_dash([10, 8]); line(ctx, [(x5, y - 50), (x5, y + h + 30)], (1, 1, 1, 0.8 * k5), 3); ctx.set_dash([])
        draw_text(ctx, "5分のつもり", x5, y - 76, 26, MUTED, "K", alpha=k5)
    if k12 > 0:
        line(ctx, [(x + w, y - 50), (x + w, y + h + 30)], ACCENT[:3] + (k12,), 5)
        draw_text(ctx, "12分", x + w, y + h + 80, 56, ACCENT, "K", alpha=k12)


def phone_state(seg, t):
    L = seg.L
    tap = None
    if t < L(6, "a"):
        return "sns", lin(t, L(6, "a") - 0.4, L(6, "a")), 0, "", None
    if t < L(7, "a"):
        return "sns", 1.0, 0, "", (1500, 680, lin(t, L(7, "a") - 0.6, L(7, "a")))
    if t < L(9, "a"):
        return "shop", lin(t, L(8, "a"), L(8, "b")), 0, "", None
    if t < L(11, "a") + 0.3:
        nk = lin(t, L(10, "a"), L(10, "a") + 0.3)
        return "cart", 1.0, nk, "", None
    if t < L(13, "a"):
        n = 1 + 3 * lin(t, L(12, "a"), L(12, "b"))
        typed = "まだ決めてない" if t < L(12, "a") + 0.8 else ""
        return "chat", n, 0, typed, None
    if t < L(16, "a"):
        return "sns", 1.0, 0, "", None
    return "cart", 1 + 2 * lin(t, L(16, "a") + 0.2, L(16, "a") + 1.4), 0, "", None


@cut("s1_c01")
def _(E, ctx, seg, t):
    L = seg.L
    t_phone = L(3, "a")
    t_up, t_back = L(13, "a"), L(15, "a")
    t_band0, t_band1 = L(16, "a") - 0.2, L(18, "b") + 0.3
    D = desk(takuya__phone="up" if t < t_phone else "none", takuya__glow=1.0)
    ps = talk_poses(seg, t)
    tk = ps["takuya"]
    tk["expr"] = "happy"
    holding = t > t_phone - 0.3 and t < L(18, "a") + 0.2
    if holding:
        pose_phone(tk)
    if L(13, "a") < t < L(15, "a"):
        tk["look"] = (-8, -2); tk["turn"] = -0.3
    for c in ("akira",):
        pose_write(ps[c], t, 1.4); ps[c]["expr"] = "determined"
    if t > L(2, "a"):
        pose_phone(ps["ryo"]); ps["ryo"]["expr"] = "focus"
    ps["miho"]["alpha"] = 0.0
    if t > L(18, "a") + 0.4:     # stretch + brim pull
        sig(ps, "takuya", t, L(19, "a"), 1.4)
        ks = ease(lin(t, L(19, "a") + 1.2, L(19, "a") + 2.0)) * (1 - ease(lin(t, L(20, "a"), L(20, "a") + 0.8)))
        if ks > 0:
            tk["hl"] = lerp2(REST["l"], (-110, -360), ks); tk["hr"] = lerp2(REST["r"], (110, -360), ks); tk["hl_shape"] = tk["hr_shape"] = "open"
        tk["expr"] = "happy"
    if L(0, "a") - 1 < t < L(2, "a") - 0.3:
        cam = CAM_FULL
    elif L(13, "a") - 0.2 < t < L(15, "a"):
        cam = cam_path(t, [(L(13, "a") - 0.2, L(13, "a") + 0.6, CAM_FULL)], start=focus_cam("takuya", 1.7, sx=520))
    else:
        cam = cam_path(t, [(L(1, "a"), L(2, "a"), focus_cam("takuya", 1.7, sx=520))])

    def bx(cx):
        back_view(cx, "miho", 1330, 610, 0.8, t)

    def top(cx):
        if holding:
            hand_phone(cx, SEAT_X["takuya"], DESK_Y - 132, s=0.9, glow=1.0)
        if t > L(2, "a"):
            hand_phone(cx, SEAT_X["ryo"], DESK_Y - 132, s=0.9, glow=1.0)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0 + (t / 60) / 60 * 12 / (seg.dur / 60), poses=ps, cam=cam, behind_x=bx, top=top,
         timer=dict(remain=max(0.0, 15.0 - t / seg.dur * 12.0)))
    clock_chip(E, ctx, "15:00", kin(t, 0.2, L(2, "a")))
    # big phone (screen) — SNS → shop → cart → chat
    kph = kin(t, L(4, "a") - 0.3) * (1 - lin(t, t_band0 - 0.3, t_band0)) * (1 - pulse(t, t_up - 0.3, t_back - 0.1))
    if kph > 0.01:
        mode, n, nk, typed, tap = phone_state(seg, t)
        phone_ui(ctx, 1260, 110, 480, 780, mode, t=t, alpha=kph, n=n, notif=nk, notif_text="明日なに着てく？", typed=typed, tap=tap)
    # time band
    kb = kin(t, t_band0, t_band1)
    if kb > 0:
        rrect(ctx, 60, 96, 1800, 764, 26); ctx.set_source_rgba(*PANEL[:3], 0.95 * kb); ctx.fill()
        ctx.push_group()
        draw_text(ctx, "タクヤの「5分だけ」", 110, 150, 36, TEXT, "K", anchor="l")
        ks = [lin(t, t_band0 + 0.3 + i * 0.6, t_band0 + 0.7 + i * 0.6) for i in range(4)]
        time_band(ctx, 260, 430, 1400, 110, ks, kin(t, L(17, "a") + 0.9), k5=kin(t, L(17, "a")))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kb)


sfx_at("s1_c01", (0, "a", 0.0, "timer_set", -8), (4, "a", -0.1, "soft_pop", -8), (6, "a", 0.0, "card", -8), (8, "a", 0.3, "card", -9),
       (8, "a", 1.2, "card", -9), (8, "b", -0.3, "pop", -7), (10, "a", 0.0, "vibe", -6), (12, "a", 0.3, "send", -8),
       (12, "a", 1.4, "vibe", -8), (12, "b", -0.3, "send", -8), (16, "a", 0.4, "pop", -7), (17, "a", 0.9, "ding", -6),
       (19, "a", 0.0, "tighten", -9))


def window_scene(ctx, t, tod="day", backs=(("miho", 960, 1.25),), sway=1.0, zoom=1.0, cloud_speed=6.0):
    """big classroom window (screen) with the tree; backs: [(cid, x, scale)] seen from behind at the bottom."""
    bg_grad(ctx, WALL2, BG)
    for i in range(6):
        ctx.rectangle(0, 140 + i * 160, W, 2); ctx.set_source_rgba(1, 1, 1, 0.03); ctx.fill()
    x, y, w, h = 210, 70, 1500, 640
    ctx.save(); ctx.translate(960, 400); ctx.scale(zoom, zoom); ctx.translate(-960, -400)
    window_view(ctx, x, y, w, h, t, tod, with_tree=True, tree_x=0.6, tree_s=0.5, frame=18)
    ctx.restore()
    ctx.rectangle(0, 760, W, 320); ctx.set_source_rgba(*shade(WALL1, 0.8)); ctx.fill()
    for cid, bx, s in backs:
        back_view(ctx, cid, bx, 1000 + 30 * s, s, t)


@cut("s1_c02")
def _(E, ctx, seg, t):
    window_scene(ctx, t, "day", backs=(("miho", 1020, 1.25),))
    # takuya POV: his glowing phone at the bottom right
    hand_phone(ctx, 1640, 1010, s=2.6, glow=1.0, rot=-0.2)
    clock_chip(E, ctx, "残り 3分", kin(t, 0.2), x=1680, y=150)
    k = kin(t, seg.L(2, "a"), seg.L(3, "a") + 0.2)
    if k > 0:
        bubble(ctx, "木。", 820, 470, 150, alpha=k, size=44, tail=(960, 560))


sfx_at("s1_c02", (2, "a", -0.05, "soft_pop", -10))


@cut("s1_c03")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none", takuya__label="後半")
    ps = talk_poses(seg, t)
    tk = ps["takuya"]
    stuck = L(4, "a") < t < L(10, "a") or L(14, "a") - 0.2 < t < L(16, "b")
    pose_write(tk, t, 0.5 if t > L(10, "a") else 0.9, stop=stuck)
    tk["expr"] = "focus" if t < L(5, "a") else "puzzled"
    if t > L(11, "a"):
        tk["expr"] = "neutral"
    # right hand drifting to the pocket
    for a0 in (L(14, "a") + 0.2, L(16, "a") - 1.2):
        kp = pulse(t, a0, a0 + 1.6) if a0 < t < a0 + 1.6 else 0
        if kp > 0:
            tk["hr"] = lerp2(tk["hr"], (96, 60), kp); tk["hr_shape"] = "open"
    m = ps["miho"]; pose_write(m, t + 1, 0.8)
    if L(6, "a") < t < L(7, "b"):
        m["look"] = (8, 6); m["turn"] = 0.25
    a = ps["akira"]; pose_write(a, t, 1.6); a["expr"] = "determined"
    pose_write(ps["ryo"], t + 2, 1.0)
    cam = cam_path(t, [(L(1, "a") - 0.3, L(1, "a") + 0.6, two_cam("miho", "takuya", 1.5)),
                       (L(18, "a") - 0.3, L(18, "a") + 0.9, two_cam("akira", "takuya", 1.15))], start=CAM_FULL)
    wide(E, ctx, seg, t, D, tod="day", clock=hours("15:15") + max(0, t - L(1, "a")) / seg.dur * 0.6, poses=ps, cam=cam,
         timer=dict(a=0.0))
    clock_chip(E, ctx, "15:15", kin(t, 0.2, L(2, "a")))
    senpai(ctx, seg, t, x=190, y=1010)
    x, y = world_to_screen(cam, SEAT_X["takuya"], DESK_Y - 420)
    q = "21問目" if t < L(10, "a") else ("22問目" if t < L(10, "a") + 1.3 else "23問目" if t < L(11, "a") else "26問目")
    q_chip(ctx, q, x, y, kin(t, L(1, "a")) * (1 - lin(t, L(18, "a") - 0.3, L(18, "a"))), col=shade(COL["takuya"], 0.7))
    # phone buzz in the pocket
    kb = pulse(t, L(4, "a") + 0.4, L(4, "a") + 1.6) if L(4, "a") + 0.4 < t < L(4, "a") + 1.6 else 0
    if kb > 0:
        px, py = world_to_screen(cam, SEAT_X["takuya"] + 95, DESK_Y + 80)
        for s_ in (-1, 1):
            for j in range(2):
                ctx.arc(px, py, 24 + j * 16, (0 if s_ > 0 else math.pi) - 0.6, (0 if s_ > 0 else math.pi) + 0.6)
                ctx.set_source_rgba(1, 0.9, 0.5, kb); ctx.set_line_width(4); ctx.stroke()
    # 3 minutes pass
    k3 = kin(t, L(7, "a"), L(8, "a") + 0.5)
    if k3 > 0:
        clock_chip(E, ctx, "15:15 → 15:18", k3, x=1640, y=262)
    # answer close-up: the number written in the 26 field (no ○×)
    ka = kin(t, L(11, "a") + 0.8, L(14, "a"))
    if ka > 0:
        rrect(ctx, 0, 0, W, H, 0); ctx.set_source_rgba(0.02, 0.03, 0.06, 0.45 * ka); ctx.fill()
        answer_row(ctx, 560, 300, 800, ka, num="26", digits="48", wk=lin(t, L(11, "a") + 2.0, L(11, "a") + 3.0))
    if t > L(18, "a"):
        x2, y2 = world_to_screen(cam, SEAT_X["akira"], DESK_Y - 60)
        for j in range(3):
            line(ctx, [(x2 + 70 + j * 12, y2 - 20 - j * 14), (x2 + 120 + j * 12, y2 - 30 - j * 14)], (1, 1, 1, 0.7), 4)


sfx_at("s1_c03", (0, "a", 0.0, "timer_set", -9), (4, "a", 0.4, "vibe", -7), (11, "a", 2.0, "write", -9), (18, "a", 0.3, "write", -10))


@cut("s1_c04")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="up", takuya__glow=0.4)
    t_sub = L(7, "a") - 0.4
    if t > t_sub:
        D["takuya"]["sheet"] = 1 - lin(t, t_sub, t_sub + 0.6)
    ps = talk_poses(seg, t, expr={"takuya": "happy", "akira": "tired", "ryo": "calm", "miho": "calm"})
    if L(5, "a") < t < L(6, "b"):
        ps["takuya"]["expr"] = "puzzled"; ps["takuya"]["sweat"] = 0.6
    cam = two_cam("miho", "takuya", 1.4)
    wide(E, ctx, seg, t, D, tod="evening", clock=17.0, poses=ps, cam=cam, timer=dict(a=0.0))
    clock_chip(E, ctx, "17:00", kin(t, 0.2))
    senpai(ctx, seg, t, x=190, y=1010, expr="calm")
    # sheet handed in face-down; a lifted corner shows the blanks on the last page
    k = kin(t, t_sub, seg.dur + 1)
    if k > 0:
        x, y, w, h = 640, 250, 640, 420
        ctx.save(); ctx.translate(0, (1 - k) * 60)
        rrect(ctx, x + 10, y + 12, w, h, 12); ctx.set_source_rgba(0, 0, 0, 0.35 * k); ctx.fill()
        rrect(ctx, x, y, w, h, 12); ctx.set_source_rgba(*shade(PAPER, 0.92)[:3], k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, "タクヤ", x + w - 40, y + 50, 30, hexc("#5b6b88"), "K", anchor="r", alpha=k)
        fl = pulse(t, t_sub + 0.9, t_sub + 2.6) if t_sub + 0.9 < t < t_sub + 2.6 else 0
        if fl > 0:
            cw = 300 * fl
            ctx.move_to(x + w, y + h - cw * 0.9); ctx.line_to(x + w, y + h); ctx.line_to(x + w - cw, y + h); ctx.close_path()
            ctx.set_source_rgba(*PAPER[:3], k); ctx.fill()
            for j in range(3):
                bx_, by_ = x + w - 60 - j * 64, y + h - 34
                if bx_ > x + w - cw + 10 and by_ > y + h - cw * 0.9 + (x + w - bx_) * 0.9 * 0.3:
                    rrect(ctx, bx_ - 22, by_ - 14, 44, 28, 4); ctx.set_source_rgba(1, 1, 1, k); ctx.fill_preserve()
                    ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(3); ctx.stroke()
            ctx.move_to(x + w, y + h - cw * 0.9); ctx.line_to(x + w - cw, y + h); ctx.line_to(x + w - cw * 0.55, y + h - cw * 0.62)
            ctx.close_path(); fill_stroke(ctx, shade(PAPER, 0.8), INK, 3)
        ctx.restore()


sfx_at("s1_c04", (0, "a", -0.3, "timer", -8), (7, "a", -0.3, "paper", -7), (7, "a", 0.6, "flutter", -10))


@cut("s1_c05")
def _(E, ctx, seg, t):
    D = desk(takuya__phone="up", takuya__glow=0.5)
    ps = talk_poses(seg, t, expr={"akira": "determined"})
    pose_write(ps["akira"], t, 1.6)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0, poses=ps, glow={"akira": 1.0})
    dim(ctx, 0.0)
    clock_chip(E, ctx, "15:00", kin(t, 0.4))
    x, y = SEAT_X["akira"], 250
    q_chip(ctx, "休憩 0秒", x, y, kin(t, 1.0), col=shade(COL["akira"], 0.7))


sfx_at("s1_c05", (0, "a", -0.2, "rewind", -8))


# ----------------------------------------------------------------------------- 第2章 アキラ
@cut("s2_c01")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="up", takuya__glow=1.0)
    ps = talk_poses(seg, t)
    a = ps["akira"]; a["expr"] = "determined"
    sig(ps, "akira", t, L(2, "a") - 0.4)
    if t > L(2, "a") + 1.3:
        pose_write(a, t, 1.8)
    D["akira"]["flip"] = pulse(t, L(2, "a") + 1.0, L(2, "a") + 1.8) if L(2, "a") + 1.0 < t < L(2, "a") + 1.8 else 0
    back = t > L(7, "a") + 1.5
    for c in ("ryo", "takuya"):
        if not back:
            pose_phone(ps[c])
    ps["miho"]["alpha"] = 1.0 if back else 0.0
    cam = cam_path(t, [(L(1, "a") - 0.3, L(1, "a") + 0.5, focus_cam("akira", 1.8, sx=640))], start=CAM_FULL)

    def top(cx):
        if not back:
            for c in ("ryo", "takuya"):
                hand_phone(cx, SEAT_X[c], DESK_Y - 132, s=0.9, glow=1.0)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0 + t / seg.dur * 0.25, poses=ps, cam=cam, top=top, timer=dict(remain=15.0 - t / seg.dur * 15,
                                                                                                                ring=pulse(t, 0, 1.0)))
    clock_chip(E, ctx, "15:00" if t < L(7, "a") else "15:15", kin(t, 0.2))
    x, y = world_to_screen(cam, SEAT_X["akira"], DESK_Y - 430)
    for i in range(3):
        a0 = L(4, "a") + i * 0.75
        k = kin(t, a0, L(5, "b"))
        q_chip(ctx, f"{21 + i}問目", x + 260 + i * 0, y + 40 + i * 70, k, col=shade(COL["akira"], 0.7))
    q_chip(ctx, "26問目", x + 300, y + 60, kin(t, L(7, "a") + 1.5), col=shade(COL["akira"], 0.7))


sfx_at("s2_c01", (None, 0.05, 0, "timer", -6), (2, "a", -0.4, "tighten", -8), (2, "a", 1.0, "page", -8), (4, "a", 0.0, "pop", -9),
       (4, "a", 0.75, "pop", -9), (4, "a", 1.5, "pop", -9), (7, "a", 1.5, "pop", -8))


@cut("s2_c02")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none")
    ps = talk_poses(seg, t)
    a = ps["akira"]
    stopped = t > L(3, "a") + 0.8
    pose_write(a, t, 0.8, stop=stopped)
    a["expr"] = "focus" if t < L(2, "a") else "tired"
    if t > L(4, "a"):
        a["expr"] = "determined"
    a["sweat"] = lin(t, L(6, "a"), L(6, "b"))
    pat = L(5, "a") - 0.2
    if pat < t < pat + 2.2:
        ph = (t - pat) * 3.2
        a["hr"] = (34, HEAD_Y + 70 - 26 * abs(math.sin(ph * math.pi))); a["hr_shape"] = "open"
    stand = ease(lin(t, L(10, "a") + 0.4, L(10, "a") + 1.6))
    a["alpha"] = 1 - stand
    a["head_dy"] = -40 * stand
    for c in ("ryo", "miho", "takuya"):
        pose_write(ps[c], t + ORDER.index(c), 0.9)
    cam = cam_path(t, [(0.0, 0.8, focus_cam("akira", 1.75, sx=560))], start=focus_cam("akira", 1.6, sx=700))
    wide(E, ctx, seg, t, D, tod="day", clock=hours("16:10"), poses=ps, cam=cam, timer=dict(a=0.0))
    clock_chip(E, ctx, "16:10", kin(t, 0.2))
    x, y = world_to_screen(cam, SEAT_X["akira"], DESK_Y - 430)
    q_chip(ctx, "28問目", x + 300, y + 60, kin(t, L(0, "a") + 0.8, L(10, "a") + 1.0), col=shade(COL["akira"], 0.7))
    if a["sweat"] > 0.3:
        for j in range(3):
            line(ctx, [(x - 120 + j * 30, y + 30), (x - 112 + j * 30, y + 10)], (1, 0.55, 0.4, 0.8 * a["sweat"]), 5)
    senpai(ctx, seg, t, x=1720, y=1010, side=1, expr="calm")


sfx_at("s2_c02", (5, "a", -0.1, "thud", -9), (5, "a", 0.25, "thud", -10), (5, "a", 0.6, "thud", -10), (10, "a", 0.4, "whoosh_low", -10))


@cut("s2_c03")
def _(E, ctx, seg, t):
    L = seg.L
    hallway(ctx, t)
    p = default_pose(); p["expr"] = "happy" if t > L(0, "a") else "tired"
    ks = ease(lin(t, 0.1, 1.2)) * (1 - ease(lin(t, L(1, "b"), L(1, "b") + 0.6)))
    p["hl"] = lerp2(REST["l"], (-120, -380), ks); p["hr"] = lerp2(REST["r"], (120, -380), ks)
    p["hl_shape"] = p["hr_shape"] = "open"
    if t > L(1, "b") + 0.4:
        p["hr"] = (40, -150); p["hr_shape"] = "fist"; p["expr"] = "surprise" if t < L(2, "a") else "happy"
        if t > L(2, "a") + 0.6:
            p["hr"] = (110, -330); p["hl"] = (-60, -30)
    p["mouth"] = mouth(t) if talking(seg, t, "akira") else None
    bust(E, ctx, "akira", 960, 1040, 1.45, t, pose=p)
    if t > L(1, "b") + 0.4 and t < L(2, "a") + 0.6:
        # water bottle in the hand
        x, y = 960 + 40 * 1.45, 1040 - 150 * 1.45
        rrect(ctx, x - 18, y - 120, 36, 110, 10); fill_stroke(ctx, hexc("#9fd0ff"), INK, 4)
        rrect(ctx, x - 12, y - 136, 24, 18, 4); fill_stroke(ctx, hexc("#3f7fc4"), INK, 3)
    k = kin(t, L(2, "a") + 0.3)
    if k > 0:
        for i in range(6):
            ang = i / 6 * 2 * math.pi + t
            sparkle(ctx, 960 + math.cos(ang) * 420, 430 + math.sin(ang) * 220, 16, alpha=k)
    chip(E, ctx, "3分", kin(t, 0.4), x=1700, y=200, col=shade(COL["akira"], 0.7))


sfx_at("s2_c03", (0, "a", -0.6, "whoosh", -10), (1, "b", 0.4, "sip", -8), (2, "a", 0.3, "sparkle", -8))


@cut("s2_c04")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none")
    ps = talk_poses(seg, t)
    a = ps["akira"]
    heavy = t > L(3, "a")
    pose_write(a, t, 1.8 if not heavy else 0.6, stop=t > L(5, "a"))
    a["expr"] = "happy" if t < L(2, "a") else ("focus" if t < L(5, "a") else "tired")
    if t > L(8, "a"):
        a["expr"] = "puzzled"
    for c in ("ryo", "miho", "takuya"):
        pose_write(ps[c], t + ORDER.index(c), 0.9)
    D["akira"]["blanks"] = 3 if t > L(8, "a") else 0
    cam = focus_cam("akira", 1.7, sx=560)
    clk = hours("16:15") + (t / L(6, "a")) * 0.7 if t < L(6, "a") else 17.0
    wide(E, ctx, seg, t, D, tod="day" if t < L(6, "a") else "evening", clock=min(17.0, clk), poses=ps, cam=cam, timer=dict(a=0.0))
    x, y = world_to_screen(cam, SEAT_X["akira"], DESK_Y - 430)
    if t < L(2, "a"):
        q = "28問目" if t < L(0, "a") + 2.0 else ("29問目" if t < L(0, "a") + 3.2 else "30問目")
        q_chip(ctx, q, x + 300, y + 60, kin(t, 0.3), col=shade(COL["akira"], 0.7))
    else:
        q_chip(ctx, "38問目", x + 300, y + 60, kin(t, L(2, "a"), L(6, "a")), col=shade(COL["akira"], 0.7))
    # insert: the heavy problems 38-40
    kh = kin(t, L(3, "a") + 0.6, L(6, "a") - 0.2)
    if kh > 0:
        heavy_sheet(ctx, 980, 150, 820, 640, kh, filled=0, t=t)
    # insert: the clock 16:58 → 17:00
    kc = kin(t, L(6, "a") - 0.2, L(7, "a") + 0.3)
    if kc > 0:
        hh = hours("16:58") + lin(t, L(6, "a"), L(6, "a") + 1.2) * (2 / 60)
        ctx.save(); circle(ctx, 1380, 470, 250); ctx.set_source_rgba(*hexc("#f4f6fa")[:3], kc); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], kc); ctx.set_line_width(8); ctx.stroke(); ctx.restore()
        ctx.push_group()
        from room import clock_face
        clock_face(ctx, 1380, 470, 236)
        clock_hands(ctx, 1380, 470, 236, hh)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kc)
        draw_text(ctx, "16:58" if hh < 16.995 else "17:00", 1380, 780, 44, TEXT, "K", alpha=kc, stroke=4, stroke_col=INK)
    kb = kin(t, L(8, "a") - 0.2)
    if kb > 0:
        heavy_sheet(ctx, 980, 150, 820, 640, kb, filled=0, blanks=1.0, t=t)
        label(ctx, "空欄　3つ", 1390, 830, 40, hexc("#ff8f70"), kb)
    senpai(ctx, seg, t, x=1720, y=1010, side=1)


sfx_at("s2_c04", (0, "a", 0.5, "write", -10), (3, "a", 0.6, "paper", -9), (6, "a", -0.2, "clock_tick", -6), (6, "a", 1.2, "timer", -7),
       (8, "a", -0.2, "fade_down", -9))


@cut("s2_c05")
def _(E, ctx, seg, t):
    L = seg.L
    panel(ctx, 1.0, "作業の合間の、10分未満の小さな休憩", tag="データ①")
    fx, fy, fw, fh = 140, 180, 1640, 560
    frame_box(ctx, fx, fy, fw, fh, kin(t, 0.3))
    k0 = kin(t, L(2, "b") + 0.15)
    if k0 > 0:
        rrect(ctx, fx + 40, fy + 30, 520, 76, 38); ctx.set_source_rgba(*shade(ACCENT, 0.5)[:3], k0); ctx.fill_preserve()
        ctx.set_source_rgba(*ACCENT[:3], k0); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, "19文献・2,335名", fx + 300, fy + 68, 40, TEXT, "K", alpha=k0)
    rows = [("活力", "9件・913名", "はっきり上がった", 1, 3), ("疲労", "9件・803名", "はっきり減った", -1, 4),
            ("成績", "15件・1,132名", "差がはっきりしない", 0, 5)]
    for i, (nm, n, res, d, li) in enumerate(rows):
        k = kin(t, L(li, "b") + 0.15)
        if k <= 0:
            continue
        ry = fy + 170 + i * 120
        ctx.save(); ctx.translate((1 - k) * 40, 0)
        rrect(ctx, fx + 40, ry, fw - 80, 96, 18); ctx.set_source_rgba(1, 1, 1, 0.06 * k); ctx.fill()
        draw_text(ctx, nm, fx + 90, ry + 48, 44, ACCENT if d else MUTED, "K", anchor="l", alpha=k)
        draw_text(ctx, n, fx + 290, ry + 48, 34, TEXT, "B", anchor="l", alpha=k)
        draw_text(ctx, res, fx + 660, ry + 48, 40, TEXT if d else MUTED, "K", anchor="l", alpha=k)
        ax = fx + fw - 170
        if d:
            arrow(ctx, ax, ry + 48 + 30 * d, ax, ry + 48 - 30 * d, ACCENT, alpha=k, lw=10, head=26)
        else:
            line(ctx, [(ax - 40, ry + 48), (ax + 40, ry + 48)], MUTED[:3] + (k,), 8)
            draw_text(ctx, "？", ax + 70, ry + 48, 40, MUTED, "K", alpha=k)
        ctx.restore()
    kn = kin(t, L(6, "b") + 0.1)
    label(ctx, "差が出たのは、頭をあまり使わない作業だけ", fx + 700, fy + 520, 28, MUTED, kn, anchor="l", weight="B")
    kl = kin(t, L(7, "b") + 0.1)
    if kl > 0:
        draw_text(ctx, "休憩が長いほど、成績への効き目は大きくなる傾向", fx + 60, fy + 580 - 60 - 52, 28, MUTED, "B", anchor="l", alpha=kl)
    statement(ctx, "重い作業のあとは、10分を超えて休む", kin(t, L(9, "b") + 0.15), y=812, size=44)
    if t > L(10, "a") - 0.4:
        p = default_pose(); p["expr"] = "puzzled"
        bust(E, ctx, "akira", 1660, 1060, 0.85, t, pose=p, k=kin(t, L(10, "a") - 0.4), talk=talking(seg, t, "akira"))
    cite(ctx, CITE["s2_c05"])


sfx_at("s2_c05", (2, "b", 0.15, "pop", -8), (3, "b", 0.15, "pop", -8), (4, "b", 0.15, "pop", -8), (5, "b", 0.15, "pop", -8),
       (9, "b", 0.15, "ding", -7))


# ----------------------------------------------------------------------------- 先輩の机: 二枚の答案 + データ②
def teacher_desk(E, ctx, seg, t, k_sheets=1.0, labels=0.0, glow_eq=0.0, poses=None):
    """screen-space: dimmed classroom, a desk top with two answer sheets; アキラ left, タクヤ right, 先輩 centre."""
    D = desk(takuya__phone="down")
    wide(E, ctx, seg, t, D, tod="evening", clock=17.1, poses=talk_poses(seg, t), timer=dict(a=0.0))
    dim(ctx, 0.55)
    ps = poses or {}
    senpai(ctx, seg, t, x=960, y=760, s=0.95, always=True, expr=ps.get("senpai", "calm"))
    ctx.move_to(120, 700); ctx.line_to(1800, 700); ctx.line_to(1920, 1080); ctx.line_to(0, 1080); ctx.close_path()
    fill_stroke(ctx, WOOD_TOP, INK, 5)
    for i, (cid, x) in enumerate((("akira", 640), ("takuya", 1280))):
        k = k_sheets
        ctx.save(); ctx.translate(x, 800 + (1 - k) * 40); ctx.rotate((-0.04, 0.05)[i])
        rrect(ctx, -170, -110, 340, 230, 10); ctx.set_source_rgba(*PAPER[:3], k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, ("アキラ", "タクヤ")[i] + "　後半", -150, -84, 24, hexc("#2c3d5a"), "K", anchor="l", alpha=k)
        for j in range(5):
            yy = -46 + j * 34
            line(ctx, [(-150, yy), (60, yy)], hexc("#a9b3c6")[:3] + (k,), 5)
            rrect(ctx, 86, yy - 12, 54, 24, 4)
            blank = j >= 2
            if blank:
                ctx.set_source_rgba(1, 1, 1, k); ctx.fill_preserve(); ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(3); ctx.stroke()
            else:
                ctx.set_source_rgba(*hexc("#2c3d5a")[:3], k); ctx.fill()
        ctx.restore()
        if labels > 0:
            tx = ("休憩なし", "スマホで12分")[i]
            chip(E, ctx, tx, labels, x=x, y=620, col=shade(COL[cid], 0.7), size=34)
    if glow_eq > 0:
        draw_text(ctx, "≒", 960, 820, 120, GOLD, "K", alpha=glow_eq, stroke=6, stroke_col=INK)


def letter_tiles(ctx, x, y, k, morph):
    src, dst = "かいす", "すいか"
    for i in range(3):
        ch = src[i]
        j = dst.index(ch)
        xx = lerp(x + i * 96, x + j * 96, ease(morph))
        rrect(ctx, xx - 40, y - 40, 80, 80, 12); ctx.set_source_rgba(*PAPER[:3], k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, ch, xx, y, 46, NAVY_TXT, "K", alpha=k)


def group_card(ctx, x, y, w, h, k, name, icon, col, sink=0.0):
    if k <= 0:
        return
    c = mix(col, hexc("#3a4458"), sink)
    ctx.save(); ctx.translate(0, (1 - ease_out(k)) * 30)
    rrect(ctx, x, y, w, h, 18); ctx.set_source_rgba(*shade(c, 0.45)[:3], k); ctx.fill_preserve()
    ctx.set_source_rgba(*c[:3], k); ctx.set_line_width(4); ctx.stroke()
    ix, iy = x + w / 2, y + h * 0.42
    ctx.push_group()
    if icon == "phone":
        rrect(ctx, ix - 28, iy - 50, 56, 100, 10); fill_stroke(ctx, hexc("#20242d"), INK, 4)
        rrect(ctx, ix - 22, iy - 42, 44, 82, 6); ctx.set_source_rgba(*hexc("#9fd0ff")); ctx.fill()
    elif icon == "paper":
        rrect(ctx, ix - 44, iy - 52, 88, 104, 6); fill_stroke(ctx, PAPER, INK, 4)
        for j in range(4):
            line(ctx, [(ix - 30, iy - 30 + j * 20), (ix + 30, iy - 30 + j * 20)], hexc("#a9b3c6"), 5)
    elif icon == "pc":
        rrect(ctx, ix - 62, iy - 46, 124, 80, 8); fill_stroke(ctx, hexc("#2c3d5a"), INK, 4)
        rrect(ctx, ix - 52, iy - 38, 104, 64, 4); ctx.set_source_rgba(*hexc("#9fd0ff")); ctx.fill()
        rrect(ctx, ix - 80, iy + 34, 160, 16, 4); fill_stroke(ctx, hexc("#8a96ab"), INK, 3)
    else:   # no break
        circle(ctx, ix, iy, 46); ctx.set_source_rgba(1, 1, 1, 0.1); ctx.fill()
        line(ctx, [(ix - 30, iy), (ix + 30, iy)], TEXT, 8)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k * (1 - 0.55 * sink))
    draw_text(ctx, name, ix, y + h - 34, 28, TEXT if sink < 0.5 else MUTED, "K", alpha=k)
    ctx.restore()


@cut("s2_c06")
def _(E, ctx, seg, t):
    L = seg.L
    t_dia, t_back = L(4, "a") - 0.4, L(16, "a") - 0.3
    if t < t_dia or t > t_back:
        ps = {}
        teacher_desk(E, ctx, seg, t, k_sheets=kin(t, L(2, "a") + 0.2), labels=kin(t, L(3, "a") + 0.3) if t < t_dia else 1.0,
                     glow_eq=kin(t, t_back + 0.4) if t > t_back else 0.0)
        pa = default_pose(); pa["expr"] = "puzzled" if t < t_back else "calm"
        pt = default_pose(); pt["expr"] = "surprise" if t < L(2, "a") else ("worried" if t > t_back else "neutral")
        if t > L(20, "b") - 0.2 or t > seg.dur - 2.2:
            kk = lin(t, seg.dur - 2.2, seg.dur - 0.4)
            signature("takuya", pt, kk); signature("akira", pa, kk)
        if t > L(20, "a") - 0.1:
            pt["expr"] = "determined"
        bust(E, ctx, "akira", 230, 1080, 0.95, t, pose=pa, talk=talking(seg, t, "akira"))
        bust(E, ctx, "takuya", 1690, 1080, 0.95, t, pose=pt, talk=talking(seg, t, "takuya"))
        return
    panel(ctx, 1.0, "スマホで休むと、どうなる？", tag="データ②")
    fx, fy, fw, fh = 140, 170, 1640, 610
    frame_box(ctx, fx, fy, fw, fh, kin(t, t_dia))
    phase2 = t > L(11, "a") - 0.3
    if not phase2:
        # setup cards placed one at a time
        for i, tx in enumerate(["大学生414名", "4つのグループ", "20問の言葉のパズル"]):
            k = pop(t, L(4, "a") + 0.6 + i * 1.3)
            if k > 0:
                big_sticky(ctx, fx + 260 + i * 560, fy + 90, tx, PAPER, alpha=min(1, k), w=420, h=90, size=38, rot=(-0.02, 0.015, -0.01)[i])
        kt = kin(t, L(5, "a"), L(6, "a") + 0.2)
        if kt > 0:
            letter_tiles(ctx, fx + 540, fy + 260, kt, lin(t, L(5, "a") + 1.0, L(5, "a") + 2.2))
            draw_text(ctx, "→ 単語に並べ替える", fx + 900, fy + 260, 32, MUTED, "K", anchor="l", alpha=kt)
        ks = kin(t, L(6, "a") + 0.2, L(8, "a"))
        if ks > 0:
            rrect(ctx, fx + 420, fy + 200, 800, 150, 18); ctx.set_source_rgba(1, 1, 1, 0.06 * ks); ctx.fill()
            draw_text(ctx, "休憩中の課題：買い物", fx + 820, fy + 240, 36, ACCENT, "K", alpha=ks)
            draw_text(ctx, "架空のリストから予算内で3品＋理由", fx + 820, fy + 300, 32, TEXT, "B", alpha=kin(t, L(7, "a") + 0.3, L(8, "a")))
        groups = [("スマホ", "phone", COL["takuya"]), ("紙のチラシ", "paper", hexc("#a9b3c6")), ("パソコン", "pc", hexc("#7cc4ff")),
                  ("休憩なし", "none", COL["akira"])]
        for i, (nm, ic, col) in enumerate(groups):
            a0 = L(8, "a") + 0.3 + i * 1.2 if i < 3 else L(9, "a") + 0.3
            group_card(ctx, fx + 110 + i * 370, fy + 220, 320, 300, kin(t, a0), nm, ic, col)
        if t > L(10, "a") - 0.3:
            p = default_pose(); p["expr"] = "surprise"
            bust(E, ctx, "takuya", 1660, 1070, 0.8, t, pose=p, k=kin(t, L(10, "a") - 0.3, L(11, "a") - 0.3), talk=talking(seg, t, "takuya"))
    else:
        # results: スマホ休憩 vs 紙・パソコン休憩（合算）
        bx, by = fx + 120, fy + 120
        draw_text(ctx, "後半のパズル", bx, by - 50, 34, TEXT, "K", anchor="l", alpha=kin(t, L(11, "a") - 0.3))
        rows = [("後半にかかった時間", 1.19, "19%長い", L(11, "a") + 1.5), ("正解数", 0.78, "22%少ない", L(12, "a") + 0.3)]
        for i, (nm, v, res, a0) in enumerate(rows):
            ry = by + 40 + i * 200
            k = kin(t, a0 - 0.6)
            label(ctx, nm, bx, ry, 30, MUTED, k, anchor="l", weight="B")
            base = 620
            for j, (gn, gv, col) in enumerate((("紙・パソコン休憩（合算）", 1.0, hexc("#7cc4ff")), ("スマホ休憩", v, COL["takuya"]))):
                kk = ease(lin(t, a0 + j * 0.5, a0 + j * 0.5 + 0.8))
                yy = ry + 46 + j * 62
                draw_text(ctx, gn, bx, yy, 26, TEXT, "B", anchor="l", alpha=k)
                rrect(ctx, bx + 360, yy - 20, max(30, base * gv * kk), 40, 10); ctx.set_source_rgba(*col[:3], 0.95 * k); ctx.fill()
            kr = kin(t, a0 + 1.4) * (1 - ease(lin(t, L(14, "a"), L(14, "a") + 0.6)))
            draw_text(ctx, res, bx + 360 + base * 1.19 + 60, ry + 76, 46, ACCENT, "K", anchor="l", alpha=kr)
        # 休憩なし band slides in alongside スマホ休憩
        ks = ease(lin(t, L(14, "a") + 0.2, L(14, "a") + 1.4))
        if ks > 0:
            x0 = fx + fw - 470 + (1 - ks) * 600
            for j, (gn, col) in enumerate((("スマホ休憩", COL["takuya"]), ("休憩なし", COL["akira"]))):
                rrect(ctx, x0, fy + 140 + j * 120, 380, 90, 18); ctx.set_source_rgba(*shade(col, 0.5)[:3], ks); ctx.fill_preserve()
                ctx.set_source_rgba(*col[:3], ks); ctx.set_line_width(4); ctx.stroke()
                draw_text(ctx, gn, x0 + 190, fy + 185 + j * 120, 34, TEXT, "K", alpha=ks)
            draw_text(ctx, "ほぼ同じ", x0 + 190, fy + 410, 44, ACCENT, "K", alpha=kin(t, L(15, "a")))
        kn = kin(t, L(13, "b") + 0.1)
        label(ctx, "スマホでやったのは、ただの買い物リスト", fx + fw - 280, fy + 480, 26, MUTED, kin(t, L(14, "a")), weight="B")
        k13 = kin(t, L(12, "b") + 0.15)
        if k13 > 0:
            statement(ctx, "スマホ休憩 vs 紙・パソコン休憩：時間19%長い／正答数22%少ない", k13, y=745, size=32)
    cite(ctx, CITE["s2_c06"])


sfx_at("s2_c06", (2, "a", 0.2, "paper", -7), (4, "a", 0.6, "pop", -9), (4, "a", 1.9, "pop", -9), (4, "a", 3.2, "pop", -9),
       (5, "a", 1.0, "card", -9), (8, "a", 0.3, "pop", -10), (8, "a", 1.5, "pop", -10), (8, "a", 2.7, "pop", -10), (9, "a", 0.3, "pop", -9),
       (11, "a", 1.5, "pop", -9), (12, "a", 0.3, "pop", -9), (14, "a", 0.2, "whoosh", -9), (20, "b", 0.1, "tighten", -9))


@cut("s2_c07")
def _(E, ctx, seg, t):
    D = desk(takuya__phone="down", akira__blanks=3)
    ps = talk_poses(seg, t, expr={"akira": "puzzled", "takuya": "worried", "ryo": "calm", "miho": "calm"})
    gl = {"akira": 0.5 * (1 - lin(t, seg.L(1, "a"), seg.L(1, "a") + 0.6)), "takuya": 0.5 * (1 - lin(t, seg.L(1, "a"), seg.L(1, "a") + 0.6)),
          "ryo": kin(t, seg.L(1, "a") + 0.4)}
    cam = cam_path(t, [(seg.L(2, "a") - 0.2, seg.L(2, "a") + 1.2, focus_cam("ryo", 1.5, sx=760))])
    wide(E, ctx, seg, t, D, tod="evening", clock=17.1, poses=ps, glow=gl, cam=cam)
    k = kin(t, seg.L(2, "a") + 0.3)
    if k > 0:
        x, y = world_to_screen(cam, SEAT_X["ryo"], DESK_Y - 430)
        q_chip(ctx, "迷いのない答案", x + 380, y + 120, k, col=shade(COL["ryo"], 0.7))


sfx_at("s2_c07", (1, "a", 0.4, "chime_soft", -9))


# ----------------------------------------------------------------------------- 第3章 リョウ
def flow_boxes(ctx, x, y, k_list, labels=("計算", "文章題", "図"), w=220, gap=110, col=ACCENT, size=36):
    for i, tx in enumerate(labels):
        k = clamp(k_list[i])
        if k <= 0:
            continue
        bx = x + i * (w + gap)
        ctx.save(); ctx.translate(bx + w / 2, y); s = back_out(k); ctx.scale(min(1.1, s), min(1.1, s))
        rrect(ctx, -w / 2, -48, w, 96, 16); ctx.set_source_rgba(*shade(col, 0.45)[:3], 1); ctx.fill_preserve()
        ctx.set_source_rgba(*col[:3], 1); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, tx, 0, 0, size, TEXT, "K")
        ctx.restore()
        if i > 0 and k > 0.5:
            arrow(ctx, bx - gap + 14, y, bx - 14, y, TEXT, alpha=clamp((k - 0.5) * 2), lw=6, head=20)


@cut("s3_c01")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none")
    ps = talk_poses(seg, t)
    r = ps["ryo"]; r["expr"] = "focus"
    sig(ps, "ryo", t, L(2, "a") - 0.4)
    use_phone = L(2, "a") + 0.8 < t < L(10, "a") and not (L(3, "a") + 0.5 < t < L(5, "b"))
    if use_phone:
        pose_phone(r)
    elif L(3, "a") + 0.5 < t < L(5, "b"):
        pose_write(r, t, 1.4)
    pose_phone(ps["takuya"]); ps["takuya"]["expr"] = "happy"
    pose_write(ps["akira"], t, 1.6)
    ps["miho"]["alpha"] = 0.0
    if t > L(10, "a"):
        r["look"] = (6, -2)
    cam = cam_path(t, [(L(0, "a"), L(1, "a"), focus_cam("ryo", 1.75, sx=540)),
                       (L(10, "a") - 0.2, L(10, "a") + 0.8, CAM_FULL), (L(11, "a"), L(11, "a") + 1.0, focus_cam("ryo", 1.6, sx=600))])

    def bx(cx):
        back_view(cx, "miho", 1330, 610, 0.8, t)

    def top(cx):
        if use_phone:
            hand_phone(cx, SEAT_X["ryo"], DESK_Y - 132, s=0.9, glow=1.0)
        hand_phone(cx, SEAT_X["takuya"], DESK_Y - 132, s=0.9, glow=1.0)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0 + t / seg.dur * 0.25, poses=ps, cam=cam, behind_x=bx, top=top,
         timer=dict(remain=15.0 - t / seg.dur * 15, ring=pulse(t, 0, 1.0)))
    clock_chip(E, ctx, "15:00", kin(t, 0.2, L(10, "a")))
    # phone (search → plan)
    kp = kin(t, L(2, "a") + 0.2, L(4, "a")) + kin(t, L(7, "a") - 0.2, L(10, "a") - 0.1)
    if kp > 0:
        if t < L(6, "a"):
            typed = "テスト　後半　時間配分"[: int(clamp((t - L(2, "a") - 0.6) / 1.4) * 11)]
            phone_ui(ctx, 1260, 110, 480, 780, "search", t=t, alpha=min(1, kp), n=3 * lin(t, L(3, "a"), L(3, "a") + 2.2), typed=typed)
        else:
            rows = [("9:00", "課題"), ("12:00", "レポートの下書き"), ("17:00", "資料の確認"), ("", ""), ("", "")]
            n = 3 * lin(t, L(8, "a") + 0.4, L(8, "b"))
            phone_ui(ctx, 1260, 110, 480, 780, "plan", t=t, alpha=min(1, kp), n=n, rows=rows)
    # the order on a white frame: 計算 → 文章題 → 図
    kf = kin(t, L(4, "a") - 0.2, L(7, "a") - 0.2)
    if kf > 0:
        x, y, w, h = insert_panel(ctx, kf, "後半20問の解き順", box=(980, 300, 860, 380))
        a0 = L(4, "a")
        ks = [lin(t, a0 + 0.3, a0 + 0.8), lin(t, a0 + 2.1, a0 + 2.6), lin(t, a0 + 4.2, a0 + 4.7)]
        flow_boxes(ctx, x + 50, y + 220, ks, w=200, gap=90)
    k7 = kin(t, L(6, "a"), L(7, "a"))
    if k7 > 0:
        clock_chip(E, ctx, "あと7分", k7, x=1700, y=262)


sfx_at("s3_c01", (None, 0.05, 0, "timer", -6), (2, "a", -0.4, "tighten", -10), (2, "a", 0.6, "tick", -6), (3, "a", 0.3, "pop", -10),
       (4, "a", 0.3, "pop", -9), (4, "a", 2.1, "pop", -9), (4, "a", 4.2, "pop", -9), (8, "a", 0.4, "pop", -10), (8, "a", 2.0, "pop", -10),
       (8, "a", 3.6, "pop", -10))


@cut("s3_c02")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none")
    ps = talk_poses(seg, t)
    r = ps["ryo"]; r["expr"] = "focus"; pose_write(r, t, 1.3)
    pose_write(ps["takuya"], t, 0.4, stop=True); ps["takuya"]["expr"] = "puzzled"
    a = ps["akira"]; pose_write(a, t, 0.6, stop=True); a["expr"] = "tired"
    if L(3, "a") < t < L(4, "a"):
        ph = (t - L(3, "a")) * 3.0
        a["hr"] = (34, HEAD_Y + 70 - 26 * abs(math.sin(ph * math.pi))); a["hr_shape"] = "open"
    pose_write(ps["miho"], t, 0.9)
    cam = cam_path(t, [(L(3, "a") - 0.2, L(3, "a") + 0.8, CAM_FULL), (L(4, "a") - 0.1, L(4, "a") + 0.8, focus_cam("ryo", 1.7, sx=560))],
                   start=focus_cam("ryo", 1.7, sx=560))
    D["ryo"]["blanks"] = 0
    wide(E, ctx, seg, t, D, tod="day", clock=hours("16:30") + t / seg.dur * 0.5, poses=ps, cam=cam, timer=dict(a=0.0))
    senpai(ctx, seg, t, x=1720, y=1010, side=1)
    for i, (cid, q) in enumerate((("takuya", "21問目"), ("akira", "28問目"))):
        x, y = world_to_screen(cam, SEAT_X[cid], DESK_Y - 430)
        q_chip(ctx, q, x, y, kin(t, L(3, "a") + 0.3 + i * 0.8, L(4, "a") + 0.2), col=shade(COL[cid], 0.7))
    kh = kin(t, L(5, "a") + 0.4, L(8, "a"))
    if kh > 0:
        heavy_sheet(ctx, 980, 150, 820, 600, kh, filled=3 * lin(t, L(6, "b"), L(7, "b")), t=t, title="最後の図の問題　38〜40問目")
    k12 = kin(t, L(7, "a") + 0.2, L(8, "a") + 0.2)
    if k12 > 0:
        clock_chip(E, ctx, "残り12分", k12, x=1700, y=262)
    k9 = kin(t, L(9, "a") + 0.3)
    if k9 > 0:
        x, y = world_to_screen(cam, SEAT_X["ryo"], DESK_Y - 430)
        q_chip(ctx, "4人でいちばん高い点", x + 380, y + 120, k9, col=shade(COL["ryo"], 0.7))


sfx_at("s3_c02", (0, "a", 0.0, "timer_set", -9), (1, "a", 0.3, "write", -10), (6, "b", 0.1, "write", -9), (8, "a", -0.3, "timer", -8),
       (9, "a", 0.3, "chime_soft", -8))


@cut("s3_c03")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="up")
    ps = talk_poses(seg, t, expr={"ryo": "calm", "miho": "calm", "akira": "tired", "takuya": "happy"})
    if t > L(3, "a"):
        ps["miho"]["turn"] = -0.3; ps["miho"]["look"] = (-8, 0)
    if t > L(4, "a"):
        ps["ryo"]["expr"] = "neutral"; ps["ryo"]["turn"] = 0.3
    cam = two_cam("ryo", "miho", 1.35)
    wide(E, ctx, seg, t, D, tod="evening", clock=17.0, poses=ps, cam=cam, timer=dict(a=0.0))
    clock_chip(E, ctx, "17:00", kin(t, 0.2))
    tilt = 0.18 * ease(lin(t, L(2, "b") + 0.1, L(2, "b") + 0.6))
    senpai(ctx, seg, t, x=1720, y=1010, side=1, tilt=tilt, expr="puzzled" if tilt > 0.05 else "calm")
    k = kin(t, L(2, "a") + 0.2, L(3, "a") + 0.5)
    if k > 0:
        x, y = world_to_screen(cam, SEAT_X["ryo"], DESK_Y - 140)
        hand_phone(ctx, x + 60, y, s=1.6, glow=1.0)


@cut("s3_c04")
def _(E, ctx, seg, t):
    L = seg.L
    station(ctx, t, train=lin(t, L(2, "a") + 0.8, L(2, "a") + 4.5))
    p = default_pose(); p["expr"] = "focus" if t < L(1, "a") else "worried"
    pose_phone(p); p["look"] = (0, 9)
    p["mouth"] = mouth(t) if talking(seg, t, "ryo") else None
    bust(E, ctx, "ryo", 760, 1120, 1.45, t, pose=p)
    hand_phone(ctx, 760, 1120 - 132 * 1.45, s=1.3, glow=1.0)
    k = kin(t, L(1, "a") - 0.2, L(2, "a") + 2.0)
    if k > 0:
        phone_ui(ctx, 1260, 120, 440, 700, "plan", t=t, alpha=k, n=3, rows=[("9:00", "課題"), ("12:00", "レポートの下書き"), ("17:00", "資料の確認")])
        if t > L(1, "a"):
            draw_text(ctx, "？", 1700, 430, 90, GOLD, "K", alpha=k, stroke=5, stroke_col=INK)


sfx_at("s3_c04", (2, "a", 0.6, "train", -5))


def ceiling_boxes(ctx, t, L, a0):
    """floating task boxes on the dark ceiling; arrows drawn, erased, redrawn."""
    pos = {"課題": (560, 200), "メール": (960, 150), "下書き": (1360, 220), "資料": (980, 360)}
    times = {"課題": L(3, "a") + 0.6, "メール": L(3, "a") + 2.6, "下書き": L(4, "a") + 1.2, "資料": L(4, "a") + 3.2}
    for nm, (x, y) in pos.items():
        k = kin(t, times[nm], d=0.6)
        if k <= 0:
            continue
        dy = math.sin(t * 0.9 + x) * 6
        rrect(ctx, x - 110, y - 40 + dy, 220, 80, 14); ctx.set_source_rgba(1, 1, 1, 0.88 * k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, nm, x, y + dy, 34, NAVY_TXT, "K", alpha=k)
    orders = [["課題", "メール", "下書き", "資料"], ["メール", "課題", "資料", "下書き"], ["メール", "下書き", "課題", "資料"],
              ["資料", "メール", "課題", "下書き"]]
    if t > L(4, "b"):
        cyc = 2.2
        i = int((t - L(4, "b")) / cyc) % len(orders)
        ph = ((t - L(4, "b")) % cyc) / cyc
        o = orders[i]
        draw_k = clamp(ph / 0.55); erase = clamp((ph - 0.8) / 0.2)
        for j in range(3):
            a, b = pos[o[j]], pos[o[j + 1]]
            seg_k = clamp(draw_k * 3 - j)
            if seg_k <= 0:
                continue
            x1 = lerp(a[0], b[0], seg_k); y1 = lerp(a[1], b[1], seg_k)
            arrow(ctx, a[0], a[1] + 44, x1, y1 + 44 * (1 - seg_k) - 44 * seg_k * 0, ACCENT, alpha=0.85 * (1 - erase), lw=5, head=16)


@cut("s3_c05")
def _(E, ctx, seg, t):
    L = seg.L
    glow = pulse(t, L(6, "a") + 1.0, L(9, "a") + 0.4) if L(6, "a") + 1.0 < t < L(9, "a") + 0.4 else 0.0
    night_room(ctx, t, glow=glow)
    ceiling_boxes(ctx, t, L, 0)
    # Ryo in bed (bottom): pillow + face looking up
    ctx.save()
    ctx.move_to(0, 900); ctx.curve_to(400, 860, 1200, 860, 1920, 900); ctx.line_to(1920, 1080); ctx.line_to(0, 1080); ctx.close_path()
    fill_stroke(ctx, hexc("#2a3a5c"), INK, 5)
    ellipse(ctx, 420, 930, 260, 70); fill_stroke(ctx, hexc("#c9d3e2"), INK, 4)
    ctx.restore()
    p = default_pose(); p["expr"] = "tired" if t < L(2, "a") else "worried"; p["look"] = (0, -8)
    if L(9, "a") + 0.5 < t < L(10, "a"):
        p["expr"] = "sleep"
    if talking(seg, t, "ryo"):
        p["mouth"] = mouth(t)
    ctx.save(); ctx.translate(440, 1110); ctx.rotate(-0.25); ctx.scale(0.9, 0.9)
    E.C["ryo"].draw_body(ctx, 0, p, t, y=0)
    ctx.restore()
    ctx.move_to(0, 960); ctx.curve_to(500, 930, 1300, 940, 1920, 960); ctx.line_to(1920, 1080); ctx.line_to(0, 1080); ctx.close_path()
    fill_stroke(ctx, hexc("#33456b"), INK, 5)
    if glow > 0:
        hand_phone(ctx, 700, 900, s=1.4, glow=glow, rot=0.3)
    for tx, a0, b0 in (("23:00", 0.2, L(1, "b")), ("0:30", L(6, "a"), L(8, "b"))):
        clock_chip(E, ctx, tx, kin(t, a0, b0), x=1720, y=100)
    kc = kin(t, L(11, "a") - 0.2, L(12, "a") + 0.4)
    if kc > 0:
        dim(ctx, 0.4 * kc)
        alarm_clock(ctx, 960, 620, r=210, hours=1.0 + lin(t, L(11, "a"), L(11, "a") + 4) / 60, alpha=kc, col=hexc("#3f5f8a"))
        draw_text(ctx, "1:00", 1320, 620, 72, TEXT, "K", alpha=kc, stroke=5, stroke_col=INK)


sfx_at("s3_c05", (0, "a", 0.3, "switch", -8), (3, "a", 0.6, "soft_pop", -11), (3, "a", 2.6, "soft_pop", -11),
       (4, "a", 1.2, "soft_pop", -11), (4, "a", 3.2, "soft_pop", -11), (7, "a", -0.6, "card", -10), (11, "a", -0.1, "clock_tick", -4))


# ----------------------------------------------------------------------------- 第4章 ミホ
MIHO_RULES = ["一つ　10分以上、休む", "二つ　画面を見ない", "三つ　外を見る"]


@cut("s4_c01")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="up", miho__phone="up" if t < seg.dur - 1.8 else "down")
    ps = talk_poses(seg, t)
    m = ps["miho"]; m["expr"] = "calm"
    if L(1, "a") < t < L(5, "a"):
        m["look"] = (-8, 8)
    end = seg.dur - 2.6
    if t > end:
        sig(ps, "miho", t, end, 1.2)
        if t > end + 1.0:
            m["hr"] = (150, -14); m["look"] = (8, 8)
    pose_phone(ps["takuya"]); pose_write(ps["akira"], t, 1.6)
    cam = cam_path(t, [(0.2, 1.2, focus_cam("miho", 1.75, sx=520))])

    def top(cx):
        hand_phone(cx, SEAT_X["takuya"], DESK_Y - 132, s=0.9, glow=1.0)
    wide(E, ctx, seg, t, D, tod="day", clock=15.0, poses=ps, cam=cam, top=top, timer=dict(ring=pulse(t, 0, 1.0)))
    clock_chip(E, ctx, "15:00", kin(t, 0.2))
    k = kin(t, L(1, "a") + 0.6)
    if k > 0:
        x, y, w, h = insert_panel(ctx, k, "ミホの付箋", box=(980, 180, 860, 560))
        frame_box(ctx, x + 40, y + 100, w - 80, h - 140, k)
        ks = [lin(t, L(2 + i, "a") + 0.4, L(2 + i, "a") + 1.0) for i in range(3)]
        yellow_sticky(ctx, x + w / 2, y + 330, MIHO_RULES, s=1.35, alpha=k * (0.3 + 0.7 * clamp(ks[0] * 3)), k_rows=ks, size=30, w=420)


sfx_at("s4_c01", (None, 0.05, 0, "timer", -6), (2, "a", 0.4, "draw", -9), (3, "a", 0.4, "draw", -9), (4, "a", 0.4, "draw", -9))


@cut("s4_c02")
def _(E, ctx, seg, t):
    L = seg.L
    walk = ease(lin(t, 0.0, 1.8))
    window_scene(ctx, t, "day", backs=(), sway=1.6, cloud_speed=10)
    back_view(ctx, "miho", lerp(1500, 1000, walk), 1000 + 38, 1.25, t, alpha=walk)
    clock_chip(E, ctx, "15:02", kin(t, 0.4), x=1700, y=150)


sfx_at("s4_c02", (2, "a", 0.0, "flutter", -12))


@cut("s4_c03")
def _(E, ctx, seg, t):
    L = seg.L
    window_scene(ctx, t, "day", backs=(("miho", 1100, 1.25),))
    p = default_pose(); p["expr"] = "puzzled"; p["turn"] = 0.4; p["look"] = (8, 0)
    pose_phone(p)
    bust(E, ctx, "takuya", 330, 1110, 1.15, t, pose=p, k=kin(t, 0.0), talk=talking(seg, t, "takuya"))
    hand_phone(ctx, 330, 1110 - 132 * 1.15, s=1.0, glow=1.0)
    clock_chip(E, ctx, "15:12", kin(t, 0.3), x=1700, y=150)
    k = kin(t, L(1, "a"), L(2, "a") + 0.2)
    if k > 0:
        bubble(ctx, "木。", 1030, 560, 150, alpha=k, size=44, tail=(1100, 660))


@cut("s4_c04")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none", miho__phone="down")
    ps = talk_poses(seg, t)
    m = ps["miho"]; m["expr"] = "calm"
    pose_write(m, t, 0.45)
    pose_write(ps["akira"], t, 1.8); ps["akira"]["expr"] = "determined"
    pose_write(ps["ryo"], t, 1.2); ps["ryo"]["expr"] = "focus"
    pose_write(ps["takuya"], t, 0.9)
    cam = cam_path(t, [(L(3, "a") - 0.2, L(3, "a") + 0.8, CAM_FULL), (L(4, "a") - 0.2, L(4, "a") + 0.8, focus_cam("miho", 1.7, sx=620))],
                   start=focus_cam("miho", 1.7, sx=620))
    wide(E, ctx, seg, t, D, tod="day", clock=15.25, poses=ps, cam=cam, timer=dict(a=0.0))
    senpai(ctx, seg, t, x=1720, y=1010, side=1)
    x, y = world_to_screen(cam, SEAT_X["miho"], DESK_Y - 430)
    q_chip(ctx, "21問目", x + 10, y, kin(t, L(1, "a") + 0.4), col=shade(COL["miho"], 0.7))
    if L(3, "a") < t < L(4, "a") + 0.3:
        xa, ya = world_to_screen(cam, SEAT_X["akira"], DESK_Y - 430)
        q_chip(ctx, "26問目", xa, ya, kin(t, L(3, "a") + 0.5, L(4, "a") + 0.3), col=shade(COL["akira"], 0.7))
        xr, yr = world_to_screen(cam, SEAT_X["ryo"], DESK_Y - 430)
        q_chip(ctx, "解き順どおり", xr, yr, kin(t, L(3, "a") + 1.6, L(4, "a") + 0.3), col=shade(COL["ryo"], 0.7))
    kw = kin(t, L(2, "a") + 1.0, L(3, "a"))
    if kw > 0:   # half of her head still out the window
        x0, y0 = world_to_screen(cam, SEAT_X["miho"] + 150, DESK_Y - 470)
        ctx.save(); ctx.translate(x0, y0); ctx.scale(0.5, 0.5)
        thought = [(0, 0, 90), (-30, -60, 70), (40, -50, 60)]
        for dx, dy, rr in thought:
            circle(ctx, dx, dy, rr); ctx.set_source_rgba(1, 1, 1, 0.9 * kw); ctx.fill()
        tree(ctx, 0, 60, 0.45, t, "day")
        ctx.restore()


sfx_at("s4_c04", (0, "a", 0.0, "timer_set", -9))


@cut("s4_c05")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none", miho__phone="down")
    ps = talk_poses(seg, t)
    m = ps["miho"]; m["expr"] = "calm"; pose_write(m, t, 0.5)
    tk = ps["takuya"]; tk["expr"] = "puzzled"; tk["turn"] = -0.45; tk["look"] = (-9, 4); tk["lean"] = -0.15
    tk["body_dx"] = -30
    wide(E, ctx, seg, t, D, tod="day", clock=15.5, poses=ps, cam=two_cam("miho", "takuya", 1.5), timer=dict(a=0.0))
    clock_chip(E, ctx, "15:30", kin(t, 0.2))
    km = kin(t, L(3, "a"))
    if km > 0:   # same-speed metronome dots
        cam = two_cam("miho", "takuya", 1.5)
        x, y = world_to_screen(cam, SEAT_X["miho"], DESK_Y - 470)
        for i in range(5):
            on = int((t - L(3, "a")) / 0.6) % 5 >= i
            circle(ctx, x - 120 + i * 60, y, 12); ctx.set_source_rgba(*(ACCENT if on else hexc("#ffffff", 0.3))[:3], km); ctx.fill()


@cut("s4_c06")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none", miho__phone="down")
    ps = talk_poses(seg, t)
    m = ps["miho"]; m["expr"] = "calm"; pose_write(m, t, 0.55)
    a = ps["akira"]; a["expr"] = "tired"; pose_write(a, t, 0.5, stop=True)
    if L(1, "a") < t < L(2, "a"):
        ph = (t - L(1, "a")) * 3.2
        a["hr"] = (34, HEAD_Y + 70 - 26 * abs(math.sin(ph * math.pi))); a["hr_shape"] = "open"
    tk = ps["takuya"]; tk["expr"] = "puzzled"; pose_write(tk, t, 0.3, stop=True)
    pose_write(ps["ryo"], t, 1.1)
    cam = cam_path(t, [(L(1, "a") - 0.2, L(1, "a") + 0.7, CAM_FULL), (L(2, "a") - 0.1, L(2, "a") + 0.8, focus_cam("miho", 1.7, sx=620))],
                   start=focus_cam("miho", 1.7, sx=620))
    wide(E, ctx, seg, t, D, tod="day", clock=hours("16:10") + lin(t, L(4, "a"), seg.dur) * 0.8, poses=ps, cam=cam,
         timer=dict(a=0.0))
    clock_chip(E, ctx, "16:10", kin(t, 0.2, L(4, "a")))
    kh = kin(t, L(5, "a") + 0.2)
    if kh > 0:
        filled = lin(t, L(8, "a") + 0.2, L(8, "a") + 1.2) + lin(t, L(8, "a") + 1.6, L(8, "a") + 2.6) + lin(t, L(9, "a") + 1.6, L(9, "a") + 2.8)
        heavy_sheet(ctx, 980, 150, 820, 640, kh, filled=filled, t=t, title="38〜40問目（アキラが空欄にした3問）")
    if L(6, "a") < t < L(7, "b") + 0.3:
        # eyes going text → figure → text (marker)
        ph = (t - L(6, "a")) % 3.0
        mx = 1180 + (180 if 1.0 < ph < 2.0 else 0)
        circle(ctx, mx, 330, 22); ctx.set_source_rgba(*ACCENT[:3], 0.5); ctx.fill()


sfx_at("s4_c06", (8, "a", 0.2, "write", -9), (8, "a", 1.6, "write", -9), (9, "a", 1.6, "write", -9), (9, "b", -0.2, "timer", -6))


@cut("s4_c07")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="up", akira__blanks=3)
    ps = talk_poses(seg, t, expr={"miho": "calm", "akira": "surprise", "takuya": "puzzled", "ryo": "calm"})
    ps["akira"]["turn"] = 0.4; ps["akira"]["look"] = (8, 0)
    if t > L(4, "a"):
        ps["miho"]["expr"] = "happy"
    cam = cam_path(t, [(L(5, "a") - 0.2, L(5, "a") + 0.8, two_cam("akira", "takuya", 1.15))], start=two_cam("akira", "miho", 1.45))
    wide(E, ctx, seg, t, D, tod="evening", clock=17.0, poses=ps, cam=cam, timer=dict(a=0.0))
    clock_chip(E, ctx, "17:00", kin(t, 0.2))
    senpai(ctx, seg, t, x=190, y=1010)


@cut("s4_c08")
def _(E, ctx, seg, t):
    L = seg.L
    panel(ctx, 1.0, "休憩中、何が目に入るか", tag="データ③")
    fx, fy, fw, fh = 140, 170, 1640, 600
    k0 = kin(t, L(0, "b") + 0.15)
    if k0 > 0:
        chip(E, ctx, "2つの実験", k0, x=1600, y=142, col=shade(ACCENT, 0.55), size=30)
    kt = kin(t, L(1, "a") + 0.3, L(2, "a") + 0.3)
    if kt > 0:
        frame_box(ctx, fx, fy, fw, fh, kt)
        draw_text(ctx, "集中テスト：聞いた数字を逆の順番で言い返す", 960, fy + 140, 38, TEXT, "K", alpha=kt)
        draw_text(ctx, "3 - 8 - 1 - 5　→　5 - 1 - 8 - 3", 960, fy + 260, 52, ACCENT, "K", alpha=kin(t, L(1, "a") + 1.5, L(2, "a") + 0.3))
    lx, rx, by, bw, bh = fx + 40, fx + fw / 2 + 20, fy + 40, fw / 2 - 60, 420
    kl = kin(t, L(2, "a") + 0.8)
    kr = kin(t, L(3, "a") + 0.8)
    shrink = ease(lin(t, L(12, "a") + 0.2, L(12, "a") + 1.6))
    if kl > 0:
        frame_box(ctx, lx, by, bw, bh, kl)
        ctx.save(); rrect(ctx, lx + 8, by + 8, bw - 16, bh - 16, 14); ctx.clip()
        ctx.push_group()
        window_view(ctx, lx + 8, by + 8, bw - 16, bh - 16, t, "day", with_tree=True, tree_x=0.3, tree_s=0.45, frame=0)
        ctx.move_to(lx + bw * 0.42, by + bh); ctx.curve_to(lx + bw * 0.5, by + bh * 0.75, lx + bw * 0.6, by + bh * 0.7, lx + bw * 0.58, by + bh * 0.6)
        ctx.line_to(lx + bw * 0.64, by + bh * 0.6); ctx.curve_to(lx + bw * 0.7, by + bh * 0.72, lx + bw * 0.7, by + bh * 0.85, lx + bw * 0.72, by + bh)
        ctx.close_path(); ctx.set_source_rgba(*hexc("#d8c79a")); ctx.fill()
        tree(ctx, lx + bw * 0.82, by + bh - 20, 0.55, t, "day")
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kl); ctx.restore()
        draw_text(ctx, "自然（散歩・写真）", lx + bw / 2, by + bh + 40, 32, TEXT, "K", alpha=kl)
    if kr > 0:
        ctx.save()
        cx0, cy0 = rx + bw / 2, by + bh / 2
        ctx.translate(cx0, cy0); s = 1 - 0.62 * shrink; ctx.scale(s, s); ctx.translate(-cx0, -cy0)
        if shrink > 0:
            rrect(ctx, rx + bw / 2 - 170, by - 120, 340, 660, 46); ctx.set_source_rgba(*hexc("#1d222c")[:3], shrink); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], shrink); ctx.set_line_width(8); ctx.stroke()
        frame_box(ctx, rx, by, bw, bh, kr * (1 - shrink))
        ctx.save(); rrect(ctx, rx + 8, by + 8, bw - 16, bh - 16, 14); ctx.clip()
        ctx.push_group()
        ctx.set_source_rgba(*hexc("#9fb3c9")); ctx.paint()
        rnd = random.Random(2)
        for i in range(7):
            bx = rx + i * bw / 7
            hh = rnd.randint(150, 300)
            ctx.rectangle(bx, by + bh - 110 - hh, bw / 7 - 8, hh); fill_stroke(ctx, hexc("#5c6a80"), INK, 3)
        ctx.rectangle(rx, by + bh - 110, bw, 110); ctx.set_source_rgba(*hexc("#4a4f5c")); ctx.fill()
        signs = [(rx + 120, by + 110, "SALE"), (rx + 420, by + 80, "NEW"), (rx + 620, by + 150, "50%OFF")]
        for sx_, sy_, tx in signs:
            rrect(ctx, sx_ - 70, sy_ - 30, 140, 60, 8); fill_stroke(ctx, hexc("#d9603b"), INK, 3)
            draw_text(ctx, tx, sx_, sy_, 26, TEXT, "K")
        cars = [(rx + 150 + (t * 60) % 300, by + bh - 50, hexc("#3f7fc4")), (rx + 520 - (t * 45) % 260, by + bh - 40, hexc("#e0b13e"))]
        for cx_, cy_, col in cars:
            rrect(ctx, cx_ - 70, cy_ - 34, 140, 46, 14); fill_stroke(ctx, col, INK, 3)
            for dx in (-40, 40):
                circle(ctx, cx_ + dx, cy_ + 14, 14); fill_stroke(ctx, hexc("#20242d"), INK, 3)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(kr * (1 - shrink)); ctx.restore()
        # red circles, one by one, on cars and signs
        targets = signs[:2] + [(cars[0][0], cars[0][1] - 10, ""), (signs[2][0], signs[2][1], ""), (cars[1][0], cars[1][1] - 10, "")]
        for i, (sx_, sy_, _) in enumerate(targets):
            kc = kin(t, L(6, "a") + 0.5 + i * 0.6) * (1 - shrink)
            if kc > 0:
                circle(ctx, sx_, sy_, 70 * back_out(min(1, kc))); ctx.set_source_rgba(*RED[:3], kc); ctx.set_line_width(7); ctx.stroke()
        ctx.restore()
        draw_text(ctx, "都市の街並み", rx + bw / 2, by + bh + 40, 32, TEXT, "K", alpha=kr * (1 - shrink))
    if shrink > 0:
        # city → phone screen: notification / ad / next post, all circled
        px, py, pw, ph = rx + bw / 2 - 150, by - 30, 300, 520
        items = [("通知", hexc("#4fa37a")), ("広告", hexc("#d9603b")), ("次の投稿", hexc("#7a6fb0"))]
        for i, (tx, col) in enumerate(items):
            k = kin(t, L(13, "a") + 0.3 + i * 1.0) * shrink
            if k <= 0:
                continue
            yy = py + 60 + i * 150
            rrect(ctx, px, yy, pw, 110, 16); fill_stroke(ctx, hexc("#f3f6fb"), INK, 3)
            rrect(ctx, px + 16, yy + 16, 70, 78, 10); ctx.set_source_rgba(*col); ctx.fill()
            draw_text(ctx, tx, px + 110, yy + 55, 32, NAVY_TXT, "K", anchor="l")
            circle(ctx, px + pw / 2, yy + 55, 90 * back_out(min(1, k))); ctx.set_source_rgba(*RED[:3], k); ctx.set_line_width(7); ctx.stroke()
        draw_text(ctx, "ポケットの中の街並み", rx + bw / 2, by + bh + 80, 34, ACCENT, "K", alpha=kin(t, L(12, "a") + 1.0))
    kg = kin(t, L(4, "b") + 0.1, L(12, "a"))
    if kg > 0:
        draw_text(ctx, "集中力が戻っていた", lx + bw / 2, by + bh + 90, 34, ACCENT, "K", alpha=kg)
    kn = kin(t, L(7, "a") + 0.6, L(12, "a"))
    if kn > 0:
        draw_text(ctx, "赤い丸は一つも付かない", lx + bw / 2, by + 60, 30, TEXT, "K", alpha=kn, stroke=4, stroke_col=INK)
    if t > L(14, "a") - 0.5:
        p = default_pose(); p["expr"] = "worried"; pose_phone(p)
        signature("takuya", p, lin(t, L(14, "b") - 0.2, L(14, "b") + 1.2))
        bust(E, ctx, "takuya", 330, 1070, 0.8, t, pose=p, k=kin(t, L(14, "a") - 0.5), talk=talking(seg, t, "takuya"))
        hand_phone(ctx, 330, 1070 - 132 * 0.8, s=0.75, glow=1.0)
    cite(ctx, CITE["s4_c08"])


sfx_at("s4_c08", (0, "b", 0.15, "pop", -8), (2, "a", 0.8, "pop", -9), (3, "a", 0.8, "pop", -9), (6, "a", 0.5, "pop", -10),
       (6, "a", 1.1, "pop", -10), (6, "a", 1.7, "pop", -10), (6, "a", 2.3, "pop", -10), (6, "a", 2.9, "pop", -10),
       (12, "a", 0.2, "whoosh", -8), (13, "a", 0.3, "vibe", -8), (13, "a", 1.3, "pop", -9), (13, "a", 2.3, "pop", -9))


@cut("s4_c09")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="down", akira__blanks=3)
    ps = talk_poses(seg, t, expr={"miho": "happy", "akira": "tired", "ryo": "calm", "takuya": "neutral"})
    if t > L(4, "a"):
        ps["akira"]["head_dy"] = 18; ps["akira"]["tilt"] = 0.12
    wide(E, ctx, seg, t, D, tod="evening", clock=17.2, poses=ps, glow={"miho": kin(t, L(0, "a"), L(2, "a"))}, timer=dict(a=0.0))
    q_chip(ctx, "2番目", SEAT_X["miho"], 250, kin(t, L(0, "a") + 0.8, L(2, "a")), col=shade(COL["miho"], 0.7))
    kd = ease(lin(t, seg.dur - 0.8, seg.dur))
    dim(ctx, 0.6 * kd)


sfx_at("s4_c09", (4, "b", 0.0, "sigh", -8))


@cut("s4_c10")
def _(E, ctx, seg, t):
    L = seg.L
    exterior_night(ctx, t, lit=(False, True))
    label(ctx, "ミホの部屋", 590, 860, 32, MUTED, kin(t, 0.5))
    label(ctx, "リョウの部屋", 1380, 860, 32, MUTED, kin(t, L(1, "a")))
    clock_chip(E, ctx, "23:00", kin(t, 0.3), x=960, y=120)


# ----------------------------------------------------------------------------- 終盤
@cut("s5_c01")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="down", **{f"{c}__label": "答案" for c in ORDER})
    for c in ORDER:
        D[c]["sheet"] = kin(t, L(1, "b") + 0.2 + ORDER.index(c) * 0.3)
    ps = talk_poses(seg, t, expr={"ryo": "tired", "akira": "happy", "miho": "calm", "takuya": "neutral"})
    r = ps["ryo"]; r["kuma"] = 1.0
    if t > L(3, "a") + 1.0:
        ps["akira"]["expr"] = "surprise"
    if t > L(9, "a") - 0.4:
        r["expr"] = "surprise"
        k = clamp((t - (L(9, "a") - 0.4)) / 0.5)
        r["hr"] = lerp2(REST["r"], (20, HEAD_Y + 30), k); r["hr_shape"] = "point"
    cam = cam_path(t, [(L(3, "a") - 0.2, L(3, "a") + 0.8, two_cam("ryo", "akira", 1.5))])
    wide(E, ctx, seg, t, D, tod="morning", clock=9.0, poses=ps, cam=cam, glow={"ryo": kin(t, L(2, "a"), L(3, "a") + 0.3)},
         timer=dict(remain=15.0))
    clock_chip(E, ctx, "翌朝 9:00", kin(t, 0.2))
    senpai(ctx, seg, t, x=1720, y=1010, side=1)


sfx_at("s5_c01", (1, "b", 0.2, "paper", -8), (1, "b", 0.5, "paper", -9), (1, "b", 0.8, "paper", -9), (1, "b", 1.1, "paper", -9))


@cut("s5_c02")
def _(E, ctx, seg, t):
    L = seg.L
    t_back = L(10, "a") - 0.3
    if t > t_back:
        D = desk(takuya__phone="down", **{f"{c}__label": "答案" for c in ORDER})
        ps = talk_poses(seg, t, expr={"ryo": "calm", "miho": "calm", "akira": "neutral", "takuya": "neutral"})
        ps["ryo"]["kuma"] = 1.0
        if t > L(12, "a"):
            pose_write(ps["ryo"], t, 1.0, stop=t > L(12, "b"))
        cam = two_cam("ryo", "miho", 1.4)
        wide(E, ctx, seg, t, D, tod="morning", clock=9.1, poses=ps, cam=cam, timer=dict(a=0.0))
        senpai(ctx, seg, t, x=1720, y=1010, side=1)
        k = kin(t, L(12, "a") + 0.3)
        if k > 0:
            x, y, w, h = insert_panel(ctx, k, "リョウの答案", box=(1060, 150, 780, 560))
            rrect(ctx, x + 120, y + 110, w - 240, h - 150, 10); fill_stroke(ctx, PAPER, INK, 4)
            for j in range(6):
                line(ctx, [(x + 160, y + 160 + j * 50), (x + w - 200, y + 160 + j * 50)], hexc("#a9b3c6"), 6)
            kp = pop(t, L(13, "a") - 0.4, 0.5)
            if kp > 0:
                big_sticky(ctx, x + w / 2 + 40, y + 300 - (1 - min(1, kp)) * 80, "続きはここ。頭から出す", YELLOW, alpha=min(1, kp), rot=-0.04,
                           w=470, h=110, size=36)
        return
    panel(ctx, 1.0, "休みの時間に、仕事を頭から外せるか", tag="データ④")
    fx, fy, fw, fh = 140, 170, 1640, 600
    frame_box(ctx, fx, fy, fw, fh, kin(t, 0.3))
    k0 = kin(t, L(1, "b") + 0.15)
    if k0 > 0:
        rrect(ctx, fx + 40, fy + 30, 520, 76, 38); ctx.set_source_rgba(*shade(ACCENT, 0.5)[:3], k0); ctx.fill_preserve()
        ctx.set_source_rgba(*ACCENT[:3], k0); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, "86論文・38,124名", fx + 300, fy + 68, 40, TEXT, "K", alpha=k0)
    label(ctx, "仕事を頭から外せる度合いと…", fx + 640, fy + 68, 30, MUTED, kin(t, L(2, "a")), anchor="l", weight="B")
    rows = [("疲労", "r = −0.42", 0.42, 2, 12), ("睡眠", "r = 0.30", 0.30, 3, 12), ("成績", "r = 0.09", 0.09, 5, 3)]
    for i, (nm, rv, mag, li, lw) in enumerate(rows):
        k = kin(t, L(li, "b") + 0.15)
        if k <= 0:
            continue
        ry = fy + 190 + i * 115
        draw_text(ctx, nm, fx + 90, ry, 44, ACCENT if lw > 5 else MUTED, "K", anchor="l", alpha=k)
        draw_text(ctx, rv, fx + 290, ry, 40, TEXT, "K", anchor="l", alpha=k)
        x0 = fx + 620
        line(ctx, [(x0, ry), (x0 + 900 * mag / 0.42 * ease(k), ry)], (ACCENT if lw > 5 else MUTED)[:3] + (k,), lw, cairo.LINE_CAP_BUTT)
    kc = kin(t, L(6, "b") + 0.1)
    label(ctx, "相関（傾向）のデータ。因果関係までは言い切れない", fx + 60, fy + 560, 28, MUTED, kc, anchor="l", weight="B")
    k8 = kin(t, L(8, "a") + 0.2, t_back)
    if k8 > 0:
        statement(ctx, "その日の点は落ちにくい／疲れは翌日まで残りやすい", k8, y=665, size=36)
    cite(ctx, CITE["s5_c02"])


sfx_at("s5_c02", (1, "b", 0.15, "pop", -8), (2, "b", 0.15, "pop", -8), (3, "b", 0.15, "pop", -8), (5, "b", 0.15, "pop", -9),
       (13, "a", -0.4, "paper", -7))


@cut("s5_c03")
def _(E, ctx, seg, t):
    L = seg.L
    t_zip = L(8, "a") - 0.2
    D = desk(takuya__phone="down" if t < L(8, "a") - 1.2 else "none", takuya__bag=1.0, takuya__zip=0.0 if t < t_zip + 0.8 else lin(t, t_zip + 0.8, t_zip + 1.5),
             takuya__phone_in=lin(t, L(8, "a") - 1.2, t_zip + 0.6), **{f"{c}__label": "答案" for c in ORDER})
    D["akira"]["blanks"] = 3
    ps = talk_poses(seg, t, expr={"akira": "worried", "takuya": "neutral", "ryo": "calm", "miho": "calm"})
    a = ps["akira"]
    if t > L(4, "a") - 0.2:
        a["expr"] = "determined"
        sig(ps, "akira", t, L(4, "a") - 0.2, 1.2)
        if L(4, "a") + 1.0 < t < L(4, "b") + 0.6:
            a["hr"] = (150, -26)
    tk = ps["takuya"]
    if t > L(6, "a"):
        tk["expr"] = "happy"
    if L(8, "a") - 1.4 < t < t_zip + 1.6:
        tk["hr"] = (170, -20); tk["look"] = (8, 8)
    if t > t_zip + 1.6:
        sig(ps, "takuya", t, t_zip + 1.6, 1.3)
    ps["akira"]["sweat"] = pulse(t, L(5, "b"), L(7, "a") + 0.5) if L(5, "b") < t < L(7, "a") + 0.5 else 0
    timer_x = lerp(915, SEAT_X["akira"] + 150, ease(lin(t, L(4, "a") - 0.4, L(4, "a") + 0.4)))
    remain = 15.0 if t > L(4, "a") + 1.0 else 0.0
    cam = cam_path(t, [(L(4, "a") - 0.4, L(4, "a") + 0.6, two_cam("akira", "miho", 1.55)), (L(5, "a") - 0.2, L(5, "a") + 0.6, two_cam("akira", "takuya", 1.15)),
                       (L(8, "a") - 1.4, L(8, "a") - 0.6, focus_cam("takuya", 1.6, sx=900))], start=two_cam("akira", "takuya", 1.15))
    wide(E, ctx, seg, t, D, tod="morning", clock=9.2, poses=ps, cam=cam, timer=dict(x=timer_x, remain=remain, label="15:00" if remain else "00:00"))
    k = kin(t, L(4, "a") + 0.8, L(5, "a") + 0.4)
    if k > 0:
        statement(ctx, "重い問題のあとは、10分超え", k, y=200, size=46)
    k2 = kin(t, L(8, "b") + 0.1)
    if k2 > 0:
        statement(ctx, "休憩は、スマホの外でやる", k2, y=200, size=46)


sfx_at("s5_c03", (4, "a", -0.2, "tighten", -9), (4, "a", 1.0, "timer_set", -7), (8, "a", -1.2, "card", -9), (8, "a", 0.6, "zipper", -6))


@cut("s5_c04")
def _(E, ctx, seg, t):
    L = seg.L
    t_end = seg.dur - 2.6
    D = desk(takuya__phone="none", takuya__bag=1.0, **{f"{c}__label": "答案" for c in ORDER})
    D["akira"]["blanks"] = 3
    ps = talk_poses(seg, t, expr={"miho": "calm", "takuya": "happy", "akira": "neutral", "ryo": "calm"})
    m = ps["miho"]
    if L(1, "b") < t < L(2, "a") + 1.6:
        m["expr"] = "worried"
        sig(ps, "miho", t, L(1, "b") + 0.2, 1.2)
    if t > L(6, "a"):
        m["expr"] = "happy"
    if t > t_end:
        pose_write(m, t, 1.2)
    cam = two_cam("miho", "takuya", 1.4)
    wide(E, ctx, seg, t, D, tod="morning", clock=9.3, poses=ps, cam=cam, timer=dict(a=0.0))
    senpai(ctx, seg, t, x=190, y=1010)
    # Miho's sticky (left) / three break groups (right)
    kst = kin(t, 0.3)
    yellow_sticky(ctx, 400, 700, MIHO_RULES, s=1.1, alpha=kst, size=30, w=420,
                  strike=lin(t, t_end + 0.2, t_end + 0.9), rewrite=lin(t, t_end + 1.0, t_end + 1.8))
    kg = kin(t, L(2, "a") + 0.3, t_end)
    if kg > 0:
        x, y, w, h = insert_panel(ctx, kg, "休憩の3グループ", box=(940, 110, 920, 520))
        sink = ease(lin(t, L(3, "a") + 0.3, L(3, "a") + 1.3))
        for i, (nm, ic, col) in enumerate((("スマホ", "phone", COL["takuya"]), ("紙", "paper", hexc("#a9b3c6")), ("パソコン", "pc", hexc("#7cc4ff")))):
            group_card(ctx, x + 50 + i * 285, y + 110, 250, 300, kg, nm, ic, col, sink=sink if i == 0 else 0.0)
        if t > L(4, "a"):
            draw_text(ctx, "スマホほど落ちなかった", x + 50 + 1.5 * 285 + 125 - 125, y + 455, 30, TEXT, "K", alpha=kin(t, L(4, "a") + 0.4))
        cite(ctx, CITE["s5_c04"], kg, box=(x, y, w, h))
    k5 = kin(t, L(5, "b") + 0.1)
    if k5 > 0:
        statement(ctx, "敵は画面じゃない。ポケットの中のスマホ", k5 * (1 - lin(t, t_end - 0.2, t_end)), y=780, size=44)


sfx_at("s5_c04", (2, "a", 0.3, "pop", -9), (3, "a", 0.3, "fade_down", -10), (5, "b", 0.1, "ding", -7), (6, "b", 0.4, "draw", -7),
       (6, "b", 1.3, "write", -8))


@cut("s5_c05")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk(takuya__phone="none", takuya__bag=1.0, **{f"{c}__label": "答案" for c in ORDER})
    ps = talk_poses(seg, t, expr={"ryo": "calm", "akira": "determined", "miho": "happy", "takuya": "happy"})

    def ex(cx):
        big_sticky(cx, SEAT_X["ryo"] + 10, DESK_Y + 2, "続きはここ", YELLOW, w=120, h=36, size=16, rot=-0.05)
    wide(E, ctx, seg, t, D, tod="morning", clock=9.4, poses=ps, extra=ex, timer=dict(x=SEAT_X["akira"] + 150, remain=15.0, label="15:00"))
    statement(ctx, "休憩の良し悪し ＝ 作業とスマホから、どれだけ離れたか", kin(t, L(1, "b") + 0.1, L(2, "a") + 0.2), y=200, size=42)
    for i, tx in enumerate(["スマホを見る5分 ＝ 休憩じゃない", "段取りを考え続ける15分 ＝ 休憩じゃない"]):
        k = kin(t, L(2 + i, "b") + 0.1, L(4, "a"))
        if k > 0:
            statement(ctx, tx, k, y=170 + i * 110, size=40, col=TEXT)
    rules = ["重い作業のあとは、10分を超えて休む", "スマホを置く", "作業の続きは頭から出す"]
    for i, tx in enumerate(rules):
        k = kin(t, L(4, "a") + 0.6 + i * 2.0)
        if k > 0:
            statement(ctx, tx, k, y=150 + i * 100, size=40)


sfx_at("s5_c05", (1, "b", 0.1, "ding", -8), (4, "a", 0.6, "pop", -8), (4, "a", 2.6, "pop", -8), (4, "a", 4.6, "pop", -8))


@cut("s5_c06")
def _(E, ctx, seg, t):
    L = seg.L
    lapse = L(1, "a") - 0.9
    if t < lapse:
        D = desk(takuya__phone="none", takuya__bag=1.0, **{f"{c}__label": "前半" for c in ORDER})
        ps = talk_poses(seg, t)
        wide(E, ctx, seg, t, D, tod="morning", clock=9.5, poses=ps, timer=dict(remain=15.0))
        senpai(ctx, seg, t, x=1720, y=1010, side=1, always=True)
        return
    # time-lapse → the timer rings again
    kk = lin(t, lapse, lapse + 0.6)
    timer_close(E, ctx, seg, t, remain=0.0, ring=pulse(t, lapse + 0.4, seg.dur + 2))
    clock_chip(E, ctx, "前半 20問　終了", kin(t, lapse + 0.2), x=960, y=236)
    dim(ctx, 0.5 * (1 - kk))
    senpai(ctx, seg, t, x=1600, y=1010, side=1, always=True)


sfx_at("s5_c06", (1, "a", -0.6, "rewind", -10), (1, "a", -0.4, "timer", -5))


@cut("s5_c07")
def _(E, ctx, seg, t):
    window_scene(ctx, t, "morning", backs=(("ryo", 420, 1.05), ("akira", 800, 1.05), ("miho", 1180, 1.05), ("takuya", 1560, 1.05)),
                 sway=0.8)


# ============================================================================ chapter banner (overlay, no extra time)
BANNER = {"s1": ("takuya", "第1章", "タクヤ編「5分だけ、のはずが」"), "s2": ("akira", "第2章", "アキラ編「止まらない男が止まった3分」"),
          "s3": ("ryo", "第3章", "リョウ編「一番いい点と、眠れない夜」"), "s4": ("miho", "第4章", "ミホ編「最下位スタートの15分」"),
          "s5": (None, "終盤", "翌朝の4席と最後の問いかけ")}


def chapter_banner(ctx, sec, tl, dur=3.8):
    if sec not in BANNER or tl < 0 or tl > dur:
        return
    cid, head, title = BANNER[sec]
    col = COL[cid] if cid else hexc("#7d8aa3")
    ki = ease_out(lin(tl, 0.0, 0.5)); ko = ease_in(lin(tl, dur - 0.5, dur))
    k = ki * (1 - ko)
    tw, th = text_size(title, 40, "K")
    hw, _ = text_size(head, 30, "K")
    w = tw + hw + 120
    x = 40 - (1 - ki) * (w + 60)
    ctx.save()
    rrect(ctx, x, 36, w, 84, 20); ctx.set_source_rgba(0.04, 0.06, 0.11, 0.9 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], k); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, x + 14, 50, hw + 36, 56, 14); ctx.set_source_rgba(*shade(col, 0.85)[:3], k); ctx.fill()
    draw_text(ctx, head, x + 32 + hw / 2, 78, 30, TEXT, "K", alpha=k)
    draw_text(ctx, title, x + hw + 76, 78, 40, TEXT, "K", anchor="l", alpha=k, stroke=3, stroke_col=INK)
    ctx.restore()


# ============================================================================ frame
class Part:
    def __init__(self, E, part):
        self.E, self.part = E, part
        self.segs = segments(part)
        self.dur = PLAN[part]["dur"]
        self.sec_start = {}
        for s in self.segs:
            sec = CUTS[s.key]["sec"]
            self.sec_start.setdefault(sec, s.t0)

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
        CUT_FN[s.key](self.E, ctx, s, tl)
        d = min(lin(tl, 0, 0.18), 1 - lin(tl, s.dur - 0.12, s.dur))
        if self.part == "pre" and s is self.segs[0]:
            d = min(1 - lin(tl, s.dur - 0.12, s.dur), 1.0)
        if s is self.segs[-1] and self.part == "main":
            d = min(lin(tl, 0, 0.18), 1.0)       # hold the last still (no dip into the ED)
        if d < 1:
            ctx.set_source_rgba(0, 0, 0, 0.55 * (1 - d)); ctx.rectangle(0, 0, W, H); ctx.fill()
        if self.part == "main":
            sec = CUTS[s.key]["sec"]
            chapter_banner(ctx, sec, t - self.sec_start[sec])
        draw_subtitle(self.E, ctx, self.part, t)
        return surf

    def sfx(self):
        """(time, name, gain) for the whole part."""
        out = []
        for s in self.segs:
            for (li, which, off, nm, g) in SFX.get(s.key, []):
                if li is None:
                    tt = s.t0 + which + off
                else:
                    tt = s.t0 + s.L(li, which) + off
                out.append((tt, nm, g))
        if self.part == "main":
            for sec, t0 in self.sec_start.items():
                if sec in BANNER:
                    out.append((t0 + 0.05, "chapter", -9))
        return sorted(out)

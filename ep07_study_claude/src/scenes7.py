"""Episode 7「勉強・スキル習得の『やったつもり』」 — cut-driven scenes.  Every cut of script.json has a draw function; times come
from build/plan.json (line start/end on the assembled audio).  Parts: 'pre' (導入, before the OP) and 'main' (第1章〜終盤 + 2.5 s tail).
Story scores are always written as ○/30 (or 順位); research numbers are percentages, and the two never share a screen."""
import json
from base3 import bubble, box, arrow, cam_path, world_to_screen
from engine import *
from props3 import RED, NAVY_TXT
from world7 import *

PLAN = json.load(open(os.path.join(ROOT, "build", "plan.json")))
SEC = {s["section_id"]: s for s in SCRIPT["sections"]}
CUTS = {c["cut_id"]: dict(c, sec=s["section_id"]) for s in SCRIPT["sections"] for c in s["cuts"]}
LINE = {l["line_id"]: l for c in CUTS.values() for l in c["lines"]}
SPK = {"リョウ": "ryo", "アキラ": "akira", "ミホ": "miho", "タクヤ": "takuya", "先輩": "senpai", "講師": "lecturer"}
ACCENT = hexc("#e0b13e")            # diagram accent (script: yellow #e0b13e)
GOLD = hexc("#ffd84d")
BAR5 = hexc("#8fb8e6")              # "5分後" bars
GREY = hexc("#8a96ab")
ORANGE_TINT = (1.0, 0.52, 0.18, 0.13)

CITE = {
    "s0_c04": "出典：Roediger & Karpicke (2006), Psychological Science",
    "s1_c04": "出典：Roediger & Karpicke (2006), Psychological Science",
    "s1_c06": "出典：Karpicke, Butler & Roediger (2009), Memory",
    "s1_c07": "出典：Dunlosky et al. (2013), Psychological Science in the Public Interest",
    "s2_c04": "出典：Karpicke & Roediger (2008), Science",
    "s4_c04": "出典：Carpenter, Wilford, Kornell & Mullaney (2013), Psychonomic Bulletin & Review",
    "s5_c03": "出典：Kornell (2009), Applied Cognitive Psychology",
    "s5_c05": "出典：Karpicke & Roediger (2008), Science",
}
SENPAI = Character("senpai")
LECT = Character("lecturer")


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
    base = spk.replace("（心の声）", "").replace("（動画の中）", "")
    cid = SPK.get(base)
    return (COL[cid] if cid in COL else hexc("#7d8798")), spk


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
            base = l["speaker"].replace("（心の声）", "").replace("（動画の中）", "")
            return SPK.get(base), l["speaker"]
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


def pose1(seg, t, cid, expr="neutral"):
    p = default_pose(); p["expr"] = expr; p["bob"] = idle(t, cid)
    if talking(seg, t, cid):
        p["mouth"] = mouth(t)
    return p


def sig(ps, cid, t, t0, d=1.6):
    signature(cid, ps[cid], lin(t, t0, t0 + d))


def sig1(p, cid, t, t0, d=1.6):
    signature(cid, p, lin(t, t0, t0 + d))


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


def clock_chip(E, ctx, text, k, x=1720, y=150):
    if k <= 0:
        return
    tw, th = text_size(text, 38, "K")
    rrect(ctx, x - tw / 2 - 26, y - th / 2 - 12, tw + 52, th + 24, 18)
    ctx.set_source_rgba(0.04, 0.06, 0.11, 0.85 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*MUTED[:3], 0.8 * k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x, y, 38, TEXT, "K", alpha=k)


def q_chip(ctx, text, x, y, k, col=hexc("#2c3d5a"), size=30):
    if k <= 0:
        return
    tw, th = text_size(text, size, "K")
    ctx.save(); ctx.translate(x, y + (1 - k) * 10)
    rrect(ctx, -tw / 2 - 18, -th / 2 - 9, tw + 36, th + 18, (th + 18) / 2)
    ctx.set_source_rgba(*col[:3], 0.95 * k); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, 0, 0, size, TEXT, "K", alpha=k)
    ctx.restore()


def label(ctx, text, x, y, size=30, col=TEXT, k=1.0, anchor="c", weight="K"):
    if k > 0:
        draw_text(ctx, text, x, y + (1 - k) * 10, size, col, weight, anchor=anchor, alpha=k)


def cite(ctx, text, k=1.0, box=FULL_BOX):
    """small citation, always at the bottom of the panel."""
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


def dpanel(ctx, key, title="", tag="", k=1.0):
    panel(ctx, k, title, tag)
    cite(ctx, CITE.get(key, ""), k)


def slot(ctx, x, y, w, h, k=1.0, filled=0.0):
    """白紙の枠 (dashed blank frame) that an item drops into."""
    if k <= 0:
        return
    rrect(ctx, x, y, w, h, 16)
    ctx.set_source_rgba(1, 1, 1, 0.04 * k + 0.05 * filled); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.35 * k); ctx.set_line_width(2.5); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])


def tag_box(ctx, text, x, y, k, col=ACCENT, size=30, anchor="c", fill=None):
    """a filled label card (札)."""
    if k <= 0:
        return
    tw, th = text_size(text, size, "K")
    x0 = x - tw / 2 - 22 if anchor == "c" else x
    ctx.save(); ctx.translate(0, (1 - k) * -14)
    rrect(ctx, x0, y - th / 2 - 12, tw + 44, th + 24, 12)
    ctx.set_source_rgba(*(fill or shade(col, 0.42))[:3], 0.97 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x0 + 22 + tw / 2, y, size, TEXT, "K", alpha=k)
    ctx.restore()


def vbar(ctx, x, base, w, hmax, frac, col, k, value="", name="", vcol=TEXT, hatch=False):
    """vertical bar growing from the base (never shrinks)."""
    if k <= 0:
        return
    h = hmax * frac * ease_out(k)
    rrect(ctx, x - w / 2, base - h, w, h, 8)
    ctx.set_source_rgba(*col[:3], 0.95); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], 1); ctx.set_line_width(3); ctx.stroke()
    if hatch and h > 8:
        ctx.save(); rrect(ctx, x - w / 2, base - h, w, h, 8); ctx.clip()
        for i in range(-20, 40):
            line(ctx, [(x - w / 2 + i * 16, base), (x - w / 2 + i * 16 + 60, base - 60 * 1)], shade(col, 0.8), 3)
        ctx.restore()
    if value:
        draw_text(ctx, value, x, base - h - 28, 34, vcol, "K", alpha=k)
    if name:
        draw_text(ctx, name, x, base + 32, 26, MUTED, "K", alpha=k)


def dim(ctx, a):
    if a > 0:
        ctx.set_source_rgba(0.02, 0.03, 0.06, a); ctx.rectangle(0, 0, W, H); ctx.fill()


def black(ctx, a):
    if a > 0:
        ctx.set_source_rgba(0, 0, 0, a); ctx.rectangle(0, 0, W, H); ctx.fill()


# ----------------------------------------------------------------------------- 先輩 / busts (screen space)
def senpai_span(seg):
    idx = [i for i, l in enumerate(seg.lines) if l["speaker"] == "先輩"]
    if not idx:
        return None
    return seg.L(idx[0], "a") - 0.7, seg.L(idx[-1], "b") + 1.4


def senpai(ctx, seg, t, x=190, y=1000, s=1.0, expr="calm", always=False, tilt=0.0, pose=None, side=-1, span=None):
    sp = span or senpai_span(seg)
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
    C = E.C[cid] if cid in E.C else (SENPAI if cid == "senpai" else LECT)
    ctx.save(); ctx.translate(x, y + (1 - k) * 60); ctx.scale(s, s); ctx.push_group()
    C.draw_body(ctx, 0, p, t, y=0); C.draw_arms(ctx, 0, p, t, y=0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def pose_write(p, t, speed=1.0, stop=False):
    p["hr_shape"] = "pen"
    if stop:
        p["hr"] = (34, -30)
    else:
        p["hr"] = (30 + 8 * math.sin(t * 9 * speed), -28 + 3 * math.sin(t * 17 * speed))
    p["look"] = (0, 7)


def pose_read(p, t):
    p["hl"] = (-60, -40); p["hr"] = (60, -40); p["look"] = (0, 8)


def pose_hold(p, y=-110):
    """both hands up holding something (tablet / phone) at chest height."""
    p["hl"] = (-40, y); p["hr"] = (40, y - 4); p["look"] = (0, 8)


# ============================================================================ desks (classroom, world space)
def desk7(**over):
    d = {c: dict(read=0.0, hl=0.0, rdown=False, rx=-110, rmarks=0, a4=0.0, rows=0.0, date="", marks=(), first=0.0, mk=0.0, caps=0.0,
                 note=0.0, tally=0, nclosed=0.0, sheet_in=0.0, cards=0.0, ncards=30, band=0, ctop="", tab=0.0, tmode="video",
                 tab_t=0.0, pred=0.0, stack=0.0, scard=0.0, a4b=0.0, rowsb=0.0, dateb="") for c in ORDER}
    for k, v in over.items():
        cid, key = k.split("__")
        d[cid][key] = v
    return d


PERSP = 0.55


def draw_desk7(cx, D, t):
    for cid in ORDER:
        x, s = SEAT_X[cid], D[cid]
        i = ORDER.index(cid)
        y = DESK_Y + 32
        if s["note"]:
            summary_note(cx, x - 120, y, 0.36, tally_n=s["tally"], alpha=s["note"], closed=s["nclosed"], sheet_in=s["sheet_in"], persp=PERSP)
        if s["read"]:
            reading(cx, x + s["rx"], y, 0.42, hl=s["hl"], alpha=s["read"], face_down=s["rdown"], marks=s["rmarks"], persp=PERSP, rot=(-0.06, 0.04, -0.03, 0.05)[i])
        if s["a4"]:
            a4(cx, x + 10, y, 0.42, rows=s["rows"], date=s["date"], marks=s["marks"], alpha=s["a4"], persp=PERSP, seed=i + 1,
               first_line=s["first"], rot=(0.02, -0.03, 0.03, -0.02)[i])
        if s["a4b"]:
            a4(cx, x + 110, y, 0.42, rows=s["rowsb"], date=s["dateb"], alpha=s["a4b"], persp=PERSP, seed=i + 7, rot=0.05)
        if s["stack"]:
            clip_stack(cx, x + 10, y + 4, 0.42, alpha=s["stack"], card=s["scard"])
        if s["mk"]:
            markers3(cx, x + 90, y + 6, 0.55, caps_off=s["caps"], alpha=s["mk"])
        if s["cards"]:
            card_stack(cx, x + 130, y, 0.3, n=s["ncards"], band=s["band"], top=s["ctop"], alpha=s["cards"], persp=PERSP)
        if s["pred"]:
            pred_card(cx, x - 20, y + 6, 0.42, alpha=s["pred"])
        if s["tab"]:
            cx.save(); cx.translate(x + 140, y - 6); cx.scale(1, 0.62)
            mode = s["tmode"]
            tablet(cx, 0, 0, 170, 116, alpha=s["tab"], face_down=(mode == "down"),
                   content=lect_screen(s["tab_t"], talk=(mode == "video"), frozen=(mode == "paused")) if mode in ("video", "paused") else
                   (search_screen(1.0, 3) if mode == "list" else None), paused=(mode == "paused"))
            cx.restore()


def classroom(E, ctx, seg, t, D, cam=CAM_FULL, poses=None, clock=16.0, tod="day", top=None, seats=None, behind_x=None, extra=None,
              glow=None):
    ps = poses or talk_poses(seg, t)
    sp, raw = speaking(seg, t)
    gl = dict(glow or {})
    if sp in ORDER:
        gl[sp] = max(gl.get(sp, 0), 0.5)

    def behind(cx):
        class_windows(cx, t, tod)
        for c, k in gl.items():
            if k > 0:
                radial_glow(cx, SEAT_X[c], DESK_Y - 250, 280, COL[c], 0.4 * k)
        if behind_x:
            behind_x(cx)

    def on_desk(cx):
        draw_desk7(cx, D, t)
        if extra:
            extra(cx)

    E.world(ctx, cam, t, poses=ps, seats=ORDER if seats is None else seats, behind=behind, on_desk=on_desk, top=top, clock=clock, plates=0.0)
    if tod == "evening":
        ctx.set_source_rgba(*ORANGE_TINT); ctx.rectangle(0, 0, W, H); ctx.fill()


def focus_cam(cid, z=1.7, sx=480, sy=540, dx=0, wy=560):
    return (z, SEAT_X[cid] + dx, wy, sx, sy)


def two_cam(c1, c2, z=1.45, sy=560):
    return (z, (SEAT_X[c1] + SEAT_X[c2]) / 2, 560, 960, sy)


def desk_cam(cid, z=3.0, dx=0):
    return (z, SEAT_X[cid] + dx, DESK_Y + 30, 960, 520)


def screen_of(cam, cid, dy=-420):
    return world_to_screen(cam, SEAT_X[cid], DESK_Y + dy)


# ============================================================================ screen-space pieces
def wood_top(ctx, tint=None):
    """top-down desk surface filling the frame."""
    ctx.set_source_rgba(*WOOD_TOP); ctx.paint()
    rnd = random.Random(5)
    for i in range(26):
        y = rnd.uniform(0, H); x = rnd.uniform(-200, W)
        line(ctx, [(x, y), (x + rnd.uniform(300, 900), y + rnd.uniform(-6, 6))], shade(WOOD_TOP, 0.9), rnd.uniform(2, 5))
    g = cairo.RadialGradient(960, 540, 200, 960, 540, 1300)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(g); ctx.paint()
    if tint:
        ctx.set_source_rgba(*tint); ctx.paint()


def hand_pen(ctx, x, y, s=1.0, col=None, t=0.0, moving=0.0, left=False):
    """hand holding a pen, nib at (x, y); sleeve comes from bottom right (or left)."""
    col = col or COL["ryo"]
    dx = moving * 14 * math.sin(t * 9); dy = moving * 4 * math.sin(t * 17)
    ctx.save(); ctx.translate(x + dx, y + dy); ctx.scale(-s if left else s, s)
    # sleeve
    ctx.move_to(78, -26); ctx.line_to(300, 196); ctx.line_to(236, 260); ctx.line_to(14, 38); ctx.close_path(); fill_stroke(ctx, col, INK, 5)
    ctx.move_to(78, -26); ctx.line_to(102, -2); ctx.line_to(38, 62); ctx.line_to(14, 38); ctx.close_path(); fill_stroke(ctx, shade(col, 1.25), INK, 4)
    # pen
    line(ctx, [(0, 0), (64, -150)], INK, 16); line(ctx, [(4, -10), (64, -150)], hexc("#3a4766"), 10)
    ctx.move_to(-3, 2); ctx.line_to(8, -20); ctx.line_to(14, -16); ctx.close_path(); ctx.set_source_rgba(*INK); ctx.fill()
    # hand
    ellipse(ctx, 48, -30, 52, 40); fill_stroke(ctx, SKIN, INK, 4.5)
    ctx.move_to(14, -44); ctx.curve_to(4, -36, 2, -24, 12, -16); ctx.set_source_rgba(*SKIN_SH); ctx.set_line_width(4); ctx.stroke()
    for k in range(3):
        line(ctx, [(46 + k * 14, 4), (52 + k * 14, -8)], SKIN_SH, 3)
    ctx.restore()


def haze(ctx, x, y, w, h, a):
    """fake shallow depth of field: soften an area with a translucent wash."""
    if a <= 0:
        return
    for i in range(3):
        rrect(ctx, x - i * 8, y - i * 8, w + i * 16, h + i * 16, 30)
        ctx.set_source_rgba(*WOOD_TOP[:3], 0.22 * a); ctx.fill()


def anglerfish(ctx, x, y, s=1.0, glow=1.0, alpha=1.0):
    """a simple, friendly deep-sea fish with a glowing lure (diagram icon)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    radial_glow(ctx, 40, -120, 70, hexc("#fff3a8"), 0.7 * glow)
    ctx.move_to(-100, 0); ctx.curve_to(-100, -70, 40, -80, 80, -20); ctx.line_to(96, 6); ctx.curve_to(40, 60, -100, 60, -100, 0)
    ctx.close_path(); fill_stroke(ctx, hexc("#5a5f7a"), INK, 4)
    ctx.move_to(-100, 0); ctx.line_to(-150, -40); ctx.line_to(-150, 40); ctx.close_path(); fill_stroke(ctx, hexc("#4a4f68"), INK, 4)
    ctx.move_to(50, -50); ctx.curve_to(40, -110, 20, -130, 40, -120); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    circle(ctx, 40, -122, 12); fill_stroke(ctx, hexc("#fff3a8"), INK, 3)
    circle(ctx, 30, -24, 9); fill_stroke(ctx, hexc("#ffffff"), INK, 3)
    circle(ctx, 32, -24, 4); ctx.set_source_rgba(*INK); ctx.fill()
    for k in range(4):
        ctx.move_to(60 + k * 8, 2); ctx.line_to(64 + k * 8, 14); ctx.line_to(68 + k * 8, 2); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def lect_screen(t, talk=False, frozen=False, board_k=0.0, t_freeze=3.21):
    """content fn for tablet(): the fictional lecturer (series style), optional mini board with the fish."""
    def fn(ctx, sx, sy, sw, sh):
        g = cairo.LinearGradient(0, sy, 0, sy + sh)
        g.add_color_stop_rgba(0, *hexc("#cfdcec")); g.add_color_stop_rgba(1, *hexc("#a9bad1"))
        ctx.set_source(g); ctx.rectangle(sx, sy, sw, sh); ctx.fill()
        if board_k > 0:
            bx, by, bw, bh = sx + sw * 0.56, sy + sh * 0.1, sw * 0.4, sh * 0.5
            ctx.push_group()
            board(ctx, bx, by, bw, bh)
            anglerfish(ctx, bx + bw * 0.55, by + bh * 0.62, bh / 300)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(board_k)
        p = default_pose(); p["expr"] = "happy"
        tt = t_freeze if frozen else t
        p["bob"] = 0 if frozen else idle(t, "lecturer")
        if frozen:
            p["mouth"] = "o"; p["blink"] = 1.0
        elif talk:
            p["mouth"] = mouth(t)
            p["hr"] = (70 + 14 * math.sin(t * 2.3), -120 + 10 * math.sin(t * 1.7)); p["hr_shape"] = "open"
        sc = sh / 400
        ctx.save(); ctx.translate(sx + sw * (0.3 if board_k > 0 else 0.5), sy + sh + 30 * sc); ctx.scale(sc, sc)
        LECT.draw_body(ctx, 0, p, tt, y=0); LECT.draw_arms(ctx, 0, p, tt, y=0)
        ctx.restore()
    return fn


def search_screen(k_list, n_rows=3, typed="深海の生き物　解説", watched=0, like=0.0):
    def fn(ctx, sx, sy, sw, sh):
        ctx.set_source_rgba(*hexc("#f4f6fa")); ctx.rectangle(sx, sy, sw, sh); ctx.fill()
        u = sh / 300
        rrect(ctx, sx + 14 * u, sy + 12 * u, sw - 28 * u, 34 * u, 17 * u); fill_stroke(ctx, hexc("#ffffff"), hexc("#9aa6b8"), 2)
        draw_text(ctx, "🔍 " if False else "検索：" + typed, sx + 30 * u, sy + 29 * u, 16 * u, NAVY_TXT, "B", anchor="l")
        for i in range(n_rows):
            kk = clamp(k_list * n_rows - i)
            if kk <= 0:
                continue
            y = sy + 60 * u + i * 76 * u
            ctx.push_group()
            ctx.rectangle(sx + 14 * u, y, 110 * u, 64 * u); ctx.set_source_rgba(*hexc("#a9bad1")); ctx.fill()
            ctx.save(); ctx.rectangle(sx + 14 * u, y, 110 * u, 64 * u); ctx.clip()
            lect_screen(1.0 + i, frozen=True)(ctx, sx + 14 * u, y, 110 * u, 64 * u); ctx.restore()
            draw_text(ctx, f"深海の生き物　解説 {i + 1}", sx + 136 * u, y + 20 * u, 15 * u, NAVY_TXT, "B", anchor="l")
            line(ctx, [(sx + 136 * u, y + 44 * u), (sx + 136 * u + 120 * u, y + 44 * u)], hexc("#b9c2d0"), 5 * u)
            if watched > i:
                rrect(ctx, sx + 14 * u, y + 56 * u, 110 * u, 8 * u, 2); ctx.set_source_rgba(*hexc("#e0524a")); ctx.fill()
                draw_text(ctx, "視聴済み", sx + sw - 60 * u, y + 20 * u, 13 * u, hexc("#4fa37a"), "K")
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kk)
        if like > 0:
            rrect(ctx, sx + sw - 110 * u, sy + sh - 42 * u, 96 * u, 30 * u, 15 * u); fill_stroke(ctx, hexc("#3f7fc4"), INK, 2)
            draw_text(ctx, "いいね", sx + sw - 62 * u, sy + sh - 27 * u, 15 * u, TEXT, "K", alpha=like)
    return fn


def big_tablet(ctx, x, y, w, content, alpha=1.0, paused=False, progress=None, speed=None):
    h = w * 0.68
    tablet(ctx, x, y, w, h, alpha=alpha, content=content, paused=paused, progress=progress)
    if speed and alpha > 0:
        q_chip(ctx, speed, x + w / 2 - 70, y - h / 2 + 50, alpha, col=hexc("#1e222b"), size=26)


def bread(ctx, x, y, s=1.0, rot=-0.3):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -50, -22, 100, 44, 20); fill_stroke(ctx, hexc("#e2b36a"), INK, 4)
    for k in range(3):
        line(ctx, [(-28 + k * 22, -12), (-20 + k * 22, 10)], hexc("#b9853f"), 3)
    ctx.restore()


def tea_bottle(ctx, x, y, s=1.0, level=0.9):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -34, -200, 68, 200, 16); ctx.set_source_rgba(0.85, 0.92, 0.98, 0.5); ctx.fill()
    hh = 180 * level
    rrect(ctx, -30, -hh - 6, 60, hh, 12); ctx.set_source_rgba(*hexc("#c98a3c")[:3], 0.85); ctx.fill()
    rrect(ctx, -34, -200, 68, 200, 16); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, -18, -232, 36, 34, 6); fill_stroke(ctx, hexc("#4fa37a"), INK, 4)
    ctx.rectangle(-34, -140, 68, 56); fill_stroke(ctx, hexc("#f0e6c8"), INK, 3)
    draw_text(ctx, "麦茶", 0, -112, 20, hexc("#6b4a2a"), "K")
    ctx.restore()


def lunch_plate(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 0, 130, 44); fill_stroke(ctx, hexc("#f8f9fb"), INK, 4)
    for dx in (-40, 34):
        ctx.move_to(dx - 36, 10); ctx.line_to(dx, -44); ctx.line_to(dx + 36, 10); ctx.close_path(); fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
        ctx.rectangle(dx - 18, -6, 36, 16); ctx.set_source_rgba(*hexc("#22303f")); ctx.fill()
    ctx.restore()


def chat_phone(ctx, x, y, w, msgs, typed="", typing=0.0, alpha=1.0, read=0.0, stamp=0.0, notif=0.0, title="先輩"):
    """big phone (screen) with a chat; msgs: [(side 'l'|'r', text, k)]."""
    h = w * 1.9
    ctx.save(); ctx.push_group()
    rrect(ctx, x - w / 2, y - h / 2, w, h, 54); fill_stroke(ctx, hexc("#1e222b"), INK, 6)
    sx, sy, sw, sh = x - w / 2 + 22, y - h / 2 + 60, w - 44, h - 120
    rrect(ctx, sx, sy, sw, sh, 22); ctx.set_source_rgba(*hexc("#dfe8f3")); ctx.fill()
    ctx.rectangle(sx, sy, sw, 64); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    draw_text(ctx, title, sx + sw / 2, sy + 32, 28, TEXT, "K")
    yy = sy + 100
    for side, text, k in msgs:
        if k <= 0:
            continue
        lines_ = text.split("\n")
        tw = max(text_size(l, 26, "B")[0] for l in lines_)
        bh = 40 * len(lines_) + 26
        bw = tw + 40
        bx = sx + 20 if side == "l" else sx + sw - 20 - bw
        rrect(ctx, bx, yy + (1 - k) * 20, bw, bh, 20)
        ctx.set_source_rgba(*(hexc("#ffffff") if side == "l" else hexc("#bfe6a8"))[:3], k); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(2.5); ctx.stroke()
        for j, l in enumerate(lines_):
            draw_text(ctx, l, bx + 20, yy + 33 + j * 40 + (1 - k) * 20, 26, NAVY_TXT, "B", anchor="l", alpha=k)
        if side == "r" and read > 0:
            draw_text(ctx, "既読", bx - 12, yy + bh - 12, 20, hexc("#6b7487"), "B", anchor="r", alpha=read)
        yy += bh + 26
    if stamp > 0:
        ss = back_out(clamp(stamp))
        ctx.save(); ctx.translate(sx + 90, yy + 70); ctx.scale(ss, ss)
        circle(ctx, 0, 0, 62); fill_stroke(ctx, hexc("#ffd84d"), INK, 4)
        for dx in (-20, 20):
            ellipse(ctx, dx, -10, 6, 10); ctx.set_source_rgba(*INK); ctx.fill()
        ctx.move_to(-26, 16); ctx.curve_to(-12, 34, 12, 34, 26, 16); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
    # input bar
    rrect(ctx, sx + 14, sy + sh - 74, sw - 28, 58, 29); fill_stroke(ctx, hexc("#ffffff"), hexc("#9aa6b8"), 2)
    if typed:
        tx = typed
        while text_size(tx, 24, "B")[0] > sw - 80 and len(tx) > 1:
            tx = tx[1:]
        draw_text(ctx, tx, sx + 36, sy + sh - 45, 24, NAVY_TXT, "B", anchor="l")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def ff_marks(ctx, t, k, x=960, y=150, text="早送り"):
    """▶▶ fast-forward chip."""
    if k <= 0:
        return
    tw, th = text_size(text, 34, "K")
    rrect(ctx, x - tw / 2 - 80, y - 32, tw + 160, 64, 32); ctx.set_source_rgba(0.04, 0.06, 0.11, 0.85 * k); ctx.fill()
    for j in range(2):
        xx = x - tw / 2 - 58 + j * 22
        ctx.move_to(xx, y - 16); ctx.line_to(xx + 20, y); ctx.line_to(xx, y + 16); ctx.close_path()
        ctx.set_source_rgba(*GOLD[:3], k * (0.5 + 0.5 * (int(t * 6) % 2 == j))); ctx.fill()
    draw_text(ctx, text, x + 20, y, 34, TEXT, "K", alpha=k)


def streaks(ctx, t, k, seed=0):
    """rewind streaks."""
    if k <= 0:
        return
    rnd = random.Random(int(t * 20) + seed)
    for i in range(26):
        y = rnd.uniform(0, H); w = rnd.uniform(200, 900); x = rnd.uniform(-200, W)
        ctx.rectangle(x, y, w, rnd.uniform(2, 6)); ctx.set_source_rgba(1, 1, 1, 0.25 * k); ctx.fill()
    ctx.set_source_rgba(0.6, 0.75, 1.0, 0.10 * k); ctx.paint()


# ----------------------------------------------------------------------------- generic close shots (screen space)
def seat_close(E, ctx, t, cid, pose, table_y=640, bx=760, s=1.3, tod="day", clock=None, bg="class", room_who=None, lamp=1.0,
               items=None, others=(), kitchen_tod="morning"):
    """one character behind a table edge. items(ctx) draws things on the table (screen space)."""
    if bg == "class":
        wx = min(max(SEAT_X[cid], bx / 1.45), 1920 - (1920 - bx) / 1.45)
        E.world(ctx, (1.45, wx, 430, bx, 420), t, poses={}, seats=[],
                behind=lambda cx: class_windows(cx, t, tod), clock=clock, plates=0.0)
        dim(ctx, 0.18)
        if tod == "evening":
            ctx.set_source_rgba(*ORANGE_TINT); ctx.paint()
    elif bg == "room":
        home_room(ctx, t, who=room_who or cid, lamp=lamp)
        desk_lamp(ctx, 220, table_y + 10, 1.1, on=lamp)
    elif bg == "kitchen":
        kitchen(ctx, t, kitchen_tod)
    elif bg == "library":
        library(ctx, t)
    for (oc, ox, os_, op) in others:
        bust(E, ctx, oc, ox, table_y + 66 * os_, os_, t, pose=op)
    bust(E, ctx, cid, bx, table_y + 66 * s, s, t, pose=pose)
    table_top(ctx, table_y)
    if items:
        items(ctx)


def room_dark(ctx, a):
    if a > 0:
        ctx.set_source_rgba(0.01, 0.02, 0.05, a); ctx.paint()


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
def pen_close(E, ctx, t, ryo_rows=0.4, miho_rows=3.0, focus_miho=0.0, ryo_move=0.0, ghost=0.0, tint=None, zoom=1.0):
    """the stopped pen: Ryo's hand over his blank sheet; Miho's desk in the back (hazy until focus_miho)."""
    ctx.save(); ctx.translate(760, 520); ctx.scale(zoom, zoom); ctx.translate(-760, -520)
    wood_top(ctx)
    # Miho, in the back (top right)
    a4(ctx, 1560, 300, 1.2, rows=miho_rows, seed=3, rot=0.04)
    row = int(miho_rows) % 10
    nib_x = 1560 - 104 * 1.2 + 20 + (miho_rows % 1.0) * 150
    hand_pen(ctx, nib_x, 300 + (-148.5 + 52 + row * 23) * 1.2, 0.75, COL["miho"], t, moving=1.0, left=False)
    haze(ctx, 1380, 80, 520, 460, 1.0 - focus_miho)
    # Ryo, in front
    a4(ctx, 760, 520, 2.4, rows=ryo_rows, seed=1, rot=-0.03)
    if ghost > 0:
        reading(ctx, 760, 520, 2.3, hl=0.8, alpha=ghost * 0.4, rot=-0.03)
    hand_pen(ctx, 650 + 60 * ryo_rows, 360, 1.3, COL["ryo"], t, moving=ryo_move)
    haze(ctx, 420, 120, 760, 880, 0.55 * focus_miho)
    ctx.restore()
    if tint:
        ctx.set_source_rgba(*tint); ctx.paint()


@cut("s0_c01")
def _(E, ctx, seg, t):
    t_close = seg.L(1, "a") + 1.0
    t_rw = seg.dur - 1.3
    if t < t_close:
        D = desk7(**{f"{c}__a4": 1.0 for c in ORDER}, **{f"{c}__rows": 0.2 + 0.25 * t * (c != "ryo") for c in ORDER})
        ps = talk_poses(seg, t)
        for c in ORDER:
            pose_write(ps[c], t + ORDER.index(c), 0.9, stop=(c == "ryo" and t > 0.8))
        ps["ryo"]["expr"] = "worried"
        cam = cam_path(t, [(0.6, t_close, focus_cam("ryo", z=2.2, sx=760, wy=620))])
        classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.0)
        clock_chip(E, ctx, "翌週の金曜 16:00", kin(t, 0.1), x=1560)
        senpai(ctx, seg, t, x=1720, y=1010, s=0.95, side=1)
        return
    fm = ease(lin(t, seg.L(3, "a"), seg.L(3, "a") + 1.2))
    pen_close(E, ctx, t, ryo_rows=0.35, miho_rows=3.0 + 0.45 * (t - t_close), focus_miho=fm, zoom=1.0 + 0.04 * lin(t, t_close, t_rw))
    if t > t_rw:
        k = lin(t, t_rw, seg.dur)
        if k > 0.45:
            wood_top(ctx)
            kk = lin(k, 0.45, 0.85)
            reading(ctx, 760, 520, 2.3, hl=1.0 - 0.6 * kk, alpha=kk, rot=-0.03)
            markers3(ctx, 1150, 720, 1.4, caps_off=1.0, alpha=kk)
        streaks(ctx, t, math.sin(math.pi * k))
        ff_marks(ctx, t, math.sin(math.pi * k), text="巻き戻し")


sfx_at("s0_c01", (0, "a", -0.1, "desk_bell", -9), (None, 0.4, 0, "draw", -12), (3, "a", 0.2, "draw", -12),
       (None, 16.5, 0, "rewind", -6))


@cut("s0_c02")
def _(E, ctx, seg, t):
    m0 = seg.L(1, "a") + 0.6
    fk = lin(t, m0, seg.dur)
    D = desk7(**{f"{c}__read": kin(t, 0.5 + 0.35 * ORDER.index(c)) for c in ORDER})
    D["ryo"]["hl"] = fk; D["ryo"]["mk"] = 1.0 if fk > 0 else 0.0; D["ryo"]["caps"] = 1.0
    if fk > 0.2:
        D["miho"]["rdown"] = True; D["miho"]["rx"] = -170; D["miho"]["a4"] = 1.0; D["miho"]["rows"] = 6 * lin(fk, 0.2, 1.0)
    D["akira"]["cards"] = 1.0 if fk > 0 else 0.0; D["akira"]["ncards"] = int(4 + 8 * fk)
    D["takuya"]["tab"] = 1.0 if fk > 0 else 0.0; D["takuya"]["tab_t"] = t
    ps = talk_poses(seg, t)
    if fk > 0:
        pose_read(ps["ryo"], t); ps["ryo"]["hr_shape"] = "pen"; ps["ryo"]["hr"] = (50 + 20 * math.sin(t * 14), -36)
        pose_write(ps["miho"], t, 1.6); pose_write(ps["akira"], t, 2.2); pose_hold(ps["takuya"], -60)
    classroom(E, ctx, seg, t, D, clock=16.0)
    clock_chip(E, ctx, "金曜 16:00", kin(t, 0.1), x=1600)
    senpai(ctx, seg, t, x=170, y=1010, s=0.92, span=(-1, m0))
    statement(ctx, "『深海の生き物』　覚えるポイント 30個", kin(t, seg.L(0, "b") + 0.15, m0), y=250, size=44)
    ff_marks(ctx, t, kin(t, m0, seg.dur + 1), y=250)


sfx_at("s0_c02", (None, 0.5, 0, "paper", -9), (None, 1.2, 0, "paper", -10), (None, 1.9, 0, "paper", -10),
       (0, "b", 0.15, "soft_pop", -9), (1, "a", 0.6, "whoosh", -10))


def board_ranks(ctx, k, x=330, y=110, w=1260, h=560, title="小テストの順位", rows=(("1位", "リョウ"), ("…", ""), ("4位", "ミホ")), size=56):
    board(ctx, x, y, w, h)
    label(ctx, title, x + w / 2, y + 80, 50, PEN_INK, clamp(k * 3))
    for i, (a, b) in enumerate(rows):
        kk = clamp(k * 3 - 1 - i * 0.6)
        label(ctx, a, x + w / 2 - 160, y + 200 + i * 110, size, PEN_INK, kk)
        label(ctx, b, x + w / 2 + 60, y + 200 + i * 110, size, COL.get({"リョウ": "ryo", "ミホ": "miho"}.get(b, "ryo"), PEN_INK), kk, anchor="l")


@cut("s0_c03")
def _(E, ctx, seg, t):
    bg_grad(ctx, WALL2, BG)
    board_ranks(ctx, lin(t, 0.2, 2.2))
    clock_chip(E, ctx, "16:35", kin(t, 0.1), x=1720, y=80)
    pm = pose1(seg, t, "miho", "calm"); sig1(pm, "miho", t, seg.L(0, "b") - 0.4)
    bust(E, ctx, "miho", 300, 1110, 0.95, t, pose=pm)
    pa = pose1(seg, t, "akira", "happy")
    bust(E, ctx, "akira", 1620, 1110, 0.95, t, pose=pa)


sfx_at("s0_c03", (None, 0.3, 0, "draw", -11), (None, 1.3, 0, "draw", -11))


@cut("s0_c04")
def _(E, ctx, seg, t):
    dpanel(ctx, seg.key, "すぐあとのテスト", "実験")
    label(ctx, "大学生180名／約260語の文章", 960, 200, 36, TEXT, kin(t, 0.5))
    label(ctx, "5分後に思い出せた割合", 960, 262, 30, MUTED, kin(t, 1.2))
    base, hm = 700, 380
    slot(ctx, 560, 300, 280, 420, kin(t, 0.2)); slot(ctx, 1080, 300, 280, 420, kin(t, 0.2))
    hi = kin(t, seg.L(1, "a"))
    if hi > 0:
        rrect(ctx, 590, base - hm * 0.83 - 10, 220, hm * 0.83 + 20, 12); ctx.set_source_rgba(*GOLD[:3], 0.9 * hi); ctx.set_line_width(6); ctx.stroke()
    vbar(ctx, 700, base, 200, hm, 0.83, BAR5, kin(t, 2.0, d=0.8), "83%", "")
    vbar(ctx, 1220, base, 200, hm, 0.71, BAR5, kin(t, 2.8, d=0.8), "71%", "")
    label(ctx, "読む×4回", 700, base + 40, 30, TEXT, kin(t, 2.0))
    label(ctx, "読む1回＋思い出す×3回", 1220, base + 40, 30, TEXT, kin(t, 2.8))
    tag_box(ctx, "少なくとも、この日は", 700, 800, hi)


sfx_at("s0_c04", (None, 2.0, 0, "pop", -10), (None, 2.8, 0, "pop", -10), (1, "a", 0.1, "ding", -9))


def envelope_close(ctx, t, k=1.0, zoom=1.0, sealed=1.0, open_k=0.0):
    ctx.set_source_rgba(0.03, 0.05, 0.09, 0.9 * k); ctx.paint()
    radial_glow(ctx, 960, 470, 520, hexc("#ffe7a8"), 0.18 * k)
    envelope(ctx, 960, 480, 1.9 * zoom, sealed=sealed, open_k=open_k, alpha=k)


@cut("s0_c05")
def _(E, ctx, seg, t):
    L = seg.L
    tw = L(1, "a")
    t_env = L(2, "a") - 0.3
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER})
    for i, c in enumerate(ORDER):
        D[c]["pred"] = kin(t, 1.2 + 0.6 * i) * (1 - lin(t, t_env - 0.4, t_env))
    ps = talk_poses(seg, t)
    starts = {"ryo": tw, "akira": tw + 0.1, "takuya": tw + 1.5, "miho": tw + 1.2}
    for c in ORDER:
        if starts[c] < t < t_env - 0.4:
            pose_write(ps[c], t + ORDER.index(c), 2.2 if c == "akira" else 1.0)
    sig(ps, "takuya", t, tw - 0.1, 1.4)
    if tw - 0.2 < t < starts["miho"]:
        ps["miho"]["expr"] = "puzzled"; ps["miho"]["look"] = (4, -4)
    ps["akira"]["expr"] = "determined"
    classroom(E, ctx, seg, t, D, clock=16.6)
    senpai(ctx, seg, t, x=170, y=1010, s=0.92)
    if t > t_env:
        k = kin(t, t_env)
        ctx.set_source_rgba(0.03, 0.05, 0.09, 0.6 * k); ctx.paint()
        ok = 1.0 - ease(lin(t, t_env + 1.0, t_env + 1.5))
        for i in range(4):
            u = ease(lin(t, t_env + 0.15 * i, t_env + 0.15 * i + 0.7))
            pred_card(ctx, 1180 + (i - 1.5) * 40, lerp(220, 470, u), 1.1, alpha=k * (1 - lin(u, 0.85, 1.0)), rot=(i - 1.5) * 0.05)
        envelope(ctx, 1180, 560, 1.5, sealed=kin(t, t_env + 1.6), open_k=ok, alpha=k)


sfx_at("s0_c05", (None, 1.2, 0, "card", -10), (None, 1.8, 0, "card", -11), (None, 2.4, 0, "card", -11), (None, 3.0, 0, "card", -11),
       (1, "a", 0.2, "draw", -11), (2, "a", 0.4, "paper", -8), (2, "a", 1.3, "stamp", -9))


@cut("s0_c06")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER})
    classroom(E, ctx, seg, t, D, clock=16.6)
    q_chip(ctx, "同じ読み物", 700, 250, kin(t, 0.3, L(1, "a")))
    q_chip(ctx, "同じ30分", 1220, 250, kin(t, 1.3, L(1, "a")))
    k = kin(t, L(1, "a"), L(2, "a"))
    sw = ease(lin(t, L(1, "a") + 1.6, L(1, "a") + 2.8))
    xr, xm = SEAT_X["ryo"], SEAT_X["miho"]
    q_chip(ctx, "1位", lerp(xr, xm, sw), 300 - 60 * math.sin(math.pi * sw), k, col=shade(COL["ryo"], 0.8), size=36)
    q_chip(ctx, "最下位", lerp(xm, xr, sw), 300 + 60 * math.sin(math.pi * sw), k, col=shade(COL["miho"], 0.8), size=36)
    te = L(2, "a") - 0.2
    if t > te:
        envelope_close(ctx, t, kin(t, te), zoom=1.0 + 0.08 * lin(t, te, seg.dur))


sfx_at("s0_c06", (1, "a", 1.6, "whoosh", -10), (2, "a", -0.2, "thud", -10))


# ============================================================================ chapter banner (overlay, no extra time)
BANNER = {"s1": ("ryo", "第1章", "リョウ「3色のマーカー」"), "s2": ("miho", "第2章", "ミホ「全部書けた月曜日」"),
          "s3": ("akira", "第3章", "アキラ「土曜日の10時間」"), "s4": ("takuya", "第4章", "タクヤ「1.5倍速の名講義」"),
          "s5": (None, "終盤", "翌週金曜「封筒の中の数字」")}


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
NO_DIP_IN = {"s0_c01"}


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
        ctx.save()
        CUT_FN[s.key](self.E, ctx, s, tl)
        ctx.restore()
        d = min(lin(tl, 0, 0.18), 1 - lin(tl, s.dur - 0.12, s.dur))
        if self.part == "pre" and s is self.segs[0]:
            d = min(1 - lin(tl, s.dur - 0.12, s.dur), 1.0)
        if s is self.segs[-1]:
            d = min(lin(tl, 0, 0.18), 1.0)       # hold the last still (no dip into the OP / ED)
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
                if 0 <= tt < self.dur:
                    out.append((tt, nm, g))
        if self.part == "main":
            for sec, t0 in self.sec_start.items():
                if sec in BANNER:
                    out.append((t0 + 0.05, "chapter", -9))
        return sorted(out)


# ----------------------------------------------------------------------------- 第1章 リョウ
def pose_table(p, write=False, t=0.0, speed=1.0, stop=False):
    """hands resting on the table edge in close shots (screen table at bust y - 86*s)."""
    p["hl"] = (-70, -84); p["hr"] = (70, -84); p["look"] = (0, 8)
    if write:
        p["hr_shape"] = "pen"
        p["hr"] = (60, -86) if stop else (56 + 10 * math.sin(t * 9 * speed), -86 + 3 * math.sin(t * 17 * speed))
    return p


def lap_k(t, a, d=2.0):
    return int(clamp((t - a) / d, 0, 3)) + 1


@cut("s1_c01")
def _(E, ctx, seg, t):
    L = seg.L
    a3 = L(3, "a")
    lap = 1 if t < a3 else min(4, 2 + int((t - a3) / 2.0))
    hl = ease(lin(t, a3, a3 + 4.5))
    p = pose1(seg, t, "ryo", "focus")
    pose_table(p, write=(a3 < t < a3 + 4.5), t=t)
    if t > L(4, "a"):
        p["expr"] = "happy"; p["look"] = (6 * math.sin(t * 5), 8)
    sig1(p, "ryo", t, seg.dur - 2.2, 1.6)
    if t > seg.dur - 0.7:
        p["head_dy"] = 6 * math.sin((t - seg.dur + 0.7) * 9)
    pa = pose1(seg, t, "akira", "happy")

    def items(cx):
        reading(cx, 700, 765, 1.25, hl=hl, persp=0.5, rot=-0.04)
        markers3(cx, 1020, 735, 1.4, caps_off=1.0 if t > a3 else 0.0)
    seat_close(E, ctx, t, "ryo", p, bx=700, s=1.3, clock=16.2, items=items,
               others=(("akira", 1560, 1.0, pa),) if t > L(5, "b") else ())
    q_chip(ctx, f"{lap}周目", 700, 210, kin(t, L(1, "a"), L(5, "a")), col=shade(COL["ryo"], 0.8), size=34)
    for i, (tx, c) in enumerate((("用語＝青", BLUE_M), ("数字＝赤", RED_M), ("大事＝黄", YEL_M))):
        q_chip(ctx, tx, 1480, 260 + i * 74, kin(t, L(2, "a") + 0.8 + 1.2 * i, L(3, "b")), col=shade(c, 0.75), size=32)
    ki = kin(t, L(5, "a") - 0.2, L(5, "b") + 0.8)
    if ki > 0:
        clock_chip(E, ctx, "16:30", ki, x=1720, y=150)
        bubble(ctx, "はい、小テスト", 1180, 110, 330, alpha=ki, size=34)
    q_chip(ctx, "小テスト 1位", 700, 210, kin(t, L(5, "b") + 0.1), col=shade(COL["ryo"], 0.8), size=34)


sfx_at("s1_c01", (3, "a", 0.0, "draw", -12), (3, "a", 2.0, "page", -11), (3, "a", 4.0, "page", -11),
       (5, "a", -0.1, "desk_bell", -10), (5, "b", 0.1, "ding", -9))


@cut("s1_c02")
def _(E, ctx, seg, t):
    L = seg.L
    a3 = L(3, "a")
    n = 0 if t < a3 else min(14, 3 + int((t - a3) / 0.9))
    p = pose1(seg, t, "ryo", "focus")
    pose_table(p, write=(L(1, "a") < t < L(1, "b")), t=t)
    if t > L(4, "a"):
        p["expr"] = "happy"

    def items(cx):
        reading(cx, 420, 770, 0.9, hl=1.0, persp=0.5, rot=0.08)
        summary_note(cx, 880, 770, 1.35, tally_n=n, persp=0.5, build=ease(lin(t, L(1, "a"), L(1, "b"))) if t < L(1, "b") else 1.0)
        markers3(cx, 1300, 735, 1.3, caps_off=1.0)
    seat_close(E, ctx, t, "ryo", p, bg="room", bx=820, s=1.3, items=items)
    clock_chip(E, ctx, "金曜 21:00", kin(t, 0.1), x=1680, y=80)
    k = kin(t, a3 - 0.2)
    if k > 0:      # magnifier on the 正の字 (count kept unreadable)
        ctx.save(); circle(ctx, 1560, 360, 170 * k); ctx.clip()
        ctx.set_source_rgba(*hexc("#fbfbf7")); ctx.paint()
        for dx, dy in ((0, 0), (5, 3), (-4, 5)):
            tally(ctx, 1450 + dx, 320 + dy, n, s=2.2, blur=True)
        ctx.set_source_rgba(0.98, 0.97, 0.94, 0.45); ctx.paint()
        ctx.restore()
        circle(ctx, 1560, 360, 170 * k); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()
    q_chip(ctx, "読み返すほど速くなる", 520, 230, kin(t, L(4, "a") + 0.3), col=shade(COL["ryo"], 0.8), size=32)
    q_chip(ctx, "速くなるほど自信がつく", 520, 310, kin(t, L(4, "a") + 2.0), col=shade(COL["ryo"], 0.8), size=32)


sfx_at("s1_c02", (1, "a", 0.3, "draw", -11), (3, "a", 0.0, "draw", -12), (3, "a", 1.8, "draw", -13))


@cut("s1_c03")
def _(E, ctx, seg, t):
    L = seg.L
    pr = pose1(seg, t, "ryo", "neutral"); pose_table(pr)
    pr["look"] = (6, 2) if t < L(5, "a") else (0, 8)
    sig1(pr, "ryo", t, L(3, "a"), 1.4)
    pm = pose1(seg, t, "miho", "calm"); pose_table(pm, write=t > L(5, "a"), t=t)
    if t < L(5, "a"):
        pm["look"] = (-6, 2)
    n = 14 + (t > L(5, "a") + 1.0)

    def items(cx):
        summary_note(cx, 600, 770, 1.2, tally_n=n, persp=0.5)
        reading(cx, 1300, 780, 0.85, face_down=True, persp=0.5, rot=0.1)
        a4(cx, 1430, 760, 0.95, rows=1.0 + 2.2 * lin(t, L(5, "a"), seg.dur), persp=0.5, seed=4, rot=-0.04)
    seat_close(E, ctx, t, "ryo", pr, bg="library", bx=560, s=1.2, items=items, others=(("miho", 1380, 1.2, pm),))
    clock_chip(E, ctx, "土曜 14:00　図書館", kin(t, 0.1), x=1560, y=80)


sfx_at("s1_c03", (5, "a", 0.3, "draw", -12), (5, "a", 1.0, "draw", -14))


@cut("s1_c04")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "読むだけ／思い出す", "実験")
    label(ctx, "大学生180名／約260語の文章／5分×4セット", 960, 200, 34, TEXT, kin(t, L(0, "b") + 0.1))
    xs = (420, 960, 1500)
    names = ("読む×4", "読む×3＋思い出す×1", "読む×1＋思い出す×3")
    appear = (L(1, "a") + 0.3, L(3, "a") + 0.3, L(2, "a") + 0.3)
    base, hm = 700, 320
    for i in range(3):
        slot(ctx, xs[i] - 200, 330, 400, 400, kin(t, 0.2))
        label(ctx, names[i], xs[i], base + 36, 30, TEXT, kin(t, appear[i]))
    label(ctx, "5分後に思い出せた割合", 960, 262, 30, BAR5, kin(t, L(4, "b") + 0.1, L(6, "a")))
    wk = L(6, "b") + 0.1
    label(ctx, "■ 5分後", 1560, 262, 26, BAR5, kin(t, wk)); label(ctx, "■ 1週間後", 1720, 262, 26, ACCENT, kin(t, wk))
    label(ctx, "1週間後に思い出せた割合", 960, 262, 30, ACCENT, kin(t, wk))
    v5, v7 = (0.83, 0.78, 0.71), (0.40, 0.56, 0.61)
    off = 55 * ease(lin(t, wk - 0.6, wk))
    for i in range(3):
        a = L(5, "a") + 0.2 + 1.0 * i
        vbar(ctx, xs[i] - off, base, 100, hm, v5[i], BAR5, kin(t, a, d=0.7), f"{int(v5[i] * 100)}%")
        vbar(ctx, xs[i] + 55, base, 100, hm, v7[i], ACCENT, kin(t, L(7, "a") + 0.6 * i, d=0.7), f"{int(v7[i] * 100)}%", hatch=True)
    k1 = kin(t, L(5, "a") + 0.4, L(7, "a") + 1.2)
    q_chip(ctx, "1位", xs[0] - off, base - hm * 0.83 - 74, k1, col=shade(BAR5, 0.55))
    q_chip(ctx, "1位", xs[2] + 55, base - hm * 0.61 - 74, kin(t, L(7, "a") + 2.2), col=shade(ACCENT, 0.55))
    label(ctx, "文章を見た回数（平均）　読む×4：14.2回／読む×1＋思い出す×3：3.4回", 900, 796, 28, TEXT, kin(t, L(9, "b") + 0.1))
    tag_box(ctx, "直後の自信がいちばん高かった →「読むだけ」", 600, 330, kin(t, L(11, "b") + 0.1), size=26)


sfx_at("s1_c04", (5, "a", 0.2, "pop", -10), (5, "a", 1.2, "pop", -10), (5, "a", 2.2, "pop", -10),
       (7, "a", 0.0, "pop", -10), (7, "a", 0.6, "pop", -10), (7, "a", 1.2, "pop", -10), (7, "a", 2.2, "ding", -9),
       (9, "b", 0.1, "soft_pop", -10), (11, "b", 0.1, "soft_pop", -10))


@cut("s1_c05")
def _(E, ctx, seg, t):
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER}, ryo__note=1.0, ryo__tally=14, ryo__mk=1.0, ryo__caps=1.0, ryo__rx=-10)
    ps = talk_poses(seg, t); ps["ryo"]["expr"] = "focus"; pose_read(ps["ryo"], t)
    cam = cam_path(t, [(0.0, seg.dur, focus_cam("ryo", z=1.6, sx=760))], start=CAM_FULL)
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.2)
    q_chip(ctx, "別のアンケート調査", 960, 230, kin(t, seg.L(1, "a")), size=34)


sfx_at("s1_c05", (1, "a", 0.0, "soft_pop", -10))


@cut("s1_c06")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "ふだん使う勉強法", "調査")
    label(ctx, "大学生177名／ふだん使う勉強法（自由記述）", 960, 200, 34, TEXT, kin(t, 0.3))
    x0, bw = 470, 1200
    kb = kin(t, 0.8, d=0.6)
    if kb > 0:
        rrect(ctx, x0, 270, bw * kb, 54, 10); ctx.set_source_rgba(*GREY[:3], 0.9); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
        for i in range(1, 40):
            if i / 40 < kb:
                line(ctx, [(x0 + bw * i / 40, 276), (x0 + bw * i / 40, 318)], shade(GREY, 0.75), 2)
        label(ctx, "177名", x0 - 30, 297, 30, MUTED, kb, anchor="r")
    rows = [("読み返す", 0.84, 0.55, "84%", "いちばんの方法：55%", L(0, "a") + 0.6, 450),
            ("自分で思い出すテスト", 0.11, 0.01, "11%", "いちばんの方法：1%", L(1, "a") + 0.6, 630)]
    for name, v, v1, vt, v1t, a, y in rows:
        k = kin(t, a, d=0.8)
        if k <= 0:
            continue
        # the matching part of the band is lifted out and widened
        ctx.move_to(x0, 324); ctx.line_to(x0 + bw * v, 324); ctx.line_to(x0 + bw * v * k, y - 36); ctx.line_to(x0, y - 36); ctx.close_path()
        ctx.set_source_rgba(*ACCENT[:3], 0.12 * k); ctx.fill()
        rrect(ctx, x0, 270, bw * v, 54, 10); ctx.set_source_rgba(*ACCENT[:3], 0.35 * k); ctx.fill()
        label(ctx, name, x0 - 30, y, 32, TEXT, k, anchor="r")
        rrect(ctx, x0, y - 36, max(20, bw * v * k), 72, 10); ctx.set_source_rgba(*ACCENT[:3], 0.95); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
        k1 = kin(t, a + 2.4)
        if k1 > 0:
            rrect(ctx, x0, y - 36, max(8, bw * v1), 72, 10); ctx.set_source_rgba(*shade(ACCENT, 0.6)[:3], k1); ctx.fill()
        label(ctx, vt, x0 + bw * v * k + 24, y, 40, GOLD, k, anchor="l")
        label(ctx, v1t, x0 + bw * v * k + (130 if v > 0.5 else 150), y + 62 if v > 0.5 else y, 26, MUTED, k1, anchor="r" if v > 0.5 else "l")
    tag_box(ctx, "成績を比べた調査ではない（何を使っているかを聞いただけ）", 900, 790, kin(t, L(2, "a") + 0.4), size=26)


sfx_at("s1_c06", (0, "a", 0.6, "whoosh_low", -10), (1, "a", 0.6, "whoosh_low", -10), (2, "a", 0.4, "soft_pop", -10))


TIERS = (("高", 270), ("中", 455), ("低", 640))


@cut("s1_c07")
def _(E, ctx, seg, t):
    L = seg.L
    t_desk = L(4, "a") - 0.3
    if t < t_desk:
        dpanel(ctx, seg.key, "よくある10の勉強法の評価", "まとめ論文")
        for i, (nm, y) in enumerate(TIERS):
            k = kin(t, 0.4 + 0.3 * i)
            rrect(ctx, 150, y - 70, 130, 140, 16); ctx.set_source_rgba(*shade(ACCENT, 0.5 if i == 0 else 0.3)[:3], 0.95 * k); ctx.fill()
            label(ctx, nm, 215, y, 56, TEXT, k)
            slot(ctx, 310, y - 70, 1450, 140, k)
        hi = [("練習テスト", L(1, "a") + 2.5), ("分散学習（日を空けてくり返す）", L(1, "a") + 4.0)]
        lo = [("再読", L(2, "a") + 1.5), ("ハイライト（線を引く）", L(2, "a") + 2.3), ("要約", L(2, "a") + 3.1), ("ほか", L(2, "b") + 0.2)]
        x = 340
        for nm, a in hi:
            tw = text_size(nm, 32, "K")[0]
            tag_box(ctx, nm, x, 270, pop(t, a), size=32, anchor="l"); x += tw + 90
        label(ctx, "（ほかの方法）", 400, 455, 28, MUTED, kin(t, L(0, "b")) * 0.7, anchor="l")
        x = 340
        for nm, a in lo:
            tw = text_size(nm, 32, "K")[0]
            tag_box(ctx, nm, x, 640, pop(t, a), col=GREY, size=32, anchor="l"); x += tw + 90
        tag_box(ctx, "「低」＝効果ゼロではない。ほかと比べて役に立ちにくい、という評価", 900, 770, kin(t, L(3, "a") + 0.3), size=26,
                col=MUTED)
        return
    wood_top(ctx)
    markers3(ctx, 560, 470, 2.8, caps_off=1.0)
    summary_note(ctx, 1240, 500, 1.9, tally_n=14)
    k = kin(t, L(5, "a") + 0.3)
    tag_box(ctx, "線を引く → 「低」", 620, 230, k, col=GREY, size=34)
    tag_box(ctx, "読み返す・要約 → 「低」", 1240, 230, kin(t, L(5, "a") + 1.0), col=GREY, size=34)


sfx_at("s1_c07", (1, "a", 2.5, "pop", -10), (1, "a", 4.0, "pop", -10), (2, "a", 1.5, "pop", -11), (2, "a", 2.3, "pop", -11),
       (2, "a", 3.1, "pop", -11), (4, "a", -0.3, "whoosh", -11), (5, "a", 0.3, "stamp", -10))


@cut("s1_c08")
def _(E, ctx, seg, t):
    L = seg.L
    ghost = kin(t, 0.4, L(1, "b") + 0.6)
    pen_close(E, ctx, t, ryo_rows=0.35, miho_rows=6.0, focus_miho=0.0, ghost=ghost,
              zoom=1.0 + 0.3 * ease(lin(t, L(2, "a"), seg.dur)))
    clock_chip(E, ctx, "翌週の金曜 16:05", kin(t, 0.1, L(2, "a")), x=1600, y=80)
    black(ctx, lin(t, seg.dur - 0.9, seg.dur))


sfx_at("s1_c08", (3, "a", 0.0, "clock_tick", -10))


# ----------------------------------------------------------------------------- 第2章 ミホ
def memo_card(ctx, x, y, rows, ks, title="ミホのメモ", w=760, size=38, k=1.0):
    """Miho's rule memo (white sheet, handwritten-style rows)."""
    if k <= 0:
        return
    h = 110 + len(rows) * 74
    ctx.save(); ctx.translate(0, (1 - k) * 20); ctx.push_group()
    ctx.rectangle(x - w / 2 + 8, y + 10, w, h); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    ctx.rectangle(x - w / 2, y, w, h); fill_stroke(ctx, hexc("#fbfbf7"), INK, 4)
    draw_text(ctx, title, x - w / 2 + 28, y + 40, 26, COL["miho"], "K", anchor="l")
    for i, (r, kk) in enumerate(zip(rows, ks)):
        if kk <= 0:
            continue
        n = max(1, int(len(r) * clamp(kk)))
        draw_text(ctx, r[:n], x - w / 2 + 40, y + 100 + i * 74, size, PEN_INK, "K", anchor="l")
        line(ctx, [(x - w / 2 + 30, y + 130 + i * 74), (x + w / 2 - 30, y + 130 + i * 74)], hexc("#d5dbe5"), 2)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def magnifier(ctx, x, y, r, k, fn):
    if k <= 0:
        return
    ctx.save(); circle(ctx, x, y, r * k); ctx.clip()
    fn(ctx)
    ctx.restore()
    circle(ctx, x, y, r * k); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()


@cut("s2_c01")
def _(E, ctx, seg, t):
    L = seg.L
    t_dn = L(1, "b") - 0.6
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER}, ryo__hl=1.0, ryo__mk=1.0, ryo__caps=1.0, akira__cards=1.0, akira__ncards=12)
    m = D["miho"]
    rows = 0.0
    if t > t_dn:
        m["rdown"] = True; m["rx"] = -175; m["a4"] = 1.0
        rows = 4.0 * ease(lin(t, L(2, "a"), L(3, "a"))) + 3.0 * lin(t, L(5, "a") + 1.0, L(5, "b"))
        m["rows"] = rows
    flip_up = L(4, "a") + 0.3 < t < L(5, "a") + 0.3
    if flip_up:
        m["rdown"] = False; m["rmarks"] = 3
    ps = talk_poses(seg, t)
    pm = ps["miho"]
    writing = (L(2, "a") < t < L(3, "a") and int(t * 1.5) % 3 != 2) or (L(5, "a") + 1.0 < t < L(5, "b"))
    if t > t_dn:
        pose_write(pm, t, 1.0, stop=not writing)
    pm["expr"] = "focus" if t < L(6, "a") else "calm"
    sig(ps, "miho", t, L(9, "a"))
    pose_read(ps["ryo"], t); ps["ryo"]["expr"] = "focus"
    pose_write(ps["akira"], t, 1.8); ps["akira"]["expr"] = "determined"
    pose_read(ps["takuya"], t)
    cam = cam_path(t, [(L(0, "b"), L(1, "a") + 1.0, focus_cam("miho", z=1.5, sx=900, wy=520)),
                       (L(7, "a") - 0.5, L(7, "a") + 0.2, CAM_FULL),
                       (L(10, "a") - 0.3, L(10, "a") + 1.0, focus_cam("miho", z=1.4, sx=960, wy=520))])
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.2 + 0.3 * lin(t, 0, L(6, "a")))
    q_chip(ctx, "×3", 1400, 300, kin(t, L(5, "b") - 1.5, L(6, "a")), col=shade(COL["miho"], 0.8), size=44)
    ki = kin(t, L(6, "a") - 0.2, L(6, "b") + 0.8)
    if ki > 0:
        clock_chip(E, ctx, "16:30", ki, x=1720, y=150)
        bubble(ctx, "はい、小テスト", 1180, 110, 330, alpha=ki, size=34)
    x, y = screen_of(cam, "miho", -470)
    q_chip(ctx, "小テスト 最下位", x, y, kin(t, L(6, "b") + 0.1, L(10, "a") - 0.3), col=shade(COL["miho"], 0.8), size=32)
    q_chip(ctx, "見ているのは、来週の金曜", 960, 230, kin(t, L(10, "a") + 0.8), col=shade(COL["miho"], 0.8), size=34)


sfx_at("s2_c01", (1, "b", -0.6, "paper", -9), (2, "a", 0.1, "draw", -11), (4, "a", 0.3, "paper", -10), (5, "a", 0.3, "paper", -10),
       (5, "a", 1.1, "draw", -11), (6, "a", -0.1, "desk_bell", -10), (9, "a", 0.2, "tighten", -12))


@cut("s2_c02")
def _(E, ctx, seg, t):
    L = seg.L
    p = pose1(seg, t, "miho", "calm"); pose_table(p, write=t < L(1, "a"), t=t)

    def items(cx):
        a4(cx, 640, 770, 1.3, rows=2.0 * lin(t, 0.4, L(0, "b")), n_rows=2, persp=0.5, seed=21)
    seat_close(E, ctx, t, "miho", p, bg="room", bx=560, s=1.2, items=items)
    clock_chip(E, ctx, "金曜の夜", kin(t, 0.1), x=1700, y=80)
    memo_card(ctx, 1300, 230, ["読むのは、書けなかったところだけ", "日を空けて、また白紙"],
              [lin(t, L(0, "b") + 0.1, L(0, "b") + 1.0), lin(t, L(0, "b") + 1.0, L(0, "b") + 1.9)], k=kin(t, L(0, "b")))


sfx_at("s2_c02", (None, 0.4, 0, "draw", -11), (0, "b", 0.1, "draw", -11))


def akira_bread(E, ctx, seg, t, x, y, s, expr="happy", k=1.0):
    p = pose1(seg, t, "akira", expr)
    tk = talking(seg, t, "akira")
    p["hr"] = (60, -150) if tk else (40, -236)
    bust(E, ctx, "akira", x, y, s, t, pose=p, k=k)
    if k > 0:
        if tk:
            bread(ctx, x + 70 * s, y - 160 * s, s * 0.9, rot=-0.6)
        else:
            bread(ctx, x + 30 * s, y - 220 * s, s * 0.8, rot=0.1)


@cut("s2_c03")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(miho__a4=1.0, miho__date="月", miho__rows=10 * ease(lin(t, 0.6, L(1, "b"))))
    if t > L(8, "a"):
        D["miho"]["a4b"] = 1.0; D["miho"]["rowsb"] = 10 * lin(t, L(8, "a"), L(8, "a") + 2.5)
    ps = talk_poses(seg, t)
    pm = ps["miho"]
    stop = (L(1, "b") < t < L(8, "a")) or (L(5, "a") < t < L(5, "b"))
    pose_write(pm, t, 1.7, stop=stop)
    if L(1, "b") < t < L(8, "a"):
        pm["hr"] = (70, -20)
        pm["look"] = (-6, 0)
    pm["expr"] = "focus" if t < L(3, "a") else "calm"
    sig(ps, "miho", t, L(7, "a") - 0.8, 1.2)
    cam = (1.55, SEAT_X["miho"] - 60, 620, 1150, 520)
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["miho"], clock=12.67)
    walk = ease(lin(t, L(3, "a") - 1.2, L(3, "a") + 0.2))
    if walk > 0:
        akira_bread(E, ctx, seg, t, lerp(-260, 500, walk), 1090, 1.2, k=1.0)
    clock_chip(E, ctx, "月曜 12:40　昼休み", kin(t, 0.1), x=1600, y=80)
    q_chip(ctx, "30個", 1500, 300, kin(t, L(1, "a") + 0.4, L(3, "a")), col=shade(COL["miho"], 0.8), size=40)
    memo_card(ctx, 560, 170, ["読むのは、書けなかったところだけ", "日を空けて、また白紙", "1回書けても、外さない"],
              [1, 1, lin(t, L(7, "b") + 0.15, L(7, "b") + 1.2)], w=700, size=34, k=kin(t, L(6, "a") + 0.5, L(8, "a") + 0.6))


sfx_at("s2_c03", (None, 0.6, 0, "draw", -11), (1, "b", 0.0, "clink", -10), (7, "b", 0.15, "draw", -10), (8, "a", 0.1, "draw", -12))


@cut("s2_c04")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "1回正解した単語の、その後", "実験")
    tag_box(ctx, "単語ペアの実験", 1660, 142, kin(t, 0.3), size=26)
    label(ctx, "大学生／スワヒリ語と英語の単語ペア　40組", 820, 200, 34, TEXT, kin(t, L(1, "b") + 0.1, L(16, "a")))
    kc = kin(t, L(1, "b") + 0.8)
    if kc > 0:
        word_card(ctx, 1620, 330, 0.95 * kc, "mashua ― boat", alpha=kc)
    x0, cw = 200, 30
    rnd = random.Random(40)
    sel = [rnd.random() < 0.55 for _ in range(40)]
    kb = kin(t, L(2, "a"), d=0.8)
    ks = kin(t, L(3, "b") + 0.1)
    for i in range(40):
        if i / 40 > kb:
            break
        c = ACCENT if (sel[i] and ks > 0) else GREY
        ctx.rectangle(x0 + i * cw, 300, cw - 4, 60); ctx.set_source_rgba(*c[:3], 0.95 if c is ACCENT else 0.7); ctx.fill()
    label(ctx, "40組", x0 - 20, 330, 28, MUTED, kb, anchor="r")
    label(ctx, "1回正解した単語だけを取り出す", 600, 410, 30, ACCENT, ks)
    # the selected part widens across the frame
    ke = ease(lin(t, L(4, "a"), L(4, "a") + 1.2))
    if ke > 0:
        ctx.move_to(x0, 360); ctx.line_to(x0 + 40 * cw, 360); ctx.line_to(x0 + 800 * ke, 450); ctx.line_to(x0, 450); ctx.close_path()
        ctx.set_source_rgba(*ACCENT[:3], 0.10); ctx.fill()
        rrect(ctx, x0, 450, 800 * ke, 60, 10); ctx.set_source_rgba(*ACCENT[:3], 0.95); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
        label(ctx, "1回正解した単語", x0 + 400 * ke, 480, 28, INK, ke)
    rows = [("もう見るだけ", 0.36, "36%", L(4, "a") + 1.6, L(8, "b"), 590), ("両方やめる", 0.33, "33%", L(6, "a") + 0.4, L(9, "b"), 670),
            ("テストを続ける", 0.80, "約80%", L(5, "a") + 0.4, L(10, "b"), 750)]
    kres = kin(t, L(7, "b") + 0.1)
    label(ctx, "1週間後の正答率", 1500, 548, 28, MUTED, kres)
    for nm, v, vt, a, b, y in rows:
        k = kin(t, a, d=0.6)
        if k <= 0:
            continue
        ctx.move_to(1000, 480); ctx.curve_to(1030, 480, 1010, y, 1040 + 20 * k, y)
        ctx.set_source_rgba(*ACCENT[:3], 0.8 * k); ctx.set_line_width(5); ctx.stroke()
        label(ctx, nm, 1060, y, 30, TEXT, k, anchor="l")
        kv = kin(t, b + 0.1, d=0.7)
        if kv > 0:
            w = 420 * v * ease_out(kv)
            rrect(ctx, 1300, y - 24, w, 48, 8); ctx.set_source_rgba(*(ACCENT if v > 0.5 else BAR5)[:3], 0.95); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
            label(ctx, vt, 1300 + w + 16, y, 32, GOLD if v > 0.5 else TEXT, kv, anchor="l")
    kd = kin(t, L(11, "a") + 0.3)
    if kd > 0:
        line(ctx, [(1560, 570), (1580, 570), (1580, 690), (1560, 690)], GOLD[:3] + (kd,), 4)
        label(ctx, "ほとんど差がない", 1600, 630, 26, GOLD, kd, anchor="l")
    kh = kin(t, L(13, "a") + 0.2)
    if kh > 0:
        rrect(ctx, 1046, 722, 790, 56, 14); ctx.set_source_rgba(*GOLD[:3], kh); ctx.set_line_width(5); ctx.stroke()
    tag_box(ctx, "単語ペアの実験（読み物とは覚えるものがちがう）", 560, 800, kin(t, L(14, "a") + 0.4), col=MUTED, size=24)
    statement(ctx, "1回書けた日は、続けるかどうかの分かれ道", kin(t, L(16, "a") + 0.2), y=200, size=44)


sfx_at("s2_c04", (2, "a", 0.0, "grid", -12), (3, "b", 0.1, "soft_pop", -10), (4, "a", 0.0, "whoosh_low", -10),
       (8, "b", 0.1, "pop", -10), (9, "b", 0.1, "pop", -10), (10, "b", 0.1, "pop", -9), (13, "a", 0.2, "ding", -10),
       (16, "a", 0.2, "soft_pop", -9))


@cut("s2_c05")
def _(E, ctx, seg, t):
    L = seg.L
    marks = (3, 7) if t > L(2, "a") + 0.3 else ()
    p = pose1(seg, t, "miho", "calm"); pose_table(p, write=t < L(1, "a"), t=t)

    def items(cx):
        a4(cx, 700, 770, 1.35, rows=10 * ease(lin(t, 0.2, L(1, "a"))), date="水", marks=marks, persp=0.5, seed=31)
    seat_close(E, ctx, t, "miho", p, bg="room", bx=560, s=1.2, items=items)
    clock_chip(E, ctx, "水曜 21:00", kin(t, 0.1), x=1700, y=80)

    def zoom(cx):
        cx.set_source_rgba(*hexc("#fbfbf7")); cx.paint()
        cx.save(); cx.translate(1480, 420); cx.scale(2.6, 2.6); cx.translate(-1480, -420)
        a4(cx, 1440, 430, 1.0, rows=10, date="水", marks=marks, seed=31)
        cx.restore()
    magnifier(ctx, 1460, 420, 230, kin(t, L(1, "a")), zoom)


sfx_at("s2_c05", (None, 0.3, 0, "draw", -11), (2, "a", 0.3, "draw", -10))


@cut("s2_c06")
def _(E, ctx, seg, t):
    L = seg.L
    t_off = seg.dur - 2.0
    lamp = 1.0 - lin(t, t_off, t_off + 0.3)
    p = pose1(seg, t, "miho", "calm"); pose_table(p, write=t < L(1, "a"), t=t)
    sig1(p, "miho", t, t_off - 1.4, 1.2)
    together = ease(lin(t, L(1, "a"), L(2, "a")))
    clipped = t > t_off - 0.6

    def items(cx):
        if clipped:
            clip_stack(cx, 900, 790, 1.0)
        else:
            for i, d in enumerate(("月", "水", "木")):
                if i == 2 and t < 0.3:
                    continue
                xx = lerp(560 + i * 320, 840 + i * 28, together)
                a4(cx, xx, 770 + i * 6 * together, 1.05, rows=8 + i, date=d, persp=0.5, seed=11 + i, rot=(-0.05, 0.02, -0.02)[i])
    seat_close(E, ctx, t, "miho", p, bg="room", bx=520, s=1.2, items=items, lamp=lamp)
    room_dark(ctx, 0.6 * (1 - lamp))
    clock_chip(E, ctx, "木曜 21:00", kin(t, 0.1, t_off), x=1700, y=80)


sfx_at("s2_c06", (1, "a", 0.0, "paper", -10), (None, 6.5, 0, "clink", -10), (None, 7.1, 0, "switch", -9))


# ----------------------------------------------------------------------------- 第3章 アキラ
ANGLER = "チョウチンアンコウの、\n光る部分"


@cut("s3_c01")
def _(E, ctx, seg, t):
    L = seg.L
    n = int(12 * clamp(t / L(2, "b")))
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER}, ryo__hl=0.6, akira__cards=1.0 if n > 0 else 0.0, akira__ncards=max(1, n),
              akira__rx=-160)
    ps = talk_poses(seg, t)
    pose_write(ps["akira"], t, 2.0, stop=t > L(2, "b")); ps["akira"]["expr"] = "determined" if t < L(3, "a") else "happy"
    pose_read(ps["ryo"], t); pose_read(ps["miho"], t); pose_read(ps["takuya"], t)
    cam = cam_path(t, [(L(0, "b") - 1.0, L(0, "b") + 0.6, focus_cam("akira", z=1.6, sx=820, wy=540))])
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.4)
    x, y = screen_of(cam, "akira", -470)
    q_chip(ctx, f"{n}枚", x + 260, y + 120, kin(t, L(1, "a")), col=shade(COL["akira"], 0.8), size=40)


sfx_at("s3_c01", (1, "a", 0.3, "draw", -11), (2, "a", 0.2, "card", -10))


def akira_kitchen(E, ctx, seg, t, tod, items, expr="determined", hands=-170, arms_up=0.0, sig_t=None):
    p = pose1(seg, t, "akira", expr)
    p["hl"] = (-46, hands); p["hr"] = (46, hands - 4); p["look"] = (0, 6)
    if arms_up > 0:
        p["hl"] = lerp2((-46, hands), (-120, -360), arms_up); p["hr"] = lerp2((46, hands), (120, -360), arms_up)
        p["hl_shape"] = p["hr_shape"] = "open"
    if sig_t is not None:
        sig1(p, "akira", t, sig_t)
    seat_close(E, ctx, t, "akira", p, bg="kitchen", kitchen_tod=tod, bx=880, s=1.3, items=items)


def card_in_hand(ctx, t, text, flip=0.0, x=880, y=560, s=0.95, alpha=1.0):
    word_card(ctx, x, y, s, text, flip=flip, alpha=alpha)


@cut("s3_c02")
def _(E, ctx, seg, t):
    L = seg.L
    n = int(12 + 18 * clamp((t - L(2, "a")) / (L(2, "b") - L(2, "a"))))

    def items(cx):
        card_stack(cx, 560, 760, 0.85, n=n, persp=0.55)
        tea_bottle(cx, 1290, 790, 0.9, 0.95)
        kitchen_timer(cx, 1520, 760, r=46, remain=0.0)
    akira_kitchen(E, ctx, seg, t, "morning", items, sig_t=L(1, "a") - 0.2)
    clock_chip(E, ctx, "土曜 9:00", kin(t, 0.1), x=1700, y=80)
    if t > L(3, "a"):
        if t < L(5, "a") - 0.4:
            ph = ((t - L(3, "a")) % 2.4) / 2.4
            flip = ease(lin(ph, 0.35, 0.6))
            if L(4, "a") < t < L(5, "a") - 0.4:      # wrong card -> bottom of the pile
                u = ease(lin(t, L(4, "a") + 0.6, L(4, "a") + 1.6))
                card_in_hand(ctx, t, "", flip=1.0, x=lerp(880, 560, u), y=lerp(520, 760, u), s=lerp(0.95, 0.85, u), alpha=1 - lin(u, 0.8, 1.0))
            else:
                card_in_hand(ctx, t, "", flip=flip)
        else:
            card_in_hand(ctx, t, ANGLER, flip=ease(lin(t, seg.dur - 1.4, seg.dur - 1.0)))
            q_chip(ctx, "あー、それだ", 1300, 330, kin(t, seg.dur - 0.9), col=shade(COL["akira"], 0.8), size=34)


sfx_at("s3_c02", (1, "a", 0.0, "tighten", -10), (2, "a", 0.2, "draw", -11), (3, "a", 0.9, "card", -10), (3, "a", 3.3, "card", -10),
       (4, "a", 0.6, "card", -10), (None, 22.4, 0, "card", -9))


@cut("s3_c03")
def _(E, ctx, seg, t):
    L = seg.L
    per = lerp(1.6, 0.55, ease(lin(t, L(2, "a"), seg.dur)))
    ph = (t / per) % 1.0

    def items(cx):
        card_stack(cx, 560, 760, 0.85, n=30, persp=0.55)
        tea_bottle(cx, 1290, 790, 0.9, 0.45)
        lunch_plate(cx, 1560, 800, 0.9)
    akira_kitchen(E, ctx, seg, t, "noon", items, expr="happy" if t > L(4, "a") else "determined")
    card_in_hand(ctx, t, "", flip=ease(lin(ph, 0.3, 0.6)))
    clock_chip(E, ctx, "土曜 13:00", kin(t, 0.1), x=1700, y=80)
    q_chip(ctx, "昼ごはん、手つかず", 1560, 680, kin(t, L(0, "a") + 0.5, L(2, "a")), col=hexc("#2c3d5a"), size=28)


sfx_at("s3_c03", (1, "a", 0.3, "card", -11), (3, "a", 0.0, "card", -11), (5, "a", 0.0, "card", -11), (6, "a", 0.0, "card", -11))


@cut("s3_c04")
def _(E, ctx, seg, t):
    L = seg.L
    up = ease(lin(t, L(3, "a") - 0.1, L(3, "a") + 0.4))

    def items(cx):
        card_stack(cx, 620, 770, 0.95, n=30, persp=0.55)
        tea_bottle(cx, 1290, 790, 0.9, 0.1)
    akira_kitchen(E, ctx, seg, t, "evening", items, expr="happy", arms_up=up)
    if up < 0.2:
        a = L(1, "a")
        ph = ((t - a) / 0.7) % 1.0 if t > a else 0.0
        stop = t > L(2, "b") + 0.2
        card_in_hand(ctx, t, "", flip=0.0 if stop else ease(lin(ph, 0.3, 0.6)))
        if a < t < L(2, "b"):
            q_chip(ctx, "よし", 1180, 380 - 20 * ph, 1 - ph, col=shade(COL["akira"], 0.8), size=30)
    clock_chip(E, ctx, "土曜 18:30", kin(t, 0.1), x=1700, y=80)
    q_chip(ctx, "30枚　連続正解", 960, 230, kin(t, L(2, "a") + 0.6, L(4, "a")), col=shade(COL["akira"], 0.8), size=40)
    q_chip(ctx, "9:00 → 18:30", 960, 230, kin(t, L(4, "a") + 0.2), col=hexc("#2c3d5a"), size=40)


sfx_at("s3_c04", (1, "a", 0.2, "card", -11), (1, "a", 0.9, "card", -11), (1, "a", 1.6, "card", -11), (2, "a", 0.6, "ding", -9),
       (3, "a", 0.0, "sparkle", -9))


@cut("s3_c05")
def _(E, ctx, seg, t):
    L = seg.L
    t_dr = L(2, "a") + 1.0
    reply = "もう全部入ってるんで、\n触らなくても余裕っす！"
    if t < t_dr:
        kitchen(ctx, t, "evening"); dim(ctx, 0.55)
        n = int(len(reply.replace("\n", "")) * clamp((t - L(1, "a")) / (L(1, "b") - L(1, "a") - 0.3)))
        typed = reply.replace("\n", "")[:n] if L(1, "a") < t < L(1, "b") else ""
        chat_phone(ctx, 960, 470, 440, [("l", "おつかれ。\n来週まで、どうするの？", kin(t, 0.2)), ("r", reply, kin(t, L(1, "b")))],
                   typed=typed, read=kin(t, L(1, "b") + 0.6), stamp=lin(t, L(2, "a") + 0.1, L(2, "a") + 0.5))
        clock_chip(E, ctx, "土曜 18:40", kin(t, 0.1), x=1700, y=80)
        if L(1, "a") < t < L(1, "b"):
            ctx.save(); ctx.translate(1200 + 6 * math.sin(t * 14), 880)      # thumb
            ellipse(ctx, 0, 0, 60, 90); fill_stroke(ctx, SKIN, INK, 4); ctx.restore()
        return
    home_room(ctx, t, "akira", lamp=1.0)
    ins = ease(lin(t, t_dr + 0.3, t_dr + 1.4))
    cls = ease(lin(t, L(3, "a") - 0.6, L(3, "a")))

    def inside(cx, x, y, w, d):
        if ins >= 1:
            card_stack(cx, x + w * 0.7, y + d * 0.55, 0.6, band=2, top=ANGLER, persp=0.5)
    drawer(ctx, 560, 640, 800, 170, open_k=1.0 - cls, inside=inside)
    if ins < 1:
        card_stack(ctx, lerp(960, 1136, ins), lerp(300, 560, ins), lerp(0.9, 0.6, ins), band=2, top=ANGLER, persp=lerp(1.0, 0.5, ins),
                   alpha=1 - lin(ins, 0.85, 1.0))
    statement(ctx, "金曜まで、あと6日", kin(t, L(3, "a") + 0.1), y=200, size=46)


sfx_at("s3_c05", (0, "a", 0.2, "vibe", -9), (1, "b", 0.0, "send", -9), (2, "a", 0.1, "pop", -9), (2, "a", 1.3, "tighten", -10),
       (3, "a", -0.6, "book_close", -8))


@cut("s3_c06")
def _(E, ctx, seg, t):
    L = seg.L
    riverside(ctx, t)
    t_kick = L(8, "a") + 0.2
    p = pose1(seg, t, "akira", "happy")
    if L(3, "a") < t < L(5, "a"):
        p["look"] = (4, -6)
    sig1(p, "akira", t, t_kick - 1.7, 1.5)
    bust(E, ctx, "akira", 600, 1010, 1.4, t, pose=p)
    if t < t_kick:
        u = (t % 2.0) / 2.0
        tri = 1 - abs(2 * u - 1)
        bx, by = lerp(820, 1300, tri), 860 - 140 * tri - 90 * math.sin(math.pi * tri)
        ball(ctx, bx, by, 34, rot=t * 5)
    else:
        u = ease_out(lin(t, t_kick, t_kick + 2.4))
        ball(ctx, lerp(820, 1350, u), lerp(860, 60, u), lerp(34, 9, u), rot=t * 8)
    clock_chip(E, ctx, "日曜 10:00　河川敷", kin(t, 0.1), x=1620, y=80)


sfx_at("s3_c06", (None, 0.95, 0, "thud", -12), (None, 2.95, 0, "thud", -12), (None, 4.95, 0, "thud", -12), (None, 8.95, 0, "thud", -13),
       (None, 14.95, 0, "thud", -13), (None, 20.95, 0, "thud", -13), (8, "a", 0.2, "whoosh", -8))


@cut("s3_c07")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(miho__a4=1.0, miho__date="月", miho__rows=10, miho__a4b=1.0, miho__rowsb=4 + 3 * lin(t, 0, seg.dur))
    ps = talk_poses(seg, t); pose_write(ps["miho"], t, 1.4)
    cam = (1.45, SEAT_X["miho"] + 80, 600, 1240, 520)
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["miho"], clock=12.67)
    dim(ctx, 0.12)
    x = lerp(300, 560, ease(lin(t, 0, L(1, "a")))) + 1400 * ease_in(lin(t, L(3, "a"), L(3, "b") + 0.6))
    akira_bread(E, ctx, seg, t, x, 1090, 1.55, expr="happy")
    clock_chip(E, ctx, "月曜 12:40　昼休み", kin(t, 0.1), x=1600, y=80)


@cut("s3_c08")
def _(E, ctx, seg, t):
    L = seg.L
    hallway(ctx, t)
    walk = 1.0 - ease(lin(t, L(3, "a") - 0.3, L(3, "a") + 0.2)) * (1 - ease(lin(t, L(6, "a") + 0.5, L(7, "b"))))
    freeze = L(3, "a") < t < L(6, "a") + 0.8
    laugh = t > L(6, "a") + 0.8
    for cid, x in (("akira", 640), ("takuya", 1280)):
        p = pose1(seg, t, cid, "happy" if laugh else ("puzzled" if t > L(2, "a") else "neutral"))
        if freeze:
            p["mouth"] = "o"; p["expr"] = "puzzled"
        if laugh:
            p["mouth"] = "smile"; p["tilt"] = 0.05 * math.sin(t * 10)
        p["look"] = (6 if cid == "akira" else -6, 0)
        if cid == "takuya":
            sig1(p, "takuya", t, seg.dur - 1.9, 1.3)
            if t > seg.dur - 1.0:
                p["look"] = (10, 4)
        bust(E, ctx, cid, x, 1010 + 8 * math.sin(t * 7 + x) * walk, 1.5, t, pose=p)
    clock_chip(E, ctx, "火曜 16:10　放課後", kin(t, 0.1), x=1620, y=80)


sfx_at("s3_c08", (6, "a", 0.8, "pop", -12))


@cut("s3_c09")
def _(E, ctx, seg, t):
    L = seg.L
    z = lerp(0.75, 1.35, ease(lin(t, 0, seg.dur)))
    ctx.set_source_rgba(*hexc("#120d0a")); ctx.paint()
    ctx.save(); ctx.translate(960, 500); ctx.scale(z, z)
    rrect(ctx, -760, -400, 1520, 800, 20); ctx.set_source_rgba(*hexc("#2a1e16")); ctx.fill()
    for i in range(5):
        line(ctx, [(-760, -400 + i * 200), (760, -400 + i * 200)], hexc("#33251b"), 4)
    reading(ctx, -420, 40, 1.2, face_down=True, rot=0.2, alpha=0.5)
    card_stack(ctx, 120, 0, 1.6, band=2, top=ANGLER)
    ctx.restore()
    g = cairo.RadialGradient(960, 500, 200, 960, 500, 1100)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.1); g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
    ctx.set_source(g); ctx.paint()
    clock_chip(E, ctx, "火曜 22:00", kin(t, 0.1), x=1700, y=80)
    statement(ctx, "金曜まで、あと3日", kin(t, L(2, "a") + 0.1), y=200, size=46)
    black(ctx, lin(t, seg.dur - 0.9, seg.dur))


# ----------------------------------------------------------------------------- 第4章 タクヤ
@cut("s4_c01")
def _(E, ctx, seg, t):
    L = seg.L
    a2 = L(2, "a")
    D = desk7(**{f"{c}__read": 1.0 for c in ORDER}, ryo__hl=0.6, akira__cards=1.0, akira__ncards=8, akira__rx=-160)
    if t > a2:
        D["takuya"]["tab"] = 1.0; D["takuya"]["tmode"] = "list"
    ps = talk_poses(seg, t)
    tk = ps["takuya"]
    if t < L(1, "a"):
        pose_read(tk, t)
    elif t < a2:
        tk["expr"] = "tired"; tk["look"] = (0, 8)
    else:
        tk["expr"] = "happy"; pose_hold(tk, -60)
    pose_read(ps["ryo"], t); pose_write(ps["akira"], t, 2.0); pose_write(ps["miho"], t, 1.2)
    cam = cam_path(t, [(L(0, "b") - 1.5, L(0, "b") + 0.3, focus_cam("takuya", z=1.6, sx=1340, wy=540))])
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.3)
    q_chip(ctx, "2周目", 1340, 230, kin(t, 1.5, L(1, "a")), col=shade(COL["takuya"], 0.7), size=34)
    kt = kin(t, a2 - 0.2)
    if kt > 0:
        typed = "深海の生き物　解説"[: int(clamp((t - a2) / 1.0) * 9)]
        big_tablet(ctx, 600, 470, 760, search_screen(lin(t, a2 + 1.0, a2 + 2.2), 3, typed=typed), alpha=kt)


sfx_at("s4_c01", (2, "a", 0.0, "switch", -10), (2, "a", 1.0, "pop", -11))


@cut("s4_c02")
def _(E, ctx, seg, t):
    L = seg.L
    home_room(ctx, t, "takuya", lamp=0.7)
    bed(ctx, 760)
    reading(ctx, 1640, 740, 0.55, persp=0.5, rot=0.2)
    seiza = ease(lin(t, L(6, "a"), L(6, "a") + 1.5))
    p = pose1(seg, t, "takuya", "happy" if t > L(5, "a") else "neutral")
    pose_hold(p, -120)
    p["tilt"] = 0.16 * (1 - seiza)
    sig1(p, "takuya", t, L(7, "a") - 1.2, 1.1)
    if L(7, "a") - 0.1 < t < L(8, "a"):
        p["hr"] = (70, -300); p["hr_shape"] = "fist"
    bust(E, ctx, "takuya", 380, 1080 - 70 * seiza, 1.15, t, pose=p)
    done = t > L(8, "a") - 0.2
    vid = min(3, 1 + int(t / (L(7, "a") / 3)))
    prog = ((t / (L(7, "a") / 3)) % 1.0) if not done else 1.0
    if done:
        content = search_screen(1.0, 3, watched=3, like=kin(t, L(8, "a") + 0.3))
    else:
        content = lect_screen(t, talk=talking(seg, t, "lecturer"), board_k=kin(t, L(4, "a") + 0.8))
    big_tablet(ctx, 1180, 460, 1000, content, progress=None if done else prog, speed=None if done else "1.5倍速")
    q_chip(ctx, f"{vid}本目／3本", 1180, 110, kin(t, 0.3, L(8, "a") - 0.2), col=hexc("#2c3d5a"), size=32)
    clock_chip(E, ctx, "日曜 20:00", kin(t, 0.1), x=1760, y=110)
    q_chip(ctx, "読み物：一度も開かず", 1640, 640, kin(t, L(8, "a") + 0.6), col=hexc("#2c3d5a"), size=28)


sfx_at("s4_c02", (7, "a", -0.2, "sparkle", -10), (8, "a", 0.3, "pop", -10))


def thought_cloud(ctx, x, y, w, h, k):
    if k <= 0:
        return
    ctx.save(); ctx.translate(0, (1 - k) * 20)
    for i in range(9):
        a = i / 9 * 2 * math.pi
        circle(ctx, x + w / 2 + math.cos(a) * w * 0.46, y + h / 2 + math.sin(a) * h * 0.44, h * 0.24)
        ctx.set_source_rgba(0.96, 0.97, 1.0, 0.95 * k); ctx.fill()
    rrect(ctx, x + 30, y + 30, w - 60, h - 60, 40); ctx.set_source_rgba(0.96, 0.97, 1.0, 0.95 * k); ctx.fill()
    ctx.restore()


@cut("s4_c03")
def _(E, ctx, seg, t):
    L = seg.L
    hallway(ctx, t)
    gone = ease(lin(t, L(6, "a") + 0.2, L(8, "b") + 0.8))
    pa = pose1(seg, t, "akira", "happy" if t > L(5, "a") else "puzzled")
    pa["look"] = (6, 0)
    bust(E, ctx, "akira", lerp(520, 140, gone), 1000, 1.25, t, pose=pa, k=1 - lin(gone, 0.7, 1.0))
    pt = pose1(seg, t, "takuya", "puzzled")
    if L(6, "a") < t < L(7, "b"):
        pt["expr"] = "determined"; pt["hr"] = (90 + 20 * math.sin(t * 4), -200); pt["hr_shape"] = "open"
    hold = t > L(9, "a") - 0.8
    if hold:
        pose_hold(pt, -150); pt["expr"] = "focus"
    sig1(pt, "takuya", t, L(10, "a") - 1.3, 1.1)
    if t > L(10, "a"):
        pt["expr"] = "worried"
    bust(E, ctx, "takuya", 1300, 1010, 1.6, t, pose=pt)
    clock_chip(E, ctx, "火曜 16:10　放課後", kin(t, 0.1, L(9, "a") - 0.8), x=1620, y=80)
    kc = kin(t, L(2, "a") - 0.2, L(5, "a"))
    if kc > 0:
        thought_cloud(ctx, 90, 110, 820, 470, kc)
        tablet(ctx, 500, 330, 440, 290, alpha=kc, content=lect_screen(t, frozen=True, board_k=1.0))
        q_chip(ctx, "声", 220, 230, kin(t, L(3, "a")) * kc, size=28)
        q_chip(ctx, "図のタイミング", 300, 470, kin(t, L(3, "a") + 1.2) * kc, size=28)
        q_chip(ctx, "肝心の言葉：？？？", 500, 540, kin(t, L(4, "a") + 0.6) * kc, col=hexc("#a0453a"), size=32)
    kt = kin(t, L(9, "a") - 0.6)
    if kt > 0:
        paused = t > L(10, "a") - 0.5
        big_tablet(ctx, 660, 450, 980, lect_screen(t, talk=talking(seg, t, "lecturer"), frozen=paused, board_k=1.0), alpha=kt,
                   paused=paused, progress=0.62 + 0.03 * lin(t, L(9, "a"), L(10, "a")), speed="3本目")


sfx_at("s4_c03", (9, "a", -0.6, "switch", -10), (10, "a", -0.5, "clink", -9))


def silhouette(ctx, x, y, s, fluent, k):
    if k <= 0:
        return
    ctx.save(); ctx.translate(x, y + (1 - k) * 20); ctx.scale(s, s)
    col = hexc("#cbd5e1")
    ctx.push_group()
    if not fluent:
        ctx.translate(0, 20); ctx.rotate(0.16)
    ctx.move_to(-95, 130); ctx.curve_to(-95, -40, -70, -110, 0, -110); ctx.curve_to(70, -110, 95, -40, 95, 130); ctx.close_path()
    ctx.set_source_rgba(*col); ctx.fill()
    hx, hy = (0, -180) if fluent else (26, -160)
    circle(ctx, hx, hy, 58); ctx.set_source_rgba(*col); ctx.fill()
    ex = 0 if fluent else 22
    for dx in (-18, 18):
        circle(ctx, hx + dx + ex * 0.4, hy - 4 + (0 if fluent else 10), 6); ctx.set_source_rgba(*PANEL); ctx.fill()
    if not fluent:        # memo in hand
        ctx.save(); ctx.translate(70, -10); ctx.rotate(-0.2)
        ctx.rectangle(-30, -40, 60, 80); fill_stroke(ctx, hexc("#fbfbf7"), INK, 3)
        for j in range(4):
            line(ctx, [(-20, -26 + j * 16), (20, -26 + j * 16)], hexc("#9aa6b8"), 2)
        ctx.restore()
    else:                 # open hand gesture
        circle(ctx, 110, -40, 22); ctx.set_source_rgba(*col); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    ctx.restore()


@cut("s4_c04")
def _(E, ctx, seg, t):
    L = seg.L
    t_end = L(12, "a") - 0.3
    if t > t_end:
        ctx.set_source_rgba(*hexc("#1b2638")); ctx.paint()
        big_tablet(ctx, 900, 450, 1240, lect_screen(t, frozen=True, board_k=1.0), paused=True, progress=0.66)
        p = pose1(seg, t, "takuya", "calm"); sig1(p, "takuya", t, L(12, "a") + 0.3, 1.2)
        bust(E, ctx, "takuya", 1690, 1090, 0.95, t, pose=p, k=kin(t, t_end))
        return
    dpanel(ctx, seg.key, "話し方だけを変えた実験", "実験")
    label(ctx, "同じ内容の科学解説動画／話し方だけがちがう2パターン（2つの実験）", 960, 200, 30, TEXT, kin(t, L(1, "b") + 0.1, L(11, "a")))
    slot(ctx, 160, 250, 740, 460, kin(t, 0.3)); slot(ctx, 1020, 250, 740, 460, kin(t, 0.3))
    silhouette(ctx, 530, 530, 0.9, True, kin(t, L(2, "a") + 0.3, d=0.6))
    silhouette(ctx, 1390, 530, 0.9, False, kin(t, L(3, "a") + 0.3, d=0.6))
    label(ctx, "なめらか", 530, 690, 32, TEXT, kin(t, L(2, "a") + 0.6))
    label(ctx, "たどたどしい", 1390, 690, 32, TEXT, kin(t, L(3, "a") + 0.6))
    tag_box(ctx, "覚えられそう↑", 300, 300, pop(t, L(5, "a") + 2.0), size=28, anchor="l")
    tag_box(ctx, "講師の評価↑", 560, 300, pop(t, L(5, "a") + 3.2), size=28, anchor="l")
    kl = ease(lin(t, L(7, "a") + 0.1, L(7, "a") + 1.1))
    if kl > 0:
        line(ctx, [(200, 740), (200 + 1520 * kl, 740)], GOLD, 6)
        for xx in (530, 1390):
            if 200 + 1520 * kl > xx:
                circle(ctx, xx, 740, 12); fill_stroke(ctx, GOLD, INK, 3)
    label(ctx, "実際に覚えていた量：はっきりした差なし", 700, 790, 28, GOLD, kin(t, L(7, "a") + 0.8))
    label(ctx, "＋勉強した時間：差なし", 1220, 790, 28, GOLD, kin(t, L(8, "b") + 0.1))
    statement(ctx, "上手な講義が上げるのは、まず「わかった気」", kin(t, L(11, "a") + 0.2), y=200, size=44)


sfx_at("s4_c04", (2, "a", 0.3, "pop", -11), (3, "a", 0.3, "pop", -11), (5, "a", 2.0, "pop", -10), (5, "a", 3.2, "pop", -10),
       (7, "a", 0.1, "draw_down", -10), (11, "a", 0.2, "soft_pop", -9), (12, "a", -0.3, "whoosh", -11))


@cut("s4_c05")
def _(E, ctx, seg, t):
    L = seg.L
    t_sw = L(3, "a") - 0.3
    if t < t_sw:
        D = desk7(miho__stack=1.0, miho__a4=0.0)
        ps = talk_poses(seg, t); pose_write(ps["miho"], t, 1.2, stop=t > 0.4)
        if L(1, "a") - 0.3 < t < L(2, "a"):
            ps["miho"]["hr"] = (110, -60)
        ps["miho"]["look"] = (8, 0)
        cam = (1.55, SEAT_X["miho"] - 120, 620, 900, 520)
        classroom(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["miho"], clock=12.67)
        pt = pose1(seg, t, "takuya", "neutral"); pt["look"] = (-6, 4)
        give = ease(lin(t, L(1, "a"), L(1, "a") + 0.8))
        if give > 0:
            pt["hl"] = (-80, -150)
        bust(E, ctx, "takuya", 1500, 1060, 1.35, t, pose=pt)
        if give > 0:
            a4(ctx, lerp(1240, 1400, give), lerp(700, 620, give), 0.55, rot=0.1)
        clock_chip(E, ctx, "水曜 12:40　昼休み", kin(t, 0.1), x=1600, y=80)
        return
    mk = (5, 7, 8) if t > L(6, "a") + 0.2 else ()
    rows = 5.0 * ease(lin(t, L(3, "a") + 0.6, L(4, "a") + 1.0))
    p = pose1(seg, t, "takuya", "focus" if t < L(5, "a") else "worried")
    pose_table(p, write=True, t=t, stop=not (L(3, "a") + 0.6 < t < L(4, "a") + 1.0))
    p["brim_dy"] = -6

    def items(cx):
        a4(cx, 760, 770, 1.3, rows=rows, date="水", marks=mk, persp=0.5, seed=41)
        if t > L(6, "a"):
            cx.save(); cx.translate(1320, 760); cx.scale(1, 0.6)
            tablet(cx, 0, 0, 300, 200, content=lect_screen(t, talk=False, board_k=1.0), progress=0.3 + 0.1 * ((t * 0.7) % 1))
            cx.restore()
    seat_close(E, ctx, t, "takuya", p, bx=760, s=1.3, clock=12.8, items=items)
    clock_chip(E, ctx, "水曜 12:40　昼休み", kin(t, 0.1), x=1600, y=80)
    q_chip(ctx, "書けたのは、半分ほど", 760, 230, kin(t, L(4, "a") + 0.4, L(6, "a")), col=shade(COL["takuya"], 0.7), size=32)
    q_chip(ctx, "書けなかったところだけ、動画で確かめる", 960, 230, kin(t, L(6, "a") + 0.4), col=hexc("#2c3d5a"), size=32)


sfx_at("s4_c05", (1, "a", 0.1, "paper", -10), (3, "a", 0.6, "draw", -11), (6, "a", 0.2, "draw", -11), (6, "a", 1.0, "switch", -11))


@cut("s4_c06")
def _(E, ctx, seg, t):
    L = seg.L
    t_off = seg.dur - 1.6
    lamp = 1.0 - lin(t, t_off, t_off + 0.3)
    p = pose1(seg, t, "takuya", "calm"); pose_table(p, write=t < L(1, "b"), t=t)
    sig1(p, "takuya", t, t_off - 1.5, 1.2)
    side = ease(lin(t, L(2, "a"), L(2, "a") + 0.8))

    def items(cx):
        a4(cx, lerp(760, 600, side), 770, 1.1, rows=5, date="水", marks=(5, 7, 8), persp=0.5, seed=41, alpha=side if side > 0 else 0.0)
        a4(cx, lerp(760, 900, side), 770, 1.1, rows=6.0 * lin(t, 0.2, L(1, "b")), date="木", persp=0.5, seed=42)
        cx.save(); cx.translate(1250, 770); cx.scale(1, 0.6)
        tablet(cx, 0, 0, 280, 190, face_down=True)
        cx.restore()
        kp = kin(t, L(2, "a") + 0.6)
        if kp > 0:
            rrect(cx, 1440, 640, 150, 250, 20); fill_stroke(cx, hexc("#1e222b"), INK, 4)
            cx.save(); rrect(cx, 1452, 656, 126, 218, 12); cx.clip()
            cx.set_source_rgba(*hexc("#dfe8f3")); cx.paint()
            clip_stack(cx, 1515, 790, 0.45)
            cx.restore()
    seat_close(E, ctx, t, "takuya", p, bg="room", bx=760, s=1.25, items=items, lamp=lamp)
    room_dark(ctx, 0.6 * (1 - lamp))
    clock_chip(E, ctx, "木曜 21:00", kin(t, 0.1, t_off), x=1700, y=80)
    q_chip(ctx, "ミホ：金曜から　／　タクヤ：水曜から", 960, 230, kin(t, L(3, "a") + 0.2, t_off), col=hexc("#2c3d5a"), size=32)


sfx_at("s4_c06", (None, 0.3, 0, "draw", -11), (2, "a", 0.0, "paper", -10), (2, "a", 0.6, "vibe", -12), (None, 16.4, 0, "switch", -9))


# ----------------------------------------------------------------------------- 終盤
@cut("s5_c01")
def _(E, ctx, seg, t):
    L = seg.L
    wood_top(ctx)
    # back: Ryo's stopped pen (soft)
    a4(ctx, 380, 300, 1.15, rows=0.35, seed=1, rot=-0.05)
    hand_pen(ctx, 330, 210, 0.7, COL["ryo"], t, moving=0.0)
    haze(ctx, 120, 60, 560, 480, 0.9)
    # front: Miho over the shoulder
    paused = L(1, "a") < t < L(1, "b") + 0.3
    rows = 8.0 + 1.6 * lin(t, 0, L(1, "a")) + 0.4 * lin(t, L(1, "b") + 0.3, L(2, "a"))
    a4(ctx, 1150, 560, 2.4, rows=rows, seed=51, rot=0.03)
    row = min(9, int(rows))
    nib_y = 560 + (-148.5 + 52 + row * 23) * 2.4
    hand_pen(ctx, 1000 + 260 * (rows % 1.0), nib_y, 1.3, COL["miho"], t, moving=0.0 if paused else 1.0)
    back_view(ctx, "miho", 1700, 1260, 1.6, t, turn=-0.3)
    clock_chip(E, ctx, "翌週の金曜 16:00", kin(t, 0.1), x=1600, y=80)
    senpai(ctx, seg, t, x=170, y=1010, s=0.92)


sfx_at("s5_c01", (None, 0.2, 0, "draw", -12), (1, "b", 0.3, "draw", -12), (2, "a", -0.1, "desk_bell", -9))


@cut("s5_c02")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(**{f"{c}__a4": 1.0 for c in ORDER}, ryo__rows=3, akira__rows=4, miho__rows=8, takuya__rows=6)
    ps = talk_poses(seg, t, expr={"ryo": "tired", "miho": "calm", "takuya": "happy", "akira": "surprise"})
    classroom(E, ctx, seg, t, D, clock=16.4)
    k = kin(t, 0.2)
    board(ctx, 340, 26, 1240, 330)
    label(ctx, "金曜の小テスト（順位）", 640, 80, 32, PEN_INK, k)
    for i, (a, b) in enumerate((("1位", "リョウ"), ("…", ""), ("4位", "ミホ"))):
        label(ctx, f"{a}　{b}", 640, 150 + i * 62, 36, PEN_INK, kin(t, 0.6 + 0.2 * i))
    line(ctx, [(960, 60), (960, 320)], hexc("#c9cfda"), 3)
    label(ctx, "今日の白紙テスト（30点満点）", 1270, 80, 32, PEN_INK, kin(t, 1.0))
    for i, (nm, sc) in enumerate((("ミホ", 24), ("タクヤ", 17), ("アキラ", 13), ("リョウ", 12))):
        label(ctx, f"{nm}　{sc}", 1270, 140 + i * 50, 36, PEN_INK, kin(t, 1.4 + 0.3 * i))
    senpai(ctx, seg, t, x=170, y=1010, s=0.92)


sfx_at("s5_c02", (None, 0.6, 0, "draw", -11), (None, 1.4, 0, "draw", -11), (3, "a", 0.0, "thud", -12))


@cut("s5_c03")
def _(E, ctx, seg, t):
    L = seg.L
    t_sw = L(6, "a") - 0.3
    if t < t_sw:
        dpanel(ctx, seg.key, "まとめて回す／間を空けて回す", "実験")
        label(ctx, "単語カード学習の実験（3つの実験）", 960, 200, 34, TEXT, kin(t, L(0, "b") + 0.1, L(5, "a")))
        for j, (x0, nm, a) in enumerate(((160, "間を空けて回す", L(1, "a") + 0.8), (1020, "まとめて回す", L(1, "a") + 2.0))):
            k = kin(t, a)
            slot(ctx, x0, 250, 740, 300, kin(t, 0.3))
            label(ctx, nm, x0 + 370, 290, 32, TEXT, k)
            for i in range(4):
                xx = x0 + 120 + i * 165 if j == 0 else x0 + 250 + i * 40
                word_card(ctx, xx, 440, 0.4, alpha=k, rot=0.0 if j == 0 else -0.05 + 0.03 * i)
                if j == 0 and i < 3 and k > 0:
                    label(ctx, "…", xx + 82, 440, 30, MUTED, k)
        for (y, v, txt, a, sub) in ((640, 0.90, "参加者の90%で「間を空けた」ほうが成績が高い", L(2, "b") + 0.1, ""),
                                    (770, 0.72, "72%が「まとめて」のほうが効果的と回答", L(4, "b") + 0.1, "最初の回のあと")):
            k = kin(t, a, d=0.7)
            if k <= 0:
                continue
            rrect(ctx, 200, y, 700, 44, 10); ctx.set_source_rgba(*GREY[:3], 0.6); ctx.fill()
            rrect(ctx, 200, y, 700 * v * ease_out(k), 44, 10); ctx.set_source_rgba(*ACCENT[:3], 0.95); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
            label(ctx, "参加者", 180, y + 22, 24, MUTED, k, anchor="r")
            label(ctx, txt, 940, y + 22, 30, TEXT, k, anchor="l")
            if sub:
                tag_box(ctx, sub, 1600, y - 30, k, col=MUTED, size=22)
        statement(ctx, "まとめてやった直後の「完璧」は、その日の完璧", kin(t, L(5, "a") + 0.2), y=210, size=40)
        return
    sp = ease(lin(t, L(9, "a") + 1.2, L(9, "a") + 3.0))
    pa = pose1(seg, t, "akira", "surprise" if L(8, "a") - 0.2 < t < L(8, "b") + 0.4 else "determined")
    pose_table(pa)
    sig1(pa, "akira", t, L(9, "a") - 0.4, 1.4)
    pt = pose1(seg, t, "takuya", "happy")

    def items(cx):
        if sp <= 0:
            card_stack(cx, 760, 760, 0.8, band=2, top=ANGLER, persp=0.55)
        else:
            for i, d in enumerate(("月", "水", "金")):
                x = lerp(760, 520 + i * 260, sp)
                card_stack(cx, x, 760, 0.7, n=10, persp=0.55)
                kk = lin(sp, 0.6, 1.0)
                if kk > 0:
                    circle(cx, x + 70, 712, 26); fill_stroke(cx, hexc("#fbfbf7"), RED, 3)
                    draw_text(cx, d, x + 70, 712, 26, RED, "K", alpha=kk)
    seat_close(E, ctx, t, "akira", pa, bx=760, s=1.3, clock=16.5, items=items, others=(("takuya", 1560, 1.05, pt),))


sfx_at("s5_c03", (1, "a", 0.8, "pop", -11), (1, "a", 2.0, "pop", -11), (2, "b", 0.1, "whoosh_low", -10), (4, "b", 0.1, "whoosh_low", -10),
       (5, "a", 0.2, "soft_pop", -9), (8, "a", 0.0, "buzz", -12), (9, "a", 0.8, "tighten", -10), (9, "a", 1.4, "card", -10),
       (9, "a", 2.2, "card", -10), (9, "a", 3.0, "draw", -11))


PRED = (("リョウ", "16"), ("アキラ", "15"), ("タクヤ", "15"), ("ミホ", "14"))


@cut("s5_c04")
def _(E, ctx, seg, t):
    L = seg.L
    wood_top(ctx)
    op = ease(lin(t, 0.4, 1.3))
    envelope(ctx, 960, 360 - 120 * lin(t, L(1, "a"), L(1, "a") + 1.0), 1.3, sealed=1.0, open_k=op,
             alpha=1.0 - lin(t, L(1, "a") + 0.6, L(1, "a") + 1.2))
    for i, (nm, num) in enumerate(PRED):
        a = L(1, "a") + 0.2 + 0.35 * i
        u = ease(lin(t, a, a + 0.7))
        if u > 0:
            pred_card(ctx, lerp(960, 390 + i * 380, u), lerp(360, 600, u), lerp(0.9, 1.6, u), num=num, name=nm, rot=(i - 1.5) * 0.04 * u)
    chip(E, ctx, "予測カード「1週間後、30個のうちいくつ書ける？」", kin(t, L(0, "b") + 0.1), y=200, size=34)
    senpai(ctx, seg, t, x=170, y=1080, s=0.8, span=(-1, L(0, "b") + 1.0))


sfx_at("s5_c04", (0, "a", 0.4, "paper", -8), (1, "a", 0.2, "card", -10), (1, "a", 0.55, "card", -10), (1, "a", 0.9, "card", -10),
       (1, "a", 1.25, "card", -10))


@cut("s5_c05")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "予測と、1週間後の実際", "実験")
    tag_box(ctx, "単語ペアの実験", 1660, 142, kin(t, 0.3), size=26)
    label(ctx, "外国語の単語ペア　40組", 820, 200, 32, TEXT, kin(t, L(0, "b") + 0.1, L(5, "a")))
    cols = ((560, "予測", L(1, "b") + 0.1), (1360, "1週間後の実際", L(3, "a") + 0.1))
    top, bot = 290, 700
    for x, nm, a in cols:
        k = kin(t, a)
        slot(ctx, x - 300, 250, 600, 500, kin(t, 0.3))
        label(ctx, nm, x, 280, 32, TEXT, k)
        if k > 0:
            line(ctx, [(x - 120, top + 40), (x - 120, bot)], MUTED[:3] + (k,), 3)
            for pct in (0, 50, 100):
                yy = bot - (bot - top - 40) * pct / 100
                line(ctx, [(x - 130, yy), (x - 110, yy)], MUTED[:3] + (k,), 3)
                label(ctx, f"{pct}%", x - 140, yy, 22, MUTED, k, anchor="r")
    ky = lambda p: bot - (bot - top - 40) * p / 100
    kp = kin(t, L(2, "b") + 0.1, d=0.6)
    if kp > 0:
        rrect(ctx, 460, ky(56), 240, ky(44) - ky(56), 10); ctx.set_source_rgba(*BAR5[:3], 0.85 * kp); ctx.fill()
        label(ctx, "どのグループも 約50%前後", 580, ky(56) - 34, 28, BAR5, kp)
    kr = kin(t, L(3, "b") + 0.1, d=0.8)
    if kr > 0:
        y0, y1 = ky(33), ky(33 + (80 - 33) * ease_out(kr))
        rrect(ctx, 1300, y1, 120, y0 - y1, 10); ctx.set_source_rgba(*ACCENT[:3], 0.95); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
        label(ctx, "33%", 1440, y0, 30, TEXT, kr, anchor="l")
        label(ctx, "約80%", 1440, ky(80), 30, GOLD, kr, anchor="l")
    tag_box(ctx, "この実験では、予測と結果はほぼ無関係", 700, 800, kin(t, L(4, "a") + 0.3), size=26)
    statement(ctx, "自分の手応えでは、勉強のよしあしは測れない", kin(t, L(5, "a") + 0.2), y=200, size=42)


sfx_at("s5_c05", (2, "b", 0.1, "pop", -10), (3, "b", 0.1, "whoosh_low", -10), (4, "a", 0.3, "soft_pop", -10), (5, "a", 0.2, "ding", -10))


@cut("s5_c06")
def _(E, ctx, seg, t):
    L = seg.L
    r0, k0, m0 = L(4, "a"), L(7, "a"), L(11, "a")
    D = desk7(**{f"{c}__a4": 1.0 for c in ORDER if c != "miho"}, ryo__rows=3, akira__rows=4, takuya__rows=6,
              ryo__note=1.0, ryo__tally=14, ryo__rx=-10, ryo__read=0.0, akira__cards=1.0, akira__ncards=10, miho__stack=1.0,
              takuya__tab=1.0, takuya__tab_t=t)
    D["ryo"]["nclosed"] = ease(lin(t, r0 + 1.4, r0 + 2.4)); D["ryo"]["sheet_in"] = ease(lin(t, r0 + 2.4, r0 + 3.2))
    D["takuya"]["tmode"] = "paused" if t > k0 + 1.2 else "video"
    D["miho"]["scard"] = ease(lin(t, m0 + 1.3, m0 + 2.0))
    ps = talk_poses(seg, t, expr={"ryo": "calm", "akira": "happy", "miho": "calm", "takuya": "determined"})
    sig(ps, "ryo", t, r0 - 0.2); sig(ps, "takuya", t, k0 - 0.2); sig(ps, "miho", t, m0 - 0.2)
    cam = cam_path(t, [(0.0, 1.0, two_cam("ryo", "akira", z=1.45)),
                       (L(5, "a") - 0.5, L(5, "a") + 0.4, two_cam("miho", "takuya", z=1.45)),
                       (L(8, "a") - 0.5, L(8, "a") + 0.4, two_cam("akira", "miho", z=1.45)),
                       (m0 - 0.4, m0 + 0.6, two_cam("miho", "takuya", z=1.45))], start=CAM_FULL)
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.6)
    senpai(ctx, seg, t, x=1700, y=1010, s=0.9, side=1)

    def ins_ryo(cx):
        cx.set_source_rgba(*WOOD_TOP); cx.paint()
        summary_note(cx, 1720, 720, 0.95, tally_n=14, closed=D["ryo"]["nclosed"], sheet_in=D["ryo"]["sheet_in"])

    def ins_tk(cx):
        cx.set_source_rgba(*WOOD_TOP); cx.paint()
        tablet(cx, 1600, 650, 240, 160, content=lect_screen(t, frozen=t > k0 + 1.2, board_k=1.0), paused=t > k0 + 1.2)
        a4(cx, 1800, 760, 0.6, alpha=kin(t, k0 + 1.8), rot=0.06)

    def ins_mh(cx):
        cx.set_source_rgba(*WOOD_TOP); cx.paint()
        clip_stack(cx, 1720, 770, 0.9, card=D["miho"]["scard"])
    if r0 < t < L(5, "a") - 0.6:
        magnifier(ctx, 1720, 720, 180, kin(t, r0 + 0.8, L(5, "a") - 0.6), ins_ryo)
    elif k0 < t < L(8, "a") - 0.6:
        magnifier(ctx, 1720, 720, 180, kin(t, k0 + 0.6, L(8, "a") - 0.6), ins_tk)
    elif t > m0:
        magnifier(ctx, 1720, 720, 180, kin(t, m0 + 0.6), ins_mh)


sfx_at("s5_c06", (4, "a", 1.4, "book_close", -9), (4, "a", 2.4, "paper", -10), (7, "a", 1.2, "clink", -10), (7, "a", 1.8, "paper", -10),
       (11, "a", 1.3, "clink", -9))


@cut("s5_c07")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(**{f"{c}__a4": 1.0 for c in ORDER})
    classroom(E, ctx, seg, t, D, poses=talk_poses(seg, t, expr={c: "calm" for c in ORDER}), clock=16.8)
    out = L(2, "a") - 0.2
    for cid, txt, a in (("ryo", "スラスラ読める", 0.4), ("takuya", "完全に理解した", 1.5), ("akira", "連続で正解できる", 2.8)):
        x, y = screen_of(CAM_FULL, cid, -480)
        k = kin(t, a, out)
        q_chip(ctx, txt, x, y, k, col=shade(COL[cid], 0.7), size=30)
    statement(ctx, "どれも、その場の手応え", kin(t, L(1, "a") + 0.4, out), y=520, size=44, col=TEXT)
    statement(ctx, "勉強の手応えは、ウソをつく。", kin(t, L(2, "a"), L(3, "a")), y=200, size=52)
    statement(ctx, "信じていいのは、本を閉じて白紙に書けた数だけ", kin(t, L(3, "a"), L(4, "a") - 0.1), y=200, size=44)
    memo_card(ctx, 960, 120, ["読むのは1回。あとは閉じて書き出す", "1回書けても外さない。日を空けて、もう1回"],
              [lin(t, L(4, "a"), L(4, "a") + 1.2), lin(t, L(5, "a"), L(5, "a") + 1.4)], title="", w=980, size=38, k=kin(t, L(4, "a") - 0.1))


sfx_at("s5_c07", (2, "a", 0.0, "ding", -9), (3, "a", 0.0, "soft_pop", -10), (4, "a", 0.0, "draw", -11), (5, "a", 0.0, "draw", -11))


@cut("s5_c08")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk7(**{f"{c}__a4": 1.0 for c in ORDER}, ryo__first=ease(lin(t, L(1, "a"), L(1, "b"))))
    ps = talk_poses(seg, t, expr={c: "calm" for c in ORDER})
    pose_write(ps["ryo"], t, 0.5, stop=t > L(1, "b"))
    cam = cam_path(t, [(0.0, L(1, "b"), desk_cam("ryo", z=3.0, dx=10))], start=CAM_FULL)
    classroom(E, ctx, seg, t, D, cam=cam, poses=ps, clock=16.8)

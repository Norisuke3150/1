"""Episode 8「ジムの定額契約と過信」 — cut-driven scenes.  Every cut of script.json has a draw function; times come
from build/plan.json (line start/end on the assembled audio).  Parts: 'pre' (導入, before the OP) and 'main' (第1章〜終盤 + 2.5 s tail).
Story numbers (円・整数の回・日付) only appear handwritten on props; research numbers (ドル・%・人・小数の回) only on the navy
panels, and the two never share a frame."""
import json
from base3 import bubble, box, arrow, cam_path, world_to_screen
from engine import *
from props3 import RED, NAVY_TXT
from world8 import *
from gym8 import *

PLAN = json.load(open(os.path.join(ROOT, "build", "plan.json")))
SEC = {s["section_id"]: s for s in SCRIPT["sections"]}
CUTS = {c["cut_id"]: dict(c, sec=s["section_id"]) for s in SCRIPT["sections"] for c in s["cuts"]}
LINE = {l["line_id"]: l for c in CUTS.values() for l in c["lines"]}
SPK = {"リョウ": "ryo", "アキラ": "akira", "ミホ": "miho", "タクヤ": "takuya", "先輩": "senpai", "講師": "lecturer", "受付": "receptionist"}
ACCENT = hexc("#e0b13e")            # diagram accent (script: yellow #e0b13e)
GOLD = hexc("#ffd84d")
BAR5 = hexc("#8fb8e6")              # "5分後" bars
GREY = hexc("#8a96ab")
ORANGE_TINT = (1.0, 0.52, 0.18, 0.13)

CITE = {
    "s0_c02": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s1_c02": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s1_c09": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s2_c08": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s2_c09": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s3_c08": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s3_c10": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s3_c11": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s4_c06": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s4_c08": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s5_c02": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s5_c03": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s5_c05": "出典：DellaVigna & Malmendier (2006), American Economic Review",
    "s5_c07": "出典：LSE Business Review (2016)、M. D. Grubb の研究の解説",
}
SENPAI = Character("senpai")
LECT = Character("lecturer")
RECEP = Character("receptionist")
EXTRA = {"senpai": SENPAI, "lecturer": LECT, "receptionist": RECEP}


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
    C = E.C[cid] if cid in E.C else EXTRA[cid]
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



# ----------------------------------------------------------------------------- ep08 helpers
def desk8(**over):
    d = {c: dict(flyer=0.0, circ=None, circ_k=1.0, red_k=0.0, calc_k=0.0, note_k=0.0, otoku=0.0, meisai=0, mtop=1.0, gold=0.0, worn=0.0,
                 card=0.0, cards=0.0, gold_in=0.0, tix=0, tix_holes=0, techo=0.0, sched=0.0, marks="", strike=0.0, snote=0.0,
                 spaper=0.0, sp_rows=(1, 1, 1, 1), box=0.0) for c in ORDER}
    for k, v in over.items():
        cid, key = k.split("__")
        d[cid][key] = v
    return d


FLYER_CIRC = {"ryo": 0, "akira": 0, "takuya": 1, "miho": 2}


def draw_desk8(cx, D, t):
    for cid in ORDER:
        x, s = SEAT_X[cid], D[cid]
        i = ORDER.index(cid)
        y = DESK_Y + 30
        if s["flyer"]:
            flyer(cx, x - 92, y, 0.34, rot=(-0.10, 0.07, -0.06, 0.08)[i], alpha=s["flyer"], sy=PERSP, circ=s["circ"], circ_k=s["circ_k"],
                  red_k=s["red_k"], calc_k=s["calc_k"], note_k=s["note_k"], otoku=s["otoku"])
        if s["meisai"]:
            meisai_stack(cx, x + 92, y, 0.55, s["meisai"], sy=PERSP, top_k=s["mtop"])
        if s["gold"]:
            gold_card(cx, x + 96, y, 0.52, 0.12, s["gold"], PERSP, worn=s["worn"])
        if s["card"]:
            member_card(cx, x + 96, y, 0.5, -0.1, s["card"], PERSP)
        if s["cards"]:
            game_cards(cx, x + 104, y - 6, 0.42, s["gold_in"], s["cards"], PERSP, rot=0.1)
        for j in range(int(s["tix"])):
            ticket_book(cx, x + 70 + j * 18, y - j * 5, 0.4, 0.08 - 0.07 * j, 1.0, PERSP, holes=(10 if j < s["tix"] - 1 else s["tix_holes"]))
        if s["techo"]:
            techo(cx, x + 118, y + 2, 0.26, 0.06, s["techo"], PERSP, rows=("4月 6回", "5月 8回", "6月 8回"), size=34)
        if s["sched"]:
            schedule(cx, x + 96, y, 0.3, -0.05, s["sched"], PERSP, marks=s["marks"], strike=s["strike"], note="先月4回", note_k=s["snote"])
        if s["spaper"]:
            senpai_paper(cx, x - 10, y + 8, 0.34, 0.03, s["spaper"], PERSP, k_rows=s["sp_rows"])


def boxes(cx, k=1.0):
    """cardboard boxes for the school festival (world, behind the desks)."""
    if k <= 0:
        return
    for i, (x, y, w, h) in enumerate(((120, 560, 180, 120), (1700, 540, 200, 140), (1760, 420, 150, 120), (60, 460, 140, 100))):
        cx.save(); cx.translate(0, (1 - k) * 40)
        cx.rectangle(x, y, w, h); fill_stroke(cx, hexc("#c99a62"), INK, 4)
        line(cx, [(x, y + 18), (x + w, y + 18)], hexc("#a87c48"), 4); line(cx, [(x + w / 2, y), (x + w / 2, y + h)], hexc("#e2c48a"), 8)
        cx.restore()


def classroom8(E, ctx, seg, t, D, cam=CAM_FULL, poses=None, tod="day", seats=None, extra=None, behind_x=None, glow=None, rainy=0.0):
    ps = poses or talk_poses(seg, t)
    sp, raw = speaking(seg, t)
    gl = dict(glow or {})
    if sp in ORDER:
        gl[sp] = max(gl.get(sp, 0), 0.5)

    def behind(cx):
        class_windows(cx, t, "evening" if tod == "evening" else "day")
        if rainy > 0:
            for (wx, wy, ww, wh) in WIN:
                cx.rectangle(wx, wy, ww, wh); cx.set_source_rgba(0.25, 0.3, 0.4, 0.7 * rainy); cx.fill()
                for i in range(18):
                    rnd = random.Random(i)
                    xx = wx + rnd.uniform(0, ww); yy = wy + (rnd.uniform(0, wh) + t * 500) % wh
                    line(cx, [(xx, yy), (xx - 4, min(wy + wh, yy + 22))], (0.8, 0.88, 1.0, 0.6 * rainy), 2)
        for c, k in gl.items():
            if k > 0:
                radial_glow(cx, SEAT_X[c], DESK_Y - 250, 280, COL[c], 0.4 * k)
        if behind_x:
            behind_x(cx)

    def on_desk(cx):
        draw_desk8(cx, D, t)
        if extra:
            extra(cx)

    E.world(ctx, cam, t, poses=ps, seats=ORDER if seats is None else seats, behind=behind, on_desk=on_desk, clock=None, plates=0.0)
    if tod == "evening":
        ctx.set_source_rgba(*ORANGE_TINT); ctx.rectangle(0, 0, W, H); ctx.fill()


def stand(E, ctx, seg, t, cid, x, s=1.4, y=None, expr="neutral", pose=None, k=1.0):
    """a standing character cut by the frame bottom (screen space). returns (pose, y)."""
    p = pose or pose1(seg, t, cid, expr)
    y = y if y is not None else H - 26 * s + 8
    bust(E, ctx, cid, x, y, s, t, pose=p, k=k)
    return p, y


def hand_at(x, y, s, p, side="r"):
    hx, hy = p["h" + side] if p.get("h" + side) else REST[side]
    return x + hx * s, y + hy * s


def holding(p, side="r", at=(70, -130)):
    p["h" + side] = at
    return p


def insert_bg(ctx, tint=None):
    wood_top(ctx)
    if tint:
        ctx.set_source_rgba(*tint); ctx.paint()


def season_tint(kind):
    return {"spring": (1.0, 0.85, 0.9, 0.08), "rain": (0.5, 0.6, 0.8, 0.12), "summer": (1.0, 0.95, 0.6, 0.08),
            "autumn": (1.0, 0.6, 0.3, 0.10), "winter": (0.75, 0.85, 1.0, 0.12)}.get(kind)


def recep(E, ctx, seg, t, x=420, y=None, s=1.25, k=1.0, expr="calm"):
    p = pose1(seg, t, "receptionist", expr)
    p["hl"] = (-70, -84); p["hr"] = (70, -84)
    y = y if y is not None else 700 + 66 * s
    bust(E, ctx, "receptionist", x, y, s, t, pose=p, k=k)
    return p


def ins_title(ctx, text, k, x=960, y=96, size=44):
    """handwritten caption scrap pinned at the top of a close-up (story props only)."""
    if k <= 0:
        return
    tw, th = text_size(text, size, "B")
    ctx.save(); ctx.translate(x, y + (1 - k) * -20); ctx.rotate(-0.02)
    ctx.rectangle(-tw / 2 - 30, -th / 2 - 14, tw + 60, th + 28); ctx.set_source_rgba(*PAPER_W[:3], 0.97 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(-30, -th / 2 - 24, 60, 20); ctx.set_source_rgba(1, 1, 1, 0.6 * k); ctx.fill()
    draw_text(ctx, text, 0, 0, size, PENCIL, "B", alpha=k)
    ctx.restore()


def two_bars(ctx, t, xs, fracs, cols, ks, values, names, base=700, hm=380, w=200, slots=True, sk=1.0):
    for x, f, c, k, v, n in zip(xs, fracs, cols, ks, values, names):
        if slots:
            slot(ctx, x - w / 2 - 30, base - hm - 70, w + 60, hm + 90, sk)
        vbar(ctx, x, base, w, hm, f, c, k, v, "")
        label(ctx, n, x, base + 40, 30, TEXT, sk)


BAR_A = hexc("#8fb8e6")
BAR_B = hexc("#e0b13e")


# ----------------------------------------------------------------------------- 導入
@cut("s0_c01")
def _(E, ctx, seg, t):
    L = seg.L
    a3, a4, a5, a6 = L(2, "a"), L(3, "a"), L(4, "a"), L(5, "a")
    D = desk8(**{f"{c}__flyer": kin(t, 0.6 + 0.7 * i, d=0.3) for i, c in enumerate(ORDER)})
    for c, ta in (("akira", a3 + 0.6), ("ryo", a4 + 1.2), ("takuya", a5 + 1.0), ("miho", a6 + 0.4)):
        D[c]["circ"] = FLYER_CIRC[c]; D[c]["circ_k"] = lin(t, ta, ta + 0.9)
    D["ryo"]["calc_k"] = lin(t, a4 + 0.2, a4 + 1.0); D["ryo"]["note_k"] = lin(t, L(3, "b") - 0.8, L(3, "b"))
    D["takuya"]["otoku"] = 0.3 + 0.7 * pulse(t, a5, L(4, "b")) if t > a5 else 0.3
    ps = talk_poses(seg, t, expr={"akira": "determined", "ryo": "calm", "takuya": "happy", "miho": "calm"})
    sig(ps, "akira", t, a3 - 0.2); sig(ps, "ryo", t, a4 - 0.3); sig(ps, "takuya", t, a5 - 0.2); sig(ps, "miho", t, a6 - 0.3)
    if t > a4 + 0.2 and t < L(3, "b"):
        pose_write(ps["ryo"], t, 0.8)
    if L(6, "a") < t:
        ps["akira"]["expr"] = "puzzled"
    cam = cam_path(t, [(a3 - 0.5, a3 + 0.3, two_cam("ryo", "akira", z=1.5)), (a5 - 0.5, a5 + 0.3, two_cam("miho", "takuya", z=1.5)),
                       (L(6, "a") - 0.4, L(6, "a") + 0.5, CAM_FULL)])
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    senpai(ctx, seg, t, x=170, y=1010, s=0.92)
    if a6 < t < L(6, "a") - 0.2:       # Miho scrolls her calendar back
        k = kin(t, a6 + 0.1, L(6, "a") - 0.2)
        rows = [("3/27", "ジム ✓"), ("3/21", "ジム ✓"), ("3/16", "ジム ✓"), ("3/10", "ジム ✓"), ("3/6", "ジム ✓"), ("3/2", "ジム ✓")]
        app_phone(ctx, 1640, 560, 250, "カレンダー　3月", rows, alpha=k, head_col=shade(COL["miho"], 0.8), size=24,
                  scroll=-1.5 + 1.5 * ease(lin(t, a6 + 0.2, a6 + 1.6)))


sfx_at("s0_c01", (None, 0.6, 0, "paper", -10), (None, 1.3, 0, "paper", -11), (None, 2.0, 0, "paper", -11), (None, 2.7, 0, "paper", -11),
       (2, "a", 0.6, "draw", -12), (3, "a", 0.3, "draw", -12), (4, "a", 1.0, "draw", -12), (5, "a", 0.4, "draw", -12))


@cut("s0_c02")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "来月、何回行く？", "研究")
    statement(ctx, "来月の自分は、今の自分より働き者", kin(t, 0.2, L(1, "a") - 0.1), y=480, size=48, col=TEXT)
    kl = kin(t, L(1, "a"))
    slot(ctx, 140, 150, 780, 600, kl)
    label(ctx, "モールで聞いた48人", 530, 200, 34, TEXT, kin(t, L(1, "a") + 0.4))
    label(ctx, "（2002年・カリフォルニア）", 530, 244, 24, MUTED, kin(t, L(1, "a") + 0.6))
    icon_band(ctx, 170, 330, 720, 48, 0, alpha=kin(t, L(1, "a") + 1.0), rows=2, h=50)
    base, hm = 690, 260
    vbar(ctx, 530, base, 180, hm, 9.5 / 10, BAR_A, kin(t, L(2, "b") + 0.1, d=0.7), "月9.50回")
    label(ctx, "予想の平均", 530, base + 34, 28, MUTED, kin(t, L(2, "b") + 0.1))
    kd = kin(t, L(3, "a"))
    if kd > 0:
        line(ctx, [(960, 150), (960, 150 + 600 * kd)], (1, 1, 1, 0.6), 4)
    slot(ctx, 1000, 150, 780, 600, kin(t, L(3, "a") + 0.3))
    label(ctx, "3つのジムの記録　7,752人", 1390, 200, 34, TEXT, kin(t, L(3, "a") + 0.6))
    label(ctx, "（1997〜2001年・ニューイングランド）", 1390, 244, 24, MUTED, kin(t, L(3, "a") + 0.8))
    band(ctx, 1040, 300, 700, 70, kin(t, L(3, "a") + 1.0), hexc("#5d6b82"))
    label(ctx, "7,752人", 1390, 335, 28, TEXT, kin(t, L(3, "a") + 1.2))
    vbar(ctx, 1390, base, 180, hm, 4.17 / 10, BAR_B, kin(t, L(4, "b") + 0.1, d=0.7), "月4.17回")
    label(ctx, "実際の平均", 1390, base + 34, 28, MUTED, kin(t, L(4, "b") + 0.1))
    tag_box(ctx, "聞いた相手と、記録の相手は、別の人たち", 960, 800, kin(t, L(4, "b") + 0.4), size=28)
    statement(ctx, "実際は、予想の半分以下", kin(t, L(6, "a") + 0.2), y=110, size=42)


sfx_at("s0_c02", (1, "a", 0.0, "pop", -10), (2, "b", 0.1, "soft_pop", -9), (3, "a", 0.0, "whoosh", -11), (4, "b", 0.1, "soft_pop", -9),
       (6, "a", 0.2, "ding", -10))


@cut("s0_c03")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(**{f"{c}__flyer": 1.0 for c in ORDER}, **{f"{c}__circ": FLYER_CIRC[c] for c in ORDER},
              ryo__calc_k=1.0, ryo__note_k=1.0, takuya__otoku=0.3)
    ps = talk_poses(seg, t, expr={"takuya": "puzzled", "miho": "calm"})
    t5 = L(4, "a")
    cam = cam_path(t, [(L(2, "a"), t5, (1.25, 960, 690, 960, 560)), (t5, t5 + 2.4, desk_cam("ryo", z=3.2, dx=-92))])
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    for cid, txt in (("ryo", "月額"), ("akira", "月額"), ("takuya", "年額"), ("miho", "回数券")):
        x, y = screen_of(cam, cid, -470)
        q_chip(ctx, txt, x, y, kin(t, L(2, "a") + 0.3 * ORDER.index(cid), t5 - 0.4), col=shade(COL[cid], 0.7), size=30)
    if t > t5 + 2.0:
        k = kin(t, t5 + 2.0, d=0.5)
        insert_bg(ctx)
        ctx.save(); ctx.push_group()
        fs = 1.7 + 0.08 * lin(t, t5 + 2.0, seg.dur)
        flyer(ctx, 960, 450, fs, rot=0.0, circ=0, calc_k=1.0, note_k=1.0)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()
        if k > 0.5:
            ring(ctx, 960 - 20 * fs, 450 + 198 * fs, 120 * fs, 22 * fs, lin(t, t5 + 2.8, t5 + 3.8), REDPEN, 5)


sfx_at("s0_c03", (2, "a", 0.3, "pop", -12), (2, "a", 0.6, "pop", -12), (2, "a", 0.9, "pop", -12), (2, "a", 1.2, "pop", -12),
       (4, "a", 2.0, "whoosh_low", -11))


# ============================================================================ chapter banner (overlay, no extra time)
BANNER = {"s1": ("miho", "第1章", "ミホ「割高な回数券」"), "s2": ("takuya", "第2章", "タクヤ「2か月分タダ」"),
          "s3": ("ryo", "第3章", "リョウ「いつでもやめられる」"), "s4": ("akira", "第4章", "アキラ「やめなかった男」"),
          "s5": (None, "終盤", "15か月目「同じ質問、もう一度」")}


def chapter_banner(ctx, sec, tl, dur=3.8):
    if sec not in BANNER or tl < 0 or tl > dur:
        return
    cid, head, title = BANNER[sec]
    col = COL[cid] if cid else hexc("#7d8aa3")
    ki = ease_out(lin(tl, 0.0, 0.5)); ko = ease_in(lin(tl, dur - 0.5, dur))
    k = ki * (1 - ko)
    tw, th = text_size(title, 40, "K")
    hw_, _ = text_size(head, 30, "K")
    w = tw + hw_ + 120
    x = 40 - (1 - ki) * (w + 60)
    ctx.save()
    rrect(ctx, x, 36, w, 84, 20); ctx.set_source_rgba(0.04, 0.06, 0.11, 0.9 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], k); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, x + 14, 50, hw_ + 36, 56, 14); ctx.set_source_rgba(*shade(col, 0.85)[:3], k); ctx.fill()
    draw_text(ctx, head, x + 32 + hw_ / 2, 78, 30, TEXT, "K", alpha=k)
    draw_text(ctx, title, x + hw_ + 76, 78, 40, TEXT, "K", anchor="l", alpha=k, stroke=3, stroke_col=INK)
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


# ----------------------------------------------------------------------------- 第1章 ミホ
MIHO_APR = ("4/6", "4/8", "4/12", "4/17", "4/22", "4/28")
MIHO_MAY = ("5/2", "5/7", "5/10", "5/14", "5/18", "5/22", "5/26", "5/30")
MIHO_JUN = ("6/3", "6/6", "6/10", "6/13", "6/17", "6/20", "6/24", "6/27")


def lobby(E, ctx, seg, t, people, poster_k=0.0, poster_hi=0.0, rec_k=1.0, rec_x=330, counter_x1=700):
    """reception: receptionist behind the counter (left), customers standing (right). people: [(cid, x, s, pose)]."""
    gym_counter_bg(ctx, t, poster_k, poster_hi)
    recep(E, ctx, seg, t, x=rec_x, k=rec_k)
    counter_front(ctx, 700, t, x0=-20, x1=counter_x1)
    out = {}
    for cid, x, s, p in people:
        out[cid] = stand(E, ctx, seg, t, cid, x, s, pose=p)
    return out


@cut("s1_c01")
def _(E, ctx, seg, t):
    L = seg.L
    t_run = L(3, "a") - 0.4
    ps = {c: pose1(seg, t, c, e) for c, e in (("akira", "happy"), ("ryo", "calm"), ("takuya", "happy"), ("miho", "calm"))}
    holding(ps["akira"], "r", (80, -150)); holding(ps["ryo"], "r", (70, -120)); holding(ps["takuya"], "r", (70, -160))
    holding(ps["miho"], "l", (-40, -130)); holding(ps["miho"], "r", (40, -134))
    sig1(ps["miho"], "miho", t, L(1, "a") - 0.2)
    if t > L(2, "b"):
        ps["akira"]["expr"] = "determined"
    sig1(ps["akira"], "akira", t, L(2, "b") - 0.1, 1.2)
    ax = 1360 + 900 * ease_in(lin(t, t_run, t_run + 1.0))
    if t < t_run + 1.2:
        gym_counter_bg(ctx, t, 0.0)
        recep(E, ctx, seg, t, x=300)
        counter_front(ctx, 700, t, x0=-20, x1=560)
        for cid, x, s in (("ryo", 720, 1.1), ("takuya", 1040, 1.1)):
            p, y = stand(E, ctx, seg, t, cid, x, s, pose=ps[cid])
            hx, hy = hand_at(x, y, s, p)
            (gold_card if cid == "takuya" else member_card)(ctx, hx, hy - 30, 0.5, 0.15)
        p, y = stand(E, ctx, seg, t, "miho", 1690, 1.25, pose=ps["miho"])
        ticket_book(ctx, 1690, y - 120 * 1.25, 0.55, -0.04)
        p, y = stand(E, ctx, seg, t, "akira", ax, 1.2, pose=ps["akira"])
        hx, hy = hand_at(ax, y, 1.2, p)
        member_card(ctx, hx, hy - 30, 0.5, -0.2)
        return
    insert_bg(ctx, season_tint("spring"))
    season_strip(ctx, t, ("sakura",), y=110)
    tb = t_run + 1.2
    ticket_book(ctx, 960, 560, 2.4, -0.03, kin(t, tb, d=0.4), dates=("4/6",), new_k=lin(t, L(3, "a") + 1.2, L(3, "a") + 2.4))
    hand_pen(ctx, 960 - 138 * 2.4 + 40 * 2.4 + 50 * lin(t, L(3, "a") + 1.2, L(3, "a") + 2.4), 560 - 20 * 2.4, 0.8, COL["miho"], t,
             moving=1.0 if t < L(3, "a") + 2.4 else 0.0)


sfx_at("s1_c01", (2, "b", 0.0, "tighten", -10), (3, "a", -0.4, "whoosh", -10), (3, "a", 0.8, "page", -10), (3, "a", 1.2, "draw", -11))


@cut("s1_c02")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "モールで聞いた48人　2つ目の質問", "研究")
    label(ctx, "（2002年・カリフォルニア）", 960, 196, 26, MUTED, kin(t, 0.4))
    label(ctx, "「もし来月、5回通うと思うなら」", 960, 262, 36, TEXT, kin(t, L(1, "a") + 0.2))
    for i, (txt, x) in enumerate((("月70ドルの定額", 640), ("100ドルの10回券", 1280))):
        slot(ctx, x - 250, 310, 500, 130, kin(t, L(1, "a") + 0.3))
        tag_box(ctx, txt, x, 375, kin(t, L(1, "a") + 2.0 + 1.6 * i), col=ACCENT if i == 1 else hexc("#8fb8e6"), size=38)
    kb = kin(t, L(2, "a"))
    hi = lin(t, L(2, "a") + 0.4, L(2, "a") + 2.2)
    icon_band(ctx, 240, 560, 1440, 48, 30, k_hi=hi, alpha=kb, rows=2, h=64, hi=ACCENT)
    tag_box(ctx, "48人中30人が「10回券」", 960, 750, kin(t, L(2, "b") - 0.3), size=34)
    q_chip(ctx, "同じ48人の予想：月9.50回", 960, 480, kin(t, L(3, "a") + 0.3, L(5, "a")), size=30)
    statement(ctx, "間違えるのは計算じゃない。来月の自分の見積もり", kin(t, L(5, "a") + 0.2), y=480, size=40)


sfx_at("s1_c02", (1, "a", 2.0, "pop", -10), (1, "a", 3.6, "pop", -10), (2, "a", 0.4, "grid", -11), (5, "a", 0.2, "ding", -10))


@cut("s1_c03")
def _(E, ctx, seg, t):
    insert_bg(ctx, season_tint("spring"))
    season_strip(ctx, t + 2, ("sakura",), y=110, speed=420)
    n = 2 + int(clamp(t / max(0.1, seg.dur - 0.3)) * 4)
    ticket_book(ctx, 960, 580, 2.4, -0.03, dates=MIHO_APR[:n])
    ins_title(ctx, "4月：6回", kin(t, 0.2))


sfx_at("s1_c03", (None, 0.2, 0, "draw", -12))


@cut("s1_c04")
def _(E, ctx, seg, t):
    L = seg.L
    ti = L(3, "a") - 0.3
    if t < ti:
        gym_floor_bg(ctx, t)
        pa = pose1(seg, t, "akira", "happy"); pa["sweat"] = 1.0
        pa["hr"] = (150, -330 + 20 * math.sin(t * 9)); pa["hr_shape"] = "open"
        pa["bob"] = 4 * math.sin(t * 9)
        stand(E, ctx, seg, t, "akira", 620, 1.25, y=720, pose=pa)
        treadmill_front(ctx, 620, 720, 1.25, t, 1.0, screen="")
        pm = pose1(seg, t, "miho", "calm"); pm["bob"] = 2 * math.sin(t * 6)
        stand(E, ctx, seg, t, "miho", 1320, 1.25, y=720, pose=pm)
        treadmill_front(ctx, 1320, 720, 1.25, t, 0.6)
        return
    insert_bg(ctx, season_tint("spring"))
    season_strip(ctx, t, ("sakura", "leaf"), y=110)
    u = lin(t, ti + 0.3, seg.dur - 0.6)
    n = 6 + int(u * 4)
    if u < 0.75:
        ticket_book(ctx, 960, 580, 2.4, -0.03, dates=(MIHO_APR + MIHO_MAY)[:n], new_k=lin(t, ti + 0.3, ti + 1.0) if n == 6 else 1.0)
    else:
        kk = lin(u, 0.75, 0.9)
        ticket_book(ctx, 960 - 1200 * ease_in(kk), 580, 2.4, -0.03 - 0.2 * kk, dates=(MIHO_APR + MIHO_MAY)[:10])
        ticket_book(ctx, 960 + 900 * (1 - ease_out(lin(u, 0.82, 1.0))), 580, 2.4, 0.02, dates=MIHO_MAY[4:4 + int(1 + 3 * lin(u, 0.85, 1.0))])
    ins_title(ctx, "5月：8回", kin(t, L(3, "a") + 0.2))


sfx_at("s1_c04", (0, "a", 0.0, "whoosh_low", -12), (3, "a", 0.0, "draw", -11), (3, "a", 0.8, "page", -10))


def locker_pair(E, ctx, seg, t, a, b, xa=640, xb=1280, s=1.55, ea="neutral", eb="neutral", pa=None, pb=None):
    gym_locker_bg(ctx, t)
    stand(E, ctx, seg, t, a, xa, s, expr=ea, pose=pa)
    if b:
        stand(E, ctx, seg, t, b, xb, s, expr=eb, pose=pb)


@cut("s1_c05")
def _(E, ctx, seg, t):
    L = seg.L
    tl = L(2, "a") - 0.4
    if t < tl:
        D = desk8()
        ps = talk_poses(seg, t, expr={"miho": "calm"})
        ps["miho"]["look"] = (-10, -6)
        sig(ps, "miho", t, L(1, "a"))
        cam = cam_path(t, [(0.0, 2.0, (1.5, 1330, 400, 960, 470))], start=(1.4, 1330, 420, 960, 480))
        classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["miho"], rainy=1.0, tod="evening")
        dim(ctx, 0.15)
        x, y = screen_of(cam, "miho", -60)
        ticket_book(ctx, x + 230, y + 40, 0.5, 0.2, kin(t, 0.6))
        return
    pr = pose1(seg, t, "ryo", "calm"); pm = pose1(seg, t, "miho", "calm")
    sig1(pr, "ryo", t, L(2, "a") - 0.2)
    holding(pm, "r", (60, -140))
    sl = ease_out(lin(t, tl, tl + 0.8))
    locker_pair(E, ctx, seg, t, "ryo", "miho", xa=600 - 200 * (1 - sl), xb=1320 + 200 * (1 - sl), pa=pr, pb=pm)
    hx, hy = hand_at(1320 + 200 * (1 - sl), H - 26 * 1.55 + 8, 1.55, pm)
    ticket_book(ctx, hx, hy - 40, 0.55, 0.1, dates=MIHO_MAY[:3], holes=0)
    rain(ctx, t, 0.0)


sfx_at("s1_c05", (None, 0.3, 0, "chime_soft", -14), (2, "a", -0.4, "whoosh", -11))


@cut("s1_c06")
def _(E, ctx, seg, t):
    gym_counter_bg(ctx, t, 0.0)
    recep(E, ctx, seg, t, x=420, s=1.25)
    counter_front(ctx, 700, t)
    k = kin(t, 0.1)
    ticket_book(ctx, 900, 820, 1.2, -0.05, dates=(MIHO_MAY + MIHO_JUN)[6:16], alpha=k)
    ticket_book(ctx, 1380, 820 + 30 * (1 - k), 1.2, 0.06, holes=2, alpha=kin(t, 0.5))
    ins_title(ctx, "6月：8回", kin(t, 0.2), x=1380, y=560)


sfx_at("s1_c06", (None, 0.5, 0, "stamp", -10))


@cut("s1_c07")
def _(E, ctx, seg, t):
    gym_locker_bg(ctx, t)
    ghost = 0.35 * (1 - lin(t, 1.0, 2.6))
    if ghost > 0:
        ctx.save(); ctx.push_group()
        stand(E, ctx, seg, t, "akira", 600, 1.3, expr="happy")
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ghost); ctx.restore()
    pm = pose1(seg, t, "miho", "calm")
    pm["look"] = (-12 * ease(lin(t, 0.4, 1.4)), 0)
    stand(E, ctx, seg, t, "miho", 1260, 1.3, pose=pm)


sfx_at("s1_c07", (None, 0.4, 0, "whoosh_low", -12))


@cut("s1_c08")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(miho__tix=3, miho__tix_holes=2, miho__techo=kin(t, 0.2), ryo__meisai=3, takuya__gold=1.0, akira__card=1.0)
    ps = talk_poses(seg, t, expr={"miho": "determined", "takuya": "surprise", "ryo": "calm", "akira": "neutral"})
    if t > L(2, "a"):
        ps["miho"]["expr"] = "calm"
    sig(ps, "ryo", t, L(5, "a") - 0.2); sig(ps, "miho", t, L(7, "a") - 0.4)
    pose_write(ps["miho"], t, 0.8, stop=not (0.2 < t < 3.0 or t > seg.dur - 3.2))
    cam = cam_path(t, [(0.0, 1.0, two_cam("miho", "takuya", z=1.5)), (L(5, "a") - 0.5, L(5, "a") + 0.4, two_cam("ryo", "miho", z=1.25)),
                       (L(7, "a") - 0.3, L(7, "a") + 0.5, focus_cam("miho", z=1.8, sx=700))], start=CAM_FULL)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)

    def ins(cx):
        insert_bg(cx)
        techo(cx, 1700, 700, 0.62, 0.03, rows=("4月 6回", "5月 8回", "6月 8回"),
              k_rows=(lin(t, 0.4, 1.0), lin(t, 1.0, 1.6), lin(t, 1.6, 2.2)), foot="年額　満了", foot_k=lin(t, L(7, "a") + 0.6, L(7, "a") + 1.6),
              pocket=ease(lin(t, seg.dur - 2.0, seg.dur - 1.0)), size=40)
    if t < L(1, "a") - 0.3:
        magnifier(ctx, 1700, 700, 200, kin(t, 0.3, L(1, "a") - 0.3), ins)
    elif t > L(7, "a") + 0.3:
        magnifier(ctx, 1700, 700, 200, kin(t, L(7, "a") + 0.3), ins)


sfx_at("s1_c08", (None, 0.4, 0, "draw", -12), (None, 1.0, 0, "draw", -12), (None, 1.6, 0, "draw", -12), (7, "a", 0.6, "draw", -11),
       (7, "b", 0.3, "page", -11))


@cut("s1_c09")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "2〜4か月目の来場回数", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    base, hm = 720, 380
    sk = kin(t, L(1, "a"))
    two_bars(ctx, t, (700, 1220), (0.76, 0.84), (BAR_A, BAR_B), (kin(t, L(2, "a") + 0.2, d=0.7), kin(t, L(2, "a") + 0.9, d=0.7)),
             ("", ""), ("月額会員", "年額会員"), base=base, hm=hm, sk=sk)
    kd = kin(t, L(1, "b") + 0.1)
    if kd > 0:
        y1, y2 = base - hm * 0.76, base - hm * 0.84
        line(ctx, [(820, y1), (1110, y1)], (1, 1, 1, 0.5 * kd), 3)
        tag_box(ctx, "差 10%", 1000, (y1 + y2) / 2 - 40, kd, size=30)
    tag_box(ctx, "よく通う人ほど、年額を選んでいた", 960, 820, kin(t, L(1, "b") + 0.6), size=30)
    statement(ctx, "定額は「通った記録がある人」のもの", kin(t, L(3, "a") + 0.3), y=280, size=42)


sfx_at("s1_c09", (1, "a", 0.2, "pop", -10), (1, "a", 0.9, "pop", -10), (1, "b", 0.6, "soft_pop", -10), (3, "a", 0.3, "ding", -10))


@cut("s1_c10")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(miho__tix=3, miho__tix_holes=2, miho__techo=1.0 - 0.0, ryo__meisai=3, takuya__gold=1.0, akira__card=1.0)
    ps = talk_poses(seg, t, expr={c: "calm" for c in ORDER})
    pose_write(ps["miho"], t, 0.5, stop=True)
    cam = cam_path(t, [(L(1, "a") - 0.2, L(1, "a") + 1.6, desk_cam("takuya", z=3.0, dx=96))])
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    if t > L(1, "a") + 1.4:
        k = kin(t, L(1, "a") + 1.4, d=0.6)
        ctx.save(); ctx.push_group(); insert_bg(ctx)
        gold_card(ctx, 960, 540, 3.2, -0.06, shine=lin(t, L(1, "a") + 2.0, L(1, "a") + 3.2))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


sfx_at("s1_c10", (0, "a", 0.5, "book_close", -10), (1, "a", 2.0, "sparkle", -11))


# ----------------------------------------------------------------------------- 第2章 タクヤ
@cut("s2_c01")
def _(E, ctx, seg, t):
    L = seg.L
    t_pull = 1.6
    if t < t_pull:
        insert_bg(ctx)
        gold_card(ctx, 960, 540, 3.2 - 1.2 * ease(lin(t, 0.6, t_pull)), -0.06)
        dim(ctx, 0.5 * lin(t, 1.0, t_pull))
        return
    pt = pose1(seg, t, "takuya", "happy"); pr = pose1(seg, t, "ryo", "calm")
    a4_ = L(3, "a")
    holding(pt, "r", (60, -150) if t < a4_ else (90, -330))
    sig1(pt, "takuya", t, a4_ - 0.3)
    sig1(pr, "ryo", t, L(1, "a") - 0.2)
    gym_counter_bg(ctx, t, poster_k=1.0, poster_hi=pulse(t, L(0, "a"), L(0, "b")))
    recep(E, ctx, seg, t, x=300, s=1.15)
    counter_front(ctx, 700, t, x0=-20, x1=520)
    p, y = stand(E, ctx, seg, t, "ryo", 760, 1.2, pose=pr)
    p, y = stand(E, ctx, seg, t, "takuya", 1380, 1.4, pose=pt)
    hx, hy = hand_at(1380, y, 1.4, pt)
    gold_card(ctx, hx, hy - 40, 0.75, 0.12, shine=lin(t, a4_ + 0.3, a4_ + 1.4))
    if t > a4_:
        radial_glow(ctx, hx, hy - 40, 260, hexc("#ffe7a0"), 0.35 * kin(t, a4_ + 0.2))
    dim(ctx, 0.5 * (1 - lin(t, t_pull, t_pull + 0.5)))


sfx_at("s2_c01", (None, 0.6, 0, "whoosh_low", -11), (3, "a", 0.4, "sparkle", -10))


def floor_two(E, ctx, seg, t, a, b, ea="happy", eb="happy", run=1.0):
    gym_floor_bg(ctx, t)
    for cid, x, e in ((a, 620, ea), (b, 1300, eb)):
        p = pose1(seg, t, cid, e); p["bob"] = 4 * math.sin(t * 9 + x) * run; p["sweat"] = 1.0 if cid == "akira" else 0.0
        stand(E, ctx, seg, t, cid, x, 1.25, y=720, pose=p)
        treadmill_front(ctx, x, 720, 1.25, t, run)


@cut("s2_c02")
def _(E, ctx, seg, t):
    L = seg.L
    floor_two(E, ctx, seg, t, "akira", "takuya")
    k = kin(t, L(1, "b") - 0.2)
    app_phone(ctx, 1640, 560, 260, "ジムアプリ", [("4月の来場", "10回")], alpha=k, size=26)


sfx_at("s2_c02", (1, "b", -0.2, "vibe", -12))


@cut("s2_c03")
def _(E, ctx, seg, t):
    L = seg.L
    room_desk(ctx, t, "takuya", lamp=0.6)
    ctx.rectangle(1380, 120, 380, 300); ctx.set_source_rgba(0.2, 0.25, 0.35, 0.5); ctx.fill()
    ctx.save(); ctx.rectangle(1380, 120, 380, 300); ctx.clip(); rain(ctx, t, 1.0, 40); ctx.restore()
    p = pose1(seg, t, "takuya", "tired"); pose_hold(p, -150)
    bust(E, ctx, "takuya", 640, 760 + 66 * 1.45, 1.45, t, pose=p)
    table_top(ctx, 760)
    k = kin(t, 0.3)
    ctx.save(); ctx.translate(0, 60 * (1 - ease(k)))
    ctx.push_group()
    sx, sy, sw, sh = phone_frame(ctx, 1330, 560, 440)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    for i, (txt, ta) in enumerate((("イベント最終日！", 0.4), ("明日 シフトあり", L(0, "a") + 1.6), ("雨　降水確率 90%", L(0, "a") + 2.8))):
        banner(ctx, 1330, sy + 90 + i * 140, sw - 24, txt, kin(t, ta) * k, title=("ゲーム", "バイト", "天気")[i])
    ctx.restore()


sfx_at("s2_c03", (None, 0.4, 0, "vibe", -12), (0, "a", 1.6, "vibe", -12), (0, "a", 2.8, "vibe", -12))


@cut("s2_c04")
def _(E, ctx, seg, t):
    L = seg.L
    u = lin(t, 0.3, seg.dur - 0.3)
    tint = season_tint("summer" if u < 0.5 else "autumn")
    insert_bg(ctx, tint)
    season_strip(ctx, t, ("leaf", "umbrella") if u < 0.5 else ("maple",), y=100)
    wallet(ctx, 960, 560, 1.9, depth=ease(u), receipts=int(1 + u * 6))


sfx_at("s2_c04", (None, 0.4, 0, "paper", -12), (None, 2.5, 0, "paper", -12), (None, 4.5, 0, "paper", -12), (None, 6.5, 0, "paper", -12))


@cut("s2_c05")
def _(E, ctx, seg, t):
    gym_entrance_bg(ctx, t)
    gym_gate(ctx, 1500, 960, 1.4, 0, 0.0)
    p = pose1(seg, t, "takuya", "happy")
    holding(p, "r", (80, -150 - 60 * ease(lin(t, 0.6, 1.8))))
    p_, y = stand(E, ctx, seg, t, "takuya", 860, 1.4, pose=p)
    hx, hy = hand_at(860, y, 1.4, p)
    gold_card(ctx, hx, hy - 40, 0.65, 0.2, kin(t, 0.6), worn=0.2)
    season_strip(ctx, t, ("sakura",), y=120, alpha=0.6)


sfx_at("s2_c05", (None, 0.6, 0, "card", -10))


@cut("s2_c06")
def _(E, ctx, seg, t):
    L = seg.L
    gym_entrance_bg(ctx, t)
    beep = L(0, "a") - 0.5
    red = -1 if t > beep else 0
    gym_gate(ctx, 1180, 960, 1.4, red, 0.0)
    rk = kin(t, L(1, "a") - 0.4)
    recep(E, ctx, seg, t, x=1640, s=1.1, k=rk, y=520 + 66 * 1.1)
    counter_front(ctx, 560, t, x0=1300, x1=W + 20)
    line(ctx, [(1300, 560), (1300, 740)], INK, 5)
    p = pose1(seg, t, "takuya", "surprise" if t > beep else "happy")
    holding(p, "r", (110, -200))
    if t > L(3, "a"):
        sig1(p, "takuya", t, L(3, "a") - 0.2)
        p["expr"] = "worried"
    p_, y = stand(E, ctx, seg, t, "takuya", 640, 1.4, pose=p)
    hx, hy = hand_at(640, y, 1.4, p)
    gold_card(ctx, hx, hy - 40, 0.65, 0.2, worn=0.2)
    pk = kin(t, L(1, "b") + 0.3)
    if pk > 0:
        ctx.save(); ctx.translate(1180, 640 + (1 - pk) * 30)
        ctx.rotate(-0.04); paper(ctx, 360, 180); ctx.restore()
        hw(ctx, "利用明細", 1180, 590 + (1 - pk) * 30, 26, NAVY_TXT, alpha=pk, weight="B", rot=-0.04)
        hw(ctx, "年額会員　ご来場 22回", 1180, 650 + (1 - pk) * 30, 30, PENCIL, alpha=pk, rot=-0.04)
        if t > L(3, "a"):
            ring(ctx, 1260, 652, 60, 28, lin(t, L(3, "a") + 0.4, L(3, "a") + 1.2), REDPEN, 4)


sfx_at("s2_c06", (0, "a", -0.5, "buzz", -8), (1, "b", 0.3, "paper", -10))


@cut("s2_c07")
def _(E, ctx, seg, t):
    L = seg.L
    street_bg(ctx, t, "day")
    p = pose1(seg, t, "takuya", "happy")
    holding(p, "r", (80, -250)); holding(p, "l", (-90, -60))
    p_, y = stand(E, ctx, seg, t, "takuya", 820, 1.45, pose=p)
    hx, hy = hand_at(820, y, 1.45, p)
    ice_cream(ctx, hx, hy - 60, 0.9, bite=lin(t, 1.6, 2.0))
    lx, ly = hand_at(820, y, 1.45, p, "l")
    conbini_bag(ctx, lx, ly + 90, 0.9)


sfx_at("s2_c07", (None, 1.6, 0, "squeeze", -12))


@cut("s2_c08")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "年額会員の1年目", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    tag_box(ctx, "補助なしの年額会員 145人（1年目）", 960, 262, kin(t, L(1, "b") - 0.2), size=30)
    base, hm = 640, 300
    kb = kin(t, L(2, "a"))
    two_bars(ctx, t, (700, 1220), (15.22 / 16, 10 / 16), (BAR_B, BAR_A), (kin(t, L(2, "a") + 1.6, d=0.7), kin(t, L(2, "a") + 3.6, d=0.7)),
             ("平均15.22ドル", "10ドル"), ("年額会員の1年目　1回あたり", "10回券　1回"), base=base, hm=hm, sk=kb)
    kc = kin(t, L(3, "a"))
    band(ctx, 260, 740, 1400, 64, kc, hexc("#4a5a76"))
    if kc > 0:
        w = 1400 * 0.24 * ease_out(lin(t, L(3, "a") + 0.5, L(3, "a") + 1.4))
        rrect(ctx, 260, 740, max(1, w), 64, 14); ctx.set_source_rgba(*ACCENT[:3], 0.95); ctx.fill()
        label(ctx, "10回券より安く通えた　24%", 270 + max(w, 340), 772, 28, TEXT, kin(t, L(3, "a") + 1.2), anchor="l")
        label(ctx, "145人", 1640, 772, 26, MUTED, kc, anchor="r")


sfx_at("s2_c08", (1, "b", -0.2, "pop", -10), (2, "a", 1.6, "pop", -10), (2, "a", 3.6, "pop", -10), (3, "a", 0.5, "grid", -11))


@cut("s2_c09")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "年額は、12か月で止まる", "研究")
    tag_box(ctx, "年額会員の1年目（145人）と、その後も続けた人", 960, 200, kin(t, L(1, "a")), size=28)
    bx1, bx2, by, bw, bh = 220, 1160, 300, 560, 380
    slot(ctx, bx1, by, bw, bh, kin(t, 0.3)); slot(ctx, bx2, by, bw, bh, kin(t, 0.6))
    label(ctx, "1年目", bx1 + bw / 2, by + 40, 32, TEXT, kin(t, 0.4))
    label(ctx, "2年目", bx2 + bw / 2, by + 40, 32, TEXT, kin(t, 0.7))
    kx = kin(t, L(0, "a") + 1.2)
    if kx > 0:
        line(ctx, [(960, by - 20), (960, by + bh + 20)], (*ACCENT[:3], kx), 5)
        label(ctx, "12か月で満了", 960, by + bh + 50, 26, ACCENT, kx)
    m = ease(lin(t, L(1, "a") + 0.3, L(2, "b")))
    rnd = random.Random(5)
    for i in range(24):
        r, c = divmod(i, 6)
        x0 = bx1 + 70 + c * 84; y0 = by + 120 + r * 56
        stays = i % 3 == 0
        if stays:
            x = lerp(x0, bx2 + 140 + (i // 3 % 4) * 90, m); y = lerp(y0, by + 160 + (i // 12) * 110, m)
            col = ACCENT
        else:
            x = x0 + 120 * m * rnd.uniform(0.6, 1.2); y = y0 + 260 * m
            col = hexc("#7d8798")
        a = 1.0 if stays else 1 - lin(m, 0.4, 1.0)
        if a > 0:
            person_icon(ctx, x, y, 54, col, a)
    label(ctx, "月平均4.36回", bx1 + bw / 2, by + bh - 34, 32, TEXT, kin(t, L(1, "a") + 0.4))
    label(ctx, "2年目も続けた人　月平均5.98回", bx2 + bw / 2, by + bh - 34, 30, GOLD, kin(t, L(1, "b")))
    label(ctx, "（1年目は2年目より27%低い）", 960, 270, 24, MUTED, kin(t, L(1, "b") + 0.3))
    tag_box(ctx, "通わない人は、1年の満了で自然に抜けていた", 960, 790, kin(t, L(2, "a") + 0.2), size=30)
    statement(ctx, "止めたのは意志じゃない。契約の終わり方", kin(t, L(4, "a") + 0.2), y=560, size=44)


sfx_at("s2_c09", (0, "a", 1.2, "whoosh", -11), (1, "b", 0.0, "pop", -10), (2, "a", 0.2, "soft_pop", -10), (4, "a", 0.2, "ding", -10))


def takuya_night(E, ctx, seg, t, gold_k=1.0, chat_k=1.0, x_off=0):
    room_desk(ctx, t, "takuya", lamp=0.8)
    p = pose1(seg, t, "takuya", "happy")
    p["hr"] = (90, -96); p["hl"] = (-80, -90)
    bust(E, ctx, "takuya", 640 + x_off, 640 + 66 * 1.3, 1.3, t, pose=p)
    table_top(ctx, 640)
    game_cards(ctx, 1000 + x_off, 820, 1.1, gold_k, rot=0.15)


@cut("s2_c10")
def _(E, ctx, seg, t):
    L = seg.L
    split = ease(lin(t, L(1, "a") - 0.3, L(1, "a") + 0.6))
    ctx.save(); ctx.rectangle(0, 0, W - W / 2 * split, H); ctx.clip()
    ctx.translate(-260 * split, 0)
    takuya_night(E, ctx, seg, t, gold_k=ease(lin(t, 1.0, 2.6)))
    ctx.restore()
    chat_phone(ctx, 1640 - 960 * split, 470, 300, [("r", "ジム、勝手に\n終わってたｗ", kin(t, 2.8))], alpha=kin(t, 2.4) * (1 - ease(lin(t, L(1, "a") - 0.9, L(1, "a") - 0.3))), title="グループ")
    if split > 0:
        ctx.save(); ctx.rectangle(W - W / 2 * split, 0, W / 2 * split, H); ctx.clip()
        ctx.translate(W / 2 * (1 - split), 0)
        room_desk(ctx, t, "ryo", lamp=0.8)
        pr = pose1(seg, t, "ryo", "calm"); sig1(pr, "ryo", t, L(2, "a") + 0.4)
        bust(E, ctx, "ryo", 1380, 700 + 66 * 1.2, 1.2, t, pose=pr)
        table_top(ctx, 700)
        n = 12 + (1 if t > L(2, "a") + 2.0 else 0)
        meisai_stack(ctx, 1640, 880, 0.9, n, top_k=lin(t, L(2, "a") + 2.0, L(2, "a") + 2.6) if n == 13 else 1.0)
        ctx.restore()
        line(ctx, [(W - W / 2 * split, 0), (W - W / 2 * split, H)], INK, 8)
        banner(ctx, 1440, 170, 640, "4月分 会費のお知らせ　8,000円", kin(t, L(1, "a") + 0.8, L(2, "a") + 1.6), title="駅前のジム")


sfx_at("s2_c10", (None, 1.2, 0, "card", -10), (None, 2.8, 0, "send", -11), (1, "a", 0.8, "vibe", -11), (2, "a", 2.0, "paper", -10))


# ----------------------------------------------------------------------------- 第3章 リョウ
RYO_ROWS = [("4月", "8回"), ("5月", "7回"), ("6月", "6回"), ("7月", "5回"), ("8月", "4回"), ("9月", "3回"), ("10月", "2回"),
            ("11月", "1回"), ("12月", "1回"), ("1月", "0回"), ("2月", "0回"), ("3月", "0回")]
TOP_ROWS = ("月額 8,000円／回数券 1回1,000円", "分岐点　月8回")


def ryo_laptop(ctx, t, rows_k, zoom=1.0, top_k=1.0, hi=None, scroll=0.0, extra=None, y=900, desk=True, stack=13, lamp=0.9):
    """Ryo's desk, laptop in front; rows_k: list of k per RYO_ROWS row."""
    ctx.save(); ctx.translate(960, 540); ctx.scale(zoom, zoom); ctx.translate(-960, -540)
    if desk:
        room_desk(ctx, t, "ryo", lamp=lamp)
        table_top(ctx, 760)
        if stack:
            meisai_stack(ctx, 1600, 900, 1.0, stack)

    def content(cx, sx, sy, sw, sh):
        spreadsheet(cx, sx, sy, sw, sh, RYO_ROWS, k_rows=rows_k, top=TOP_ROWS, top_k=top_k, hi=hi, size=26, scroll=scroll)
        if extra:
            extra(cx, sx, sy, sw, sh)
    laptop(ctx, 900, y, 900, content)
    ctx.restore()


@cut("s3_c01")
def _(E, ctx, seg, t):
    L = seg.L
    t_in = 1.8
    if t < t_in + 0.6:
        z = 1.0 + 1.6 * ease_in(lin(t, t_in - 1.2, t_in + 0.6))
        ryo_laptop(ctx, t, [1] * 12, zoom=z, top_k=1.0, stack=13)
        pr = default_pose(); pr["expr"] = "calm"; pr["bob"] = idle(t, "ryo")
        streaks(ctx, t, math.sin(math.pi * lin(t, t_in - 0.4, t_in + 0.6)))
        return
    ctx.set_source_rgba(*hexc("#2a2f3a")); ctx.paint()

    def extra(cx, sx, sy, sw, sh):
        if t > L(4, "a") + 0.4:
            k = kin(t, L(4, "a") + 0.6)
            yy = sy + sh - 90
            rrect(cx, sx + 20, yy, sw - 40, 60, 6); cx.set_source_rgba(*ORANGE[:3], 0.9 * k); cx.set_dash([10, 8]); cx.set_line_width(4)
            cx.stroke(); cx.set_dash([])
            draw_text(cx, "やめる日　？", sx + 40, yy + 30, 28, ORANGE, "B", anchor="l", alpha=k)
    laptop(ctx, 960, 1040, 1500, lambda cx, sx, sy, sw, sh: (
        spreadsheet(cx, sx, sy, sw, sh, [("年額", "12か月 縛り"), ("月額", "いつでも解約"), ("解約", "受付で書類1枚・10分")],
                    k_rows=(lin(t, L(1, "a"), L(1, "a") + 0.8), lin(t, L(2, "a"), L(2, "a") + 0.8), lin(t, L(2, "a") + 2.0, L(2, "a") + 2.8)),
                    head=("", "メモ"), top=TOP_ROWS, top_k=kin(t, L(0, "a") + 0.6), size=34), extra(cx, sx, sy, sw, sh)))
    pr = pose1(seg, t, "ryo", "calm"); sig1(pr, "ryo", t, L(3, "a") - 0.3)
    bust(E, ctx, "ryo", 200, 1080 + 10, 0.9, t, pose=pr, k=kin(t, L(1, "a") - 0.5, L(4, "a")))
    if t < t_in + 1.2:
        streaks(ctx, t, 1 - lin(t, t_in + 0.6, t_in + 1.2))


sfx_at("s3_c01", (0, "a", -0.8, "rewind", -8), (1, "a", 0.2, "switch", -12), (2, "a", 0.2, "switch", -12), (4, "a", 0.6, "question", -11))


@cut("s3_c02")
def _(E, ctx, seg, t):
    L = seg.L
    ks = [lin(t, 0.2 + 1.5 * i, 0.8 + 1.5 * i) if i < 3 else 0 for i in range(12)]
    ctx.set_source_rgba(*hexc("#2a2f3a")); ctx.paint()
    laptop(ctx, 960, 1040, 1500, lambda cx, sx, sy, sw, sh: spreadsheet(cx, sx, sy, sw, sh, RYO_ROWS, k_rows=ks, top=TOP_ROWS, size=34))


sfx_at("s3_c02", (None, 0.2, 0, "switch", -12), (None, 1.7, 0, "switch", -12), (None, 3.2, 0, "switch", -12))


@cut("s3_c03")
def _(E, ctx, seg, t):
    L = seg.L
    ks = [1.0] * 3 + [lin(t, 0.3 + 0.9 * i, 0.7 + 0.9 * i) for i in range(5)] + [0] * 4
    n_vis = 3 + sum(1 for k in ks[3:8] if k > 0)
    room_desk(ctx, t, "ryo", lamp=0.7)
    pr = pose1(seg, t, "ryo", "worried"); pr["look"] = (4, 8)
    bust(E, ctx, "ryo", 1580, 640 + 66 * 1.2, 1.2, t, pose=pr)
    table_top(ctx, 640)
    meisai_stack(ctx, 1500, 860, 1.0, 4)
    laptop(ctx, 680, 980, 900, lambda cx, sx, sy, sw, sh: spreadsheet(cx, sx, sy, sw, sh, RYO_ROWS, k_rows=ks, top=TOP_ROWS, size=24,
                                                                         hi=3 if t > 0.7 else None, scroll=max(0, n_vis - 7)))
    k = kin(t, L(1, "a"))
    if k > 0:
        i = int(clamp((t - L(1, "a")) / max(0.1, L(1, "b") - L(1, "a"))) * 4)
        yellow_sticky(ctx, 1260, 200, ["来月行けば"], 1.0, k, rot=-0.06 + 0.04 * i)
        label(ctx, "→ " + ("8月", "9月", "10月", "11月", "12月")[min(4, i)], 1260, 290, 34, GOLD, k)


sfx_at("s3_c03", (None, 0.3, 0, "switch", -12), (None, 1.2, 0, "switch", -12), (None, 2.1, 0, "switch", -12), (None, 3.0, 0, "switch", -12),
       (None, 3.9, 0, "switch", -12), (1, "a", 0.1, "flutter", -11))


@cut("s3_c04")
def _(E, ctx, seg, t):
    gym_locker_bg(ctx, t, mirror=False)
    gym_gate(ctx, 1640, 980, 1.0, 1 if 0.4 < t < 1.6 else 0, 0.0)
    p = pose1(seg, t, "ryo", "calm")
    x = 820 + 260 * ease_in(lin(t, 1.8, seg.dur))
    stand(E, ctx, seg, t, "ryo", x, 1.3, pose=p)
    ctx.save(); ctx.translate(x, H - 26 * 1.3 + 8 - 180 * 1.3); ctx.scale(1.3, 1.3)
    rrect(ctx, -80, -24, 160, 40, 18); fill_stroke(ctx, hexc("#7a3a42"), INK, 4)      # scarf
    rrect(ctx, 30, -10, 40, 90, 10); fill_stroke(ctx, hexc("#7a3a42"), INK, 4)
    ctx.restore()
    season_strip(ctx, t, ("snow",), y=130, alpha=0.8)
    ctx.save(); ctx.translate(380, 330)
    rrect(ctx, -190, -70, 380, 140, 12); fill_stroke(ctx, hexc("#f4f6fa"), INK, 4)
    ctx.rectangle(-190, -70, 380, 36); ctx.set_source_rgba(*hexc("#2f7a4a")); ctx.fill()
    draw_text(ctx, "ジム_損益.xlsx", -170, -52, 18, TEXT, "B", anchor="l")
    draw_text(ctx, "12月", -150, 20, 34, NAVY_TXT, "M", anchor="l"); draw_text(ctx, "1回", 60, 20, 36, NAVY_TXT, "B", anchor="l")
    ctx.restore()


sfx_at("s3_c04", (None, 0.4, 0, "ding", -14))


@cut("s3_c05")
def _(E, ctx, seg, t):
    L = seg.L
    ks = [1.0] * 9 + [lin(t, 0.8 + 3.0 * i, 1.3 + 3.0 * i) for i in range(3)]
    n_st = 9 + sum(1 for k in ks[9:] if k > 0)
    room_desk(ctx, t, "ryo", lamp=0.6)
    table_top(ctx, 640)
    meisai_stack(ctx, 1520, 880, 1.1, n_st, top_k=clamp(max([k for k in ks[9:] if k > 0] or [1.0]) * 1.5))
    laptop(ctx, 760, 1000, 1000, lambda cx, sx, sy, sw, sh: spreadsheet(cx, sx, sy, sw, sh, RYO_ROWS, k_rows=ks, top=TOP_ROWS, size=24,
                                                                           scroll=5, hi=9 if t > 1.3 else None))
    tint = season_tint("winter")
    ctx.set_source_rgba(*tint); ctx.paint()
    season_strip(ctx, t, ("snow",), y=90, alpha=0.7)


sfx_at("s3_c05", (None, 0.8, 0, "switch", -12), (None, 3.8, 0, "switch", -12), (None, 6.8, 0, "switch", -12), (None, 1.0, 0, "paper", -12),
       (None, 4.0, 0, "paper", -12), (None, 7.0, 0, "paper", -12))


@cut("s3_c06")
def _(E, ctx, seg, t):
    room_desk(ctx, t, "ryo", lamp=0.8)
    pr = pose1(seg, t, "ryo", "calm")
    bust(E, ctx, "ryo", 640, 640 + 66 * 1.25, 1.25, t, pose=pr)
    table_top(ctx, 640)
    n = 12 + (1 if t > 1.4 else 0)
    meisai_stack(ctx, 1000, 840, 1.1, n, top_k=lin(t, 1.4, 2.0) if n == 13 else 1.0)
    banner(ctx, 1400, 200, 640, "タクヤ：ジム、勝手に終わってたｗ", kin(t, 0.0, 1.2), title="グループ")


sfx_at("s3_c06", (None, 1.4, 0, "paper", -10))


@cut("s3_c07")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(ryo__meisai=14, miho__techo=1.0, takuya__cards=1.0, takuya__gold_in=1.0, akira__card=1.0)
    ps = talk_poses(seg, t, expr={"ryo": "calm", "miho": "calm"})
    t_app = L(2, "a") - 0.2
    if t > L(1, "a"):
        pose_hold(ps["ryo"], -120)
    if t > L(3, "a"):
        sig(ps, "ryo", t, L(3, "a") - 0.3, 3.0)
        ps["ryo"]["expr"] = "worried"
    cam = cam_path(t, [(0.0, 1.0, two_cam("ryo", "miho", z=1.25))], start=CAM_FULL)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    k = kin(t, L(1, "a") + 0.4)
    rows = ["来場履歴", ("12月第1週", "最終来場")] + [("11月", "1回")] + [("10月", "2回")] + [("9月", "3回")]
    sc = 2.6 * (1 - ease(lin(t, L(1, "a") + 0.8, t_app + 1.4)))
    app_phone(ctx, 1600, 540, 320, "会員アプリ", rows, alpha=k, scroll=sc, hi=1, hi_k=lin(t, t_app + 1.2, t_app + 1.8), size=22)


sfx_at("s3_c07", (1, "a", 0.4, "vibe", -12), (2, "a", 1.2, "soft_pop", -11))


@cut("s3_c08")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "最後の来場から、解約まで", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    tag_box(ctx, "入会金ゼロ・補助なしの月額会員", 960, 262, kin(t, L(1, "b") - 0.2), size=30)
    x0, y0 = 240, 520
    ka = kin(t, 0.6)
    if ka > 0:
        line(ctx, [(x0 - 40, y0), (x0 - 40 + 1500 * ka, y0)], (1, 1, 1, 0.6), 4)
    kp = pop(t, L(2, "a"))
    if kp > 0:
        circle(ctx, x0, y0, 16 * kp); ctx.set_source_rgba(*TEXT); ctx.fill()
        label(ctx, "最後の来場", x0, y0 + 50, 28, TEXT, kp)
    w1 = 560 * ease_out(lin(t, L(2, "a") + 0.4, L(2, "a") + 2.0))
    if w1 > 1:
        band(ctx, x0 + 20, y0 - 80, w1, 56, 1.0, hexc("#e9eef5"), edge=TEXT)
        label(ctx, "契約終了まで　平均2.31か月（約70日）", x0 + 60 + w1, y0 - 52, 32, TEXT, kin(t, L(2, "a") + 1.6), anchor="l")
        circle(ctx, x0 + 20 + w1, y0, 12); ctx.set_source_rgba(*TEXT[:3], kin(t, L(2, "a") + 1.6)); ctx.fill()
    tag_box(ctx, "その間の支払い　平均187ドル", x0 + 300, y0 + 130, kin(t, L(3, "a") + 0.3), size=32)
    w2 = 1240 * ease_out(lin(t, L(4, "a") + 0.2, L(4, "a") + 2.2))
    if w2 > 1:
        band(ctx, x0 + 20, y0 + 220, w2, 56, 1.0, ORANGE, edge=TEXT)
        label(ctx, "このうち20%は、4か月以上（120日超）解約しなかった", x0 + 30, y0 + 320, 32, ORANGE, kin(t, L(4, "a") + 1.0), anchor="l")
    statement(ctx, "行かなくなってすぐやめる人は、少ない", kin(t, L(5, "a") + 0.2, L(6, "a") - 0.1), y=360, size=40)
    statement(ctx, "リョウの空白は、この20%の側", kin(t, L(6, "a") + 0.2), y=360, size=40, col=ORANGE)


sfx_at("s3_c08", (1, "b", -0.2, "pop", -10), (2, "a", 0.0, "soft_pop", -10), (2, "a", 0.4, "whoosh_low", -11), (3, "a", 0.3, "pop", -10),
       (4, "a", 0.2, "whoosh", -10), (6, "a", 0.2, "ding", -10))


@cut("s3_c09")
def _(E, ctx, seg, t):
    insert_bg(ctx)
    line(ctx, [(960, 0), (960, H)], WOOD_DARK, 10)
    game_cards(ctx, 520, 560, 1.6, 1.0, rot=0.12)
    gold_card(ctx, 760, 760, 0.9, 0.3, worn=0.8)
    ctx.save(); ctx.translate(-60 * lin(t, 0, seg.dur), 0)
    meisai_stack(ctx, 1440, 580, 1.6, 14)
    ctx.restore()
    label(ctx, "何もしないで、止まった", 520, 160, 40, TEXT, kin(t, 0.3), weight="K")
    label(ctx, "何もしないで、続いた", 1440, 160, 40, TEXT, kin(t, 1.4), weight="K")


sfx_at("s3_c09", (None, 0.3, 0, "soft_pop", -11), (None, 1.4, 0, "soft_pop", -11))


@cut("s3_c10")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "契約を続けている確率", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    x0, x1, yt, yb = 260, 1520, 300, 700
    line(ctx, [(x0, yb), (x1 + 120, yb)], (1, 1, 1, 0.6 * kin(t, 0.2)), 3)
    label(ctx, "入会", x0, yb + 36, 28, TEXT, kin(t, 0.3))
    xm = x0 + (x1 - x0) * 14 / 15
    kv = kin(t, L(1, "a"))
    if kv > 0:
        line(ctx, [(xm, yt - 40), (xm, yb)], (*ACCENT[:3], kv), 4)
        label(ctx, "15か月目", xm, yb + 36, 28, ACCENT, kv)
    u = ease(lin(t, 0.6, L(2, "a") + 0.4))

    def curve(f, col, name, k_lab):
        pts = []
        n = int(60 * u) + 1
        for i in range(n + 1):
            m = 15 * i / 60
            pts.append((x0 + (x1 - x0) * m / 15, yb - (yb - yt) * f(m)))
        if len(pts) > 1:
            line(ctx, pts, col, 7)
            label(ctx, name, pts[-1][0] + 20, pts[-1][1], 30, col, k_lab, anchor="l")
    curve(lambda m: 1 - 0.035 * m, BAR_A, "月額", kin(t, 1.0))
    curve(lambda m: 1 - 0.012 * m if m < 12 else (1 - 0.012 * 12) * (1 - 0.6 * min(1, (m - 12) / 0.6)), BAR_B, "年額", kin(t, 1.0))
    tag_box(ctx, "15か月目（入会から14か月経過後）、続けている確率", 960, 790, kin(t, L(2, "a") + 0.2), size=28)
    q_chip(ctx, "月額会員のほうが 17%高い", xm - 200, 250, kin(t, L(2, "b") - 0.4), col=shade(ACCENT, 0.6), size=34)
    statement(ctx, "「いつでもやめられる」は「いつまでもやめない」に", kin(t, L(3, "a") + 0.2), y=420, size=40)


sfx_at("s3_c10", (1, "a", 0.0, "pop", -10), (2, "b", -0.4, "ding", -10), (3, "a", 0.2, "soft_pop", -10))


@cut("s3_c11")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "知っていても、守れない", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    pr = pose1(seg, t, "ryo", "calm")
    bust(E, ctx, "ryo", 260, 1090, 0.85, t, pose=pr, k=kin(t, 0.0, L(1, "a")))
    label(ctx, "医療保険の案内で、2つの値段を知らされていた会員", 960, 262, 30, TEXT, kin(t, L(2, "a") + 0.3))
    slot(ctx, 300, 320, 1320, 140, kin(t, L(2, "a") + 0.6))
    tag_box(ctx, "定額なら 20%割引", 640, 390, kin(t, L(3, "a") + 0.3), col=hexc("#8fb8e6"), size=36)
    tag_box(ctx, "都度払いなら 1回6ドル", 1280, 390, kin(t, L(3, "a") + 2.2), col=ACCENT, size=36)
    kb = kin(t, L(4, "a"))
    label(ctx, "両方の値段を知らされていた1,566人", 960, 510, 30, TEXT, kb)
    base, hm = 790, 220
    vbar(ctx, 760, base, 200, hm, 10.31 / 11, BAR_A, kin(t, L(4, "a") + 0.4, d=0.7), "平均10.31ドル")
    label(ctx, "1回あたり（実際）", 760, base + 34, 26, MUTED, kb)
    vbar(ctx, 1160, base, 200, hm, 6 / 11, ACCENT, kin(t, L(4, "a") + 1.0, d=0.7), "6ドル")
    label(ctx, "都度払いなら", 1160, base + 34, 26, MUTED, kb)
    tag_box(ctx, "店の勧め方の影響も、ないとは言い切れない", 1580, 680, kin(t, L(5, "a") + 0.2, L(6, "a") + 0.2), col=hexc("#7d8798"), size=22)
    tag_box(ctx, "情報不足だけでは、説明できない", 1580, 680, kin(t, L(6, "a") + 0.3), size=26)
    statement(ctx, "知っていることと、手続きをすることは別の力", kin(t, L(7, "a") + 1.6), y=470, size=40)


sfx_at("s3_c11", (3, "a", 0.3, "pop", -10), (3, "a", 2.2, "pop", -10), (4, "a", 0.4, "pop", -10), (4, "a", 1.0, "pop", -10),
       (6, "a", 0.3, "soft_pop", -10), (7, "a", 1.6, "ding", -10))


@cut("s3_c12")
def _(E, ctx, seg, t):
    L = seg.L
    room_desk(ctx, t, "ryo", lamp=0.9)
    pr = pose1(seg, t, "ryo", "calm"); pr["look"] = (0, 8)
    bust(E, ctx, "ryo", 960, 520 + 66 * 1.0, 1.0, t, pose=pr)
    table_top(ctx, 520)
    meisai_spread(ctx, 960, 640, 1.05, 15, k=lin(t, 0.2, L(0, "b") + 0.6), cols=8, gap=(200, 150), blank_hi=kin(t, L(0, "b") + 0.4))
    chat_phone(ctx, 1640, 470, 300, [("l", "アキラ：今日もジム\n行ってきたっす！\n15か月、一回も\n休会なし！", kin(t, L(1, "a") - 0.2))],
               alpha=kin(t, L(1, "a") - 0.6), title="グループ")


sfx_at("s3_c12", (None, 0.3, 0, "paper", -11), (None, 1.2, 0, "paper", -11), (1, "a", -0.6, "vibe", -11))


# ----------------------------------------------------------------------------- 第4章 アキラ
APR_MARKS = "oooooooooooo"
OCT_MARKS = "xxoxxoxxoxxo"


@cut("s4_c01")
def _(E, ctx, seg, t):
    gym_locker_bg(ctx, t)
    p = pose1(seg, t, "akira", "determined"); p["sweat"] = 1.0
    sig1(p, "akira", t, 0.6, 1.6)
    if t > 2.4:
        pose_hold(p, -150)
    stand(E, ctx, seg, t, "akira", 880, 1.4, pose=p)
    chat_phone(ctx, 1600, 520, 290, [("r", "今日もジム\n行ってきたっす！\n15か月、一回も\n休会なし！", kin(t, 3.2))], alpha=kin(t, 2.6), title="グループ",
               typed="" if t > 3.2 else "今日もジム"[:int(clamp((t - 2.6) / 0.6) * 5)])


sfx_at("s4_c01", (None, 0.6, 0, "tighten", -10), (None, 3.2, 0, "send", -11))


@cut("s4_c02")
def _(E, ctx, seg, t):
    insert_bg(ctx)
    u = ease(lin(t, 0.5, 2.2))
    bag(ctx, 960, 980, 3.0, zip_k=0.0, alpha=1 - lin(t, 0.6, 1.4))
    if u > 0:
        ctx.save(); ctx.translate(960, 560); ctx.scale(0.3 + 0.7 * u, 0.15 + 0.85 * u)
        schedule(ctx, 0, 0, 1.5, -0.03 * u)
        ctx.restore()


sfx_at("s4_c02", (None, 0.3, 0, "zipper", -11), (None, 0.9, 0, "paper", -9))


@cut("s4_c03")
def _(E, ctx, seg, t):
    L = seg.L
    insert_bg(ctx, season_tint("spring"))
    season_strip(ctx, t, ("sakura",), y=90)
    ks = [lin(t, 0.4 + 0.3 * i, 0.7 + 0.3 * i) for i in range(12)]
    extra = int(clamp((t - 4.2) / 1.6) * 6) if t > 4.2 else 0
    schedule(ctx, 960, 590, 1.5, -0.03, marks=APR_MARKS, mark_k=ks, extra_o=extra, month="4月")
    ins_title(ctx, "4月：12回", kin(t, L(1, "a") + 0.3), x=1520, y=200)


sfx_at("s4_c03", (None, 0.4, 0, "draw", -12), (None, 1.6, 0, "draw", -12), (None, 2.8, 0, "draw", -12), (None, 4.2, 0, "draw", -12))


@cut("s4_c04")
def _(E, ctx, seg, t):
    insert_bg(ctx, season_tint("summer"))
    season_strip(ctx, t, ("leaf",), y=90)
    marks = "xoxxxoxxxoxx"
    ks = [lin(t, 1.6 + 0.3 * i, 1.9 + 0.3 * i) for i in range(12)]
    schedule(ctx, 960, 590, 1.5, -0.03, marks=marks, mark_k=ks, month="7月", sticker=kin(t, 0.3, d=0.5))


sfx_at("s4_c04", (None, 0.3, 0, "paper", -10), (None, 1.6, 0, "draw", -12), (None, 2.8, 0, "draw", -12))


@cut("s4_c05")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(akira__sched=1.0, akira__marks=OCT_MARKS, takuya__cards=1.0, takuya__gold_in=1.0, ryo__meisai=7, miho__techo=1.0)
    ps = talk_poses(seg, t, expr={"akira": "happy", "takuya": "puzzled"})
    if t < L(1, "b"):
        pose_hold(ps["akira"], -170)
    if t > L(3, "a"):
        ps["akira"]["expr"] = "determined"
    cam = cam_path(t, [(0.0, 1.0, two_cam("akira", "takuya", z=1.2))], start=CAM_FULL)

    def ex(cx):
        if t < L(1, "b"):
            x = SEAT_X["akira"]
            cx.rectangle(x - 120, DESK_Y - 190, 240, 150); fill_stroke(cx, hexc("#c99a62"), INK, 4)
            line(cx, [(x, DESK_Y - 190), (x, DESK_Y - 40)], hexc("#e2c48a"), 8)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, tod="evening", extra=ex, behind_x=lambda cx: boxes(cx))

    def ins(cx):
        insert_bg(cx, season_tint("autumn"))
        schedule(cx, 1680, 720, 0.75, -0.03, marks=OCT_MARKS, month="10月")
        hw(cx, "10月：4回", 1680, 500, 32, PENCIL, weight="B")
    if t > L(3, "a") + 0.4:
        magnifier(ctx, 1680, 680, 210, kin(t, L(3, "a") + 0.4), ins)


sfx_at("s4_c05", (None, 0.4, 0, "thud", -12), (3, "a", 0.4, "soft_pop", -10))


@cut("s4_c06")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "月額会員の来場回数", "研究")
    tag_box(ctx, "月額会員（年額会員の数字とは別のグループ）", 960, 200, kin(t, L(1, "a")), size=28)
    base, hm = 720, 380
    two_bars(ctx, t, (700, 1220), (4.36 / 5, 3.63 / 5), (BAR_A, BAR_A), (kin(t, L(1, "a") + 0.4, d=0.7), kin(t, L(1, "a") + 2.0, d=0.7)),
             ("月平均4.36回", "月平均3.63回"), ("最初の6か月", "次の6か月"), base=base, hm=hm, sk=kin(t, 0.5))
    kd = kin(t, L(2, "a"))
    if kd > 0:
        arrow(ctx, 830, base - hm * 0.872 + 10, 1100, base - hm * 0.726 - 10, ACCENT, kd)
        tag_box(ctx, "20%低下", 960, base - hm * 0.8 - 70, kd, size=32)
    statement(ctx, "通わない人ほど、自動更新で残り続ける", kin(t, L(3, "a") + 0.2, L(5, "a") - 0.1), y=280, size=40)
    statement(ctx, "回数が落ちても、契約だけは落ちない", kin(t, L(5, "a") + 0.2), y=280, size=42)


sfx_at("s4_c06", (1, "a", 0.4, "pop", -10), (1, "a", 2.0, "pop", -10), (2, "a", 0.0, "whoosh_low", -10), (5, "a", 0.2, "ding", -10))


@cut("s4_c07")
def _(E, ctx, seg, t):
    L = seg.L
    t_paper = L(4, "a") - 1.2
    D = desk8(akira__sched=1.0, akira__marks=OCT_MARKS, akira__flyer=1.0, akira__circ=0)
    D["akira"]["spaper"] = kin(t, t_paper)
    ps = talk_poses(seg, t, expr={"akira": "happy"})
    if t > L(4, "a"):
        ps["akira"]["expr"] = "surprise"
        ps["akira"]["hr"] = (80, HEAD_Y - 30); ps["akira"]["hl"] = (-86, HEAD_Y - 24)
    if t > L(6, "a"):
        ps["akira"]["expr"] = "worried"
    cam = cam_path(t, [(0.0, 1.0, focus_cam("akira", z=1.6, sx=760)), (t_paper, t_paper + 0.8, desk_cam("akira", z=2.3, dx=-10)),
                       (L(6, "a") - 0.2, L(6, "a") + 0.6, focus_cam("akira", z=1.6, sx=760))], start=CAM_FULL)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["ryo", "akira", "miho"])
    senpai(ctx, seg, t, x=1720, y=1010, s=0.95, side=1)

    def ins(cx):
        insert_bg(cx)
        senpai_paper(cx, 960, 600, 1.7, -0.02, k_rows=(lin(t, t_paper + 0.6, t_paper + 1.2), lin(t, t_paper + 1.2, t_paper + 1.8),
                                                        lin(t, L(4, "a") - 0.1, L(4, "a") + 0.6), lin(t, L(5, "a"), L(5, "a") + 0.6)))
    if t_paper + 0.5 < t < L(6, "a") + 0.4:
        k = kin(t, t_paper + 0.5, L(6, "a") + 0.4)
        ctx.save(); ctx.push_group(); ins(ctx); ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


sfx_at("s4_c07", (None, 0.2, 0, "whoosh_low", -12), (4, "a", -1.2, "paper", -9), (4, "a", 0.0, "draw", -11), (5, "a", 0.0, "draw", -11))


@cut("s4_c08")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "いちばん普通の月額会員", "研究")
    label(ctx, "3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    X0, BW, Y, BH = 160, 1600, 300, 80
    z1 = ease(lin(t, L(2, "a") + 0.8, L(2, "a") + 2.2))      # 14% piece -> full width
    z2 = ease(lin(t, L(3, "a") - 0.2, L(3, "a") + 1.2))      # 866 piece -> full width
    fin = kin(t, L(8, "a") + 1.2)                              # final statement: bars fade

    def fill(x, w, col, a, h=BH, y=Y):
        if w > 1 and a > 0:
            rrect(ctx, x, y, w, h, 14); ctx.set_source_rgba(*col[:3], 0.92 * a); ctx.fill()
    # stage 0: 7,752 band, monthly 89% portion
    a0 = kin(t, L(0, "a")) * (1 - z1)
    if a0 > 0:
        band(ctx, X0, Y, BW, BH, a0, hexc("#4a5a76"))
        fill(X0, BW * 0.887 * ease_out(lin(t, L(1, "a") + 0.2, L(1, "a") + 1.2)), BAR_A, a0)
        label(ctx, "7,752人（月額 6,875人＝89%／年額 877人）", 960, Y - 40, 32, TEXT, a0 * (1 - min(1, z1 * 2.5)))
    # the 14% piece grows from under the band to full width
    kk = kin(t, L(2, "a") + 0.1)
    if kk > 0 and z2 < 1:
        a1 = kk * (1 - z2)
        w = BW * (0.14 + 0.86 * z1)
        yy = lerp(Y + 120, Y, z1)
        band(ctx, X0, yy, w, BH, a1, shade(ACCENT, 0.55))
        if z1 < 0.05:
            label(ctx, "補助なし 1,070人（全体の14%）", X0 + BW * 0.14 + 20, yy + BH / 2, 30, ACCENT, a1, anchor="l")
        else:
            fill(X0, w * 0.81 * ease_out(lin(t, L(2, "a") + 2.2, L(2, "a") + 3.0)), BAR_A, a1)
            label(ctx, "補助なし 1,070人（うち月額 866人＝81%）", 960, Y - 40, 32, TEXT, a1 * lin(z1, 0.6, 1.0) * (1 - min(1, z2 * 2.5)))
    # 866 monthly, no subsidy
    if z2 > 0:
        band(ctx, X0, Y, BW * (0.81 + 0.19 * z2), BH, z2, BAR_A)
        label(ctx, "補助なしの月額会員 866人", 960, Y - 40, 32, TEXT, lin(z2, 0.6, 1.0) * (1 - kin(t, L(5, "a"))))
        tag_box(ctx, "最初の6か月　平均 月75.26ドル／月4.36回", 960, Y + 190, kin(t, L(3, "b") - 0.6) * (1 - fin), size=32)
        label(ctx, "月額会員の数字（第2章の年額会員とは別のグループ）", 960, Y + 250, 24, MUTED, kin(t, L(3, "b") - 0.4, L(4, "a") + 0.2))
        kb = kin(t, L(4, "a")) * (1 - fin)
        base, hm = 800, 180
        if kb > 0:
            ctx.save(); ctx.push_group()
            slot(ctx, 470, base - hm - 50, 360, hm + 70, 1); slot(ctx, 1090, base - hm - 50, 360, hm + 70, 1)
            vbar(ctx, 650, base, 180, hm, 17.27 / 18, BAR_B, kin(t, L(4, "a") + 0.2, d=0.6), "1回あたり 17.27ドル")
            vbar(ctx, 1270, base, 180, hm, 10 / 18, hexc("#8fb8e6"), kin(t, L(4, "a") + 1.6, d=0.6), "10回券 1回10ドル")
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kb); ctx.restore()
        kt = kin(t, L(5, "a"))
        if kt > 0:
            w = BW * 0.2 * ease_out(lin(t, L(5, "a") + 0.4, L(5, "a") + 1.4))
            rrect(ctx, X0, Y, max(2, w), BH, 14); ctx.set_source_rgba(*TEAL[:3], 0.97 * kt); ctx.fill_preserve()
            ctx.set_source_rgba(*TEXT[:3], 0.9 * kt); ctx.set_line_width(3); ctx.stroke()
            label(ctx, "元が取れていた会員　20%", X0 + 10, Y + 115, 30, TEAL, kin(t, L(5, "a") + 1.0), anchor="l")
            label(ctx, "10回券のほうが安く済んだ会員　80%", X0 + BW - 10, Y + 115, 30, TEXT, kin(t, L(6, "a") + 0.2), anchor="r")
    statement(ctx, "普通に通って、普通に割高", fin, y=620, size=44)


sfx_at("s4_c08", (0, "a", 0.0, "pop", -10), (1, "a", 0.2, "grid", -11), (2, "a", 0.6, "whoosh", -10), (3, "a", -0.2, "whoosh", -10),
       (4, "a", 0.2, "pop", -10), (4, "a", 1.6, "pop", -10), (5, "a", 0.4, "sparkle", -11), (8, "a", 1.4, "ding", -10))


@cut("s4_c09")
def _(E, ctx, seg, t):
    L = seg.L
    t_red = L(4, "a") - 0.3
    D = desk8(akira__sched=1.0, akira__marks=OCT_MARKS, akira__flyer=1.0, akira__circ=0, akira__spaper=1.0)
    D["akira"]["red_k"] = lin(t, t_red + 0.4, t_red + 1.4)
    ps = talk_poses(seg, t, expr={"akira": "worried"})
    ps["akira"]["look"] = (0, 10) if t < L(0, "a") else (0, -4)
    if t > L(0, "a"):
        ps["akira"]["expr"] = "determined"
    sig(ps, "akira", t, L(4, "a") - 1.2, 1.2)
    if t > t_red:
        pose_write(ps["akira"], t, 1.5)
    cam = cam_path(t, [(0.0, 1.0, focus_cam("akira", z=1.7, sx=700))], start=focus_cam("akira", z=1.9, sx=700))
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, seats=["ryo", "akira", "miho"])
    senpai(ctx, seg, t, x=1720, y=1010, s=0.95, side=1)

    def ins(cx):
        insert_bg(cx)
        flyer(cx, 1640, 720, 0.95, -0.05, circ=0, red_k=D["akira"]["red_k"])
    if t > t_red:
        magnifier(ctx, 1640, 680, 230, kin(t, t_red), ins)


sfx_at("s4_c09", (2, "a", 0.0, "question", -12), (4, "a", -0.6, "tighten", -10), (4, "a", 0.1, "draw", -9))


@cut("s4_c10")
def _(E, ctx, seg, t):
    L = seg.L
    D = desk8(akira__sched=1.0, akira__marks=OCT_MARKS, akira__flyer=1.0, akira__circ=0, akira__red_k=1.0, akira__spaper=1.0)
    ta = L(0, "b")
    D["ryo"]["meisai"] = 15 if t > ta + 0.3 else 0
    D["takuya"]["gold"] = kin(t, ta + 0.8); D["takuya"]["worn"] = 0.8
    D["miho"]["techo"] = kin(t, ta + 1.3)
    seats = ["akira"] + [c for c, d in (("ryo", 0.2), ("takuya", 0.7), ("miho", 1.2)) if t > ta + d - 0.2]
    ps = talk_poses(seg, t, expr={c: "calm" for c in ORDER})
    cam = cam_path(t, [(ta, ta + 1.4, CAM_FULL)], start=focus_cam("akira", z=1.5, sx=760))
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, seats=seats)
    senpai(ctx, seg, t, x=1720, y=1010, s=0.95, side=1)


sfx_at("s4_c10", (None, 0.2, 0, "whoosh_low", -12), (0, "b", 0.3, "paper", -11), (0, "b", 0.8, "card", -11), (0, "b", 1.3, "page", -11))


# ----------------------------------------------------------------------------- 終盤
def all_desks(**over):
    base = dict(ryo__meisai=15, akira__sched=1.0, akira__marks=OCT_MARKS, akira__flyer=1.0, akira__circ=0, akira__red_k=1.0,
                takuya__cards=1.0, takuya__gold_in=1.0, miho__techo=1.0, miho__tix=1, miho__tix_holes=2)
    base.update(over)
    return desk8(**base)


@cut("s5_c01")
def _(E, ctx, seg, t):
    L = seg.L
    D = all_desks(ryo__meisai=0)
    ps = talk_poses(seg, t, expr={c: "calm" for c in ORDER})
    cam = cam_path(t, [(L(1, "a"), L(1, "a") + 0.8, desk_cam("ryo", z=2.4, dx=60)), (L(2, "a"), L(2, "a") + 1.6, (1.1, 960, 640, 960, 560))])

    def ex(cx):
        meisai_spread(cx, SEAT_X["ryo"] + 40, DESK_Y + 22, 0.32, 15, k=lin(t, L(1, "a") - 0.2, L(2, "a") + 0.6), cols=5, gap=(196, 120),
                      blank_hi=kin(t, L(2, "a")))
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps, extra=ex)
    senpai(ctx, seg, t, x=1720, y=1010, s=0.92, side=1, always=False)


sfx_at("s5_c01", (1, "a", 0.0, "paper", -11), (1, "a", 0.8, "paper", -11), (1, "a", 1.6, "paper", -11))


@cut("s5_c02")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "在籍中の支払いと、計算上の比較", "研究")
    label(ctx, "25年以上前・アメリカの3つのジムの記録", 960, 196, 28, MUTED, kin(t, 0.3))
    tag_box(ctx, "補助なしの月額会員", 960, 262, kin(t, L(1, "a") + 0.2), size=30)
    x0, w0, h0 = 260, 1400, 90
    kb = kin(t, L(2, "a"))
    wb = w0 * ease_out(lin(t, L(2, "a") + 0.2, L(2, "a") + 1.4))
    if wb > 1:
        rrect(ctx, x0, 360, wb, h0, 14); ctx.set_source_rgba(*BAR_B[:3], 0.95); ctx.fill()
    label(ctx, "在籍中の支払い　平均1,423ドル", x0, 330 - 4, 30, TEXT, kb, anchor="l")
    kc = kin(t, L(3, "a") + 0.3)
    wc = w0 * 0.57 * ease_out(lin(t, L(3, "a") + 0.5, L(3, "a") + 1.6))
    if wc > 1:
        rrect(ctx, x0, 540, wc, h0, 14); ctx.set_source_rgba(*BAR_A[:3], 0.95); ctx.fill()
    label(ctx, "もし同じ回数を10回券で通っていたら", x0, 510 - 4, 30, TEXT, kc, anchor="l")
    kd = kin(t, L(4, "a") + 0.2)
    if kd > 0:
        xa = x0 + w0 * 0.57
        rrect(ctx, xa, 360, w0 * 0.43, h0, 14); ctx.set_source_rgba(*ORANGE[:3], 0.9 * kd); ctx.fill()
        for xx in (xa, x0 + w0):
            line(ctx, [(xx, 360), (xx, 640)], (1, 1, 1, 0.5 * kd), 3)
        label(ctx, "差 平均614ドル（支払いの43%）", xa + w0 * 0.215, 690, 32, ORANGE, kd)
    tag_box(ctx, "計算上の比較（10回券の人の実際の記録ではありません）", 960, 800, kin(t, L(4, "b") - 0.4), col=hexc("#7d8798"), size=26)
    statement(ctx, "4割以上は、10回券なら払わずに済んだ計算", kin(t, L(5, "a") + 0.3), y=150 + 0, size=38)


sfx_at("s5_c02", (2, "a", 0.2, "pop", -10), (3, "a", 0.5, "pop", -10), (4, "a", 0.2, "whoosh", -10), (5, "a", 0.3, "ding", -10))


@cut("s5_c03")
def _(E, ctx, seg, t):
    L = seg.L
    dpanel(ctx, seg.key, "2つの過信", "研究")
    label(ctx, "著者たちの見立て", 960, 196, 28, MUTED, kin(t, 0.3))
    slot(ctx, 200, 280, 700, 260, kin(t, 0.4)); slot(ctx, 1020, 280, 700, 260, kin(t, 0.6))
    label(ctx, "1つ目", 550, 330, 28, MUTED, kin(t, L(1, "a")))
    label(ctx, "2つ目", 1370, 330, 28, MUTED, kin(t, L(2, "a")))
    tag_box(ctx, "「来月の自分は、もっと通う」", 550, 430, kin(t, L(1, "a") + 0.4), size=34)
    tag_box(ctx, "「行かなくなったら、すぐやめる」", 1370, 430, kin(t, L(2, "a") + 0.4), size=34)
    tag_box(ctx, "著者たちの見立て：将来の自分のコントロール力への過信", 960, 620, kin(t, L(3, "a") + 0.3), col=hexc("#8fb8e6"), size=28)
    label(ctx, "店の勧め方の影響も考えられる", 960, 720, 28, MUTED, kin(t, L(4, "a") + 0.2, L(6, "a")))
    label(ctx, "両方の値段を知っていた人でも、都度払いより高く払っていた", 960, 720, 28, TEXT, kin(t, L(5, "a") + 0.6, L(6, "a")))
    statement(ctx, "知っているだけでは、守れない", kin(t, L(6, "a") + 0.1), y=730, size=44)


sfx_at("s5_c03", (1, "a", 0.4, "pop", -10), (2, "a", 0.4, "pop", -10), (3, "a", 0.3, "soft_pop", -10), (6, "a", 0.1, "ding", -10))


def form(ctx, x, y, s, title, name_k=0.0, col=None, rot=0.0):
    with G(ctx, x, y, s, rot) as c:
        paper(c, 260, 340)
        c.rectangle(-130, -170, 260, 50); c.set_source_rgba(*(col or hexc("#3f7fc4"))); c.fill()
        draw_text(c, title, 0, -145, 26, TEXT, "B")
        for i in range(5):
            line(c, [(-100, -80 + i * 46), (100, -80 + i * 46)], hexc("#9aa6b8"), 2)
        draw_text(c, "お名前", -100, 140, 18, NAVY_TXT, "M", anchor="l")
        line(c, [(-30, 150), (110, 150)], PENCIL, 2)
        if name_k > 0:
            scribble(c, 40, 140, 120 * clamp(name_k), seed=2, col=PENCIL, lw=3)


@cut("s5_c04")
def _(E, ctx, seg, t):
    L = seg.L
    pr = pose1(seg, t, "ryo", "calm"); pm = pose1(seg, t, "miho", "calm")
    sig1(pr, "ryo", t, L(2, "a") - 0.4); sig1(pm, "miho", t, L(5, "a") - 0.4)
    if L(2, "a") + 1.4 < t < L(3, "a"):
        pose_write(pr, t, 1.2)
    if L(5, "a") + 1.0 < t < L(6, "a"):
        pose_write(pm, t, 1.2)
    if t > L(3, "a"):
        pr["expr"] = "happy"
    gym_counter_bg(ctx, t, 0.0)
    recep(E, ctx, seg, t, x=960, s=0.95, y=600 + 66 * 0.95)
    counter_front(ctx, 600, t, x0=560, x1=1360)
    p, yr = stand(E, ctx, seg, t, "ryo", 470, 1.45, pose=pr)
    hx, hy = hand_at(470, yr, 1.45, p)
    form(ctx, hx + 40, hy - 20, 0.6, "解約届", name_k=lin(t, L(2, "a") + 1.4, L(2, "b")), col=hexc("#7d8798"), rot=-0.05)
    p, ym = stand(E, ctx, seg, t, "miho", 1450, 1.45, pose=pm)
    hx, hy = hand_at(1450, ym, 1.45, p)
    form(ctx, hx - 40, hy - 20, 0.6, "年額　再契約", name_k=lin(t, L(5, "a") + 1.0, L(5, "b")), col=COL["miho"], rot=0.05)
    k = kin(t, L(4, "a") + 0.2, L(5, "a") - 0.2)
    if k > 0:
        ctx.save(); ctx.push_group(); insert_bg(ctx)
        techo(ctx, 960, 560, 1.5, -0.02, rows=("最後に行ってから", "1か月で、やめる"), k_rows=(lin(t, L(4, "a") + 0.6, L(4, "a") + 1.4),
                                                                              lin(t, L(4, "a") + 1.2, L(4, "a") + 2.0)),
              col=shade(COL["ryo"], 0.8), size=40, title="次からのルール", w=480, h=520)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


sfx_at("s5_c04", (2, "a", 1.4, "draw", -11), (4, "a", 0.6, "draw", -11), (5, "a", 1.0, "draw", -11), (6, "a", 0.0, "soft_pop", -12))


@cut("s5_c05")
def _(E, ctx, seg, t):
    L = seg.L
    t_back = L(2, "a") - 0.4
    if t < t_back:
        dpanel(ctx, seg.key, "年額会員の来場", "研究")
        two_bars(ctx, t, (700, 1220), (4.36 / 6.5, 5.98 / 6.5), (BAR_A, BAR_B), (kin(t, 0.3, d=0.6), kin(t, 0.9, d=0.6)),
                 ("月平均4.36回", "月平均5.98回"), ("1年目", "2年目も続けた人"), base=700, hm=360, sk=kin(t, 0.1))
        tag_box(ctx, "通わない人は、1年の満了で自然に抜けていた", 960, 810, kin(t, 1.4), size=28)
        statement(ctx, "これは「残った人」の数字", kin(t, L(0, "a") + 0.4), y=200, size=42)
        statement(ctx, "年額にすれば通うようになる、ではない", kin(t, L(1, "a") + 0.2), y=200, size=40)
        return
    insert_bg(ctx)
    pm = pose1(seg, t, "miho", "calm")
    techo(ctx, 960, 520, 1.4, -0.02, rows=("4月〜6月　8回ずつ", "更新は、自分の手で"), size=38, title="記録", w=480, h=520,
          foot="次の満了：来年6月末", foot_k=lin(t, t_back + 1.0, t_back + 2.2))
    hand_pen(ctx, 1180 + 90 * lin(t, t_back + 1.0, t_back + 2.2), 820, 1.2, COL["miho"], t, moving=1.0 if t < t_back + 2.2 else 0.0)


sfx_at("s5_c05", (None, 0.3, 0, "pop", -10), (None, 0.9, 0, "pop", -10), (2, "a", 0.6, "draw", -11))


@cut("s5_c06")
def _(E, ctx, seg, t):
    L = seg.L
    t_give = L(1, "a")
    D = all_desks()
    D["miho"]["tix"] = 1 if t < t_give + 0.6 else 0
    D["akira"]["strike"] = lin(t, L(4, "a"), L(4, "a") + 0.8); D["akira"]["snote"] = lin(t, L(4, "a") + 0.8, L(4, "a") + 1.6)
    ps = talk_poses(seg, t, expr={"akira": "happy", "miho": "calm"})
    sig(ps, "akira", t, L(4, "a") - 1.2, 1.2)
    if t > L(4, "a"):
        pose_write(ps["akira"], t, 1.3)
    cam = cam_path(t, [(0.0, 1.0, two_cam("akira", "miho", z=1.45))], start=CAM_FULL)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    if t_give < t < L(4, "a") - 0.3:
        k = kin(t, t_give, L(4, "a") - 0.3)
        u = ease(lin(t, t_give + 0.3, L(2, "b")))
        ctx.save(); ctx.push_group()
        xa_, ya_ = world_to_screen(cam, SEAT_X["miho"] + 60, DESK_Y - 40)
        xb_, yb_ = world_to_screen(cam, SEAT_X["akira"] + 60, DESK_Y - 40)
        ticket_book(ctx, lerp(xa_, xb_, u), lerp(ya_, yb_, u) - 80 * math.sin(math.pi * u), 0.85, -0.05 + 0.1 * u, holes=2)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()

    def ins(cx):
        insert_bg(cx)
        schedule(cx, 1660, 740, 0.85, -0.03, marks=OCT_MARKS, strike=D["akira"]["strike"], note="先月4回", note_k=D["akira"]["snote"])
    if t > L(4, "a") - 0.2:
        magnifier(ctx, 1640, 680, 230, kin(t, L(4, "a") - 0.2), ins)


sfx_at("s5_c06", (1, "a", 0.3, "paper", -10), (4, "a", -1.2, "tighten", -10), (4, "a", 0.0, "draw", -10), (4, "a", 0.8, "draw", -10))


GRUBB_ICONS = (("データ容量プラン", "data"), ("カードの無利息期間のあと", "card"), ("申請が必要なキャッシュバック", "cash"))


def grubb_icon(ctx, kind, x, y, s=1.0, k=1.0):
    if k <= 0:
        return
    with G(ctx, x, y, s * (0.6 + 0.4 * back_out(clamp(k))), 0, clamp(k)) as c:
        if kind == "data":
            rrect(c, -50, -90, 100, 180, 18); fill_stroke(c, hexc("#2a2f3a"), TEXT, 4)
            for i in range(4):
                c.rectangle(-30 + i * 16, 40 - i * 22, 12, 20 + i * 22); c.set_source_rgba(*ACCENT); c.fill()
        elif kind == "card":
            rrect(c, -90, -56, 180, 112, 14); fill_stroke(c, hexc("#8fb8e6"), TEXT, 4)
            c.rectangle(-90, -30, 180, 22); c.set_source_rgba(*INK); c.fill()
            circle(c, 60, 30, 28); fill_stroke(c, hexc("#f4f6fa"), INK, 3)
            line(c, [(60, 30), (60, 12)], INK, 4); line(c, [(60, 30), (74, 38)], INK, 4)
        elif kind == "cash":
            rrect(c, -80, -60, 160, 120, 10); fill_stroke(c, hexc("#f4f6fa"), TEXT, 4)
            for i in range(3):
                line(c, [(-56, -24 + i * 26), (40, -24 + i * 26)], hexc("#9aa6b8"), 3)
            c.rectangle(-60, 34, 26, 26); fill_stroke(c, hexc("#ffffff"), INK, 3)
            circle(c, 64, -58, 30); fill_stroke(c, ACCENT, INK, 3)
            draw_text(c, "¥", 64, -58, 30, NAVY_TXT, "K")


@cut("s5_c07")
def _(E, ctx, seg, t):
    L = seg.L
    t_pan = L(3, "b") - 0.2
    if t < t_pan:
        D = all_desks(takuya__cards=1.0, takuya__gold_in=0.0)
        ps = talk_poses(seg, t, expr={"takuya": "happy", "ryo": "calm", "akira": "calm", "miho": "calm"})
        ps["takuya"]["hr"] = (70, -200)
        cam = cam_path(t, [(0.0, 1.0, focus_cam("takuya", z=1.7, sx=1300))], start=focus_cam("takuya", z=1.9, sx=1300))
        classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
        x, y = world_to_screen(cam, SEAT_X["takuya"] + 70, DESK_Y - 200)
        gold_card(ctx, x, y - 40, 0.55, t * 6.0, worn=0.8)
        q_chip(ctx, "25年以上前のアメリカ　解約は店頭か書面", 760, 200, kin(t, L(1, "a") + 0.2, t_pan), col=hexc("#3a4b66"), size=32)
        q_chip(ctx, "今の日本のサブスクが同じ数字になるとは言えない", 760, 280, kin(t, L(2, "a") + 0.2, t_pan), col=hexc("#3a4b66"), size=30)
        return
    dpanel(ctx, seg.key, "同じ形の契約は、ジムの外にもある", "解説")
    for i, (txt, kind) in enumerate(GRUBB_ICONS):
        x = 420 + i * 540
        slot(ctx, x - 230, 280, 460, 420, kin(t, t_pan + 0.1 * i))
        k = kin(t, L(4 + i, "a"), d=0.5)
        grubb_icon(ctx, kind, x, 450, 1.4, k)
        label(ctx, txt, x, 640, 30, TEXT, k)
    tag_box(ctx, "同じ形の契約の例（数字は出しません）", 960, 790, kin(t, L(6, "a") + 0.4), col=hexc("#7d8798"), size=26)


sfx_at("s5_c07", (4, "a", 0.0, "pop", -10), (5, "a", 0.0, "pop", -10), (6, "a", 0.0, "pop", -10))


@cut("s5_c08")
def _(E, ctx, seg, t):
    L = seg.L
    D = all_desks()
    ps = talk_poses(seg, t, expr={"takuya": "surprise", "akira": "puzzled", "ryo": "calm", "miho": "calm"})
    pose_hold(ps["takuya"], -150)
    if t > L(5, "a"):
        ps["takuya"]["expr"] = "determined"
        sig(ps, "takuya", t, L(5, "a") - 0.2)
    cam = cam_path(t, [(0.0, 1.0, two_cam("miho", "takuya", z=1.35)), (L(1, "a") - 0.3, L(1, "a") + 0.5, CAM_FULL),
                       (L(4, "a") - 0.3, L(4, "a") + 0.5, focus_cam("takuya", z=1.6, sx=700))], start=focus_cam("takuya", z=1.6, sx=700))
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    k1 = kin(t, 0.0, L(5, "a") + 0.6)
    app_phone(ctx, 1560, 560, 300, "動画サブスク", [("無料期間", "終了"), ("有料プラン", "継続中"), ("次回の請求", "来月")], alpha=k1,
              notif="無料期間が終わり、\n有料プランに切り替わりました", notif_k=kin(t, 0.2, 2.0) if t < 2.0 else 0.0,
              head_col=hexc("#c94f6d"), size=24)
    k2 = kin(t, L(5, "a") + 0.6)
    if k2 > 0:
        app_phone(ctx, 1560, 560, 300, "カレンダー", [("今日", "入会"), ("…", ""), ("無料期間 最終日", "要確認")], alpha=k2, size=24,
                  mark=2, mark_k=lin(t, L(6, "a"), L(6, "a") + 1.0), head_col=shade(COL["takuya"], 0.8))


sfx_at("s5_c08", (None, 0.2, 0, "vibe", -10), (5, "a", 0.6, "page", -11), (6, "a", 0.0, "draw", -10))


@cut("s5_c09")
def _(E, ctx, seg, t):
    L = seg.L
    D = all_desks(ryo__meisai=0, akira__snote=1.0, akira__strike=1.0, miho__tix=0)
    ps = talk_poses(seg, t, expr={"akira": "happy", "ryo": "calm", "takuya": "happy", "miho": "calm"})
    cam = cam_path(t, [(L(2, "a") - 0.3, L(2, "a") + 0.4, two_cam("ryo", "akira", z=1.35)), (L(4, "a") - 0.3, L(4, "a") + 0.4, two_cam("miho", "takuya", z=1.35)),
                       (L(6, "a") - 0.4, L(6, "a") + 1.2, CAM_FULL)])
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    senpai(ctx, seg, t, x=170, y=1010, s=0.92, expr="happy" if t > L(6, "a") - 0.5 else "calm")


sfx_at("s5_c09", (6, "a", 0.2, "chime_soft", -12))


STANCE = ("定額は、未来の自分を信じる料金", "来月の予定ではなく、先月の記録で選ぶ", "迷ったら回数券。定額は記録が出てから", "入るなら、何もしなければ終わる形で",
          "続く契約か、終わる契約か")


@cut("s5_c10")
def _(E, ctx, seg, t):
    L = seg.L
    D = all_desks(ryo__meisai=15, akira__snote=1.0, akira__strike=1.0, miho__tix=0)
    ps = talk_poses(seg, t, expr={c: "calm" for c in ORDER})
    z = 1.0 + 0.35 * ease(lin(t, 0, seg.dur))
    cam = (z, 960, 620, 960, 560)
    classroom8(E, ctx, seg, t, D, cam=cam, poses=ps)
    dim(ctx, 0.25)
    for i, s_ in enumerate(STANCE):
        a = L(i, "a") + 0.2
        b = L(i + 1, "a") - 0.1 if i < 4 else seg.dur + 1
        statement(ctx, s_, kin(t, a, b), y=200, size=46)


sfx_at("s5_c10", *[(i, "a", 0.2, "soft_pop", -12) for i in range(5)])


@cut("s5_c11")
def _(E, ctx, seg, t):
    L = seg.L
    t_sw = L(0, "a") + 0.8
    if t < t_sw + 0.6:
        insert_bg(ctx)
        techo(ctx, 960, 520, 1.4 + 0.15 * lin(t, 0, t_sw), -0.02, rows=("最後に行ってから", "1か月で、やめる"), col=shade(COL["ryo"], 0.8), size=40,
              title="次からのルール", w=480, h=520)
    if t > t_sw:
        k = kin(t, t_sw, d=0.6)
        ctx.save(); ctx.push_group()
        bg_grad(ctx, hexc("#16213a"), hexc("#22314a"))
        sx, sy, sw, sh = phone_frame(ctx, 960, 540, 470)
        ctx.rectangle(sx, sy, sw, 80); ctx.set_source_rgba(*hexc("#3a4b66")); ctx.fill()
        draw_text(ctx, "契約中", sx + sw / 2, sy + 40, 34, TEXT, "B")
        for i in range(6):
            yy = sy + 110 + i * 100
            rrect(ctx, sx + 24, yy, sw - 48, 80, 12); ctx.set_dash([10, 8]); ctx.set_source_rgba(*hexc("#9aa6b8")); ctx.set_line_width(3)
            ctx.stroke(); ctx.set_dash([])
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


sfx_at("s5_c11", (0, "a", 0.8, "whoosh_low", -12), (1, "b", 0.3, "chime_soft", -13))

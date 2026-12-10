"""Episode-3 shared scene helpers: desk state, cameras, diagram panel, research box, prop zoom."""
from engine import *
from props import sparkle, bulb
from props3 import *

RY, AK, MI, TA = (SEAT_X[c] for c in ORDER)
NOTICE_DX, CARD_DX, BELL_DX = -122, 0, 122


# ----------------------------------------------------------------------------- cameras
def focus(cid, z=1.6, sx=620, sy=500):
    return (z, SEAT_X[cid], 560, sx, sy)


def hand_cam(cid, dx=0.0, dy=-24.0, z=2.7, sx=960, sy=470):
    """Close on the desk in front of `cid` (hands + props)."""
    return (z, SEAT_X[cid] + dx, DESK_Y + dy, sx, sy)


def cam_path(t, keys, start=CAM_FULL):
    """keys: [(t_start, t_end, cam), ...] smooth moves from the previous camera (start before the first)."""
    cam = start
    for (a, b, c) in keys:
        if t >= b:
            cam = c
        elif t > a:
            return cam_lerp(cam, c, lin(t, a, b))
    return cam


def world_to_screen(cam, x, y):
    z, wx, wy, sx, sy = cam
    return sx + (x - wx) * z, sy + (y - wy) * z


# ----------------------------------------------------------------------------- desk state
def blank_state():
    return {
        "ryo": dict(notice=1, card=1, bell=1, phone="none", phone_k=0.0, face_memo=0.0),
        "akira": dict(notice=1, card=1, bell=1, red=0.0, fold=0.0, push=0.0, aside=0.0, i_memo=0.0, i_write=0.0),
        "miho": dict(notice=1, card=1, bell=1, pen_down=0.0, summary=0.0, check=0.0),
        "takuya": dict(notice=1, card=1, bell=1, plate=0.0, plate_flip=0.0, sheet=0.0, fill=0.0, circle=0.0, offer=0.0),
    }


AKIRA_RED = "あなたが確認\nしなかった\nからだ"
AKIRA_I = "私は明日の予定が\n分からず困っている"
MIHO_SUM = "つまり…\n優先順位を\n決め直したい"


def state_upto(stage):
    """Desk state after each chapter's change (for wide shots that show what accumulated)."""
    st = blank_state()
    if stage >= 1:   # after S01: Akira's red card pushed
        st["akira"].update(red=1.0, fold=0.0, push=1.0)
    if stage >= 2:   # after S06: red card aside, I-memo
        st["akira"].update(fold=1.0, push=0.0, aside=1.0, i_memo=1.0, i_write=1.0)
    if stage >= 3:   # after S09: Ryo's phone face down + face memo
        st["ryo"].update(phone="down", phone_k=1.0, face_memo=1.0, card=0.0)
    if stage >= 4:   # after S12: Miho pen down + summary card checked
        st["miho"].update(pen_down=1.0, summary=1.0, check=1.0, card=0.0, bell=0.0)
    if stage >= 5:   # after S15: Takuya plate + SBAR sheet circled
        st["takuya"].update(plate=1.0, plate_flip=1.0, sheet=1.0, fill=4.0, circle=1.0, card=0.0)
    return st


def draw_desks(cx, st, t, ring=0.0, glow=None, hide=(), dim_others=0.0, focus_cid=None, big=1.0):
    """Draw every seat's desk items from state dict st."""
    glow = glow or {}
    for cid in ORDER:
        if cid in hide:
            continue
        x = SEAT_X[cid]
        s = st[cid]
        a = 1.0 - (dim_others if focus_cid and cid != focus_cid else 0.0)
        if glow.get(cid, 0) > 0:
            radial_glow(cx, x, DESK_Y - 30, 230, COL[cid], 0.42 * glow[cid])
        if s.get("notice", 0) > 0:
            notice(cx, x + NOTICE_DX, DESK_Y + 6, alpha=a * s["notice"])
        if s.get("bell", 0) > 0:
            bell(cx, x + BELL_DX, DESK_Y + 8, ring=ring, t=t, alpha=a * s["bell"])
        if cid == "ryo":
            if s["phone"] == "down":
                phone_down(cx, x + 58 * big, DESK_Y + 12, alpha=a * s["phone_k"], w=96 * big, h=150 * big)
            elif s["phone"] == "flat":
                phone_flat_up(cx, x + 58, DESK_Y + 12, alpha=a * s["phone_k"], glow=0.6)
            if s["face_memo"] > 0:
                memo_card(cx, x - 54 * big, DESK_Y + 10, "直接話す\n・何を戻す？\n・いつまで？", col=hexc("#fff8d6"),
                          txt_col=NAVY_TXT, title="対面メモ", title_col=COL["ryo"], w=140, h=104, size=15, alpha=a * s["face_memo"],
                          scale=big)
            if s["card"] > 0:
                card(cx, x + CARD_DX, DESK_Y + 12, alpha=a * s["card"])
        elif cid == "akira":
            if s["i_memo"] > 0:
                memo_card(cx, x - 20 * big, DESK_Y + 12, AKIRA_I, col=hexc("#e3f0ff"), txt_col=BLUE_PEN, title="「私」が主語",
                          w=176, h=104, size=15, alpha=a * s["i_memo"], k_write=s["i_write"], scale=big)
            if s["card"] > 0:
                ax = lerp(x + CARD_DX, x + 128, s["aside"])
                ay = DESK_Y + 12 + 44 * ease(s["push"]) - 10 * s["aside"]
                sc = lerp(1.0 + 0.3 * clamp(s["red"] * 4), 1.5, ease(s["push"])) * lerp(1.0, 0.62, s["aside"])
                card(cx, ax, ay, scale=sc, red=s["red"], red_text=AKIRA_RED, fold=s["fold"], rot=0.18 * s["aside"] - 0.05 * s["push"],
                     alpha=a * s["card"] * (1 - 0.35 * s["aside"]), text_size=16)
        elif cid == "miho":
            if s["pen_down"] > 0:
                pen(cx, x + 150, DESK_Y + 2, ang=-1.35, col=hexc("#5a6a84"), L=84, alpha=a * s["pen_down"])
            if s["summary"] > 0:
                card(cx, x - 8, DESK_Y + 12, scale=big * 1.05, blue=s["summary"], blue_text=MIHO_SUM, check=s["check"],
                     label="要約", alpha=a, text_size=15)
            elif s["card"] > 0:
                card(cx, x + CARD_DX, DESK_Y + 12, alpha=a * s["card"])
        elif cid == "takuya":
            if s["card"] > 0:
                card(cx, x + CARD_DX, DESK_Y + 12, alpha=a * s["card"])
            if s["plate"] > 0:
                plate(cx, x - 104 * big, DESK_Y + 30, flip=s["plate_flip"], alpha=a * s["plate"], s=big * 0.92)
            if s["sheet"] > 0:
                of = ease(s.get("offer", 0.0))
                sbar_sheet(cx, x + 58 * big + 80 * of, DESK_Y + 14 + 30 * of, fill=s["fill"], circle_k=s["circle"], alpha=a * s["sheet"],
                           scale=big * 0.9 * (1 + 0.25 * of), rot=-0.08 * of)


# ----------------------------------------------------------------------------- panels
STUDY_TAG = "研究・教材の知見"


def full_panel(ctx, title, accent, k=1.0, box=FULL_BOX, tag=True, src=None):
    """Big diagram panel (the diagram is the main subject). k: 0..1 open.
    src: screen rect (x, y, w, h) of the prop the panel grows out of / shrinks back into."""
    if k <= 0:
        return
    x, y, w, h = box
    kk = ease_out(k)
    if src is None:
        src = (x + w * 0.4, y + h * 0.4, w * 0.2, h * 0.2)
    rx, ry = lerp(src[0], x, kk), lerp(src[1], y, kk)
    ww, hh = lerp(src[2], w, kk), lerp(src[3], h, kk)
    ctx.save(); ctx.push_group()
    rrect(ctx, rx, ry, ww, hh, lerp(8, 26, kk)); ctx.set_source_rgba(*PANEL); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(PANEL, 1.3)); ctx.set_line_width(3); ctx.stroke()
    if kk > 0.6:
        a = lin(kk, 0.6, 1.0)
        rrect(ctx, x + 24, y + 22, 10, 50, 5); ctx.set_source_rgba(*accent[:3], a); ctx.fill()
        draw_text(ctx, title, x + 50, y + 47, 36, TEXT, "K", anchor="l", alpha=a)
        if tag:
            tw, th = text_size(STUDY_TAG, 20, "K")
            rrect(ctx, x + w - tw - 64, y + 30, tw + 36, th + 12, (th + 12) / 2)
            ctx.set_source_rgba(0.24, 0.3, 0.42, a); ctx.fill()
            draw_text(ctx, STUDY_TAG, x + w - 46 - tw / 2, y + 30 + (th + 12) / 2, 20, MUTED, "K", alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(min(1.0, k * 4))
    ctx.restore()


def panel_in(t, t0, t1, d=0.7):
    """open/close progress for a panel visible between t0 and t1."""
    return lin(t, t0, t0 + d) * (1 - lin(t, t1 - d, t1))


def wrap(text, n):
    out, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= n:
            out.append(cur); cur = ""
    if cur:
        out.append(cur)
    return out


def research_box(ctx, x, y, w, rb, alpha=1.0, size=19, fields=("subject", "unit", "comparison"), maxlines=None):
    """対象・単位・比較条件 box placed next to the numbers. Returns height."""
    if alpha <= 0 or not rb:
        return 0
    names = {"subject": "対象", "unit": "単位", "comparison": "比較"}
    n = max(8, int((w - 90) / (size * 1.0)))
    rows = []
    for f in fields:
        txt = rb.get(f, "")
        if isinstance(txt, dict) or not txt:
            continue
        ls = wrap(txt, n)
        if maxlines:
            ls = ls[:maxlines]
        rows.append((names[f], ls))
    hgt = sum(len(ls) for _, ls in rows) * (size + 7) + 22 + 6 * len(rows)
    rrect(ctx, x, y, w, hgt, 14); ctx.set_source_rgba(0.09, 0.13, 0.21, 0.96 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(0.45, 0.55, 0.72, 0.8 * alpha); ctx.set_line_width(2); ctx.stroke()
    yy = y + 14 + size / 2
    for nm, ls in rows:
        tw, th = text_size(nm, size - 2, "K")
        rrect(ctx, x + 12, yy - size / 2 - 2, 54, size + 6, 6); ctx.set_source_rgba(0.3, 0.38, 0.52, alpha); ctx.fill()
        draw_text(ctx, nm, x + 39, yy + 1, size - 2, TEXT, "K", alpha=alpha)
        for l in ls:
            draw_text(ctx, l, x + 76, yy + 1, size, MUTED, "B", anchor="l", alpha=alpha)
            yy += size + 7
        yy += 6
    return hgt


def label_chip(ctx, text, x, y, col, alpha=1.0, size=26, txt_col=TEXT):
    if alpha <= 0:
        return
    tw, th = text_size(text, size, "K")
    rrect(ctx, x - tw / 2 - 20, y - th / 2 - 8, tw + 40, th + 16, (th + 16) / 2)
    ctx.set_source_rgba(*col[:3], 0.95 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, x, y, size, txt_col, "K", alpha=alpha)


def time_chip(E, ctx, text, alpha):
    """Small top-centre chip (e.g. 数分後) – placed above heads, below the clock."""
    if alpha > 0:
        E.chip(ctx, text, 960, 60, hexc("#3d4f6e"), alpha=alpha, size=26, anchor="c")


def poses_default(expr=None, look=None):
    ps = {}
    for c in ORDER:
        p = default_pose()
        if expr:
            p["expr"] = expr
        if look:
            p["look"] = look
        ps[c] = p
    return ps


# ----------------------------------------------------------------------------- story close-ups
def story_world(E, ctx, cam, t, cid, poses, st, cp=None, on_extra=None, top_extra=None, **kw):
    """World seen from a story close-up: seats whose screen x would collide with the counterpart are left out."""
    seats = [c for c in ORDER if c == cid or world_to_screen(cam, SEAT_X[c], 0)[0] < 1180]
    hide = tuple(c for c in ORDER if c not in seats)

    def on_desk(cx):
        draw_desks(cx, st, t, hide=hide)
        if on_extra:
            on_extra(cx)

    E.world(ctx, cam, t, poses=poses, seats=seats, on_desk=on_desk, top=top_extra, plates=0.0, **kw)
    if cp:
        counterpart(ctx, cp.get("x", 1560), cp.get("y", 830), s=cp.get("s", 1.55), mood=cp.get("mood", "neutral"),
                    arms=cp.get("arms", 0), lean=cp.get("lean", 0), t=t, alpha=cp.get("alpha", 1.0), mouth_open=cp.get("mouth", 0))


def bubble(ctx, text, x, y, w, alpha=1.0, size=30, tail=None, col=hexc("#f7f9fc"), txt=NAVY_TXT, weight="K"):
    """Speech bubble (screen space). (x, y) = top-left. tail: (tx, ty) point. Returns height."""
    if alpha <= 0:
        return 0
    lines = text.split("\n")
    h = len(lines) * (size + 10) + 26
    ctx.save(); ctx.push_group()
    if tail:
        ctx.move_to(x + w * 0.45, y + h - 4); ctx.line_to(tail[0], tail[1]); ctx.line_to(x + w * 0.62, y + h - 4); ctx.close_path()
        fill_stroke(ctx, col, INK, 3.5)
    rrect(ctx, x, y, w, h, 22); fill_stroke(ctx, col, INK, 3.5)
    if tail:
        ctx.move_to(x + w * 0.45 + 3, y + h - 5); ctx.line_to(x + w * 0.62 - 3, y + h - 5)
        ctx.set_source_rgba(*col); ctx.set_line_width(5); ctx.stroke()
    for i, l in enumerate(lines):
        draw_text(ctx, l, x + w / 2, y + 13 + size / 2 + 5 + i * (size + 10), size, txt, weight)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()
    return h


def box(ctx, x, y, w, h, col, alpha=1.0, fill_k=0.35, lw=3, r=18):
    rrect(ctx, x, y, w, h, r); ctx.set_source_rgba(*shade(col, fill_k)[:3], 0.92 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], alpha); ctx.set_line_width(lw); ctx.stroke()


def text_lines(ctx, text, x, y, size, col=TEXT, weight="K", alpha=1.0, anchor="c", gap=10):
    for i, l in enumerate(text.split("\n")):
        draw_text(ctx, l, x, y + i * (size + gap), size, col, weight, anchor=anchor, alpha=alpha)


def arrow(ctx, x0, y0, x1, y1, col, alpha=1.0, lw=6, head=18):
    ang = math.atan2(y1 - y0, x1 - x0)
    line(ctx, [(x0, y0), (x1 - math.cos(ang) * head * 0.6, y1 - math.sin(ang) * head * 0.6)], col[:3] + (alpha,), lw)
    ctx.move_to(x1, y1)
    ctx.line_to(x1 - math.cos(ang - 0.45) * head, y1 - math.sin(ang - 0.45) * head)
    ctx.line_to(x1 - math.cos(ang + 0.45) * head, y1 - math.sin(ang + 0.45) * head); ctx.close_path()
    ctx.set_source_rgba(*col[:3], alpha); ctx.fill()


def ink_mark(ctx, x, y, ok, alpha=1.0, s=1.0):
    """○ / × mark."""
    if alpha <= 0:
        return
    if ok:
        circle(ctx, x, y, 15 * s); ctx.set_source_rgba(0.35, 0.85, 0.55, alpha); ctx.set_line_width(5 * s); ctx.stroke()
    else:
        line(ctx, [(x - 13 * s, y - 13 * s), (x + 13 * s, y + 13 * s)], (1, 0.45, 0.4, alpha), 5 * s)
        line(ctx, [(x + 13 * s, y - 13 * s), (x - 13 * s, y + 13 * s)], (1, 0.45, 0.4, alpha), 5 * s)


class DiagramScene(Scene):
    """Story close-up -> zoom into the anchor prop -> full panel grows out of it -> panel shrinks back -> hand action."""
    cid = ""
    title = ""
    anchor_from = ""        # phrase where the narration names the prop
    anchor_back = ""        # phrase "…の席に戻って"
    prop_world = (0, 0, 0, 0)   # x0, y0, x1, y1 of the prop in world coords
    prop_cam = None
    cp = None

    def __init__(self, E):
        super().__init__(E)
        self.t_from = self.T(self.anchor_from)
        self.t_open = self.t_from + 1.5
        self.t_back = self.T(self.anchor_back)
        self.t_close = self.t_back - 0.3
        self.sfx += [(self.t_from + 0.3, "whoosh", -8), (self.t_open, "pop", -8), (self.t_close + 0.1, "whoosh_low", -8)]

    def cams(self):
        return focus(self.cid), self.prop_cam

    def cam(self, t):
        F, P = self.cams()
        return cam_path(t, [(self.t_from, self.t_from + 1.5, P), (self.t_close + 0.9, self.t_close + 2.4, self.after_cam())], start=F)

    def after_cam(self):
        return self.cams()[1]

    def panel_k(self, t):
        return lin(t, self.t_open, self.t_open + 0.7) * (1 - lin(t, self.t_close, self.t_close + 0.7))

    def cite_alpha(self, t):
        return self.panel_k(t)

    def prop_rect(self, cam):
        x0, y0 = world_to_screen(cam, self.prop_world[0], self.prop_world[1])
        x1, y1 = world_to_screen(cam, self.prop_world[2], self.prop_world[3])
        return (x0, y0, x1 - x0, y1 - y0)

    def frame(self, ctx, t):
        cam = self.cam(t)
        self.draw_story(ctx, t, cam)
        k = self.panel_k(t)
        if k > 0:
            ctx.set_source_rgba(0.03, 0.05, 0.09, 0.55 * k); ctx.rectangle(0, 0, W, H); ctx.fill()
            full_panel(ctx, self.title, COL[self.cid], k=k, src=self.prop_rect(cam))
            if k > 0.85:
                ctx.save(); ctx.push_group()
                self.diagram(ctx, t)
                ctx.pop_group_to_source(); ctx.paint_with_alpha(lin(k, 0.85, 1.0)); ctx.restore()

    def draw_story(self, ctx, t, cam):
        raise NotImplementedError

    def diagram(self, ctx, t):
        raise NotImplementedError

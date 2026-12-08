"""Episode-4 shared scene helpers: desk state (flyer / tablet / notebook / stamp), cameras, story close-ups, inserts."""
from base3 import (focus, hand_cam, cam_path, world_to_screen, full_panel, panel_in, wrap, research_box, label_chip,
                   poses_default, bubble, box, text_lines, arrow, ink_mark, DiagramScene, STUDY_TAG)
from engine import *
from props import sparkle
from props3 import counterpart, tension, q_mark, RED, BLUE_PEN, NAVY_TXT, _write
from props4 import *

RY, AK, MI, TA = (SEAT_X[c] for c in ORDER)
PUSH_DX = 250
QMEMO_AT = lambda x: (x + 250, DESK_Y + 16)


def blank_state():
    st = {}
    for c in ORDER:
        st[c] = dict(flyer=1.0, tablet=1.0, note=1.0, stamp=1.0, mode="off", glow=0.0, tabs=0.0, stopped=0.0, redline=0.0,
                     mark=0.0, push=0.0, tap=0.0, stamp_pos=None, stamp_lift=0.0, face_down=0.0, card=0.0, card_w=1.0,
                     qmemo=0.0, sticky=0.0, nb_open=0.0, nb_left=0.0, nb_right=0.0, nb_circle=0.0, flyer_glow=0.0)
    return st


def state_upto(stage):
    """Desk state after each chapter's change (wide shots show what accumulated)."""
    st = blank_state()
    if stage >= 1:   # after S01: Akira stamped the flyer and pushed it
        st["akira"].update(mark=1.0, push=1.0)
    if stage >= 2:   # after S06: stamp face down + 1-line memo
        st["akira"].update(push=0.0, face_down=1.0, card=1.0, note=0.0)
    if stage >= 3:   # after S09: Ryo's tablet stopped + blue sticky
        st["ryo"].update(mode="article", glow=0.0, stopped=1.0, card=1.0)
    if stage >= 4:   # after S12: Miho's two tabs + green card
        st["miho"].update(mode="tabs", tabs=1.0, card=1.0, note=0.0)
    if stage >= 5:   # after S15: Takuya's open balance notebook (right page circled) + yellow card
        st["takuya"].update(mode="ai", nb_open=1.0, nb_left=1.0, nb_right=1.0, nb_circle=1.0, card=1.0, note=0.0)
    return st


def stamp_xy(x, s):
    """world position of a seat's stamp: resting / pressing on the flyer corner."""
    rest = (x + STAMP_DX, DESK_Y + 8)
    if s["stamp_pos"] is None:
        return rest
    on = (x + FLYER_DX + 34, DESK_Y + 12 - 92 + 40)
    return lerp2(rest, on, s["stamp_pos"])


def draw_desks(cx, st, t, hide=(), dim_others=0.0, focus_cid=None, big=1.0):
    for cid in ORDER:
        if cid in hide:
            continue
        x = SEAT_X[cid]
        s = st[cid]
        a = 1.0 - (dim_others if focus_cid and cid != focus_cid else 0.0)
        # flyer (Akira's can be pushed toward the counterpart)
        pk = ease(s["push"])
        fx, fy = x + FLYER_DX + PUSH_DX * pk, DESK_Y + 12 + 46 * pk

        def _fl():
            if s["flyer"] > 0:
                flyer(cx, fx, fy, alpha=a * s["flyer"], scale=1.0 + 0.3 * pk, mark=s["mark"], tap=s["tap"], rot=-0.03 + 0.05 * pk,
                      glow=s["flyer_glow"])
        if pk <= 0.02:
            _fl()
        # tablet / notebook
        if cid == "takuya" and s["nb_open"] > 0:
            tablet(cx, x - 8, DESK_Y + 12, alpha=a * s["tablet"], mode=s["mode"], glow=s["glow"], scale=0.8)
            open_notebook(cx, x + 104, DESK_Y + 14, alpha=a, fold=s["nb_open"], k_left=s["nb_left"], k_right=s["nb_right"],
                          circle_k=s["nb_circle"], w=176, h=92)
        else:
            if s["tablet"] > 0:
                tablet(cx, x + TAB_DX, DESK_Y + 12, alpha=a * s["tablet"], mode=s["mode"], glow=s["glow"], tabs_k=s["tabs"],
                       stopped=s["stopped"], redline=s["redline"])
            if s["note"] > 0:
                notebook(cx, x + NOTE_DX, DESK_Y + 12, alpha=a * s["note"])
        if pk > 0.02:
            _fl()
        if s["qmemo"] > 0:
            q_memo(cx, *QMEMO_AT(x), alpha=a * s["qmemo"])
        # stamp
        if s["stamp"] > 0:
            sx, sy = stamp_xy(x, s)
            stamp(cx, sx, sy, alpha=a * s["stamp"], lift=s["stamp_lift"], face_down=s["face_down"])
        # end-of-chapter 1-line cards
        if s["card"] > 0:
            if cid == "ryo":       # blue sticky on the tablet's right edge
                one_line_card(cx, x + TAB_DX + 60, DESK_Y - 30, cid, alpha=a * s["card"], k_write=s["card_w"], rot=0.06, size=11)
            elif cid == "akira":
                one_line_card(cx, x + NOTE_DX - 4, DESK_Y + 14, cid, alpha=a * s["card"], k_write=s["card_w"], size=13)
            elif cid == "miho":
                one_line_card(cx, x + NOTE_DX - 2, DESK_Y + 14, cid, alpha=a * s["card"], k_write=s["card_w"], size=13)
            else:
                one_line_card(cx, x + 104, DESK_Y + 44, cid, alpha=a * s["card"], k_write=s["card_w"], size=11, rot=0.03)


# ----------------------------------------------------------------------------- story close-ups
def story_world(E, ctx, cam, t, cid, poses, st, cp=None, on_extra=None, top_extra=None, **kw):
    """World seen from a close-up: seats whose screen x would collide with the counterpart are left out."""
    seats = [c for c in ORDER if c == cid or (not kw.get("solo") and world_to_screen(cam, SEAT_X[c], 0)[0] < 1180)]
    kw.pop("solo", None)
    hide = tuple(c for c in ORDER if c not in seats)

    def on_desk(cx):
        draw_desks(cx, st, t, hide=hide)
        if on_extra:
            on_extra(cx)

    E.world(ctx, cam, t, poses=poses, seats=seats, on_desk=on_desk, top=top_extra, plates=0.0, **kw)
    if cp:
        counterpart(ctx, cp.get("x", 1600), cp.get("y", 860), s=cp.get("s", 1.45), mood=cp.get("mood", "neutral"),
                    arms=cp.get("arms", 0), lean=cp.get("lean", 0), t=t, alpha=cp.get("alpha", 1.0), mouth_open=cp.get("mouth", 0))


def say(ctx, text, x, y, w, t, t0, t1, tail=None, size=36, col=hexc("#f7f9fc"), txt=NAVY_TXT):
    """speech bubble shown between t0 and t1 (with pop-in)."""
    k = ease_out(lin(t, t0, t0 + 0.25)) * (1 - lin(t, t1 - 0.25, t1))
    if k > 0:
        ctx.save(); ctx.translate(x + w / 2, y); ctx.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); ctx.translate(-x - w / 2, -y)
        bubble(ctx, text, x, y, w, alpha=k, size=size, tail=tail, col=col, txt=txt)
        ctx.restore()


def change_chip(E, ctx, text, cid, alpha):
    """'what changed since the last wide shot' chip, top centre (below the clock)."""
    if alpha <= 0:
        return
    E.chip(ctx, text, 960, 262, shade(COL[cid], 0.72), alpha=alpha, size=36, anchor="c")


def seat_plate(ctx, cid, k, y=DESK_Y + 90):
    if k <= 0:
        return
    x = SEAT_X[cid]
    rrect(ctx, x - 92, y - 28 + (1 - k) * 20, 184, 56, 14)
    fill_stroke(ctx, shade(COL[cid], 0.9)[:3] + (k,), INK[:3] + (k,), 3.5)
    draw_text(ctx, CHAR[cid]["name"], x, y + (1 - k) * 20, 34, TEXT, "K", alpha=k)


# ----------------------------------------------------------------------------- chapter transitions (wide shot -> title)
class Chapter4(ChapterCard):
    """S04: title only.  S07/S10/S13: first a wide shot with the change chip, then the title card."""
    WIDE = {"S07": (2, "akira", "アキラの机：スタンプを伏せ、「まず一呼吸置く」"),
            "S10": (3, "ryo", "リョウの机：縦読みを止め、青い付箋"),
            "S13": (4, "miho", "ミホの机：2つのタブと緑のカード")}

    def __init__(self, E, sid):
        super().__init__(E, sid)
        self.wide = self.WIDE.get(sid)
        self.tw = 1.15 if self.wide else 0.0
        if self.wide:
            self.sfx = [(0.1, "soft_pop", -9), (self.tw - 0.05, "chapter", -4)]

    def frame(self, ctx, t):
        if not self.wide:
            return super().frame(ctx, t)
        stage, cid, text = self.wide
        if t < self.tw:
            st = state_upto(stage)
            poses = poses_default()
            for c in ORDER:
                poses[c]["bob"] = idle(t, c)
            glow = {cid: 0.8}

            def behind(cx):
                radial_glow(cx, SEAT_X[cid], DESK_Y - 30, 260, COL[cid], 0.45)

            self.E.world(ctx, CAM_FULL, t, poses=poses, behind=behind, on_desk=lambda cx: draw_desks(cx, st, t), plates=0.0)
            ka = ease_out(lin(t, 0.05, 0.3)) * (1 - lin(t, self.tw - 0.2, self.tw))
            change_chip(self.E, ctx, text, cid, ka)
            ctx.set_source_rgba(0, 0, 0, 0.6 * lin(t, self.tw - 0.25, self.tw)); ctx.rectangle(0, 0, W, H); ctx.fill()
            return
        # title card squeezed into the remaining time
        tt = (t - self.tw) * 2.5 / (self.dur - self.tw)
        super().frame(ctx, tt)

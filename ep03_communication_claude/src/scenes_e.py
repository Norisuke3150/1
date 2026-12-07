"""S16 (four desks side by side), S17 (closing question + silent hold)."""
from base3 import *

BIG = 1.5
TOOL_LABEL = {"ryo": "伏せたスマホ＋対面メモ", "akira": "「私」が主語のメモ", "miho": "ペンを置いて要約カード",
              "takuya": "小休止＋4マスシート"}


def tools_state():
    st = state_upto(5)
    for c in ORDER:
        st[c]["notice"] = 0.0; st[c]["bell"] = 0.0
    return st


def tools_world(E, ctx, t, poses, lit, dim=0.0, labels=None, cam=CAM_FULL, aside=1.0):
    """Wide shot with the four tools drawn large. lit[c] 0..1 highlight; dim darkens the room around them."""
    st = tools_state()
    st["akira"]["card"] = aside

    def on_desk(cx):
        for c in ORDER:
            if lit.get(c, 0) > 0:
                radial_glow(cx, SEAT_X[c], DESK_Y - 40, 250, COL[c], 0.5 * lit[c])
        draw_desks(cx, st, t, big=BIG)

    lights = [(SEAT_X[c], DESK_Y - 50, 240, 0.55 + 0.45 * lit.get(c, 0)) for c in ORDER]
    E.world(ctx, cam, t, poses=poses, on_desk=on_desk, plates=0.0, night=dim, lights=lights)
    for i, c in enumerate(ORDER):
        k = (labels or {}).get(c, 0)
        if k > 0:
            x, _ = world_to_screen(cam, SEAT_X[c], 0)
            label_chip(ctx, TOOL_LABEL[c], x, 818, shade(COL[c], 0.7), alpha=k, size=27)


TILE_W, TILE_H, TILE_Y = 372, 252, 596    # screen-space icon tiles (top y), one per seat


def tool_tile(ctx, cid, x, k=1.0, lit=1.0, t=0.0, label=1.0):
    """Big icon tile of the seat's final tool (readable at phone width)."""
    if k <= 0:
        return
    y0 = TILE_Y + (1 - ease_out(k)) * 40
    ctx.save(); ctx.push_group()
    rrect(ctx, x - TILE_W / 2, y0, TILE_W, TILE_H, 22)
    ctx.set_source_rgba(*shade(PANEL, 1.15)[:3], 0.96); ctx.fill_preserve()
    ctx.set_source_rgba(*COL[cid][:3], 0.55 + 0.45 * lit); ctx.set_line_width(4 + 3 * lit); ctx.stroke()
    rrect(ctx, x - TILE_W / 2, y0, TILE_W, 46, 22); ctx.set_source_rgba(*shade(COL[cid], 0.7)[:3], 1); ctx.fill()
    ctx.rectangle(x - TILE_W / 2, y0 + 24, TILE_W, 22); ctx.fill()
    draw_text(ctx, TOOL_LABEL[cid], x, y0 + 24, 27, TEXT, "K", alpha=label)
    by = y0 + TILE_H - 16          # bottom line for props inside the tile
    ctx.save(); ctx.translate(x, by); ctx.scale(1.12, 1.12); ctx.translate(-x, -by)
    if cid == "ryo":
        memo_card(ctx, x - 70, by, "直接話す\n・何を戻す？\n・いつまで？", col=hexc("#fff8d6"), txt_col=NAVY_TXT, title="対面メモ",
                  title_col=COL["ryo"], w=140, h=104, size=15, scale=1.4, rot=-0.03)
        phone_down(ctx, x + 92, by - 8, w=96 * 1.25, h=150 * 1.25, rot=0.1)
    elif cid == "akira":
        memo_card(ctx, x, by, AKIRA_I, col=hexc("#e3f0ff"), txt_col=BLUE_PEN, title="「私」が主語", w=176, h=104, size=15, scale=1.5)
    elif cid == "miho":
        card(ctx, x - 20, by, scale=1.6, blue=1.0, blue_text=MIHO_SUM, check=1.0, label="要約", text_size=15)
        pen(ctx, x + 128, by - 8, ang=-1.35, col=hexc("#5a6a84"), L=90)
    else:
        plate(ctx, x - 78, by - 4, flip=1.0, s=1.05)
        sbar_sheet(ctx, x + 72, by, fill=4.0, circle_k=1.0, scale=0.95)
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    if lit > 0.05:
        radial_glow(ctx, x, y0 + TILE_H / 2, 230, COL[cid], 0.18 * lit)
    ctx.restore()


def tool_hands(p, c, k):
    """hands resting beside the tool."""
    p["hl"] = lerp2(REST["l"], (-150, -6), k); p["hr"] = lerp2(REST["r"], (150, -6), k)


class S17(Scene):
    sid = "S17"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_but = T("しかし、四人")
        self.t_tool = [T("スマートフォンを伏せて"), T("ペンを「あなた」"), T("まずペンを置いて"), T("あるいは小休止")]
        self.t_tom = T("明日、誰かと")
        self.t_you = T("あなたの机の上")
        self.t_q_end = self.pb + self.adur
        self.sfx += [(v + 0.1, "soft_pop", -8) for v in self.t_tool]
        self.sfx += [(self.t_tom, "chime_soft", -9)]

    def frame(self, ctx, t):
        E = self.E
        lit, lab = {}, {}
        for i, c in enumerate(ORDER):
            on = ease_out(lin(t, self.t_tool[i], self.t_tool[i] + 0.5))
            cur = pulse(t, self.t_tool[i], self.t_tool[i + 1] if i < 3 else self.t_tom)
            lit[c] = max(0.35 * on, min(1, cur * 2.5)) if t < self.t_tom else on
            lab[c] = on
        poses = poses_default()
        face = ease(lin(t, self.t_tom, self.t_tom + 1.2))
        for i, c in enumerate(ORDER):
            p = poses[c]
            p["bob"] = idle(t, c) * (1 - 0.7 * lin(t, self.t_q_end, self.t_q_end + 0.6))   # nearly still in the silence
            p["expr"] = "calm"
            if face <= 0:
                p["look"] = (0, 5)
            tool_hands(p, c, ease(lin(t, self.t_tool[i] - 0.2, self.t_tool[i] + 0.6)))
        dim = 0.55 * ease(lin(t, self.t_but, self.t_but + 2.0))
        lights = [(SEAT_X[c], 430, 260, 0.6 + 0.4 * lit.get(c, 0)) for c in ORDER]
        st = tools_state()
        E.world(ctx, CAM_FULL, t, poses=poses, on_desk=lambda cx: draw_desks(cx, st, t), plates=0.0, night=dim, lights=lights)
        for c in ORDER:
            tool_tile(ctx, c, SEAT_X[c], k=1.0, lit=lit[c], t=t, label=1.0)


class S16(Scene):
    sid = "S16"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_change = T("けれど、机の上")
        self.t_row = T("左から順番")
        self.t_seat = [T("一番左、眼鏡"), T("左から二番目"), T("三番目、髪留め"), T("そして一番右")]
        self.t_all = T("こうして四つ")
        self.sfx += [(self.t_change + 0.3, "whoosh", -9)] + [(v + 0.2, "soft_pop", -7) for v in self.t_seat]
        self.sfx += [(self.t_all + 0.3, "chime_soft", -8)]

    def frame(self, ctx, t):
        E = self.E
        kc = ease(lin(t, self.t_change, self.t_change + 1.2))
        st0, st1 = blank_state(), tools_state()
        poses = poses_default()
        lit, tk = {}, {}
        for i, c in enumerate(ORDER):
            p = poses[c]; p["bob"] = idle(t, c); p["expr"] = "calm"
            t0 = self.t_seat[i]
            nxt = self.t_seat[i + 1] if i < 3 else self.t_all
            tk[c] = ease_out(lin(t, t0, t0 + 0.6))
            cur = pulse(t, t0, nxt)
            lit[c] = (max(0.3 * tk[c], min(1, cur * 2.5)) if t < self.t_all else tk[c]) * (1 - lin(t, self.dur - 2.0, self.dur))
            if cur > 0:
                p["look"] = (0, 6); p["expr"] = "happy"
            tool_hands(p, c, ease(lin(t, t0 - 0.2, t0 + 0.6)))
            if t < self.t_row:
                p["look"] = (0, 6)

        def on_desk(cx):
            if kc < 1:
                cx.push_group(); draw_desks(cx, st0, t); cx.pop_group_to_source(); cx.paint_with_alpha(1 - kc)
            if kc > 0:
                cx.push_group(); draw_desks(cx, st1, t); cx.pop_group_to_source(); cx.paint_with_alpha(kc)

        dim = 0.55 * ease(lin(t, self.t_all, self.t_all + 2.0))
        lights = [(SEAT_X[c], 430, 260, 0.6 + 0.4 * lit.get(c, 0)) for c in ORDER]
        E.world(ctx, CAM_FULL, t, poses=poses, on_desk=on_desk, plates=1.0 - ease(lin(t, self.t_row, self.t_row + 0.6)),
                night=dim, lights=lights)
        ks = ease_out(lin(t, 0.3, 0.7)) * (1 - lin(t, self.t_change, self.t_change + 0.4))
        if ks > 0:
            label_chip(ctx, "はじまりは、4人とも同じ3点", 960, 262, hexc("#3d4f6e"), alpha=ks, size=36)
        ke = ease_out(lin(t, self.t_change + 1.2, self.t_change + 1.6)) * (1 - lin(t, self.t_row, self.t_row + 0.4))
        if ke > 0:
            label_chip(ctx, "いま、机の上に残ったもの", 960, 262, hexc("#3d4f6e"), alpha=ke, size=36)
        for c in ORDER:
            tool_tile(ctx, c, SEAT_X[c], k=tk[c], lit=lit[c], t=t, label=1.0)


SCENES_E = {"S16": S16, "S17": S17}

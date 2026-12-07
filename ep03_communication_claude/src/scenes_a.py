"""S01 (hook: the same three items, one different first move), S02 (who sits where)."""
from base3 import *

HC_AKIRA = (2.15, 772, 612, 960, 500)       # Akira: face at the top, hands + card in the middle


class S01(Scene):
    sid = "S01"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_same = [T("同じ職場"), T("同じ部屋"), T("同じ一通")]
        self.t_screen = T("いま、画面に")
        self.t_notice = T("赤い印")
        self.t_card = T("一枚の白い")
        self.t_bell = T("合図のベル")
        self.t_ring = T("ところが、ベル") + 1.1
        self.t_one = T("左から二番目")
        self.t_grab = T("慌てて赤ペン") + 0.3
        self.t_write0 = T("あなたが確認") - 0.2
        self.t_write1 = T("あなたが確認") + 3.4
        self.t_push = T("ぐっと突き出") + 0.15
        self.t_back = T("その瞬間、机") + 0.5
        self.t_freeze = T("一瞬で凍り")
        self.sfx += [(self.t_notice + 0.2, "paper", -6), (self.t_card + 0.2, "card", -6), (self.t_bell + 0.2, "clink", -8),
                     (self.t_ring, "desk_bell", -3), (self.t_grab, "tighten", -6), (self.t_write0, "write", -5), (self.t_write0 + 1.3, "write", -6),
                     (self.t_push, "thud", -3), (self.t_back + 0.4, "whoosh_low", -8), (self.t_freeze, "fade_down", -8)]

    # ------------------------------------------------------------------
    def state(self, t):
        st = blank_state()
        for c in ORDER:
            st[c]["notice"] = ease_out(lin(t, self.t_notice, self.t_notice + 0.4))
            st[c]["card"] = ease_out(lin(t, self.t_card, self.t_card + 0.4))
            st[c]["bell"] = ease_out(lin(t, self.t_bell, self.t_bell + 0.4))
        st["akira"]["red"] = lin(t, self.t_write0, self.t_write1)
        st["akira"]["push"] = ease(lin(t, self.t_push, self.t_push + 0.45))
        return st

    def pen_tip(self, t):
        """wrist target so that the marker tip sits at the end of the text being written (card scale 1.3)."""
        if not (self.t_write0 < t < self.t_write1):
            return (60, -40)
        wk = lin(t, self.t_write0, self.t_write1)
        lens = [len(l) for l in AKIRA_RED.split("\n")]
        pos = wk * sum(lens); i = 0
        while i < 2 and pos > lens[i]:
            pos -= lens[i]; i += 1
        fr = pos / lens[i]
        x = (-52 + 104 * fr * lens[i] / max(lens)) * 1.3
        y = 12 - 104 / 2 + (i - 1) * 20 * 1.3 + 4
        return (x + 10, y - 26)

    def cam(self, t):
        return cam_path(t, [(self.t_grab - 0.2, self.t_grab + 1.6, HC_AKIRA),
                            (self.t_back, self.t_back + 2.2, CAM_FULL)])

    def frame(self, ctx, t):
        E = self.E
        st = self.state(t)
        poses = poses_default()
        ring = pulse(t, self.t_ring, self.t_ring + 1.6)
        for i, c in enumerate(ORDER):
            p = poses[c]
            p["bob"] = idle(t, c)
            if self.t_ring < t:
                p["look"] = (0, 6)       # everybody looks down at the notice after the bell
            if c != "akira" and t > self.t_push + 0.2:
                d = 1 if i < 1 else -1
                p["turn"] = 0.45 * d; p["look"] = (5 * d, 1); p["expr"] = "surprise" if t < self.t_back + 2 else "worried"
        a = poses["akira"]
        if t > self.t_grab:
            k = ease(lin(t, self.t_grab, self.t_grab + 0.5))
            a["expr"] = "determined"; a["look"] = (0, 7)
            if t < self.t_push:
                tgt = self.pen_tip(t)
                a["hr"] = lerp2(REST["r"], tgt, k)
                a["hr_shape"] = "pen"; a["hr_pen_col"] = RED
                a["hl"] = lerp2(REST["l"], (-60, -6), k)
            else:
                kp = ease(lin(t, self.t_push, self.t_push + 0.45))
                a["hr"] = lerp2((40, -20), (122, 40), kp); a["hl"] = lerp2((-60, -6), (-122, 40), kp)
                a["hr_shape"] = "fist"; a["lean"] = -0.6 * kp; a["expr"] = "determined"; a["look"] = (0, 4)
        cam = self.cam(t)
        cold = ease(lin(t, self.t_back, self.t_freeze + 1.5))

        def on_desk(cx):
            draw_desks(cx, st, t, ring=ring)
            # the moment of touch: red pen tip glints on the card while writing
            if self.t_write0 < t < self.t_write1:
                tx, ty = self.pen_tip(t)
                sparkle(cx, 772 + tx - 6, DESK_Y + ty + 26, 7, 0.7)

        def top(cx):
            if t > self.t_push:
                tension(cx, 772, DESK_Y + 120, 0.9 * pulse(t, self.t_push, self.t_freeze + 2.5), t)
                tension(cx, 690, DESK_Y + 120, 0.6 * pulse(t, self.t_push + 0.3, self.t_freeze + 2.5), t + 1)

        E.world(ctx, cam, t, poses=poses, on_desk=on_desk, top=top, plates=0.0,
                tint=(0.25, 0.55, 0.95, 0.16 * cold) if cold > 0 else None)
        if cold > 0:     # frost creeping in at the edges
            g = cairo.RadialGradient(960, 520, 520, 960, 520, 1150)
            g.add_color_stop_rgba(0, 0.7, 0.85, 1, 0); g.add_color_stop_rgba(1, 0.75, 0.9, 1, 0.38 * cold)
            ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()
        # the common condition, named one item at a time (top centre, above the heads)
        labels = [("同じ職場", self.t_same[0]), ("同じ部屋", self.t_same[1]), ("同じ一通の連絡", self.t_same[2])]
        ka = 1 - lin(t, self.t_screen - 0.4, self.t_screen)
        for j, (txt, t0) in enumerate(labels):
            k = ease_out(lin(t, t0, t0 + 0.35)) * ka
            if k > 0:
                E.chip(ctx, txt, 560 + j * 400, 262, hexc("#3d4f6e"), alpha=k, size=40, anchor="c")
        items = [("赤印の変更通知書", self.t_notice), ("白い連絡カード", self.t_card), ("合図のベル", self.t_bell)]
        kb = 1 - lin(t, self.t_bell + 1.6, self.t_bell + 1.9)
        for j, (txt, t0) in enumerate(items):
            k = ease_out(lin(t, t0, t0 + 0.35)) * kb
            if k > 0:
                E.chip(ctx, txt, 560 + j * 400, 262, [hexc("#9a3b33"), hexc("#55657f"), hexc("#8a6a1c")][j], alpha=k, size=40, anchor="c")
        kx = ease_out(lin(t, self.t_bell + 1.9, self.t_bell + 2.3)) * (1 - lin(t, self.t_ring - 0.3, self.t_ring))
        if kx > 0:
            E.chip(ctx, "4つの机に、まったく同じ3点", 960, 262, hexc("#2c3d5a"), alpha=kx, size=40, anchor="c")


SCENES_A = {"S01": S01}

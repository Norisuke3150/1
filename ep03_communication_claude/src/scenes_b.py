"""S02 (four seats introduced), S05 (Akira: the pushed card and the red wall), S06 (You vs I diagram)."""
from base3 import *

ACC = {"ryo": "丸眼鏡", "akira": "白い鉢巻", "miho": "黄色の髪留め", "takuya": "緑の帽子"}


class S02(Scene):
    sid = "S02"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_c = [T("一番左は"), T("左から二番目は"), T("三番目は"), T("そして一番右は")]
        self.t_same = T("同じ変更通知書を")
        self.sfx += [(tc + 0.15, "pop", -8) for tc in self.t_c] + [(self.t_same + 0.3, "chime_soft", -8)]

    def frame(self, ctx, t):
        E = self.E
        st = state_upto(1)
        poses = poses_default()
        act = None
        for j in range(4):
            if self.t_c[j] <= t < (self.t_c[j + 1] if j < 3 else self.t_same):
                act = j
        for i, c in enumerate(ORDER):
            p = poses[c]; p["bob"] = idle(t, c)
            signature(c, p, lin(t, self.t_c[i] + 1.0, self.t_c[i] + 3.0))
            if act is not None and act != i:
                p["turn"] = clamp((act - i) * 0.5, -1, 1); p["look"] = (clamp((act - i) * 4, -6, 6), 0)
            if c == "akira" and t < self.t_c[1]:
                p["expr"] = "determined"
            if t > self.t_same:
                p["look"] = (0, 6)
        glow = {}
        for j, c in enumerate(ORDER):
            glow[c] = pulse(t, self.t_c[j] - 0.1, (self.t_c[j + 1] if j < 3 else self.t_same) + 0.1) * 0.8
            if t > self.t_same:
                glow[c] = 0.45 * ease(lin(t, self.t_same, self.t_same + 0.8))

        def behind(cx):
            for c in ORDER:
                if glow[c] > 0:
                    radial_glow(cx, SEAT_X[c], 420, 300, COL[c], 0.32 * min(1, glow[c] * 2))

        plates = 1.0
        E.world(ctx, CAM_FULL, t, poses=poses, behind=behind, on_desk=lambda cx: draw_desks(cx, st, t), plates=0.0)
        # name plates appear one by one (names come after the shared condition and the one different move)
        ctx.save(); apply_cam(ctx, CAM_FULL)
        for j, c in enumerate(ORDER):
            k = ease_out(lin(t, self.t_c[j] + 0.3, self.t_c[j] + 0.8))
            if k > 0:
                x = SEAT_X[c]
                rrect(ctx, x - 92, DESK_Y + 62 + (1 - k) * 20, 184, 56, 14)
                fill_stroke(ctx, shade(COL[c], 0.9)[:3] + (k,), INK[:3] + (k,), 3.5)
                draw_text(ctx, CHAR[c]["name"], x, DESK_Y + 90 + (1 - k) * 20, 34, TEXT, "K", alpha=k)
                ka = pulse(t, self.t_c[j] + 0.6, (self.t_c[j + 1] if j < 3 else self.t_same) + 0.2)
                if ka > 0:
                    label_chip(ctx, ACC[c], x, 300, shade(COL[c], 0.75), alpha=min(1, ka * 3), size=30)
        ctx.restore()


# --------------------------------------------------------------------------------------------------- S05
CP_FOCUS = dict(x=1560, y=830, s=1.55)
YOU_LINES = ["あなたが連絡を忘れたせい", "いつもあなたは詰めが甘い", "絶対に確認すべきだった"]
BACK_LINES = ["そちらこそ確認しなかった", "どうせ私のせいにしたい"]


class S05(Scene):
    sid = "S05"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_notice = T("変更通知書には")
        self.t_who = T("アキラはそれを見るなり")
        self.t_q = T("「あなたが連絡")
        self.t_q2 = T("「いつもあなたは")
        self.t_q3 = T("「絶対に確認")
        self.t_push = T("アキラが赤ペンで書いた")
        self.t_want = T("アキラとしては")
        self.t_cross = T("ところが、カード")
        self.t_back = T("「いや、そちら")
        self.t_back2 = T("「どうせ私")
        self.t_stuck = T("お互いに言い訳")
        self.t_band = T("アキラは鉢巻")
        self.t_wall = self.t_cross + 2.2
        self.sfx += [(self.t_q, "stamp", -6), (self.t_q2, "stamp", -7), (self.t_q3, "stamp", -7), (self.t_push + 0.9, "thud", -4),
                     (self.t_wall, "squeeze", -6), (self.t_back, "buzz", -10), (self.t_band + 0.6, "tighten", -6)]

    def cam(self, t):
        F = focus("akira")
        H = hand_cam("akira", dx=10, dy=-40, z=2.3, sx=700, sy=560)
        return cam_path(t, [(self.t_push - 0.3, self.t_push + 0.9, H), (self.t_want + 0.6, self.t_want + 2.0, F)], start=F)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(1)
        extra = ease(lin(t, self.t_push + 0.6, self.t_push + 1.1))
        st["akira"]["push"] = 1.0
        st["akira"]["fold"] = extra
        p = default_pose(); p["bob"] = idle(t, "akira"); p["expr"] = "determined"; p["look"] = (6, 0)
        if t < self.t_who:
            p["look"] = (0, 7); p["expr"] = "neutral"
        if self.t_push - 0.2 < t < self.t_want + 1.0:
            k = ease(lin(t, self.t_push - 0.2, self.t_push + 0.5))
            p["hl"] = lerp2(REST["l"], (-122, 40), k); p["hr"] = lerp2(REST["r"], (122, 40 + 16 * extra), k)
            p["lean"] = -0.8 * extra
        else:
            p["hl"] = (-122, 30); p["hr"] = (122, 30)
        if t > self.t_band:
            signature("akira", p, lin(t, self.t_band + 0.3, self.t_band + 2.3))
            p["expr"] = "worried"
        poses = poses_default(); poses["akira"] = p
        crossed = t > self.t_cross + 0.6
        cp = dict(CP_FOCUS, mood="guard" if crossed else "neutral", arms=1.0 if crossed else 0.0,
                  lean=ease(lin(t, self.t_cross + 0.4, self.t_cross + 1.2)) * 1.2, mouth=0.6 * pulse(t, self.t_back, self.t_stuck))
        if t > self.t_back:
            cp["mood"] = "angry"

        def on_extra(cx):
            # the notice highlights the line about the schedule gap
            k = pulse(t, self.t_notice, self.t_who + 0.5)
            if k > 0:
                radial_glow(cx, 772 - 122, DESK_Y - 44, 90, RED, 0.5 * k)

        story_world(E, ctx, cam, t, "akira", poses, st, cp=cp, on_extra=on_extra)
        # the red wall between Akira's card and the counterpart (screen space, below the faces)
        kw = lin(t, self.t_wall, self.t_wall + 1.0)
        if kw > 0:
            red_wall(ctx, 1150, 1340, 862, 400, kw, t)
        # You-lines (Akira, red) and the lines that come back (counterpart, grey): middle column, never over a face
        for i, (txt, t0) in enumerate(zip(YOU_LINES, (self.t_q, self.t_q2, self.t_q3))):
            k = ease_out(lin(t, t0, t0 + 0.3)) * (1 - lin(t, self.t_push - 0.3, self.t_push))
            if k > 0:
                label_chip(ctx, "「" + txt + "」", 1130, 200 + i * 86, RED, alpha=k, size=32)
        for i, (txt, t0) in enumerate(zip(BACK_LINES, (self.t_back, self.t_back2))):
            k = ease_out(lin(t, t0, t0 + 0.3)) * (1 - lin(t, self.t_band, self.t_band + 0.4))
            if k > 0:
                label_chip(ctx, "「" + txt + "」", 1160, 150 + i * 76, hexc("#55607a"), alpha=k, size=30)
        ks = ease_out(lin(t, self.t_stuck + 1.0, self.t_stuck + 1.5)) * (1 - lin(t, self.t_band, self.t_band + 0.4))
        if ks > 0:
            label_chip(ctx, "相談は一歩も進まない", 1160, 310, hexc("#3d4f6e"), alpha=ks, size=30)


# --------------------------------------------------------------------------------------------------- S06
class S06(DiagramScene):
    sid = "S06"
    cid = "akira"
    title = "「あなた」主語と「私」主語 ― 防衛の壁ができる仕組み"
    anchor_from = "アキラが突き出した"
    anchor_back = "ここでアキラの席"
    prop_world = (772 - 94, DESK_Y + 76 - 120, 772 + 94, DESK_Y + 76)

    def __init__(self, E):
        self.prop_cam = (2.6, 772, DESK_Y + 20, 960, 520)
        super().__init__(E)
        T = self.T
        self.t_cols = T("職場での対人")
        self.t_words = T("たとえ内容が")
        self.t_def = T("すると相手は防衛")
        self.t_gott = T("関係性心理学者")
        self.t_mind = T("さらに防衛的に")
        self.t_one = T("ゴットマン博士は、こうした")
        self.t_ack = T("さらに、自分の言葉")
        self.t_i = T("「私は今、作業")
        self.t_aside = self.T("仕組みを知ったアキラ") + 0.6
        self.t_write = self.T("自分の手元に")
        self.sfx += [(self.t_def + 0.3, "squeeze", -8), (self.t_mind + 0.3, "question", -9), (self.t_i + 0.2, "chime_soft", -8),
                     (self.t_aside, "paper", -6), (self.t_write, "write", -6), (self.t_write + 1.3, "write", -7)]

    def after_cam(self):
        return (2.0, 772, 610, 760, 520)

    def draw_story(self, ctx, t, cam):
        st = state_upto(1)
        st["akira"]["fold"] = 1.0
        ka = ease(lin(t, self.t_aside, self.t_aside + 0.8))
        kw = lin(t, self.t_write, self.t_write + 3.6)
        st["akira"].update(push=1 - ka, aside=ka, i_memo=ease_out(lin(t, self.t_write - 0.4, self.t_write)), i_write=kw)
        p = default_pose(); p["bob"] = idle(t, "akira")
        p["expr"] = "determined" if t < self.t_from else ("puzzled" if t < self.t_aside else "calm")
        p["look"] = (0, 6) if t > self.t_close else (6, 0)
        p["hl"] = (-122, 30); p["hr"] = (122, 30)
        if t > self.t_close:
            p["hl"] = lerp2((-122, 30), (-150, 0), ka)
            kk = ease(lin(t, self.t_aside - 0.5, self.t_aside))
            p["hr"] = lerp2((122, 30), (130, -30), kk) if t < self.t_aside + 0.9 else (60, -20)
            if t > self.t_write - 0.4:
                # blue pen writes the I-message; wrist follows the line being written
                n = len(AKIRA_I.replace("\n", "")); ln = AKIRA_I.split("\n")
                pos = kw * n; li = 0 if pos < len(ln[0]) else 1
                fr = (pos if li == 0 else pos - len(ln[0])) / len(ln[li])
                p["hr"] = (-100 + 150 * fr + 14, -62 + li * 19 - 20) if kw < 1 else (90, -10)
                p["hr_shape"] = "pen"; p["hr_pen_col"] = BLUE_PEN
        poses = poses_default(); poses["akira"] = p
        guard = 1 - ease(lin(t, self.t_write + 3.0, self.t_write + 4.0))
        cp = dict(CP_FOCUS, mood="guard" if guard > 0.5 else "calm", arms=1.0 if guard > 0.5 else 0.0, lean=1.2 * guard,
                  alpha=1 - lin(t, self.t_from, self.t_from + 0.6) + lin(t, self.t_close + 0.9, self.t_close + 1.6))
        story_world(self.E, ctx, cam, t, "akira", poses, st, cp=cp)
        kw_ = (1 - lin(t, self.t_from, self.t_from + 0.6)) + lin(t, self.t_close + 0.9, self.t_close + 1.6) * guard
        if kw_ > 0:
            red_wall(ctx, 1150, 1340, 862, 400 * (0.3 + 0.7 * guard), min(1, kw_), t)

    def diagram(self, ctx, t):
        X0, X1 = 110, 1810
        rb = self.sc["research_box"]
        research_box(ctx, X0, 172, X1 - X0, rb, alpha=ease_out(lin(t, self.t_open + 0.5, self.t_open + 1.0)), size=21)
        # two columns: You vs I
        y0, h = 322, 262
        cw = (X1 - X0 - 60) / 2
        kc = ease_out(lin(t, self.t_cols, self.t_cols + 0.5))
        if kc > 0:
            box(ctx, X0, y0, cw, h, RED, kc)
            draw_text(ctx, "「あなた」が主語（You）", X0 + cw / 2, y0 + 38, 38, TEXT, "K", alpha=kc)
            box(ctx, X0 + cw + 60, y0, cw, h, BLUE_PEN, kc)
            draw_text(ctx, "「私」が主語（I）", X0 + cw * 1.5 + 60, y0 + 38, 38, TEXT, "K", alpha=kc)
            draw_text(ctx, "vs", X0 + cw + 30, y0 + h / 2, 34, TEXT, "K", alpha=kc)
        kw = ease_out(lin(t, self.t_cols + 1.5, self.t_cols + 2.0))
        if kw > 0:
            text_lines(ctx, "「あなたが仕事をしなかった」\n「いつもあなたはそうだ」", X0 + cw / 2, y0 + 100, 32, hexc("#ffd2cc"), alpha=kw)
        kx = ease_out(lin(t, self.t_words, self.t_words + 0.4))
        if kx > 0:
            for i, wd in enumerate(["いつも", "絶対に", "すべきだ"]):
                label_chip(ctx, wd, X0 + 120 + i * 170, y0 + 222, RED, alpha=kx, size=28)
            draw_text(ctx, "→「攻撃された」合図", X0 + 560, y0 + 222, 26, hexc("#ffd2cc"), "K", anchor="l", alpha=kx)
        ki = ease_out(lin(t, self.t_i, self.t_i + 0.5))
        if kc > 0:
            if ki <= 0:
                draw_text(ctx, "（このあと書き直す）", X0 + cw * 1.5 + 60, y0 + h / 2 + 20, 28, MUTED, "B", alpha=kc * 0.7)
            else:
                text_lines(ctx, "「私は今、作業を進めるために\n　もう少し詳しい確認が必要です」", X0 + cw * 1.5 + 60, y0 + 100, 32,
                           hexc("#d6e6ff"), alpha=ki)
                draw_text(ctx, "→ 自分の意図だけを語る＝受け止めやすい", X0 + cw * 1.5 + 60, y0 + 222, 26,
                          hexc("#d6e6ff"), "K", alpha=ki)
        # bottom: the defensive chain (Gottman) and the way out
        yb, hb = 600, 240
        chain = [("防衛", "言い訳・責任転嫁", self.t_def, WARN),
                 ("負の読心", "「どうせ私を責めたいだけ」", self.t_mind, WARN),
                 ("1つの困りごとに絞る", "人格・過去の癖・皮肉は\nまとめて責めない", self.t_one, COL["miho"]),
                 ("承認", "非は認めて謝り\n相手の視点に理解を示す", self.t_ack, COL["miho"])]
        kg = ease_out(lin(t, self.t_gott, self.t_gott + 0.4))
        if kg > 0:
            draw_text(ctx, "ゴットマン博士：対話を壊す反応と、壁を崩す手順", X0 + 6, yb + 4, 26, MUTED, "K", anchor="l", alpha=kg)
        bw = (X1 - X0 - 3 * 50) / 4
        for i, (head, body, t0, col) in enumerate(chain):
            k = ease_out(lin(t, t0, t0 + 0.4))
            if k <= 0:
                continue
            bx = X0 + i * (bw + 50)
            box(ctx, bx, yb + 30, bw, hb - 30, col, k)
            draw_text(ctx, head, bx + bw / 2, yb + 78, 36, TEXT, "K", alpha=k)
            text_lines(ctx, body, bx + bw / 2, yb + 138, 26, MUTED, "B", alpha=k, gap=12)
            if i in (0, 2):
                pass
            if i == 1 or i == 3:
                pass
            if i < 3:
                ka = ease_out(lin(t, chain[i + 1][2], chain[i + 1][2] + 0.4))
                if ka > 0:
                    arrow(ctx, bx + bw + 6, yb + 30 + (hb - 30) / 2, bx + bw + 44, yb + 30 + (hb - 30) / 2,
                          WARN if i == 0 else (TEXT if i == 1 else COL["miho"]), ka)


SCENES_B = {"S02": S02, "S05": S05, "S06": S06}

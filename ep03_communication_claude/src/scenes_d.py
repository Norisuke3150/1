"""S12: diagram that grows out of Miho's summary card (75% / 45% listening) and returns to it."""
from base3 import *

GREEN_OK = hexc("#2f9a5e")
SEG = [("聞く", 45, hexc("#4fa37a")), ("話す", 30, hexc("#3f7fc4")), ("読む", 16, hexc("#8a6fc4")), ("書く", 9, hexc("#c47a3f"))]


class S12(Scene):
    sid = "S12"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_from = T("ミホの要約カードから")
        self.t_open = self.t_from + 1.5
        self.t_day = T("対人スキルの教材によれば")
        self.t_75 = T("七十五パーセント")
        self.t_band = T("そして、その内訳")
        self.t_seg = {"書く": T("書くこと"), "読む": T("読むこと"), "話す": T("話すこと"), "聞く": T("聞くこと")}
        self.t_half = T("つまり、やり取り")
        self.t_but = T("ところが、多くの")
        self.t_rhet = T("レトリカル")
        self.t_ury = T("交渉学の専門家")
        self.t_tips = T("実際、対人")
        self.t_tip = [T("周囲の邪魔"), T("自分の判断"), T("腕を組まず")]
        self.t_eff0 = T("そしてユーリーは")
        self.t_eff = [T("相手の立場をより"), T("信頼とつながり"), T("相手もこちらの")]
        self.t_heard = T("相手は「自分の話")
        self.t_close = T("ミホが最後に")
        self.t_back = T("ミホの席に戻って")
        self.t_done = T("確認を終えた")
        self.t_check = T("チェックを入れ")
        self.sfx += [(self.t_from + 0.3, "whoosh", -8), (self.t_open, "pop", -8), (self.t_75 + 0.2, "draw_down", -8)]
        self.sfx += [(v + 0.1, "pop", -9) for v in self.t_seg.values()]
        self.sfx += [(self.t_half + 0.2, "chime_soft", -8), (self.t_close + 0.1, "whoosh_low", -8),
                     (self.t_done + 1.2, "card", -8), (self.t_check, "ding", -6)]

    # ---------------------------------------------------------------- camera / world
    def cams(self):
        F = focus("miho")
        CARD = hand_cam("miho", dx=-8, dy=-44, z=3.0, sx=960, sy=520)
        DESK = (2.05, 1168, 600, 760, 520)
        return F, CARD, DESK

    def cam(self, t):
        F, CARD, DESK = self.cams()
        return cam_path(t, [(self.t_from, self.t_from + 1.5, CARD),
                            (self.t_close + 0.9, self.t_close + 2.4, F),
                            (self.t_done, self.t_done + 1.4, DESK)], start=F)

    def card_rect(self, cam):
        x0, y0 = world_to_screen(cam, 1168 - 8 - 66, DESK_Y + 12 - 86)
        x1, y1 = world_to_screen(cam, 1168 - 8 + 66, DESK_Y + 12)
        return (x0, y0, x1 - x0, y1 - y0)

    def panel_k(self, t):
        return lin(t, self.t_open, self.t_open + 0.7) * (1 - lin(t, self.t_close + 0.1, self.t_close + 0.8))

    def cite_alpha(self, t):
        return self.panel_k(t)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(3)
        st["miho"].update(pen_down=1.0, summary=1.0, check=clamp((t - self.t_check) / 0.6), card=0.0, bell=0.0)
        holding = self.t_done + 1.0 < t < self.t_check + 1.5
        if holding:
            st["miho"]["pen_down"] = 0.0
        p = default_pose(); p["bob"] = idle(t, "miho"); p["expr"] = "calm"; p["look"] = (6, 0)
        p["hl"] = (-132, -4); p["hr"] = (112, -2)      # hands clear of the summary card
        if t < self.t_from + 0.8 or self.t_close + 0.9 < t < self.t_done:
            # listening: open hands, nodding
            p["hl"] = (-122, -52); p["hl_shape"] = "open"; p["hr"] = (122, -52); p["hr_shape"] = "open"
            p["head_dy"] = 3 * math.sin(t * 2.4)
            if t > self.t_close:
                p["expr"] = "happy"
        if t > self.t_done:
            p["look"] = (0, 6)
            if holding:
                k = ease(lin(t, self.t_done + 1.0, self.t_done + 1.6))
                tgt = (24, -40) if t < self.t_check else lerp2((24, -40), (40, -50), lin(t, self.t_check, self.t_check + 0.6))
                back = ease(lin(t, self.t_check + 0.7, self.t_check + 1.5))
                p["hr"] = lerp2(lerp2((112, -2), tgt, k), (112, -2), back); p["hr_shape"] = "pen"; p["hr_pen_col"] = hexc("#5a6a84")
        poses = poses_default(); poses["miho"] = p
        mood = "relieved"
        cp = dict(mood=mood, lean=0.2 * math.sin(t * 2.4) if t > self.t_close + 0.9 else 0.0,
                  alpha=1 - lin(t, self.t_from, self.t_from + 0.6) + lin(t, self.t_close + 0.9, self.t_close + 1.6))

        def note(cx):
            kk = lin(t, self.t_done + 1.6, self.t_check - 0.1)
            if kk > 0:
                memo_card(cx, 1168 + 196, DESK_Y + 10, "相手の意図：\n優先順位の調整", col=hexc("#eaf7ef"), txt_col=NAVY_TXT,
                          w=150, h=70, size=14, k_write=kk, rot=0.03)

        story_world(E, ctx, cam, t, "miho", poses, st, cp=cp, on_extra=note)
        # result beat: a soft green glow when the check lands (no new text)
        g = pulse(t, self.t_check + 0.3, self.dur + 2)
        if g > 0:
            radial_glow(ctx, *world_to_screen(cam, 1160, DESK_Y - 30), 360, GREEN_OK, 0.25 * min(1, g * 2))

        k = self.panel_k(t)
        if k > 0:
            ctx.set_source_rgba(0.03, 0.05, 0.09, 0.55 * k); ctx.rectangle(0, 0, W, H); ctx.fill()
            src = self.card_rect(cam)
            full_panel(ctx, "1日の約75%はやり取り ―「聞く」が45%", COL["miho"], k=k, src=src)
            if k > 0.85:
                ctx.save(); ctx.push_group()
                self.diagram(ctx, t)
                ctx.pop_group_to_source(); ctx.paint_with_alpha(lin(k, 0.85, 1.0)); ctx.restore()

    # ---------------------------------------------------------------- the diagram
    def diagram(self, ctx, t):
        X0, X1 = 110, 1810
        # row A: 1 day, 75 % communication
        ka = ease_out(lin(t, self.t_open + 0.6, self.t_open + 1.1))
        if ka > 0:
            draw_text(ctx, "1日の時間", X0, 232, 32, TEXT, "K", anchor="l", alpha=ka)
            bx0, bx1, y0, h = 300, 1500, 207, 50
            rrect(ctx, bx0, y0, bx1 - bx0, h, 12); ctx.set_source_rgba(0.22, 0.28, 0.38, ka); ctx.fill()
            k75 = ease(lin(t, self.t_75, self.t_75 + 1.0))
            if k75 > 0:
                rrect(ctx, bx0, y0, (bx1 - bx0) * 0.75 * k75, h, 12); ctx.set_source_rgba(*ACC_DATA[:3], 0.95); ctx.fill()
                draw_text(ctx, "やり取り 約75%", bx0 + 24, y0 + h / 2, 30, hexc("#0e1522"), "K", anchor="l", alpha=lin(k75, 0.5, 1))
                draw_text(ctx, "その他", bx0 + (bx1 - bx0) * 0.875, y0 + h / 2, 24, MUTED, "B", alpha=lin(k75, 0.7, 1))
            draw_text(ctx, "100% ＝ 1日", 1530, 232, 26, MUTED, "B", anchor="l", alpha=ka)
        # row B: 100 % breakdown
        kb = ease_out(lin(t, self.t_open + 0.9, self.t_open + 1.4))
        if kb > 0:
            draw_text(ctx, "やり取りの内訳（100%として分けた構成比）", X0, 296, 26, MUTED, "B", anchor="l", alpha=kb)
            y0, h = 318, 112
            rrect(ctx, X0, y0, X1 - X0, h, 14); ctx.set_source_rgba(0.18, 0.23, 0.32, kb); ctx.fill()
            x = X0
            half = pulse(t, self.t_half, self.t_close)
            for name, pct, col in SEG:
                w = (X1 - X0) * pct / 100
                ks = ease_out(lin(t, self.t_seg[name], self.t_seg[name] + 0.45))
                if ks > 0:
                    dim = 0.45 if (half > 0 and name != "聞く") else 1.0
                    ctx.save(); ctx.rectangle(x, y0, w * ks, h); ctx.clip()
                    rrect(ctx, X0, y0, X1 - X0, h, 14); ctx.set_source_rgba(*col[:3], dim); ctx.fill()
                    ctx.restore()
                    line(ctx, [(x, y0), (x, y0 + h)], PANEL, 4)
                    big = 48 if pct >= 30 else (38 if pct >= 16 else 30)
                    if pct >= 16:
                        draw_text(ctx, f"{name} {pct}%", x + w / 2, y0 + h / 2, big, TEXT, "K", alpha=ks * (0.55 + 0.45 * dim),
                                  stroke=4, stroke_col=shade(col, 0.45))
                    else:
                        draw_text(ctx, name, x + w / 2, y0 + h / 2 - 18, big, TEXT, "K", alpha=ks, stroke=4, stroke_col=shade(col, 0.45))
                        draw_text(ctx, f"{pct}%", x + w / 2, y0 + h / 2 + 20, big, TEXT, "K", alpha=ks, stroke=4, stroke_col=shade(col, 0.45))
                x += w
            if half > 0:
                w = (X1 - X0) * 0.45
                rrect(ctx, X0 - 4, y0 - 4, w + 8, h + 8, 16)
                ctx.set_source_rgba(1, 0.92, 0.5, 0.95 * min(1, half * 3)); ctx.set_line_width(6); ctx.stroke()
            research_box(ctx, X0, 446, X1 - X0, self.sc["research_box"], alpha=kb, size=22)
        # lower area (y 600..850): one idea at a time
        L = (X0, 604, X1 - X0, 240)
        k1 = panel_in(t, self.t_but, self.t_ury, 0.4)
        k2 = panel_in(t, self.t_ury, self.t_tips, 0.4)
        k3 = panel_in(t, self.t_tips, self.t_eff0, 0.4)
        k4 = panel_in(t, self.t_eff0, self.t_close + 0.2, 0.4)
        if k1 > 0:
            self.contrast(ctx, L, t, k1)
        if k2 > 0:
            self.quote(ctx, L, k2)
        if k3 > 0:
            self.three(ctx, L, t, k3, "効果的な傾聴の3つのコツ（教材）",
                       ["周囲の邪魔を消して\n集中する", "判断をいったん保留し\n相手の立場に立つ", "腕を組まず\n開いた姿勢で頷く"],
                       self.t_tip, hexc("#3f7fc4"))
        if k4 > 0:
            self.three(ctx, L, t, k4, "深い傾聴の3つの利点（ユーリー）",
                       ["相手の立場を\nより深く理解できる", "信頼とつながりが\n深まる", "相手もこちらを聴き\n合意に近づく"],
                       self.t_eff, GREEN_OK, hl=pulse(t, self.t_heard, self.t_close + 1))

    def contrast(self, ctx, L, t, k):
        x, y, w, h = L
        cw = (w - 40) / 2
        boxes = [(x, "反論を待つ聴き方", "「次は何を言い返そう…」\n頭の中で反論を準備する", WARN, self.t_but),
                 (x + cw + 40, "レトリカル・リスニング", "黙って順番を待つのではなく\n心を開いて相手を受け止める", COL["miho"], self.t_rhet)]
        for bx, title, body, col, t0 in boxes:
            kk = ease_out(lin(t, t0, t0 + 0.4)) * k
            if kk <= 0:
                continue
            rrect(ctx, bx, y, cw, h, 18); ctx.set_source_rgba(*shade(col, 0.35)[:3], 0.9 * kk); ctx.fill_preserve()
            ctx.set_source_rgba(*col[:3], kk); ctx.set_line_width(4); ctx.stroke()
            draw_text(ctx, title, bx + cw / 2, y + 46, 38, TEXT, "K", alpha=kk)
            for i, l in enumerate(body.split("\n")):
                draw_text(ctx, l, bx + cw / 2, y + 120 + i * 50, 32, MUTED, "B", alpha=kk)
        kv = ease_out(lin(t, self.t_rhet, self.t_rhet + 0.4)) * k
        if kv > 0:
            draw_text(ctx, "vs", x + w / 2, y + h / 2, 34, TEXT, "K", alpha=kv)

    def quote(self, ctx, L, k):
        x, y, w, h = L
        rrect(ctx, x, y, w, h, 18); ctx.set_source_rgba(0.13, 0.2, 0.17, 0.95 * k); ctx.fill_preserve()
        ctx.set_source_rgba(*COL["miho"][:3], k); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, "交渉学の専門家 ウィリアム・ユーリー", x + 40, y + 42, 28, MUTED, "K", anchor="l", alpha=k)
        draw_text(ctx, "「相手の視点の枠組みから聴き、", x + 80, y + 112, 46, TEXT, "K", anchor="l", alpha=k)
        draw_text(ctx, "　言葉の背後にある感情やニーズを聴く」", x + 80, y + 182, 46, TEXT, "K", anchor="l", alpha=k)

    def three(self, ctx, L, t, k, title, items, times, col, hl=0.0):
        x, y, w, h = L
        draw_text(ctx, title, x + 10, y + 18, 28, MUTED, "K", anchor="l", alpha=k)
        cw = (w - 2 * 30) / 3
        for i, (txt, t0) in enumerate(zip(items, times)):
            kk = ease_out(lin(t, t0, t0 + 0.4)) * k
            if kk <= 0:
                continue
            bx = x + i * (cw + 30); by = y + 46
            lit = 1.0 if (hl > 0 and i == 2) else 0.0
            rrect(ctx, bx, by, cw, h - 46, 18)
            ctx.set_source_rgba(*shade(col, 0.4 + 0.25 * lit)[:3], 0.92 * kk); ctx.fill_preserve()
            ctx.set_source_rgba(*(hexc("#ffe27a") if lit else col)[:3], kk); ctx.set_line_width(5 if lit else 3); ctx.stroke()
            circle(ctx, bx + 44, by + 44, 26); ctx.set_source_rgba(*col[:3], kk); ctx.fill()
            draw_text(ctx, "①②③"[i], bx + 44, by + 45, 34, TEXT, "K", alpha=kk)
            for j, l in enumerate(txt.split("\n")):
                draw_text(ctx, l, bx + cw / 2 + 26, by + 64 + j * 52, 36, TEXT, "K", alpha=kk)


SCENES_D = {"S12": S12}


# --------------------------------------------------------------------------------------------------- S11
class S11(Scene):
    sid = "S11"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_miho = T("変更通知書を見たミホは") - 1.0
        self.t_clip = T("黄色の髪留め")
        self.t_pen = T("ミホはまず")
        self.t_open = T("そして、腕を組んだり")
        self.t_talk = T("相手が「実は")
        self.t_nod = T("ミホは途中で")
        self.t_end = T("相手が話し終えた")
        self.t_take = T("ペンを手に取る")
        self.t_write = T("「つまり、昨日")
        self.t_care = T("「それは大変")
        self.t_ease = T("その瞬間、それまで")
        self.t_yes = T("「そう、まさに")
        self.t_drop = self.t_pen + 1.6
        self.sfx += [(1.0, "chime_soft", -10), (self.t_clip + 0.4, "tighten", -10), (self.t_drop + 0.6, "clink", -6),
                     (self.t_talk, "soft_pop", -10), (self.t_write, "write", -7), (self.t_write + 1.3, "write", -8),
                     (self.t_write + 2.6, "write", -8), (self.t_ease + 0.2, "sparkle", -8), (self.t_yes, "chime_soft", -8)]

    def cam(self, t):
        F = focus("miho")
        H = (2.4, 1168 + 40, DESK_Y - 40, 960, 470)
        C = (2.5, 1160, DESK_Y - 44, 960, 480)
        return cam_path(t, [(self.t_miho, self.t_miho + 1.8, F),
                            (self.t_pen - 0.2, self.t_pen + 1.2, H), (self.t_open - 0.3, self.t_open + 1.2, F),
                            (self.t_take, self.t_take + 1.4, C), (self.t_care - 0.6, self.t_care + 0.8, F)], start=CAM_FULL)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(3)
        down = t > self.t_drop + 0.5 and not (self.t_take + 0.6 < t)
        wk = lin(t, self.t_write, self.t_write + 6.0)
        st["miho"].update(pen_down=1.0 if down else 0.0, summary=wk if wk > 0 else 0.0, card=1.0 if wk <= 0 else 0.0, bell=0.0)
        p = default_pose(); p["bob"] = idle(t, "miho"); p["expr"] = "calm"; p["look"] = (0, 6)
        signature("miho", p, lin(t, self.t_clip + 0.2, self.t_clip + 2.2))
        if t < self.t_drop + 0.5:
            if t > self.t_clip + 2.2 or t < self.t_clip:
                k = ease(lin(t, self.t_pen + 0.4, self.t_drop + 0.4))
                p["hr"] = lerp2((40, -40), (150, -26), k); p["hr_shape"] = "pen"; p["hr_pen_col"] = hexc("#5a6a84")
        elif t < self.t_take + 0.6:
            ko = ease(lin(t, self.t_open, self.t_open + 1.0))
            p["hl"] = lerp2(REST["l"], (-122, -52), ko); p["hr"] = lerp2((150, -14), (122, -52), ko)
            if ko > 0.5:
                p["hl_shape"] = p["hr_shape"] = "open"
                p["look"] = (6, 0); p["turn"] = -0.15
            if self.t_nod < t < self.t_end + 1:
                p["head_dy"] = 4 * max(0, math.sin((t - self.t_nod) * 3.2))
        else:
            k = ease(lin(t, self.t_take + 0.6, self.t_take + 1.4))
            if 0 < wk < 1:
                lines = MIHO_SUM.split("\n"); n = sum(len(l) for l in lines); pos = wk * n; li = 0
                while li < 2 and pos > len(lines[li]):
                    pos -= len(lines[li]); li += 1
                fr = pos / len(lines[li])
                tgt = (-62 + 120 * fr * 1.05, -46 + (li - 1) * 20 - 6)
            else:
                tgt = (120, -14)
            p["hr"] = lerp2((150, -14), tgt, k); p["hr_shape"] = "pen"; p["hr_pen_col"] = hexc("#5a6a84")
            p["hl"] = (-128, -4)
            if t > self.t_care - 0.6:
                p["look"] = (6, 0); p["expr"] = "happy" if t > self.t_ease else "calm"
        poses = poses_default(); poses["miho"] = p
        relieved = t > self.t_ease + 0.3
        cp = dict(mood="relieved" if relieved else ("neutral" if t > self.t_talk else "guard"),
                  mouth=0.6 * abs(math.sin(t * 7)) * (pulse(t, self.t_talk, self.t_nod + 4) + pulse(t, self.t_yes, self.t_yes + 2.5)),
                  alpha=lin(t, self.t_miho + 0.8, self.t_miho + 1.6))
        tens = (1 - ease(lin(t, self.t_ease, self.t_ease + 0.8))) * lin(t, self.t_miho + 1.0, self.t_miho + 1.6)

        def on_extra(cx):
            pass

        if cam[0] < 1.2:     # opening wide: what changed since the last wide (Ryo's desk)
            E.world(ctx, cam, t, poses=poses, on_desk=lambda cx: draw_desks(cx, st, t), plates=1.0)
        else:
            story_world(E, ctx, cam, t, "miho", poses, st, cp=cp)
        kc = ease_out(lin(t, 0.8, 1.2)) * (1 - lin(t, self.t_miho, self.t_miho + 0.4))
        if kc > 0:
            label_chip(ctx, "リョウの机：スマホは伏せて、対面メモへ", 960, 262, shade(COL["ryo"], 0.7), alpha=kc, size=32)
        if cam == focus("miho") or (cam[0] > 1.5 and abs(cam[3] - 620) < 1):
            if tens > 0:
                tension(ctx, 1400, 330, tens, t); tension(ctx, 1720, 360, tens * 0.8, t + 1)
            kb = ease_out(lin(t, self.t_talk, self.t_talk + 0.3)) * (1 - lin(t, self.t_end, self.t_end + 0.4))
            if kb > 0:
                bubble(ctx, "実は昨日、別の作業が\n急に重なっていて……", 1250, 70, 560, alpha=kb, size=32, tail=(1500, 260))
            km = ease_out(lin(t, self.t_care, self.t_care + 0.3)) * (1 - lin(t, self.t_ease + 1.5, self.t_ease + 1.9))
            if km > 0:
                bubble(ctx, "それは大変でしたね", 820, 120, 400, alpha=km, size=32, tail=(760, 290), col=hexc("#eaf7ef"))
            ky = ease_out(lin(t, self.t_yes, self.t_yes + 0.3))
            if ky > 0:
                bubble(ctx, "そう、まさにそれを\n伝えたかったんです", 1250, 70, 560, alpha=ky, size=32, tail=(1500, 260), col=hexc("#fff8d6"))


SCENES_D["S11"] = S11

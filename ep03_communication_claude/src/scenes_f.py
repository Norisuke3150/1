"""S14 (Takuya: pause plate, leaving the seat, the 4-box sheet), S15 (5-20 min time-out + SBAR)."""
from base3 import *

TX = SEAT_X["takuya"]
SBAR_CHIP = ["状況：いま起きていること", "背景：そこに至る理由", "見立て：私の考え", "提案：こうしませんか"]


def sheet_tip(fill):
    """wrist target while writing box int(fill) of the sheet (seat-relative)."""
    i = min(3, int(fill)); fr = fill - i
    cx = 58 - 76 * 0.9 / 2 + (i % 2) * 76 * 0.9 + 76 * 0.9 * 0.5 * fr
    cy = 14 - 112 * 0.9 + 6 + (i // 2) * 50 * 0.9 + 30
    return (cx + 12, cy - 24)


def desk_extension(ctx, cam):
    """The room ends right of Takuya: continue the desk under the counterpart so they do not float in the dark."""
    x0, y0 = world_to_screen(cam, 1800, DESK_Y)
    if x0 >= W:
        return
    ctx.save()
    g = cairo.LinearGradient(0, y0, 0, H)
    g.add_color_stop_rgba(0, *shade(WOOD, 0.85)); g.add_color_stop_rgba(1, *shade(WOOD_DARK, 0.8))
    ctx.rectangle(x0, y0 + 4, W - x0, H - y0); ctx.set_source(g); ctx.fill()
    ctx.rectangle(x0, y0 - 8, W - x0, 14); ctx.set_source_rgba(*WOOD_TOP); ctx.fill()
    ctx.restore()


class S14(Scene):
    sid = "S14"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_tak = T("実はタクヤの机") - 1.2
        self.t_note = T("実はタクヤの机")
        self.t_loud = T("さらに、向かい")
        self.t_brim = T("その瞬間、タクヤ")
        self.t_plate = T("自分の机の上")
        self.t_flip = self.t_plate + 1.6
        self.t_text = T("そこには「少し")
        self.t_away = T("深呼吸") + 0.2
        self.t_back = T("数分後に落ち着いた") + 0.8
        self.t_later = T("数分後に落ち着いた")
        self.t_sheet = T("そして、机に広げた")
        self.t_box = [T("「いま起きている"), T("「その背景"), T("「私の見立て"), T("「そして、こうしませんか")]
        self.t_show = T("相手に見せると")
        self.t_peek = T("静かにペンを置いて")
        self.sfx += [(1.0, "chime_soft", -10), (self.t_loud, "buzz", -10), (self.t_brim + 0.4, "tighten", -9),
                     (self.t_flip, "card", -6), (self.t_away, "whoosh", -9), (self.t_back + 0.8, "whoosh", -10),
                     (self.t_sheet + 0.6, "paper", -7)] + [(tb, "write", -7) for tb in self.t_box] + [(self.t_show + 0.4, "paper", -7)]

    def cam(self, t):
        F = focus("takuya")
        P = (2.5, TX - 60, DESK_Y - 40, 960, 470)
        S = (2.5, TX + 58, DESK_Y - 50, 960, 470)
        return cam_path(t, [(self.t_tak, self.t_tak + 1.8, F),
                            (self.t_plate - 0.2, self.t_plate + 1.2, P), (self.t_text + 3.0, self.t_text + 4.2, F),
                            (self.t_sheet + 0.4, self.t_sheet + 1.8, S), (self.t_box[3] + 2.6, self.t_box[3] + 3.8, F)], start=CAM_FULL)

    def fill(self, t):
        return sum(clamp((t - tb) / 1.5) for tb in self.t_box)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(4)
        fl = self.fill(t)
        sheet = ease_out(lin(t, self.t_sheet + 0.5, self.t_sheet + 1.0))
        st["takuya"].update(plate=1.0, plate_flip=ease(lin(t, self.t_flip, self.t_flip + 0.7)), sheet=sheet, fill=fl,
                            card=1 - sheet, offer=lin(t, self.t_show, self.t_show + 0.9))
        p = default_pose(); p["bob"] = idle(t, "takuya"); p["look"] = (6, 0)
        p["expr"] = "neutral" if t < self.t_loud else ("worried" if t < self.t_brim else "calm")
        if t < self.t_loud:
            p["look"] = (0, 6)
        signature("takuya", p, lin(t, self.t_brim + 0.1, self.t_brim + 2.1))
        if self.t_plate < t < self.t_flip + 1.0:
            k = ease(lin(t, self.t_plate, self.t_plate + 0.8)) * (1 - ease(lin(t, self.t_flip + 0.7, self.t_flip + 1.0)))
            p["hl"] = lerp2(REST["l"], (-70, -60), k); p["look"] = (-2, 7)
        xoff, yoff = {}, {}
        if self.t_away - 1.2 < t < self.t_back + 1.6:
            breath = pulse(t, self.t_away - 1.6, self.t_away - 0.2)
            p["head_dy"] = -6 * breath; p["expr"] = "calm"
            up = ease(lin(t, self.t_away - 0.2, self.t_away + 0.4)) * (1 - ease(lin(t, self.t_back + 1.0, self.t_back + 1.6)))
            go = ease(lin(t, self.t_away + 0.4, self.t_away + 1.4)) * (1 - ease(lin(t, self.t_back, self.t_back + 1.0)))
            yoff["takuya"] = -70 * up
            xoff["takuya"] = 900 * go
            if up > 0.3:
                p["hl"] = (-60, 40); p["hr"] = (60, 40)
        if self.t_sheet + 1.0 < t < self.t_box[3] + 2.0:
            p["hr"] = sheet_tip(min(3.99, fl)); p["hr_shape"] = "pen"; p["hr_pen_col"] = hexc("#2f4f8a"); p["look"] = (0, 7)
        if t > self.t_show:
            p["hr"] = lerp2((60, -20), (100, 34), ease(lin(t, self.t_show, self.t_show + 0.9)))
            p["look"] = (6, 0); p["expr"] = "happy"
        poses = poses_default(); poses["takuya"] = p
        calm = ease(lin(t, self.t_show + 0.5, self.t_show + 1.5))
        angry = lin(t, self.t_loud, self.t_loud + 0.5) * (1 - calm)
        cp = dict(mood="angry" if angry > 0.5 else ("calm" if calm > 0.5 else "guard"), mouth_open=angry * abs(math.sin(t * 8)) * 0.8,
                  lean=-0.6 * ease(lin(t, self.t_peek, self.t_peek + 1.0)), alpha=lin(t, self.t_tak + 0.8, self.t_tak + 1.6))

        def on_extra(cx):
            k = pulse(t, self.t_note, self.t_loud + 0.4)
            if k > 0:
                radial_glow(cx, TX - 122, DESK_Y - 44, 90, RED, 0.5 * k)

        if cam[0] < 1.2:
            E.world(ctx, cam, t, poses=poses, on_desk=lambda cx: draw_desks(cx, st, t), plates=1.0)
        else:
            seats = [c for c in ORDER if c == "takuya" or world_to_screen(cam, SEAT_X[c], 0)[0] < 1180]
            hide = tuple(c for c in ORDER if c not in seats)

            def on_desk(cx):
                draw_desks(cx, st, t, hide=hide); on_extra(cx)
            E.world(ctx, cam, t, poses=poses, seats=seats, on_desk=on_desk, plates=0.0, xoff=xoff, yoff=yoff)
            desk_extension(ctx, cam)
            counterpart(ctx, 1560, 830, s=1.55, t=t, **cp)
            if angry > 0.05 and cam[3] == 620:
                tension(ctx, 1400, 330, angry, t); tension(ctx, 1720, 360, angry * 0.8, t + 1)
        kc = ease_out(lin(t, 0.8, 1.2)) * (1 - lin(t, self.t_tak, self.t_tak + 0.4))
        if kc > 0:
            label_chip(ctx, "ミホの机：要約カードにチェック", 960, 262, shade(COL["miho"], 0.7), alpha=kc, size=32)
        # the plate's message, named once in the close-up (above the props, below the face)
        kt = ease_out(lin(t, self.t_text, self.t_text + 0.3)) * (1 - lin(t, self.t_text + 3.0, self.t_text + 3.4))
        if kt > 0:
            label_chip(ctx, "「少し整理してから話しましょう」", 960, 250, shade(COL["takuya"], 0.6), alpha=kt, size=36)
        ka = pulse(t, self.t_later - 0.2, self.t_back + 1.8)
        if ka > 0:
            label_chip(ctx, "数分後", 960, 200, hexc("#3d4f6e"), alpha=min(1, ka * 3), size=40)
        for i, tb in enumerate(self.t_box):
            k = ease_out(lin(t, tb, tb + 0.3)) * (1 - lin(t, (self.t_box[i + 1] if i < 3 else tb + 3.0) - 0.1, (self.t_box[i + 1] if i < 3 else tb + 3.0) + 0.2))
            if k > 0:
                label_chip(ctx, SBAR_CHIP[i], 960, 220, shade(COL["takuya"], 0.6), alpha=k, size=36)


# --------------------------------------------------------------------------------------------------- S15
class S15(DiagramScene):
    sid = "S15"
    cid = "takuya"
    title = "5〜20分の小休止と、4つの枠（SBAR）で整理する"
    anchor_from = "タクヤの小休止"
    anchor_back = "タクヤの席に戻って"
    prop_world = (TX - 140, DESK_Y + 14 - 120, TX + 140, DESK_Y + 20)

    def __init__(self, E):
        self.prop_cam = (2.4, TX, DESK_Y - 40, 960, 480)
        super().__init__(E)
        T = self.T
        self.t_gott = T("ジョン・ゴットマン博士の対立")
        self.t_to = T("そのため、話が")
        self.t_sbar = T("さらに、感情を落ち着けた")
        self.t_med = T("医療現場では")
        self.t_box = [T("第一に、今何が"), T("第二に"), T("第三に"), T("そして第四に")]
        self.t_obj = T("この型に沿って")
        self.t_care = T("また、管理職と")
        self.t_refl = T("また、医療現場の教育")
        self.t_steps = T("対人スキルの教材でも")
        self.t_st = [T("第一に「問題"), T("第二に「邪魔"), T("第三に「お互い"), T("そして最後に")]
        self.t_win = T("対立解決とは")
        self.t_rep = T("そしてゴットマン博士が")
        self.t_circle = T("タクヤは四マス目") + 1.0
        self.t_offer = T("落ち着いた笑顔")
        self.sfx += [(self.t_circle, "draw_down", -8), (self.t_offer + 0.2, "paper", -7), (self.t_offer + 1.0, "chime_soft", -9)]

    def after_cam(self):
        return focus("takuya")

    def draw_story(self, ctx, t, cam):
        st = state_upto(4)
        st["takuya"].update(plate=1.0, plate_flip=1.0, sheet=1.0, fill=4.0, card=0.0,
                            circle=lin(t, self.t_circle, self.t_circle + 0.8), offer=lin(t, self.t_offer, self.t_offer + 0.9))
        p = default_pose(); p["bob"] = idle(t, "takuya"); p["expr"] = "calm"; p["look"] = (0, 6)
        if t > self.t_close:
            kk = ease(lin(t, self.t_circle - 0.6, self.t_circle))
            p["hr"] = lerp2(REST["r"], (58 + 20 + 12, -18 - 24), kk); p["hr_shape"] = "pen"; p["hr_pen_col"] = RED
            if t > self.t_circle + 0.9:
                p["hr"] = lerp2((90, -42), (100, 34), ease(lin(t, self.t_offer, self.t_offer + 0.9))); p["hr_shape"] = "fist"
                p["look"] = (6, 0); p["expr"] = "happy"
        poses = poses_default(); poses["takuya"] = p
        cp = dict(mood="calm", lean=-0.6 if t > self.t_offer + 0.6 else 0.0,
                  alpha=1 - lin(t, self.t_from, self.t_from + 0.6) + lin(t, self.t_close + 0.9, self.t_close + 1.6))
        story_world(self.E, ctx, cam, t, "takuya", poses, st, cp=None)
        desk_extension(ctx, cam)
        counterpart(ctx, 1560, 830, s=1.55, t=t, **cp)

    def diagram(self, ctx, t):
        X0, X1 = 110, 1810
        research_box(ctx, X0, 172, X1 - X0, self.sc["research_box"], alpha=ease_out(lin(t, self.t_open + 0.5, self.t_open + 1.0)), size=21)
        # upper: immediate exchange vs a 5-20 min time-out
        y0, h = 340, 240
        kg = ease_out(lin(t, self.t_gott, self.t_gott + 0.5))
        if kg > 0:
            bw = 560
            box(ctx, X0, y0, bw, h, WARN, kg)
            draw_text(ctx, "心拍が上がったまま", X0 + bw / 2, y0 + 50, 36, TEXT, "K", alpha=kg)
            draw_text(ctx, "すぐに言い返す", X0 + bw / 2, y0 + 104, 36, TEXT, "K", alpha=kg)
            ink_mark(ctx, X0 + bw / 2, y0 + 176, False, kg, s=1.6)
            draw_text(ctx, "相手の話を客観的に聴けない", X0 + bw / 2, y0 + h - 22, 24, hexc("#ffb3a8"), "B", alpha=kg)
        kt = ease_out(lin(t, self.t_to, self.t_to + 0.6))
        if kt > 0:
            tx0, tx1, ty = X0 + 640, X1 - 30, y0 + 120
            draw_text(ctx, "小休止（タイムアウト）", tx0, y0 + 34, 34, TEXT, "K", anchor="l", alpha=kt)
            rrect(ctx, tx0, ty - 14, tx1 - tx0, 28, 14); ctx.set_source_rgba(0.25, 0.3, 0.42, kt); ctx.fill()
            def X(m):
                return tx0 + (tx1 - tx0) * m / 25
            rrect(ctx, X(5), ty - 22, (X(20) - X(5)) * ease(kt), 44, 16); ctx.set_source_rgba(*COL["takuya"][:3], kt); ctx.fill()
            for m in (0, 5, 10, 15, 20, 25):
                line(ctx, [(X(m), ty + 26), (X(m), ty + 38)], MUTED[:3] + (kt,), 3)
                draw_text(ctx, f"{m}分", X(m), ty + 60, 24, MUTED, "B", alpha=kt)
            draw_text(ctx, "5〜20分", (X(5) + X(20)) / 2, ty, 30, hexc("#3a2a00"), "K", alpha=kt)
            draw_text(ctx, "深呼吸・短い散歩で体を落ち着かせる", tx0, y0 + h - 22, 28, TEXT, "K", anchor="l", alpha=kt)
        # lower area: one idea at a time
        yb, hb = 604, 236
        k1 = panel_in(t, self.t_sbar, self.t_care, 0.4)
        k2 = panel_in(t, self.t_care, self.t_steps, 0.4)
        k3 = panel_in(t, self.t_steps, self.t_win, 0.4)
        k4 = panel_in(t, self.t_win, self.t_close + 0.2, 0.4)
        if k1 > 0:
            draw_text(ctx, "医療・安全管理の伝え方「エスバー（SBAR）」― 誰が話しても抜け漏れなく", X0 + 6, yb + 10, 26, MUTED, "K", anchor="l", alpha=k1)
            bw = (X1 - X0 - 3 * 30) / 4
            for i, (lt, nm) in enumerate(SBAR):
                kk = ease_out(lin(t, self.t_box[i], self.t_box[i] + 0.4))
                bx = X0 + i * (bw + 30)
                box(ctx, bx, yb + 40, bw, hb - 40, COL["takuya"], k1 * (0.35 + 0.65 * kk), fill_k=0.3 + 0.2 * kk)
                draw_text(ctx, lt, bx + 50, yb + 100, 56, COL["takuya"], "K", alpha=k1 * (0.4 + 0.6 * kk))
                draw_text(ctx, nm, bx + bw / 2 + 30, yb + 100, 48, TEXT, "K", alpha=k1 * (0.4 + 0.6 * kk))
                sub = ["今何が起きているか", "そこに至る経緯", "データを踏まえた考え", "これからどうしたいか"][i]
                draw_text(ctx, sub, bx + bw / 2, yb + 178, 26, MUTED, "B", alpha=k1 * kk)
            ko = ease_out(lin(t, self.t_obj, self.t_obj + 0.4)) * k1
            if ko > 0:
                label_chip(ctx, "感情ではなく、問題そのものを客観的に", (X0 + X1) / 2, yb + hb + 2, shade(COL["takuya"], 0.55), alpha=ko, size=26)
        if k2 > 0:
            cw = (X1 - X0 - 40) / 2
            box(ctx, X0, yb, cw, hb, COL["miho"], k2)
            draw_text(ctx, "管理職と従業員のやり取りの研究", X0 + cw / 2, yb + 40, 28, MUTED, "K", alpha=k2)
            text_lines(ctx, "相手の感情に配慮して進めるほど\n受け手の納得感・仕事への関与が高まる", X0 + cw / 2, yb + 110, 32, TEXT, "K", alpha=k2, gap=18)
            draw_text(ctx, "（Longweni & Kroon 2018）", X0 + cw / 2, yb + hb - 24, 22, MUTED, "B", alpha=k2)
            kr = ease_out(lin(t, self.t_refl, self.t_refl + 0.4)) * k2
            if kr > 0:
                box(ctx, X0 + cw + 40, yb, cw, hb, COL["ryo"], kr)
                draw_text(ctx, "医療現場の教育：リフレクション", X0 + cw * 1.5 + 40, yb + 40, 28, MUTED, "K", alpha=kr)
                text_lines(ctx, "冷たくあしらった言動を静かに見直し\n誤解を謝る → チームの安心感が戻る", X0 + cw * 1.5 + 40, yb + 110, 32, TEXT, "K", alpha=kr, gap=18)
        if k3 > 0:
            draw_text(ctx, "対立を建設的に解く手順（教材）", X0 + 6, yb + 10, 26, MUTED, "K", anchor="l", alpha=k3)
            steps = ["問題があると\n認める", "邪魔の入らない\n中立な場と時間", "遮らずに\n「私はこう感じた」", "良い関係で終えて\n次の協力へ"]
            bw = (X1 - X0 - 3 * 30) / 4
            for i, txt in enumerate(steps):
                kk = ease_out(lin(t, self.t_st[i], self.t_st[i] + 0.4)) * k3
                if kk > 0:
                    bx = X0 + i * (bw + 30)
                    box(ctx, bx, yb + 40, bw, hb - 40, COL["miho"], kk)
                    circle(ctx, bx + 40, yb + 84, 24); ctx.set_source_rgba(*COL["miho"][:3], kk); ctx.fill()
                    draw_text(ctx, "①②③④"[i], bx + 40, yb + 85, 32, TEXT, "K", alpha=kk)
                    text_lines(ctx, txt, bx + bw / 2 + 16, yb + 120, 32, TEXT, "K", alpha=kk, gap=14)
        if k4 > 0:
            box(ctx, X0, yb, X1 - X0, hb, COL["takuya"], k4)
            draw_text(ctx, "勝者と敗者を決める", X0 + 80, yb + 80, 40, hexc("#ffb3a8"), "K", anchor="l", alpha=k4)
            ink_mark(ctx, X0 + 50, yb + 80, False, k4)
            arrow(ctx, X0 + 520, yb + 80, X0 + 640, yb + 80, TEXT, k4)
            draw_text(ctx, "お互いに納得できる合意を目指す", X0 + 700, yb + 80, 44, TEXT, "K", anchor="l", alpha=k4)
            ink_mark(ctx, X0 + 670, yb + 80, True, k4)
            kp = ease_out(lin(t, self.t_rep, self.t_rep + 0.4)) * k4
            if kp > 0:
                draw_text(ctx, "反復学習：感情が昂ぶった本番でも出せるよう、日頃から練習しておく", X0 + (X1 - X0) / 2, yb + 172, 32,
                          TEXT, "K", alpha=kp)


SCENES_F = {"S14": S14, "S15": S15}

"""S01, S02 (intro clip)."""
from engine import *
from props import *

DISK_Y = 196   # world y of disks floating above heads


def seat_in(t, t0, i):
    """vertical offset while a character sits down (enters from below the desk)."""
    k = back_out(lin(t, t0 + i * 0.35, t0 + i * 0.35 + 0.8), 1.2)
    return (1 - k) * 330


def desk_items(ctx, t, tb, tp, td, xs=None, extra=None, disk_on_desk=True):
    """book at tb, paper at tp, small disk at td; drop-in animation."""
    for c in ORDER:
        x = SEAT_X[c] if xs is None else xs[c]
        kb = back_out(lin(t, tb, tb + 0.45), 1.3)
        if kb > 0:
            book(ctx, x - 168, DESK_Y + 2 - (1 - kb) * 60, w=150, thick=32, alpha=clamp(kb * 2), title="参考書")
        kp = ease_out(lin(t, tp, tp + 0.4))
        if kp > 0:
            paper(ctx, x + 4, DESK_Y + 4 - (1 - kp) * 40, w=150, h=96, alpha=kp, title="問題")
        kd = back_out(lin(t, td, td + 0.45), 1.3)
        if kd > 0 and disk_on_desk:
            disk24(ctx, x + 158, DESK_Y + 6 - (1 - kd) * 50, r=52, alpha=clamp(kd * 2), persp=0.42, label=False)


class S01(Scene):
    sid = "S01"

    def __init__(self, E):
        super().__init__(E)
        self.t_disk = self.T("一日二十四時間")
        self.t_same = self.T("どんな立場")
        self.t_but = self.T("ところが")
        self.t_morning = self.T("翌朝の頭")
        self.sfx += [(0.25, "pop", -6), (self.t_same + 0.6, "drop", -4), (self.t_morning, "chime_soft", -6)]

    def frame(self, ctx, t):
        E = self.E
        poses = {}
        for i, c in enumerate(ORDER):
            p = default_pose()
            p["head_dy"] = seat_in(t, 0.15, i)
            sig_t0 = 1.0 + i * 0.35
            signature(c, p, lin(t, sig_t0, sig_t0 + 1.6))
            if t > self.t_but + 1.0:
                p["look"] = (0, 5); p["expr"] = "focus"
                p["hr"] = (40 + math.sin(t * 5 + i) * 6, -26); p["hr_shape"] = "pen"
            if t > self.t_morning:
                k = lin(t, self.t_morning, self.t_morning + 0.6)
                p["expr"] = ["neutral", "tired", "happy", "calm"][i] if k > 0.5 else p["expr"]
                p["look"] = (0, 0)
            poses[c] = p
        # bodies enter from below: emulate with body_dx=0 and a translate of whole body via head_dy is not enough;
        # use 'scale' trick: shift whole character down
        for i, c in enumerate(ORDER):
            poses[c]["_enter"] = seat_in(t, 0.15, i)

        def behind(cx):
            # big 24h disk in front of the wall clock
            k = back_out(lin(t, self.t_disk, self.t_disk + 0.7), 1.2)
            fade = 1 - lin(t, self.t_same + 0.4, self.t_same + 1.1)
            if k > 0 and fade > 0:
                disk24(cx, 960, 252, r=96 * k, alpha=fade, persp=1.0, sleep_h=8)
            # memory gauges above heads
            km = ease_out(lin(t, self.t_morning + 0.4, self.t_morning + 1.4))
            if km > 0:
                levels = {"ryo": 0.45, "akira": 0.22, "miho": 0.8, "takuya": 0.72}
                for c in ORDER:
                    x = SEAT_X[c]
                    rrect(cx, x - 70, 112, 140, 26, 13); fill_stroke(cx, hexc("#0f1726", km), INK[:3] + (km,), 3)
                    rrect(cx, x - 66, 116, 132 * levels[c] * km, 18, 9); cx.set_source_rgba(*COL[c][:3], km); cx.fill()
                    draw_text(cx, "記憶", x, 94, 22, MUTED, "B", alpha=km)

        def on_desk(cx):
            # disks fly from the big disk down to every desk
            for i, c in enumerate(ORDER):
                k = ease(lin(t, self.t_same + 0.3 + i * 0.12, self.t_same + 1.1 + i * 0.12))
                if 0 < k < 1:
                    x = lerp(960, SEAT_X[c] + 158, k); y = lerp(300, DESK_Y + 4, k) - math.sin(k * math.pi) * 120
                    disk24(cx, x, y, r=lerp(60, 52, k), persp=lerp(1, 0.42, k), label=False)
            desk_items(cx, t, self.t_same + 0.4, self.t_same + 0.8, self.t_same + 1.2)
            if t > self.t_morning + 0.4:
                ka = ease_out(lin(t, self.t_morning + 1.2, self.t_morning + 2.0))
                pass

        self._world_enter(ctx, t, poses, behind, on_desk, clock=7.5 + t / 6)

    def _world_enter(self, ctx, t, poses, behind, on_desk, clock):
        E = self.E
        cam = CAM_FULL
        ctx.set_source_surface(E.L.get("back", cam), 0, 0); ctx.paint()
        ctx.save(); apply_cam(ctx, cam)
        clock_hands(ctx, 960, 150, 74, clock)
        behind(ctx)
        for c in ORDER:
            p = poses[c]
            if p["bob"] == 0.0:
                p["bob"] = idle(t, c)
            ctx.save(); ctx.translate(0, p["_enter"]); p_ = dict(p); p_["head_dy"] = 0
            E.C[c].draw_body(ctx, SEAT_X[c], p_, t); ctx.restore()
        ctx.restore()
        ctx.set_source_surface(E.L.get("front", cam), 0, 0); ctx.paint()
        ctx.save(); apply_cam(ctx, cam)
        for x in LAMP_X:
            draw_lamp(ctx, x, 1.0)
        on_desk(ctx)
        for c in ORDER:
            p = dict(poses[c]); p["head_dy"] = 0
            if p["_enter"] < 60:
                ctx.save(); ctx.translate(0, p["_enter"])
                E.C[c].draw_arms(ctx, SEAT_X[c], p, t); ctx.restore()
        ctx.restore()


class S02(Scene):
    sid = "S02"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_intro = T("今夜")
        self.t_c = [T("一番左は"), T("左から二番目は"), T("三番目は"), T("そして一番右は")]
        self.t_book = T("参考書と")
        self.t_paper = T("同じ試験問題", "start", 0)
        self.t_disk = T("そして「二十四時間」")
        self.t_first = T("最初は")
        self.t_sleep = T("八時間ほど")
        self.t_act = T("残りの十六時間")
        self.t_akira = T("ところが、席")
        self.t_press = T("アキラは自分")
        self.t_shrink = T("ぐっと押し縮め")
        self.t_place = T("そのぶん空いた")
        self.t_quote = T("「寝ている")
        self.t_night = T("アキラはそう")
        self.sfx += [(tc + 0.15, "pop", -8) for tc in self.t_c]
        self.sfx += [(self.t_book + 0.3, "drop", -5), (self.t_paper + 0.3, "paper", -6), (self.t_disk + 0.5, "drop", -6),
                     (self.t_akira, "chime_soft", -8), (self.t_shrink, "squeeze", -6), (self.t_place + 0.4, "clink", -6),
                     (self.t_night + 0.3, "whoosh_low", -8)]

    def frame(self, ctx, t):
        E = self.E
        poses = {}
        sleep_h = 8.0 - 4.0 * ease(lin(t, self.t_shrink, self.t_shrink + 1.4))
        for i, c in enumerate(ORDER):
            p = default_pose()
            tc = self.t_c[i]
            signature(c, p, lin(t, tc + 0.5, tc + 2.3))
            # everyone looks toward the active character during introductions
            active = None
            for j in range(4):
                if self.t_c[j] <= t < (self.t_c[j + 1] if j < 3 else self.t_book):
                    active = j
            if active is not None and active != i:
                p["turn"] = clamp((active - i) * 0.6, -1, 1); p["look"] = (clamp((active - i) * 4, -6, 6), 0)
            if t > self.t_akira and c != "akira":
                p["turn"] = 0.5 if i < 1 else -0.5; p["look"] = (5 if i < 1 else -5, 0)
                if t > self.t_press:
                    p["expr"] = "surprise" if t < self.t_quote else "puzzled"
            if c == "akira":
                if self.t_press <= t:
                    k = ease(lin(t, self.t_press + 0.2, self.t_press + 1.0)) * (1 - ease(lin(t, self.t_place - 0.2, self.t_place + 0.4)))
                    tgt = (40, -420 + 40 * ease(lin(t, self.t_shrink, self.t_shrink + 1.4)))
                    p["hr"] = lerp2(REST["r"], tgt, k); p["hr_shape"] = "point"; p["hr_dir"] = -math.pi / 2
                    p["look"] = (2, -8); p["expr"] = "determined"
                if t > self.t_place:
                    kk = ease(lin(t, self.t_place, self.t_place + 0.8)) * (1 - ease(lin(t, self.t_place + 2.4, self.t_place + 3.0)))
                    p["hl"] = lerp2(REST["l"], (-120, -40), kk)
                if t > self.t_quote:
                    signature("akira", p, lin(t, self.t_quote + 0.4, self.t_quote + 2.2))
                    p["expr"] = "determined"
                if t > self.t_night + 0.8:
                    p["look"] = (0, 6); p["hr"] = (36 + math.sin(t * 6) * 6, -26); p["hr_shape"] = "pen"; p["expr"] = "focus"
            poses[c] = p

        def behind(cx):
            # spotlight on the introduced character
            for j in range(4):
                a = pulse(t, self.t_c[j] - 0.1, (self.t_c[j + 1] if j < 3 else self.t_book) + 0.1)
                if a > 0:
                    radial_glow(cx, SEAT_X[ORDER[j]], 420, 300, COL[ORDER[j]], 0.32 * min(1, a * 3))
            # disks above heads
            kd = back_out(lin(t, self.t_first - 0.3, self.t_first + 0.5), 1.2)
            if kd > 0:
                for i, c in enumerate(ORDER):
                    sh = sleep_h if c == "akira" else 8.0
                    hl = pulse(t, self.t_sleep, self.t_act + 0.3) if True else 0
                    disk24(cx, SEAT_X[c], DISK_Y + 70, r=68 * kd, persp=1.0, sleep_h=sh, label=True, highlight=hl * 0.8)
                ka = ease_out(lin(t, self.t_sleep, self.t_sleep + 0.5)) * (1 - lin(t, self.t_akira, self.t_akira + 0.6))
                kb = ease_out(lin(t, self.t_act, self.t_act + 0.5)) * (1 - lin(t, self.t_akira, self.t_akira + 0.6))
                if ka > 0:
                    E.chip(cx, "睡眠 8h", 372, 136, hexc("#3d4f9a"), alpha=ka, size=26, anchor="c")
                if kb > 0:
                    E.chip(cx, "活動 16h", 572, 300, hexc("#b7862a"), alpha=kb, size=26, anchor="c")
                # Akira's freed slot: book + coffee icons on the disk
                kp = ease_out(lin(t, self.t_place, self.t_place + 0.6))
                if kp > 0:
                    x = SEAT_X["akira"]
                    a = -math.pi / 2 + (22 + 4 + 2) / 24 * 2 * math.pi
                    ix, iy = x + math.cos(a) * 42, DISK_Y + 70 + math.sin(a) * 42
                    radial_glow(cx, ix, iy, 40, hexc("#ff8f70"), 0.6 * kp)
                    book(cx, ix - 14, iy + 14, w=44, thick=10, title="", alpha=kp)
                    coffee(cx, ix + 20, iy + 18, t, kp, steam=0, s=0.5)
                    if t > self.t_place + 0.5:
                        E.chip(cx, "睡眠 8h → 4h", x - 210, DISK_Y + 70, hexc("#b5482a"), alpha=kp, size=26, anchor="c")

        def on_desk(cx):
            # paper + book + disk drop onto desks (small disks stay on desk)
            desk_items(cx, t, self.t_book + 0.1, self.t_paper + 0.1, self.t_disk + 0.25)
            kc = back_out(lin(t, self.t_place + 0.3, self.t_place + 0.9), 1.4)
            if kc > 0:
                x = SEAT_X["akira"]
                book(cx, x - 160, DESK_Y - 32 - (1 - kc) * 40, w=130, thick=26, col=hexc("#7b3b2a"), title="", alpha=clamp(kc * 2))
                coffee(cx, x + 96, DESK_Y - 4 - (1 - kc) * 40, t, clamp(kc * 2))

        # camera: full; small push-in towards Akira from "ところが" then back for the night
        cam = CAM_FULL
        z = cam_focus("akira", z=1.28, sx=820, sy=520, wy=480)
        k1 = lin(t, self.t_akira, self.t_akira + 1.4)
        k2 = lin(t, self.t_night + 0.2, self.t_night + 2.2)
        cam = cam_lerp(CAM_FULL, z, k1) if k2 <= 0 else cam_lerp(z, CAM_FULL, k2)
        night = ease(lin(t, self.t_night + 0.3, self.t_night + 2.0))
        lamps = (1 - night, 1.0, 1 - night)
        aim = (0, -0.9 * night, 0)
        lights = [(SEAT_X["akira"] + 20, DESK_Y - 120, 380, 1.0)]
        clock = 21.0 + 2.5 * ease(lin(t, self.t_night, self.dur))
        E.world(ctx, cam, t, poses, behind=behind, on_desk=on_desk, lamps=lamps, lamp_aim=aim, night=night * 0.9,
                lights=lights, clock=clock)
        if night > 0:
            E.chip(ctx, "夜", 90, 140, hexc("#3d4f9a"), alpha=night, size=30)


SCENE_CLASSES = {"S01": S01, "S02": S02}

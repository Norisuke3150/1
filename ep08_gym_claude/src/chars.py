"""Four fixed characters (original designs), drawn as seated upper bodies behind the desk.

Local coordinates: origin at (seat_x, DESK_Y); y negative is up.
Draw order per frame:  draw_body()  -> desk layer -> desk props -> draw_arms()
"""
import math
from common import *
from room import DESK_Y

HAIR = {"ryo": hexc("#262b38"), "akira": hexc("#3b2a21"), "miho": hexc("#2e2027"), "takuya": hexc("#4a3426"), "senpai": hexc("#3e2a35"), "lecturer": hexc("#2a2c33"), "receptionist": hexc("#3a2a24")}
CAP_GREEN = hexc("#3f8f55")
HEAD_Y = -272
SHOULDER = {"l": (-96, -146), "r": (96, -146)}
REST = {"l": (-50, -20), "r": (50, -20)}
L1, L2 = 104, 92


def default_pose():
    return dict(expr="neutral", look=(0, 0), turn=0.0, tilt=0.0, bob=0.0, head_dy=0.0, head_dx=0.0,
                hl=None, hr=None, hl_shape="fist", hr_shape="fist", blink=None, sleep=0.0,
                sweat=0.0, zzz=0.0, alpha=1.0, mouth=None, glow=0.0, brim_dy=0.0, band_pull=0.0,
                body_dx=0.0, lean=0.0, front=False, hold_l=None, hold_r=None, scale=1.0)


def auto_blink(t, cid):
    ph = {"ryo": 0.3, "akira": 1.7, "miho": 2.6, "takuya": 0.9, "senpai": 1.2, "lecturer": 2.2, "receptionist": 0.6}[cid]
    period = {"ryo": 3.7, "akira": 3.1, "miho": 4.2, "takuya": 3.4, "senpai": 3.9, "lecturer": 3.6, "receptionist": 3.3}[cid]
    x = (t + ph) % period
    return 1.0 - pulse(x, 0, 0.16) if x < 0.16 else 1.0   # 1 open, 0 closed


def idle(t, cid):
    ph = {"ryo": 0.0, "akira": 1.3, "miho": 2.1, "takuya": 0.7, "senpai": 1.8, "lecturer": 0.4, "receptionist": 1.1}[cid]
    return math.sin((t + ph) * 2 * math.pi / 4.2) * 2.2


def ik(sh, tgt, bend):
    """2-bone IK: shoulder -> elbow -> wrist. bend=+1 elbow outward on right side."""
    dx, dy = tgt[0] - sh[0], tgt[1] - sh[1]
    d = math.hypot(dx, dy)
    d = min(max(d, 1e-3), L1 + L2 - 0.5)
    a = math.atan2(dy, dx)
    cosb = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    b = math.acos(clamp(cosb, -1, 1))
    ang = a + b * bend
    el = (sh[0] + math.cos(ang) * L1, sh[1] + math.sin(ang) * L1)
    wr = (sh[0] + dx / math.hypot(dx, dy) * d, sh[1] + dy / math.hypot(dx, dy) * d) if math.hypot(dx, dy) > 1e-3 else tgt
    return el, wr


class Character:
    def __init__(self, cid):
        self.cid = cid
        self.col = COL[cid] if cid in COL else hexc("#46536b")

    # ------------------------------------------------------------------ body
    def draw_body(self, ctx, x, p, t, y=DESK_Y):
        ctx.save()
        ctx.translate(x + p["body_dx"], y)
        ctx.scale(p["scale"], p["scale"])
        self._torso(ctx, p)
        if p["sleep"] < 0.5:
            self._head(ctx, p, t)
        ctx.restore()

    def draw_arms(self, ctx, x, p, t, y=DESK_Y):
        ctx.save()
        ctx.translate(x + p["body_dx"], y)
        ctx.scale(p["scale"], p["scale"])
        if p["sleep"] >= 0.5:
            self._sleep_arms(ctx, p)
            self._head(ctx, p, t)
        else:
            for side in ("l", "r"):
                self._arm(ctx, side, p)
        if p["zzz"] > 0:
            self._zzz(ctx, p, t)
        if p["sweat"] > 0:
            self._sweat(ctx, p)
        ctx.restore()

    def _torso(self, ctx, p):
        c = self.col
        lean = p["lean"]
        ks = clamp((p["sleep"] - 0.5) * 2) if p["sleep"] > 0.5 else 0.0
        ctx.save(); ctx.translate(0, lean * 10 + ks * 80)
        # torso
        ctx.move_to(-86, -168)
        ctx.curve_to(-112, -160, -118, -120, -120, -60)
        ctx.line_to(-126, 30); ctx.line_to(126, 30); ctx.line_to(120, -60)
        ctx.curve_to(118, -120, 112, -160, 86, -168)
        ctx.curve_to(40, -184, -40, -184, -86, -168)
        ctx.close_path()
        fill_stroke(ctx, c, INK, 5)
        # cel shade right side
        ctx.move_to(60, -176); ctx.curve_to(100, -160, 116, -120, 118, -60); ctx.line_to(124, 30); ctx.line_to(88, 30)
        ctx.curve_to(92, -60, 86, -130, 60, -176); ctx.close_path()
        ctx.set_source_rgba(*shade(c, 0.78)); ctx.fill()
        # neck
        ctx.rectangle(-19, -206, 38, 40); fill_stroke(ctx, SKIN_SH, INK, 4)
        self._outfit(ctx, p)
        ctx.restore()

    def _outfit(self, ctx, p):
        c, cid = self.col, self.cid
        if cid == "ryo":       # collared shirt + cardigan opening
            ctx.move_to(-30, -178); ctx.line_to(0, -128); ctx.line_to(30, -178); ctx.close_path()
            fill_stroke(ctx, hexc("#eef3fb"), INK, 3.5)
            for s in (-1, 1):
                ctx.move_to(0, -150); ctx.line_to(s * 34, -182); ctx.line_to(s * 44, -152); ctx.close_path()
                fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
            line(ctx, [(0, -128), (0, 30)], shade(c, 0.6), 4)
            for yy in (-90, -45):
                circle(ctx, 14, yy, 5); fill_stroke(ctx, hexc("#dfe7f5"), INK, 2)
        elif cid == "akira":   # t-shirt with round neck and a stripe
            ellipse(ctx, 0, -172, 40, 16); fill_stroke(ctx, shade(c, 0.7), INK, 3.5)
            ctx.rectangle(-118, -70, 236, 16); ctx.set_source_rgba(*shade(c, 1.25)); ctx.fill()
        elif cid == "miho":    # cardigan with white blouse collar + buttons
            ctx.move_to(-36, -178); ctx.line_to(0, -112); ctx.line_to(36, -178); ctx.close_path()
            fill_stroke(ctx, hexc("#f7f4ec"), INK, 3.5)
            for s in (-1, 1):
                ctx.move_to(s * 4, -170); ctx.curve_to(s * 30, -176, s * 44, -170, s * 40, -152)
                ctx.curve_to(s * 26, -150, s * 12, -156, s * 4, -170); ctx.close_path()
                fill_stroke(ctx, hexc("#ffffff"), INK, 3)
            for yy in (-90, -55, -20):
                circle(ctx, 0, yy, 5.5); fill_stroke(ctx, hexc("#f2e6c4"), INK, 2)
        elif cid == "senpai":  # blouse + cardigan + lanyard with a small card
            ctx.move_to(-34, -178); ctx.line_to(0, -120); ctx.line_to(34, -178); ctx.close_path()
            fill_stroke(ctx, hexc("#f4f1ea"), INK, 3.5)
            line(ctx, [(-30, -176), (-8, -60)], hexc("#2c3d5a"), 4); line(ctx, [(30, -176), (8, -60)], hexc("#2c3d5a"), 4)
            rrect(ctx, -22, -66, 44, 54, 6); fill_stroke(ctx, hexc("#eef3fa"), INK, 3)
            ctx.rectangle(-14, -56, 28, 8); ctx.set_source_rgba(*c); ctx.fill()
        elif cid == "receptionist":  # gym staff polo: collar, placket, name badge (fictional)
            for sd in (-1, 1):
                ctx.move_to(0, -176); ctx.line_to(sd * 40, -184); ctx.line_to(sd * 50, -156); ctx.line_to(sd * 6, -150); ctx.close_path()
                fill_stroke(ctx, hexc("#f4f6fa"), INK, 3.5)
            line(ctx, [(0, -152), (0, -100)], shade(c, 0.6), 4)
            for yy in (-136, -114):
                circle(ctx, 0, yy, 4); fill_stroke(ctx, hexc("#f4f6fa"), INK, 2)
            rrect(ctx, 34, -110, 54, 26, 5); fill_stroke(ctx, hexc("#f4f6fa"), INK, 3)
            line(ctx, [(42, -97), (80, -97)], c, 4)
        elif cid == "lecturer":  # jacket over a white shirt + tie (fictional lecturer in the video)
            ctx.move_to(-30, -178); ctx.line_to(0, -120); ctx.line_to(30, -178); ctx.close_path()
            fill_stroke(ctx, hexc("#f4f6fa"), INK, 3.5)
            ctx.move_to(-8, -168); ctx.line_to(8, -168); ctx.line_to(12, -100); ctx.line_to(0, -86); ctx.line_to(-12, -100); ctx.close_path()
            fill_stroke(ctx, hexc("#3a6fb0"), INK, 3)
            for s in (-1, 1):
                ctx.move_to(s * 30, -178); ctx.line_to(s * 4, -80); ctx.line_to(s * 50, -120); ctx.close_path()
                fill_stroke(ctx, shade(c, 0.8), INK, 3.5)
        elif cid == "takuya":  # hoodie: hood rim + drawstrings + pocket
            ctx.move_to(-70, -176); ctx.curve_to(-60, -130, 60, -130, 70, -176)
            ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
            ctx.move_to(-70, -176); ctx.curve_to(-60, -148, 60, -148, 70, -176); ctx.curve_to(40, -192, -40, -192, -70, -176)
            ctx.set_source_rgba(*shade(c, 0.72)); ctx.fill()
            line(ctx, [(-18, -150), (-20, -100)], hexc("#fff6dc"), 4)
            line(ctx, [(18, -150), (20, -100)], hexc("#fff6dc"), 4)
            rrect(ctx, -60, -40, 120, 60, 16); ctx.set_source_rgba(*shade(c, 0.86)); ctx.fill()

    # ------------------------------------------------------------------ head
    def _head(self, ctx, p, t):
        cid = self.cid
        ctx.save()
        hy = HEAD_Y + p["bob"] + p["head_dy"]
        hx = p["head_dx"]
        if p["sleep"] >= 0.5:
            # head resting sideways on folded arms / cushion
            k = clamp((p["sleep"] - 0.5) * 2)
            hy = lerp(HEAD_Y, -78, k); hx = lerp(0, 8, k)
            ctx.translate(hx, hy); ctx.rotate(lerp(0, 0.38, k))
        else:
            ctx.translate(hx, hy); ctx.rotate(p["tilt"] + p["sleep"] * 0.35)
        turn = p["turn"]
        fx = turn * 14
        # hair behind head
        self._hair_back(ctx, p)
        # ears
        for s in (-1, 1):
            ellipse(ctx, s * 76 + fx * 0.3, 8, 13, 18); fill_stroke(ctx, SKIN, INK, 4)
        # face
        ctx.move_to(0, -86)
        ctx.curve_to(52, -86, 80, -50, 80, -2)
        ctx.curve_to(80, 50, 46, 84, 0, 86)
        ctx.curve_to(-46, 84, -80, 50, -80, -2)
        ctx.curve_to(-80, -50, -52, -86, 0, -86)
        ctx.close_path()
        fill_stroke(ctx, SKIN, INK, 5)
        # jaw shade
        ctx.move_to(40, 60); ctx.curve_to(60, 40, 76, 20, 78, -4); ctx.curve_to(76, 46, 50, 80, 6, 85); ctx.close_path()
        ctx.set_source_rgba(*SKIN_SH[:3], 0.55); ctx.fill()
        self._face(ctx, p, t, fx)
        self._hair_front(ctx, p, t, fx)
        ctx.restore()

    def _face(self, ctx, p, t, fx):
        expr = p["expr"]
        blink = p["blink"] if p["blink"] is not None else auto_blink(t, self.cid)
        if p["sleep"] > 0.2 or expr == "sleep":
            blink = 0.0
        lx, ly = p["look"]
        ey = 4
        # blush
        for s in (-1, 1):
            ellipse(ctx, s * 46 + fx, 34, 14, 8); ctx.set_source_rgba(0.95, 0.55, 0.55, 0.35); ctx.fill()
        # eyes
        for s in (-1, 1):
            ex = s * 30 + fx
            if expr in ("happy",) and blink > 0.5:
                ctx.move_to(ex - 11, ey + 3); ctx.curve_to(ex - 6, ey - 9, ex + 6, ey - 9, ex + 11, ey + 3)
                ctx.set_source_rgba(*INK); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            elif blink < 0.25:
                ctx.move_to(ex - 11, ey + 2); ctx.curve_to(ex - 5, ey + 8, ex + 5, ey + 8, ex + 11, ey + 2)
                ctx.set_source_rgba(*INK); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            else:
                ry = 13 * blink * (0.75 if expr == "tired" else 1.0) * (1.18 if expr == "surprise" else 1.0)
                ellipse(ctx, ex + lx, ey + ly, 9.5 if expr != "surprise" else 10.5, ry)
                ctx.set_source_rgba(*hexc("#1c2230")); ctx.fill()
                circle(ctx, ex + lx + 3, ey + ly - ry * 0.4, 3.4); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
                if expr == "tired":   # heavy lids
                    ctx.move_to(ex - 13, ey - 6); ctx.line_to(ex + 13, ey - 6)
                    ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
        if p.get("kuma"):
            for s in (-1, 1):
                ex = s * 30 + fx
                ctx.move_to(ex - 12, ey + 14); ctx.curve_to(ex - 4, ey + 20, ex + 4, ey + 20, ex + 12, ey + 14)
                ctx.set_source_rgba(0.45, 0.38, 0.55, 0.75 * p["kuma"]); ctx.set_line_width(4); ctx.stroke()
        # brows
        bro = {"neutral": (0, 0), "happy": (-3, 0), "worried": (2, 0.28), "tired": (3, 0.2), "surprise": (-9, 0),
               "determined": (1, -0.3), "sleep": (2, 0), "focus": (1, -0.18), "puzzled": (0, 0.2), "calm": (-1, 0)}.get(expr, (0, 0))
        for s in (-1, 1):
            bx = s * 30 + fx
            by = ey - 26 + bro[0]
            ang = bro[1] * s
            if expr == "puzzled" and s == 1:
                ang = -0.25; by -= 4
            ctx.save(); ctx.translate(bx, by); ctx.rotate(ang)
            ctx.move_to(-12, 0); ctx.line_to(12, 0)
            ctx.set_source_rgba(*HAIR[self.cid]); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.restore()
        # nose
        ctx.move_to(fx * 1.2 - 2, 22); ctx.line_to(fx * 1.2 + 2, 28)
        ctx.set_source_rgba(*SKIN_SH); ctx.set_line_width(3); ctx.stroke()
        # mouth
        mx, my = fx * 1.1, 50
        m = p["mouth"] or {"neutral": "flat_smile", "happy": "smile", "worried": "wobble", "tired": "flat", "surprise": "o",
                           "determined": "flat", "sleep": "small", "focus": "flat", "puzzled": "wobble", "calm": "flat_smile"}.get(expr, "flat_smile")
        ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if m == "smile":
            ctx.move_to(mx - 16, my - 3); ctx.curve_to(mx - 8, my + 10, mx + 8, my + 10, mx + 16, my - 3)
            ctx.close_path(); ctx.set_source_rgba(*hexc("#8a3b3b")); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.stroke()
        elif m == "flat_smile":
            ctx.move_to(mx - 12, my); ctx.curve_to(mx - 4, my + 6, mx + 4, my + 6, mx + 12, my); ctx.stroke()
        elif m == "flat":
            ctx.move_to(mx - 10, my + 2); ctx.line_to(mx + 10, my + 2); ctx.stroke()
        elif m == "wobble":
            ctx.move_to(mx - 12, my + 4); ctx.curve_to(mx - 6, my - 2, mx - 2, my + 6, mx + 3, my + 2)
            ctx.curve_to(mx + 7, my - 1, mx + 10, my + 3, mx + 12, my + 3); ctx.stroke()
        elif m == "o":
            ellipse(ctx, mx, my + 2, 8, 10); ctx.set_source_rgba(*hexc("#7a3434")); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.stroke()
        elif m == "small":
            ellipse(ctx, mx, my + 2, 5, 4); ctx.set_source_rgba(*hexc("#7a3434")); ctx.fill()
        elif m == "sigh":
            ellipse(ctx, mx + 4, my + 2, 9, 6); ctx.set_source_rgba(*hexc("#7a3434")); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.stroke()
        if self.cid == "ryo":
            self._glasses(ctx, fx, ey)

    def _glasses(self, ctx, fx, ey):
        for s in (-1, 1):
            circle(ctx, s * 30 + fx, ey + 1, 22)
            ctx.set_source_rgba(0.75, 0.86, 1.0, 0.18); ctx.fill_preserve()
            ctx.set_source_rgba(*hexc("#1a2233")); ctx.set_line_width(4.5); ctx.stroke()
            # glint
            ctx.move_to(s * 30 + fx - 10, ey - 12); ctx.line_to(s * 30 + fx - 2, ey - 16)
            ctx.set_source_rgba(1, 1, 1, 0.75); ctx.set_line_width(3); ctx.stroke()
        ctx.move_to(-8 + fx, ey - 2); ctx.curve_to(-3 + fx, ey - 8, 3 + fx, ey - 8, 8 + fx, ey - 2)
        ctx.set_source_rgba(*hexc("#1a2233")); ctx.set_line_width(4); ctx.stroke()
        for s in (-1, 1):
            line(ctx, [(s * 52 + fx, ey - 2), (s * 77, ey - 6)], hexc("#1a2233"), 4)

    # ------------------------------------------------------------------ hair
    def _hair_back(self, ctx, p):
        hc = HAIR[self.cid]
        if self.cid == "miho":     # bob, falls behind face to jaw
            ctx.move_to(-92, 0); ctx.curve_to(-100, -80, -60, -108, 0, -108)
            ctx.curve_to(60, -108, 100, -80, 92, 0); ctx.curve_to(94, 40, 92, 70, 76, 86)
            ctx.line_to(-76, 86); ctx.curve_to(-92, 70, -94, 40, -92, 0); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)
        elif self.cid == "akira":  # headband tails flutter behind
            pass
        elif self.cid == "receptionist":  # tied-back hair: a ponytail peeking out behind
            ctx.move_to(70, -60); ctx.curve_to(130, -40, 130, 40, 100, 90); ctx.curve_to(96, 40, 90, 0, 60, -30); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)
        elif self.cid == "senpai":  # long straight hair down to the shoulders
            ctx.move_to(-94, 0); ctx.curve_to(-104, -84, -60, -110, 0, -110)
            ctx.curve_to(60, -110, 104, -84, 94, 0); ctx.curve_to(100, 60, 104, 110, 96, 150)
            ctx.line_to(-96, 150); ctx.curve_to(-104, 110, -100, 60, -94, 0); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)

    def _hair_front(self, ctx, p, t, fx):
        cid = self.cid
        hc = HAIR[cid]
        hl = shade(hc, 1.35)
        if cid == "ryo":
            ctx.move_to(-82, -6); ctx.curve_to(-90, -84, -40, -104, 6, -102)
            ctx.curve_to(60, -100, 92, -70, 82, -6)
            ctx.curve_to(74, -40, 60, -56, 34, -58)     # right fringe
            ctx.curve_to(10, -60, -10, -46, -22, -40)   # side part sweep
            ctx.curve_to(-40, -52, -64, -50, -70, -30)
            ctx.curve_to(-74, -20, -78, -12, -82, -6); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)
            ctx.move_to(-30, -88); ctx.curve_to(-10, -94, 20, -94, 44, -84)
            ctx.set_source_rgba(*hl); ctx.set_line_width(5); ctx.stroke()
        elif cid == "akira":
            ctx.move_to(-82, -4)
            pts = [(-92, -50), (-74, -70), (-86, -100), (-50, -96), (-44, -126), (-14, -104), (4, -134), (24, -104),
                   (52, -124), (54, -92), (88, -96), (78, -64), (94, -40), (82, -4)]
            for q in pts:
                ctx.line_to(*q)
            ctx.curve_to(70, -40, 30, -52, 0, -50); ctx.curve_to(-30, -52, -70, -40, -82, -4)
            ctx.close_path(); fill_stroke(ctx, hc, INK, 5)
            # headband
            pull = p["band_pull"]
            ctx.move_to(-84, -36); ctx.curve_to(-40, -54, 40, -54, 84, -36)
            ctx.line_to(84, -12); ctx.curve_to(40, -30, -40, -30, -84, -12); ctx.close_path()
            fill_stroke(ctx, hexc("#f6f7fb"), INK, 4)
            ctx.move_to(-60, -28); ctx.curve_to(-20, -40, 20, -40, 60, -28)
            ctx.set_source_rgba(*hexc("#d7dbe6")); ctx.set_line_width(3); ctx.stroke()
            # knot + tails on screen-right
            kx, ky = 88, -26
            sw = math.sin(t * 3.1) * 6
            for k, (dx, dy) in enumerate([(46 + pull * 18, -24 + sw), (40 + pull * 22, 18 - sw * 0.6)]):
                ctx.move_to(kx, ky - 6); ctx.curve_to(kx + dx * 0.5, ky + dy * 0.3 - 8, kx + dx, ky + dy - 6, kx + dx + 6, ky + dy)
                ctx.line_to(kx + dx - 4, ky + dy + 12); ctx.curve_to(kx + dx * 0.6, ky + dy * 0.4 + 10, kx + 10, ky + 10, kx, ky + 8)
                ctx.close_path(); fill_stroke(ctx, hexc("#f6f7fb"), INK, 4)
            circle(ctx, kx, ky, 13 - pull * 2); fill_stroke(ctx, hexc("#ffffff"), INK, 4)
        elif cid == "miho":
            ctx.move_to(-84, 10); ctx.curve_to(-92, -80, -50, -104, 0, -104)
            ctx.curve_to(50, -104, 92, -80, 84, 10)
            ctx.curve_to(78, -20, 70, -40, 56, -50)
            # bangs scallops
            ctx.curve_to(40, -30, 30, -30, 22, -44); ctx.curve_to(12, -28, -4, -28, -10, -46)
            ctx.curve_to(-20, -28, -36, -28, -44, -48); ctx.curve_to(-62, -40, -76, -20, -84, 10)
            ctx.close_path(); fill_stroke(ctx, hc, INK, 5)
            ctx.move_to(-40, -86); ctx.curve_to(-10, -94, 24, -94, 52, -82)
            ctx.set_source_rgba(*hl); ctx.set_line_width(5); ctx.stroke()
            # yellow hair clip (screen-left, above ear)
            ctx.save(); ctx.translate(-58, -58); ctx.rotate(-0.6)
            rrect(ctx, -26, -8, 52, 16, 8); fill_stroke(ctx, hexc("#f4c53d"), INK, 4)
            circle(ctx, -12, 0, 4); ctx.set_source_rgba(*hexc("#fff3b0")); ctx.fill()
            ctx.restore()
        elif cid == "senpai":
            ctx.move_to(-86, 20); ctx.curve_to(-94, -80, -50, -106, 0, -106)
            ctx.curve_to(50, -106, 94, -80, 86, 20)
            ctx.curve_to(80, -16, 72, -40, 58, -52)
            ctx.curve_to(20, -40, -30, -62, -50, -86)    # side-swept bangs
            ctx.curve_to(-60, -50, -76, -20, -86, 20); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)
            ctx.move_to(-30, -92); ctx.curve_to(0, -98, 30, -96, 54, -84)
            ctx.set_source_rgba(*hl); ctx.set_line_width(5); ctx.stroke()
        elif cid == "receptionist":   # neat hair pulled back, centre parting
            ctx.move_to(-84, -4); ctx.curve_to(-94, -86, -46, -106, 0, -106); ctx.curve_to(46, -106, 94, -86, 84, -4)
            ctx.curve_to(78, -40, 60, -62, 24, -70); ctx.curve_to(10, -64, 4, -74, 0, -78); ctx.curve_to(-4, -74, -10, -64, -24, -70)
            ctx.curve_to(-60, -62, -78, -40, -84, -4); ctx.close_path(); fill_stroke(ctx, hc, INK, 5)
            ctx.move_to(-40, -92); ctx.curve_to(-14, -100, 14, -100, 40, -92); ctx.set_source_rgba(*hl); ctx.set_line_width(5); ctx.stroke()
        elif cid == "lecturer":   # short, neatly combed hair
            ctx.move_to(-82, -10); ctx.curve_to(-92, -86, -44, -106, 4, -104); ctx.curve_to(56, -102, 92, -76, 82, -10)
            ctx.curve_to(76, -44, 58, -62, 30, -64); ctx.curve_to(0, -66, -40, -60, -66, -44); ctx.curve_to(-74, -34, -78, -22, -82, -10)
            ctx.close_path(); fill_stroke(ctx, hc, INK, 5)
            ctx.move_to(-20, -92); ctx.curve_to(10, -98, 36, -94, 56, -82); ctx.set_source_rgba(*hl); ctx.set_line_width(5); ctx.stroke()
        elif cid == "takuya":
            dy = p["brim_dy"]
            # hair peeking
            ctx.move_to(-82, 0); ctx.curve_to(-86, -30, -80, -46, -70, -50); ctx.line_to(70, -50)
            ctx.curve_to(80, -46, 86, -30, 82, 0); ctx.curve_to(70, -24, 50, -34, 36, -36)
            ctx.line_to(20, -24); ctx.line_to(8, -38); ctx.line_to(-12, -24); ctx.line_to(-24, -38)
            ctx.curve_to(-50, -34, -70, -24, -82, 0); ctx.close_path()
            fill_stroke(ctx, hc, INK, 5)
            ctx.save(); ctx.translate(0, dy)
            # cap: green crown + green brim (ep03 spec: 緑色の帽子)
            ctx.move_to(-88, -40); ctx.curve_to(-92, -110, -40, -128, 0, -128)
            ctx.curve_to(40, -128, 92, -110, 88, -40); ctx.close_path()
            fill_stroke(ctx, CAP_GREEN, INK, 5)
            ctx.move_to(20, -124); ctx.curve_to(60, -114, 84, -86, 86, -44); ctx.line_to(64, -44)
            ctx.curve_to(62, -80, 46, -108, 20, -124); ctx.close_path(); ctx.set_source_rgba(*shade(CAP_GREEN, 0.8)); ctx.fill()
            line(ctx, [(0, -126), (0, -46)], shade(CAP_GREEN, 0.7), 3)
            circle(ctx, 0, -126, 7); fill_stroke(ctx, COL["takuya"], INK, 3)
            # front panel logo dot
            circle(ctx, -34, -82, 10); fill_stroke(ctx, COL["takuya"], INK, 3)
            # brim
            ctx.move_to(-92, -42); ctx.curve_to(-60, -58, 60, -58, 92, -42)
            ctx.curve_to(70, -18, -70, -18, -92, -42); ctx.close_path()
            fill_stroke(ctx, shade(CAP_GREEN, 0.86), INK, 5)
            ctx.move_to(-70, -36); ctx.curve_to(-30, -44, 30, -44, 70, -36)
            ctx.set_source_rgba(*shade(CAP_GREEN, 0.62)); ctx.set_line_width(3); ctx.stroke()
            ctx.restore()

    # ------------------------------------------------------------------ arms
    def _arm(self, ctx, side, p):
        s = -1 if side == "l" else 1
        sh = SHOULDER[side]
        tgt = p["h" + side] or REST[side]
        e1, w1 = ik(sh, tgt, 1); e2, w2 = ik(sh, tgt, -1)
        # prefer the elbow that is further outward + lower
        wy = 3.0 if p.get("h" + side + "_elbow") == "down" else 0.6
        sc1 = e1[0] * s + e1[1] * wy; sc2 = e2[0] * s + e2[1] * wy
        el, wr = (e1, w1) if sc1 > sc2 else (e2, w2)
        c = self.col
        pts = [sh, el, wr]
        line(ctx, pts, INK, 36)
        line(ctx, pts, c, 27)
        # cuff
        dx, dy = wr[0] - el[0], wr[1] - el[1]; d = math.hypot(dx, dy) or 1
        cx, cy = wr[0] - dx / d * 10, wr[1] - dy / d * 10
        line(ctx, [(cx - dx / d * 4, cy - dy / d * 4), (cx + dx / d * 2, cy + dy / d * 2)], shade(c, 0.7), 26, cairo.LINE_CAP_BUTT)
        shape = p["h" + side + "_shape"]
        circle(ctx, wr[0], wr[1], 17); fill_stroke(ctx, SKIN, INK, 4)
        if shape == "point":
            ang = p.get("h" + side + "_dir", math.atan2(dy, dx))
            fx, fy = wr[0] + math.cos(ang) * 26, wr[1] + math.sin(ang) * 26
            line(ctx, [wr, (fx, fy)], INK, 13); line(ctx, [wr, (fx, fy)], SKIN, 6)
        elif shape == "pen":
            pc = p.get("h" + side + "_pen_col")
            if pc is None:
                line(ctx, [(wr[0] - 4, wr[1] + 8), (wr[0] + 26, wr[1] - 34)], INK, 9)
                line(ctx, [(wr[0] - 4, wr[1] + 8), (wr[0] + 26, wr[1] - 34)], hexc("#e9edf5"), 4)
            else:   # thick coloured marker held tip-down
                a0, a1 = (wr[0] + 8 * s, wr[1] - 44), (wr[0] - 6 * s, wr[1] + 22)
                line(ctx, [a0, a1], INK, 17); line(ctx, [a0, a1], pc, 11)
                line(ctx, [a1, (a1[0] - 3 * s, a1[1] + 10)], INK, 8)
            circle(ctx, wr[0], wr[1], 17); fill_stroke(ctx, SKIN, INK, 4)
        elif shape == "open":   # open palm facing the viewer, fingers up
            ctx.save(); ctx.translate(wr[0], wr[1])
            for i, a in enumerate((-0.55, -0.2, 0.12, 0.42)):
                ang = -math.pi / 2 + a * (-s)
                fx, fy = math.cos(ang) * 30, math.sin(ang) * 30
                line(ctx, [(0, 0), (fx, fy)], INK, 13); line(ctx, [(0, 0), (fx, fy)], SKIN, 6.5)
            tx, ty = 24 * (-s), 8
            line(ctx, [(0, 0), (tx, ty)], INK, 13); line(ctx, [(0, 0), (tx, ty)], SKIN, 6.5)
            circle(ctx, 0, 0, 18); fill_stroke(ctx, SKIN, INK, 4)
            ctx.restore()

    def _sleep_arms(self, ctx, p):
        c = self.col
        for s in (-1, 1):
            pts = [(s * 84, -150), (s * 106, -40), (s * 10, -46)]
            line(ctx, pts, INK, 40); line(ctx, pts, c, 31)
        ellipse(ctx, 0, -46, 60, 20); ctx.set_source_rgba(*shade(c, 0.85)); ctx.fill()

    def _zzz(self, ctx, p, t):
        a = p["zzz"]
        for i in range(3):
            ph = ((t * 0.55 + i / 3) % 1)
            x = 70 + ph * 70 + i * 6; y = -170 - ph * 120
            draw_text(ctx, "Z", x, y, int(30 + i * 10), hexc("#bcd7ff"), "K", alpha=a * math.sin(math.pi * ph))

    def _sweat(self, ctx, p):
        a = p["sweat"]
        ctx.save(); ctx.translate(92, HEAD_Y - 40)
        ctx.move_to(0, -18); ctx.curve_to(12, 0, 12, 14, 0, 14); ctx.curve_to(-12, 14, -12, 0, 0, -18); ctx.close_path()
        ctx.set_source_rgba(0.6, 0.85, 1, 0.9 * a); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], a); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()


# --------------------------------------------------------------------- signature actions
def signature(cid, p, k):
    """Apply signature gesture with progress k (0..1) to pose dict p (in place)."""
    if k <= 0 or k >= 1:
        return p
    up = ease(lin(k, 0, 0.35)); down = ease(lin(k, 0.72, 1.0)); act = lin(k, 0.35, 0.72)
    w = up * (1 - down)
    if cid == "ryo":
        tgt = (12, HEAD_Y + 46 - 8 * ease(act))
        p["hr"] = lerp2(REST["r"], tgt, w); p["hr_shape"] = "point"; p["hr_dir"] = -math.pi / 2 - 0.35; p["hr_elbow"] = "down"
        p["head_dy"] = -2 * w
    elif cid == "akira":
        kx, ky = 88, HEAD_Y - 26
        p["hr"] = lerp2(REST["r"], (kx + 6 + 16 * math.sin(act * math.pi), ky + 8), w)
        p["hl"] = lerp2(REST["l"], (-86 - 6 * math.sin(act * math.pi), ky + 2), w)
        p["band_pull"] = math.sin(act * math.pi) * w
        p["expr"] = "determined"
    elif cid == "miho":
        tgt = (-66, HEAD_Y - 50 + 4 * math.sin(act * math.pi))
        p["hl"] = lerp2(REST["l"], tgt, w)
        p["tilt"] = -0.08 * w
        p["expr"] = "calm"
    elif cid == "takuya":
        tgt = (52, HEAD_Y - 22 + 8 * ease(act))
        p["hr"] = lerp2(REST["r"], tgt, w)
        p["brim_dy"] = 5 * math.sin(act * math.pi) * w
    return p

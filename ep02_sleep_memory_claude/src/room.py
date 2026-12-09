"""The fixed classroom/lab world: wall, bookshelves, wall clock, chairs, long desk, nameplates, lamps."""
import math, random
import cairo
from common import RS
from common import *

DESK_Y = 700          # desk top edge (world)
DESK_X0, DESK_X1 = 150, 1770
LAMP_X = [572, 970, 1364]


def _wall(ctx):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *shade(WALL2, 1.0))
    g.add_color_stop_rgba(0.55, *WALL1)
    g.add_color_stop_rgba(1, *BG)
    ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()
    # vertical wall panels
    for i, x in enumerate(range(200, 1720, 190)):
        rrect(ctx, x + 12, 300, 166, 330, 10)
        ctx.set_source_rgba(*shade(WALL2, 0.86)); ctx.fill_preserve()
        ctx.set_source_rgba(*shade(WALL2, 1.12)); ctx.set_line_width(2); ctx.stroke()
    # moulding rail
    ctx.rectangle(180, 272, 1560, 14); ctx.set_source_rgba(*shade(WALL2, 1.18)); ctx.fill()
    ctx.rectangle(180, 286, 1560, 4); ctx.set_source_rgba(*shade(WALL1, 0.7)); ctx.fill()
    # soft light from the top centre
    radial_glow(ctx, 960, 40, 900, hexc("#3a5378"), 0.35)


def _bookshelf(ctx, x0, x1, seed):
    rnd = random.Random(seed)
    top, bot = 70, 720
    ctx.rectangle(x0, top, x1 - x0, bot - top)
    fill_stroke(ctx, shade(WOOD_DARK, 0.62), INK, 4)
    ctx.rectangle(x0 + 14, top + 14, x1 - x0 - 28, bot - top - 28)
    ctx.set_source_rgba(*shade(WOOD_DARK, 0.32)); ctx.fill()
    spines = ["#4a6fa5", "#7b4b6a", "#3f7f6e", "#b08a3e", "#8c5a44", "#5c6a8a", "#6e8a4a", "#a2584b", "#516d8c", "#3e5677"]
    nshelf = 5
    sh = (bot - top - 28) / nshelf
    for s in range(nshelf):
        y_b = top + 14 + sh * (s + 1)
        x = x0 + 18
        while x < x1 - 30:
            bw = rnd.randint(14, 26); bh = rnd.uniform(0.55, 0.86) * sh
            if rnd.random() < 0.08:
                x += rnd.randint(10, 24); continue
            c = shade(hexc(rnd.choice(spines)), rnd.uniform(0.62, 0.85))
            tilt = 0
            ctx.rectangle(x, y_b - bh - 6, bw, bh)
            ctx.set_source_rgba(*c); ctx.fill_preserve()
            ctx.set_source_rgba(*shade(c, 0.6)); ctx.set_line_width(2); ctx.stroke()
            ctx.rectangle(x + 3, y_b - bh + 10, bw - 6, 3); ctx.set_source_rgba(*shade(c, 1.25)); ctx.fill()
            x += bw + 2
        ctx.rectangle(x0 + 10, y_b - 6, x1 - x0 - 20, 12)
        ctx.set_source_rgba(*shade(WOOD, 0.75)); ctx.fill()


def clock_face(ctx, cx, cy, r):
    circle(ctx, cx, cy, r + 8); fill_stroke(ctx, hexc("#3b4f70"), INK, 5)
    circle(ctx, cx, cy, r); fill_stroke(ctx, hexc("#eef1f5"), None)
    for i in range(12):
        a = i * math.pi / 6
        r0 = r * (0.78 if i % 3 == 0 else 0.86)
        line(ctx, [(cx + math.sin(a) * r0, cy - math.cos(a) * r0), (cx + math.sin(a) * r * 0.94, cy - math.cos(a) * r * 0.94)],
             hexc("#2a3446"), 5 if i % 3 == 0 else 3)


def clock_hands(ctx, cx, cy, r, hours, col=hexc("#1f2a3c")):
    """hours: float clock time (e.g. 23.833)"""
    m = (hours % 1) * 60
    ah = (hours % 12) / 12 * 2 * math.pi
    am = m / 60 * 2 * math.pi
    line(ctx, [(cx, cy), (cx + math.sin(ah) * r * 0.52, cy - math.cos(ah) * r * 0.52)], col, r * 0.11)
    line(ctx, [(cx, cy), (cx + math.sin(am) * r * 0.78, cy - math.cos(am) * r * 0.78)], col, r * 0.07)
    circle(ctx, cx, cy, r * 0.08); ctx.set_source_rgba(*hexc("#d9603b")); ctx.fill()


def _chair(ctx, x):
    rrect(ctx, x - 118, 470, 236, 260, 34)
    fill_stroke(ctx, hexc("#2d2f3d"), INK, 4)
    rrect(ctx, x - 98, 488, 196, 220, 26)
    ctx.set_source_rgba(*hexc("#363a4c")); ctx.fill()


def _desk(ctx):
    # top surface (slight perspective)
    ctx.move_to(DESK_X0 + 30, DESK_Y - 26); ctx.line_to(DESK_X1 - 30, DESK_Y - 26)
    ctx.line_to(DESK_X1, DESK_Y + 12); ctx.line_to(DESK_X0, DESK_Y + 12); ctx.close_path()
    g = cairo.LinearGradient(0, DESK_Y - 26, 0, DESK_Y + 12)
    g.add_color_stop_rgba(0, *shade(WOOD_TOP, 1.08)); g.add_color_stop_rgba(1, *WOOD_TOP)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    # front panel
    ctx.rectangle(DESK_X0, DESK_Y + 12, DESK_X1 - DESK_X0, H - DESK_Y)
    g = cairo.LinearGradient(0, DESK_Y + 12, 0, H)
    g.add_color_stop_rgba(0, *WOOD); g.add_color_stop_rgba(1, *shade(WOOD_DARK, 0.7))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(DESK_X0, DESK_Y + 12, DESK_X1 - DESK_X0, 10); ctx.set_source_rgba(*shade(WOOD_DARK, 0.8)); ctx.fill()
    rnd = random.Random(7)
    for i in range(16):
        y = DESK_Y + 40 + i * 22 + rnd.uniform(-5, 5)
        ctx.move_to(DESK_X0 + 10, y)
        for x in range(DESK_X0 + 10, DESK_X1 - 10, 60):
            ctx.line_to(x, y + math.sin(x * 0.01 + i) * 3)
        ctx.set_source_rgba(*shade(WOOD_DARK, 0.9)[:3], 0.25); ctx.set_line_width(2); ctx.stroke()
    # seat dividers on the front panel
    for x in [572, 970, 1364]:
        ctx.rectangle(x - 3, DESK_Y + 22, 6, H); ctx.set_source_rgba(*shade(WOOD_DARK, 0.6)[:3], 0.6); ctx.fill()


def nameplates(ctx, alpha=1.0):
    if alpha <= 0.01:
        return
    ctx.push_group()
    for cid in ORDER:
        x = SEAT_X[cid]
        rrect(ctx, x - 82, DESK_Y + 44, 164, 50, 14)
        fill_stroke(ctx, shade(COL[cid], 0.9), INK, 3.5)
        draw_text(ctx, CHAR[cid]["name"], x, DESK_Y + 69, 30, TEXT, "K")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)


def draw_lamp(ctx, x, on=1.0, aim=0.0, glow_r=430):
    """Desk lamp standing on desk at x. aim: -1..1 tilts the shade toward a seat."""
    base_y = DESK_Y - 22
    if on > 0.01:
        # light pool
        tx = x + aim * 170
        g = cairo.RadialGradient(tx, DESK_Y - 40, 10, tx, DESK_Y - 40, glow_r)
        g.add_color_stop_rgba(0, 1.0, 0.86, 0.55, 0.30 * on)
        g.add_color_stop_rgba(1, 1.0, 0.86, 0.55, 0)
        ctx.set_source(g); ctx.rectangle(tx - glow_r, DESK_Y - glow_r - 40, glow_r * 2, glow_r * 2); ctx.fill()
    ellipse(ctx, x, base_y + 6, 34, 10); fill_stroke(ctx, hexc("#39404f"), INK, 3)
    hx, hy = x + aim * 34, base_y - 170
    line(ctx, [(x, base_y), (x - 6, base_y - 90), (hx, hy)], INK, 13)
    line(ctx, [(x, base_y), (x - 6, base_y - 90), (hx, hy)], hexc("#56607a"), 7)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(aim * 0.55)
    ctx.move_to(-46, 34); ctx.line_to(-24, -14); ctx.line_to(24, -14); ctx.line_to(46, 34); ctx.close_path()
    fill_stroke(ctx, hexc("#3a6e8f"), INK, 4)
    if on > 0.01:
        ellipse(ctx, 0, 34, 40, 8); ctx.set_source_rgba(1, 0.93, 0.7, 0.4 + 0.6 * on); ctx.fill()
    ctx.restore()


class Layers:
    """Pre-rendered static layers at 2x, re-rasterised per camera and cached."""
    S = int(2 * RS)

    def __init__(self):
        self.back = self._make(self._draw_back)
        self.front = self._make(self._draw_front)
        self.cache = {}

    def _make(self, fn):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * self.S, H * self.S)
        c = cairo.Context(s); c.scale(self.S, self.S); fn(c)
        return s

    def _draw_back(self, c):
        _wall(c)
        _bookshelf(c, 0, 196, 3)
        _bookshelf(c, 1724, 1920, 11)
        clock_face(c, 960, 150, 74)
        for cid in ORDER:
            _chair(c, SEAT_X[cid])

    def _draw_front(self, c):
        _desk(c)

    def get(self, name, cam):
        key = (name,) + tuple(round(v, 2) for v in cam)
        if key in self.cache:
            return self.cache[key]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * RS), int(H * RS))
        c = cairo.Context(surf)
        c.scale(RS, RS)
        apply_cam(c, cam)
        c.scale(1 / self.S, 1 / self.S)
        c.set_source_surface(getattr(self, name), 0, 0)
        c.get_source().set_filter(cairo.FILTER_GOOD)
        c.paint()
        if len(self.cache) > (40 if RS == 1 else 10):
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = surf
        return surf


def apply_cam(ctx, cam):
    z, wx, wy, sx, sy = cam
    ctx.translate(sx, sy); ctx.scale(z, z); ctx.translate(-wx, -wy)


CAM_FULL = (1.0, 960, 540, 960, 540)


def cam_focus(cid_or_x, z=1.65, sx=560, sy=470, wy=560):
    x = SEAT_X[cid_or_x] if isinstance(cid_or_x, str) else cid_or_x
    return (z, x, wy, sx, sy)


def cam_lerp(c1, c2, t):
    t = ease(t)
    # interpolate zoom geometrically
    z = c1[0] * (c2[0] / c1[0]) ** t
    return (z,) + tuple(lerp(c1[i], c2[i], t) for i in range(1, 5))


def paint_layer(ctx, surf):
    """paint a pre-rasterised (output-resolution) layer in screen space."""
    ctx.save(); ctx.scale(1 / RS, 1 / RS)
    ctx.set_source_surface(surf, 0, 0); ctx.paint()
    ctx.restore()

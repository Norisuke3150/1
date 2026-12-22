"""TikTok用アイコン(1080x1080)。YouTubeと同じ赤地・クリームの椅子を、小さい表示でもつぶれないよう大きく太めに描き直したもの。"""
import os, cairo
S = 1080; HERE = os.path.dirname(os.path.abspath(__file__))
CREAM, DARK = (0.980, 0.941, 0.871), (0.45, 0.08, 0.06)


def rline(c, pts, w):
    """太い線(角を丸める)"""
    c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()


def rpoly(c, pts, r):
    n = len(pts); c.new_path(); m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    c.move_to(*m(pts[-1], pts[0]))
    for i in range(n):
        q = r[i] if isinstance(r, (list, tuple)) else r
        p, b, e = pts[i], pts[i - 1], pts[(i + 1) % n]
        def toward(o):
            l = ((o[0] - p[0]) ** 2 + (o[1] - p[1]) ** 2) ** .5; k = min(q / l, .5); return p[0] + (o[0] - p[0]) * k, p[1] + (o[1] - p[1]) * k
        a, d = toward(b), toward(e); c.line_to(*a)
        c.curve_to(a[0] + (p[0] - a[0]) * .6, a[1] + (p[1] - a[1]) * .6, d[0] + (p[0] - d[0]) * .6, d[1] + (p[1] - d[1]) * .6, *d)
    c.close_path()


def chair(c, col):
    c.set_source_rgb(*col)
    rline(c, [(887, 160), (798, 500), (798, 1318)], 88); c.arc(887, 144, 46, 0, 7); c.fill()                       # 後ろ脚〜背
    rpoly(c, [(752, 1250), (844, 1250), (858, 1322), (738, 1322)], 10); c.fill()
    rline(c, [(790, 430), (410, 850)], 92)                                    # 斜めの支え
    rpoly(c, [(300, 832), (876, 832), (876, 936), (200, 936)], 14); c.fill()  # 座面の枠
    c.set_line_width(80); c.move_to(300, 896); c.curve_to(190, 890, 182, 910, 166, 1000); c.line_to(112, 1318); c.stroke()   # 前脚
    rpoly(c, [(78, 1250), (166, 1250), (158, 1322), (56, 1322)], 10); c.fill()
    rpoly(c, [(66, 736), (480, 736), (380, 894), (66, 894)], [80, 6, 6, 72]); c.fill()   # 座面
    rpoly(c, [(778, 96), (935, 96), (842, 436), (700, 436)], [120, 50, 50, 36]); c.fill()   # 背もたれ


def main():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, S, S); c = cairo.Context(s)
    g = cairo.RadialGradient(S / 2, S * .42, 60, S / 2, S / 2, S * .75)
    g.add_color_stop_rgb(0, .82, .19, .13); g.add_color_stop_rgb(1, .69, .13, .08); c.set_source(g); c.paint()
    k = .625; c.translate(S / 2 - 497 * k, S / 2 - 16 - 709 * k); c.scale(k, k)
    c.push_group(); c.translate(14, 18); chair(c, DARK); c.pop_group_to_source(); c.paint_with_alpha(.35)
    chair(c, CREAM)
    c.set_source_rgb(*DARK); c.arc(832, 190, 21, 0, 7); c.fill()
    c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(712, 437); c.line_to(812, 437); c.curve_to(830, 437, 840, 425, 846, 400); c.line_to(903, 180); c.stroke()
    c.set_line_width(8); c.move_to(462, 736); c.line_to(372, 834); c.line_to(480, 834); c.stroke()
    s.write_to_png(os.path.join(HERE, "tiktok_icon.png"))


main()

"""python3 preview5.py OUT.png t1 t2 ...  -> contact sheet (2 columns, 960px tiles)"""
import sys, cairo, importlib
from common5 import W, H
import timeline5 as TL
out = sys.argv[1]; ts = [float(x) for x in sys.argv[2:]]
cols = 2; tw, th = 960, 540; rows = (len(ts) + 1) // 2
sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, tw * cols, th * rows); sc = cairo.Context(sheet)
for i, t in enumerate(ts):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); TL.frame(c, t)
    sc.save(); sc.translate((i % 2) * tw, (i // 2) * th); sc.scale(0.5, 0.5); sc.set_source_surface(s, 0, 0); sc.paint(); sc.restore()
    sc.set_source_rgba(1, 1, 0.6, 1); sc.select_font_face("Sans"); sc.set_font_size(22); sc.move_to((i % 2) * tw + 10, (i // 2) * th + 28); sc.show_text(f"{t:.2f}")
sheet.write_to_png(out)

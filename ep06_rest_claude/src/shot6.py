"""render given (cut, local time) pairs: python3 shot6.py s1_c01:40 s2_c06:60 ..."""
import sys, os
from scenes6 import *
E = Engine()
P = {p: Part(E, p) for p in PLAN}
for a in sys.argv[1:]:
    k, tl = a.split(":")
    for p, PP in P.items():
        for s in PP.segs:
            if s.key == k:
                if tl.startswith("L"):     # L<idx>[a|b][+off]
                    import re
                    m = re.match(r"L(\d+)([ab])([+-][\d.]+)?", tl)
                    tt = s.L(int(m.group(1)), m.group(2)) + float(m.group(3) or 0)
                else:
                    tt = float(tl)
                PP.render(s.t0 + tt).write_to_png(f"/tmp/claude-0/s/626351437276/scratchpad/shot_{k}_{tl}.png")

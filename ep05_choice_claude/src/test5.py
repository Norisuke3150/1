import sys, traceback
from scenes5 import *
E = Engine()
which = sys.argv[1:] 
errs = 0
for part in ("pre", "main"):
    P = Part(E, part)
    for s in P.segs:
        if which and s.key not in which: continue
        for f in (0.15, 0.5, 0.85):
            t = s.t0 + s.dur * f
            try:
                surf = P.render(t)
                if f == 0.5 or which: surf.write_to_png(f"../build/stills/{s.key}_{int(f*100):02d}.png")
            except Exception as e:
                errs += 1
                print(s.key, f, "ERR", repr(e)); traceback.print_exc(limit=-2)
                break
print("segs", {p: len(Part(E,p).segs) for p in ("pre","main")}, "errors", errs)

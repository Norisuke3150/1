"""Stills for checking: python test7.py [vid ...] -> build/stills/<vid>_<part>_<t>.png ; no args = every visual at 85% of its span."""
import os, sys
from engine import Engine
from scenes7 import Part
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "stills")
os.makedirs(OUT, exist_ok=True)
E = Engine()
P = {p: Part(E, p) for p in ("pre", "main")}
want = sys.argv[1:]
for p, part in P.items():
    for v in part.vis:
        if want and v.id not in want and not any(w.startswith("@") for w in want):
            continue
        fr = [0.85]
        for f in fr:
            t = v.t0 + (v.t1 - v.t0) * f
            s = part.render(t)
            s.write_to_png(os.path.join(OUT, f"{v.id}_{p}_{t:07.2f}.png"))
            print(v.id, p, round(t, 2), flush=True)
for w in want:
    if w.startswith("@"):
        p, t = w[1:].split(":")
        P[p].render(float(t)).write_to_png(os.path.join(OUT, f"at_{p}_{float(t):07.2f}.png")); print("at", p, t)

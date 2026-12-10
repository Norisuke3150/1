"""ep07 checks: render every cut at several times (errors), write stills, check subtitles fit (<=2 lines, <=18 chars/line, width)."""
import sys, os, traceback
from scenes7 import *

E = Engine()
which = [a for a in sys.argv[1:] if not a.startswith("-")]
dense = "-dense" in sys.argv
os.makedirs(os.path.join(ROOT, "build", "stills"), exist_ok=True)
errs = 0
for part in ("pre", "main"):
    P = Part(E, part)
    for s in P.segs:
        if which and s.key not in which:
            continue
        ts = [s.t0 + s.dur * f for f in (0.02, 0.15, 0.5, 0.85, 0.98)]
        if dense or which:
            n = max(2, int(s.dur / 1.0))
            ts = [s.t0 + s.dur * i / n for i in range(n)] + [s.t1 - 0.02]
        for j, t in enumerate(ts):
            try:
                surf = P.render(t)
                if which or j == 2:
                    surf.write_to_png(os.path.join(ROOT, "build", "stills", f"{s.key}_{t - s.t0:06.2f}.png"))
            except Exception as e:
                errs += 1
                print(s.key, round(t - s.t0, 2), "ERR", repr(e)); traceback.print_exc(limit=-3)
                break
bad = 0
for p in PLAN:
    for a, b, text, spk in SUBS[p]:
        ls = text.split("\n")
        tw, th, pw, ph = sub_geom(text)
        if len(ls) > 2 or max(len(l) for l in ls) > 18 or tw + 96 > SUB_MAXW or b - a < 0.3:
            bad += 1; print("SUB", p, round(a, 2), repr(text), len(ls), max(len(l) for l in ls), tw, round(b - a, 2))
print("segs", {p: len(Part(E, p).segs) for p in PLAN}, "render errors", errs, "subtitle problems", bad,
      "chunks", sum(len(SUBS[p]) for p in PLAN))

"""python3 preview.py S02 3.0 12.5 ...  -> build/preview/S02_t003.0.png"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Engine
from common import ROOT
import scenes_all
E = Engine()
sid = sys.argv[1]
sc = scenes_all.SCENE_CLASSES[sid](E)
PV = os.environ.get("PV", "build/preview")
os.makedirs(os.path.join(ROOT, PV), exist_ok=True)
ts = [float(x) for x in sys.argv[2:]] or [sc.dur * k / 5 for k in range(6)]
print(sid, "dur", round(sc.dur, 2))
for t in ts:
    s = sc.render_frame(min(t, sc.dur - 0.01))
    p = os.path.join(ROOT, PV, f"{sid}_t{t:06.2f}.png"); s.write_to_png(p); print(p)

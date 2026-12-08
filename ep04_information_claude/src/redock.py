"""ep04 final with the approved OP/ED (yotsunoseki_common/dock.py; ED = polished master)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "yotsunoseki_common"))
import numpy as np
import dock
import audio
import timeline4
from final4 import OUT, SCN, FR, part_audio
from common import ROOT

before = ["S01", "S02"]
after = [s for s in timeline4.ORDER if s not in before + ["OP", "ED"]]
part = lambda ss: [(s, os.path.join(SCN, f"{s}.mp4"), FR[s][1]) for s in ss]
a1, a2 = part_audio(before), part_audio(after)
mm = audio.master(np.concatenate([a1, a2]))
dock.dock(part(before), part(after), mm[: len(a1)], mm[len(a1):], os.path.join(OUT, f"ep04_完全版_{dock.stamp()}.mp4"),
          os.path.join(ROOT, "build"))

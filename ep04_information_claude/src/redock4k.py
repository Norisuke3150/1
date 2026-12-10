"""ep04 native-4K master: 4K scenes (render4k.py) + approved OP (upscaled) + ED v2.  python3 redock4k.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "yotsunoseki_common"))
import numpy as np
import dock
import audio
import timeline4
from final4 import OUT, FR, part_audio
from common import ROOT

SCN4 = os.path.join(ROOT, "build", "scenes_4k")
ED = os.path.join(dock.HERE, "build", "四つの席_ED_v2_4k.mp4")
before = ["S01", "S02"]
after = [s for s in timeline4.ORDER if s not in before + ["OP", "ED"]]
part = lambda ss: [(s, os.path.join(SCN4, f"{s}.mp4"), FR[s][1]) for s in ss]
a1, a2 = part_audio(before), part_audio(after)
mm = audio.master(np.concatenate([a1, a2]))
dock.dock(part(before), part(after), mm[: len(a1)], mm[len(a1):], os.path.join(OUT, f"ep04_完全版_4K_{dock.stamp()}.mp4"),
          os.path.join(ROOT, "build"), crf=os.environ.get("CRF", "15"), size=(3840, 2160), ed_override=ED,
          preset=os.environ.get("PRESET", "medium"))

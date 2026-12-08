"""ep03 re-dock with the approved OP/ED (yotsunoseki_common/dock.py). Old common OP/ED and the S18_ED narration/subtitles are dropped."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "yotsunoseki_common"))
import numpy as np
import dock
import audio
from final3 import OUT, SCN, BEFORE_OP, AFTER_OP, part_audio
from common import ROOT

part = lambda ss: [(s, os.path.join(SCN, f"{s}.mp4"), dock.nframes(os.path.join(SCN, f"{s}.mp4"))) for s in ss]
b, a = part(BEFORE_OP), part(AFTER_OP)
a1, a2 = part_audio(BEFORE_OP), part_audio(AFTER_OP)
mm = audio.master(np.concatenate([a1, a2]))
dock.dock(b, a, mm[: len(a1)], mm[len(a1):], os.path.join(OUT, f"ep03_完全版_新OPED_{dock.stamp()}.mp4"), os.path.join(ROOT, "build"))

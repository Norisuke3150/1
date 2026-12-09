"""ep02 — native 4K master: scenes rendered at 3840x2160 (render4k.py), approved OP (upscaled from its 910x512 master),
ED v2 (natively drawn, press/ripple/click on one frame).  python3 redock4k.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "yotsunoseki_common"))
import numpy as np
import dock
import audio
from assemble import OUT, AUD, CLIPS
from common import ROOT

SCN = os.path.join(ROOT, "build", "scenes_4k")
SR, FPS = dock.SR, dock.FPS
ED = os.path.join(dock.HERE, "build", "四つの席_ED_v2_4k.mp4")
s1, s2 = CLIPS["clip_1"]["scenes"], CLIPS["clip_2"]["scenes"]
part = lambda ss: [(s, os.path.join(SCN, f"{s}.mp4"), dock.nframes(os.path.join(SCN, f"{s}.mp4"))) for s in ss]
b, a = part(s1), part(s2)
fit = lambda x, n: np.pad(x, (0, max(0, n - len(x))))[:n]
a1 = fit(audio.read_wav(os.path.join(AUD, "clip_1_master.wav")), sum(n for *_, n in b) * SR // FPS)
a2 = fit(audio.read_wav(os.path.join(AUD, "clip_2_master.wav")), sum(n for *_, n in a) * SR // FPS)
dock.dock(b, a, a1, a2, os.path.join(OUT, f"ep02_完全版_4K_{dock.stamp()}.mp4"), os.path.join(ROOT, "build"),
          crf=os.environ.get("CRF", "14"), size=(3840, 2160), ed_override=ED, preset=os.environ.get("PRESET","medium"))

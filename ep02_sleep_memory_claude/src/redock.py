"""ep02 re-dock with the approved OP/ED (yotsunoseki_common/dock.py). Old common OP/ED and the S19 ED narration are dropped."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "yotsunoseki_common"))
import dock
import audio
from assemble import OUT, AUD, SCN, CLIPS
from common import ROOT

SR, FPS = dock.SR, dock.FPS
s1, s2 = CLIPS["clip_1"]["scenes"], CLIPS["clip_2"]["scenes"]
part = lambda ss: [(s, os.path.join(SCN, f"{s}.mp4"), dock.nframes(os.path.join(SCN, f"{s}.mp4"))) for s in ss]
b, a = part(s1), part(s2)
fit = lambda x, n: __import__("numpy").pad(x, (0, max(0, n - len(x))))[:n]
a1 = fit(audio.read_wav(os.path.join(AUD, "clip_1_master.wav")), sum(n for *_, n in b) * SR // FPS)
a2 = fit(audio.read_wav(os.path.join(AUD, "clip_2_master.wav")), sum(n for *_, n in a) * SR // FPS)
dock.dock(b, a, a1, a2, os.path.join(OUT, f"ep02_完全版_新OPED_{dock.stamp()}.mp4"), os.path.join(ROOT, "build"))

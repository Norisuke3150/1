"""ep07 (シャープ) audio assembly -> build/audio/{pre,main}.wav + build/plan.json
Each cue WAV: lead/trail silence trimmed (keep 60 ms), levelled to -17.5 LUFS, limited to -1.5 dBTP, 20 ms fades.
Gaps: 0.3 s inside a block, 0.6 s between blocks, 1.4 s before a chapter title cue. pre = B001-B005 (hook, before OP)."""
import json, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
import audio
from cues import CUES, ROOT

A = os.path.join(ROOT, "assets", "audio")
SR = 24000
LUFS, TP = -17.5, -1.5
METER = pyln.Meter(SR)
FADE = 0.02
GAP_CUE, GAP_BLOCK, GAP_CHAPTER = 0.3, 0.6, 1.4
CHAPTER_CUES = {"B009_01", "B017_01", "B028_01", "B042_01", "B054_01"}
PRE_END = "B005_02"
TAIL = 2.5


def trim(x, keep=0.06):
    hop = int(0.01 * SR); n = len(x) // hop
    e = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1) + 1e-12))
    v = np.where(e > e.max() - 42)[0]
    a = max(0, v[0] * hop - int(keep * SR)); b = min(len(x), (v[-1] + 1) * hop + int(keep * SR))
    return x[a:b], a / SR, (len(x) - b) / SR


def measure(x):
    if len(x) / SR >= 3.0:
        return METER.integrated_loudness(x)
    reps = int(np.ceil(3.2 * SR / len(x)))
    return METER.integrated_loudness(np.tile(x, reps))


def level(x):
    g = LUFS - measure(x)
    y = x * audio.db(g)
    y = audio.limiter(y, TP, 0.004, 0.06)
    f = int(FADE * SR)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y, g


def build():
    os.makedirs(os.path.join(ROOT, "build", "audio"), exist_ok=True)
    plan = {"pre": {"cues": []}, "main": {"cues": []}}
    bufs = {"pre": [], "main": []}
    t = {"pre": 0.0, "main": 0.0}
    part = "pre"; prev = None; report = []
    for c in CUES:
        x, sr = sf.read(os.path.join(A, c["file"])); assert sr == SR and x.ndim == 1
        x, lead, trail = trim(x)
        y, g = level(x)
        if prev is not None:
            gap = GAP_CHAPTER if c["id"] in CHAPTER_CUES else GAP_BLOCK if c["block"] != prev["block"] else GAP_CUE
            bufs[part].append(np.zeros(int(round(gap * SR)))); t[part] += round(gap * SR) / SR
        t0 = t[part]
        bufs[part].append(y); t[part] += len(y) / SR
        plan[part]["cues"].append(dict(id=c["id"], t0=round(t0, 4), t1=round(t[part], 4)))
        report.append((c["id"], c["spk"], round(len(y) / SR, 2), round(lead, 2), round(trail, 2), round(g, 1)))
        prev = c
        if c["id"] == PRE_END:
            bufs[part].append(np.zeros(int(0.6 * SR))); t[part] += 0.6
            part, prev = "main", None
            bufs[part].append(np.zeros(int(0.5 * SR))); t[part] = 0.5
    bufs["main"].append(np.zeros(int(TAIL * SR))); t["main"] += TAIL
    for p in ("pre", "main"):
        x = np.concatenate(bufs[p])
        sf.write(os.path.join(ROOT, "build", "audio", p + ".wav"), x, SR, subtype="PCM_16")
        plan[p]["dur"] = round(len(x) / SR, 4)
        print(p, plan[p]["dur"], "s", "LUFS", round(METER.integrated_loudness(x), 2), "TP", round(audio.true_peak_db(x), 2))
    json.dump(plan, open(os.path.join(ROOT, "build", "plan.json"), "w"), indent=1)
    with open(os.path.join(ROOT, "build", "audio_report.tsv"), "w") as f:
        f.write("cue\tspk\tdur\tlead_trim\ttrail_trim\tgain_db\n")
        for r in report:
            f.write("\t".join(map(str, r)) + "\n")


if __name__ == "__main__":
    build()

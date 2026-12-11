"""Robust line bounds: split each clip at pauses, ASR every piece, then assign consecutive pieces to the clip's lines by DP
on text similarity.  -> build/bounds.json {clip: {dur, lines: [{line_id, ref, st, en, score}]}}
python3 src/segalign6.py MODEL_DIR"""
import json, os, sys, difflib, re
from collections import OrderedDict
import numpy as np, soundfile as sf
import sherpa_onnx
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "audio")
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=os.path.join(sys.argv[1], "model.int8.onnx"),
                                                     tokens=os.path.join(sys.argv[1], "tokens.txt"), language="ja", use_itn=False, num_threads=4)
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　ー〜―-")
DIG = "〇一二三四五六七八九"


def k4(n):
    out = ""
    for v, u in ((1000, "千"), (100, "百"), (10, "十")):
        d, n = divmod(n, v)
        if d:
            out += ("" if d == 1 else DIG[d]) + u
    return out + (DIG[n] if n else "")


def num2kanji(s):
    def f(m):
        n = int(m.group(0).replace(",", ""))
        if n == 0:
            return "ゼロ"
        man, rest = divmod(n, 10000)
        return (k4(man) + "万" if man else "") + k4(rest)
    return re.sub(r"\d[\d,]*", f, s.replace("%", "パーセント").replace("SNS", "エスエヌエス"))


def nz(s):
    o = []
    for c in s:
        if c in PUNCT:
            continue
        k = ord(c)
        o.append(chr(k - 0x60) if 0x30A1 <= k <= 0x30F6 else c)
    return "".join(o)


def speech_runs(x, sr, min_sil):
    hop = int(sr * 0.01); n = len(x) // hop
    e = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, 1) + 1e-12))
    voiced = e > -42
    runs, i = [], 0
    while i < n:
        if voiced[i]:
            j = i
            while j < n and voiced[j]:
                j += 1
            runs.append([i, j]); i = j
        else:
            i += 1
    merged = []
    for a, b in runs:                       # join runs separated by short gaps
        if merged and (a - merged[-1][1]) * 0.01 < min_sil:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    merged = [r for r in merged if (r[1] - r[0]) >= 4]          # drop clicks < 40 ms
    return [(a * 0.01, b * 0.01) for a, b in merged]


def asr(x, sr, a, b):
    st = rec.create_stream(); st.accept_waveform(sr, x[max(0, int((a - 0.05) * sr)):int((b + 0.05) * sr)].astype(np.float32))
    rec.decode_stream(st)
    return nz(re.sub(r"<[^>]*>", "", st.result.text))


def sim(h, refs):
    best = 0.0
    for r in refs:
        if not r:
            continue
        m = sum(b.size for b in difflib.SequenceMatcher(None, r, h, autojunk=False).get_matching_blocks())
        best = max(best, 2 * m / (len(r) + len(h)) if h else 0.0)
    return best


def assign(texts, lines):
    refs = [(nz(l["tts_text"].replace("<short pause>", "")), nz(num2kanji(l["display_text"]))) for l in lines]
    n, m = len(texts), len(lines)
    NEG = -1e9
    dp = np.full((n + 1, m + 1), NEG); bk = {}
    dp[0, 0] = 0
    for k in range(1, m + 1):
        for j in range(1, n + 1):
            for i in range(max(0, j - 12), j):
                if dp[i, k - 1] <= NEG / 2:
                    continue
                h = "".join(texts[i:j])
                s = sim(h, refs[k - 1]) * max(len(refs[k - 1][0]), len(h))
                if dp[i, k - 1] + s > dp[j, k]:
                    dp[j, k] = dp[i, k - 1] + s; bk[(j, k)] = i
    out, j = [], n
    for k in range(m, 0, -1):
        i = bk[(j, k)]; out.append((i, j)); j = i
    return out[::-1]


def main():
    S = json.load(open(os.path.join(ROOT, "script.json")))
    clips = OrderedDict()
    for s in S["sections"]:
        for c in s["cuts"]:
            for l in c["lines"]:
                r = l["audio_ref"]
                if r.startswith("SUB"):
                    continue
                clips.setdefault(f"ep8_narr_{r[1]}" if r[0] == "N" else f"ep8_{r}", []).append(l)
    res = {}
    for key, lines in clips.items():
        x, sr = sf.read(os.path.join(A, key + ".wav"))
        for ms in ((0.30, 0.20, 0.12) if key.startswith("ep8_narr") else (0.20, 0.12, 0.07)):
            runs = speech_runs(x, sr, ms)
            if len(runs) >= len(lines):
                break
        texts = [asr(x, sr, a, b) for a, b in runs]
        if len(runs) < len(lines):
            print("!! too few pieces", key, len(runs), len(lines)); continue
        asg = assign(texts, lines)
        L = []
        for (i, j), l in zip(asg, lines):
            h = "".join(texts[i:j])
            sc = sim(h, (nz(l["tts_text"]), nz(num2kanji(l["display_text"]))))
            L.append(dict(line_id=l["line_id"], ref=l["audio_ref"], st=round(runs[i][0], 3), en=round(runs[j - 1][1], 3), score=round(sc, 2), hyp=h))
        res[key] = dict(dur=len(x) / sr, lines=L)
        bad = [(d["line_id"], d["score"], d["hyp"]) for d in L if d["score"] < 0.55]
        print(key, len(runs), "pieces", len(lines), "lines", "min", min(d["score"] for d in L), bad if bad else "", flush=True)
    json.dump(res, open(os.path.join(ROOT, "build", "bounds.json"), "w"), ensure_ascii=False, indent=1)


main()

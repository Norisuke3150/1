"""Line timing for ep06: SenseVoice char timestamps aligned to each clip's tts_text.
python3 src/align6.py MODEL_DIR -> build/align.json  {clip: {dur, sils, lines:[{line_id,t0,t1,cover}], cover}}
clip = ep6_narr_1..6 (all N lines of the block) / ep6_Dxx / ep6_Sxx"""
import json, os, sys, difflib, re
from collections import OrderedDict
import numpy as np, soundfile as sf
import sherpa_onnx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "audio")
MODEL = sys.argv[1]
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=os.path.join(MODEL, "model.int8.onnx"),
                                                     tokens=os.path.join(MODEL, "tokens.txt"), language="ja", use_itn=False, num_threads=4)
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　ー〜―-")
KANJI = {"〇": "0", "一": "1", "二": "2", "三": "3", "四": "4", "五": "5", "六": "6", "七": "7", "八": "8", "九": "9"}


def nz(c):
    o = ord(c); c = KANJI.get(c, c)
    return chr(o - 0x60) if 0x30A1 <= o <= 0x30F6 else c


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


def silences(x, sr, thr_db=-42, min_d=0.12):
    hop = int(sr * 0.01); n = len(x) // hop
    e = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, 1) + 1e-12)
    sil = 20 * np.log10(e) < thr_db
    out, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_d:
                out.append((round(i * 0.01, 3), round(j * 0.01, 3)))
            i = j
        else:
            i += 1
    return out


def asr(x, sr, sils):
    cuts, last = [0.0], 0.0
    for a, b in sils:
        mid = (a + b) / 2
        if mid - last > 8:
            cuts.append(mid); last = mid
    cuts.append(len(x) / sr)
    chars = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        st = rec.create_stream(); st.accept_waveform(sr, x[int(a * sr):int(b * sr)].astype(np.float32)); rec.decode_stream(st)
        r = st.result
        for tok, t in zip(r.tokens, r.timestamps):
            if tok.startswith("<"):
                continue
            for c in tok:
                if c not in PUNCT:
                    chars.append((c, round(a + t, 3)))
    return chars


def main():
    S = json.load(open(os.path.join(ROOT, "script.json")))
    clips = OrderedDict()
    for s in S["sections"]:
        for c in s["cuts"]:
            for l in c["lines"]:
                r = l["audio_ref"]
                key = f"ep6_narr_{r[1]}" if r[0] == "N" else f"ep6_{r}"
                clips.setdefault(key, []).append(l)
    out = {}
    for key, lines in clips.items():
        x, sr = sf.read(os.path.join(A, key + ".wav"))
        dur = len(x) / sr; sils = silences(x, sr); hyp = asr(x, sr, sils)
        anc = []          # (line position k + frac, time)
        cov = {}
        for field in ("tts_text", "display_text"):
            ref, owner, frac = [], [], []
            for k, l in enumerate(lines):
                t = l["tts_text"].replace("<short pause>", "") if field == "tts_text" else num2kanji(l["display_text"])
                cs = [ch for ch in t if ch not in PUNCT]
                for q, ch in enumerate(cs):
                    ref.append(nz(ch)); owner.append(k); frac.append(k + q / max(1, len(cs) - 1) * 0.999)
            sm = difflib.SequenceMatcher(None, ref, [nz(c) for c, _ in hyp], autojunk=False)
            m = np.zeros(len(ref), bool)
            for b in sm.get_matching_blocks():
                m[b.a:b.a + b.size] = True
                anc += [(frac[b.a + q], hyp[b.b + q][1]) for q in range(b.size)]
            for k in range(len(lines)):
                idx = [i for i, o in enumerate(owner) if o == k]
                cov[k] = max(cov.get(k, 0), float(m[idx].mean()))
        anc.sort()
        keep = [(-0.001, 0.0)]
        for p, t in anc:
            if t >= keep[-1][1] and p > keep[-1][0]:
                keep.append((p, t))
        keep.append((len(lines), dur))
        P = np.array([p for p, _ in keep]); T = np.array([t for _, t in keep])
        tt = lambda p: float(np.interp(p, P, T))
        res = [dict(line_id=l["line_id"], ref=l["audio_ref"], t0=tt(k), t1=tt(k + 0.999), cover=round(cov[k], 2)) for k, l in enumerate(lines)]
        out[key] = dict(dur=dur, sils=sils, lines=res, cover=round(float(np.mean(list(cov.values()))), 3), hyp="".join(c for c, _ in hyp))
        lo = [r["line_id"] for r in res if r["cover"] < 0.6]
        print(key, round(dur, 2), "cover", out[key]["cover"], "low:" + ",".join(lo) if lo else "", flush=True)
    json.dump(out, open(os.path.join(ROOT, "build", "align.json"), "w"), ensure_ascii=False, indent=1)


main()

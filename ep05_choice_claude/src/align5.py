"""Line timing for ep05: SenseVoice char timestamps aligned to the script's tts_text.
python3 src/align5.py MODEL_DIR  -> build/align.json
  narration: {wav: [{line_id, speaker, t0, t1, cover}]}  (all lines of the section, incl. those later replaced)
  dialogue:  {wav: {chars:[...], sils:[...], dur}}"""
import json, os, sys, difflib
import numpy as np, soundfile as sf
import sherpa_onnx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "audio")
MODEL = sys.argv[1]
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=os.path.join(MODEL, "model.int8.onnx"),
                                                     tokens=os.path.join(MODEL, "tokens.txt"), language="ja", use_itn=False, num_threads=4)
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　ー〜―-")
KANJI = {"〇": "0", "一": "1", "二": "2", "三": "3", "四": "4", "五": "5", "六": "6", "七": "7", "八": "8", "九": "9"}
WAVS = ["01_intro", "02_ch1", "03_ch2", "04_ch3", "05_ch4", "06_outro"]


def kata2hira(c):
    o = ord(c)
    return chr(o - 0x60) if 0x30A1 <= o <= 0x30F6 else c


def nz(c):
    return kata2hira(KANJI.get(c, c))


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
        if mid - last > 10:
            cuts.append(mid); last = mid
    cuts.append(len(x) / sr)
    chars = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        st = rec.create_stream(); st.accept_waveform(sr, x[int(a * sr):int(b * sr)].astype(np.float32)); rec.decode_stream(st)
        r = st.result
        for tok, t in zip(r.tokens, r.timestamps):
            for c in tok:
                if c not in PUNCT and not tok.startswith("<"):
                    chars.append((c, round(a + t, 3)))
    return chars


def load(name):
    x, sr = sf.read(name)
    if x.ndim > 1:
        x = x.mean(1)
    return x, sr


def main():
    S = json.load(open(os.path.join(ROOT, "script.json")))
    out = {"narration": {}, "dialogue": {}}
    for sec, wn in zip(S["sections"], WAVS):
        x, sr = load(os.path.join(A, "narration", wn + ".wav"))
        dur = len(x) / sr
        sils = silences(x, sr)
        hyp = asr(x, sr, sils)
        lines = [l for c in sec["cuts"] for l in c["lines"]]
        ref, owner = [], []
        for k, l in enumerate(lines):
            for c in l["tts_text"]:
                if c not in PUNCT:
                    ref.append(nz(c)); owner.append(k)
        hn = [nz(c) for c, _ in hyp]
        sm = difflib.SequenceMatcher(None, ref, hn, autojunk=False)
        anchors = [(-1, 0.0)]
        for blk in sm.get_matching_blocks():
            for q in range(blk.size):
                anchors.append((blk.a + q, hyp[blk.b + q][1]))
        anchors.append((len(ref), dur))
        ai = np.array([a for a, _ in anchors], float); at = np.maximum.accumulate(np.array([t for _, t in anchors]))
        tch = np.interp(np.arange(len(ref)), ai, at)
        matched = np.zeros(len(ref), bool)
        for blk in sm.get_matching_blocks():
            matched[blk.a:blk.a + blk.size] = True
        res = []
        for k, l in enumerate(lines):
            idx = [i for i, o in enumerate(owner) if o == k]
            res.append(dict(line_id=l["line_id"], speaker=l["speaker"], text=l["tts_text"], t0=float(tch[idx[0]]), t1=float(tch[idx[-1]]),
                            cover=round(float(matched[idx].mean()), 2)))
        out["narration"][wn] = dict(dur=dur, sils=sils, lines=res, cover=round(float(matched.mean()), 3))
        print(wn, "cover", round(float(matched.mean()), 3), flush=True)
    for f in sorted(os.listdir(os.path.join(A, "dialogue"))):
        x, sr = load(os.path.join(A, "dialogue", f))
        sils = silences(x, sr)
        out["dialogue"][f[:-4]] = dict(dur=len(x) / sr, sils=sils, chars=asr(x, sr, sils))
    json.dump(out, open(os.path.join(ROOT, "build", "align.json"), "w"), ensure_ascii=False, indent=1)


main()

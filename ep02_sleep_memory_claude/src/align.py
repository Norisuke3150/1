"""Subtitle timing: SenseVoice (sherpa-onnx) char timestamps -> narration chars -> subtitle chunks.

Output: build/timing.json  {scene_id: {"dur": float, "chunks": [[start, end, text], ...]}}
Narration audio is never modified here; times are relative to the raw WAV start.
"""
import json, sys, os, re, difflib
import numpy as np, soundfile as sf
import sherpa_onnx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = sys.argv[1]  # dir of sherpa-onnx-sense-voice model

rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=os.path.join(MODEL, "model.int8.onnx"), tokens=os.path.join(MODEL, "tokens.txt"),
    language="ja", use_itn=False, num_threads=4)

KANJI = {"〇": "0", "一": "1", "二": "2", "三": "3", "四": "4", "五": "5", "六": "6", "七": "7", "八": "8", "九": "9"}
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　ー〜")


def norm(s):
    return [c for c in s if c not in PUNCT]


def silences(x, sr, thr_db=-40, min_d=0.18):
    hop = int(sr * 0.01)
    n = len(x) // hop
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(e)
    sil = db < thr_db
    out, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_d:
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def asr(x, sr, sils):
    # split at silences into <= 20s pieces
    cuts = [0.0]
    last = 0.0
    for a, b in sils:
        mid = (a + b) / 2
        if mid - last > 12:
            cuts.append(mid); last = mid
    cuts.append(len(x) / sr)
    chars = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        seg = x[int(a * sr):int(b * sr)].astype(np.float32)
        st = rec.create_stream(); st.accept_waveform(sr, seg); rec.decode_stream(st)
        r = st.result
        for tok, t in zip(r.tokens, r.timestamps):
            for c in tok:
                if c not in PUNCT and not c.startswith("<"):
                    chars.append((c, a + t))
    return chars


def main():
    script = json.load(open(os.path.join(ROOT, "script.json")))
    out = {}
    report = []
    for sc in script["scenes"]:
        if "subtitle_chunks" not in sc:
            if sc.get("wav_file"):
                x, sr = sf.read(os.path.join(ROOT, "assets", sc["wav_file"]))
                out[sc["id"]] = {"dur": len(x) / sr, "chunks": []}
            continue
        x, sr = sf.read(os.path.join(ROOT, "assets", sc["wav_file"]))
        dur = len(x) / sr
        sils = silences(x, sr)
        hyp = asr(x, sr, sils)
        # map narration chars -> time via alignment with ASR chars
        narr = norm(sc["narration"])
        narr_n = [KANJI.get(c, c) for c in narr]
        hyp_n = [KANJI.get(c, c) for c, _ in hyp]
        sm = difflib.SequenceMatcher(None, narr_n, hyp_n, autojunk=False)
        anchors = []
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                anchors.append((blk.a + k, hyp[blk.b + k][1]))
        anchors = [(-1, sils[0][1] if sils and sils[0][0] < 0.05 else 0.0)] + anchors + [(len(narr), dur)]
        ai = np.array([a for a, _ in anchors], float); at = np.array([t for _, t in anchors])
        at = np.maximum.accumulate(at)
        tchar = np.interp(np.arange(len(narr)), ai, at)
        cover = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(narr))
        # per raw-narration-char time
        raw = sc["narration"]; traw = []; j = 0
        for c in raw:
            traw.append(round(float(tchar[min(j, len(narr) - 1)]), 3))
            if c not in PUNCT:
                j += 1
        out[sc["id"]] = {"dur": dur, "narr": raw, "t": traw, "sils": [[round(a, 3), round(b, 3)] for a, b in sils], "asr_cover": round(cover, 3)}
        print(f"{sc['id']} cover={cover:.2f}", flush=True)
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "build", "chartimes.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

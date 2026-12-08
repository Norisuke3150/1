"""ASR of each ep05 narration WAV -> build/asr.json {file: {"dur", "text", "t": [per-char seconds]}}.
Used only to place visual cues on spoken phrases (phrase_time); the narration audio is never altered."""
import json
import os
import sys

import numpy as np
import sherpa_onnx
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = sys.argv[1]
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　")

rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=os.path.join(MODEL, "model.int8.onnx"), tokens=os.path.join(MODEL, "tokens.txt"),
    language="ja", use_itn=False, num_threads=4)


def silences(x, sr, thr_db=-40, min_d=0.18):
    hop = int(sr * 0.01)
    n = len(x) // hop
    e = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    sil = 20 * np.log10(e) < thr_db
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


def main():
    tl = json.load(open(os.path.join(ROOT, "assets", "audio", "ep05_audio_timeline.json")))
    out = {}
    for seg in tl["segments"]:
        f = seg["file"]
        x, sr = sf.read(os.path.join(ROOT, "assets", "audio", f))
        sils = silences(x, sr)
        cuts, last = [0.0], 0.0
        for a, b in sils:
            mid = (a + b) / 2
            if mid - last > 10:
                cuts.append(mid); last = mid
        cuts.append(len(x) / sr)
        text, ts = [], []
        for a, b in zip(cuts[:-1], cuts[1:]):
            st = rec.create_stream(); st.accept_waveform(sr, x[int(a * sr):int(b * sr)].astype(np.float32))
            rec.decode_stream(st)
            for tok, t in zip(st.result.tokens, st.result.timestamps):
                if tok.startswith("<"):
                    continue
                for c in tok:
                    if c not in PUNCT:
                        text.append(c); ts.append(round(a + t, 3))
        out[f] = {"dur": len(x) / sr, "text": "".join(text), "t": ts,
                  "sils": [[round(a, 2), round(b, 2)] for a, b in sils if b - a > 0.35]}
        print(f, len(text), flush=True)
    json.dump(out, open(os.path.join(ROOT, "build", "asr.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

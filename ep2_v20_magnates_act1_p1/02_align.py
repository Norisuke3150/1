"""02_align.py: ナレーションを 1.06 倍速にし、SenseVoice(int8, CPU) で語単位の時刻を align.json に書く。
使い方: python 02_align.py --model <sense-voiceのフォルダ>"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
import sherpa_onnx
D = Path(__file__).resolve().parent; TEMPO = 1.06
ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); a = ap.parse_args(); M = Path(a.model)
(D/'work').mkdir(exist_ok=True)
src = D/'assets/narration/ep2_species_act1_p1.wav'; fast = D/'work/nar_106_48k.wav'; asr = D/'work/nar_106_16k.wav'
for out, sr in ((fast, 48000), (asr, 16000)):
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',f'atempo={TEMPO}','-ar',str(sr),'-ac','1','-c:a','pcm_s16le' if sr==16000 else 'pcm_f32le',out], check=True)
x, sr = sf.read(asr, dtype='float32')
# 無音で区切る(20ms RMS, -42dBFS 未満が 0.28 秒以上)
h = 320; rms = np.sqrt(np.array([np.mean(x[i:i+h]**2) for i in range(0, len(x)-h, h)])+1e-12); q = 20*np.log10(rms) < -42
segs, s, sil = [], None, 0
for i, m in enumerate(q):
    if not m:
        if s is None: s = i
        sil = 0
    elif s is not None:
        sil += 1
        if sil >= 14: segs.append((s, i-sil+1)); s = None
if s is not None: segs.append((s, len(q)))
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(M/'model.int8.onnx'), tokens=str(M/'tokens.txt'), language='ja', use_itn=True, num_threads=2)
out = []
for s0, s1 in segs:
    a0, a1 = max(0, s0*h/sr-0.08), min(len(x)/sr, s1*h/sr+0.08)
    st = rec.create_stream(); st.accept_waveform(sr, x[int(a0*sr):int(a1*sr)]); rec.decode_stream(st)
    r = st.result
    out.append({'start': round(s0*h/sr, 3), 'end': round(s1*h/sr, 3), 'text': r.text, 'tokens': [{'w': w, 't': round(a0+t, 3)} for w, t in zip(r.tokens, r.timestamps)]})
json.dump({'tempo': TEMPO, 'duration': round(len(x)/sr, 3), 'segments': out}, open(D/'work/align.json','w'), ensure_ascii=False, indent=1)
for o in out: print(f"{o['start']:7.2f}-{o['end']:7.2f} {o['text']}")

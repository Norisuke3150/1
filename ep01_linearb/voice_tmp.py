# 見本用の仮音声（VOICEVOX:玄野武宏）。voicevoxの置き場をcwdにして実行 → work/{voice.wav,lines.json}
import json,wave,numpy as np
from pathlib import Path
from voicevox_core.blocking import Onnxruntime,OpenJtalk,Synthesizer,VoiceModelFile
D=Path(__file__).resolve().parent;(D/'work').mkdir(exist_ok=True)
s=Synthesizer(Onnxruntime.load_once(filename=str(next(Path('.').rglob('libvoicevox_onnxruntime.so.*')))),OpenJtalk(str(next(Path('.').rglob('open_jtalk_dic_utf_8-1.11')))))
with VoiceModelFile.open('4.vvm') as m:s.load_voice_model(m)
R=[('3400年','さんぜんよんひゃくねん'),('14歳','じゅうよんさい'),('誰にも','だれにも'),('挑んで','いどんで')]
SR=24000;t=.7;buf=[np.zeros(int(t*SR),np.int16)];L=[];gap=[.45,.55,.6,.3,.65,.65,.12,.2,1.25,2.4]
for i,x in enumerate(open(D/'lines.txt').read().split()):
    r=x.replace('/','')
    for a,b in R:r=r.replace(a,b)
    q=s.create_audio_query(r,11);q.speed_scale=1.06;q.pre_phoneme_length=.02;q.post_phoneme_length=.05;print(q.kana)
    p=D/'work/t.wav';p.write_bytes(s.synthesis(q,11));w=wave.open(str(p));d=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    L.append([round(t,2),round(t+len(d)/SR,2),x]);buf+=[d,np.zeros(int(gap[i]*SR),np.int16)];t+=len(d)/SR+gap[i]
w=wave.open(str(D/'work/voice.wav'),'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(np.concatenate(buf).tobytes());w.close()
json.dump({'total':round(t,2),'lines':L},open(D/'work/lines.json','w'),ensure_ascii=False)
for l in L:print(l)
print(t)

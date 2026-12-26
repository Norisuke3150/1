# 仮の声（VOICEVOX:白上虎太郎）。work/ep.json と work/ep_voice.wav を作る。cwdはvoicevoxの置き場
import json,wave,io,re,hashlib,os,numpy as np
from pathlib import Path
from voicevox_core.blocking import Onnxruntime,OpenJtalk,Synthesizer,VoiceModelFile
P=Path('/home/user/1/ainews_ep01_nemawashi');W=P/'work';(W/'tts').mkdir(exist_ok=True)
o=Onnxruntime.load_once(filename=str(next(Path('voicevox_onnxruntime-linux-x64-1.17.3/lib').glob('*.so*'))))
s=Synthesizer(o,OpenJtalk('open_jtalk_dic_utf_8-1.11'))
with VoiceModelFile.open('k.vvm') as m:s.load_voice_model(m)
G=[.3,.12,.3,.5,.15,.45,.3,.5,.6,.2,.45,1.3];R=[('AI','エーアイ'),('19体','十九体'),('80通','八十通'),('80分','八十分'),('5.6','ごーてんろく'),('試作版','しさくばん'),('1枚','一枚'),('札','ふだ'),('3体、対、1体','さんたい、たい、いったい'),('1体','いったい'),('根回し','ねまわし'),('案を','あんを')]
SR=24000;sc=[];L=[];buf=[];t=.5;buf.append(np.zeros(SR//2,np.int16))
for ln in open(P/'lines.txt'):
    ln=ln.rstrip('\n')
    if not ln or ln[0]=='#':continue
    if ln[0]=='@':
        if sc and sc[-1]['id']=='b1':pass
        sc.append({'id':ln[1:],'i':len(L)});continue
    fl,x=ln.split('|');r=x.replace('/','')+('' if x[-1] in'？。' else '。')
    for a,b in R:r=r.replace(a,b)
    k=hashlib.md5((r+('A' if 'A' in fl else 'Q' if 'Q' in fl else '')).encode()).hexdigest()[:12];f=W/'tts'/(k+'.wav')
    if not f.exists():
        q=s.create_audio_query(r,12);q.speed_scale=1.12;q.intonation_scale=1.05;q.pre_phoneme_length=.02;q.post_phoneme_length=.05
        if 'A' in fl:q.pitch_scale=-.05;q.speed_scale=1.05;q.intonation_scale=.8
        if 'Q' in fl:q.pitch_scale=-.03
        f.write_bytes(s.synthesis(q,12))
    w=wave.open(str(f));d=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    b1=sc[-1]['id']=='b1';g=G[len(L)] if b1 else .6 if '+' in fl else .26
    L.append([round(t,3),round(t+len(d)/SR,3),x,fl,k]);n=int(g*SR);buf+=[d,np.zeros(n,np.int16)];t+=(len(d)+n)/SR
buf.append(np.zeros(SR*2,np.int16));v=np.concatenate(buf);w=wave.open(str(W/'ep_voice.wav'),'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(v.tobytes());w.close()
h=SR//30;e=np.array([np.sqrt((v[i:i+h].astype(float)**2).mean()) for i in range(0,len(v)-h,h)]);e=np.clip(e/np.percentile(e[e>200],85),0,1)
for i,c in enumerate(sc):c['t']=0 if i==0 else round(L[c['i']][0]-.22,3)
json.dump({'total':round(t+1.6,2),'scenes':sc,'lines':L,'env':[round(float(x),2) for x in e]},open(W/'ep.json','w'),ensure_ascii=False)
print(len(L),'行',round(t,1),'秒');[print(c['id'],c['t'],end=' / ') for c in sc]

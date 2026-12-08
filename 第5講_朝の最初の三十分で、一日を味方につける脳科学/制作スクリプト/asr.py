import sys, json, glob, os, wave, numpy as np, sherpa_onnx, re, subprocess
S='/tmp/claude-0/s/559726090534/scratchpad'
md=glob.glob(S+'/models/sherpa-onnx-sense-voice*')[0]
rec=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=md+'/model.int8.onnx',tokens=md+'/tokens.txt',language='ja',use_itn=True,num_threads=4)
out={}
for f in sorted(glob.glob(S+'/ep05/src/z*/*.wav')):
    w=wave.open(f); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    # silence detect
    r=subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=n=-35dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    ss=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',r)]; se=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',r)]
    cuts=[(a+b)/2 for a,b in zip(ss,se)]
    segs=[];st=0.0;dur=len(x)/sr
    for c in cuts+[dur]:
        if c-st>18 or c==dur:
            segs.append((st,c)); st=c
    # merge tiny
    res=[]
    for a,b in segs:
        s=rec.create_stream(); s.accept_waveform(sr,x[int(a*sr):int(b*sr)]); rec.decode_stream(s)
        rr=s.result
        res.append({'start':round(a,2),'end':round(b,2),'text':rr.text,'tokens':list(rr.tokens),'ts':[round(a+t,2) for t in rr.timestamps]})
    out[os.path.basename(f)]={'silences':list(zip(ss,se)),'chunks':res}
    print(os.path.basename(f)); [print(f"  [{c['start']:.1f}-{c['end']:.1f}] {c['text']}") for c in res]
json.dump(out,open(S+'/ep05/asr.json','w'),ensure_ascii=False)

"""ナレーション(章ごとに音量をそろえる) + 自作の静かなピアノ風BGM + 効果音 -> work/mix.wav (-14 LUFS)"""
import json,subprocess,re,numpy as np,soundfile as sf
SR=48000;W='work/';T=json.load(open(W+'timeline.json'));C=json.load(open(W+'cues.json'));SPEED=1.15  # 全体の速さ。src/render.mjs と同じ値にする
T['total']/=SPEED;T['off']={k:v/SPEED for k,v in T['off'].items()}
for l in T['lines']: l['s']/=SPEED;l['e']/=SPEED;l['chunks']=[[c,a/SPEED,b/SPEED] for c,a,b in l['chunks']]
for c in C['cards']: c['s']/=SPEED
C['sc']=[[i,s/SPEED,t] for i,s,t in C['sc']];N=int(T['total']*SR)
def lufs(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
nar=np.zeros(N,np.float32);G={}
for b in T['order']:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',f'{W}nar/{b}.wav','-af',f'highpass=f=60,aresample=48000,atempo={SPEED}','-c:a','pcm_f32le',W+'t.wav'],check=True)
    x,_=sf.read(W+'t.wav',dtype='float32');G[b]=-18-lufs(W+'t.wav')[0]
    if b=='B6_2': G[b]=G['B6_1']   # 1つの録音を分けたものなので同じ倍率
    f=int(.008*SR)
    if b!='B6_1': x[-f:]*=np.linspace(1,0,f)
    if b!='B6_2': x[:f]*=np.linspace(0,1,f)
    i=int(round(T['off'][b]*SR));nar[i:i+len(x)]+=x*10**(G[b]/20)
print('章ごとの補正dB',{k:round(v,1) for k,v in G.items()})
rs=np.random.RandomState(3)
def note(m,d,v=1.):
    f=440*2**((m-69)/12);t=np.arange(int(d*SR))/SR;y=sum(a*np.sin(2*np.pi*f*k*t*(1+.0003*k*k))*np.exp(-t*(.9+.55*k)) for k,a in((1,1),(2,.32),(3,.12),(4,.05)))
    return (y*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.4)*v).astype(np.float32)
bgm=np.zeros(N+SR*8,np.float32)
MOOD={'B1':([[57,64,69,72],[53,60,65,69],[48,55,64,67],[55,62,67,71]],3.2),'B2':([[48,55,60,64],[53,57,60,65],[50,57,62,65],[55,59,62,67]],2.8),'B3':([[48,55,62,64],[57,60,64,67],[53,60,64,69],[55,62,65,71]],2.8),'B4':([[45,52,57,60],[41,48,53,57],[43,50,55,58],[40,47,52,55]],4.2),'B5':([[45,52,57,60],[43,50,55,58],[41,48,56,60],[40,47,52,56]],5.0),'B6':([[45,52,60,64],[53,57,60,64],[50,57,60,65],[52,56,59,64]],3.4),'B7':([[48,55,60,64],[55,59,62,67],[57,60,64,69],[53,57,60,65]],2.2),'B8':([[48,55,60,64],[57,60,64,67],[53,57,60,65],[55,59,62,67]],3.6)}
bl=list(MOOD);st={b:(0. if b=='B1' else next(l['s'] for l in T['lines'] if l['block']==b)-.4) for b in bl}
for i,b in enumerate(bl):
    ch,L=MOOD[b];end=(st[bl[i+1]]-2.6) if i<7 else T['total']-2.5;t=st[b];k=0
    while t<end-1:
        c=ch[k%4]
        for j,m in enumerate(c):
            if j==3 and k%2==0 and b in('B4','B5'):continue
            q=int((t+j*L/4*(1 if b!='B7' else .92)+rs.uniform(-.012,.012))*SR);y=note(m,min(5.5,L*1.6),.9 if j==0 else .55+.1*rs.rand());bgm[q:q+len(y)]+=y[:len(bgm)-q]
        if k%4==3 and b not in('B4','B5'):
            q=int((t+L*.8)*SR);y=note(c[2]+12,4,.35);bgm[q:q+len(y)]+=y[:len(bgm)-q]
        t+=L;k+=1
from numpy.fft import rfft,irfft
def rev(x,wet,d=2.2):
    n=int(d*SR);ir=rs.randn(n)*np.exp(-np.arange(n)/SR*3.2);ir=np.convolve(ir,np.ones(12)/12,'same');ir/=np.sqrt((ir**2).sum());M=1<<18;o=np.zeros(len(x)+M);F=rfft(ir,M);S=M-n
    for i in range(0,len(x),S): o[i:i+M]+=irfft(rfft(x[i:i+S],M)*F,M)
    return x+wet*o[:len(x)]
bgm=rev(bgm,.45)[:N].astype(np.float32)
fx=np.zeros(N+SR*8,np.float32)
def put(t,y): i=int(t*SR);fx[i:i+len(y)]+=y[:len(fx)-i].astype(np.float32)
def fork(v,d=4.):t=np.arange(int(d*SR))/SR;return v*(np.sin(2*np.pi*440*t)*np.exp(-t*1.1)+.25*np.sin(2*np.pi*2756*t)*np.exp(-t*7))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.5)
def thud(v):t=np.arange(int(.6*SR))/SR;return v*np.sin(2*np.pi*(58*t+4*(1-np.exp(-t*14))))*np.exp(-t*8)*np.minimum(1,t/.003)
def swish(v):
    n=int(.5*SR);x=np.convolve(rs.randn(n),np.ones(9)/9,'same');return v*x*np.sin(np.linspace(0,np.pi,n))**2
for c in C['cards']: put(c['s']+.32,fork(.085))
E1={l['id']:l for l in T['lines']}
put(E1['B2.24']['s']+.5,fork(.10,5));put(E1['B2.29']['s'],fork(.05));put(E1['B8.16']['chunks'][1][1],fork(.06));put(T['total']-4.2,fork(.07,4.2))
for i,s,tr in C['sc']:
    if i.endswith('.1') and not i=='B1.1': continue
    if tr=='cut':put(s+.02,thud(.16))
    elif tr in('wipe','push','up'):put(s,swish(.05))
fx=rev(fx,.25)[:N].astype(np.float32)
sf.write(W+'n.wav',nar,SR,'FLOAT');sf.write(W+'b.wav',bgm,SR,'FLOAT')
nl,bl_=lufs(W+'n.wav')[0],lufs(W+'b.wav')[0];g=10**((nl-21-bl_)/20);print('ナレ',nl,'BGM',round(nl-21,1))
env=np.minimum(1,np.minimum(np.arange(N)/SR/1.5,(N-np.arange(N))/SR/2.5))
mix=nar+bgm*g*env+fx;gain=-14-nl
for _ in range(5):
    sf.write(W+'m.wav',mix*10**(gain/20),SR,'FLOAT')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',W+'m.wav','-af','aresample=192000,alimiter=limit=0.79:level=0:attack=4:release=70:latency=1,aresample=48000,pan=stereo|c0=c0|c1=c0','-c:a','pcm_s16le',W+'mix.wav'],check=True)
    I,P=lufs(W+'mix.wav');print('mix',I,'LUFS',P,'dBTP')
    if abs(I+14)<=.2:break
    gain+=-14-I

# 声＋自作BGM＋効果音。python audio.py ep02 → work/ep02/mix.wav。気分と効果音は epNN/sound.json
import numpy as np,json,subprocess,sys
from scipy.signal import butter,sosfilt,resample_poly
import soundfile as sf
E0=sys.argv[1];W=f'work/{E0}/';J=json.load(open(W+'ep.json'));CF=json.load(open(E0+'/sound.json'));L=J['lines'];SC=J['scenes'];SR=48000;T=J['total'];N=int(T*SR);r=np.random.default_rng(3)
x,s=sf.read(W+'voice.wav');y=resample_poly(x,SR//s,1)[:N];v=np.zeros(N);v[:len(y)]=y;f=lambda m:440*2**((m-69)/12);bg=np.zeros((N,2));sx=np.zeros((N,2))
def put(b,at,w,g=1,p=0):
    i=int(at*SR)
    if i<0 or i>=N:return
    w=w[:N-i];b[i:i+len(w),0]+=w*g*(1-max(0,p));b[i:i+len(w),1]+=w*g*(1+min(0,p))
En=lambda n,a,d:np.minimum(1,np.arange(n)/(a*SR))*np.exp(-np.arange(n)/(d*SR));C={}
def pl(m,d=.35,h=.35):
    if (m,d,h) not in C:
        n=int(1.4*SR);k=np.arange(n)/SR;C[m,d,h]=(np.sin(2*np.pi*f(m)*k)+h*np.sin(4*np.pi*f(m)*k)*np.exp(-k*9)+.1*np.sin(6*np.pi*f(m)*k)*np.exp(-k*14))*En(n,.004,d)
    return C[m,d,h]
lp=lambda x,c,k='low':sosfilt(butter(2,c,k,fs=SR,output='sos'),x,axis=0);S={c['id']:c for c in SC};ids=[c['id'] for c in SC];tr=CF.get('key',0)
CH={'J':[[53,57,60,64],[48,55,60,64],[50,57,62,65],[46,53,58,62]],'N':[[50,57,62,65],[46,53,58,62],[48,55,60,64],[45,52,57,61]],'D':[[50,57,62,65],[51,55,58,63],[50,57,62,65],[49,52,57,61]],'L':[[53,60,64,67],[52,55,60,64],[50,57,60,65],[48,55,58,64]]}
# 気分 J明 N普通 D不穏 L甘い Q静か
md={i:'N' for i in ids}
for k,a in CF['mood'].items():
    for i in a.split():assert i in md,i;md[i]=k
q=60/CF.get('bpm',108)/2;pat=[0,2,1,3,2,1,3,2];pat2=[0,1,2,3,1,2,3,2];si=0;i=0
hat=[lp(r.normal(size=int(.05*SR)),7000,'high')*np.exp(-np.arange(int(.05*SR))/(.012*SR)) for _ in range(6)]
while (a:=.3+i*q)<T-2:
    while si+1<len(SC) and a>=SC[si+1]['t']:si+=1
    m=md[ids[si]];dn,ht={'D':(.7,0),'Q':(0,0),'L':(1,0)}.get(m,(1,1));c=[z+tr for z in CH.get(m,CH['N'])[(i//16)%4]];bar=(i//128)%2
    if dn and not(dn<1 and i%2):put(bg,a,pl(c[(pat2 if bar else pat)[i%8]]+12,.16 if m in 'JN' else .5),.16*dn,.5*np.sin(i*1.3))
    if dn and i%4==0:put(bg,a,pl(c[0]-12,.5,.6),.5)
    if i%16==0:
        for z in c[1:]:put(bg,a,pl(z,1.1,.1),.06)
    if ht and i%2:put(bg,a,hat[i%6],.05)
    i+=1
def wh(d=.45,c=1800):
    n=int(d*SR);return lp(r.normal(size=n),[c*.4,c*1.6],'band')*np.sin(np.pi*np.arange(n)/n)**2
def thud(d=.3,f0=72):
    n=int(.7*SR);k=np.arange(n)/SR;return np.sin(2*np.pi*(f0*k+30*(1-np.exp(-k*25))/25))*np.exp(-k/d)+.25*lp(r.normal(size=n),900)*np.exp(-k/.02)
pop=lambda m:pl(m,.07,.2)[:int(.3*SR)];ck=lp(r.normal(size=1440),2500,'high')*np.exp(-np.arange(1440)/(.003*SR))
def boing(u,g=.16):
    n=int(.2*SR);k=np.arange(n)/SR;put(sx,u,np.sin(2*np.pi*(320*k+1100*k*k))*np.sin(np.pi*k/.2)**2,g)
def fx(n,u):
    if n=='thud':put(sx,u,thud(),1)
    if n=='chime':[put(sx,u+j*.07,pl(m,.3),.2) for j,m in enumerate((69,74,78,81))]
    if n=='bell':[put(sx,u+j*.55,pl(m,.9,.6),.3) for j,m in enumerate((81,76,81,76))]
    if n=='coin':put(sx,u,pop(88),.3);put(sx,u+.07,pl(93,.2),.25)
    if n=='click':put(sx,u,ck,.6)
    if n=='wh':put(sx,u,wh(.6,2200),.5)
    if n=='run':[put(sx,u+j*.1,pop(67+[0,3,5,7,10][j%5]+12*(j//9)),.1,np.sin(j)) for j in range(18)]
    if n=='bad':put(sx,u,pl(57,.3,.6),.4);put(sx,u+.16,pl(51,.5,.6),.45)
    if n=='sad':[put(sx,u+j*.22,pl(m,.6),.2) for j,m in enumerate((74,70,67,62))]
for c in SC[1:]:put(sx,c['t']-.12,wh(.4),.28)
for l in L:
    if '!' in l[3]:boing(l[0]+.05)
    if '-' in l[3]:put(sx,l[0]-.02,pop(69 if 'A' in l[3] else 76),.28);put(sx,l[0]+.05,pop(74 if 'A' in l[3] else 81),.18)
    elif len(l[2])>16 and '!' not in l[3]:put(sx,l[0]+.6,pop(72),.09)
for i,k,o,n in CF['fx']:fx(n,L[S[i]['i']+k][0]+o)
# 差し込みの曲や音: [ファイル, 場面, 行, ずらし, 音量, 長さ]
e=np.sqrt(np.maximum(lp(v**2,5),0));duck=1-.55*np.clip(e/.06,0,1);rms=lambda z:np.sqrt((z**2).mean());V=v*10**(-19/20)/rms(v[np.abs(v)>1e-4]);bg*=10**(-34/20)/rms(bg);sx*=.17
m=(V[:,None]+bg*duck[:,None]*1.5+sx)*np.clip((T-np.arange(N)/SR)/1.2,0,1)[:,None];sf.write(W+'raw.wav',m,SR,subtype='FLOAT')
subprocess.run(f'ffmpeg -nostdin -loglevel error -y -i {W}raw.wav -af loudnorm=I=-14:TP=-2.5:LRA=9 -ar 48000 {W}mix.wav',shell=True,check=True);print(E0,T)

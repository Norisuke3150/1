# 見本の音：仮ナレ＋自作BGM＋効果音 → work/mix.wav
import numpy as np,json,subprocess
from scipy.signal import butter,sosfilt,resample_poly
import soundfile as sf
SR=48000;T=42.7;N=int(T*SR);t=np.arange(N)/SR;r=np.random.default_rng(3)
x,s=sf.read('work/b2_tmp.wav');v=np.zeros(N);y=resample_poly(x,2,1)[:N];v[:len(y)]=y
f=lambda m:440*2**((m-69)/12)
bg=np.zeros((N,2));sx=np.zeros((N,2))
def put(b,at,w,g=1,p=0):
    i=int(at*SR);w=w[:max(0,N-i)];b[i:i+len(w),0]+=w*g*(1-max(0,p));b[i:i+len(w),1]+=w*g*(1+min(0,p))
E=lambda n,a,d:np.minimum(1,np.arange(n)/(a*SR))*np.exp(-np.arange(n)/(d*SR))
def pl(m,d=.35,h=.35):
    n=int(1.4*SR);k=np.arange(n)/SR;return (np.sin(2*np.pi*f(m)*k)+h*np.sin(4*np.pi*f(m)*k)*np.exp(-k*9)+.1*np.sin(6*np.pi*f(m)*k)*np.exp(-k*14))*E(n,.004,d)
def lp(x,c,k='low'):return sosfilt(butter(2,c,k,fs=SR,output='sos'),x,axis=0)
NT=[x[:2] for x in json.load(open('work/b2.json'))['lines']];OT=[[.5,5.09],[5.44,8.03],[8.15,10.54],[10.84,14.31],[14.86,16.32],[16.47,19.88],[20.38,22.94],[23.24,26.44],[26.99,29.38]]
_x=[0]+[v for o in OT for v in o];_y=[0]+[v for o in NT[:9] for v in o]
inv=lambda u:u-29.88+NT[11][0] if u>29.45 else float(np.interp(u,_x,_y))
_p=put
def put(b,at,w,g=1,p=0):_p(b,inv(at) if b is sx else at,w,g,p)
# BGM 108BPM・Dマイナー。短い音の刻み＋低い脈
q=60/108/2;ch=[[50,57,62,65],[46,53,58,62],[48,55,60,64],[45,52,57,61]];pat=[0,2,1,3,2,1,3,2]
for i in range(int(41/q)):
    a=.3+i*q;c=ch[(i//16)%4];g=.5 if a<5.2 else 1
    if not inv(26.65)<a<NT[9][0]-.3: put(bg,a,pl(c[pat[i%8]]+12,.16),.16*g,.5*np.sin(i*1.3))
    if i%4==0: put(bg,a,pl(c[0]-12,.5,.6),.5)
    if a>5.2 and i%2 and not inv(23)<a<NT[9][0]-.3:
        n=int(.05*SR);put(bg,a,lp(r.normal(size=n),7000,'high')*np.exp(-np.arange(n)/(.012*SR)),.05)
wh=lambda d=.45,c=1800:(lambda n:lp(r.normal(size=n),[c*.4,c*1.6],'band')*np.sin(np.pi*np.arange(n)/n)**2)(int(d*SR))
def thud(d=.16,f0=95):
    n=int(.7*SR);k=np.arange(n)/SR;return np.sin(2*np.pi*(f0*k+30*(1-np.exp(-k*25))/25))*np.exp(-k/d)+.25*lp(r.normal(size=n),900)*np.exp(-k/.02)
pop=lambda m:pl(m,.07,.2)[:int(.3*SR)]
n=int(.03*SR);ck=lp(r.normal(size=n),2500,'high')*np.exp(-np.arange(n)/(.003*SR))
put(sx,1.42,ck,.5);put(sx,1.5,ck,.3);put(sx,1.5,pl(81,.25),.16);put(sx,.2,wh(.7,1200),.35)
for i in range(5): put(sx,2.95+i*.36,wh(.3,2600),.18,.4);put(sx,3.65+i*.36,pop(74+[0,3,5,7,10][i]),.2,.5)
for i in range(18): put(sx,5.55+i*.125,pop(67+[0,3,5,7,10][i%5]+12*(i//9)),.13,np.sin(i))
for i in range(62): put(sx,8.15+i*.034,pop(86+(i*5)%9),.045,np.sin(i*2.1))
for a in (5.2,10.65,14.5,20.05,26.65,29.55): put(sx,a-.12,wh(.4),.3)
put(sx,14.97,thud(),.75);put(sx,18.57,thud(.12,120),.55);put(sx,12.7,pop(72),.2);put(sx,11.0,pop(67),.2);put(sx,23.12,pop(76),.3);put(sx,23.18,pop(81),.2)
put(sx,27.07,thud(.3,70),1.1)
for i in range(3): put(sx,27.95+i*.42,wh(.35,2600),.2,.4)
for i in range(40): put(sx,29.8+2.2*np.arccos(1-2*(i+.5)/40)/np.pi,ck,.12)
put(sx,32.0,thud(.5,60),.9);[put(sx,32.0,pl(m,.9),.14) for m in (62,69,74,77)]
_p(sx,NT[9][0]-.3,wh(.5,1500),.4);[_p(sx,NT[9][0]+.4+i*.07,pl(m,.25),.2) for i,m in enumerate((69,74,78,81))]
for u in (3.2,NT[2][0]+.1,NT[2][1],NT[5][0]+2.1,NT[10][0]+.5):
    n=int(.2*SR);k=np.arange(n)/SR;_p(sx,u,np.sin(2*np.pi*(320*k+1100*k*k))*np.sin(np.pi*k/.2)**2,.16)
e=np.sqrt(lp(v**2,6)**1+1e-9) if False else np.sqrt(np.maximum(lp(v**2,5),0));duck=1-.55*np.clip(e/.06,0,1)
rms=lambda z:np.sqrt((z**2).mean());V=v*10**(-19/20)/rms(v[v!=0]);bg*=10**(-34/20)/rms(bg);sx*=.17
fade=np.clip((T-t)/.6,0,1)[:,None]
m=(V[:,None]+bg*duck[:,None]*1.5+sx)*fade;sf.write('work/raw.wav',m,SR,subtype='FLOAT')
subprocess.run('ffmpeg -loglevel error -y -i work/raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 work/mix.wav',shell=True,check=True)

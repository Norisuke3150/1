# 見本の音：仮ナレ＋自作BGM＋効果音 → work/mix.wav
import numpy as np,json,subprocess
from scipy.signal import butter,sosfilt,resample_poly
import soundfile as sf
J=json.load(open('work/lines.json'));L=J['lines'];T=J['total'];SR=48000;N=int(T*SR);r=np.random.default_rng(3)
x,s=sf.read('work/voice.wav');y=resample_poly(x,2,1)[:N];v=np.zeros(N);v[:len(y)]=y
bg=np.zeros((N,2));sx=np.zeros((N,2));f=lambda m:440*2**((m-69)/12);at=lambda i:L[i][0]
def put(b,t,w,g=1,p=0):
    i=max(0,int(t*SR));w=w[:max(0,N-i)];b[i:i+len(w),0]+=w*g*(1-max(0,p));b[i:i+len(w),1]+=w*g*(1+min(0,p))
bp=lambda w,c,k='low':sosfilt(butter(2,c,k,fs=SR,output='sos'),w)
def pad(m,d):
    k=np.arange(int(d*SR))/SR;return sum(np.sin(2*np.pi*f(m)*k*(1+e)+q) for e,q in((-.0025,0),(.002,1),(0,2)))/3*np.sin(np.pi*np.clip(k/d,0,1))**.7
def pluck(m,d=.9):
    k=np.arange(int(2.6*SR))/SR;return (np.sin(2*np.pi*f(m)*k)+.4*np.sin(4*np.pi*f(m)*k)*np.exp(-k*5)+.18*np.sin(6.01*np.pi*f(m)*k)*np.exp(-k*9))*np.exp(-k/d)*np.minimum(1,k/.004)
def boom(d=.5,f0=52):
    k=np.arange(int(1.8*SR))/SR;return np.sin(2*np.pi*(f0*k+40*(1-np.exp(-k*22))/22))*np.exp(-k/d)+.15*bp(r.normal(size=len(k)),700)*np.exp(-k/.03)
def wh(d=.6,c=1500):
    n=int(d*SR);return bp(r.normal(size=n),[c*.4,c*1.6],'band')*np.sin(np.pi*np.arange(n)/n)**2
def tick():
    k=np.arange(int(.05*SR))/SR;return bp(r.normal(size=len(k)),2400,'high')*np.exp(-k/.004)
ch=[[38,50,57,62,65],[34,50,58,62,65],[41,53,57,60,65],[33,49,57,61,64]];B=4.4;i=0
while i*B<T:
    c=ch[i%4];[put(bg,i*B-.3,pad(m,B+1.6),(.5 if j==0 else .16),np.sin(j*2)*.5) for j,m in enumerate(c)]
    for j,n in enumerate((2,3,4,3)):put(bg,i*B+j*B/4+.1,pluck(c[n]+12),.13,.5*np.sin(j*2+i))
    i+=1
c=[at(1)-.2,at(2)-.25,at(3)-.15,at(5)-.25,at(6)-.3,at(8)-.12,at(9)-.3]
for u in c:put(sx,u-.3,wh(),.35)
put(sx,.1,boom(),.8);[put(sx,at(1)+j*.13,tick(),.25,np.sin(j)) for j in range(12)]
[put(sx,c[1]+.2+j*.14,tick(),.3) for j in range(26)];put(sx,at(2)+3.2,boom(.25,60),.8)
[put(sx,c[2]+.1+j*.15,wh(.12,4200),.3,.4) for j in range(12)]
for u in(at(7)+.45,at(7)+1.17):put(sx,u,wh(.18,3800),.6)
[put(sx,c[5]+.06+j*.05,pluck(74+[0,3,7,10,12][j%5]+(j//5)*2,.25),.2,np.sin(j)*.6) for j in range(15)]
for j in range(3):put(sx,c[6]+.25+j*.3,pluck((62,65,69)[j],1.4),.4)
put(sx,L[9][1]+.45,boom(.8,46),1.1);[put(sx,L[9][1]+.45,pluck(m,1.6),.25) for m in(62,69,74,77)]
e=np.sqrt(np.maximum(bp(v**2,5),0));duck=1-.45*np.clip(e/.06,0,1);rms=lambda z:np.sqrt((z**2).mean())
V=v*10**(-19/20)/rms(v[np.abs(v)>1e-4]);bg*=10**(-33/20)/rms(bg);sx*=.16
m=(V[:,None]+bg*duck[:,None]*1.4+sx)*np.clip((T-np.arange(N)/SR)/.8,0,1)[:,None];sf.write('work/raw.wav',m,SR,subtype='FLOAT')
subprocess.run('ffmpeg -nostdin -loglevel error -y -i work/raw.wav -af loudnorm=I=-14:TP=-2:LRA=9,aresample=192000,volume=2.1dB,alimiter=limit=0.79:level=false -ar 48000 work/mix.wav',shell=True,check=True)

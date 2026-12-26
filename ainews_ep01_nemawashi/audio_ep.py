# 全編の音：声(work/ep_voice.wav)＋自作BGM＋効果音 → work/ep_mix.wav
import numpy as np,json,subprocess
from scipy.signal import butter,sosfilt,resample_poly
import soundfile as sf
J=json.load(open('work/ep.json'));L=J['lines'];SC=J['scenes'];SR=48000;T=J['total'];N=int(T*SR);r=np.random.default_rng(3)
x,s=sf.read('work/ep_voice.wav');y=resample_poly(x,SR//s,1)[:N];v=np.zeros(N);v[:len(y)]=y
f=lambda m:440*2**((m-69)/12);bg=np.zeros((N,2));sx=np.zeros((N,2))
def put(b,at,w,g=1,p=0):
    i=int(at*SR)
    if i<0 or i>=N:return
    w=w[:N-i];b[i:i+len(w),0]+=w*g*(1-max(0,p));b[i:i+len(w),1]+=w*g*(1+min(0,p))
E=lambda n,a,d:np.minimum(1,np.arange(n)/(a*SR))*np.exp(-np.arange(n)/(d*SR));C={}
def pl(m,d=.35,h=.35):
    if (m,d,h) not in C:
        n=int(1.4*SR);k=np.arange(n)/SR;C[m,d,h]=(np.sin(2*np.pi*f(m)*k)+h*np.sin(4*np.pi*f(m)*k)*np.exp(-k*9)+.1*np.sin(6*np.pi*f(m)*k)*np.exp(-k*14))*E(n,.004,d)
    return C[m,d,h]
lp=lambda x,c,k='low':sosfilt(butter(2,c,k,fs=SR,output='sos'),x,axis=0)
S={c['id']:c['t'] for c in SC};ids=[c['id'] for c in SC];c0=lambda i,k:L[SC[ids.index(i)]['i']+k][0]
# 場面の気分: (和音の並び, 刻みの濃さ, シャカ)  明るめ/ふつう/不穏/静か
MJ=[[53,57,60,64],[48,55,60,64],[50,57,62,65],[46,53,58,62]];MN=[[50,57,62,65],[46,53,58,62],[48,55,60,64],[45,52,57,61]];DK=[[50,57,62,65],[51,55,58,63],[50,57,62,65],[49,52,57,61]]
mood={}
for i in ids:mood[i]=(MN,1,1)
for i in 'news g1 office files rule ask g2 note const tip1 tip2 outro'.split():mood[i]=(MJ,1,1)
for i in 'think1 think2 think3 backdoor m10 spread m27 circle g7 last'.split():mood[i]=(DK,.7,0)
for i in 'g3 g4 g6 vote'.split():mood[i]=(MN,0,0)
q=60/108/2;pat=[0,2,1,3,2,1,3,2];pat2=[0,1,2,3,1,2,3,2];si=0;i=0
hat=[lp(r.normal(size=int(.05*SR)),7000,'high')*np.exp(-np.arange(int(.05*SR))/(.012*SR)) for _ in range(6)]
while (a:=.3+i*q)<T-2:
    while si+1<len(SC) and a>=SC[si+1]['t']:si+=1
    ch,dn,ht=mood[ids[si]];c=ch[(i//16)%4];bar=(i//128)%2
    if dn and not(dn<1 and i%2):put(bg,a,pl(c[(pat2 if bar else pat)[i%8]]+12,.16 if dn==1 else .5),.16*dn,.5*np.sin(i*1.3))
    if dn and i%4==0:put(bg,a,pl(c[0]-12,.5,.6),.5)
    if dn and i%16==0:
        for m in c[1:]:put(bg,a,pl(m,1.1,.1),.06)
    if ht and i%2:put(bg,a,hat[i%6],.05)
    i+=1
def wh(d=.45,c=1800):
    n=int(d*SR);return lp(r.normal(size=n),[c*.4,c*1.6],'band')*np.sin(np.pi*np.arange(n)/n)**2
def thud(d=.16,f0=95):
    n=int(.7*SR);k=np.arange(n)/SR;return np.sin(2*np.pi*(f0*k+30*(1-np.exp(-k*25))/25))*np.exp(-k/d)+.25*lp(r.normal(size=n),900)*np.exp(-k/.02)
pop=lambda m:pl(m,.07,.2)[:int(.3*SR)]
ck=lp(r.normal(size=1440),2500,'high')*np.exp(-np.arange(1440)/(.003*SR))
def boing(u,g=.16):
    n=int(.2*SR);k=np.arange(n)/SR;put(sx,u,np.sin(2*np.pi*(320*k+1100*k*k))*np.sin(np.pi*k/.2)**2,g)
for c in SC[1:]:put(sx,c['t']-.12,wh(.4),.28)
# 導入（見本と同じ組み立て）
B=[l[0] for l in L[:12]]
put(sx,1.6,ck,.5);put(sx,1.68,pl(81,.25),.16);put(sx,.2,wh(.7,1200),.35)
for i in range(5):put(sx,3.4+i*.45,pop(74+[0,3,5,7,10][i]),.2,.5)
for i in range(18):put(sx,B[1]+.1+i*.13,pop(67+[0,3,5,7,10][i%5]+12*(i//9)),.13,np.sin(i))
for i in range(50):put(sx,B[2]+i*.045,pop(86+(i*5)%9),.045,np.sin(i*2.1))
for u in (B[1]-.2,B[3]-.2,B[4]-.3,B[6]-.3,B[8]-.3,B[9]-.3,B[11]-.3):put(sx,u-.1,wh(.4),.28)
put(sx,B[4]+.1,thud(),.75);put(sx,B[7]-.1,pop(76),.3);put(sx,B[8]+.1,thud(.3,70),1.1)
for u in (3.2,B[2]+.1,B[5]+2.1,B[10]+.5):boing(u)
for i,m in enumerate((69,74,78,81)):put(sx,B[9]+.4+i*.07,pl(m,.25),.2)
for i in range(40):put(sx,B[11]+2.2*np.arccos(1-2*(i+.5)/40)/np.pi,ck,.12)
put(sx,B[11]+2.15,thud(.5,60),.9);[put(sx,B[11]+2.15,pl(m,.9),.14) for m in (62,69,74,77)]
# 本編
for l in L[12:]:
    if '!' in l[3]:boing(l[0]+.05)
    if '-' in l[3]:put(sx,l[0]-.02,pop(69 if 'A' in l[3] else 76),.28);put(sx,l[0]+.05,pop(74 if 'A' in l[3] else 81),.18)
    elif len(l[2])>16 and '!' not in l[3]:put(sx,l[0]+.6,pop(72),.09)
for u,w,g in [(c0('m0',0)+2.4,ck,.6),(c0('m0',0)+2.45,pl(81,.25),.2),(c0('tag',0)+1.15,thud(.3,70),1),(c0('g3',0),thud(.25,85),1),(c0('think2',3),thud(.2,80),.7),(c0('m6',2)+1.15,wh(.5,2600),.6),(c0('nemawashi',3),thud(.5,60),1.2),(c0('m13',1)+2.1,pl(81,.4),.25),(c0('m16',0)+2.3,wh(.6,2200),.5),(c0('m27',4),thud(.6,50),.8),(c0('m29',0)+2.15,thud(.5,58),1.4),(c0('m29',3)+.6,thud(.2,90),.6),(c0('sum80',3)+1,thud(.4,65),.8),(c0('owner',3)+2.2,thud(.2,90),.8),(c0('pull',6)+1.2,thud(.3,70),.7),(c0('vote',0)+1.5,thud(.2,80),.5),(c0('g6',0),thud(.25,85),1),(c0('edit',0)+2.4,ck,.6),(c0('tip1',2)+2,wh(1.4,1500),.6),(c0('last',1)+.3,thud(.4,65),.7)]:put(sx,u,w,g)
for i in range(6):put(sx,c0('spread',3)+.9+i*.2,pop(70+i*2),.2)
for i in range(18):put(sx,c0('spread',1)+1+i*.2,pop(67+[0,3,5,7,10][i%5]+12*(i//9)),.08,np.sin(i));put(sx,c0('sum80',0)+i*.1,pop(67+[0,3,5,7,10][i%5]+12*(i//9)),.08,np.sin(i))
for i,m in enumerate((69,74,78,81)):put(sx,c0('outro',0)+.4+i*.07,pl(m,.25),.2)
e=np.sqrt(np.maximum(lp(v**2,5),0));duck=1-.55*np.clip(e/.06,0,1);rms=lambda z:np.sqrt((z**2).mean())
V=v*10**(-19/20)/rms(v[np.abs(v)>1e-4]);bg*=10**(-34/20)/rms(bg);sx*=.17
m=(V[:,None]+bg*duck[:,None]*1.5+sx)*np.clip((T-np.arange(N)/SR)/1.2,0,1)[:,None];sf.write('work/ep_raw.wav',m,SR,subtype='FLOAT')
subprocess.run('ffmpeg -nostdin -loglevel error -y -i work/ep_raw.wav -af loudnorm=I=-14:TP=-2.5:LRA=9 -ar 48000 work/ep_mix.wav',shell=True,check=True);print(T)

"""03_mix.py  ナレ(1.06倍) + CC0実曲BGM(ナレ基準ダッキング) + 効果音 → AAC実測で -14 LUFS / -1.5 dBTP 以下
使い方: python 03_mix.py   (work/nar_106_48k.wav は 02_align.py が作る)"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
D = Path(__file__).resolve().parent; SR = 48000
T = json.loads(subprocess.run(['node', '-e', "import('./timeline.js').then(m=>console.log(JSON.stringify({END:m.END,LOGO:m.LOGO,DUR:m.DUR,SHOTS:m.SHOTS,TRANS:m.TRANS,BOARD:m.BOARD})))"], cwd=D, capture_output=True, text=True, check=True).stdout)
END, DUR = T['END'], T['DUR']; N = round(DUR*SR); E = round(END*SR); t = np.arange(N)/SR
nar = sf.read(D/'work/nar_106_48k.wav', dtype='float32')[0]; nar = np.pad(nar, (0, max(0, N-len(nar))))[:N].copy()
nar = sosfilt(butter(2, 60, 'hp', fs=SR, output='sos'), nar); nar[E:] = 0
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], cwd=D, capture_output=True, text=True, check=True).stderr
def measure(f):
    s = ff('-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-')
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', s)[-1])
def lufs(x): sf.write(D/'work/_m.wav', x, SR, subtype='FLOAT'); return measure('work/_m.wav')[0]
# ---- 発話区間(20ms RMS, 0.28秒未満の切れ目は発話扱い) ----
h = 960; r = np.array([np.sqrt(np.mean(nar[i:i+h]**2)) for i in range(0, N-h, h)]); v = 20*np.log10(r+1e-9) > -44
idx = np.flatnonzero(v); seg = []
for i in idx:
    if seg and i-seg[-1][1] <= 14: seg[-1][1] = i
    else: seg.append([i, i])
seg = [(a*h/SR, (b+1)*h/SR) for a, b in seg if b-a >= 3]
nl = lufs(nar[:E])
# ---- BGM: 03(緊張) → 「だが2005年」で 04(反転) へ 2.5秒クロスフェード ----
def bgm(f, start, a, b, fi, fo):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', D/'assets/bgm'/f, '-t', str(b-a), '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    x *= 10**((-20-lufs(x))/20); k = np.arange(len(x))/SR; env = np.minimum(1, k/fi if fi else 1)*(np.clip((b-a-k)/fo, 0, 1) if fo else 1)
    y = np.zeros((N, 2), np.float32); s = round(a*SR); y[s:s+len(x)] = (x*np.sqrt(env)[:, None])[:N-s]; return y
X = 45.0; mus = bgm('03_tension_Beginning_of_Conflict.mp3', 0, 0, X+0.6, 0.05, 2.5)+bgm('04_mystery_Hidden_Truth.mp3', 10.0, X-1.9, END, 2.5, 0)
UNDER, DUCK = 11.5, 9.5                               # 発話中のナレ対BGM差 / 間での持ち上がり
tgt = np.full(N, 1.0)                                 # 1 = 間(持ち上げ), 0 = 発話中
for a, b in seg: tgt[round(max(0, a-0.13)*SR):round((b+0.10)*SR)] = 0
step = 48; q = tgt[::step]; e = np.empty_like(q); c = 0.0  # 先読み0.13秒で下降開始
for i, x in enumerate(q): c += (x-c)*(1-np.exp(-step/SR/(0.045 if x < c else 0.30))); e[i] = c
duck = np.repeat(e, step)[:N]; sp = np.zeros(N, bool)
for a, b in seg: sp[round(a*SR):round(b*SR)] = True
flat = mus.copy(); base = lufs(flat[:E][sp[:E]]); g0 = nl-UNDER-base
mus *= (10**((g0+DUCK*duck)/20))[:, None]; mus[E:] = 0
fo = round(0.012*SR); mus[E-fo:E] *= np.linspace(1, 0, fo)[:, None]   # 即カット(クリック防止12ms)
print(f'ナレ {nl:.1f} LUFS / 発話中BGM {lufs(mus[:E][sp[:E]]):.1f} LUFS (差 {nl-lufs(mus[:E][sp[:E]]):.1f} dB)  発話区間 {len(seg)}')
# ---- 効果音(ノイズ成形の合成。BGMには使わない) ----
R = np.random.default_rng(20); sfx = np.zeros((N, 2), np.float32)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos'), x)
def add(at, x, db, pan=0.0):
    x = x/(np.max(np.abs(x))+1e-9)*10**(db/20); s = round(at*SR); x = x[max(0, -s):]; s = max(0, s); x = x[:N-s]
    sfx[s:s+len(x), 0] += x*np.sqrt((1-pan)/2)*1.414; sfx[s:s+len(x), 1] += x*np.sqrt((1+pan)/2)*1.414
def k(d): return np.arange(round(d*SR))/SR
def sweep(d, f0, f1):  # 帯域が動くノイズ
    n = R.standard_normal(round(d*SR)); o = np.zeros_like(n); M = 12; L = len(n)//M
    w = np.hanning(2*L)
    for i in range(M+1):
        s = (i-1)*L; f = f0*(f1/f0)**(i/M); c = bp(n, f*0.7, min(f*1.5, 20000)); a, b = max(0, s), min(len(n), s+2*L); o[a:b] += c[a:b]*w[a-s:b-s]
    return o
def whoosh(d=0.42): x = sweep(d, 350, 3800); q = k(d)/d; return x*np.sin(np.pi*np.minimum(1, q[:len(x)]**0.7))**2
def boom(d=1.9): q = k(d); n = sosfilt(butter(2, 180, 'lp', fs=SR, output='sos'), R.standard_normal(len(q))); ph = 2*np.pi*(41*q+5.5*(1-np.exp(-10*q))); return np.minimum(1, q*400)*(np.sin(ph)*np.exp(-q*2.6)+0.35*np.sin(2*ph)*np.exp(-q*5)+0.8*n/np.std(n)*0.3*np.exp(-q*9))*np.clip((d-q)/0.4, 0, 1)
def thud(): q = k(0.35); return np.sin(2*np.pi*(62*q+3*(1-np.exp(-22*q))))*np.exp(-q*12)*np.minimum(1, q*500)
def riser(d=2.0): x = sweep(d, 260, 6500); q = k(d); x = x/np.std(x); return x*(q/d)**2.3
def pen(d=0.9): q = k(d); return bp(R.standard_normal(len(q)), 1800, 6500)*(0.55+0.45*np.sin(2*np.pi*11*q))*np.minimum(1, q/0.05)*np.minimum(1, (d-q)/0.08)
def paper(d=0.55): q = k(d); n = bp(R.standard_normal(len(q)), 900, 9000); gr = np.repeat(R.random(len(q)//240+1)**3, 240)[:len(q)]; return n*(0.15+gr)*np.sin(np.pi*q/d)**0.5
def glitch(d=0.3): q = k(d); gate = np.repeat(R.random(len(q)//900+1) > 0.45, 900)[:len(q)]; return (bp(R.standard_normal(len(q)), 500, 8000)*0.6+0.25*np.sign(np.sin(2*np.pi*118*q)))*gate*np.minimum(1, (d-q)/0.03)
S = T['SHOTS']
def tick(): q = k(0.09); return bp(R.standard_normal(len(q)), 2200, 9000)*np.exp(-q*70)+0.5*np.sin(2*np.pi*1900*q)*np.exp(-q*60)
add(0, thud(), -17)
for s in S:                                            # カード: 叩きつけ=打音 / 滑り込み=紙 + 風切り
    for c in s['o'].get('cards', [])+([s['o']['card']] if 'card' in s['o'] else []):
        pan = float(np.clip(c.get('fx', 0)/2600, -0.5, 0.5))
        if c.get('slam'): add(c['at'], thud(), -14); add(c['at'], paper(0.25), -24, pan)
        elif c.get('fx') or c.get('fy'): add(c['at']-0.06, paper(0.45), -21, pan); add(c['at']-0.10, whoosh(0.4), -26, pan); add(c['at']+0.38, thud(), -23)
for p in T['BOARD']['pins']: pan = p['x']/1600; add(p['at'], paper(0.3), -20, pan); add(p['at']+0.10, tick(), -15, pan); add(p['at']+0.10, thud(), -13, pan)
for a, b, at in T['BOARD']['lines']: add(at, whoosh(0.4), -25); add(at+0.38, tick(), -24)
add(45.9, thud(), -15); add(48.15, thud(), -14); add(35.0, thud(), -17)
for tr in T['TRANS']:
    a = tr['t']
    if tr['k'] == 'zoom': add(a-0.22, whoosh(), -19)
    elif tr['k'] == 'flash': add(a, thud(), -13); add(a-0.18, whoosh(0.36), -21)
    elif tr['k'] == 'glitch': add(a-0.02, glitch(tr['d']), -23)
    elif tr['k'] == 'tear': add(a, paper(), -15); add(a, boom(1.2), -13)
for a in (12.2, 27.2): add(a, thud(), -15)
for a in (58.55, 59.2): add(a, paper(0.4), -21)
add(61.2, pen(), -21); add(63.93, boom(1.3), -11)
for i in range(26): add(42.05+i*0.075, thud()[:4800]*np.linspace(1, 0, 4800), -25)
add(END-2.0, riser(2.0), -13); add(END, boom(1.9), -4.5)
sfx[round(T['LOGO']*SR):] = 0                         # ロゴ区間は 48kHz PCM の完全無音
# ---- 仕上げ: 4倍オーバーサンプルのトゥルーピークリミッター + AAC実測で追い込み ----
mix = np.repeat(nar[:, None], 2, 1)+mus+sfx; lim = 10**(-2.6/20)
def limit(x):
    up = np.max(np.abs(resample_poly(x, 4, 1, axis=0)), 1); up = up[:len(up)//4*4].reshape(-1, 4).max(1)[:len(x)]; need = np.minimum(1, lim/np.maximum(up, 1e-9))
    w = 240; p = np.pad(need, (w, w), mode='edge'); from_min = np.lib.stride_tricks.sliding_window_view(p, 2*w+1)[:, ::8].min(1); g = np.convolve(np.pad(from_min, (w//2, w//2), mode='edge'), np.ones(w+1)/(w+1), 'valid')[:len(x)]
    return x*g[:, None]
gain = -14-nl
for i in range(8):
    y = limit(mix*10**(gain/20)); y[round(T['LOGO']*SR):] = 0; sf.write(D/'work/mix.wav', y, SR, subtype='PCM_24')
    ff('-i', 'work/mix.wav', '-c:a', 'aac', '-b:a', '256k', 'work/mix.m4a'); I, P = measure('work/mix.m4a'); print(f'AAC実測 {I} LUFS / {P} dBTP')
    if abs(I+14) <= 0.15 and P <= -1.6: break
    gain += -14-I
    if P > -1.6: lim *= 10**(-(P+1.8)/20)
else: sys.exit('収束しません')
json.dump({'nar_bgm_db': round(nl-lufs(mus[:E][sp[:E]]), 2), 'lufs': I, 'dbtp': P, 'segments': seg}, open(D/'work/mix.json', 'w'))

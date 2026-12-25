"""03_mix.py  ナレ(1.06倍) + CC0実曲BGM + C11(BGM抜き・ディップ) + C12(±30ms同期の効果音) → 48kHz PCM 1本 → AAC実測で -14 LUFS / -1.5 dBTP 以下
使い方: python 03_mix.py [--p480]   (work/nar_106_48k.wav は 02_align.py が作る)"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
D = Path(__file__).resolve().parent; SR = 48000
T = json.loads(subprocess.run(['node', '-e', "import('./timeline.js').then(m=>console.log(JSON.stringify({END:m.END,LOGO:m.LOGO,DUR:m.DUR,CUES:m.CUES,DIPS:m.DIPS,PAUSES:m.PAUSES})))"], cwd=D, capture_output=True, text=True, check=True).stdout)
LIM, KB = (-4.8, 160) if '--p480' in sys.argv else (-2.6, 256)
END, DUR = T['END'], T['DUR']; N = round(DUR*SR); E = round(END*SR); t = np.arange(N)/SR
nar = sf.read(D/'work/nar_106_48k.wav', dtype='float32')[0]
for at, d in sorted(T['PAUSES'], reverse=True):       # C12 声の間: 無音部分にだけ静寂を足す(声は切らない)
    i = round(at*SR); assert 20*np.log10(np.sqrt(np.mean(nar[i-480:i+480]**2))+1e-9) < -60, f'無音でない {at}'; nar = np.concatenate([nar[:i], np.zeros(round(d*SR), np.float32), nar[i:]])
nar = np.pad(nar, (0, max(0, N-len(nar))))[:N].copy()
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
dip = np.zeros(N)                                     # C11: 線形(dB)ランプの自動化。-60以下は完全抜き
for a, b, db, r in T['DIPS']: dip = np.minimum(dip, np.interp(t, [a, a+r, b-0.02, b+(0.02 if db <= -60 else 0.35)], [0, db, db, 0]) if b < DUR else np.interp(t, [a-0.02, a], [0, db]))
mus *= np.where(dip <= -59.9, 0, 10**(dip/20))[:, None]
print(f'ナレ {nl:.1f} LUFS / 発話中BGM {lufs(mus[:E][sp[:E]]):.1f} LUFS (差 {nl-lufs(mus[:E][sp[:E]]):.1f} dB)  発話区間 {len(seg)}')
# ---- 効果音(ノイズ・減衰音の合成)。時刻は timeline.js の CUES だけ。音の山(2ms包絡の最大)をその時刻に合わせる ----
R = np.random.default_rng(20); sfx = np.zeros((N, 2), np.float32)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lp', fs=SR, output='sos'), x)
def k(d): return np.arange(round(d*SR))/SR
def ns(q): return R.standard_normal(len(q))
def env(x): return np.sqrt(np.convolve(x**2, np.ones(96)/96, 'same'))
def sweep(d, f0, f1):
    n = R.standard_normal(round(d*SR)); o = np.zeros_like(n); M = 12; L = len(n)//M; w = np.hanning(2*L)
    for i in range(M+1): s = (i-1)*L; f = f0*(f1/f0)**(i/M); c = bp(n, f*0.7, min(f*1.5, 20000)); a, b = max(0, s), min(len(n), s+2*L); o[a:b] += c[a:b]*w[a-s:b-s]
    return o
def low(d, f, dec, drop=4): q = k(d); return np.sin(2*np.pi*(f*q+drop*(1-np.exp(-20*q))))*np.exp(-q*dec)*np.minimum(1, q*600)*np.clip((d-q)/0.05, 0, 1)
def whoosh(d=0.5): x = sweep(d, 300, 3400); q = k(d)[:len(x)]/d; x = x/np.maximum(env(x), np.std(x)*0.3); return x*np.exp(-((q-0.55)/0.17)**2)
def slide(d=0.7): q = k(d); return bp(ns(q), 500, 2600)*np.sin(np.pi*q/d)**2
def click(f=2400, dec=220, d=0.05): q = k(d); return (bp(ns(q), 1500, 8000)*0.7+np.sin(2*np.pi*f*q)*0.35)*np.exp(-q*dec)
def shutter(): x = click(1800, 160, 0.09); y = click(1300, 140, 0.05)*0.35; x[round(0.035*SR):][:len(y)] += y[:len(x)-round(0.035*SR)]; return x
def boom(d=1.8): q = k(d); return low(d, 40, 2.6, 5.5)+0.3*low(d, 80, 5, 3)+0.25*lp(ns(q), 200)/0.09*np.exp(-q*14)*0.3
def pop(): q = k(0.10); return np.sin(2*np.pi*(420*q+9*(1-np.exp(-60*q))))*np.exp(-q*46)*np.minimum(1, q*900)
def paper(d=0.5): q = k(d); gr = np.repeat(R.random(len(q)//240+1)**2, 240)[:len(q)]; return bp(ns(q), 900, 8000)*(0.35+gr*0.5)*np.exp(-((q/d-0.5)/0.17)**2)
def pen(d=0.35): q = k(d); return bp(ns(q), 1800, 6500)*(0.6+0.4*np.sin(2*np.pi*13*q))*np.sin(np.pi*q/d)**0.7
GEN = {'hit': lambda: low(0.6, 52, 8, 4)+0.18*np.pad(click(900, 90), (0, round(0.55*SR)))[:round(0.6*SR)], 'sub': lambda: low(0.9, 38, 5, 3), 'rumble': lambda: lp(ns(k(1.6)), 90)/0.05*np.exp(-((k(1.6)-0.35)/0.45)**2), 'clunk': lambda: low(0.35, 95, 14, 3)+0.5*np.pad(click(700, 70), (0, round(0.30*SR)))[:round(0.35*SR)],
  'snap': lambda: np.pad(click(1500, 90, 0.08), (0, round(0.27*SR)))+low(0.35, 60, 11, 3)*0.8, 'key': lambda: click(R.uniform(2000, 2900), 260, 0.03), 'enter': lambda: click(1200, 80, 0.12), 'tick': lambda: click(1900, 150), 'beep': lambda: np.sin(2*np.pi*1320*k(0.09))*np.sin(np.pi*k(0.09)/0.09)**0.6, 'boom': boom, 'drop': lambda: boom(2.4),
  'logo': lambda: sum(np.sin(2*np.pi*f*k(3.0))*np.exp(-k(3.0)*c)*g for f, c, g in ((98, 1.3, 1), (196, 1.7, .5), (294, 2.2, .3), (588, 3.2, .1)))*np.minimum(1, k(3.0)*60)*np.clip((3.0-k(3.0))/0.6, 0, 1), 'whoosh': whoosh, 'slide': slide, 'shutter': shutter, 'pop': pop, 'paper': paper, 'pen': pen}
log = []
for at, kind, db, comp, *pan in sorted(T['CUES'], key=lambda c: c[0]):
    x = GEN[kind](); x = x/np.max(np.abs(x))*10**(db/20); pk = int(np.argmax(env(x))); s = round(at*SR)-pk; cut = max(0, -s); x = x[cut:]; s = max(0, s); x = x[:N-s]; p = pan[0] if pan else 0.0
    sfx[s:s+len(x), 0] += x*np.sqrt((1-p)/2)*1.414; sfx[s:s+len(x), 1] += x*np.sqrt((1+p)/2)*1.414; log.append([at, kind, comp, round((s+int(np.argmax(env(x))))/SR, 4)])
errs = [abs(a-b)*1000 for a, _, _, b in log]; assert max(errs) <= 30, '同期ずれ'; print(f'効果音 {len(log)}発 同期誤差 最大{max(errs):.1f}ms')
# ---- 仕上げ: 4倍オーバーサンプルのトゥルーピークリミッター + AAC実測で追い込み ----
mix = np.repeat(nar[:, None], 2, 1)+mus+sfx; lim = 10**(LIM/20)
def limit(x):
    up = np.max(np.abs(resample_poly(x, 4, 1, axis=0)), 1); up = up[:len(up)//4*4].reshape(-1, 4).max(1)[:len(x)]; need = np.minimum(1, lim/np.maximum(up, 1e-9))
    w = 240; p = np.pad(need, (w, w), mode='edge'); from_min = np.lib.stride_tricks.sliding_window_view(p, 2*w+1)[:, ::8].min(1); g = np.convolve(np.pad(from_min, (w//2, w//2), mode='edge'), np.ones(w+1)/(w+1), 'valid')[:len(x)]
    return x*g[:, None]
gain = -14-nl
for i in range(8):
    y = limit(mix*10**(gain/20)); sf.write(D/'work/mix.wav', y, SR, subtype='PCM_24')
    ff('-i', 'work/mix.wav', '-c:a', 'aac', '-b:a', f'{KB}k', 'work/mix.m4a'); I, P = measure('work/mix.m4a'); print(f'AAC実測 {I} LUFS / {P} dBTP')
    if abs(I+14) <= 0.15 and P <= -1.6: break
    gain += -14-I
    if P > -1.6: lim *= 10**(-(P+1.8)/20)
else: sys.exit('収束しません')
gaps = {n: round(next(a for a, _ in seg if a > q)-max(b for _, b in seg if b < q+0.25), 2) for n, q in (('「1棟も建っていない」の後', 53.0), ('「ゼロ回だ」の直前', 64.05), ('「ゼロ回だ」の後', 65.6))}; print(gaps)
json.dump({'gaps': gaps, 'cues': log, 'sync_ms': round(max(errs), 1), 'limiter_db': round(20*np.log10(lim), 2), 'black_dbfs': round(float(20*np.log10(np.sqrt(np.mean(y[round((T['LOGO']-0.35)*SR):round(T['LOGO']*SR)]**2))+1e-9)), 1), 'nar_bgm_db': round(nl-lufs(mus[:E][sp[:E]]), 2), 'lufs': I, 'dbtp': P, 'segments': seg}, open(D/'work/mix.json', 'w'))

"""04_export.py  映像+音声の結合 → 720p(9MB未満・2パス) → 両方を実測して report.json へ
使い方: python 04_export.py  (先に render.mjs full と 03_mix.py を実行。ffmpegは常に1本)"""
import json, re, subprocess, threading, time
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; N = 'ep2_v20_magnates_act1_p1'; LIMIT = 9_000_000; peak = [0.0]
def rss():  # ffmpeg / Chromium / node / python の合計RSS(MB)
    kb = 0
    for l in subprocess.run(['ps', '-eo', 'rss=,comm='], capture_output=True, text=True).stdout.splitlines():
        r, c = l.split(None, 1); kb += int(r) if re.match('ffmpeg|chrom|headless|node|python', c) else 0
    return kb/1024
def watch():
    while True: peak[0] = max(peak[0], rss()); time.sleep(0.5)
threading.Thread(target=watch, daemon=True).start()
def ff(*a, raw=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], cwd=D, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode()[-1500:])
    return r.stdout if raw else r.stderr.decode()
def loud(f):
    s = ff('-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-').split('Summary:')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], cwd=D, capture_output=True, text=True).stdout)
def luma(f):  # 本編(黒画面・ロゴを除く)の全フレームの輝度中央値(0-255)
    r = np.frombuffer(ff('-i', f, '-vf', 'fps=2,scale=320:180,format=gray,scale=in_range=tv:out_range=pc', '-f', 'rawvideo', '-', raw=True), np.uint8).reshape(-1, 180*320)
    m = np.median(r[:int(T['END']*2)], axis=1); return float(np.median(m)), float(m.min()), float(np.argmin(m)/2)
T = json.loads(subprocess.run(['node', '-e', "import('./timeline.js').then(t=>console.log(JSON.stringify({END:t.END,DUR:t.DUR,S:t.SHOTS.map(s=>[s.kind,s.end-s.t])})))"], cwd=D, capture_output=True, text=True, check=True).stdout)
hd, sd = N+'_1080p.mp4', N+'_720p.mp4'
ff('-i', 'work/video.mp4', '-i', 'work/mix.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-t', T['DUR'], '-movflags', '+faststart', hd)
a_size = (D/'work/mix.m4a').stat().st_size
kb = int((LIMIT*0.965-a_size)*8/T['DUR']/1000)
for _ in range(4):  # 粒子感で目標を超えることがあるため、9MB未満になるまでビットレートを下げる
    v = ['-vf', 'scale=1280:720:flags=lanczos,hqdn3d=4:3:7:6', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{kb*4}k', '-bufsize', f'{kb*8}k', '-threads', '3', '-g', '250', '-passlogfile', 'work/x264']
    ff('-i', hd, *v, '-pass', '1', '-an', '-f', 'null', '-')
    ff('-i', hd, *v, '-pass', '2', '-c:a', 'copy', '-movflags', '+faststart', sd); size = (D/sd).stat().st_size; print('720p', kb, 'kbps', size, flush=True)
    if size < LIMIT: break
    kb = int(kb*(LIMIT*0.965-a_size)/(size-a_size))
rep = {}
for n, f in (('1080p', hd), ('720p', sd)):
    I, P = loud(f); b = (D/f).stat().st_size; rep[n] = {'sec': round(dur(f), 2), 'bytes': b, 'MB': round(b/1e6, 2), 'LUFS': I, 'dBTP': P}
    if abs(I+14) > 0.5 or P > -1.5: raise SystemExit(f'音量が規定外: {f} {I} LUFS {P} dBTP')
if rep['720p']['bytes'] >= LIMIT: raise SystemExit('720pが9MB以上')
med, lo, at = luma(hd); body = [s for s in T['S'] if s[0] != 'title']; tot = sum(s[1] for s in body)
rep |= {'輝度中央値': med, '最も暗い時点': {'輝度': lo, '秒': at}, '実写比率%': round(100*sum(s[1] for s in body if s[0] == 'real')/tot, 1), '模式図比率%': round(100*sum(s[1] for s in body if s[0] == 'zu')/tot, 1), '書出し時ピークRSS_MB': round(peak[0])}
(D/'report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), 'utf8'); print(json.dumps(rep, ensure_ascii=False, indent=1))

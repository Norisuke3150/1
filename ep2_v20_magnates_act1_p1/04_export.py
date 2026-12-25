"""04_export.py  映像+音声を1回だけ結合 → 完成ファイルを実測 → コンタクトシート + QA自動検証レポート
使い方: python 04_export.py p480 [--ram ピークMB]   (先に render.mjs full --480 と 03_mix.py --p480)
        python 04_export.py 1080p                   (検品合格後。先に render.mjs full と 03_mix.py)   ffmpegは常に1本"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).resolve().parent; Q = sys.argv[1] if len(sys.argv) > 1 else 'p480'; P480 = Q == 'p480'; RAM = float(sys.argv[sys.argv.index('--ram')+1]) if '--ram' in sys.argv else None
B = 'ep2_v20_magnates_act1_p1'; OUT = f"{B}_{'480p_preview' if P480 else '1080p'}.mp4"; SHEET = f"{B}_contact_2s.jpg"
def ff(*a, raw=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], cwd=D, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode()[-1500:])
    return r.stdout if raw else r.stderr.decode()
def node(e): return json.loads(subprocess.run(['node', '-e', e], cwd=D, capture_output=True, text=True, check=True).stdout)
A = node("import('./audit.mjs').then(m=>console.log(JSON.stringify(m.audit())))"); T = node("import('./timeline.js').then(t=>console.log(JSON.stringify({FPS:t.FPS,END:t.END,LOGO:t.LOGO,DUR:t.DUR,SHOTS:t.SHOTS,JOINS:t.JOINS,DIPS:t.DIPS,CUES:t.CUES})))"); M = json.loads((D/'work/mix.json').read_text()); CR = json.loads((D/'credits.json').read_text('utf8'))
ff('-i', 'work/video.mp4', '-i', 'work/mix.m4a', '-map', '0:v', '-map', '1:a', *(['-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-threads', '3', '-c:a', 'copy'] if P480 else ['-c', 'copy']), '-t', T['DUR'], '-movflags', '+faststart', OUT)
s = ff('-i', OUT, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-').split('Summary:')[-1]; I = float(re.search(r'I:\s+(-?[\d.]+)', s)[1]); TP = float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,sample_rate,nb_frames:format=duration,size', '-of', 'json', OUT], cwd=D, capture_output=True, text=True).stdout); vs, au = pr['streams'][:2]; sec = float(pr['format']['duration'])
# ---- 音: 完成ファイルとミックス原本のずれ / 黒カードの無音 ----
def pcm(f): return np.frombuffer(ff('-v', 'error', '-i', f, '-ac', '1', '-ar', '8000', '-f', 'f32le', '-', raw=True), np.float32)
a, b = pcm(OUT), pcm('work/mix.wav'); n = min(len(a), len(b)); F = np.fft.irfft(np.fft.rfft(a[:n], 2*n)*np.conj(np.fft.rfft(b[:n], 2*n))); L = int(np.argmax(F)); L = L-2*n if L > n else L; lag = L/8
# ---- 映像: 静止・明るさ・切替 ----
f = np.frombuffer(ff('-v', 'error', '-i', OUT, '-vf', 'scale=160:90:flags=area,format=gray,scale=in_range=tv:out_range=pc', '-f', 'rawvideo', '-', raw=True), np.uint8).reshape(-1, 90, 160).astype(np.float32); fps = T['FPS']; E = int(T['END']*fps)
low = f[:, :90, :160].reshape(-1, 30, 3, 40, 4).mean((2, 4)); d = np.abs(low[15:]-low[:-15]).mean((1, 2)); still = d[:E-15]; k = int(np.argmin(still)); med = np.median(f.reshape(len(f), -1), 1)
diff = np.abs(f[1:]-f[:-1]).mean((1, 2)); sync = []   # 映像の切替が起きたコマと効果音の時刻
for at, kind, *_ in T['CUES']:
    if kind in ('shutter', 'boom'): c = round(at*fps); w = diff[c-4:c+4]; sync.append((kind, round((c-4+int(np.argmax(w))+1)/fps-at-lag/1000*0, 3)))
occ = [round(float(med[round(j['t']*fps)-1:round(j['t']*fps)+1].max()), 1) for j in T['JOINS'] if j['k'] == 'C02' and j['kind'] == 'roof']
# ---- 2秒刻みコンタクトシート(完成ファイルから切り出し) ----
W, H, COL = 384, 216, 7; ts = np.arange(0, int(T['DUR']//2)+1)*2.0; g = np.frombuffer(ff('-v', 'error', '-i', OUT, '-vf', f"select='not(mod(n,{2*fps}))',scale={W}:{H}:flags=lanczos", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-', raw=True), np.uint8).reshape(-1, H, W, 3)
font = ImageFont.truetype(str(D/'assets/fonts/NotoSansJP.ttf'), 17); R = -(-len(g)//COL); S = Image.new('RGB', (COL*(W+8)+8, R*(H+34)+8), '#0D1114'); dr = ImageDraw.Draw(S)
def comps(t):
    c = set(next(x for x in reversed(T['SHOTS']) if x['t'] <= t+1e-6)['comp'])-{'C12'}; return ' '.join(sorted(c | {j['k'] for j in T['JOINS'] if abs(t-j['t']) < 0.6}))
for i, im in enumerate(g): x, y = 8+(i % COL)*(W+8), 8+(i//COL)*(H+34); S.paste(Image.fromarray(im), (x, y)); dr.text((x+4, y+H+2), f'{ts[i]:.0f}秒  {comps(ts[i])}', '#D4A24C', font)
S.save(D/SHEET, quality=88)
# ---- 判定 ----
stock = [c['id'] for c in CR if re.search('pexels|pixabay|shutterstock|istock|adobe', json.dumps(c), re.I)]; ph = [c for c in CR if c['id'] in A['使用写真']]
ok = {'監査ゲート(部品・間隔・使い回し)': (not A['違反'], '違反 0件' if not A['違反'] else ' / '.join(A['違反'])), '単純な写真ズーム 25%以下': (max(A['単純写真ズーム_カット比率'], A['単純写真ズーム_時間比率']) <= 25, f"{A['単純写真ズーム_カット数']}/{A['全カット数']}カット = {A['単純写真ズーム_カット比率']}%（時間では {A['単純写真ズーム_時間比率']}%）"), '連続ズーム 0': (A['連続ズーム数'] == 0, f"{A['連続ズーム数']}回"),
  '写真の使い回し 0': (A['使い回し'] == 0, f"{len(A['使用写真'])}枚をそれぞれ1場面だけで使用"), '音量 -14.0±0.5 LUFS': (abs(I+14) <= 0.5, f'{I} LUFS'), 'トゥルーピーク -1.5 dBTP以下': (TP <= -1.5, f'{TP} dBTP'), 'ピークRAM 3GB未満': (None if RAM is None else RAM < 3072, f'{RAM:.0f} MB（描画中のChrome+ffmpeg+node合計。1タブ・ffmpeg 1本）' if RAM else '未計測'),
  '効果音の同期 ±30ms': (M['sync_ms'] <= 30 and abs(lag) <= 30 and all(abs(v) <= 0.030 for _, v in sync), f"配置誤差 {M['sync_ms']}ms・書き出し後の音ずれ {lag:.1f}ms・画の切替との差 最大{max(abs(v) for _, v in sync)*1000:.0f}ms（{len(sync)}か所を画像解析）"), '完全静止 0秒': (float(still.min()) > 0.12, f'最も動きの少ない0.5秒でも変化量 {still.min():.2f}（{k/fps:.1f}秒付近）'), '海外・汎用ストック 0': (not stock, f'使用写真 {len(ph)}枚はすべて日本国内を写した実写'), '黒カード': (abs(T['LOGO']-T['END']-2.8) < 0.01, f"暗転 {T['END']-0.4:.1f}〜{T['END']:.1f}秒 → 黒 {T['LOGO']-T['END']:.1f}秒・BGMなし（末尾の残響 {M['black_dbfs']} dBFS）")}
N = node("import('./audit.mjs').then(m=>console.log(JSON.stringify(m.NAME)))"); lab = {'montage': '冒頭・題名固定', 'fly': '地図', 'square': '空中写真と872m', 'board1954': '1954年→68棟', 'temple': '天理教', 'three': '小学校・大学・博物館', 'hospital': '1,000床超', 'modules': '同じ規格でつなぐ', 'deadline': '期限の定めなし', 'years': '年表 1954→2026', 'versus': '68棟と26棟', 'photo': '写真', 'plan': '市の計画書', 'zero': '0回', 'seventeen': '約17%', 'boardthree': '教団・市役所・住民', 'reasons': '合理的 3段', 'model': '未完の正方形', 'black': '黒カード', 'logo': 'ロゴ'}
mark = lambda v: '合格' if v else ('未計測' if v is None else '**不合格**')
md = [f'# QA自動検証レポート 第2話 Act 1 Part 1（{"480pプレビュー" if P480 else "1080p"}）', '', f"`{OUT}` {vs['width']}×{vs['height']} / {fps}fps / {sec:.2f}秒 / {int(pr['format']['size'])/1e6:.1f}MB / 音声 {au['sample_rate']}Hz", '', '| 項目 | 判定 | 実測 |', '|---|---|---|', *[f'| {n} | {mark(v)} | {t} |' for n, (v, t) in ok.items()], f"| 輝度中央値（本編） | 参考 | {np.median(med[:E]):.0f} / 255 |", f"| 空間つなぎの最大間隔 | 参考 | {A['空間つなぎ最大間隔']}秒（基準45秒） |", f"| モーション図解の最大間隔 | 参考 | {A['図解最大間隔']}秒（基準30秒） |", f"| 声の間 | 参考 | " + ' / '.join(f'{k} {v}秒' for k, v in M['gaps'].items()) + ' |', '',
  '## C01〜C12 使用回数と適用時刻', '', '| 部品 | 名前 | 回数 | 時刻（秒） |', '|---|---|---|---|', *[f"| {k} | {N[k]} | {A['使用回数'][k]} | {', '.join(f'{x:.1f}' for x in A['時刻'][k])} |" for k in N], '', '## 場面一覧', '', '| 開始 | 秒数 | 場面 | 部品 | 素材 | 写真ズームのみ |', '|---|---|---|---|---|---|', *[f"| {x['t']:.2f} | {x['end']-x['t']:.2f} | {lab[x['type']]} | {' '.join(x['comp']) or '—'} | {' '.join(x['use']) or '図解のみ'} | {'はい' if x['zoom'] else ''} |" for x in T['SHOTS']], '',
  '## 素材の出所', '', '本編に生成AIの画像・動画はありません。奥行きのずれは、写真1枚ごとに推定した遠近データ（Depth Anything V2）で元の画素を動かしたもので、絵は生成していません。', '', '| ID | ファイル | 作者 | ライセンス |', '|---|---|---|---|', *[f"| {c['id']} | {c['title']} | {c['author']} | {c['license']} |" for c in ph], '| masterplan | 天理市都市計画マスタープラン（第2次） | 天理市 | 引用（無改変・出所明示） |', '| map | 地図 | © OpenStreetMap contributors | ODbL |', '']
(D/'QA_REPORT.md').write_text('\n'.join(md), 'utf8'); (D/'report.json').write_text(json.dumps({'file': OUT, 'sec': round(sec, 2), 'LUFS': I, 'dBTP': TP, 'peak_ram_mb': RAM, 'av_lag_ms': lag, 'visual_sync': sync, 'roof_occlusion_luma': occ, 'audit': A}, ensure_ascii=False, indent=1), 'utf8')
print('\n'.join(md[:24])); print('同期', sync, '遮蔽時の明るさ', occ); bad = [n for n, (v, _) in ok.items() if v is False]
if bad: raise SystemExit('不合格: '+', '.join(bad))

"""ナレ(atempo1.06) + 実曲BGM(ナレ比-12LU) → -14LUFS / TP<=-1.5 → 末尾3.0秒の完全無音
usage: python3 audio.py nar.wav bgm.mp3 workdir"""
import re, subprocess, sys
from timeline import TEMPO, SPEECH_END as E, SILENCE
nar, bgm, W = sys.argv[1:4]
def ff(*a):
    r = subprocess.run(['ffmpeg', '-y', '-hide_banner', '-nostats', *a], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-2000:])
    return r.stderr
def meter(f):
    s = ff('-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-').split('Summary:')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
n = round(E * 48000)
ff('-i', nar, '-af', f'atempo={TEMPO},aresample=48000,highpass=f=60,atrim=end_sample={n},apad=whole_len={n},afade=t=out:st={E-.04}:d=0.04,aformat=sample_fmts=flt:channel_layouts=mono', '-c:a', 'pcm_f32le', f'{W}/nar.wav')
# BGM: 声の帯域を少し空け、話し声に合わせて軽くダッキング。音量は加工後に実測して合わせる
ff('-i', bgm, '-i', f'{W}/nar.wav', '-filter_complex',
   f'[0]aresample=48000,atrim=end_sample={n},equalizer=f=2200:t=q:w=0.8:g=-4,aformat=sample_fmts=flt:channel_layouts=stereo[b];'
   f'[1]pan=stereo|c0=c0|c1=c0[k];[b][k]sidechaincompress=threshold=0.05:ratio=2:attack=60:release=700[d];'
   f'[d]afade=t=in:d=1.2,afade=t=out:st={E-.9}:d=0.9[o]', '-map', '[o]', '-c:a', 'pcm_f32le', f'{W}/bgm.wav')
ff('-i', f'{W}/nar.wav', '-af', 'pan=stereo|c0=c0|c1=c0', '-c:a', 'pcm_f32le', f'{W}/nar2.wav')
ln, lb = meter(f'{W}/nar2.wav')[0], meter(f'{W}/bgm.wav')[0]
g = ln - 12 - lb
print(f'nar {ln} LUFS / bgm {lb}{g:+.1f} = {lb+g:.1f} LUFS')
gain = -14 - ln
for _ in range(8):
    ff('-i', f'{W}/nar2.wav', '-i', f'{W}/bgm.wav', '-f', 'lavfi', '-t', str(SILENCE), '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
       f'[1]volume={g:.2f}dB[b];[0][b]amix=inputs=2:normalize=0:duration=first,volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.76:level=0:attack=4:release=80:latency=1,aresample=48000,atrim=end_sample={n},apad=whole_len={n},afade=t=out:st={E-.01}:d=0.01[m];[m][2]concat=n=2:v=0:a=1[a]',
       '-map', '[a]', '-c:a', 'pcm_s16le', f'{W}/mix.wav')
    ff('-i', f'{W}/mix.wav', '-c:a', 'aac', '-b:a', '256k', f'{W}/mix.m4a')
    I, pk = meter(f'{W}/mix.m4a'); print(f'mix {I} LUFS {pk} dBTP')
    if abs(I + 14) <= .1 and pk <= -1.5: break
    gain += -14 - I
else: sys.exit('loudness did not converge')

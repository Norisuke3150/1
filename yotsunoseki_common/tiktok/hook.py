"""TikTok版の冒頭に約10秒の「つかみ」を足す。本編の音声つき場面を抜き、字幕の部分を切り落として寄せ、下の黒帯に大きな字幕を出す。
使い方: python3 hook.py <ep05|...>   (先に tiktok.py で out/tiktok_<ep>.mp4 を作っておく) -> out/tiktok_<ep>_hook.mp4"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from tiktok import EPS, HERE, R, W, H, VH, VY, YEL, WHITE, BLK, fit
sys.path.insert(0, os.path.join(R, "ep08_gym_claude/src"))
import audio
SR, FPS = 48000, 30
# (開始, 終了, 切り出しx[1920基準], [(字幕の開始, 1行目, 2行目)])  時刻は横動画のもの。2行目を黄色にする
HOOK = {
    "ep05": [(696.55, 700.70, 498, [(0, "", "なんで？"), (697.5, "ミホ、今日いちばん", "何もしてなかったじゃん")]),
             (738.95, 744.65, 498, [(0, "", "才能の差じゃない"), (740.65, "違いは、朝の、", "ほんの数分にある")])],
    "ep06": [(984.62, 987.60, 100, [(0, "いちばん点を取った人が", "いちばん疲れてる")]),
             (1145.95, 1148.50, 249, [(0, "スマホを見る5分は、", "休憩じゃない")]),
             (1149.38, 1152.50, 249, [(0, "段取りを考え続ける15分も", "休憩じゃない")])],
    "ep07": [(598.15, 600.32, 180, [(0, "", "よし、完璧っす！")]),
             (930.17, 934.20, 249, [(0, "俺、土曜に30枚", "ぜんぶ連続で正解したんすよ")]),
             (938.98, 941.02, 249, [(0, "じゃあ、なんで", "13点なんすか")]),
             (1091.80, 1094.15, 249, [(0, "勉強の手応えは、", "ウソをつく")])],
    "ep08": [(494.18, 497.00, 250, [(0, "リョウ、最後に", "行ったの、いつ？")]),
             (501.48, 503.25, 340, [(0, "", "半年前だね")]),
             (1061.86, 1068.75, 249, [(0, "定額で払っているのは", "運動の料金じゃない"), (1065.6, "未来の自分を", "信じる料金だ")])],
}
CARD = 0.9          # 「その理由を、最初から」の長さ


def run(c): subprocess.run(c, check=True)


def pcm(path, a=None, d=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", f"{a:.4f}", "-t", f"{d:.4f}"] if a is not None else [])
    o = subprocess.run(c + ["-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(o, np.float32).copy()


def canvas(d, name, l1, l2, card=None):
    im = Image.open(f"{d}/bg.png").convert("RGB"); g = ImageDraw.Draw(im)
    g.rectangle((0, VY + VH + 4, W, H), fill=(0, 0, 0))
    if card:
        g.text((W / 2, VY + VH / 2), card, font=fit(BLK, card, 84, 960), fill=YEL, anchor="mm")
    f = fit(BLK, max((l1, l2), key=len), 88, 880)
    ys = (1300, 1415) if l1 else (0, 1330)
    for t, y, c in ((l1, ys[0], WHITE), (l2, ys[1], YEL)):
        if t:
            g.text((60, y), t, font=f, fill=c, anchor="lm")
    im.save(f"{d}/{name}.png"); return f"{d}/{name}.png"


def main(ep):
    d = f"{HERE}/out/{ep}"; src = os.path.join(R, EPS[ep]["src"]); base = f"{HERE}/out/tiktok_{ep}.mp4"; out = f"{HERE}/out/tiktok_{ep}_hook.mp4"
    inp, fc, au, k = [], "", [], 0
    clips = HOOK[ep]
    for i, (a, b, x, caps) in enumerate(clips):
        n = round((b - a) * FPS); inp += ["-ss", f"{a:.4f}", "-t", f"{n/FPS+.2:.4f}", "-i", src]; vi = k; k += 1
        fc += f"[{vi}:v]crop=2844:1600:{2*x}:0,scale={W}:{VH}:flags=lanczos,fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p,pad={W}:{H}:0:{VY}[p{i}_0];"
        for j, (t0, l1, l2) in enumerate(caps):
            inp += ["-i", canvas(d, f"cap{i}_{j}", l1, l2)]
            en = f"gte(t,{max(0, t0-a) if t0 else 0:.3f})"
            fc += f"[{k}:v]format=yuv420p,split[a{k}][b{k}];[a{k}]crop={W}:{VY}:0:0[t{k}];[b{k}]crop={W}:{H-VY-VH}:0:{VY+VH}[u{k}];"
            fc += f"[p{i}_{j}][t{k}]overlay=0:0:enable='{en}'[q{k}];[q{k}][u{k}]overlay=0:{VY+VH}:enable='{en}'[p{i}_{j+1}];"; k += 1
        fc += f"[p{i}_{len(caps)}]setsar=1[v{i}];"
        s = pcm(src, a, n / FPS); s = np.pad(s, (0, max(0, n * SR // FPS - len(s))))[:n * SR // FPS]
        r = int(.03 * SR); s[:r] *= np.linspace(0, 1, r); s[-r:] *= np.linspace(1, 0, r)
        au.append(s)
    nc = round(CARD * FPS)
    inp += ["-loop", "1", "-r", str(FPS), "-t", str(nc / FPS), "-i", canvas(d, "card", "", "", "その理由を、最初から")]
    fc += f"[{k}:v]format=yuv420p,setsar=1,trim=end_frame={nc}[vc];" + "".join(f"[v{i}]" for i in range(len(clips))) + f"[vc]concat=n={len(clips)+1}:v=1[v]"
    run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", f"{d}/hook.mp4"])
    # 音: 場面 + 切り替わりの低い音 + 締めの whoosh + 本編
    au.append(np.zeros(nc * SR // FPS, np.float32)); cuts = np.cumsum([len(s) for s in au]); h = np.concatenate(au)
    def add(name, at, db):
        s = np.asarray(audio.sfx(name), np.float32)
        if audio.SR != SR: s = np.interp(np.arange(int(len(s) * SR / audio.SR)) * audio.SR / SR, np.arange(len(s)), s).astype(np.float32)
        s = s / (abs(s).max() + 1e-9) * 10 ** (db / 20); at = max(0, int(at)); s = s[:len(h) - at]; h[at:at + len(s)] += s
    for c in cuts[:-2]: add("thud", c, -14)
    add("whoosh", cuts[-2], -13)
    h = np.clip(h, -.8, .8)
    np.concatenate([h, pcm(base)]).astype(np.float32).tofile(f"{d}/a.f32")
    open(f"{d}/l.txt", "w").write(f"file '{d}/hook.mp4'\nfile '{base}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/l.txt", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{d}/a.f32",
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    os.remove(f"{d}/a.f32"); print(ep, "hook", round(len(h) / SR, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])

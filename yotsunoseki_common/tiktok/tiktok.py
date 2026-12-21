"""横動画(16:9)をTikTok用の縦(1080x1920)に収め、上の余白に見出し、下の余白に章名を入れる。
使い方: python3 tiktok.py <ep05|ep06|ep07|ep08> [--still 秒]
右下のアイコン列と最下部の説明欄にかかる場所には文字を置かない。"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(HERE))
FD = os.path.join(R, "ep07_study_claude/assets/fonts/")
BLK, BOLD = FD + "NotoSansJP_900Black.ttf", FD + "NotoSansJP_700Bold.ttf"
W, H, VH, VY = 1080, 1920, 608, 606
RED, YEL, WHITE = (200, 22, 30), (255, 212, 71), (255, 255, 255)
EPS = {
    "ep05": dict(src="ep05_choice_claude/out/ep05_4K_final.mp4", band="決断疲れの正体",
                 head=("「選択肢が多すぎる」は", "本当の原因じゃない"), sub="同じ30個のカタログ、4人の選び方",
                 ch=[(0, "はじまり｜夕方のギフト選び"), (89, "アキラの席｜七時間四十分、巻き戻す"), (267, "リョウの席｜三十行の比較表"),
                     (491, "タクヤの席｜選ぶの、楽しい！"), (714, "ミホの席｜朝の、一回だけ"), (945, "終盤｜四つのダイヤル")]),
    "ep06": dict(src="ep06_rest_claude/out/ep06_20261210_114911_4K.mp4", band="休憩の取り方",
                 head=("スマホを見る5分は、", "休憩じゃない"), sub="同じ15分の休憩で、差がついた4人",
                 ch=[(0, "はじまり｜同じテスト、同じ休憩"), (86.2, "タクヤ｜5分だけ、のはずが"), (268.9, "アキラ｜止まらない男が止まった3分"),
                     (538.9, "リョウ｜一番いい点と、眠れない夜"), (721.6, "ミホ｜最下位スタートの15分"), (968.5, "終盤｜翌朝の4席")]),
    "ep07": dict(src="ep07_study_claude/out/ep07_20261210_133800_4K.mp4", band="勉強の「やったつもり」",
                 head=("10時間詰め込んだのに、", "13点だった"), sub="同じ試験を受けた4人の勉強法",
                 ch=[(0, "はじまり｜4人の答案"), (77.2, "リョウ｜3色のマーカー"), (322.9, "ミホ｜全部書けた月曜日"),
                     (521.2, "アキラ｜土曜日の10時間"), (704.7, "タクヤ｜1.5倍速の名講義"), (911.9, "終盤｜封筒の中の数字")]),
    "ep08": dict(src="ep08_gym_claude/out/ep08_20261211_105704_4K.mp4", band="ジムの定額契約",
                 head=("「いつでもやめられる」が", "一番高かった"), sub="同じジムに入った4人の、15か月後",
                 ch=[(0, "はじまり｜同じジム、同じ料金表"), (103.5, "ミホ｜割高な回数券"), (271.5, "タクヤ｜2か月分タダ"),
                     (423.7, "リョウ｜いつでもやめられる"), (650.4, "アキラ｜やめなかった男"), (843.2, "終盤｜同じ質問、もう一度")]),
}


def fit(path, t, size, maxw):
    while ImageFont.truetype(path, size).getlength(t) > maxw:
        size -= 1
    return ImageFont.truetype(path, size)


def art(ep, d):
    e = EPS[ep]; im = Image.new("RGB", (W, H)); g = ImageDraw.Draw(im)
    g.rectangle((60, 160, W - 60, 252), fill=WHITE)
    g.text((W / 2, 206), e["band"], font=fit(BLK, e["band"], 62, 900), fill=RED, anchor="mm")
    f = fit(BLK, max(e["head"], key=len), 92, 990)
    for i, t in enumerate(e["head"]):
        g.text((W / 2, 322 + i * 108), t, font=f, fill=WHITE, anchor="mm")
    g.text((W / 2, 534), e["sub"], font=fit(BOLD, e["sub"], 46, 960), fill=YEL, anchor="mm")
    g.line((0, VY - 2, W, VY - 2), fill=(150, 150, 150), width=2); g.line((0, VY + VH + 1, W, VY + VH + 1), fill=(150, 150, 150), width=2)
    g.text((60, 1366), "4つの席の思考ラボ", font=ImageFont.truetype(BOLD, 34), fill=(165, 165, 165), anchor="lm")
    im.save(f"{d}/bg.png")
    for i, (_, t) in enumerate(e["ch"]):
        s = Image.new("RGB", (870, 80)); q = ImageDraw.Draw(s)
        q.rectangle((0, 14, 9, 66), fill=YEL)
        q.text((30, 40), t, font=fit(BOLD, t, 48, 835), fill=WHITE, anchor="lm"); s.save(f"{d}/ch{i}.png")


def main(ep, still=None):
    e = EPS[ep]; d = os.path.join(HERE, "out", ep); os.makedirs(d, exist_ok=True); art(ep, d)
    n = len(e["ch"]); cmd = ["ffmpeg", "-v", "error", "-stats_period", "20", "-y"]
    if still is not None:
        cmd += ["-ss", str(still)]
    cmd += ["-i", os.path.join(R, e["src"]), "-i", f"{d}/bg.png"]
    for i in range(n):
        cmd += ["-i", f"{d}/ch{i}.png"]
    off = still or 0
    fc = f"[0:v]scale={W}:{VH}:flags=lanczos,format=yuv420p[v];[1:v]format=yuv420p[b];[v]pad={W}:{H}:0:{VY}[p];"
    fc += f"[b]split[b1][b2];[b1]crop={W}:{VY}:0:0[t];[b2]crop={W}:{H-VY-VH}:0:{VY+VH}[u];[p][t]overlay=0:0[x];[x][u]overlay=0:{VY+VH}[c0]"
    for i, (t0, _) in enumerate(e["ch"]):
        t1 = e["ch"][i + 1][0] if i + 1 < n else 1e6
        fc += f";[c{i}][{i+2}:v]overlay=60:1250:enable='gte(t,{t0-off})*lt(t,{t1-off})'[c{i+1}]"
    cmd += ["-filter_complex", fc, "-map", f"[c{n}]"]
    if still is not None:
        cmd += ["-frames:v", "1", f"{d}/still_{int(still)}.png"]
    else:
        cmd += ["-map", "0:a", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "copy", "-movflags", "+faststart", os.path.join(HERE, "out", f"tiktok_{ep}.mp4")]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else None)

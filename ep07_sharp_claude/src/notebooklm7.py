"""ep07 review pack for NotebookLM (it cannot watch MP4): a PDF of timestamped screenshots with the spoken lines of each scene,
a plain-text transcript, and an MP3 of the full soundtrack.  python3 notebooklm7.py VIDEO.mp4"""
import os, subprocess, sys
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from common import ROOT
from engine import Engine
from scenes7 import Part, CHAPTERS
from vis7 import VIS

VIDEO = sys.argv[1]
OUT = os.path.join(ROOT, "review_for_notebooklm"); FR = os.path.join(ROOT, "build", "nblm_frames")
os.makedirs(OUT, exist_ok=True); os.makedirs(FR, exist_ok=True)
pdfmetrics.registerFont(TTFont("G", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf")); F = "G"
PW, PH = landscape(A4)
NAME = {"narr": "ナレーション", "ao": "リョウ（青・進行）", "akadai": "アキラ（赤橙・懐疑）", "midori": "ミホ（緑・市場）", "ki": "タクヤ（黄・構造分析）"}
TITLE = "シャープ ─ 世界の亀山から鴻海買収まで"
OFF = {"pre": 0.0, "main": 1456 / 30 + 8.0}           # pre = 1456 frames, then OP 8.00 s
ED0, END = 1450.833, 1473.133


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def text(c):
    return "　".join("　".join(card) for card in c.c["cards"])


def frame(t, name):
    p = os.path.join(FR, name + ".jpg")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", VIDEO, "-frames:v", "1", "-vf", "scale=1600:-1", "-q:v", "3", p], check=True)
    return p


# ---------------------------------------------------------------- scenes
E = Engine(); scenes = []
for part in ("pre", "main"):
    P = Part(E, part); o = OFF[part]
    items = [(v.t0, v.t1, v.id, False) for v in P.vis] + [(a, b, vid, True) for a, b, vid in P.chap]
    for a, b, vid, chap in sorted(items):
        cues = [c for c in P.cues if (a <= c.t0 < b) and not chap]
        shot = a + 1.4 if chap else a + min(max(1.5, (b - a) * 0.7), b - a - 0.3)
        scenes.append(dict(vid=vid, t0=a + o, t1=b + o, shot=shot + o, chap=chap, cues=[(c.t0 + o, c) for c in cues],
                           kind="章タイトル" if chap else VIS[vid]["kind"]))

# ---------------------------------------------------------------- transcript (txt)
lines = [f"{TITLE}（4つの席の思考ラボ）", f"全長 {mmss(END)}（4K 3840x2160 / 30fps）", "",
         "構成: 0:00 冒頭フック / 0:48.5 OP（8秒） / 0:56.5 本編 / 24:10.8 ED（22.3秒）", ""]
for s in scenes:
    if s["chap"]:
        lines += ["", f"■ {mmss(s['t0'])}  {' '.join(CHAPTERS[s['vid']])}", ""]
        continue
    lines.append(f"[{mmss(s['t0'])}] 画面 {s['vid']}（{s['kind']}）")
    for t, c in s["cues"]:
        lines.append(f"  {mmss(t)}  {NAME[c.c['spk']]}：{text(c)}")
lines += ["", f"[{mmss(ED0)}] ED（エンディング）", ""]
open(os.path.join(OUT, "シャープ回_台本と時刻.txt"), "w").write("\n".join(lines) + "\n")

# ---------------------------------------------------------------- PDF
pdf = os.path.join(OUT, "シャープ回_画面と台詞.pdf")
cv = canvas.Canvas(pdf, pagesize=(PW, PH)); cv.setTitle(TITLE + " 画面と台詞")


def wrap(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)] or [""]


def cover():
    cv.setFont(F, 26); cv.drawString(40, PH - 70, TITLE)
    cv.setFont(F, 14)
    y = PH - 110
    for l in ["4つの席の思考ラボ（YouTube）の1本。動画（MP4）の代わりに、場面ごとの画面写真と、その場面で話される台詞を並べた資料です。",
              f"全長 {mmss(END)}。4K（3840×2160）・30fps。字幕はNoto Sans JP Bold、最大2行。",
              "構成：0:00 冒頭フック（株価 550円→181円→88円）／0:48.5 OP（8秒）／0:56.5 本編（4章＋終盤の回収＋3つの教訓）／24:10.8 ED（22.3秒）",
              "登場人物：ナレーション、リョウ（青・進行役）、アキラ（赤橙・懐疑役）、ミホ（緑・市場の目線）、タクヤ（黄・構造分析）。",
              "画面の作り：深夜の経済アーカイブ室に4人が座り、濃紺のパネルに図解を出す。ナレーションの間は図解が画面中央に大きく、",
              "会話の間は話している人にカメラが寄り、図解は右側に出る。字幕の左の色の点が話している人の色。",
              "各ページ：上に画面写真（その場面の途中の1コマ）、下にその場面の時刻と台詞。時刻は動画の先頭からの経過時間。",
              "注：このバージョンのEDは音声なし（EDの締めの声の原本が制作環境になかったため、後で差し替え予定）。"]:
        for w in wrap(l, 62):
            cv.drawString(40, y, w); y -= 24
    cv.showPage()


cover()
for s in scenes:
    img = frame(s["shot"], f"{s['shot']:07.2f}_{s['vid']}")
    iw = PW - 80; ih = iw * 9 / 16 * 0.62; iw2 = ih * 16 / 9
    cv.drawImage(ImageReader(img), (PW - iw2) / 2, PH - 30 - ih, iw2, ih)
    cv.setFont(F, 14)
    y = PH - 52 - ih
    head = f"{mmss(s['t0'])}〜{mmss(s['t1'])}　画面 {s['vid']}（{s['kind']}）　写真の時刻 {mmss(s['shot'])}"
    if s["chap"]:
        head += "　" + " ".join(CHAPTERS[s["vid"]])
    cv.drawString(40, y, head); y -= 22
    cv.setFont(F, 11)
    for t, c in s["cues"]:
        for j, w in enumerate(wrap(f"{mmss(t)}  {NAME[c.c['spk']]}：{text(c)}", 74)):
            if y < 20:
                break
            cv.drawString(40 + (14 if j else 0), y, w); y -= 16
    cv.showPage()
# OP / ED pages
for t, cap in ((48.6 + 1.0, "OP 冒頭（紺の背景に椅子が組み上がる）"), (48.6 + 5.0, "OP 後半（赤に切り替わり、椅子が「4」になる）"),
               (ED0 + 2.0, "ED 冒頭（赤い背景に椅子の「4」）"), (ED0 + 12.0, "ED 中盤（ドローンが手の形になり、登録ボタンを押す）")):
    img = frame(t, f"oped_{t:07.2f}")
    ih = PH - 110; iw = ih * 16 / 9
    cv.drawImage(ImageReader(img), (PW - iw) / 2, PH - 30 - ih, iw, ih)
    cv.setFont(F, 14); cv.drawString(40, 40, f"{mmss(t)}　{cap}")
    cv.showPage()
cv.save()

# ---------------------------------------------------------------- audio
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-vn", "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "64k",
                os.path.join(OUT, "シャープ回_音声.mp3")], check=True)
print(len(scenes), "scenes")

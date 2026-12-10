"""ep07 -> NotebookLM-friendly sources: storyboard PDF (frames + timed transcript), plain-text transcript, MP3 audio.
usage: python3 notebook7.py <final_mp4> <preview_mp4>"""
import html, json, os, re, subprocess, sys
from scenes7 import Engine, Part, PLAN
from common import ROOT

FIN, PRE = sys.argv[1], sys.argv[2]
OUTD = os.path.join(ROOT, "out", "notebooklm"); IMG = os.path.join(OUTD, "img")
os.makedirs(IMG, exist_ok=True)
S = json.load(open(os.path.join(ROOT, "script.json")))
LINES = {l["line_id"]: l for sec in S["sections"] for c in sec["cuts"] for l in c["lines"]}
CUTS = {c["cut_id"]: (sec, c) for sec in S["sections"] for c in sec["cuts"]}
for _s, _c in CUTS.values():
    _c["title"] = re.sub(r"[0-9:：]+〜[0-9:：]+秒\s*", "", _c["title"])
OFF = {"pre": 0.0, "main": PLAN["pre"]["dur"] + 8.0}
OP_T, ED_T = PLAN["pre"]["dur"], OFF["main"] + PLAN["main"]["dur"]
END = ED_T + 22.3


def ts(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def frame(t, name):
    p = os.path.join(IMG, name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", PRE, "-frames:v", "1", "-vf", "scale=960:-1",
                    "-q:v", "4", p], check=True)
    return "img/" + name


E = Engine()
rows = []           # (section, cut_id, t0, t1, frames, lines)
for part in ("pre", "main"):
    P = Part(E, part)
    for s in P.segs:
        a, b = s.t0 + OFF[part], s.t1 + OFF[part]
        fr = [(a + (b - a) * f, frame(a + (b - a) * f, f"{s.key}_{i}.jpg")) for i, f in enumerate((0.2, 0.55, 0.92))]
        ls = [l for l in PLAN[part]["lines"] if l["cut"] == s.key]
        rows.append((CUTS[s.key][0], s.key, a, b, fr, [(l["t0"] + OFF[part], l) for l in ls]))
frame(OP_T + 4.0, "op.jpg"); frame(ED_T + 8.0, "ed.jpg")


def spoken(l):
    src = LINES.get(l["line_id"])
    txt = src["display_text"] if src else l.get("text", "")
    return l["speaker"], txt


# ---- plain text transcript
T = [f"{S['title']}（4つの席の思考ラボ）", f"総尺 {ts(END)}　構成：導入 0:00 → OP {ts(OP_T)}（8秒）→ 本編 {ts(OFF['main'])} → ED {ts(ED_T)}（22.3秒）",
     f"テーマ：{S['theme']}", f"この回の主張：{S['stance']}", f"最後の問い：{S['final_question']}", ""]
cur = None
for sec, cid, a, b, fr, ls in rows:
    if sec["section_id"] != cur:
        cur = sec["section_id"]; T += ["", f"■ {sec['title']}"]
        if cur == "s1":
            T += [f"[{ts(OP_T)}] （オープニング映像 8秒）"]
    T.append(f"\n--- {ts(a)}〜{ts(b)}　{CUTS[cid][1]['title']}")
    for t, l in ls:
        sp, tx = spoken(l)
        T.append(f"[{ts(t)}] {sp}：{tx}")
T += ["", f"[{ts(ED_T)}] （エンディング映像 22.3秒）", "", "■ 参考文献"] + [f"・{x}" for x in S["sources"]]
open(os.path.join(OUTD, "ep07_文字起こし.txt"), "w").write("\n".join(T) + "\n")

# ---- storyboard HTML -> PDF
font = "file://" + os.path.join(ROOT, "assets", "fonts", "NotoSansJP_700Bold.ttf")
fontm = "file://" + os.path.join(ROOT, "assets", "fonts", "NotoSansJP_500Medium.ttf")
h = [f"""<!doctype html><html lang="ja"><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url('{fontm}');font-weight:400}}@font-face{{font-family:J;src:url('{font}');font-weight:700}}
@page{{size:A4;margin:14mm}} body{{font-family:J;font-size:10.5pt;color:#1b2638;line-height:1.55}}
h1{{font-size:18pt;margin:0 0 4mm}} h2{{font-size:14pt;background:#1b2638;color:#fff;padding:2mm 3mm;margin:6mm 0 3mm;break-after:avoid}}
.cut{{break-inside:avoid;border-top:1px solid #c9cfda;padding-top:3mm;margin-top:3mm}}
.ct{{font-weight:700;font-size:11pt}} .tm{{color:#b8860b;font-weight:700}}
.fr{{display:flex;gap:2mm;margin:2mm 0}} .fr figure{{margin:0;flex:1}} .fr img{{width:100%;border-radius:2px}}
.fr figcaption{{font-size:8pt;color:#666;text-align:center}} .ln{{margin:0.6mm 0}} .sp{{font-weight:700}}
.meta td{{padding:1mm 3mm;vertical-align:top}} .meta td:first-child{{font-weight:700;white-space:nowrap}}
</style><body>
<h1>{html.escape(S['title'])}<br><span style="font-size:11pt">4つの席の思考ラボ／映像の絵コンテ＋文字起こし</span></h1>
<p>この資料は、MP4動画を見られない人向けに、動画の中身を「場面ごとの静止画3枚」と「時刻つきのセリフ」で書き起こしたものです。
静止画の下の時刻は、動画内のその瞬間の位置です。</p>
<table class="meta">
<tr><td>総尺</td><td>{ts(END)}</td></tr>
<tr><td>構成</td><td>導入 0:00 → オープニング {ts(OP_T)}（8秒）→ 本編 {ts(OFF['main'])} → エンディング {ts(ED_T)}（22.3秒）</td></tr>
<tr><td>テーマ</td><td>{html.escape(S['theme'])}</td></tr>
<tr><td>この回の主張</td><td>{html.escape(S['stance'])}</td></tr>
<tr><td>最後の問い</td><td>{html.escape(S['final_question'])}</td></tr>
<tr><td>見た目</td><td>濃紺の教室を舞台にした2Dアニメ。4人（リョウ・アキラ・ミホ・タクヤ）と先輩が登場。研究の説明は濃紺パネルの図解で、出典はパネル下部に表示。</td></tr>
</table>"""]
cur = None
for sec, cid, a, b, fr, ls in rows:
    if sec["section_id"] != cur:
        cur = sec["section_id"]; h.append(f"<h2>{html.escape(sec['title'])}</h2>")
        if cur == "s1":
            h.append(f'<div class="cut"><div class="ct"><span class="tm">{ts(OP_T)}〜{ts(OFF["main"])}</span>　オープニング映像（8秒）</div>'
                     f'<div class="fr"><figure><img src="img/op.jpg"></figure><figure></figure><figure></figure></div></div>')
    h.append(f'<div class="cut"><div class="ct"><span class="tm">{ts(a)}〜{ts(b)}</span>　{html.escape(CUTS[cid][1]["title"])}</div><div class="fr">')
    for t, src in fr:
        h.append(f'<figure><img src="{src}"><figcaption>{ts(t)}</figcaption></figure>')
    h.append("</div>")
    for t, l in ls:
        sp, tx = spoken(l)
        h.append(f'<div class="ln"><span class="tm">[{ts(t)}]</span> <span class="sp">{html.escape(sp)}</span>：{html.escape(tx)}</div>')
    h.append("</div>")
h.append(f'<h2>エンディング</h2><div class="cut"><div class="ct"><span class="tm">{ts(ED_T)}〜{ts(END)}</span>　エンディング映像（22.3秒）</div>'
         f'<div class="fr"><figure><img src="img/ed.jpg"></figure><figure></figure><figure></figure></div></div>')
h.append("<h2>参考文献</h2><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in S["sources"]) + "</ul></body></html>")
hp = os.path.join(OUTD, "storyboard.html"); open(hp, "w").write("\n".join(h))
subprocess.run(["node", "-e", f"""
const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{hp}',{{waitUntil:'networkidle'}});await p.pdf({{path:'{os.path.join(OUTD, "ep07_絵コンテと文字起こし.pdf")}',format:'A4',printBackground:true}});await b.close();}})();
"""], check=True)

# ---- audio
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FIN, "-vn", "-ac", "2", "-b:a", "128k", os.path.join(OUTD, "ep07_音声.mp3")], check=True)
print("done", OUTD)

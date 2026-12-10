"""Builds OP_ED調査資料.pdf for NotebookLM (which cannot watch MP4): screenshots with timestamps + text notes."""
import glob
import os

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "frames")
pdfmetrics.registerFont(TTFont("IPAGothic", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"))
F = "IPAGothic"
PW, PH = landscape(A4)

ED_NOTES = {
    "00.30": "黒からフェードイン中。赤い紙の背景と椅子ロゴ",
    "11.27": "押す1コマ前（ボタンはまだ枠線だけ）",
    "11.30": "押した瞬間：ボタンが「登録済み」に変わり、光と最初の水紋が出る。クリック音もこのコマ",
    "11.50": "水紋が3重に広がる",
}
BODY_NOTES = {
    "body_ep02_0020": "第2話 本編（冒頭）",
    "body_ep02_0105": "第2話 OP直前の本編",
    "body_ep02_0108": "第2話 OP直前の本編（つなぎ目の直前）",
    "body_ep02_0112": "第2話 OP中（本編→OPの切り替わり後）",
    "body_ep02_0119": "第2話 OP明けの章タイトル",
    "body_ep02_0300": "第2話 本編",
    "body_ep02_0600": "第2話 本編（研究の図解）",
    "body_ep02_1000": "第2話 本編（図解）",
    "body_ep02_1280": "第2話 ED直前の本編（最後の問い）",
    "body_ep02_1290": "第2話 ED直前の本編",
    "body_ep02_1294": "第2話 ED開始直後（本編→EDの切り替わり後）",
    "body_ep03_0040": "第3話 本編（冒頭）",
    "body_ep03_0400": "第3話 本編",
    "body_ep03_1000": "第3話 本編（図解）",
    "body_ep04_0040": "第4話 本編（冒頭）",
    "body_ep04_0500": "第4話 本編（図解）",
    "body_ep04_1050": "第4話 本編",
}


def text_page(c, title, lines, size=10.5):
    c.setFont(F, 18); c.drawString(15 * mm, PH - 18 * mm, title)
    c.setFont(F, size)
    y = PH - 30 * mm
    for ln in lines:
        if y < 12 * mm:
            c.showPage(); c.setFont(F, size); y = PH - 15 * mm
        c.drawString(15 * mm, y, ln); y -= size * 1.55
    c.showPage()


def grid(c, title, files, caption, cols=3):
    w = (PW - 20 * mm - (cols - 1) * 5 * mm) / cols
    h = w * 9 / 16
    per = cols * 3
    for p in range(0, len(files), per):
        c.setFont(F, 15); c.drawString(10 * mm, PH - 13 * mm, title + ("" if p == 0 else "（続き）"))
        for i, f in enumerate(files[p:p + per]):
            x = 10 * mm + (i % cols) * (w + 5 * mm)
            y = PH - 22 * mm - (i // cols + 1) * (h + 11 * mm) + 8 * mm
            c.drawImage(f, x, y, w, h)
            c.setFont(F, 8.5)
            c.drawString(x, y - 4.2 * mm, caption(os.path.basename(f)[:-4])[:62])
        c.showPage()


def main():
    c = canvas.Canvas(os.path.join(HERE, "OP_ED調査資料.pdf"), pagesize=landscape(A4))
    c.setTitle("4つの席の思考ラボ OP/ED 調査資料")
    text_page(c, "4つの席の思考ラボ：オープニング／エンディング調査資料", [
        "目的：OP・EDが「プロっぽくない」「本編の画風・内容と合っていない」と感じる理由を調べ、改善案を出してほしい。",
        "この資料は動画を見られない方のために、動画の中身をスクリーンショット（時刻つき）と文章で書き起こしたものです。",
        "",
        "■ 番組の概要",
        "・YouTubeの解説アニメ（1話 約20〜22分）。毎回テーマ（睡眠と記憶／対話と傾聴／情報リテラシー など）を研究データで解説。",
        "・同じ条件で始めた4人（リョウ・アキラ・ミホ・タクヤ）が、小さな選択の違いで別の結果にたどり着く構成。",
        "・本編の画風：濃紺の教室（本棚・壁時計・長机・卓上ランプ）。太い黒の輪郭線のフラットなベクターアニメ。",
        "  背景色 #1b2638 / 壁 #22314a〜#2c3d5a。人物の色：リョウ青 #3f7fc4、アキラ赤橙 #d9603b、ミホ緑 #4fa37a、タクヤ黄 #e0b13e。",
        "  字幕は Noto Sans JP Bold・白文字・半透明の黒い帯。図解は濃紺のパネルに白文字と黄色のアクセント。",
        "・ナレーション：落ち着いた低めの男性声（Gemini TTS / Puck）。BGMは控えめな環境パッド。",
        "",
        "■ 現在のOP（約8秒）",
        "・ユーザーが別の動画生成AIで作った素材（910×512・30fps）。コードはありません。本編では4Kに拡大して使用。",
        "・内容：黒 → 赤い和紙の背景に、クリーム色の紙を切り抜いたような椅子が浮かぶ → 椅子の脚が動いて数字の「4」の形になる",
        "  → 下に「4つの席の思考ラボ」（明朝体）が出る → 背景が少し明るいオレンジ赤に変化。",
        "・音：8秒の短い効果音・音楽。音量は約 -28 LUFS で、本編（約 -17.5 LUFS）よりかなり小さい。",
        "",
        "■ 現在のED（22.3秒）",
        "・元はユーザー提供のAI生成動画（同じ赤い紙と椅子のロゴ）。ボタン・水紋・クリック音のタイミングがずれて見えたため、",
        "  Claude Code が同じデザイン要素（赤い紙・椅子ロゴのトレース・文字）を使ってプログラムで描き直した（ed_v2.py、4K）。",
        "・流れ：0〜0.6秒フェードイン → 椅子ロゴ → 3.25〜4.05秒「ご視聴ありがとうございました」（明朝）と「4つの席の思考ラボ」",
        "  → 6.6〜7.5秒「チャンネル登録」ボタン（枠線）→ 11.30秒 ボタンが押され「登録済み」に変わり、同じコマで水紋3重とクリック音",
        "  → 18.3〜20.8秒 黒へフェードアウト。",
        "・EDの声（ナレーション）と字幕：",
        "  0.40〜3.00秒「今回の思考は、ここまでです。」",
        "  3.60〜11.10秒「これからも、当たり前だと思っていた毎日の疑問を、データと研究をもとに、ひとつずつ紐解いていきます。」",
        "  12.00〜16.80秒「よろしければ、高評価とチャンネル登録で応援していただけると嬉しいです。」",
        "  17.60〜20.20秒「それでは、また次の動画でお会いしましょう。」",
        "",
        "■ 制作者（ユーザー）の感想",
        "・OP・EDともに「プロっぽさに欠ける」。本編の画風・内容と整合性がなさすぎるのではないか。",
        "  （本編は濃紺・太線のフラットアニメ、OP/EDは赤い和紙・切り絵風で、色も質感も文字のフォントも別物になっている）",
        "",
        "■ 調べてほしいこと（例）",
        "1. 本編とOP/EDのデザインのずれ（色・質感・線・フォント・動き・音量）を具体的に指摘してほしい。",
        "2. 教育系・解説系YouTubeでプロっぽいOP/EDの条件（長さ・構成・音・ブランド要素の使い方）。",
        "3. この番組に合うOP/EDの具体案（絵コンテレベル）。本編の4人・机・道具を使う案と、ロゴ中心の案の比較。",
        "4. 椅子が「4」になるロゴを残すべきか、本編の画風に合わせて描き直すべきか。",
        "",
        "次のページから：OPのスクリーンショット（0.5秒ごと）→ EDのスクリーンショット → 本編の画風サンプル → つなぎ目。",
        "EDを描いているプログラムは同梱の「OP_ED_コードと構成.md」に全文があります。",
    ])
    grid(c, "OP（8.0秒）0.5秒ごとのスクリーンショット", sorted(glob.glob(os.path.join(FR, "op_*.png"))),
         lambda n: f"OP {n[3:]}秒", cols=4)
    grid(c, "ED（22.3秒）スクリーンショット", sorted(glob.glob(os.path.join(FR, "ed_*.png"))),
         lambda n: f"ED {n[3:]}秒  " + ED_NOTES.get(n[3:], ""), cols=4)
    grid(c, "本編の画風サンプル（第2〜4話）とOP/EDとのつなぎ目", sorted(glob.glob(os.path.join(FR, "body_*.png"))),
         lambda n: f"{BODY_NOTES.get(n, n)}（{int(n[-4:]) // 60}:{int(n[-4:]) % 60:02d}）", cols=3)
    c.save()


if __name__ == "__main__":
    main()

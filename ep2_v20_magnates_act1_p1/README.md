# 第2話「おやさとやかた」Act 1 Part 1（v2.0）

約97秒の1080p/30fpsパイロット。時刻・カット・字幕は `timeline.js` だけで管理します。

## 作り方
1. `npm install` と `pip install pymupdf onnxruntime opencv-python-headless scipy soundfile sherpa-onnx pillow numpy`
2. `assets/narration`、`assets/bgm`、`assets/fonts`（Noto Sans JP / Noto Serif JP）を置く
3. `python 01_prep_assets.py` … 写真・動画・PDF取得、ライセンス照合、深度マップ、`credits.json`
   - Wikimediaの画像サーバーは連絡先のない自動取得を断ることがあります。その場合は、自分の連絡先を環境変数 `KOZO_UA_CONTACT` に設定して実行します（値はどこにも保存されません）
   - 手作業で取得した画像は `assets/photos/<id>.jpg` に置けば取得を省略します（idは `assets_manifest.json`）
4. `python 02_align.py --model <SenseVoiceのフォルダ>` … 語単位の時刻合わせ
5. `node render.mjs prep` → `node render.mjs sheet`（2秒刻みの検品用一覧）
6. `python 03_mix.py` → `node render.mjs full` → `python 04_export.py`（1080p / 720p、`report.json`）

## 画面の構成（4層）
- 背景=ぼかした暗い実写+ボケ粒子 / 主役=影付きの傾いた写真カード(`cards`) / 強調=数字・黒帯・証拠ボード(`BOARD`) / 仕上げ=スポットライト・粒子感・ビネット
- 写真は1素材1場面。空中写真は `square` と `final` の2回だけ
- `node render.mjs tops` で実地図の静止画(`work/map/top.jpg` `school.jpg`)だけを作り直せます

## 注意
- `geo.js` の `GEO` は、国土地理院の写真(幅6881px / 4096px版)に合わせて校正済みです。`ROOFS` は写真で見える屋根の位置です。
- 26棟のうち東2・東3・西4・南1の4棟は、棟名を資料で確認できず、並びから推定した位置です。
- CC BY-SAの素材は使いません。素材ファイルはリポジトリに含めていません。

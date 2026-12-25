# 第2話「おやさとやかた」Act 1 Part 1（v2.1 / 憲法v4.1 部品12種）

約98.5秒のパイロット。時刻・カット・字幕・効果音・BGMの抜きは `timeline.js` だけで管理します。
素材は日本国内の実写写真・天理市の公式PDF・地図・図解のみ。生成AIの絵、海外の汎用ストックは使いません。

## 作り方
1. `npm install` と `pip install pymupdf onnxruntime opencv-python-headless scipy soundfile sherpa-onnx pillow numpy`
2. `assets/narration`、`assets/bgm`、`assets/fonts`（Noto Sans JP / Noto Serif JP）を置く
3. `python 01_prep_assets.py` … 写真・PDF取得、ライセンス照合、深度マップ、`credits.json`
   - Wikimediaの画像サーバーは連絡先のない自動取得を断ることがあります。その場合は、自分の連絡先を環境変数 `KOZO_UA_CONTACT` に設定して実行します（値はどこにも保存されません）
   - 手作業で取得した画像は `assets/photos/<id>.jpg` に置けば取得を省略します（idは `assets_manifest.json`）
4. `python 02_align.py --model <SenseVoiceのフォルダ>` … 語単位の時刻合わせ
5. `python 05_cutout.py` … 空と建物の切り分け（C04用）
6. `node render.mjs prep` → `node render.mjs sheet`（2秒刻みの検品用一覧）
7. 480p検品: `node render.mjs full --480` → `python 03_mix.py --p480` → `python 04_export.py p480 --ram <MB>`
8. 1080p本番（検品合格後）: `node render.mjs full` → `python 03_mix.py` → `python 04_export.py 1080p`

`04_export.py` は動画・コンタクトシート・`QA_REPORT.md`・`report.json` を出力します。

## 共通モーション部品
- 描画 C01〜C10: `components.js`。時刻だけで絵が決まる関数なので、次のパートでもそのまま使えます
- 音 C11（BGMの抜き・ディップ）/ C12（±30ms同期・声の間）: `03_mix.py`。指定は `timeline.js` の `DIPS` `CUES` `PAUSES`
- 監査ゲート: `audit.mjs`。写真ズーム比率・連続ズーム・写真の使い回し・部品の未使用や間隔・汎用ストックを調べ、違反があると描画前に停止します

## 注意
- `geo.js` の `GEO` は、国土地理院の写真(幅6881px / 4096px版)に合わせて校正済みです。`ROOFS` は写真で見える屋根の位置です。
- 26棟のうち東2・東3・西4・南1の4棟は、棟名を資料で確認できず、並びから推定した位置です。
- CC BY-SAの素材は使いません。素材ファイルはリポジトリに含めていません。

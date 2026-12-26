# 逆転劇チャンネル 第1話 ヤマハ

絵はすべてコードで描画（切り絵調、1920x1080 / 30fps）。生成AIの動画は使っていない。

## 作り直す手順
1. `assets/` にフォントを置く（google/fonts の OFL フォント。リポジトリには含めない）
   - `ZenB.ttf` = ofl/zenkakugothicnew/ZenKakuGothicNew-Black.ttf / `ZenM.ttf` = 同 Bold.ttf / `ShipE.ttf` = ofl/shipporiminchob1/ShipporiMinchoB1-ExtraBold.ttf
2. `work/nar/` にナレーション `B1.wav` … `B8.wav`（B6 は `B6_1` `B6_2`）を置く（Drive「01_ヤマハ」）
3. `npm i` → `node src/cues.mjs` → `python3 audio.py` → `node src/render.mjs 1080 4`（確認用は 480）
4. `ffmpeg -i work/v_1080.mp4 -i work/mix.wav -c:v copy -c:a aac -b:a 256k 出力.mp4`

## ファイル
- `align.py` 文字起こし `work/nar/asr.json` と台本を照合し、各文の時刻 `work/timeline.json` を作る
- `src/lib.mjs` 文字・地図など共通部品 / `src/art.mjs` 絵の部品 / `src/engine.mjs` 場面切替・字幕・章カード
- `src/scenes1.mjs` B1〜B4 / `src/scenes2.mjs` B5〜B8（台本の行番号 `B3.12` などで時刻を指定）
- `src/sheet.mjs` 確認用の一覧画像 / `audio.py` BGM・効果音の合成とミックス（-14 LUFS）

## 写真（どちらもパブリックドメイン、Wikimedia Commons）
- `assets/tora.jpg` File:Torakusu-yamaha.jpg / `assets/art.jpg` File:Art Shokai Hamamatsu 1935.jpg
- 地図は Natural Earth（world-atlas）

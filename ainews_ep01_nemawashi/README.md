# AIニュース枠 第1話「AIの根回し」

- `台本.md` 台本・タイトル案・事実の出どころ ／ `ナレーション_音声用.txt` Geminiに渡す文
- `src/kit.js` 3Dの部品（AI＝球、人間＝矢印、書類、札、吹き出し）と画面合成 ／ `src/sample.js` B1の見本（約43秒、案内役ギュラリンつき）
- `src/render.mjs` 書き出し。確認: `node src/render.mjs still work/c.png 540 1 5 10`、動画: `node src/render.mjs video 1080 4`（33秒ぶんで約135秒）
- `audio_sample.py` 見本用のBGM・効果音・ミックス
- `assets/` に ZenB.ttf / ZenM.ttf / ShipE.ttf が必要（../gyakuten_ep01_yamaha/README.md 参照）
- `work/p117-117.png` は公式報告書PDFの117ページを `pdftoppm -r 170` で画像にしたもの
- 見本の声は確認用の仮音声（VOICEVOX:白上虎太郎）。本番はGeminiの音声に差し替える

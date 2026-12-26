# 謎を解いた人の実話 第1話「線文字B」（制作中）

`assets/` の書体はリポジトリに含めない（いずれも OFL、raw.githubusercontent.com から取得）。
- google/fonts: `ZenB.ttf` = ofl/zenkakugothicnew/ZenKakuGothicNew-Black.ttf、`ZenM.ttf` = 同 Medium.ttf、`ShipE.ttf` = ofl/shipporiminchob1/ShipporiMinchoB1-ExtraBold.ttf
- notofonts/notofonts.github.io: `LinB.ttf` = fonts/NotoSansLinearB/hinted/ttf/NotoSansLinearB-Regular.ttf（線文字B）

準備: `npm i`

- `台本.md` 台本・タイトル案・出どころ ／ `ナレーション_音声用.txt` Geminiに渡す文
- 見本（約36秒、B1）: `voice_tmp.py`（仮音声 VOICEVOX:玄野武宏。voicevoxの置き場をcwdに）→ `python3 audio_sample.py` → `node src/render.mjs video 1080`
- 確認用の静止画: `node src/render.mjs still work/c.jpg 540 1.8 5.4 …` ／ `src/kit.js` 粘土板・壺・人影などの部品

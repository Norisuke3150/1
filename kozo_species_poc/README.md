# 構造PRESS 冒頭45秒プロトタイプ (Species風文法)

## Windowsで再生成する
必要なもの: Node.js 18以上 / Google Chrome / ffmpeg (PATHに通す)

1. このフォルダを `C:\Users\user\kozo_species_poc` に置く
2. そのフォルダで `npm install` → `node build.mjs`

Chrome 1・ffmpeg 1 の逐次処理です。`species_poc_45s.mp4` と `species_poc_45s_720p.mp4` ができます。
`node build.mjs --stills 9,14.5,28` で指定秒の静止画だけを `work/` に出せます。

## 直す場所
- `timeline.js` 文言・秒数 (映像と音が同時に追従)。新しい漢字を足すと同梱フォントに無い場合があり、`fonts.js` の作り直しが必要
- `scene.js` 絵作り / `audio.mjs` 効果音 / `build.mjs` 描画・音声合成・書き出し

`fonts.js` は M PLUS 1 Code と Noto Serif JP (いずれも SIL OFL 1.1) の使用文字だけを抜き出したものです。

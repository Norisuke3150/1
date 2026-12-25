# 構造PRESS 第2話 Act 1 Part 1（声あり・約95秒）

## Windowsで再生成する
必要なもの: Node.js 18以上 / Google Chrome / ffmpeg (PATHに通す)

1. このフォルダにナレーション `ep2_species_act1_p1.wav` を置く (リポジトリには含めていない)
2. `npm install` → `node build.mjs`

既定は Chrome 1・ffmpeg 1 の逐次処理。RAMに余裕があれば `--jobs 3` で描画を並列化できる (結果は同じ)。
`--post` は音声と書き出しだけのやり直し、`--stills 13,45` は指定秒の静止画だけを `work/` に出力。

## 棟の配置 (timeline.js の SITES)
一辺17棟 (中央棟＋左右に第1〜8棟)。「左右」は中心から外を向いた向きと解釈した。
棟名を資料で確認できた22棟と、並びからの推定4棟 (`est`: 東右第2・第3、西右第4、南右第1) の計26棟。
正しい一覧が分かれば SITES を直すだけで映像全体に反映される。

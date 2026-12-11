# motion_kit — チャンネル共通アニメーション基盤（4つの席の思考ラボ）

紙芝居（スライドショー）感をなくすための、エピソード共通の「型」です。
台本 JSON と音声 WAV はそのまま使い、エピソードごとに **シーン台本（JS 1ファイル）** と **設定（JSON 1ファイル）** を書くだけで書き出せます。

## 技術構成（なぜこの形か）

| 層 | 技術 | 役割 |
|---|---|---|
| 描画 | HTML/CSS + GSAP（`runtime/`） | 3D カメラ（CSS 3D）、イージング、SVG 描画、地図（d3-geo + jpn-atlas / world-atlas） |
| キャプチャ | Playwright（インストール済み Chromium）`render/capture.mjs` | `K.seek(t)` でフレームごとに時間を指定して撮影（壁時計に依存しない＝決定的） |
| モーションブラー | `render/encode.py` | 転換区間だけ 1 フレームを 12 枚のサブフレームで撮り、リニア光で平均（シャッター 180°） |
| 音声 | Python（`tools/audio_mix.py`, `tools/sfx.py`） | 3 トラック（ナレーション / SFX / BGM）、ダッキング、TP リミッタ |
| 品質ゲート | `tools/qa_pre.py`, `tools/qa_post.py` | 書き出し前・後の自動チェック |

Remotion も候補でしたが、React 化・ライセンス条件・ブラウザ追加ダウンロードが要るため、同じ「ブラウザで描いて 1 フレームずつ撮る」方式を素の HTML/GSAP で組みました（依存は npm の gsap / d3 / topojson / 地図データだけ）。

タイムラインは **24fps**。「12fps スタッター」は 2 本目の GSAP タイムライン（`K.st`）を 1/12 秒刻みで seek することで実現しています。部品に `stutter: true` を付けるだけで切り替わります。

## モーション原則（コードで担保しているもの）

- **リニア禁止**：既定イージングは `power2.inOut`。`ease: "none"` などのリニアがあると pre-QA が警告します。
- **1 フレーム目から動く**：各ショットは常にカメラのドリフト（ゆっくりした寄り＋左右の揺れ）を持ち、背景の光も procedural に動きます。
- **3〜5 秒ごとの変化**：部品が出す視覚イベントを記録し、5 秒以上イベントがない区間は pre-QA が警告します（ドリフトはカウントしません）。
- **3D 転換＋モーションブラー**：`K.shot({trans:{type}})` の `fly` / `flyL` / `dive` / `rise` はカメラが 3D の弧を描いて次のショットへ移ります。転換区間にはブラーが自動で入ります。`cut` も使えます。
- **J カット / L カット**：`K.cutT(cueId)` は音声開始から +0.2 秒で絵が変わります（J カット）。`K.cutT(cueId, "end")` は前の台詞が終わる 0.35 秒前に絵が変わります（L カット）。

## 5 つの部品（`runtime/comp_*.js`）

1. **キネティック・タイポグラフィ** `K.kinetic(shot, {cue, lines:[[{t, w:500|700|900, c, size, hl}]]})`
   - フォントは 1 ファミリーで、太さは 500/700/900 のみです。
   - フレーズ単位で、そのフレーズが読まれるタイミング（文字位置から推定）に出ます。
   - 台詞が終わってから 0.5 秒ホールドして退場します。8 フレーズ以上は警告します。
2. **ハイライター** `K.highlight(markerEl, t)` / `K.markWord(el, "語", color)`：文字の背後にマーカーを左から右へ引きます。
3. **データ可視化**
   - `K.count`（カウントアップ）、`K.bars`（伸長＋数値カウント）、`K.lineChart`（線の描画）
   - `K.flipCard`（2 枚カードの反転）、`K.ring`（リングゲージ）、`K.stamp`（≠ などのスタンプ＋カメラシェイク）、`K.docCard`、`K.valueCard`
4. **アニメーテッド・マップ** `K.map(shot, {source:"jpn"|"world", views, regions, pins, routes})`：地図内ズーム、都道府県・市区町村の境界描画、ピン＋呼び出し線、ルート描画。都道府県・市区町村はコード（例：`"27"`、`"27140"` 堺市）で指定できます。
5. **話者バッジ＋2 行字幕＋注記分離** `K.subtitles()`：タイムラインから自動で作ります。注記（`visuals[].annotation`）は字幕とは別に右下に出ます。2 行超・1 行 18 字超は警告します。

## 3 層オーディオ

| トラック | 内容 |
|---|---|
| T1 ナレーション | -14 LUFS 基準。キュー間の音量差は中央値に向けて ±3 dB まで寄せます。 |
| T2 SFX | 部品が出すイベント（`sfx` 名）から自動で配置します。type_click / marker / count / card / pop / rise / draw / zoom / whoosh / whoosh_deep / stamp / subbass / riser / sting。すべて合成音で、外部素材は使いません。 |
| T3 BGM | 章（section）→ムード（tension / neutral / drive / reflect）。章の境目は 2.5 秒の等パワーで重ねます（L カットの余韻）。ナレーションに対し、間では -18 dB、発話中は -22 dB に自動ダッキングします（アタック 120 ms / リリース 500 ms）。 |
| ミックス | 3 トラック合算 → トゥルーピーク・リミッタ（-1.0 dBTP）。stem も `build/.../audio/` に書き出します。 |

## 品質ゲート

- **書き出し前**（`qa_pre.py`）
  - 5 秒以上の視覚変化なし
  - 画面の文字量：地の文が 24 字超、数字込みの合計が 40 字超、またはフレーズが 8 個以上
  - リニアイージング
  - 字幕のルール違反
- **書き出し後**（`qa_post.py`）
  - 2 秒ごとのコンタクトシート
  - 5 秒以上の静止画
  - 音割れ（サンプルピーク）
  - トゥルーピーク -1.0 dBTP 超え
  - 1.5 秒以上の無音（-50 dB）

## 使い方

```bash
cd motion_kit && npm install          # gsap, d3-geo, d3-array, topojson-client, world-atlas, jpn-atlas
python3 tools/build.py ../ep07_sharp_v2/motion/config_b1.json --jobs 4
# 静止画チェックだけ:
node render/capture.mjs --tl build/timeline.json --scene scenes.js --cfg runtime_cfg.json --stills 1,5,9 --outdir stills
```

エピソード側に置くもの：
- `config_*.json`：name, root, scene, build_dir, out_dir, from/to, moods, data
- `scenes_*.js`：`window.buildScenes = (K) => {...}`

例は `ep07_sharp_v2/motion/` を参照してください。

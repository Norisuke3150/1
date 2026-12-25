# QA自動検証レポート 第2話 Act 1 Part 1（480pプレビュー）

`ep2_v20_magnates_act1_p1_480p_preview.mp4` 854×480 / 30fps / 98.50秒 / 11.5MB / 音声 48000Hz

| 項目 | 判定 | 実測 |
|---|---|---|
| 監査ゲート(部品・間隔・使い回し) | 合格 | 違反 0件 |
| 単純な写真ズーム 25%以下 | 合格 | 2/23カット = 8.7%（時間では 5.6%） |
| 連続ズーム 0 | 合格 | 0回 |
| 写真の使い回し 0 | 合格 | 18枚をそれぞれ1場面だけで使用 |
| 音量 -14.0±0.5 LUFS | 合格 | -14.1 LUFS |
| トゥルーピーク -1.5 dBTP以下 | 合格 | -2.2 dBTP |
| ピークRAM 3GB未満 | 合格 | 2069 MB（描画中のChrome+ffmpeg+node合計。1タブ・ffmpeg 1本） |
| 効果音の同期 ±30ms | 合格 | 配置誤差 0.0ms・書き出し後の音ずれ 0.0ms・画の切替との差 最大27ms（5か所を画像解析） |
| 完全静止 0秒 | 合格 | 最も動きの少ない0.5秒でも変化量 0.26（85.8秒付近） |
| 海外・汎用ストック 0 | 合格 | 使用写真 18枚はすべて日本国内を写した実写 |
| 黒カード | 合格 | 暗転 91.9〜92.3秒 → 黒 2.8秒・BGMなし（末尾の残響 -180.0 dBFS） |
| 輝度中央値（本編） | 参考 | 91 / 255 |
| 空間つなぎの最大間隔 | 参考 | 26.8秒（基準45秒） |
| モーション図解の最大間隔 | 参考 | 17.1秒（基準30秒） |
| 声の間 | 参考 | 「1棟も建っていない」の後 1.64秒 / 「ゼロ回だ」の直前 0.6秒 / 「ゼロ回だ」の後 1.5秒 |

## C01〜C12 使用回数と適用時刻

| 部品 | 名前 | 回数 | 時刻（秒） |
|---|---|---|---|
| C01 | SpatialFrameWarp | 2 | 2.9, 65.7 |
| C02 | ForegroundOccluderWipe | 4 | 11.6, 20.9, 56.3, 82.9 |
| C03 | SingleCanvasCamera | 3 | 11.9, 29.5, 72.2 |
| C04 | ParallaxCutoutStage | 2 | 21.2, 26.4 |
| C05 | TimelineCounterPan | 1 | 37.9 |
| C06 | TypewriterDocumentUI | 2 | 33.7, 56.5 |
| C07 | PrimaryDocHighlight | 1 | 56.5 |
| C08 | IconGridMultiplier | 2 | 11.9, 66.1 |
| C09 | CenterLockMontage | 1 | 0.0 |
| C10 | ContrastSplitStack | 3 | 23.4, 50.4, 83.2 |
| C11 | BgmDropReveal | 3 | 44.4, 63.1, 92.3 |
| C12 | CutOnSfxOrSilent | 4 | 0.0, 6.7, 27.9, 64.3 |

## 場面一覧

| 開始 | 秒数 | 場面 | 部品 | 素材 | 写真ズームのみ |
|---|---|---|---|---|---|
| 0.00 | 3.30 | 冒頭・題名固定 | C09 | hospital2 p073 street1 jrtenri ryuo |  |
| 3.30 | 2.00 | 地図 | — | map |  |
| 5.30 | 6.60 | 空中写真と872m | — | gsi gsi2008 map |  |
| 11.90 | 9.30 | 1954年→68棟 | C03 C08 | air1954 stone |  |
| 21.20 | 2.16 | 天理教 | C04 | street2 |  |
| 23.36 | 3.09 | 小学校・大学・博物館 | C10 | map univ museum |  |
| 26.45 | 3.05 | 1,000床超 | C04 | hospital |  |
| 29.50 | 4.20 | 同じ規格でつなぐ | C03 | 図解のみ |  |
| 33.70 | 4.20 | 期限の定めなし | C06 | 図解のみ |  |
| 37.90 | 12.45 | 年表 1954→2026 | C05 | hondori56 |  |
| 50.35 | 3.30 | 68棟と26棟 | C10 | map |  |
| 53.65 | 2.90 | 写真 | — | hq2 | はい |
| 56.55 | 7.79 | 市の計画書 | C07 C06 | p001 p041 |  |
| 64.34 | 1.76 | 0回 | C12 | p041 |  |
| 66.10 | 3.85 | 約17% | C08 | map |  |
| 69.95 | 2.25 | 写真 | — | bookstore | はい |
| 72.20 | 10.95 | 教団・市役所・住民 | C03 | hq cityhall sakae |  |
| 83.15 | 3.80 | 合理的 3段 | C10 | 図解のみ |  |
| 86.95 | 5.35 | 未完の正方形 | — | map |  |
| 92.30 | 2.80 | 黒カード | C11 | 図解のみ |  |
| 95.10 | 3.40 | ロゴ | — | 図解のみ |  |

## 素材の出所

本編に生成AIの画像・動画はありません。奥行きのずれは、写真1枚ごとに推定した遠近データ（Depth Anything V2）で元の画素を動かしたもので、絵は生成していません。

| ID | ファイル | 作者 | ライセンス |
|---|---|---|---|
| air1954 | Oyasato-yakata aerial view 1954.jpg | Headquarters of Tenrikyo Church | Public Domain |
| stone | Oyasato-yakata cornerstone laying ceremony.jpg | Headquarters of Tenrikyo Church | Public Domain |
| hondori56 | Tenri Hondoori 1956.jpg | Headquarters of Tenrikyo Church | Public Domain |
| gsi | Oyasatoyakata Aerial Photo.jpg | 国土地理院 | 国土地理院 帰属表示（Attribution） |
| gsi2008 | Tenri city center area Aerial photograph.2008.jpg | 国土地理院 | 国土地理院 帰属表示（Attribution） |
| hq | Tenrikyo, sede central en la ciudad de Tenri.jpg | Kalagard | CC0 1.0 |
| hospital | Tenri Hospital 01.JPG | あばさー | Public Domain |
| univ | Tenri University Hall No.4.JPG | あばさー | Public Domain |
| museum | Tenri sanko-kan02s3872.jpg | 663highland | CC BY 2.5 |
| cityhall | Tenri City Hall on 18th May 2025.jpg | Tokumeigakarinoaoshima | CC0 1.0 |
| bookstore | Oyasato Bookstore in Tenri.jpg | Kuroshiononeko | CC0 1.0 |
| street1 | Tenri 20180105093237 (43010794215).jpg | inunami | CC BY 2.0 |
| street2 | Tenri 20180105095005 (42106530590).jpg | inunami | CC BY 2.0 |
| hq2 | Tenri headquarters by Immanuelle 2720.jpg | Immanuelle | CC BY 4.0 |
| ryuo | Ryuousanjo18.jpg | ブレイズマン | Public Domain |
| jrtenri | JR Tenri Station A.jpg | Douglas P. Perkins | CC BY 3.0 |
| hospital2 | Tenri Hospital.jpg | Bakkai | CC BY 3.0 |
| sakae | お食事処「さかえ」 (3) (2889598716).jpg | Kuruman | CC BY 2.0 |
| masterplan | 天理市都市計画マスタープラン（第2次） | 天理市 | 引用（無改変・出所明示） |
| map | 地図 | © OpenStreetMap contributors | ODbL |

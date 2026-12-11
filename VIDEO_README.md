# docu_video — 企業ドキュメンタリー動画ビルド（東芝回 ほか）

Python（Pillow + numpy）でフレームを描画し、ffmpeg でエンコードします。1920×1080 / 30fps / H.264 + AAC。

## 入力の置き場所
```
script.json                 全カットの台本・演出データ
audio_mapping.txt           各カットの切替トリガー（冒頭フレーズ）とタイムコード
assets/audio/toshiba_B1.wav （または toshiba_full.wav）
assets/b_roll/B1_03*.mp4    実写Bロール（<カットID> で始まるファイル名。mp4/mov/jpg/png）
assets/bgm/*.wav|mp3        任意。-25dB でナレーションの下に敷く
```

## ビルド
```
python -m docu_video build --episode episodes/toshiba/episode.json --beat B1 --out output/pilot_beat1.mp4
python -m docu_video build ... --sync-only     # 同期結果（*_report.json）だけ確認
tools/setup_asr.sh                             # 任意: 音声認識でトリガーをフレーズ一致させる
```

## 同期の仕組み（docu_video/sync.py）
1. 音声の無音検出で発声開始点を全て取得
2. 各カットの発声開始を決める: ASR があればトリガーフレーズに一致した位置。なければ audio_mapping.txt のタイムコードに最も近い発声開始点。どちらも無ければ推定尺の比率から決める
3. カット開始 = 発声開始 − 0.2 秒（B1_01 は 0 秒開始。その後、約 1 秒の無音が続く）
結果は `output/<名前>_report.json` に、カットごとの決定方法（method）付きで出力されます。

## 構成
```
docu_video/   エンジン（エピソード非依存）
  templates/  カット種別テンプレート（@register で追加）
episodes/toshiba/
  episode.json      入力パス定義
  visuals_b1.json   カットごとのテンプレート名とパラメータ（数値・ラベル）
```
Beat 2〜6 の追加手順:
1. `visuals_bN.json` を作成し、`episode.json` の `visuals_files` に追加する
2. 新しい図解（対比表、4条件カード、円グラフなど）は `docu_video/templates/<name>.py` に追加し、`templates/__init__.py` で import する

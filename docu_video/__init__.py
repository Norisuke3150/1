"""docu_video — 顔出し無し企業ドキュメンタリー動画のビルドエンジン.

構成:
  config      解像度・fps・配色・フォント
  project     script.json / audio_mapping.txt / エピソード演出定義の読み込み
  audio       音声ロード・無音検出（発声開始点）
  asr         音声認識（sherpa-onnx SenseVoice, 任意）
  sync        切替トリガー → 実測タイムライン算出
  draw/anim   描画プリミティブ・イージング
  subtitles   字幕の改行・分割・描画
  templates/  カット種別ごとのテンプレート（レジストリ方式で追加可能）
  render      フレーム生成 → ffmpeg エンコード → 音声/BGM ミックス
"""

#!/usr/bin/env bash
# 任意: 音声認識（SenseVoice / sherpa-onnx）で切替トリガーをフレーズ一致させるためのセットアップ。
# 未導入でも build は動作し、無音検出＋audio_mapping.txt のタイムコードで同期する。
set -euo pipefail
cd "$(dirname "$0")/.."
pip install -q sherpa-onnx
mkdir -p models && cd models
M=sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
if [ ! -f "$M/tokens.txt" ]; then
  curl -L -o "$M.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$M.tar.bz2"
  tar xjf "$M.tar.bz2" && rm "$M.tar.bz2"
  rm -f "$M/model.onnx"   # int8 版のみ使用（容量削減）
fi
echo "ASR ready: models/$M"

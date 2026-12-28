#!/bin/sh
# 使い方: ./finish.sh ep10 … 書き出し終わりを待って、音を合わせ、480pを作り、検品する
cd "$(dirname "$0")"; e=$1
while pgrep -f "run.mjs $e video" >/dev/null; do sleep 3; done
[ -f work/$e/v1080.mp4 ] || { echo "$e 映像なし"; exit 1; }
ffmpeg -nostdin -v error -y -i work/$e/v1080.mp4 -i work/$e/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart work/$e/out1080.mp4 &&
ffmpeg -nostdin -v error -y -i work/$e/out1080.mp4 -vf scale=854:480 -c:v libx264 -preset veryfast -crf 24 -c:a copy -movflags +faststart work/$e/out480.mp4 && ./check.sh $e 480; ls -la work/$e/*.mp4

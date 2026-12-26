#!/bin/sh
# 声ができた話から順に、音・1080p・確認用480pを作る。使い方: ./all.sh ep03 ep04 ep05
cd "$(dirname "$0")"
for e in "$@"; do
  while ! grep -aqs "^$e .*行" work/v45.log; do sleep 5; done
  python3 audio.py $e && node src/run.mjs $e video 1080 >work/$e/r.log 2>&1 &&
  ffmpeg -nostdin -v error -y -i work/$e/v1080.mp4 -i work/$e/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart work/$e/out1080.mp4 &&
  ffmpeg -nostdin -v error -y -i work/$e/out1080.mp4 -vf scale=854:480 -c:v libx264 -preset veryfast -crf 24 -c:a copy -movflags +faststart work/$e/out480.mp4 && echo "$e できた $(date +%T)" || echo "$e Error"
done

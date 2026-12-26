#!/bin/sh
# 声ができた話から順に、音・480p・1080pを作る。使い方: ./all.sh ep03 ep04 ep05
cd "$(dirname "$0")"
mux(){ ffmpeg -nostdin -v error -y -i work/$1/v$2.mp4 -i work/$1/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart work/$1/out$2.mp4 && echo "$1 $2 できた $(date +%T)"; }
for e in "$@"; do
  while ! grep -qs "^$e .*行" work/v45.log; do sleep 5; done
  python3 audio.py $e && node src/run.mjs $e video 480 >work/$e/r.log 2>&1 && mux $e 480
done
for e in "$@"; do node src/run.mjs $e video 1080 >>work/$e/r.log 2>&1 && mux $e 1080; done

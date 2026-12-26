#!/bin/bash
# shots.sh ep02 名前 秒… → work/ep02/名前_0..3.jpg（4つ同時）
cd "$(dirname "$0")"; ep=$1; n=$2; shift 2; a=("$@"); c=$(( (${#a[@]}+3)/4 ))
for k in 0 1 2 3; do s=("${a[@]:$((k*c)):$c}"); [ ${#s[@]} -gt 0 ] && (timeout 200 node src/run.mjs $ep still work/$ep/${n}_$k.jpg 360 "${s[@]}") & done; wait

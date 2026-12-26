#!/bin/bash
# 使い方: shots.sh 出力名 秒… （4つに分けて同時に撮り、work/出力名_0..3.jpg に並べる）
cd "$(dirname "$0")"; n=$1; shift; a=("$@"); c=$(( (${#a[@]}+3)/4 ))
for k in 0 1 2 3; do s=("${a[@]:$((k*c)):$c}"); [ ${#s[@]} -gt 0 ] && (EP=1 timeout 300 node src/render.mjs still work/${n}_$k.jpg 360 "${s[@]}") & done; wait; rm -rf work/st[0-9]*

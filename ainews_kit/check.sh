#!/bin/sh
# 使い方: ./check.sh ep02 480 … 長さ・音量・黒画面・止まり・見本の絵
cd "$(dirname "$0")/work/$1"; f=out$2.mp4; ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,duration -of csv=p=0 $f
ffmpeg -nostdin -hide_banner -i $f -vn -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:" &
ffmpeg -nostdin -hide_banner -i $f -an -vf "fps=5,scale=214:-2,blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.0005:d=2" -f null - 2>&1 | grep -E "black_start|freeze_" &
ffmpeg -nostdin -v error -y -skip_frame nokey -i $f -an -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t,14)',scale=427:-2,tile=6x7" -frames:v 1 chk$2.jpg & wait

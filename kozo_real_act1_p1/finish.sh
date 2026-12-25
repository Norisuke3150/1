#!/bin/bash
# usage: finish.sh WORK_DIR OUT_DIR  — 結合・音声合成・1080p/720p書き出し
set -e; W=$1; O=$2; T=(-color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a copy)
ff="ffmpeg -y -loglevel error"
$ff -f concat -safe 0 -i $W/list.txt -i $W/mix.m4a -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p "${T[@]}" -t 94.7333 $O/ep2_real_act1_p1_1080p.mp4
A=(-c:a aac -b:a 128k); V=(-vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -b:v 590k -pix_fmt yuv420p -passlogfile $W/2p)
$ff -i $O/ep2_real_act1_p1_1080p.mp4 "${V[@]}" -pass 1 -an -f null -
$ff -i $O/ep2_real_act1_p1_1080p.mp4 "${V[@]}" -pass 2 "${A[@]}" -movflags +faststart $O/ep2_real_act1_p1_720p.mp4
ls -l $O/*.mp4

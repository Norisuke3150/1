#!/bin/bash
set -e
S=/tmp/claude-0/s/559726090534/scratchpad/ep04
OUT="/home/user/1/第4回_スマートフォンと夜更かしの手放し方"
mkdir -p "$OUT"
TS=$(TZ=Asia/Tokyo date +%Y%m%d_%H%M%S)
F="$OUT/ep04_本編_$TS.mp4"
ffmpeg -y -loglevel error -i $S/out/video.mp4 -i $S/out/mix_-0.5.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -t 677.32 -movflags +faststart "$F"
echo "FILE $F"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,nb_frames,duration -of compact "$F"
ffmpeg -nostats -i "$F" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak:|LRA:"

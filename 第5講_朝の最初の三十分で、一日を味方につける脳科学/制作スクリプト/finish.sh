#!/bin/bash
# usage: finish.sh [path/to/脳科学_第5講_新OP_6秒.mp4]
# With an OP file, frames 0-179 are replaced by the OP (video only); the voice keeps running underneath.
set -e
S=/tmp/claude-0/s/559726090534/scratchpad/ep05
OUT="/home/user/1/第5講_朝の最初の三十分で、一日を味方につける脳科学"
mkdir -p "$OUT"
TS=$(TZ=Asia/Tokyo date +%Y%m%d_%H%M%S)
F="$OUT/ep05_本編_$TS.mp4"
V=$S/out/video.mp4
if [ -n "$1" ]; then
  ffmpeg -v error -y -i "$1" -i $S/out/video.mp4 -filter_complex \
    "[0:v]trim=end_frame=180,setpts=PTS-STARTPTS,fps=30,format=yuv420p[a];[1:v]trim=start_frame=180,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]" \
    -map "[v]" -c:v libx264 -preset medium -crf 18 -tune animation -pix_fmt yuv420p -r 30 $S/out/video_op.mp4
  V=$S/out/video_op.mp4
fi
ffmpeg -v error -y -i $V -i $S/out/mix4.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -t 694.02 -movflags +faststart "$F"
echo "FILE $F"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,nb_frames,duration -of compact "$F"
ffmpeg -nostats -i "$F" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +I:|^ +Peak:" | tail -2

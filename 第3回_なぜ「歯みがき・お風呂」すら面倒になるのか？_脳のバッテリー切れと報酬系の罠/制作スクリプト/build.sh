#!/bin/bash
set -e
S=/tmp/claude-0/s/559726090534/scratchpad
cd $S; mkdir -p out
# audio: WAV clips + 0.45 s gaps (exact sample counts at 24 kHz) -> 48 kHz stereo
ARGS=(); FILT=""; n=0
for f in ep03_p01 ep03_p02 ep03_p03_a ep03_p03_b ep03_p04 ep03_p05 ep03_p06 ep03_p07 ep03_p08 ep03_p09 ep03_p10_a ep03_p10_b ep03_p10_c; do
  p=$(ls src/z*/$f.wav); ARGS+=(-i $p)
  if [ $f != ep03_p10_c ]; then FILT+="[$n:a]apad=pad_len=10800[a$n];"; else FILT+="[$n:a]anull[a$n];"; fi
  n=$((n+1))
done
CAT=""; for i in $(seq 0 12); do CAT+="[a$i]"; done
ffmpeg -y -loglevel error "${ARGS[@]}" -filter_complex "${FILT}${CAT}concat=n=13:v=0:a=1[o]" -map "[o]" -c:a pcm_s16le out/body_24k.wav
ffmpeg -y -loglevel error -i out/body_24k.wav -af "aresample=48000:resampler=soxr:precision=28,pan=stereo|c0=c0|c1=c0" -c:a pcm_f32le out/body_48k.wav
echo audio done; ffprobe -v error -show_entries format=duration -of csv=p=0 out/body_48k.wav
for i in $(seq 0 12); do python3 code/render.py part $i out/part_$(printf %02d $i).mp4; done
for i in $(seq 0 12); do echo "file 'part_$(printf %02d $i).mp4'"; done > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
echo ALLDONE

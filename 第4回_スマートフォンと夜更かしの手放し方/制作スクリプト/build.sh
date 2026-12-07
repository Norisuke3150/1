#!/bin/bash
set -e
S=/tmp/claude-0/s/559726090534/scratchpad/ep04
cd $S; mkdir -p out
for i in $(seq 0 11); do python3 code/render.py part $i out/part_$(printf %02d $i).mp4; done
for i in $(seq 0 11); do echo "file 'part_$(printf %02d $i).mp4'"; done > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
echo ALLDONE

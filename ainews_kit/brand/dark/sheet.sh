#!/bin/sh
# 15枚の一覧: ./brand/dark/sheet.sh 出力.jpg
cd "$(dirname "$0")/../../work/brand/dark"; ffmpeg -v error -y -pattern_type glob -i '?-?.png' -vf "scale=${2:-640}:-1,tile=3x5:padding=8:color=0x444444" -frames:v 1 "$1"

#!/bin/sh
# 全部まとめて: ./brand/go.sh 1080
cd "$(dirname "$0")/.."; h=${1:-1080}
node brand/shoot.mjs ep02 icon,banner,thumb1,thumb2 $h & for e in ep03 ep04 ep05; do node brand/shoot.mjs $e thumb $h & done; wait

#!/bin/bash
# 1080pの書き出しが終わるまで待つ。止まっていたら続きから再開する
cd "$(dirname "$0")"; until grep -q 完了 work/c1080.log 2>/dev/null; do pgrep -f "chunks.mjs 1080" >/dev/null || (setsid nohup node src/chunks.mjs 1080 > work/c1080.log 2>&1 < /dev/null &); sleep 10; done; tail -1 work/c1080.log

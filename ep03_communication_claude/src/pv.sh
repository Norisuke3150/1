#!/bin/bash
# pv.sh OUT SID t1 t2 ...  -> contact sheet
OUT=$1; SID=$2; shift 2
FILES=$(python3 preview.py $SID "$@" | grep png)
python3 sheet.py $OUT $FILES

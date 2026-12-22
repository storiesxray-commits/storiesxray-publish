#!/usr/bin/env bash
# render.sh <worker> <workers>: films 25 s segments, skipping finished ones
cd "$(dirname "$0")/../.."; N=$(python3 -c "import json;print(int(json.load(open('out/lf002/timing.json'))['total']*30))"); i=0; mkdir -p out/lf002/seg
for ((a=0;a<N;a+=750)); do z=$((a+750>N?N:a+750)); o=$(printf out/lf002/seg/s%03d.mp4 $i); if ((i%$2==$1)) && [ ! -f $o ]; then python3 longform/lf002-blink-back/film.py seg $a $z $o || python3 longform/lf002-blink-back/film.py seg $a $z $o; fi; i=$((i+1)); done; echo ALLDONE $1

#!/bin/bash
# xr064: every Blender shot, one at a time, resumable (frames on disk are skipped). [id module shot seconds scale]
cd "$(dirname "$0")/../.."; export XRB_NOHAZE=1; mkdir -p out/anim64
Q="call parents anim_call 6.8 0.6
table parents anim_table 8.25 0.6
days parents anim_days 10.3 0.6
dark parents anim_dark 7.45 0.6
study parents anim_study 13.35 0.6
sand parents anim_sand 7.95 0.6
back parents anim_back 4.1 0.6"
[ -n "$1" ] && Q=$(echo "$Q" | grep -E "^($1) ")
echo "$Q" | while read k m s d c; do echo "$(date -u +%T) start $k"; python3 engine/blender/anim.py $m:$s out/anim64/$k 30 $d $c 8 > out/anim64/$k.log 2>&1 < /dev/null; echo "$(date -u +%T) done $k $(ls out/anim64/$k | wc -l)"; done
echo QUEUE_END

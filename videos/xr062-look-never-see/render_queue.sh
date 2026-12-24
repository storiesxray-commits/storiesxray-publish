#!/bin/bash
# xr062: every Blender shot, one at a time, resumable (frames on disk are skipped). [id module shot seconds]
cd "$(dirname "$0")/../.."; export XRB_NOHAZE=1; mkdir -p out/anim
Q="k1 crossing anim_k1 5.35 0.7
refl crossing anim_refl 3.4 0.45
hero crossing anim_hero 3.4 0.75
eye2 look anim_eyes_did 3.4 0.7
lot crossing anim_lot 11.3 0.65
filter crossing anim_filter 6.45 0.65
fall crossing anim_fall 5.45 0.65
echo crossing anim_echo 8.45 0.7
eye1 look anim_what 4.2 0.6
k1x crossing anim_k1x 5.35 0.7
echox crossing anim_echox 8.45 0.7"
[ -n "$1" ] && Q=$(echo "$Q" | grep -E "^($1) ")
echo "$Q" | while read k m s d c; do echo "$(date -u +%T) start $k"; python3 engine/blender/anim.py $m:$s out/anim/$k 30 $d $c 8 > out/anim/$k.log 2>&1 < /dev/null; echo "$(date -u +%T) done $k $(ls out/anim/$k | wc -l)"; done
echo QUEUE_END

#!/bin/bash
# xr063: every Blender shot, one at a time, resumable (frames on disk are skipped). [id module shot seconds]
cd "$(dirname "$0")/../.."; export XRB_NOHAZE=1; mkdir -p out/anim63
while pgrep -f xr062-look-never-see/render_queue.sh > /dev/null; do sleep 30; done
Q="bed seen anim_bed 6.25 0.6
writer seen anim_writer 5.3 0.6
letters seen anim_letters 6.7 0.6
lab seen anim_lab 17.1 0.6
glass seen anim_glass 16.7 0.6"
[ -n "$1" ] && Q=$(echo "$Q" | grep -E "^($1) ")
echo "$Q" | while read k m s d c; do echo "$(date -u +%T) start $k"; python3 engine/blender/anim.py $m:$s out/anim63/$k 30 $d $c 8 > out/anim63/$k.log 2>&1 < /dev/null; echo "$(date -u +%T) done $k $(ls out/anim63/$k | wc -l)"; done
echo QUEUE_END

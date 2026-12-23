#!/bin/bash
# xr061 round 2, part 2: rebuilt brain take (gyri + 59-sample shelf) and placenta (decidua floor, fleshier villi).
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
while pgrep -f render_queue2.sh > /dev/null; do sleep 30; done
Q="k789 12.9 30 0.5
k3 3.9 30 0.5
k10 1.85 30 0.5"
echo "$Q" | while read k d fps sh; do
  echo "$(date -u +%H:%M:%S) start $k $d $fps $sh"
  XRB_SHUTTER=$sh python3 engine/blender/anim.py chimera:anim_$k out/anim/$k $fps $d 0.6 8 > out/anim/$k.log 2>&1
  echo "$(date -u +%H:%M:%S) done $k $(ls out/anim/$k | wc -l) frames"
done

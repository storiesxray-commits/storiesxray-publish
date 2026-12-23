#!/bin/bash
# xr061 round 2 (after review FAIL 728 and preflight 854): every rebuilt shot, real 30 fps, one Blender at a time, resumable.
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
Q="k1 4.3 30 0.5
k11 3.9 30 0.5
k6 3.9 30 0.5
k4 3.85 30 0.5
k3 3.9 30 0.5
k10 1.85 30 0.5
k789 12.9 30 0.5"
echo "$Q" | while read k d fps sh; do
  echo "$(date -u +%H:%M:%S) start $k $d $fps $sh"
  XRB_SHUTTER=$sh python3 engine/blender/anim.py chimera:anim_$k out/anim/$k $fps $d 0.6 8 > out/anim/$k.log 2>&1
  echo "$(date -u +%H:%M:%S) done $k $(ls out/anim/$k | wc -l) frames"
done

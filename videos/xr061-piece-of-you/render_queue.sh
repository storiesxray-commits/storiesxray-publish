#!/bin/bash
# xr061 Blender render queue (one Blender at a time; resumes: frames already on disk are skipped).
# <shot> <seconds> <fps> <shutter>. Every shot ends as REAL 30 fps frames (owner 23/12: ultra quality, no interpolation).
# k789 and k5 were first rendered at 15 fps (shutter 0.5 = 1/30 s); those frames became the odd frames of the 30 fps take
# (n30 = 2*n15 - 1 keeps u = (f-1)/(n-1) identical) and the missing frames render with shutter 1.0 (= the same 1/30 s).
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
Q="k2 4.15 30 0.5
k4 3.85 30 0.5
k3 3.9 30 0.5
k10 1.85 30 0.5
k5 4.5 30 1.0
k1 4.3 30 0.5
k6 2.1 30 0.5
k11 3.9 30 0.5
k789 12.9 30 1.0"
echo "$Q" | while read k d fps sh; do
  echo "$(date -u +%H:%M:%S) start $k $d $fps $sh"
  XRB_SHUTTER=$sh python3 engine/blender/anim.py chimera:anim_$k out/anim/$k $fps $d 0.6 8 > out/anim/$k.log 2>&1
  echo "$(date -u +%H:%M:%S) done $k $(ls out/anim/$k | wc -l) frames"
done

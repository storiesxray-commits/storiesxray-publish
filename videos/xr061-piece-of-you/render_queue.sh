#!/bin/bash
# xr061 Blender render queue (one Blender at a time; resumes: frames already on disk are skipped).
# Shot durations include a 0.3 s tail for the 0.3 s cross-dissolves (CINE_PROTOCOL §4).
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
Q="k2 4.15
k4 3.85
k3 3.9
k10 1.85
k789 12.95
k5 4.55
k1 4.3
k6 2.1
k11 3.95"
echo "$Q" | while read k d; do
  echo "$(date -u +%H:%M:%S) start $k $d"
  python3 engine/blender/anim.py chimera:anim_$k out/anim/$k 30 $d 0.6 8 > out/anim/$k.log 2>&1
  echo "$(date -u +%H:%M:%S) done $k $(ls out/anim/$k | wc -l) frames"
done

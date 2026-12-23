#!/bin/bash
# xr061 Blender render queue (one Blender at a time; resumes: frames already on disk are skipped).
# <shot> <seconds> <render fps>. Durations include a 0.3 s tail for the 0.3 s dissolves (CINE_PROTOCOL §4).
# Cell shots (many small movers) render at a real 30 fps; slow camera shots render at 15 fps and are completed to 30 fps
# with motion-compensated interpolation in encode_clips.sh (CINE_PROTOCOL §5: 2 cores, no GPU), intermediates reviewed.
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
Q="k2 4.15 30
k4 3.85 30
k3 3.9 30
k10 1.85 30
k789 12.95 15
k5 4.55 15
k1 4.3 15
k6 2.1 15
k11 3.95 15"
echo "$Q" | while read k d fps; do
  echo "$(date -u +%H:%M:%S) start $k $d $fps"
  python3 engine/blender/anim.py chimera:anim_$k out/anim/$k $fps $d 0.6 8 > out/anim/$k.log 2>&1
  echo "$(date -u +%H:%M:%S) done $k $(ls out/anim/$k | wc -l) frames"
done

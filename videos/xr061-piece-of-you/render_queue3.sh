#!/bin/bash
# xr061 round 2, last: the rebuilt tube rack (k5). Waits for render_queue2.sh.
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
while pgrep -f render_queue2.sh > /dev/null; do sleep 30; done
echo "$(date -u +%H:%M:%S) start k5"; XRB_SHUTTER=0.5 python3 engine/blender/anim.py chimera:anim_k5 out/anim/k5 30 4.5 0.6 8 > out/anim/k5.log 2>&1; echo "$(date -u +%H:%M:%S) done k5"

#!/bin/bash
# true 60 fps in-betweens (f + 0.5): the whole typewriter (text on a fast carriage) and the text pass of the other shots; runs after render_queue.sh
cd "$(dirname "$0")/../.."; export XRB_NOHAZE=1 XRB_SUB=0.5; O=out/anim63; A="python3 engine/blender/anim.py"
while pgrep -f xr063-left-on-read/render_queue.sh > /dev/null; do sleep 20; done
for q in "bed 6.25" "glass 16.7" "lab 17.1"; do set -- $q; echo "$(date -u +%T) half-ui $1"; XRB_PASS=ui $A seen:anim_$1 $O/${1}_uih 30 $2 1.0 18 > $O/${1}_uih.log 2>&1 < /dev/null; done
echo "$(date -u +%T) half writer"; $A seen:anim_writer $O/writer_h 30 5.3 0.6 8 > $O/writer_h.log 2>&1 < /dev/null
echo "$(date -u +%T) HALF_END"

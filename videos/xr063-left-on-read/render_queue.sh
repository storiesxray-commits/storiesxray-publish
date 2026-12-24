#!/bin/bash
# xr063: every Blender shot, one at a time, resumable (frames on disk are skipped). Shots with a phone have two passes:
# base (scene without the chat text) + ui (sharp full-resolution text, no denoiser), composited into out/anim63/<shot>.
cd "$(dirname "$0")/../.."; export XRB_NOHAZE=1; mkdir -p out/anim63
Q="letters 6.7 -
writer 5.3 -
bed 6.25 ui
glass 16.7 ui
lab 17.1 ui"
[ -n "$1" ] && Q=$(echo "$Q" | grep -E "^($1) ")
A="python3 engine/blender/anim.py"
echo "$Q" | while read k d u; do echo "$(date -u +%T) start $k"; O=out/anim63
  if [ "$u" = ui ]; then
    XRB_PASS=base $A seen:anim_$k $O/${k}_base 30 $d 0.6 8 > $O/$k.log 2>&1 < /dev/null
    XRB_PASS=ui $A seen:anim_$k $O/${k}_ui 30 $d 1.0 18 > $O/${k}_ui.log 2>&1 < /dev/null
    mkdir -p $O/$k; ffmpeg -nostdin -loglevel error -y -framerate 30 -i $O/${k}_base/%04d.png -framerate 30 -i $O/${k}_ui/%04d.png -filter_complex "[0]scale=1080:1920:flags=lanczos[a];[a][1]overlay=format=rgb" $O/$k/%04d.png
  else $A seen:anim_$k $O/$k 30 $d 0.6 8 > $O/$k.log 2>&1 < /dev/null; fi
  echo "$(date -u +%T) done $k $(ls $O/$k | wc -l)"; done
echo QUEUE_END

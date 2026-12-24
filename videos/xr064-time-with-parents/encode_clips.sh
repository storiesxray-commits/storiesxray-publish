#!/bin/bash
# Blender frames -> 60 fps clips (real 30 fps + one motion-compensated in-between)
cd "$(dirname "$0")/../.."; H=videos/xr064-time-with-parents/hyperframes; A=out/anim64
VF="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,format=yuv420p"
for k in ${@:-call table days dark study sand back}; do n=$(ls $A/$k 2>/dev/null | grep -c png); [ $n -gt 90 ] || { echo "skip $k ($n)"; continue; }
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i $A/$k/%04d.png -vf "$VF" -r 60 -an -c:v libx264 -preset slow -crf 14 -movflags +faststart $H/$k.mp4 && echo "clip $k $n"; done

#!/bin/bash
# Blender frames -> 60 fps clips (real 30 fps + one motion-compensated in-between)
cd "$(dirname "$0")/../.."; H=videos/xr063-left-on-read/hyperframes; A=out/anim63
VF="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,format=yuv420p"
for k in ${@:-bed writer letters lab glass}; do n=$(ls $A/$k 2>/dev/null | grep -c png); [ $n -gt 90 ] || { echo "skip $k ($n)"; continue; }
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i $A/$k/%04d.png -vf "$VF" -r 60 -an -c:v libx264 -preset slow -crf 14 -movflags +faststart $H/$k.mp4 && echo "clip $k $n"; done
[ -d $A/lab ] && ffmpeg -nostdin -loglevel error -y -framerate 30 -start_number 400 -i $A/lab/%04d.png -vf "minterpolate=fps=60:mi_mode=mci,scale=1080:1920,gblur=sigma=36,eq=brightness=-0.12:saturation=1.2,format=yuv420p" -r 60 -an -c:v libx264 -crf 16 $H/dim.mp4 && echo clip dim

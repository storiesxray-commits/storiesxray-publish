#!/bin/bash
# Blender frames -> 60 fps clips. Scenery: real 30 fps + one motion-compensated in-between; text layers and the typewriter: true 60 fps frames.
cd "$(dirname "$0")/../.."; H=videos/xr063-left-on-read/hyperframes; A=out/anim63; MI="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
weave() { rm -rf $3; mkdir -p $3; local n=$(ls $1 | grep -c png); for f in $(seq 1 $n); do g=$(printf %04d $f); ln -s $PWD/$1/$g.png $3/$(printf %05d $((2*f-1))).png; h=$PWD/$2/$g.png; [ -f $h ] || h=$PWD/$1/$g.png; ln -s $h $3/$(printf %05d $((2*f))).png; done; }
X="-r 60 -an -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart"
for k in ${@:-bed writer letters lab glass}; do B=$A/$k; [ -d $A/${k}_base ] && B=$A/${k}_base; n=$(ls $B 2>/dev/null | grep -c png); [ $n -gt 90 ] || { echo "skip $k ($n)"; continue; }
  if [ -d $A/${k}_ui ]; then weave $A/${k}_ui $A/${k}_uih $A/${k}_ui60
    ffmpeg -nostdin -loglevel error -y -framerate 30 -i $B/%04d.png -framerate 60 -i $A/${k}_ui60/%05d.png -filter_complex "[0]$MI,scale=1080:1920:flags=lanczos,format=gbrp[b];[b][1]overlay=format=rgb:eof_action=repeat,format=yuv420p" $X $H/$k.mp4
  elif [ -d $A/${k}_h ]; then weave $A/$k $A/${k}_h $A/${k}_60; ffmpeg -nostdin -loglevel error -y -framerate 60 -i $A/${k}_60/%05d.png -vf "scale=1080:1920:flags=lanczos,format=yuv420p" $X $H/$k.mp4
  else ffmpeg -nostdin -loglevel error -y -framerate 30 -i $B/%04d.png -vf "$MI,scale=1080:1920:flags=lanczos,format=yuv420p" $X $H/$k.mp4; fi; echo "clip $k $n"; done
[ -f $H/lab.mp4 ] && ffmpeg -nostdin -loglevel error -y -ss 13.3 -i $H/lab.mp4 -vf "gblur=sigma=36,eq=brightness=-0.12:saturation=1.2,format=yuv420p" -r 60 -an -c:v libx264 -crf 16 $H/dim.mp4 && echo clip dim

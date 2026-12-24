#!/bin/bash
# Blender frames -> 60 fps clips (real 30 fps + one motion-compensated in-between). rew = the opening played backwards into slow motion.
cd "$(dirname "$0")/../.."; H=videos/xr062-look-never-see/hyperframes; A=out/anim
VF="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,format=yuv420p"
X264="-r 60 -an -c:v libx264 -preset slow -movflags +faststart"
for k in ${@:-k1 hero eye1 eye2 lot filter fall echo}; do n=$(ls $A/$k 2>/dev/null | grep -c png); [ $n -gt 90 ] || { echo "skip $k ($n)"; continue; }
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i $A/$k/%04d.png -vf "$VF" $X264 -crf 14 $H/$k.mp4 && echo "clip $k $n"; done
rew() { # src out : 1.62 s, from frame 104 back to ~44, fast then settling into slow motion
  rm -rf /tmp/rew; mkdir -p /tmp/rew; ffmpeg -nostdin -loglevel error -y -framerate 30 -i $A/$1/%04d.png -vf "minterpolate=fps=240:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" -q:v 2 -pix_fmt yuvj444p /tmp/rew/%05d.jpg
  python3 - "$2" <<'P'
import os,sys,shutil
o='/tmp/rew/o'; os.makedirs(o,exist_ok=True); n=98; N=len([f for f in os.listdir('/tmp/rew') if f.endswith('.jpg')])
for i in range(n):
    u=i/(n-1); e=.80*(1-(1-u)**2.6)+.20*u; f=104+(44-104)*e          # source frame at 30 fps
    os.symlink(f'/tmp/rew/{max(1,min(N,round((f-1)*8)+1)):05d}.jpg', f'{o}/{i:04d}.jpg')
P
  ffmpeg -nostdin -loglevel error -y -framerate 60 -i /tmp/rew/o/%04d.jpg -vf "scale=1080:1920:flags=lanczos,format=yuv420p" $X264 -crf 14 $H/$2.mp4 && echo "clip $2"; }
[ -d $A/k1 ] && rew k1 rew; [ -d $A/k1x ] && rew k1x rewx
[ -d $A/echox ] && ffmpeg -nostdin -loglevel error -y -framerate 30 -i $A/echox/%04d.png -vf "$VF" $X264 -crf 14 $H/echox.mp4 && echo clip echox
# behind the brand card: the crossing thrown far out of focus (city bokeh), slow
[ -d $A/k1 ] && ffmpeg -nostdin -loglevel error -y -framerate 30 -start_number 100 -i $A/k1/%04d.png -vf "setpts=2.35*PTS,minterpolate=fps=60:mi_mode=mci,scale=1080:1920,gblur=sigma=34,eq=brightness=-0.10:saturation=1.25,format=yuv420p" $X264 -crf 16 $H/bokeh.mp4 && echo clip bokeh

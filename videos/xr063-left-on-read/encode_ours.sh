#!/bin/bash
# our shots: 30 fps frames -> 60 fps clips (motion-compensated in-between), + the blurred plate under the brand card
cd "$(dirname "$0")/../.."; H=videos/xr063-left-on-read/hyperframes
for d in ${@:-$(ls out/o63)}; do ffmpeg -nostdin -loglevel error -y -framerate 30 -i out/o63/$d/%04d.jpg -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,format=yuv420p" -r 60 -an -c:v libx264 -preset slow -crf 12 $H/$d.mp4 && echo clip $d; done
[ -f $H/s19.mp4 ] && ffmpeg -nostdin -loglevel error -y -ss 0.4 -i $H/s19.mp4 -vf "setpts=PTS*1.75,gblur=sigma=34,eq=brightness=-0.16:saturation=1.1,fps=60,format=yuv420p" -an -c:v libx264 -crf 15 $H/dim.mp4 && echo clip dim

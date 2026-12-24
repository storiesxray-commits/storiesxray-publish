#!/bin/bash
# our shots: 30 fps frames -> 60 fps clips (motion-compensated in-between), + the blurred plate under the brand card
cd "$(dirname "$0")/../.."; H=videos/xr063-left-on-read/hyperframes
for d in ${@:-$(ls out/o63)}; do B=out/o63; [ -d out/o63b/$d ] && B=out/o63b; ffmpeg -nostdin -loglevel error -y -framerate 30 -i $B/$d/%04d.jpg -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,format=yuv420p" -r 60 -an -c:v libx264 -preset slow -crf 12 $H/$d.mp4 && echo clip $d; done

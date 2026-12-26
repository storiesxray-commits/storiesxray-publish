#!/bin/bash
# One night for all her shots (25/12, reviewer: lamp orange, grey profile and green jumper looked like three nights). one_night.sh <dir with k3 k4 k5 s29> <out dir>
T="colorbalance=rs=-.022:gs=.004:bs=.016"      # the same teal in the shadows as the wall and the phone
g() { ffmpeg -nostdin -v error -y -i "$1/$3.mp4" -vf "$4,$T,format=yuv420p" -r 60 -c:v libx264 -preset slow -crf 8 "$2/$3.mp4"; }
g $1 $2 k3 "huesaturation=colors=r+y:saturation=-0.42:intensity=-0.10"
g $1 $2 k4 "eq=contrast=1.14:brightness=-.030:saturation=1.05,colorbalance=rm=-.018:gm=.002:bm=-.040"
g $1 $2 k5 "eq=contrast=1.06:brightness=-.010"
g $1 $2 s29 "huesaturation=colors=g+c:saturation=-0.70,eq=contrast=1.10:brightness=-.018"

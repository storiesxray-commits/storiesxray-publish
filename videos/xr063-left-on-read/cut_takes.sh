#!/bin/bash
# real takes -> 1080x1920, 60 fps, one night grade. cut_takes.sh <dir with sources> <out dir> [names]
I=$1; O=$2; shift 2; W=" $* "
c() { n=$1; src=$2; ss=$3; d=$4; crop=$5; g=$6; [ "$W" != "  " ] && [[ "$W" != *" $n "* ]] && return
 ffmpeg -nostdin -v error -y -ss $ss -i "$I/$src" -t $d -an -vf "crop=$crop,scale=1080:1920:flags=lanczos,hqdn3d=1.2:1:3:3,unsharp=5:5:0.5,$g,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,format=yuv420p" -r 60 -c:v libx264 -preset slow -crf 13 "$O/$n.mp4" && echo $n; }
N="colorbalance=rs=-.04:bs=.07:gm=-.01"
c busy  39838.mp4 8.6 1.6 1215:2160:760:0 "eq=contrast=1.08:brightness=-.03:saturation=.8,$N"
c clock watch-timelapse-pwia6ge0zd.mp4 6 1.8 608:1080:1000:0 "eq=contrast=1.25:brightness=-.13:saturation=.7,$N"
c calm  girl-waking-up-and-using-phone-rpv1qpabdn.mp4 0.6 1.7 608:1080:800:0 "eq=contrast=1.02:brightness=0.02:gamma=1.15:saturation=.6,colorbalance=rs=-.10:bs=.10:bm=.05"
c face  a-guy-anxiously-watching-football-dvjijpbein.mp4 0.3 1.7 608:1080:700:0 "eq=contrast=1.05:saturation=.72,$N"
c anx   a-guy-anxiously-watching-football-dvjijpbein.mp4 5.4 2.6 608:1080:730:0 "eq=contrast=1.05:saturation=.72,$N"
c home  a-man-looking-at-his-phone-in-his-home-late-at-night-d7asxhulmu.mp4 4 1.6 608:1080:650:0 "eq=contrast=1.05:brightness=.02:saturation=.8"
c puzzle puzzle-pieces-on-a-table-gkyqmuine8.mp4 9.5 2.7 608:1080:620:0 "eq=contrast=1.12:brightness=-.17:saturation=.55,$N"
c back  51396.mp4 6.0 3.1 1215:2160:1330:0 "eq=contrast=1.05:brightness=.03:gamma=1.35:saturation=.75,$N"
c s04   51396.mp4 2.55 1.4 1215:2160:1500:0 "eq=contrast=1.05:brightness=.02:gamma=1.3:saturation=.75,$N"
c s29   51393.mp4 10.22 1.95 1215:2160:1950:0 "eq=contrast=1.08:brightness=.03:gamma=1.7:saturation=.8,$N"
c s11   51391.mp4 7.4 1.6 1215:2160:1620:0 "eq=contrast=1.10:brightness=.02:gamma=1.75:saturation=.75,$N"
c s03   51395.mp4 1.0 0.9 1215:2160:1150:0 "eq=contrast=1.05:brightness=.02:gamma=1.35:saturation=.75,$N"
c s05   51401.mp4 0.1 1.6 1215:2160:1650:0 "eq=contrast=1.05:gamma=1.25:saturation=.8,$N"
c s08   51398.mp4 0.6 2.2 1215:2160:850:0 "eq=contrast=1.05:gamma=1.35:saturation=.7,$N"
c s27   51396.mp4 9.0 2.4 1215:2160:1330:0 "eq=contrast=1.05:brightness=.03:gamma=1.35:saturation=.75,$N"

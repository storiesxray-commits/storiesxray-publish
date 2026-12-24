# raw Mixkit clips in ../hd -> 60 fps here. Copy ../hd/{42039,4331,4343}.mp4 as they are.
Q="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none"
f(){ ffmpeg -nostdin -v error -y -i ../hd/$1.mp4 -an -vf "$2$Q" -c:v libx264 -crf 8 -preset veryfast -g 12 -pix_fmt yuv420p $1.mp4 && echo $1; }
f 34562 ""; f 39930 ""; f 39928 "trim=0:5.6,setpts=PTS-STARTPTS,"; f 2846 "trim=0:8,setpts=PTS-STARTPTS,"
ffmpeg -nostdin -v error -y -i ../hd/2013.mp4 -an -vf "scale=3456:1944:flags=lanczos,$Q" -c:v libx264 -crf 8 -preset veryfast -g 12 -pix_fmt yuv420p 2013.mp4 && echo 2013
echo IEND

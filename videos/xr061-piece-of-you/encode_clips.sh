#!/bin/bash
# Encodes every finished Blender shot into videos/xr061-piece-of-you/hyperframes/<shot>.mp4 (1080x1920 lanczos, CRF 14, 60 fps).
# 15 fps renders are completed to 30 fps with motion-compensated interpolation (minterpolate mci/aobmc, bidirectional).
cd "$(dirname "$0")/../.."
H=videos/xr061-piece-of-you/hyperframes
sed -n '/^Q=/,/"$/p' videos/xr061-piece-of-you/render_queue.sh | tr -d '"' | sed 's/^Q=//' | while read k d fps sh; do
  n=$(python3 -c "print(int(round($fps*$d)))"); have=$(ls out/anim/$k 2>/dev/null | grep -c png)
  last=out/anim/$k/$(printf %04d $n).png
  if [ "$have" -ge "$n" ] && { [ ! -f $H/$k.mp4 ] || [ $last -nt $H/$k.mp4 ]; }; then
    # the Short is assembled at 60 fps (QUALITY 2.0): real 30 fps Blender frames + one motion-compensated in-between each
    VF="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:flags=lanczos,format=yuv420p"
    ffmpeg -nostdin -loglevel error -y -framerate $fps -i out/anim/$k/%04d.png -vf "$VF" -r 60 -c:v libx264 -preset slow -crf 14 -movflags +faststart $H/$k.mp4 && echo "clip $k ($n frames @$fps) $(du -h $H/$k.mp4 | cut -f1)"
  else echo "$k: $have/$n frames"; fi
done

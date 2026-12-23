#!/bin/bash
# Encodes every finished Blender shot (all frames on disk) into videos/xr061-piece-of-you/hyperframes/<shot>.mp4
# (1080x1920 lanczos, CRF 14): the clips are what HyperFrames mounts and what persists between runs.
cd "$(dirname "$0")/../.."
H=videos/xr061-piece-of-you/hyperframes
sed -n '/^Q=/,/"$/p' videos/xr061-piece-of-you/render_queue.sh | tr -d '"' | sed 's/^Q=//' | while read k d; do
  n=$(python3 -c "print(int(round(30*$d)))"); have=$(ls out/anim/$k 2>/dev/null | grep -c png)
  if [ "$have" -ge "$n" ] && [ ! -f $H/$k.mp4 -o out/anim/$k/$(printf %04d $n).png -nt $H/$k.mp4 ]; then
    ffmpeg -loglevel error -y -framerate 30 -i out/anim/$k/%04d.png -frames:v $n -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 14 -movflags +faststart $H/$k.mp4 && echo "clip $k ($n frames) $(du -h $H/$k.mp4 | cut -f1)"
  else echo "$k: $have/$n frames"; fi
done

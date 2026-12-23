cd /tmp/b; ls V/f*.mp4 | sort | sed "s#^#file '/tmp/b/#;s#\$#'#" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix_full.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -aac_tns 0 -aac_pns 0 -movflags +faststart master.mp4 && ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -show_entries format=size,duration -of csv=p=0 master.mp4

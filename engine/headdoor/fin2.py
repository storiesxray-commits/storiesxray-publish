import subprocess,sys; src=open("/home/claude/w/fin.py").read(); exec(src[:src.index('enc("png')])
enc("png/%04d.png",180,"s0.h264","12000k"); enc("pne/%04d.png",144,"s1.h264","12000k"); enc("pnm/%04d.png",179,"s2.h264","12000k")
subprocess.run("ffmpeg -v error -y -i old.mp4 -an -c copy -bsf:v h264_mp4toannexb o.h264",shell=True,check=True)
o=frames("o.h264"); a,b=frames("s0.h264"),frames("s1.h264"); m=frames("s2.h264"); assert len(m)==179; print(len(o),len(a),len(b)); assert len(o)==2981 and len(a)==180 and len(b)==144
for k in(180,858,1037,2923): print(k,o[k][0]); assert o[k][0]==5
n=a+o[180:858]+m+o[1037:2923]+b; open("n.h264","wb").write(b"".join(x for _,x in n))
subprocess.run("ffmpeg -v error -y -framerate 60 -i n.h264 -i full3.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart new.mp4",shell=True,check=True)

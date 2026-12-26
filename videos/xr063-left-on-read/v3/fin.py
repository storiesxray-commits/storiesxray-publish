import subprocess,re,sys
C="-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -an".split()
X="level=4.2:cabac=1:ref=3:deblock=-1,-1:me=hex:subme=7:trellis=1:8x8dct=1:bframes=0:weightp=2:keyint=30:min-keyint=3:scenecut=40:aq-mode=3:rc-lookahead=40:vbv-maxrate=12000:vbv-bufsize=24000:repeat-headers=1"
def enc(pat,n,out,rate):
    for p in (1,2): subprocess.run(["ffmpeg","-v","error","-y","-framerate","60","-i",pat,"-frames:v",str(n),*C,"-b:v",rate,"-pass",str(p),"-passlogfile",out,"-x264-params",X,*(["-f","null","-"] if p==1 else [out])],check=True)
def frames(f):   # annex B file -> one bytes object per picture (one slice per picture), headers glued to the picture they come before
    b=open(f,"rb").read(); pos=[m.start() for m in re.finditer(b"\x00\x00\x01",b)]; pos=[p-1 if p and b[p-1]==0 else p for p in pos]; out=[];cur=b""
    for i,p in enumerate(pos):
        nal=b[p:pos[i+1] if i+1<len(pos) else len(b)]; h=nal[nal.index(b"\x01")+1]&31; cur+=nal
        if h in(1,5): out.append((h,cur)); cur=b""
    return out
enc("png/%04d.png",162,"s0.h264","11000k"); enc("lo/%03d.png",30,"s1.h264","10000k"); enc("ho/%03d.png",54,"s2.h264","10000k")
subprocess.run("ffmpeg -v error -y -i xr063-left-on-read.mp4 -an -c copy -bsf:v h264_mp4toannexb o.h264",shell=True,check=True)
o=frames("o.h264"); S=[frames(f"s{i}.h264") for i in range(3)]; print(len(o),[len(s) for s in S]); A=round(28.200564*60); 
assert len(o)==5111
for k in (192,A,A+54): print(k,o[k][0]); assert o[k][0]==5
n=S[0]+S[1]+o[192:A]+S[2]+o[A+54:]; assert len(n)==5111; open("n.h264","wb").write(b"".join(x for _,x in n))
subprocess.run("ffmpeg -v error -y -framerate 60 -i n.h264 -i full2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart new.mp4",shell=True,check=True)

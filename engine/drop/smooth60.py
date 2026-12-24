"""30 -> 60 fps for our own ray-traced plates (smooth, known motion): one in-between frame from dense optical flow in both directions. Never for people.
python smooth60.py <in.mp4> <out.mp4> [cut_s,..]   cuts inside the plate are left alone"""
import cv2,sys,numpy as np,subprocess
a,b=sys.argv[1:3]; cuts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else []; c=cv2.VideoCapture(a); W,H=1080,1920; D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-g','30','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',b],stdin=subprocess.PIPE)
ok,p=c.read(); gp=cv2.cvtColor(cv2.resize(p,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); i=0
while True:
    w.stdin.write(p.tobytes()); ok,q=c.read(); i+=1
    if not ok: w.stdin.write(p.tobytes()); break
    gq=cv2.cvtColor(cv2.resize(q,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    if any(abs(i/30-k)<.02 for k in cuts) or np.abs(gq.astype(np.int16)-gp).mean()>26: m=p
    else:
        f=D.calc(gp,gq,None); g=D.calc(gq,gp,None); F=cv2.resize(f,(W,H))*2; G=cv2.resize(g,(W,H))*2
        A=cv2.remap(p,X-F[...,0]*.5,Y-F[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(q,X-G[...,0]*.5,Y-G[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        d=cv2.absdiff(A,B).max(2); m=cv2.addWeighted(A,.5,B,.5,0); bad=cv2.GaussianBlur((d>38).astype(np.uint8)*255,(0,0),3).astype(np.float32)[...,None]/255
        if bad.max()>.05: m=np.uint8(m*(1-bad)+cv2.addWeighted(p,.5,q,.5,0)*bad)
    w.stdin.write(m.tobytes()); p,gp=q,gq
w.stdin.close(); w.wait()

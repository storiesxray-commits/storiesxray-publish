"""60 fps for the real takes, three takes swapped, the framed photo swapped, the quiet room alive. patch69.py takes <ids|all> | room"""
import sys,os,glob,subprocess,math,cv2,numpy as np
sys.path[:0]=['/tmp/w69','/home/claude/repo/engine/flesh'];import smooth
W,H=1080,1920
def wr(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
if sys.argv[1]=='takes':
    import takes69 as K
    ids=[k for k in K.T] if sys.argv[2]=='all' else sys.argv[2].split(',')
    for k in ids:
        a,b=K.T[k][:2];n=int(round((b-a)*60))+2;fs=[f for _,_,f in K.base(k)];tr=None
        if k in K.PH and k in K.VO:
            t24=K.track(fs,K.PH[k][:2]);x=np.arange(n)*24/60;tr=np.stack([np.interp(x,np.arange(len(t24)),t24[:,q]) for q in(0,1)],1)
        w=wr(f'/tmp/w69/clips/{k}.mp4')
        for i,f in enumerate(smooth.resample(iter(fs),24,60,n)):w.stdin.write(K.fx(k,a+i/60,i,f,tr).tobytes())
        w.stdin.close();w.wait();print(k,flush=True)

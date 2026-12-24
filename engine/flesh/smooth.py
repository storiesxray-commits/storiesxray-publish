"""True in-between frames by two-way optical flow, so a 24/30 fps take plays as real 60 fps instead of repeated pictures.
python3 smooth.py in.mp4 out.mp4   (30 -> 60 fps, 1080x1920)"""
import sys,subprocess,os,numpy as np,cv2
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def _g(f): return cv2.cvtColor(cv2.resize(f,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
def flows(a,b):
    ga,gb=_g(a),_g(b); s=(a.shape[1],a.shape[0]); up=lambda q:cv2.resize(cv2.GaussianBlur(q,(0,0),1.5),s,interpolation=cv2.INTER_LINEAR)*2
    return up(D.calc(ga,gb,None)),up(D.calc(gb,ga,None))
_grid={}
def between(a,b,u,F=None):
    """picture at u (0..1) between a and b; where the two directions disagree (something is uncovered) it leans on the nearest frame"""
    if u<.02: return a
    if u>.98: return b
    f,k=F or flows(a,b); h,w=a.shape[:2]
    if (h,w) not in _grid: _grid[h,w]=[q.astype(np.float32) for q in np.meshgrid(np.arange(w),np.arange(h))]
    X,Y=_grid[h,w]; A=cv2.remap(a,X-f[...,0]*u,Y-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,X-k[...,0]*(1-u),Y-k[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    bad=cv2.absdiff(cv2.resize(A,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.resize(B,(w//4,h//4),interpolation=cv2.INTER_AREA)).max(2); m=cv2.resize(cv2.GaussianBlur(np.clip((bad.astype(np.float32)-22)/30,0,1),(0,0),2),(w,h))
    o=cv2.addWeighted(A,1-u,B,u,0)
    if m.max()<.02: return o
    n=cv2.addWeighted(a,1-u,b,u,0); m=m[...,None]; return (o*(1-m)+n*m).astype(np.uint8)
def resample(frames,src_fps,fps,n):
    """frames: generator at src_fps -> n frames at fps"""
    it=iter(frames); a=next(it,None); b=next(it,None); j=0; F=None
    for i in range(n):
        p=i*src_fps/fps
        while p>=j+1 and b is not None:
            a=b; b=next(it,None); j+=1; F=None
        if a is None: return
        u=p-j
        if b is None or u<.02: yield a.copy(); continue
        if F is None and u<=.98: F=flows(a,b)
        yield between(a,b,u,F).copy()
if __name__=='__main__':
    cv2.setNumThreads(1); src,dst=sys.argv[1:3]; W,H=1080,1920
    r=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def rd():
        while True:
            b=r.stdout.read(W*H*3)
            if len(b)<W*H*3: return
            yield np.frombuffer(b,np.uint8).reshape(H,W,3)
    n=2*int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',src]).decode().strip().strip(','))
    tmp=dst+'.tmp.mp4'; q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for f in resample(rd(),30,60,n): q.stdin.write(f.tobytes())
    q.stdin.close(); q.wait(); os.replace(tmp,dst); print(os.path.basename(dst),n,flush=True)

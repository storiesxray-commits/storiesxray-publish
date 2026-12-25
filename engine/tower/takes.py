# real takes -> 1080x1920, true 60 fps, held steady, one grade. python3 takes.py [ids]
import sys,cv2,numpy as np,subprocess,os,glob
sys.path.insert(0,'/home/claude/storiesxray-publish/engine/flesh'); import smooth
C='/tmp/cv/'; mt='mom-talks-about-christmas-decorations-x8mgsmyu7t'; ms='mom-and-sons-with-christmas-ornaments-2kk4qnkczt'
def ez(k): k=min(1,max(0,k)); return k*k*(3-2*k)
#  id: clip, in, dur, mode (table: 960 px on top of our table | full), x(k) of the crop, steady, lift, frames folder
T={'s01':(mt,2.50,2.62,'table',lambda k:396,0,1.10,1),'s03':(mt,.30,2.1,'full',lambda k:300,0,1.10,0),'s04':('mom-lifts-son-so-he-can-decorate-tree-83fsdo5fzg',4.5,4.1,'full',lambda k:190+820*ez((k-.06)/.82),0,1.12,0),
 's06':(mt,5.05,2.95,'full',lambda k:340,0,1.10,0),'s08':(ms,5.6,4.15,'full',lambda k:338-40*ez(k),0,1.10,0),'s13':(ms,0.,2.6,'table',lambda k:500,1,1.10,1),'s15':('mom-puts-santa-toy-on-christmas-tree-nqgpedv595',4.4,4.6,'full',lambda k:250-40*ez(k),0,1.10,0),
 's18':(ms,3.0,2.6,'table',lambda k:520,1,1.10,1),'s21':('mom-hugs-her-son-near-the-christmas-tree-aau6cs4eaa',2.4,2.65,'full',lambda k:340,.5,1.45,0),'s23':('boy-putting-a-star-on-the-christmas-tree-wobooaytgg',8.55,2.3,'full',lambda k:1114,0,1.12,1)}
def track(F):
    """camera path in source pixels: median motion of the corners that move together"""
    P=[np.zeros(2)];g0=cv2.cvtColor(F[0],6)
    for f in F[1:]:
        g=cv2.cvtColor(f,6);p=cv2.goodFeaturesToTrack(g0,400,.008,14);q,s,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(25,25));M,_=cv2.estimateAffinePartial2D(p[s==1],q[s==1],method=cv2.RANSAC,ransacReprojThreshold=1.2);P.append(P[-1]+(M[:,2]+(M[:,:2]-np.eye(2))@np.array([960,540]) if M is not None else 0));g0=g
    return np.array(P)
def grade(f,l):
    x=np.arange(256)/255.;y=1-(1-x)**l if l>1 else x;y=y+.045*np.sin(2*np.pi*(y-.5))*-1*-.5;o=np.clip(y,0,1)
    b,g,r=[(np.clip(o*m+a,0,1)*255).astype(np.uint8) for m,a in ((.93,.004),(.985,.0),(1.03,.0))];return cv2.LUT(f,np.dstack([b,g,r]))
def make(i):
    slug,t0,dur,mode,X,st,lift,seq=T[i];c=cv2.VideoCapture(f'{C}{slug}.mp4');fps=c.get(5);c.set(0,round(t0*fps));F=[]
    for _ in range(int(np.ceil(dur*fps))+2):
        ok,f=c.read()
        if not ok:break
        F.append(f)
    P=track(F) if T[i][5] else np.zeros((len(F),2)); 
    if st: # steady: hold the frame, or keep only the slow part of the drift
        sl=np.stack([np.polyval(np.polyfit(np.arange(len(P)),P[:,a],1 if st<1 else 0),np.arange(len(P))) for a in (0,1)],1);D=sl-P
    else: D=np.zeros_like(P)
    n=int(round(dur*60));W=750 if mode=='table' else 607.5;S=1080/W;pad=np.abs(D[:,1]).max();z=1+2*pad/1080+.004;print(i,'drift',np.ptp(P,0).round(1),'fix',np.abs(D).max(0).round(1),'zoom',round(z,3),flush=True)
    def warp(k,f):
        d=D[k];u=k/(len(F)-1);x=X(u);s=S*z;cx=x+W/2;M=np.array([[s,0,540-s*(cx-d[0])],[0,s,(1080*S)/2-s*(540-d[1])]],np.float32);H=1920 if mode=='full' else 1555
        o=cv2.warpAffine(f,M,(1080,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);b=cv2.GaussianBlur(o,(0,0),1.6);o=cv2.addWeighted(o,1.38,b,-.38,0);return grade(o,lift)
    G=(warp(k,f) for k,f in enumerate(F));os.makedirs(f'bg/{i}',exist_ok=True);q=None
    if not seq: q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 clips/{i}.mp4'.split(),stdin=subprocess.PIPE)
    for j,f in enumerate(smooth.resample(G,fps,60,n)):
        if f.shape[0]<1920: f=np.vstack([f,np.repeat(f[-1:],1920-f.shape[0],0)])
        if q:q.stdin.write(f.tobytes())
        else:cv2.imwrite(f'bg/{i}/{j:04d}.jpg',f,[1,95])
        if j in(0,n//2,n-1):cv2.imwrite(f'st/r_{i}_{j:03d}.jpg',f)
    if q:q.stdin.close();q.wait()
if __name__=='__main__':
    os.makedirs('clips',exist_ok=True)
    for i in sys.argv[1:] or T: make(i)

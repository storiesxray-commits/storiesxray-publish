# real takes -> 1080x1920, true 60 fps, held steady, one grade. python3 takes.py [ids]
import sys,cv2,numpy as np,subprocess,os,glob
sys.path.insert(0,'/home/claude/storiesxray-publish/engine/flesh'); import smooth
C='/tmp/cv/'; mt='mom-talks-about-christmas-decorations-x8mgsmyu7t'; ms='mom-and-sons-with-christmas-ornaments-2kk4qnkczt'
OY=470
def ez(k): k=min(1,max(0,k)); return k*k*(3-2*k)
#  id: clip, in, dur, mode (table: 960 px on top of our table | full), x(k) of the crop, steady, lift, frames folder
T={'s04h':('family-takes-a-selfie-near-christmas-tree-trqezma3de',9.3,4.15,'full',lambda k:985+20*k,0,1.10,1),'s01h':(mt,.08,2.65,'head',lambda k:120+62*ez((k-.45)/.55),0,1.10,1),'s06h':(mt,5.05,2.95,'head',lambda k:112+150*ez((k-.25)/.75),0,1.10,1),'s23h':(mt,2.60,2.32,'head',lambda k:120,0,1.10,1),'s01':(mt,2.50,2.62,'table',lambda k:396,0,1.10,1),'s03':(mt,.30,2.1,'full',lambda k:300,0,1.10,0),'s04':('mom-lifts-son-so-he-can-decorate-tree-83fsdo5fzg',4.5,4.1,'full',lambda k:190+820*ez((k-.06)/.82),0,1.12,0),
 's06':(mt,5.05,2.95,'full',lambda k:340,0,1.10,0),'s08':(ms,.13,4.15,'full',lambda k:338-40*ez(k),0,1.10,0),'s13':(ms,0.,2.6,'table',lambda k:535,1,1.10,1),'s15':('mom-puts-santa-toy-on-christmas-tree-nqgpedv595',.10,4.6,'full',lambda k:250-40*ez(k),0,1.10,0),
 's18':(ms,2.7,2.6,'table',lambda k:560,1,1.10,1),'s21':('happy-family-near-a-christmas-tree-7lgq7llamq',0.,2.65,'full',lambda k:1085,0,1.30,0),'s23':('boy-putting-a-star-on-the-christmas-tree-wobooaytgg',8.55,2.3,'full',lambda k:1114,0,1.12,1)}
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
    slug,t0,dur,mode,X,st,lift,seq=T[i];c=cv2.VideoCapture(f'{C}{slug}.mp4');fps=c.get(5);c.set(1,round(t0*fps));F=[]
    for _ in range(int(np.ceil(dur*fps))+2):
        ok,f=c.read()
        if not ok:break
        F.append(f)
    P=track(F) if T[i][5] else np.zeros((len(F),2)); 
    if st: # steady: hold the frame, or keep only the slow part of the drift
        sl=np.stack([np.polyval(np.polyfit(np.arange(len(P)),P[:,a],1 if st<1 else 0),np.arange(len(P))) for a in (0,1)],1);D=sl-P
    else: D=np.zeros_like(P)
    n=int(round(dur*60));W=607.5 if mode=='full' else 750;S=1080/W;pad=np.abs(D[:,1]).max();z=1+2*pad/1080+.004;print(i,'drift',np.ptp(P,0).round(1),'fix',np.abs(D).max(0).round(1),'zoom',round(z,3),flush=True)
    sx=[None,None]
    def warp(k,f):
        d=D[k];u=k/(len(F)-1);x=X(u);s=S*z;cx=x+W/2;M=np.array([[s,0,540-s*(cx-d[0])],[0,s,(1080*S)/2-s*(540-d[1])]],np.float32);H=1920 if mode=='full' else 1555
        if mode=='head': M[1,2]+=OY;H=1920
        o=cv2.warpAffine(f,M,(1080,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        if mode=='head': # the wall above the frame of the film: plain wall on the left, the red picture on the right, no smears
            row=cv2.GaussianBlur(o[OY+4:OY+5].astype(np.float32),(0,0),6)[0];red=(row[:,2]-row[:,0]>70)&(row[:,2]>130);xx=1080
            while xx>500 and red[xx-1]: xx-=1
            sx[0]=xx if sx[0] is None else sx[0]*.9+xx*.1;wl=np.median(o[OY+4:OY+60,:60].reshape(-1,3),0) if sx[1] is None else sx[1];sx[1]=wl;pk=row[-40:].mean(0);u=np.clip((np.arange(1080)-sx[0]+30)/14,0,1)[:,None]
            top=(wl*(1-u)+pk*u).astype(np.float32);g=np.linspace(1.05,1,OY+3)[:,None,None];n=cv2.GaussianBlur(np.random.default_rng(3).normal(0,5,(OY+3,1080,1)).astype(np.float32),(0,0),1.0)[...,None];T_=np.clip(top[None]*g+n,0,255);m=np.clip((OY+3-np.arange(OY+3))/40,0,1)[:,None,None];ed=np.repeat(o[OY+3:OY+4],OY+3,0).astype(np.float32);o[:OY+3]=(T_*m+ed*(1-m)).astype(np.uint8)
        b=cv2.GaussianBlur(o,(0,0),1.6);o=cv2.addWeighted(o,1.38,b,-.38,0);return grade(o,lift)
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

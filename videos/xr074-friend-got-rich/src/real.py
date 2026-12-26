# real takes for the film: crop, one grade, print on the shirt removed; s06 = his own X-ray under the mint line
import sys;A_=sys.argv[:];sys.argv=['x','none']
from scenes import *
def grade(f,friend=0):
    x=f.astype(np.float32)/255
    if friend: x=x**1.32*np.float32([.80,.88,.93])
    x=np.clip((x-.5)*1.06+.5+.012,0,1);g=x.mean(2,keepdims=True);return ((g+(x-g)*1.08).clip(0,1)*255).astype(np.uint8)
def out(n,gen):
    a,b=A[n];nf=int(round((b-a)*60))+2;os.makedirs('clips',exist_ok=True)
    q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 clips/{n}.mp4',shell=True,stdin=-1);S=[]
    for i in range(nf):
        f=gen(i/60,(b-a));q.stdin.write(f.tobytes())
        if i in (0,nf//2,nf-1):S.append(cv2.resize(f,(360,640)))
    q.stdin.close();q.wait();cv2.imwrite(f'rs_{n}.jpg',np.hstack(S));print(n,nf,flush=True)
def rs(p,a,n):
    c=cv2.VideoCapture(p);F=[]
    for i in range(a+n):
        ok,f=c.read()
        if not ok:break
        if i>=a:F.append(f)
    return F
def crop(f,cx,cy,w):
    h=w*16/9;M=np.float32([[1080/w,0,-(cx-w/2)*1080/w],[0,1080/w,-(cy-h/2)*1080/w]]);g=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);bl=cv2.GaussianBlur(g,(0,0),2.4);return cv2.addWeighted(g,1.45,bl,-.45,0)
def at(F,u):
    u=min(max(u,0),len(F)-1.001);i=int(u);k=u-i;return F[i] if k<.02 else cv2.addWeighted(F[i],1-k,F[i+1],k,0)
W_=A_[1:] or ['s02','s03','s11','s15','s18','s06']
for n in W_:
    if n=='s02': F=rs('f_smile.mp4',42,62);out(n,lambda t,d:grade(crop(at(F,t*60),694-4*t,(430-8*t)*8/9+1,430-8*t),1))
    if n=='s18': F=rs('f_smile2.mp4',62,140);out(n,lambda t,d:grade(crop(at(F,t*60),700+4*t,(430-6*t)*8/9+1,430-6*t),1))
    if n=='s03': F=[shirt(f,(765,695,850,775)) if i>50 else f for i,f in enumerate(rs('w_raise.mp4',42,90))];out(n,lambda t,d:grade(crop(at(F,t*60),lerp([845],[735],sm(0,1.2,t))[0],540,606)))
    if n=='s11': F=[shirt(f,(690,640,900,860)) for f in rs('w_drink.mp4',20,236)];out(n,lambda t,d:grade(crop(at(F,t*60),668-6*t,540-0*t,606-8*t)))
    if n=='s15': F=[shirt(f,(690,640,900,860)) for f in rs('w_down.mp4',26,180)];out(n,lambda t,d:grade(crop(at(F,t*60*(178/ (d*60))),lerp([735],[690],sm(0,1.8,t))[0],520-14*t/d*1.5,604-70*sm(.6,d,t))))
    F=None
    if n=='s06':
        F=sit();bone,brain=H[1];g0=cv2.cvtColor(F[0],6);m=np.zeros_like(g0);cv2.ellipse(m,(680,265),(150,215),0,0,360,255,-1);T=[np.eye(3)]
        for f in F[1:]:
            g=cv2.cvtColor(f,6);mm=cv2.warpAffine(m,T[-1][:2].astype(np.float32),(1920,1080));p=cv2.goodFeaturesToTrack(g0,300,.006,8,mask=mm);q,st,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(31,31));M,_=cv2.estimateAffinePartial2D(p[st==1],q[st==1],ransacReprojThreshold=1.5);T.append(np.vstack([M,[0,0,1]])@T[-1]);g0=g
        T=np.array(T)
        for a in range(2):
            for b in range(3):T[:,a,b]=cv2.GaussianBlur(T[:,a,b].reshape(-1,1),(1,25),0,borderType=cv2.BORDER_REPLICATE).ravel()
        k=.575;r_=np.deg2rad(5);B0=np.array([[k*np.cos(r_),-k*np.sin(r_),0],[k*np.sin(r_),k*np.cos(r_),0],[0,0,1]]);c0=B0@np.array([470,500,1]);B0[0,2]=683-c0[0];B0[1,2]=272-c0[1]
        Y=np.arange(1920,dtype=np.float32)[:,None,None]
        def gen(t,d):
            u=min(t*60*.80,len(F)-1);cx,cy,w_=694,(lerp([560],[430],sm(0,d,t))[0]*8/9+2),lerp([560],[430],sm(0,d,t))[0];f=grade(crop(at(F,u),cx,cy,w_));s=1080/w_;h=w_*16/9
            K=np.array([[s,0,-(cx-w_/2)*s],[0,s,-(cy-h/2)*s],[0,0,1]]);M=(K@T[int(u)]@B0)[:2].astype(np.float32)
            v=bone*.78+brain*1.05;ey=.8+.2*np.sin(t*4);v=cv2.warpAffine(v,M,(1080,1920),flags=cv2.INTER_LINEAR);gl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(v-.35,0),(270,480)),(0,0),7),(1080,1920));v=1-np.exp(-(v+gl*.6)*1.5)
            r=f.astype(np.float32)/255;grey=r.mean(2,keepdims=True)*np.float32([.62,.56,.42]);un=grey*.50+r*.10;x=1-(1-un)*(1-np.clip(v,0,1)**.85)
            ly=1990-2060*sm(.25,1.75,t);kk=np.clip((Y-ly)/3+.5,0,1);o=r*(1-kk)+x*kk;D=np.abs(Y-ly);o=o+np.exp(-(D/2.6)**2)*np.float32([.86,.95,.60])+np.exp(-D/26)*np.float32([.30,.34,.20])*.6
            return np.uint8(np.clip(o,0,1)*255)
        out(n,gen)

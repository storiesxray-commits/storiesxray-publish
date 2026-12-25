# s01: half of her surprise is seen from inside. The skull and brain (engine/head) follow her 3D face; the mint line stands across her face on frame 0 and leaves to the left
import numpy as np,cv2,subprocess,os,sys
from scipy.spatial.transform import Rotation as Ro
A=np.load('lock.npy');w,h=540,960;S=.5;DD=7.;PIV=np.array([0,-.05,.0])
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
def fr(i,kb,ks):
    y,x,z,ls,tx,ty=A[i][:6];R=Ro.from_euler('yxz',[y,x,z]).as_matrix();s=np.exp(ls);c=PIV+R.T@np.array([0,0,DD]);u=R.T@np.array([0,1.,0]);p=s*R@PIV+np.array([tx,ty,0]);px,py=p[0],-p[1];vh=1920.
    f=np.zeros(32,np.float32);f[:21]=[0,*c,*PIV,*u,2*np.arctan(vh/2/s/DD),kb,ks,1.,0,0,0,0,0,(540-px)/(vh/2),(960-py)/(vh/2)];return f.tobytes()
only=[int(a) for a in sys.argv[1:]];LAST=84;I=only or list(range(0,LAST+1,2))
p=subprocess.Popen(['./head',str(w),str(h)],stdin=-1,stdout=-1,stderr=subprocess.DEVNULL,env={**os.environ,'HEADCACHE':'hc.bin'});X={}
def get(i):
    o=[]
    for kb,ks in((.62,0.),(0.,3.2)):
        p.stdin.write(fr(i,kb,ks));p.stdin.flush();o.append(np.frombuffer(p.stdout.read(16*w*h),np.float32).reshape(h,w,4)[...,:3].copy())
    return o
yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
def comp(i,bone,brain):
    t=i/60;y,x_,z,ls,tx,ty=A[i][:6];s=np.exp(ls);R=Ro.from_euler('yxz',[y,x_,z]).as_matrix();P=lambda q:(lambda v:((v[0]+tx)*S,-(v[1]+ty)*S))(s*R@np.array(q,float))
    a=1-sm(.80,.95,t);bl=lambda q,r,k:k*np.exp(-(((xx-P(q)[0])**2+(yy-P(q)[1])**2)/(r*s*S)**2))
    act=((a*(bl((0,.45,-.9),.42,1.)+bl((0,.15,-.45),.33,.8))+(1-a)*(bl((0,.6,.1),.40,1.)+bl((0,.75,-.5),.3,.7))))[...,None]
    v=bone*1.7+brain*(.62+act*1.7)+brain**1.5*act*np.float32([1.2,2.4,3.6])*.6;v=cv2.resize(v,(1080,1920),interpolation=cv2.INTER_CUBIC);v=np.maximum(v,0)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(v-.35,0),(270,480)),(0,0),7),(1080,1920));v=1-np.exp(-(v+g*.6)*1.5)
    r=cv2.imread(f'bg/s01r/{i:04d}.jpg').astype(np.float32)/255;grey=r.mean(2,keepdims=True)*np.float32([.62,.56,.42]);u=grey*.42+r*.08;o=1-(1-u)*(1-np.clip(v,0,1)**.85)
    ex,_=P((.12,.0,.62));lx=ex*2+175-14*t-1300*sm(.32,1.42,t);X_=np.arange(1080,dtype=np.float32)[None,:,None];k=np.clip((lx-X_)/3+.5,0,1);o=r*(1-k)+o*k;d=np.abs(X_-lx);o+=np.exp(-(d/2.6)**2)*np.float32([.86,.95,.60])+np.exp(-d/26)*np.float32([.18,.21,.12])
    return np.uint8(np.clip(o,0,1)*255)
if not os.path.exists('bg/s01r'): os.system('cp -r bg/s01 bg/s01r')
for i in I: X[i]=get(i)
for i in (only or range(LAST+1)):
    if i in X: b=X[i]
    else: b=[(X[i-1][k]+X[i+1][k])/2 for k in (0,1)]
    cv2.imwrite(f'st/o_{i:03d}.jpg' if only else f'bg/s01/{i:04d}.jpg',comp(i,*b),[1,95])

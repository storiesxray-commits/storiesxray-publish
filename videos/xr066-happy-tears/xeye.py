"""xr066 V3: inside the smile. The X-ray skull of engine/head is locked to the real 3D face of the mother (face landmarks), then the camera flies into the tear gland.
python xeye.py <work> <out dir> [--stills t,..] [--h 1024]    frames 12.7-19.55 s, 30 fps, linear float light -> PNG (premultiplied over black)"""
import sys,os,json,subprocess,numpy as np,cv2
W0,OD=sys.argv[1:3]; h=int(sys.argv[sys.argv.index('--h')+1]) if '--h' in sys.argv else 1024; w=h*9//16; T0,T1=12.7,19.55
sm=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1)); sg=lambda a,b,t:(lambda u:float(u**3*(6*u*u-15*u+10)))(np.clip((t-a)/(b-a),0,1))
L=np.array(json.load(open(f'{W0}/lm.json'))['1.0'])
M={468:(-.325,0,.625),473:(.325,0,.625),1:(0,-.26,.90),152:(0,-1.03,.60),10:(0,.66,.66),33:(-.50,-.01,.50),263:(.50,-.01,.50),61:(-.23,-.585,.66),291:(.23,-.585,.66),234:(-.76,-.18,-.02),454:(.76,-.18,-.02)}
A=np.array([M[k] for k in M],float); B=np.array([L[k] for k in M]); B=B*[1,-1,-1]; wt=np.array([4,4,1.5,2.5,1.,2,2,1.5,1.5,.6,.6]); wt/=wt.sum()
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
K2={468:(-.325,0,.625,3),473:(.325,0,.625,3),168:(0,.05,.72,3),6:(0,-.03,.76,2),1:(0,-.27,.86,1),152:(0,-1.05,.58,3),61:(-.22,-.585,.64,1.5),291:(.22,-.585,.64,1.5),10:(0,.66,.62,1),234:(-.78,-.16,-.02,1),454:(.78,-.16,-.02,1),14:(0,-.63,.70,1.5)}   # landmark -> point of the skull model, weight
Q=np.array([K2[k] for k in K2]); C=np.array([[L[k][0],-L[k][1]] for k in K2])
def res(v): return (((np.exp(v[3])*(Ro.from_euler('yxz',v[:3]).as_matrix()@Q[:,:3].T).T)[:,:2]+v[4:6]-C)*Q[:,3:]**.5).ravel()
fitv=least_squares(res,[.3,0,0,np.log(165.),880,-280],loss='soft_l1',f_scale=6).x; R=Ro.from_euler('yxz',fitv[:3]).as_matrix(); sc=np.exp(fitv[3]); tr=np.array([fitv[4],fitv[5],0.]); A=Q[:,:3]; B=np.c_[C,0*C[:,:1]]
if __name__=='__main__': print('scale',round(sc,1),'px  residual',np.abs((sc*(R@A.T).T+tr-B)[:,:2]).mean(0).round(1),'yaw pitch roll',np.degrees(fitv[:3]).round())
DIST=7.0; PIV=np.array([0,-.05,.55])
def photo(t): k=sg(12.75,14.75,t); return 820+62*k,430-172*k,1.12+1.30*k                    # the same crop the real picture uses
def locked(t):
    cx,cy,z=photo(t); vh=1080/z; cy=min(max(cy,vh/2),1080-vh/2); cam=PIV+R.T@np.array([0,0,DIST]); up=R.T@np.array([0,1.,0]); p=sc*R@PIV+tr; px,py=p[0],-p[1]; fv=2*np.arctan(vh/2/sc/DIST); return cam,PIV,up,fv,(cx-px)/(vh/2),(cy-py)/(vh/2)
G=np.array([.430,.115,.500])
def cam(t):                                                          # in through her eye, round the gland, and back out to her face
    c,a,u,fv,sx,sy=locked(min(t,14.9)); k=sg(14.55,16.75,t)*(1-sg(17.75,19.15,t)); m=sg(14.5,16.0,t)*(1-sg(18.1,19.15,t))
    if k<=0: return c,a,u,fv,sx,sy
    dirn=R.T@np.array([0,0,1.]); az=.36+.10*(t-16.7)*sm(15.8,17,t); d1=np.array([np.sin(az)*.95,.30,np.cos(az)]); d1/=np.linalg.norm(d1); d=dirn*(1-k)+d1*k; d/=np.linalg.norm(d)
    r=np.exp(np.log(DIST)*(1-k)+np.log(.62-.10*sm(16.7,18.2,t))*k); f=np.exp(np.log(fv)*(1-k)+np.log(.72)*k); return a*(1-m)+G*m+d*r,a*(1-m)+G*m,u*(1-k)+np.array([0,1.,0])*k,f,sx*(1-k),sy*(1-k)
back=lambda t:1-sm(14.7,15.8,t)*(1-sm(18.45,19.15,t))              # how much of the real picture is there
def frame(t):
    c,a,u,fv,sx,sy=cam(t); f=np.zeros(32,np.float32); mac=sm(15.3,16.6,t)*(1-sm(18.1,18.9,t)); f[:21]=[t,*c,*a,*u,fv,(.62+.20*sm(14.6,15.4,t)*(1-sm(18.4,19,t))-.14*sm(18.4,19.1,t))*(1-.55*mac),1.15*(1-.6*mac),1.+.0*mac,.55+.45*sm(15.4,16.4,t),sm(14.05,15.0,t),sm(15.10,16.05,t),.10+.95*sm(16.15,16.75,t),sm(16.9,17.4,t),sx,sy]; return f.tobytes()
def tone(a):
    a=a[...,:3].astype(np.float32); s=h/1024; b=cv2.GaussianBlur(np.maximum(a-.55,0),(0,0),7*s)*.45+cv2.GaussianBlur(np.maximum(a-.55,0),(0,0),26*s)*.30; return np.uint8(255*np.clip(1-np.exp(-(a+b)*1.35),0,1)**(1/1.18))
def run(T,cb):
    p=subprocess.Popen([W0+'/head',str(w),str(h)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,'HEADCACHE':W0+'/hc.bin'}); 
    for i,t in enumerate(T):
        p.stdin.write(frame(t)); p.stdin.flush(); b=p.stdout.read(16*w*h); cb(i,t,tone(np.frombuffer(b,np.float32).reshape(h,w,4)))
    p.stdin.close()
if __name__=='__main__':
    os.makedirs(OD,exist_ok=True)
    if '--stills' in sys.argv: run([float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')],lambda i,t,g:cv2.imwrite(f'{OD}/s_{t:06.2f}.png',g))
    else:
        T=[(382+i)/30 for i in range(205)]; run([t for i,t in enumerate(T) if not os.path.exists(f'{OD}/{382+i:05d}.png')],lambda i,t,g:cv2.imwrite(f'{OD}/{round(t*30):05d}.png',g))

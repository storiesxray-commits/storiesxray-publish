"""Feeds sea.c. One place for camera, hearts, tears and rings; every shot is a function of time.  T = wave clock (stops when the world is paused)."""
import numpy as np,cv2,subprocess
rng=np.random.default_rng(12)
class Sea:
    def __init__(s,binp,wood,face,W=1080,H=1920,AA=2):
        w=cv2.resize(cv2.imread(wood),(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]; s.p=subprocess.Popen([binp,str(W),str(H),str(AA)],stdin=subprocess.PIPE,stdout=subprocess.PIPE); s.p.stdin.write(w.tobytes()); s.p.stdin.write(cv2.imread(face,-1).tobytes()); s.W,s.H=W,H
        n=6; s.h0=np.zeros((n,8),np.float32); x=[];
        while len(x)<n:                                               # hearts drift on the water, never on top of each other
            z=.62+1.25*rng.random()**1.0; p=(rng.uniform(-.40,.40)*z*1.02,z)
            if all(np.hypot(p[0]-q[0],p[1]-q[1])> .30 for q in x): x.append(p)
        s.h0[:,:2]=x; s.h0[:,2]=rng.uniform(.040,.056,n); s.h0[:,3]=rng.uniform(0,6.28,n); s.h0[:,4]=rng.uniform(.8,1.1,n); s.h0[:,5]=rng.uniform(.4,1.6,n); s.v=rng.normal(size=(n,3))*[.010,.007,.10]
    def frame(s,plate_bgr,matte,t,cam,light=1.,amp=1.,yh=520,h=.50,ybase=925,tears=(),rings=(),caus=1.,ex=1.35,nh=6,balloon=(0,0,0,0),falls=(0,0,1),latex=(.93,.60,.09)):
        sc,cx,oy,roll=cam; H=s.h0[:nh].copy(); H[:,0]+=s.v[:nh,0]*t+.004*np.sin(t*1.3+np.arange(nh)); H[:,1]+=s.v[:nh,1]*t; H[:,3]+=s.v[:nh,2]*t
        P=np.zeros(40,np.float32); P[:15]=[t,amp,yh,h,ybase,light,sc,cx,oy,roll,nh,len(tears),len(rings),caus,ex]; P[15:19]=balloon; P[19:22]=falls; P[22:25]=latex; w=s.p.stdin
        w.write(P.tobytes()); w.write(H.astype(np.float32).tobytes()); w.write(np.array(tears,np.float32).reshape(-1,5).tobytes()); w.write(np.array(rings,np.float32).reshape(-1,4).tobytes()); w.write(plate_bgr[...,::-1].tobytes()); w.write(matte.tobytes()); w.flush()
        return np.frombuffer(s.p.stdout.read(s.W*s.H*3),np.uint8).reshape(s.H,s.W,3)[...,::-1]

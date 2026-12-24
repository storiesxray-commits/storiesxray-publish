"""mint looks for real takes: a person seen through (from the real picture) and the lines of a real place"""
import cv2,numpy as np
MINT=np.array([219,232,134],'f4')   # BGR of #86E8DB
W,H=1080,1920
def ramp(v):
    """0..1 density -> mint light (melts to white at the top)"""
    v=np.clip(v,0,1.6)[...,None];return MINT*np.minimum(v,1)+(255-MINT)*np.clip(v-.85,0,1)*.9
def ghost(f,m):
    """light of a body: outline, folds, face. f BGR u8, m 0..1 full size -> float light layer"""
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);s=cv2.bilateralFilter(g,9,30,7);gx,gy=cv2.Sobel(s,cv2.CV_32F,1,0),cv2.Sobel(s,cv2.CV_32F,0,1);e=cv2.GaussianBlur(cv2.magnitude(gx,gy),(0,0),1.3)/150
    b=(m>.5).astype('f4');d=cv2.distanceTransform((b*255).astype(np.uint8),cv2.DIST_L2,3);rim=np.exp(-d/7.)*b+.45*np.exp(-d/46.)*b;inner=(1-g/255.)*.16+.07
    v=rim*.95+(np.clip(e,0,.9)*.62+inner)*m;return ramp(v)
def lines(f,k=1.,lo=.10):
    """structure of a real place as thin light"""
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);g=cv2.createCLAHE(3.,(8,8)).apply(g);s=cv2.bilateralFilter(g,11,45,9);s=cv2.GaussianBlur(s,(0,0),1.6);gx,gy=cv2.Scharr(s,cv2.CV_32F,1,0),cv2.Scharr(s,cv2.CV_32F,0,1);mag=cv2.magnitude(gx,gy)/1500
    ang=np.round(np.arctan2(gy,gx)/(np.pi/4)).astype(int)%4;out=np.zeros_like(mag)
    for a,(dx,dy) in enumerate(((1,0),(1,1),(0,1),(-1,1))):
        M1=np.float32([[1,0,dx],[0,1,dy]]);M2=np.float32([[1,0,-dx],[0,1,-dy]]);p,q=cv2.warpAffine(mag,M1,(W,H)),cv2.warpAffine(mag,M2,(W,H));out=np.where((ang==a)&(mag>=p)&(mag>=q)&(mag>lo),mag,out)
    n,lb,st,_=cv2.connectedComponentsWithStats((out>0).astype(np.uint8),connectivity=8);L=np.maximum(st[:,2],st[:,3]);keep=np.clip((L-60)/80,0,1);keep[0]=0;out=np.minimum(out*2.2,1)*keep[lb]
    t=cv2.dilate(out.astype('f4'),np.ones((2,2)));return ramp((cv2.GaussianBlur(t,(0,0),1.2)*1.7+cv2.GaussianBlur(t,(0,0),9)*1.1)*k)
def rd(p,gray=False):
    c=cv2.VideoCapture(p);o=[]
    while True:
        k,f=c.read()
        if not k:return o
        o.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) if gray else f)
def bgmove(a,b,ma,mb):
    """how the place moved from frame a to frame b (similarity), people left out"""
    s=.5;A,B=[cv2.cvtColor(cv2.resize(x,None,fx=s,fy=s),cv2.COLOR_BGR2GRAY) for x in(a,b)];f=lambda m:255-cv2.dilate((cv2.resize(m,(540,960))>.25).astype(np.uint8)*255,np.ones((15,15)))
    o=cv2.ORB_create(3000,fastThreshold=8);ka,da=o.detectAndCompute(A,f(ma));kb,db=o.detectAndCompute(B,f(mb))
    if da is None or db is None:return None
    M=sorted(cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(da,db),key=lambda x:x.distance)[:400]
    if len(M)<12:return None
    T,_=cv2.estimateAffinePartial2D(np.float32([kb[x.trainIdx].pt for x in M]),np.float32([ka[x.queryIdx].pt for x in M]),ransacReprojThreshold=3)
    if T is not None:T[:,2]/=s
    return T

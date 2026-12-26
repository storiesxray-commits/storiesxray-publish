"""The face the daughter drew on the balloon: marker on latex, hand wobble, uneven ink. 1024x1024 RGBA (premultiplied later). python face.py out.png"""
import sys,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as G
S=2048; r=np.random.default_rng(8); ink=np.zeros((S,S),np.float32); col=np.zeros((S,S,3),np.float32)
def stroke(P,w,c,a=.93):
    P=np.array(P,float); n=max(60,int(np.hypot(*np.diff(P,axis=0).T).sum()/5)); s=np.linspace(0,1,len(P)); u=np.linspace(0,1,n)
    from scipy.interpolate import CubicSpline
    Q=CubicSpline(s,P)(u) if len(P)>2 else np.stack([np.interp(u,s,P[:,i]) for i in(0,1)],1)
    Q=Q+G(r.normal(size=(n,2))*22,14,axis=0,mode='nearest'); W=w*(1+.16*G(r.normal(size=n)*3,18,mode='nearest')); m=np.zeros((S,S),np.uint8)
    for i in range(n-1): cv2.line(m,tuple(np.int32(Q[i]*16)),tuple(np.int32(Q[i+1]*16)),255,max(2,int(W[i])),cv2.LINE_AA,4)
    m=m.astype(np.float32)/255*a; e=cv2.GaussianBlur(m,(0,0),5); m=m*(.86+.14*(1-np.clip(e*1.2-.2,0,1)))
    global ink,col; col=col*(1-m[...,None])+np.float32(c)*m[...,None]; ink=np.maximum(ink,m)
def fill(P,c,a):
    m=np.zeros((S,S),np.uint8); cv2.fillPoly(m,[np.int32(np.array(P)*16)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255; y,x=np.mgrid[0:S,0:S]; m=m*a
    global ink,col; col=col*(1-m[...,None])+np.float32(c)*m[...,None]; ink=np.maximum(ink,m)
BR=(22,22,30); DK=(22,22,30); RD=(40,24,196); PK=(120,96,236)                     # BGR
arc=lambda cx,cy,rx,ry,a,b,n=24:[(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.linspace(np.radians(a),np.radians(b),n)]
# eyes that laugh: two arches; the water comes out of them
for sd in(-1,1):
    stroke(arc(1024+sd*290,930,175,165,196,344),62,DK,.98)
    for q in(-1,0,1): stroke([(1024+sd*290+q*105+sd*20,815-(q==0)*32),(1024+sd*290+q*140+sd*42,745-(q==0)*40)],20,DK)
    
# the smile
M=arc(1024,1150,430,440,8,172,40); fill([(1024-432,1155)]+M[::-1]+[(1024+432,1155)],(30,18,132),.97); fill([(640,1160),(1408,1160),(1370,1262),(678,1262)],(240,242,246),.98); stroke(M,46,DK,.98); stroke([(570,1140),(1024,1172),(1478,1140)],46,DK,.98); fill(arc(1024,1500,180,72,0,360,40),PK,.92)
o=np.dstack([np.clip(col/np.maximum(ink[...,None],1e-3),0,255),ink*255]).astype(np.uint8); cv2.imwrite(sys.argv[1],cv2.resize(o,(1024,1024),interpolation=cv2.INTER_AREA))

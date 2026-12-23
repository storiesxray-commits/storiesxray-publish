import numpy as np, cv2, OpenEXR, math
cv2.setNumThreads(2)
def load(p):
    f=OpenEXR.File(p+'.exr'); d={}
    for q in f.parts: d[q.name().split('.')[-1]]=list(q.channels.values())[0].pixels
    c=d['Combined'][...,:3].astype(np.float32); z=d['Depth'].astype(np.float32); return np.ascontiguousarray(np.nan_to_num(np.clip(c,0,60))),np.minimum(z,1e5).copy()
class Plate:
    def __init__(s,path,lens,W=1920,H=1080,over=1.0,sensor=36.):
        s.c,s.z=load(path) if isinstance(path,str) else path; h,w=s.z.shape; s.f=lens/sensor*w; s.w,s.h=w,h; s.W,s.H=W,H
        # soften depth steps outward so edges keep their foreground
        s.zz=cv2.erode(s.z,np.ones((3,3)))
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s.X=(xx+.5)/W-.5; s.Y=((yy+.5)/H-.5)*(H/W)
    def view(s,T=(0,0,0),zoom=1.,pan=(0,0),roll=0.,it=7):
        """camera offset T metres (right, up, forward); returns linear colour + depth"""
        X=s.X/zoom+pan[0]; Y=s.Y/zoom+pan[1]
        if roll: c_,s_=math.cos(roll),math.sin(roll); X,Y=X*c_-Y*s_,X*s_+Y*c_
        fx=s.f/s.w; rx=X/fx; ry=Y/fx; tx,ty,tz=T[0],-T[1],T[2]
        u=X.copy(); v=Y.copy()
        if any(T):
            Z=np.full_like(X,1e5)
            for i in range(it):
                mu=(u+.5)*s.w-.5; mv=v*s.w+s.h/2-.5; zs=cv2.remap(s.zz,mu.astype(np.float32),mv.astype(np.float32),cv2.INTER_NEAREST if i<it-1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                Z=np.maximum(zs-tz,.05); u=(rx*Z+tx)/(Z+tz)*fx; v=(ry*Z+ty)/(Z+tz)*fx
        mu=((u+.5)*s.w-.5).astype(np.float32); mv=(v*s.w+s.h/2-.5).astype(np.float32)
        return cv2.remap(s.c,mu,mv,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0),cv2.remap(s.z,mu,mv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_rng=np.random.RandomState(3)
_N=[cv2.resize(_rng.rand(2**k,2**k).astype(np.float32),(1024,1024),interpolation=cv2.INTER_CUBIC) for k in(3,4,5,6,7)]
NT=sum(n*.5**i for i,n in enumerate(_N)); NT=(NT-NT.min())/(NT.max()-NT.min())
def noise(W,H,sx,ox,oy,sy=None):
    sy=sy or sx; m=np.float32([[sx*1024/W,0,ox%2.*1024],[0,sy*1024/W,oy%2.*1024]]); return cv2.warpAffine(NT,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
def fog(c,z,D,col,t=0,amt=1.,wisp=.5,ground=None,start=0,sky=None):
    H,W=z.shape; f=1-np.exp(-np.maximum(z-start,0)/D); n=.6*noise(W,H,.55,t*.012,.1,1.6)+.4*noise(W,H,1.4,-t*.02+.3,.5,3.2); f=f*(1-wisp+wisp*2*n)
    if ground is not None: y=np.linspace(0,1,H,dtype=np.float32)[:,None]; g=np.exp(-((y-ground[0])/ground[1])**2); f=np.maximum(f*(.25+.75*g),0) if sky is None else np.where(z>9e4,f*g*sky,f)
    f=np.clip(f*amt,0,1)[...,None]; return c*(1-f)+np.float32(col)*f
def bloom(c,th=1.,amt=.25,wide=1.,tint=(1,1,1)):
    b=np.maximum(c-th,0); b=b/(1+b*.12); acc=0; h,w=c.shape[:2]; q=cv2.resize(b,(w//2,h//2),interpolation=cv2.INTER_AREA)
    for k in range(5):
        g=cv2.GaussianBlur(q,(0,0),2.2*wide); acc=acc+cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR)*(.85**k); q=cv2.resize(q,(max(2,q.shape[1]//2),max(2,q.shape[0]//2)),interpolation=cv2.INTER_AREA)
    return c+acc*amt*np.float32(tint)
_v={}
def finish(c,exp=1.,con=1.12,sat=1.05,vig=.42,shadow=(1,1,1),high=(1,1,1),grain=.018,seed=0,black=.0):
    x=c*exp; H,W=x.shape[:2]
    # filmic curve with highlights rolling to white
    l=x@np.float32([.2126,.7152,.0722]); pk=x.max(-1); des=np.clip((pk-1.2)/9,0,.75)[...,None]; x=x*(1-des)+l[...,None]*des*1.25
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2)
    x=np.clip((x-.42)*con+.42,0,1); l=(x@np.float32([.3,.59,.11]))[...,None]; x=l+(x-l)*sat; x=x*(np.float32(shadow)*(1-l)+np.float32(high)*l)
    if (H,W) not in _v: yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _v[H,W]=(((xx/W-.5)/.72)**2+((yy/H-.5)/.62)**2)
    x=x*(1-vig*np.clip(_v[H,W],0,1.2)[...,None]**1.3)+black
    r=np.random.RandomState(seed); g=cv2.GaussianBlur(r.randn(H//2,W//2).astype(np.float32),(0,0),.6); x=x+cv2.resize(g,(W,H))[...,None]*grain*(1-.6*l)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def sprites(c,pts,rad,col,z=None,depth=None):
    """additive soft discs: pts (n,2) px, rad px, col (n,3)"""
    H,W=c.shape[:2]
    for i,(x,y) in enumerate(pts):
        r=rad[i]; R=int(r*2.5+2); x0,y0=int(x)-R,int(y)-R
        if x0<0 or y0<0 or x0+2*R>=W or y0+2*R>=H: continue
        if depth is not None and z is not None and z[int(y),int(x)]<depth[i]: continue
        g=np.arange(2*R,dtype=np.float32); k=np.exp(-((g-R-(x%1))**2)/(r*r)); k2=np.exp(-((g-R-(y%1))**2)/(r*r)); c[y0:y0+2*R,x0:x0+2*R]+=(k2[:,None]*k[None])[...,None]*col[i]
    return c
def save(p,x): cv2.imwrite(p,x[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
import ctypes
_lib=ctypes.CDLL('/tmp/b/fin.so'); _fp=np.ctypeslib.ndpointer(np.float32,flags='C'); _lib.fin.argtypes=[_fp,_fp,_fp,np.ctypeslib.ndpointer(np.uint8,flags='C'),ctypes.c_int,_fp]; finish_py=finish; _vg={}; _gn=[]
def finish(c,exp=1.,con=1.12,sat=1.05,vig=.42,shadow=(1,1,1),high=(1,1,1),grain=.018,seed=0,black=.0):
    c=np.ascontiguousarray(c,np.float32); H,W=c.shape[:2]
    if (H,W) not in _vg: yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _vg[H,W]=np.ascontiguousarray(np.clip(((xx/W-.5)/.72)**2+((yy/H-.5)/.62)**2,0,1.2)**1.3,np.float32)
    if not _gn:
        for s in range(16): _gn.append(np.ascontiguousarray(cv2.resize(cv2.GaussianBlur(np.random.RandomState(s).randn(H//2,W//2).astype(np.float32),(0,0),.6),(W,H))))
    r=np.random.RandomState(seed); g=_gn[r.randint(16)]; g=np.ascontiguousarray(np.roll(g,int(r.randint(H)),0)); o=np.empty((H,W,3),np.uint8); _lib.fin(c,g,_vg[H,W],o,H*W,np.float32([exp,con,sat,vig,*shadow,*high,grain,black])); return o

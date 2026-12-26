"""xr076 renderer wrapper: scene() -> linear RGBA float; film() = look of the film (bloom, tone, uint8 BGR)."""
import ctypes, os, subprocess, numpy as np, cv2
D=os.path.dirname(os.path.abspath(__file__)); SO="/tmp/ring.so"
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(f"{D}/ring.c"): subprocess.run(["gcc","-O3","-march=native","-ffast-math","-fopenmp","-shared","-fPIC","-o",SO,f"{D}/ring.c","-lm"],check=True)
L=ctypes.CDLL(SO); FP=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(FP)
def scene(w,h,sc,cam,p,spp=2):
    c=np.zeros(20,np.float32); c[:len(cam)]=cam; q=np.zeros(32,np.float32); q[:len(p)]=p; o=np.zeros((h,w,4),np.float32); L.render(P(o),w,h,sc,P(c),P(q),spp); return o
def look(pos,aim,fov,roll=0,sx=0,sy=0): return [0,*pos,*aim,fov,roll,sx,sy]
LUT=None
def tone(x): x=np.maximum(x,0); x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
def bloom(rgb,k=.30,th=.75):
    h,w=rgb.shape[:2]; s=cv2.resize(np.maximum(rgb-th,0),(w//4,h//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),w/4/60)+.6*cv2.GaussianBlur(s,(0,0),w/4/18); return rgb+k*cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR)
def film(o,vig=.35):
    rgb=bloom(o[...,:3]); h,w=rgb.shape[:2]; global LUT
    if LUT is None or LUT.shape[:2]!=(h,w): y,x=np.mgrid[0:h,0:w].astype(np.float32); LUT=np.clip(((x/w-.5)**2*1.3+(y/h-.5)**2)*2,0,1)[...,None]
    return (tone(rgb*1.15*(1-vig*LUT))*255+.5).astype(np.uint8)[...,::-1]

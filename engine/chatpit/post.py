import numpy as np, cv2, sys, glob
def grade(f,W):
    H=W*16//9; x=np.fromfile(f,np.float32).reshape(H,W,3)
    q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(q-.55,0)
    k=W/1080; g=.30*cv2.GaussianBlur(b,(0,0),6*k)+.22*cv2.GaussianBlur(b,(0,0),20*k)+.16*cv2.GaussianBlur(b,(0,0),55*k)
    x=x+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    x=np.maximum(x-.006,0)*1.50; x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2); x=x+.30*(x*x*(3-2*x)-x)*1.6
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=((xx/W-.5)/.75)**2+((yy/H-.47)/.72)**2; x=x*(1-.42*np.clip(r-.18,0,1))[...,None]
    n=np.random.default_rng(abs(hash(f))%2**32).normal(0,.0105,(H,W,1)).astype(np.float32); x=x+n*(1-.5*x.mean(2,keepdims=True))
    return np.clip(x,0,1)*255
if __name__=="__main__":
    W=int(sys.argv[1]); I=[cv2.cvtColor(grade(f,W).astype(np.uint8),cv2.COLOR_RGB2BGR) for f in sorted(glob.glob("h*.f32"))]; cv2.imwrite(sys.argv[2],np.hstack(I) if len(I)<7 else np.vstack([np.hstack(I[:len(I)//2]),np.hstack(I[len(I)//2:len(I)//2*2])]))

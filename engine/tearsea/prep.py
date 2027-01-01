"""The plate of the bedroom before the sea: nothing in it is retouched, only one grade (a warm, bright morning) with soft blacks."""
import numpy as np,cv2
X=np.arange(256)/255.; _l=np.clip(1.62*X/(1+.62*X),0,1); LUT=np.stack([np.clip(_l*k,0,1) for k in(.955,.99,1.02)],1).astype(np.float32); rng=np.random.default_rng(3); N=rng.random((1980,1920,1)).astype(np.float32)-.5
def clean(f,m=None): return f
def grade(f):
    f=f.astype(np.float32); g=cv2.GaussianBlur(f,(0,0),.55)/255; y=cv2.GaussianBlur(g.max(2),(0,0),3); d=np.clip((.17-y)/.08,0,1)[...,None]; g=g*(1-d)+cv2.GaussianBlur(g,(0,0),3.5)*d; g=g*(g+.012)/(g+.045); g=1.62*g/(1+.62*g)*np.float32([.955,.99,1.02]); y=g.mean(2,keepdims=True); return np.uint8(np.clip((y+(g-y)*1.10)*255+N+.5,0,255))

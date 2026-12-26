import numpy as np, cv2, os
def tone(x): x=np.maximum(x,0)*1.0; x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
_g=np.linspace(0,12,60000); _t=tone(_g)+np.arange(60000)*1e-9
def inv(d): return np.interp(np.minimum(d,.996),_t,_g).astype(np.float32)
def smooth(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def W3(t):
    if t>30: return min(smooth(.15,.8,t-2000/60),1-smooth(2.2,2.85,t-2000/60))
    return smooth(.15,.95,t-1000/60) if t>10 else 1-smooth(2.2,2.95,t)
def grade(f,W,t):
    H=W*16//9; x=np.fromfile(f,np.float32).reshape(H,W,3); e=W3(t); k=W/1080
    if e>0:
        q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(q-.95,0); g=.20*cv2.GaussianBlur(b,(0,0),5*k)+.12*cv2.GaussianBlur(b,(0,0),18*k)+.08*cv2.GaussianBlur(b,(0,0),45*k); x=x+e*cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=((xx/W-.5)/.75)**2+((yy/H-.45)/.75)**2; x=x*(1-e*.34*np.clip(r-.15,0,1))[...,None]
    y=tone(x); return y.astype(np.float32)*255
def full(f,W,t):      # graded, cleaned like the film, dithered: 8 bit
    y=grade(f,W,t); q=np.clip(y+.5,0,255).astype(np.uint8); d=cv2.fastNlMeansDenoisingColored(q,None,4,4,5,13); e=W3(t) if t>30 else smooth(.1,.5,t-1000/60) if t>10 else 1-smooth(2.45,2.85,t); return cv2.addWeighted(d,e,q,1-e,0)

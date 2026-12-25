"""the couple's photo, whole and torn, as prints for the room"""
import re,cv2
s=open('/tmp/w69/open2.py').read()
i=s.index("    H=np.load('pose.npy')");j=s.index("    P_={};w=None")
import textwrap,numpy as np,sys
code=textwrap.dedent(s[i:j])
code=code.replace("o=g*(1-out_[...,None])","full=g0;o=g*(1-out_[...,None])").replace("sh=cv2.GaussianBlur(np.roll(out_","g0=g.copy();sh=cv2.GaussianBlur(np.roll(out_").replace("return np.clip(o[:,X0:X1],0,1)","return np.clip(o[:,X0:X1],0,1),np.clip(full[:,X0:X1],0,1)")
exec(code)
t,f=pic(int(sys.argv[1]))
print(t.shape)
for n,q in(('torn',t),('whole',f)):
    q=cv2.resize((q*255).astype(np.uint8),(1000,int(1000*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA);cv2.imwrite(n+'.png',q)
cv2.imwrite('Q.jpg',np.hstack([cv2.imread('torn.png'),cv2.imread('whole.png')]))

# the family's own tree, thrown far out of focus: disc bokeh on linear light, 24 -> 60 fps by cross-blend (nothing sharp moves in it)
import cv2,numpy as np,sys
src,x0,y0,ch,t0,dur,out,rad=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),sys.argv[7],int(sys.argv[8])
c=cv2.VideoCapture(src);fps=c.get(5);c.set(0,int(t0*fps));cw=int(ch*9/16);F=[]
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*rad+1,)*2).astype(np.float32);k=cv2.GaussianBlur(k,(0,0),1.2);k/=k.sum()
for i in range(int(dur*fps)):
    ok,f=c.read()
    if not ok: break
    f=cv2.resize(f[y0:y0+ch,x0:x0+cw],(360,640),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    l=f**2.2; m=l.max(2,keepdims=True); l*=1+9*np.clip((m-.35)/.4,0,1)**2; l=cv2.filter2D(l,-1,k,borderType=cv2.BORDER_REFLECT)
    F.append(np.clip(l,0,1)**(1/2.2))
N=len(F); L=F+F[-2:0:-1]                                  # there and back, so it never jumps
print(N,fps)
for i in range(0,int(len(L)*60/fps)):
    p=i*fps/60; a=int(p); w=p-a; o=L[a%len(L)]*(1-w)+L[(a+1)%len(L)]*w; cv2.imwrite(f'{out}/{i:04d}.jpg',cv2.resize((o*255).astype(np.uint8),(540,960),interpolation=cv2.INTER_CUBIC),[1,92])

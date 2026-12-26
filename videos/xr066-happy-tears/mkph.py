import cv2,numpy as np
rng=np.random.default_rng(3)
o=[]
for j,(f,(y0,y1,x0,x1)) in enumerate((('ph_34.0.png',(390,1345,0,965)),('ph_36.6.png',(372,1340,90,1080)))):
    g=cv2.imread(f)[y0:y1,x0:x1]; p=cv2.resize(g,(1200,1200),interpolation=cv2.INTER_AREA)
    y=cv2.GaussianBlur(p,(0,0),3).max(2); m=np.uint8(y<55)*255
    if j==0: m[500:,:565]=0
    n,l,st,_=cv2.connectedComponentsWithStats(m); i=1+st[1:,4].argmax(); m=np.uint8(l==i)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); k=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),2.5)
    yy,xx=np.mgrid[0:1200,0:1200]/1200.; bg=.60-.24*np.hypot(xx-.42,yy-.4)
    lum=(bg*(1-k)+.035*k)[...,None]*np.float32([.90,.98,1.04]); lum+=rng.normal(0,.012,lum.shape[:2])[...,None]; lum+=np.exp(-np.hypot(xx-.98,yy-.06)*3)[...,None]*np.float32([.05,.16,.30])*.55
    c=np.full((760,660,3),(222,234,238),np.uint8).astype(np.float32); c[30:630,30:630]=cv2.resize(np.clip(lum,0,1)*255,(600,600),interpolation=cv2.INTER_AREA); c+=cv2.GaussianBlur(rng.normal(0,5,(760,660)).astype(np.float32),(0,0),1.2)[...,None]; o.append(np.uint8(np.clip(c,0,255)))
np.stack(o).tofile('bedph.rgb'); cv2.imwrite('crop.jpg',cv2.resize(np.hstack(o),(660,380)))

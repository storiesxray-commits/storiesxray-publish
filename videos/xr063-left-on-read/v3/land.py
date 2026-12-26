# after the cut the three lights are still falling, now inside the hole in the wall; the dark swallows them one by one
import cv2,numpy as np,os
os.makedirs("lo",exist_ok=True); W,H=1080,1920
yy,xx=np.mgrid[900:1540,0:W].astype(np.float32)
for i in range(30):
    f=cv2.imread(f"lf/{i+1:03d}.png").astype(np.float32); k=i/29; t=i/60
    top,bot,rt=1030+(974-1030)*k,1488+(1412-1488)*k,990+(976-990)*k; cx,cy=500-6*k,(top+bot)/2
    add=np.zeros((640,W,3),np.float32)
    for j,(x0,y0,r0) in enumerate(((430,1218,25),(528,1222,32),(668,1230,43))):
        z=1+7.0*t+26*t*t; x=cx+(x0-cx)/z; y=cy+(y0-1259)/z+6*t; r=r0/z; life=np.clip((.34+.05*j-t)/.16,0,1)
        d=np.sqrt((xx-x)**2+(yy-y)**2); core=np.clip(r-d+.5,0,1); halo=np.exp(-(d/(r*1.9+3))**2)*.42+np.exp(-d/(r*4+30))*.16
        add+=((core[...,None]*np.float32([226,242,255]))+(halo*(1-core))[...,None]*np.float32([80,150,215]))*life
    m=np.clip(np.minimum(np.minimum(yy-top,bot-yy),rt-xx)/6,0,1)[...,None]; p=f[900:1540]; a=np.clip(add,0,255)*m; f[900:1540]=255-(255-p)*(255-a)/255
    cv2.imwrite(f"lo/{i:03d}.png",np.clip(f+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
S=[cv2.resize(cv2.imread(f"lo/{i:03d}.png"),(360,640),interpolation=cv2.INTER_AREA) for i in (0,3,6,10,15,20)]; cv2.imwrite("lo.jpg",np.hstack([cv2.resize(cv2.imread("png/0161.png"),(360,640),interpolation=cv2.INTER_AREA)]+S))

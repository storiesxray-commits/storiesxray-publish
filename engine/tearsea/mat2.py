"""Matte of the two of them (u2net_human) + the duvet hump (hand-drawn at 5 moments, snapped to the real edge)."""
import cv2,numpy as np,onnxruntime as o,sys
from scipy.ndimage import gaussian_filter1d as G
U=o.InferenceSession('human.onnx'); K={0:[(1020,800),(1060,760),(1120,720),(1180,680),(1240,665),(1290,675),(1340,695),(1400,725),(1430,742),(1480,742),(1510,752),(1560,778),(1600,808),(1630,840),(1700,852),(1800,862)],
54:[(1020,780),(1060,750),(1120,705),(1180,668),(1230,656),(1290,668),(1340,692),(1390,720),(1420,730),(1460,730),(1500,741),(1560,772),(1595,800),(1620,820),(1660,832),(1800,844)],
108:[(1000,755),(1060,700),(1120,648),(1160,630),(1230,625),(1270,635),(1320,662),(1390,692),(1430,706),(1470,709),(1510,724),(1560,760),(1600,800),(1650,810),(1800,824)],
162:[(1000,700),(1060,640),(1120,605),(1160,597),(1250,598),(1290,625),(1340,660),(1400,682),(1440,685),(1490,703),(1540,738),(1580,768),(1605,770),(1645,795),(1800,806)],
215:[(1000,660),(1060,630),(1130,608),(1190,604),(1240,622),(1280,655),(1305,680),(1340,676),(1410,676),(1450,686),(1500,715),(1550,740),(1600,765),(1635,787),(1800,802)]}
X=np.arange(1000,1801); ks=sorted(K); Y=np.stack([np.interp(X,*zip(*K[k])) for k in ks])
def line(i): return np.array([np.interp(i,ks,Y[:,j]) for j in range(len(X))])
def people(f):
    c=f[150:930,700:1600]; z=((cv2.resize(c,(320,320),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32); m=U.run(None,{U.get_inputs()[0].name:z})[0][0,0]
    return np.clip(m,0,1)
def guided(I,p,r,e):
    b=lambda x:cv2.blur(x,(r,r)); mI,mp=b(I),b(p); a=(b(I*p)-mI*mp)/(b(I*I)-mI*mI+e); c=mp-a*mI; return b(a)*I+b(c)
fr=[cv2.imread(f'pA/{i:04d}.jpg') for i in range(216)]; P=np.stack([people(f) for f in fr]); P=.25*np.concatenate([P[:1],P[:-1]])+.5*P+.25*np.concatenate([P[1:],P[-1:]])
off=[]
for i,f in enumerate(fr):
    g=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2); d=g[6:]-g[:-6]; y=line(i); s=np.stack([d[np.int32(y+k)-3,X]-.35*abs(k) for k in range(-16,17)]); s=cv2.blur(s,(25,1)); off.append(G((s.argmax(0)-16).astype(float),9))
off=cv2.GaussianBlur(np.float32(off),(1,0) if 0 else (1,13),3)
yy=np.arange(1080)[:,None]
for i,f in enumerate(fr):
    m=np.zeros((1080,1920),np.float32); m[150:930,700:1600]=cv2.resize(P[i],(900,780),interpolation=cv2.INTER_CUBIC); I=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    h=np.float32(m>.5); n,l,st,_=cv2.connectedComponentsWithStats(np.uint8(h)); h=np.float32(l==1+st[1:,4].argmax()); g=guided(I,h,11,1.5e-4); g=np.clip((g-.15)/.72,0,1); g[cv2.erode(h,np.ones((11,11)))>0]=1; g[cv2.dilate(h,np.ones((17,17)))==0]=0
    y=line(i)+off[i]+1.5; q=np.clip((yy-y[None])/2.+.5,0,1); g[:,1000:1801]=np.maximum(g[:,1000:1801],q); g[905:]=0; g[:,1801:]=0
    cv2.imwrite(f'mA/{i:04d}.png',np.uint8(g*255))

"""families for the wall (each print once per neighbourhood, nobody from her shelf) and the five photos of her shelf"""
import cv2,numpy as np
exec(open('tears.py').read().split("L=[")[0])
K=1920/464.8
# name, source, crop x,y,w,h, head x,y,r (cell units of the contact sheet)
W_=[('b0','b0',150,15,300,240,343,72,46),('b1','b1',90,30,330,225,207,82,44),('c0','c0',60,8,390,250,205,95,66),('c1','c1',75,0,385,258,285,90,78),('d0','d0',90,30,280,225,275,108,36),('d1','d1',70,20,300,238,158,88,46),
 ('e0','e0',85,0,330,258,205,62,50),('e1','e1',85,0,330,258,250,58,50),('f0','f0',80,0,260,215,252,72,50),('f1','f1',60,10,270,220,118,98,48),
 ('j0','j0',190,15,270,240,402,85,42),('j1','j1',70,0,385,258,205,72,46),('k0','k0',70,25,350,172,352,82,32),('k1','k1',150,55,290,150,297,95,24),
 ('n0','n0',90,0,360,258,200,85,40),('n1','n1',90,0,330,258,322,28,34)]
n=0;G=[]
def out(t,g):
    global n;cv2.imwrite(f'fw{n}.png',t);G.append(g);n+=1
for j,(nm,s,x,y,w,h,hx,hy,r_) in enumerate(W_):
    f=cv2.imread(f'/tmp/cv/fam_{s}.png');x0,y0,x1,y1=[int(v*K) for v in(x,y,x+w,y+h)];c=f[max(y0,0):min(y1,1080),max(x0,0):min(x1,1920)];z=600/c.shape[1];c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
    m=c.mean();c=np.clip(c.astype('f4')*min(max(118/m,1),2.4),0,255).astype(np.uint8);t=tear(c,(hx*K-x0)*z,(hy*K-y0)*z,r_*K*z,j+30);out(t,s[0])
for k,x,y,s in(('p0',275,72,82),('p0',382,190,80),('p2',297,165,88),('p2',417,317,74)):out(tear(cv2.imread(k+'.png'),x,y,s,40+n),'o'+k)
import json;json.dump(G,open('fw.json','w'))
S_=[('sd','h0',5,25,205,250*.92),('sg','g1',190,0,185,225),('ss','m0',35,25,190,152),('sf','l1',215,30,220,170)]
for nm,s,x,y,w,h in S_:
    f=cv2.imread(f'/tmp/cv/fam_{s}.png');x0,y0,x1,y1=[int(v*K) for v in(x,y,x+w,y+h)];c=f[y0:min(y1,1080),x0:x1];z=700/c.shape[1];c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);c=np.clip(c.astype('f4')*min(max(125/c.mean(),1),2.),0,255).astype(np.uint8);cv2.imwrite(nm+'.png',c);print(nm,c.shape)
o=[cv2.resize(cv2.imread(p),(300,260)) for p in [f'fw{i}.png' for i in range(n)]+['sd.png','sg.png','ss.png','sf.png','whole.png']]
while len(o)%7:o.append(o[0]*0)
cv2.imwrite('Q.jpg',np.vstack([np.hstack(o[i:i+7]) for i in range(0,len(o),7)]))

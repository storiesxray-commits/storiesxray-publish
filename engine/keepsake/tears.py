"""every family photo with somebody missing: torn by hand (prints for the wall), and the piece that was torn out of the couple's photo"""
import cv2,numpy as np
r=np.random.default_rng(8)
def tear(f,x,y,rad,seed,neck=1.):
    h,w=f.shape[:2];q=np.random.default_rng(seed);yy,xx=np.mgrid[0:h,0:w].astype('f4');a=np.arctan2(yy-y,xx-x);d=np.hypot((xx-x)*1.08,(yy-y)*.88)
    ed=sum(q.uniform(.5,1.)*b_*np.sin(k*a+q.uniform(0,6)) for k,b_ in((2,.09),(3,.07),(5,.045),(8,.02),(13,.012),(21,.01)));n=cv2.resize(q.normal(0,1,(h//5+1,w//5+1)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.02
    R=rad*(1.12+ed+n);o=np.clip((R-d)/1.4+.5,0,1);wd=rad*(.10+.07*np.sin(a*3+q.uniform(0,6))+n*1.2);i=np.clip((R-np.maximum(wd,rad*.03)-d)/1.4+.5,0,1);o,i=o[...,None],i[...,None]
    sh=cv2.GaussianBlur(np.roll(o,(5,-3),(0,1)),(0,0),5)[...,None];g=f.astype('f4')*(1-.35*sh);g=g*(1-o)+np.array([222,232,236],'f4')*o;return np.clip(g*(1-i)+np.array([10,10,12],'f4')*i,0,255).astype(np.uint8)
L=[('p0',275,72,82),('p0',382,190,80),('p1',347,64,52),('p1',207,140,44),('p2',297,165,88),('p2',417,317,74),('p3',264,150,52),('p3',89,152,46)]
o=[]
for j,(k,x,y,s) in enumerate(L):
    f=cv2.imread(f'{k}.png');t=tear(f,x,y,s,j+3)
    if j%2:t=t[:,::-1]
    cv2.imwrite(f'q{j}.png',t);o.append(cv2.resize(t,(300,360)))
# the piece itself: his head with a rim of bare paper
a=cv2.imread('torn.png').astype('f4');b=cv2.imread('whole.png').astype('f4');d=cv2.GaussianBlur(np.abs(a-b).max(-1),(0,0),2);m=(d>16).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,31)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.uint8);C=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0];m=cv2.drawContours(m*0,[C],-1,1,-1)
x0,y0=C.min(0)-6;x1,y1=C.max(0)+6;rim=cv2.erode(m,np.ones((13,13)));rim=cv2.GaussianBlur(rim*1.,(0,0),1.5)[...,None];p=b*rim+np.array([226,234,238])*(1-rim);p=np.clip(p*1.12+4,0,255).astype(np.uint8)[y0:y1,x0:x1];cv2.imwrite('piece.png',p);C=C[::6]-np.array([x0,y0]);np.save('piece.npy',C/np.array([x1-x0,y1-y0]));print(p.shape,len(C))
o.append(cv2.resize(p,(300,360)));cv2.imwrite('Q.jpg',np.hstack(o))

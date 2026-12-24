"""The two pictures of the table: black silhouettes of the same anonymous man (nobody recognisable, not the study's photos)."""
import cv2,numpy as np
S=1024; rng=np.random.default_rng(3)
from scipy.interpolate import splprep,splev
def blob(P):
    P=np.array(P,float); tk,_=splprep([P[:,0],P[:,1]],s=0,per=False); q=np.array(splev(np.linspace(0,1,400),tk)).T; m=np.zeros((1300,1920),np.uint8); cv2.fillPoly(m,[np.int32(np.vstack([q,[P[-1][0],1299],[P[0][0],1299]]))],255); return m
def part(n,neck,ang,jaw,body,shift):
    m=cv2.imread(f'm{n}.png',0); m=np.vstack([m,np.zeros((220,1920),np.uint8)]); h=m.copy(); h[506:]=0; h[:, :1040]=0
    # keep the head only: everything right of the collar line
    if jaw:   # open (the gap is closed near the joint, a mouth is not that deep) the jaw: the part under the mouth line turns around the jaw joint
        J=(1262,388); low=np.zeros_like(h); cv2.fillPoly(low,[np.int32([[1040,402],[1150,404],J,[1262,506],[1040,506]])],255); lo=cv2.bitwise_and(h,low); up=cv2.bitwise_and(h,cv2.bitwise_not(low)); h=cv2.max(up,cv2.warpAffine(lo,cv2.getRotationMatrix2D(J,jaw,1.),(1920,1300))); cv2.fillPoly(h,[np.int32([[1172,392],[1196,372],J,[1262,440],[1178,440]])],255)
    A=cv2.getRotationMatrix2D(neck,ang,1.); A[:,2]+=shift; h=cv2.warpAffine(h,A,(1920,1300)); o=cv2.max(h,blob(body)); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)); z=o.copy(); z[430+shift[1]:]=cv2.morphologyEx(o,cv2.MORPH_CLOSE,k)[430+shift[1]:]; return z
def pic(m,cx,cy,sc,name):
    A=np.float32([[sc,0,S/2-cx*sc],[0,sc,S/2-cy*sc]]); q=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),3),A,(S,S),flags=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),2.2).astype(np.float32)/255; q=np.clip((q-.36)/.28,0,1)
    y,x=np.mgrid[0:S,0:S]/S; g=.80-.30*np.clip(np.hypot(x-.42,y-.40)*1.25,0,1); col=np.stack([g*(.985-.05*y),g*.985,g*(.955+.06*y)],-1)   # BGR
    for lx,ly,r in((.13,.20,.055),(.235,.17,.055)): col+=(np.exp(-np.maximum(np.hypot(x-lx,y-ly)-r*.6,0)**2/(r*.33)**2)*.16)[...,None]
    net=((y>.735)&(y<.745)).astype(np.float32); net=cv2.GaussianBlur(net.astype(np.float32),(0,0),6); mesh=(y>.745)*.055*(.5+.5*np.sign(np.sin(x*260))*np.sign(np.sin(y*260))); col*=(1-.30*net-cv2.GaussianBlur(mesh.astype(np.float32),(0,0),3))[...,None]
    col=col*(1-q[...,None])+np.float32([.020,.017,.016])*q[...,None]; col+=cv2.GaussianBlur(rng.normal(0,.028,(S,S)).astype(np.float32),(0,0),.9)[...,None]
    b=int(S*.021); col[:b]=col[-b:]=.012; col[:,:b]=col[:,-b:]=.012; col=np.clip(col,0,1); im=np.uint8(col*255); cv2.imwrite(name,im); return im
ROARB=[(1060,1290),(1085,1000),(1110,800),(1140,680),(1200,610),(1236,540),(1245,470),(1330,440),(1372,500),(1390,560),(1450,610),(1530,680),(1575,800),(1600,1000),(1610,1290)]
SADB=[(1150,1290),(1140,1080),(1120,900),(1130,760),(1190,680),(1225,610),(1235,540),(1330,470),(1395,520),(1450,590),(1530,690),(1590,820),(1620,1000),(1630,1290)]
a=part('a',(1290,430),-17,13,ROARB,(0,10)); b=part('b',(1285,430),36,0,SADB,(-15,45))
A=pic(a,1262,560,.86,'roar.png'); B=pic(b,1262,600,.86,'sad.png')
np.concatenate([A,B])[:,:,::-1].tofile('photos.rgb'); cv2.imwrite('phs.jpg',np.hstack([A,B]))

"""tidy the cut-outs as they are loaded: what belongs to the friend stays, what belongs to the take's own room goes"""
import cv2,numpy as np
YY,XX=np.mgrid[0:1080,0:1920].astype(np.float32)
def tidy(tag,who,f,a):
    if tag=='b' and who=='h':
        y0=int(np.flatnonzero((a[:,600:860]>128).sum(1)>40)[0])        # top of his head: he leans, everything follows
        B=a[y0+330:y0+680,300:800]; B=np.pad(B,80); k=cv2.morphologyEx(B,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(81,61)))[80:-80,80:-80]; w=np.zeros(k.shape,np.float32); w[100:240,145:300]=1; w=cv2.GaussianBlur(w,(0,0),2)
        a[y0+330:y0+680,300:800]=np.maximum(a[y0+330:y0+680,300:800],np.uint8(k*w))                                                  # the controller is his
        P=np.int32([(922,y0+362),(990,y0+362),(972,y0+420),(968,y0+470),(990,y0+512),(922,y0+512)]); q=np.zeros(a.shape,np.uint8); arm=(a>128)&(XX<936); cv2.fillPoly(q,[P],255); box=(slice(y0+340,y0+530),slice(900,1030)); hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); skin=(hsv[...,1]>95)&(XX<940)&(a>128)
        r=np.zeros(a.shape,np.float32); r[y0+366:y0+506,922:1020]=1; r*=~skin; k=cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),1.5); g=np.clip((YY-(y0+362))/150,0,1)[...,None]; cloth=np.float32([112,134,160])*(1-.62*g)*(1-.16*np.clip((XX[...,None]-950)/40,0,1))*(1+.05*np.sin(XX[...,None]*.16+YY[...,None]*.05)); r=cv2.GaussianBlur(r,(0,0),1.2)
        f=np.uint8(f*(1-r[...,None])+cloth*r[...,None]); a=np.uint8(a*(1-r)+255*k*r)                                                # her hand behind his elbow is not: his shirt goes on
    if who=='w' and tag in('a','a2','a3'): a=np.uint8(np.clip((a.astype(np.float32)-75)/165,0,1)*255)                                 # the soft edge of her hair carries the dark room of the take
    if who=='w' and tag in('a','a2','a3'):                             # crossed legs: the take ends in a straight line, a thigh does not
        r=(a[860:1010]>128).any(0); x0=float(np.flatnonzero(r)[0]); rx,ry=520.,190.; X=np.clip((x0+rx-XX)/rx,0,1); edge=1078-ry+ry*np.sqrt(np.clip(1-X**2.6,0,1)); m=np.clip((edge-YY)/3+.5,0,1); a=np.uint8(a*m)
        sh=np.clip((YY-(edge-95))/95,0,1)*(XX<x0+rx+200); f=np.uint8(f*(1-.55*sh[...,None]**1.5))
    return f,a

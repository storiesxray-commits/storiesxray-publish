"""tidy the cut-outs as they are loaded: what belongs to the friend stays, what belongs to the take's own room goes"""
import cv2,numpy as np
YY,XX=np.mgrid[0:1080,0:1920].astype(np.float32)
def tidy(tag,who,f,a):
    if tag=='b' and who=='h':
        y0=int(np.flatnonzero((a[:,600:860]>128).sum(1)>40)[0])        # top of his head: he leans, everything follows
        B=a[y0+330:y0+680,300:800]; B=np.pad(B,80); k=cv2.morphologyEx(B,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(81,61)))[80:-80,80:-80]; w=np.zeros(k.shape,np.float32); w[100:240,145:300]=1; w=cv2.GaussianBlur(w,(0,0),2)
        a[y0+330:y0+680,300:800]=np.maximum(a[y0+330:y0+680,300:800],np.uint8(k*w))                                                  # the controller is his
        yy=np.float32([0,290,325,350,368,380,400,500,512,524,545,575,620,1080]); xx=np.float32([1400,1400,985,972,950,934,930,926,930,946,958,952,925,900]); lim=np.interp(YY[:,0]-y0,yy,xx)[:,None]; a=np.uint8(a*np.clip((lim-XX)/2.5+.5,0,1))   # his outline from the sleeve to the hip; her hand and the room behind his elbow go
    if tag=='b' and who=='w':                                          # the controller is hers
        y0=int(np.flatnonzero((a[:,1050:1500]>128).sum(1)>40)[0]); b=(slice(y0+405,y0+545),slice(925,1085)); pt=cv2.findNonZero(np.uint8(a[b]>150)); k=np.zeros(a[b].shape,np.uint8); hull=cv2.convexHull(pt); cv2.fillConvexPoly(k,hull,255)
        k=cv2.GaussianBlur(k,(0,0),1.3); a[b]=np.maximum(a[b],k)
    if who=='w' and tag in('a','a2','a3'): a=np.uint8(np.clip((a.astype(np.float32)-45)/95,0,1)*255)                                 # the soft edge of her hair carries the dark room of the take
    if who=='w' and tag in('a','a2','a3'):                             # crossed legs: the take ends in a straight line, a thigh does not
        r=(a[860:1010]>128).any(0); x0=float(np.flatnonzero(r)[0]); rx,ry=520.,190.; X=np.clip((x0+rx-XX)/rx,0,1); edge=1078-ry+ry*np.sqrt(np.clip(1-X**2.6,0,1)); m=np.clip((edge-YY)/3+.5,0,1); a=np.uint8(a*m)
        sh=np.clip((YY-(edge-95))/95,0,1)*(XX<x0+rx+200); f=np.uint8(f*(1-.55*sh[...,None]**1.5))
    return f,a

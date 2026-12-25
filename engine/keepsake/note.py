"""the notebook: the ruled page is always there; the drawing comes up (cover = clean ruled paper taken lower on the same page). note.py -> cov/%04d (24 fps, full size bgr) used by takes69.fx"""
import cv2,numpy as np,os,sys
import takes69 as K
fs=[f for _,_,f in K.base('r28')];g=[cv2.cvtColor(f,6) for f in fs];n=len(fs);print(n)
R0=14;f0=g[R0].astype('f4')
m=np.zeros_like(g[0]);cv2.fillConvexPoly(m,np.int32([[60,640],[330,600],[640,1000],[560,1560],[200,1300]]),255)
A=[None]*n;A[R0]=np.eye(3);P0=cv2.goodFeaturesToTrack(g[R0],300,.005,12,mask=m)
for rg,d in((range(R0+1,n),-1),(range(R0-1,-1,-1),1)):
    q=P0;ok_=np.ones(len(P0),bool)
    for i in rg:q2,st,_=cv2.calcOpticalFlowPyrLK(g[i+d],g[i],q,None,winSize=(41,41),maxLevel=3);ok_&=st.ravel()==1;M_,_=cv2.estimateAffinePartial2D(P0[ok_],q2[ok_],ransacReprojThreshold=2);A[i]=np.vstack([M_,[0,0,1]]);q=q2
A=np.array(A)
M=np.zeros_like(f0);cv2.ellipse(M,((468,1000),(560,480),35),1.,-1)
def se(a,L):
    k=np.zeros((L,L),np.uint8);c=L//2;d=np.array([math.cos(a),-math.sin(a)])*c;cv2.line(k,(int(round(c-d[0])),int(round(c-d[1]))),(int(round(c+d[0])),int(round(c+d[1]))),1,1);return k
import math
e=cv2.Canny(cv2.GaussianBlur(g[R0],(0,0),1),30,80);e[:,700:]=0;e[:820]=0;e[1500:]=0;l=cv2.HoughLinesP(e,1,np.pi/720,90,minLineLength=160,maxLineGap=12).reshape(-1,4);an=np.array([math.degrees(math.atan2(-(y2-y1),x2-x1)) for x1,y1,x2,y2 in l]);an=an[(an>15)&(an<40)];print(len(an),np.percentile(an,[5,25,50,75,95]));lo_,hi_=np.percentile(an,[5,95])
c0=np.full_like(fs[R0],255)
for a in np.arange(lo_-.3,hi_+.4,.5):c0=np.minimum(c0,cv2.morphologyEx(cv2.GaussianBlur(fs[R0],(0,0),.8),cv2.MORPH_CLOSE,se(math.radians(a),111)))
lo=lambda x:cv2.resize(cv2.GaussianBlur(cv2.morphologyEx(cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA),cv2.MORPH_CLOSE,np.ones((11,11),np.uint8)),(0,0),5),(1080,1920)).astype('f4')+1
s0=np.minimum(c0/lo(fs[R0]),1.03)*235
def cover(f,i):
    j=min(int(i),len(A)-2);Ai=(A[j]*(1-min(i-j,1))+A[j+1]*min(i-j,1))[:2].astype('f4');s=np.clip(cv2.warpAffine(s0.astype('f4'),Ai,(1080,1920),borderMode=cv2.BORDER_REPLICATE)/235*lo(f),0,255);m=cv2.warpAffine(M,Ai,(1080,1920));dk=cv2.morphologyEx(cv2.resize(cv2.cvtColor(f,6),(540,960)),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));hs=cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2HSV);bad=((dk<112)|((cv2.GaussianBlur(hs[...,1],(0,0),3)>62))).astype(np.uint8);bad=cv2.resize(cv2.GaussianBlur(cv2.dilate(bad,np.ones((9,9)))*1.,(0,0),2.5),(1080,1920));m=cv2.GaussianBlur(m,(0,0),7)*(1-np.clip(bad*1.5,0,1));return s,m.astype('f4')[...,None]
if __name__=='__main__':
    o=[]
    for i in(0,20,42,60):
        s,mm=cover(fs[i],i);o.append(cv2.resize((fs[i]*(1-mm)+s*mm).astype(np.uint8),(640,1138)))
    cv2.imwrite('Q.jpg',np.hstack(o))

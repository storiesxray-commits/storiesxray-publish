import sys;sys.argv=['x','none']
import film as f,cv2,numpy as np
t=66.75;A,B=f.get('sh',t),f.get('bx',t);PB=np.load('pb2.npy');pb=PB[33];q=np.load('pa2.npy');pa=(q[0]*(t-66.5)+q[1]).reshape(4,2)
R=cv2.convertScaleAbs(cv2.warpPerspective(A,cv2.getPerspectiveTransform(np.float32(pa),np.float32(pb)),(f.W,f.H),flags=cv2.INTER_CUBIC),alpha=1.9)
S=cv2.SIFT_create(6000,contrastThreshold=.01);eq=cv2.createCLAHE(4,(8,8)).apply
k1,d1=S.detectAndCompute(eq(cv2.cvtColor(R,6)),None);k2,d2=S.detectAndCompute(eq(cv2.cvtColor(B,6)),None)
P=[(k1[a.queryIdx].pt,k2[a.trainIdx].pt) for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.85*b.distance];P=np.array(P);d=P[:,1]-P[:,0];ok=np.abs(d).max(1)<130;P,d=P[ok],d[ok]
for x0,x1,n in((0,500,'woman'),(500,750,'mid'),(750,1080,'man')):
    m=(P[:,0,0]>=x0)&(P[:,0,0]<x1);print(n,m.sum(),np.median(d[m],0));print(np.c_[P[m,0],d[m]].astype(int)[:14].tolist())
cv2.imwrite('Q.jpg',cv2.resize(np.hstack([R,B]),None,fx=.45,fy=.45))

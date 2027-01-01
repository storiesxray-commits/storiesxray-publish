import sys;sys.argv=['x','none']
import film as f,cv2,numpy as np
G=cv2.imread('whole.png');print(G.shape);h,w=G.shape[:2]
S=cv2.SIFT_create(8000,contrastThreshold=.008);eq=cv2.createCLAHE(4,(8,8)).apply;D=lambda a:S.detectAndCompute(eq(cv2.cvtColor(a,6)),None)
kg,dg=D(G);kg2,dg2=D(cv2.resize(G,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA));kg_=[k.pt for k in kg]+[(k.pt[0]/.4,k.pt[1]/.4) for k in kg2];dg=np.vstack([dg,dg2])
def cor(a):
    k,d=D(a);m=[p for p,q in cv2.BFMatcher().knnMatch(d,dg,k=2) if p.distance<.8*q.distance or 1 and p.distance<120];s=np.float32([kg_[p.trainIdx] for p in m]);e=np.float32([k[p.queryIdx].pt for p in m]);H,i=cv2.findHomography(s,e,cv2.RANSAC,3.);return cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),H)[0],int(i.sum()),len(m)
T=np.arange(66.09,66.92,1/60)[::3];R=[]
for t in T[:0]:
    a,n,m=cor(f.get('sh',t));b,n2,m2=cor(f.get('bx',max(t,66.25)));print(round(t,2),n,m,a.round().astype(int).tolist(),n2,m2,b.round().astype(int).tolist());R.append((a,b))
#np.save('regs.npy',np.array(R));np.save('regt.npy',T)
print('SIM');PB=np.load('pb.npy');o=[]
for t in (66.25,66.5,66.7,66.8,66.9,67.1):
    a=f.get('bx',t);k,d=D(a);m=[p for p,q in cv2.BFMatcher().knnMatch(d,dg,k=2) if p.distance<.85*q.distance or p.distance<120];s=np.float32([kg_[p.trainIdx] for p in m]);e=np.float32([k[p.queryIdx].pt for p in m]);M,i=cv2.estimateAffinePartial2D(s,e,method=cv2.RANSAC,ransacReprojThreshold=4,maxIters=20000,confidence=.9999)
    c=(M@np.array([[0,0,1],[w,0,1],[w,h,1],[0,h,1.]]).T).T;p=PB[int(round((t-66.2)*60))];print(t,int(i.sum()),len(m),c.round().astype(int).tolist(),p.round().astype(int).tolist())

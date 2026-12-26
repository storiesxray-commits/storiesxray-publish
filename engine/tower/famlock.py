# four heads of the family: where each little calendar sits, frame by frame -> fam.json
import cv2,numpy as np,glob,json
F=[cv2.imread(p,0) for p in sorted(glob.glob('bg/s04h/*.jpg'))]
H=[((348,690),130),((600,700),110),((790,740),110),((362,1210),90)]     # middle of each face on frame 0, radius
top=[(345,585),(640,500),(785,598),(362,1105)]                               # brow-top line where the calendar rests
out=[]
for (c,r),t in zip(H,top):
    M=np.eye(3);T=[M]
    for a,b in zip(F,F[1:]):
        m=np.zeros_like(a);p=(M@np.array([*c,1]))[:2];cv2.circle(m,(int(p[0]),int(p[1])),r,255,-1);q=cv2.goodFeaturesToTrack(a,160,.01,6,mask=m);n,s,_=cv2.calcOpticalFlowPyrLK(a,b,q,None,winSize=(25,25));A,_=cv2.estimateAffinePartial2D(q[s==1],n[s==1],ransacReprojThreshold=1.2);M=np.vstack([A,[0,0,1]])@M;T.append(M)
    T=np.array(T);P=np.stack([np.log(np.hypot(T[:,0,0],T[:,1,0])),np.arctan2(T[:,1,0],T[:,0,0]),*(T@np.array([*t,1.]))[:,:2].T],1)
    for k in range(4):P[:,k]=cv2.GaussianBlur(P[:,k].reshape(-1,1),(1,21),0,borderType=cv2.BORDER_REPLICATE).ravel()
    out.append(P.round(5).tolist());print(P[[0,60,120,180,240]].round(2).tolist())
json.dump(out,open('fam.json','w'))

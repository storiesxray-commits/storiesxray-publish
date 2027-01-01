import sys;sys.argv=['x','none']
import film as f,cv2,numpy as np
A,B=f.get('s05',11.84),f.get('s05',15.34);S=cv2.SIFT_create(5000,contrastThreshold=.01);eq=cv2.createCLAHE(4,(8,8)).apply
k1,d1=S.detectAndCompute(eq(cv2.cvtColor(A,6)),None);k2,d2=S.detectAndCompute(eq(cv2.cvtColor(B,6)),None)
m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance];s=np.float32([k1[a.queryIdx].pt for a in m]);e=np.float32([k2[a.trainIdx].pt for a in m]);M,i=cv2.estimateAffinePartial2D(s,e,method=cv2.RANSAC,ransacReprojThreshold=6);print(len(m),i.sum(),M);np.save('pre.npy',M)

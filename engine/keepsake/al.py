import cv2,numpy as np
w=cv2.imread('whole.png');g=lambda a:cv2.cvtColor(a,6);s=cv2.SIFT_create(4000);k1,d1=s.detectAndCompute(g(w),None);best=(0,)
for i in(130,140,150,200,230,260):
    f=cv2.imread(f'pr2/f{i:03d}.jpg');f=np.clip(f.astype('f4')*1.9,0,255).astype(np.uint8);k2,d2=s.detectAndCompute(g(f),None);m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
    if len(m)<8:continue
    M,inl=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]),np.float32([k2[a.trainIdx].pt for a in m]),ransacReprojThreshold=6);print(i,len(m),int(inl.sum()),M.round(3).tolist())

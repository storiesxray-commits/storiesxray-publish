import cv2,numpy as np
o=[]
# the piece itself: his head with a rim of bare paper
a=cv2.imread('torn.png').astype('f4');b=cv2.imread('whole.png').astype('f4');d=cv2.GaussianBlur(np.abs(a-b).max(-1),(0,0),2);m=(d>16).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,31)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.uint8);C=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0];m=cv2.drawContours(m*0,[C],-1,1,-1)
x0,y0=C.min(0)-6;x1,y1=C.max(0)+6;rim=cv2.erode(m,np.ones((23,23)));rim=cv2.GaussianBlur(rim*1.,(0,0),1.5)[...,None];p=b*rim+np.array([226,234,238])*(1-rim);p=np.clip(p*1.12+4,0,255).astype(np.uint8)[y0:y1,x0:x1];cv2.imwrite('piece.png',p);C=C[::6]-np.array([x0,y0]);np.save('piece.npy',C/np.array([x1-x0,y1-y0]));print(p.shape,len(C))


# s01: the head shot with a slow push towards the only door that is still shut
import cv2,numpy as np,os,json
P=json.load(open('hair.json'));os.makedirs('hi/s01',exist_ok=True)
ez=lambda k:(lambda k:k*k*(3-2*k))(min(1,max(0,k)))
for i in range(156):
    f=cv2.imread(f'hi/s01h/{i:05d}.jpg');z=1+.07*ez(i/150);cx,cy=600,420
    M=np.array([[z,0,cx-z*cx],[0,z,cy-z*cy]],np.float32);cv2.imwrite(f'hi/s01/{i:05d}.jpg',cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),[1,97])
r=[cv2.resize(cv2.imread(f'hi/s01/{i:05d}.jpg'),(300,533),interpolation=cv2.INTER_AREA) for i in (0,20,60,84,110,152)];cv2.imwrite('sh7.jpg',np.hstack(r))

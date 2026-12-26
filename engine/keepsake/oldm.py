import cv2,glob,numpy as np,mediapipe as mp
c=cv2.VideoCapture(glob.glob('/tmp/cv/an-old-man-looking-out*.mp4')[0]);c.set(1,int(21.35*24));s=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0);o=[]
for i in range(76):
    f=c.read()[1];g=np.clip(f.astype('f4')*2.4,0,255).astype(np.uint8);x=g[:,500:1580];m=s.process(cv2.cvtColor(x,cv2.COLOR_BGR2RGB)).segmentation_mask;M=np.zeros(f.shape[:2],'f4');M[:,500:1580]=m;o.append(M)
o=np.array(o);k=np.array([.25,.5,.25]);o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
for i in range(76):
    f=np.zeros((1080,1920,3),np.uint8);f[...,0]=np.clip(cv2.GaussianBlur(np.clip((o[i]-.35)/.4,0,1),(0,0),2)*255,0,255);f[...,1]=f[...,0];f[...,2]=f[...,0];cv2.imwrite(f'pr2/old{i:02d}.png',f[...,0])
cv2.imwrite('Q.jpg',cv2.resize(np.hstack([g,f]),(1600,450)))

import cv2,numpy as np,mediapipe as mp
c=cv2.VideoCapture('/tmp/w69/clips_v1/r23.mp4');o=[]
for i in(20,120):
    c.set(1,i);k,f=c.read();s=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0);m=s.process(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).segmentation_mask;m=(m*255).astype(np.uint8);o+= [cv2.resize(f,(360,640)),cv2.cvtColor(cv2.resize(m,(360,640)),8)]
    if i==20:cv2.imwrite('/tmp/w69/sil.png',m)
cv2.imwrite('/tmp/w69/Q.jpg',np.hstack(o))

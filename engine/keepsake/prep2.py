"""the whole take of the couple: masks and both heads tracked. /opt/fv/bin/python prep2.py"""
import cv2,glob,numpy as np,mediapipe as mp,os
c=cv2.VideoCapture(glob.glob('/tmp/cv/a-loving-couple-in-a-city*.mp4')[0]);seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1);os.makedirs('/tmp/w69/pr2',exist_ok=True);n=270
ps=[mp.solutions.pose.Pose(static_image_mode=False,model_complexity=1) for _ in(0,1)];BX=((950,1920),(250,1150));H=[[],[]]
for i in range(n):
    ok,f=c.read()
    if not ok:break
    m=seg.process(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).segmentation_mask;cv2.imwrite(f'/tmp/w69/pr2/m{i:03d}.png',(m*255).astype(np.uint8));cv2.imwrite(f'/tmp/w69/pr2/f{i:03d}.jpg',f,[1,97])
    for k,(a,b) in enumerate(BX):
        r=ps[k].process(cv2.cvtColor(f[:,a:b],cv2.COLOR_BGR2RGB));H[k].append([[p.x*(b-a)+a,p.y*1080] for p in r.pose_landmarks.landmark[:13]] if r.pose_landmarks else np.full((13,2),np.nan))
H=np.array(H);np.save('/tmp/w69/pose2.npy',H);print(H.shape,np.isfinite(H[:,:,0,0]).sum(1))
for i in(0,60,100,140,200,260):print(i,H[1][i][[0,7,8]].round().tolist(),H[0][i][[0,7,8]].round().tolist())

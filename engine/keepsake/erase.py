"""the couple in the frame: she is there, his head is only blank paper. /opt/fv/bin/python erase.py"""
import cv2,glob,numpy as np,mediapipe as mp,os
c=cv2.VideoCapture(glob.glob('/tmp/cv/a-loving-couple-in-a-city*.mp4')[0]);seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1);os.makedirs('/tmp/w69/pr',exist_ok=True)
S0=8.45;n=int(2.75*24);c.set(1,int(S0*24));F=[]
for i in range(n):
    ok,f=c.read()
    if ok:F.append(f)
print(len(F))
fd=mp.solutions.pose.Pose(static_image_mode=False,model_complexity=1);H=[]
for f in F:
    q=f[0:1080,1100:1920];r=fd.process(cv2.cvtColor(q,cv2.COLOR_BGR2RGB))
    H.append([[p.x*820+1100,p.y*1080] for p in r.pose_landmarks.landmark[:13]] if r.pose_landmarks else np.full((13,2),np.nan))
H=np.array(H);print('pose',np.isfinite(H[:,0,0]).sum(),H[0][[0,7,8,9,11,12]].round(),H[-1][[0,8]].round());np.save('/tmp/w69/pose.npy',H)
r=np.random.default_rng(3);N=np.zeros((1080,1920),'f4')
for k,a in((60,.5),(24,.3),(9,.2)):N+=a*cv2.resize(r.uniform(0,1,(1080//k+2,1920//k+2)).astype('f4'),(1920,1080),interpolation=cv2.INTER_CUBIC)
for i,f in enumerate(F):
    m=seg.process(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).segmentation_mask;cv2.imwrite(f'/tmp/w69/pr/m{i:03d}.png',(m*255).astype(np.uint8));cv2.imwrite(f'/tmp/w69/pr/f{i:03d}.jpg',f,[1,97])
cv2.imwrite('/tmp/w69/c.jpg',np.vstack([cv2.resize(np.hstack([F[k],cv2.cvtColor(cv2.imread(f'/tmp/w69/pr/m{k:03d}.png',0),cv2.COLOR_GRAY2BGR)]),(1280,360)) for k in(0,len(F)-1)]))

# 2D path of her face (similarity from landmarks) that the twelve doors follow. /opt/fv/bin/python hairlock.py
import sys,mediapipe as mp,numpy as np,cv2,glob,json
from mediapipe.tasks.python import vision,BaseOptions
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1,min_face_detection_confidence=.2,min_face_presence_confidence=.2,min_tracking_confidence=.2))
K=[33,133,234,93,132,58,172,168,6,197,127,162,54,103,50,205]
SH=sys.argv[1];R=[]
for i,p in enumerate(sorted(glob.glob('bg/'+SH+'/*.jpg'))):
    im=cv2.copyMakeBorder(cv2.imread(p),300,0,0,300,cv2.BORDER_REPLICATE);h,w=im.shape[:2]
    r=D.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,4)),int(i*1000/60))
    R.append(np.array([[r.face_landmarks[0][k].x*w,r.face_landmarks[0][k].y*h-300] for k in K]) if r.face_landmarks else None)
ok=[i for i,x in enumerate(R) if x is not None];print(len(ok),len(R),'first',ok[0]);A=np.array([R[min(ok,key=lambda j:abs(j-i))] for i in range(len(R))])
ref=A[30];O=[]
c=np.median(ref,0)
B=np.load('/tmp/brow.npy') if 0 else np.median(ref[[K.index(168),K.index(54)]],0)
for a in A:
    M,_=cv2.estimateAffinePartial2D(ref.astype(np.float32),a.astype(np.float32),method=cv2.LMEDS);q=M@np.array([*B,1]);O.append([np.log(np.hypot(M[0,0],M[1,0]))*.6,np.arctan2(M[1,0],M[0,0])*.6,*q])
P=np.array(O)
for k in range(4):P[:,k]=cv2.GaussianBlur(cv2.medianBlur(P[:,k].astype(np.float32).reshape(-1,1),5).astype(float),(1,25),0,borderType=cv2.BORDER_REPLICATE).ravel()
json.dump(P.round(5).tolist(),open(SH+'.json','w'));print(c,P[::15].round(3))

# s01: her 3D face, frame by frame -> pose of the skull. /opt/fv/bin/python lock.py
import mediapipe as mp,numpy as np,cv2,glob
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from mediapipe.tasks.python import vision,BaseOptions
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1,min_face_detection_confidence=.3,min_face_presence_confidence=.3,min_tracking_confidence=.3))
K={468:(-.325,0,.625,3),473:(.325,0,.625,3),168:(0,.05,.72,3),6:(0,-.03,.76,2),1:(0,-.27,.86,1),152:(0,-1.05,.58,2),61:(-.22,-.585,.64,1.),291:(.22,-.585,.64,1.),10:(0,.66,.62,1),234:(-.78,-.16,-.02,1),454:(.78,-.16,-.02,1)}
Q=np.array([K[k] for k in K]);v=None;R=[]
for i,p in enumerate(sorted(glob.glob('bg/s01/*.jpg'))):
    im=cv2.imread(p)[:1555];im=cv2.copyMakeBorder(im,260,0,0,0,cv2.BORDER_REPLICATE)
    r=D.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,4)),int(i*1000/60))
    if not r.face_landmarks: R.append(None);continue
    L=r.face_landmarks[0];h,w=im.shape[:2];C=np.array([[L[k].x*w,-(L[k].y*h-260)] for k in K])
    f=lambda v:(((np.exp(v[3])*(Ro.from_euler('yxz',v[:3]).as_matrix()@Q[:,:3].T).T)[:,:2]+v[4:6]-C)*Q[:,3:]**.5).ravel()
    best=min((least_squares(f,np.clip(s,[-1.5,-.7,-.7,4.9,-600,-1900],[1.5,.7,.7,6.6,1500,500]),loss='soft_l1',f_scale=8,x_scale=[.1,.1,.1,.1,30,30],bounds=([-1.6,-.8,-.8,4.8,-700,-2000],[1.6,.8,.8,6.7,1600,600])) for s in ([v] if v is not None else [])+[[a,0,0,np.log(330.),300,-400] for a in (.4,.9,1.2)]),key=lambda q:q.cost);v=best.x;R.append([*v,np.sqrt(best.cost/len(K))])
ok=[i for i,r in enumerate(R) if r];print(len(ok),'of',len(R));A=np.array([R[min(ok,key=lambda j:abs(j-i))] for i in range(len(R))])
for a in range(6): A[:,a]=cv2.GaussianBlur(A[:,a].reshape(-1,1),(1,25),0,borderType=cv2.BORDER_REPLICATE).ravel()
np.save('lock.npy',A);print(np.degrees(A[::30,:3]).round(),np.exp(A[::30,3]).round(),A[::30,4:].round(1))

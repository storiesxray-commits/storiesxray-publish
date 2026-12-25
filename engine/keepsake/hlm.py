import cv2,glob,sys,mediapipe as mp,numpy as np;sys.path.insert(0,'/tmp/w69')
import takes69 as K
k='r24';a,b,c,src=K.T[k][:4];n=int(np.ceil((b-a)*24))+2;cap=cv2.VideoCapture(glob.glob('/tmp/cv/'+c+'*.mp4')[0]);h=mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=1,model_complexity=1,min_detection_confidence=.12);J=[]
for i in range(-14,n+14):
    cap.set(1,int(src*24)+i);f=cap.read()[1][:,300:1700];C=[]
    for g in(.5,.6,.7):
        r=h.process(cv2.cvtColor((255*(f/255.)**g).astype(np.uint8),cv2.COLOR_BGR2RGB))
        if r.multi_hand_landmarks:
            P=np.array([[p.x*1400+300,p.y*1080] for p in r.multi_hand_landmarks[0].landmark])
            if P[0,0]<P[5,0]<P[8,0]:C.append(P)
    J.append(np.median(C,0) if C else np.full((21,2),np.nan))
J=np.array(J);print('ok',np.isfinite(J[:,0,0]).sum(),len(J));M=np.nanmedian(J,0);D=np.nanmedian(J-M,1);D=np.where(np.isfinite(D),D,0);kk=np.ones(9)/9;D=np.stack([np.convolve(np.pad(D[:,q],4,'edge'),kk,'valid') for q in(0,1)],1);O=[]
for i in range(n):
    A=K.aff(k,min(i/(n-1),1));P=M+D[i+14];O.append(P@A[:,:2].T+A[:,2])
np.save('/tmp/w69/h24.npy',np.array(O,'f4'))

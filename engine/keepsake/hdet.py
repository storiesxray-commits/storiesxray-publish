import cv2,glob,mediapipe as mp,numpy as np
c=cv2.VideoCapture(glob.glob('/tmp/cv/elderly-man-writ*.mp4')[0]);h=mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=2,model_complexity=1,min_detection_confidence=.12)
for t in(2,7,8,9.5,12):
    c.set(1,int(t*24));f=c.read()[1]
    for g in(.35,.5,.7):
        for (x0,y0,x1,y1) in((0,0,1920,1080),(500,200,1500,1080),(300,0,1700,1080)):
            q=(255*(f[y0:y1,x0:x1]/255.)**g).astype(np.uint8)
            for fl in(0,1):
                r=h.process(cv2.cvtColor(q[:,::-1].copy() if fl else q,cv2.COLOR_BGR2RGB))
                if r.multi_hand_landmarks:
                    for l in r.multi_hand_landmarks:P=np.array([[p.x,p.y] for p in l.landmark]);print(t,g,(x0,x1),fl,'wrist',P[0].round(2),'mcp5',P[5].round(2),'tip8',P[8].round(2),'mcp17',P[17].round(2))

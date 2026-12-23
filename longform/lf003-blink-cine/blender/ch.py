import cv2,numpy as np,sys,pickle
R=pickle.load(open('/tmp/b/n.pkl','rb')); L=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2]!='all' else range(len(R)); o=[]
for i in L:
    r=R[i]; c=cv2.VideoCapture(f"/tmp/b/V/f{r['st']:06d}.mp4"); n=int(c.get(7)); c.set(1,int(n*.6)); ok,f=c.read()
    if not ok: f=np.zeros((1080,1920,3),np.uint8)
    f=cv2.resize(f,(320,180),interpolation=3); cv2.putText(f,f"{i} {r['st']/24:.0f}s",(4,14),0,.42,(0,255,255),1); o.append(f)
while len(o)%6: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+6]) for i in range(0,len(o),6)]))

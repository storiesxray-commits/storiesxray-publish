import sys,cv2,numpy as np,os
A=sys.argv[:]; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U,math
sys.argv=A
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; k=int(sys.argv[4]) if len(sys.argv)>4 else 3; o=[]
for i in range(a,b):
    p=f'/tmp/b/V/f{max(0,math.ceil(U.C[i][0]*24-1e-6)):06d}.mp4'
    if not os.path.exists(p): continue
    c=cv2.VideoCapture(p); n=int(c.get(7))
    for j in range(k):
        c.set(1,int((n-1)*j/max(1,k-1))); r,f=c.read()
        if r: f=cv2.resize(f,(400,225),interpolation=3); cv2.putText(f,f'{i}',(5,16),0,.5,(0,255,255),1); o.append(f)
nc=6
while len(o)%nc:o.append(o[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(o[j:j+nc]) for j in range(0,len(o),nc)]),[1,85])

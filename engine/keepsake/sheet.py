import sys,cv2,numpy as np
sys.argv=[sys.argv[0],'x']+sys.argv[1:]
import film
a,b,n=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);o=[]
for i in range(n):
    t=a+(b-a)*i/(n-1);f=cv2.resize(film.frame(t),(226,402),interpolation=cv2.INTER_AREA);cv2.putText(f,f'{t:.2f}',(5,20),0,.6,(0,255,255),2);o.append(f)
while len(o)%8:o.append(o[0]*0)
cv2.imwrite(sys.argv[5],np.vstack([np.hstack(o[i:i+8]) for i in range(0,len(o),8)]))

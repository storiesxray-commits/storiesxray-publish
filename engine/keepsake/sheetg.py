import sys,cv2,numpy as np
T=[float(x) for x in sys.argv[1].split(',')];p=sys.argv[2];sys.argv=['x','x']
import film,os;K=os.environ["K"]
o=[]
for t in T:
    f=cv2.resize(film.get(K,t),(226,402),interpolation=cv2.INTER_AREA);cv2.putText(f,f'{t:.2f}',(5,20),0,.6,(0,255,255),2);o.append(f)
while len(o)%8:o.append(o[0]*0)
cv2.imwrite(p,np.vstack([np.hstack(o[i:i+8]) for i in range(0,len(o),8)]))

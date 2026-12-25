# sheet.sh out.jpg cols files...
o=$1;c=$2;shift 2;python3 - "$o" "$c" "$@" <<'P'
import sys,cv2,numpy as np
o,c,*f=sys.argv[1:];c=int(c);I=[cv2.resize(cv2.imread(x),(360,640),interpolation=cv2.INTER_AREA) for x in f]
for i,x in zip(I,f): cv2.putText(i,x.split('/')[-1][:-4],(6,20),0,.5,(0,255,255),1)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
P

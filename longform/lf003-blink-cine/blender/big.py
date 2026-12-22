import sys; names=sys.argv[1].split(','); out=sys.argv[2]; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U,cv2,numpy as np
o=[]
for q in names:
    n,_,k=q.partition('#'); k=int(k or 0); L=[(a,b) for a,b in zip(U.C,U.C[1:]) if a[1]==n]
    if not L: continue
    a,b=L[min(k,len(L)-1)]; x=cv2.resize(U.frame(a[0]+(b[0]-a[0])*.6),(800,450),interpolation=3); cv2.putText(x,q,(8,26),0,.7,(255,255,0),2); o.append(x)
while len(o)%3:o.append(o[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(o[j:j+3]) for j in range(0,len(o),3)])[...,::-1],[1,86])

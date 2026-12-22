import sys; sys.path.insert(0,'/tmp/b'); from post import *
o=[]
for n in sys.argv[1:]:
    n,e=(n.split(':')+['1'])[:2]
    import os
    if not os.path.exists('/tmp/b/P/'+n+'.exr'): continue
    c,z=load('/tmp/b/P/'+n); c=cv2.resize(c,(800,450),interpolation=cv2.INTER_AREA if c.shape[1]>800 else 1); o.append(finish(bloom(c,1.,.1),float(e),1.16,1.05))
while len(o)%3: o.append(o[-1]*0)
cv2.imwrite('/tmp/b/p.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)])[...,::-1],[1,88])

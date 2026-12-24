import sys;sys.path.insert(0,'/tmp/b')
from people import *; import numpy as np,math
boot(); s=scene(bounces=2); Y=[]
for k in range(16):
    e=person(walk(2*math.pi*k/16,33,18),male=1,top=(.3,.2,.1),seed=171,shoes=(.13,.07,.035),sub=0); o=next(o for o in e.children if o.name.startswith('shoe')); v=np.array([q.co[:] for q in o.data.vertices]); lo=v[:,2].min(); best=min((-1,1),key=lambda sd:v[v[:,0]*sd>0][:,2].min()); Y.append((best,round(float(v[v[:,0]*best>0][:,1].mean()),3)))
print('Y (played backwards)',Y[::-1])

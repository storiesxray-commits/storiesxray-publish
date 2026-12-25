from shots69 import *
from shots69 import _S
F=F_('ms37',lambda:A('moon',()))
P=mi.traverse(F.S.sc);sh=im('torn').shape
for x in P.keys():
    if x.endswith('.data') and tuple(getattr(P[x],'shape',()))[:2]==sh[:2]:
        a=np.array(P[x]);print(x,type(P[x]),a.shape,a.dtype,a.mean(),a.max(),a[100,100])

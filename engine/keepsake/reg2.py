import numpy as np,cv2
PB=np.load('pb.npy');C0=np.float32([[0,0],[1000,0],[1000,885],[0,885]])
c={66.25:[[-19,276],[1270,419],[1142,1559],[-146,1416]],66.5:[[-13,278],[1272,422],[1144,1559],[-141,1414]],66.7:[[-33,253],[1323,401],[1192,1601],[-164,1453]],66.8:[[-53,223],[1384,378],[1247,1651],[-191,1496]],66.9:[[-74,179],[1472,350],[1321,1718],[-225,1547]]}
i=lambda t:int(round((t-66.2)*60));Q=np.mean([cv2.perspectiveTransform(np.float32(v)[None],cv2.getPerspectiveTransform(np.float32(PB[i(t)]),C0))[0] for t,v in c.items()],0);print(Q)
np.save('pb2.npy',np.array([cv2.perspectiveTransform(np.float32(Q)[None],cv2.getPerspectiveTransform(C0,np.float32(p)))[0] for p in PB]))
import re
L=[l.split() for l in open('regA.txt')]
T=np.array([float(l[0]) for l in L]);V=np.array([[float(x) for x in l[1:]] for l in L]);k=[j for j in range(len(T)) if abs(T[j]-66.74)>.01];np.save('pa2.npy',np.polyfit(T[k]-66.5,V[k],1))

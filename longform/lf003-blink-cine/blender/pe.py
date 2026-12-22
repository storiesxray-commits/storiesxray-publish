import film as F, cv2, numpy as np
o=[F.frame(t) for t in(.3,1.0)]
for x in (F.eye(.3,.3,1.1,F.world('viking',1)),F.eye(1.,.6),F.eye(1.,.85),F.eye(1.,1)): o.append(F.finish(F.bloom(x,1.,.12),**F.G['eye']))
for t in (.5,): o.append(F.finish(F.bloom(F.world('bed',t),.7,.12,1.,(.8,.92,1)),**F.G['bed']))
o=[cv2.resize(q,(640,360),interpolation=3) for q in o]; o+= [o[0]*0]*(9-len(o))
cv2.imwrite('p.jpg',np.vstack([np.hstack(o[i:i+3]) for i in(0,3,6)])[...,::-1])

import film as F, cv2, numpy as np, sys
n=sys.argv[1]; o=[]
for t in map(float,sys.argv[2].split(',')):
    x=F.finish(F.bloom(F.world(n,t),1.,.12,1.,(1,.9,.75)),**F.G[n]).astype(np.float32)/255
    if n=='viking': F.card(x,1,.0,3,'COAST OF ENGLAND','AD 876',.17)
    o.append(cv2.resize((np.clip(x,0,1)*255).astype(np.uint8),(960,540),interpolation=3))
cv2.imwrite('/tmp/b/p.jpg',np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)])[...,::-1])

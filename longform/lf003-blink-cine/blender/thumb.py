import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U, film as F, cv2, numpy as np
from PIL import Image
def base(refl,z,p=(0,0)):
    c=F.eye(0.,0,z,refl,1.0); return U.finish(U.bloom(c,1.,.12,1.,(1,.88,.72)),seed=1,**dict(U.GRD['eye'],vig=.35,exp=1.45,sat=1.18)).astype(np.float32)/255
def txt(x,lines):
    for t,sz,cx,cy,col in lines: F.paste(x,F.glyph(t,sz,col),cx,cy,1.)
    return x
o={}
x=base(F.world('viking',1.6),1.45); o['a']=txt(x.copy(),[('DON\'T',250,430,200,(255,255,255)),('BLINK',330,1330,900,U.MINT)])
x=base(F.world('dino',1.3),1.45); o['b']=txt(x.copy(),[('1 BLINK',230,480,180,(255,255,255)),('66 MILLION YEARS',178,960,935,U.MINT)])
m=F.world('molten',1.2); y=U.finish(U.bloom(U.crop(m,.62,.36,1.5),1.,.12,1.,(1,.6,.35)),seed=1,**dict(U.grade('molten'),exp=1.5)).astype(np.float32)/255; y=np.ascontiguousarray(F.lids(y,.34,3)); o['c']=txt(y,[('BLINK 11',250,960,860,(255,255,255))])
for k,v in o.items(): cv2.imwrite(f'/tmp/b/th_{k}.jpg',cv2.resize((np.clip(v,0,1)*255).astype(np.uint8),(1280,720),interpolation=3)[...,::-1],[1,92])
cv2.imwrite('/tmp/b/p0.jpg',np.hstack([cv2.resize((np.clip(v,0,1)*255).astype(np.uint8),(800,450),interpolation=3) for v in o.values()])[...,::-1])

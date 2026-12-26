import cv2,numpy as np,glob,os
F=[cv2.imread(f) for f in sorted(glob.glob("hf/*.png"))]; H,W=1920,1080
g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),5).astype(np.float32)
R=F[38]; m=np.zeros((H,W),np.uint8); m[200:1250]=255
def al(f):
    M=np.eye(2,3,dtype=np.float32); c,M=cv2.findTransformECC(g(R),g(f),M,cv2.MOTION_AFFINE,(3,200,1e-6),m,5); return c,M
Ms={i:al(F[i]) for i in range(39,54,2)}
A=np.array([[1,i-38]+[*M.ravel()] for i,(c,M) in Ms.items()]); k=A[:,1]; I=np.eye(2,3).ravel(); slope=((A[:,2:]-I)*k[:,None]).sum(0)/(k**2).sum(); print("cc",[round(float(c),3) for c,_ in Ms.values()]); print("deriva por cuadro",slope.round(5))
St=np.stack([cv2.warpAffine(F[i],Ms[i][1],(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for i in Ms]+[R]); base=np.percentile(St,20,axis=0).astype(np.float32)   # the sparks move, the bones do not
L=base.max(2)/255; L=cv2.GaussianBlur(L,(0,0),1.0); dim=np.clip(L,0,1); dim=dim*(1-.45*np.clip((dim-.45)/.5,0,1)); off=np.stack([dim*143,dim*152,dim*88],2)*.80+np.float32([5,6,3])*.6
LN={6:1180,7:1177,8:1169,9:1156,10:1137,11:1115,12:1088,13:1057,14:1023,15:986,16:946,17:903,18:858,19:811,20:763,21:713,22:663,23:611,24:560,25:508,26:457,27:406,28:357,29:308,30:261,31:216,32:173,33:134,34:97,35:62,36:32,37:5}
os.makedirs("ho",exist_ok=True); rng=np.random.default_rng(3); y=np.arange(H,dtype=np.float32)[:,None]
for i,f in enumerate(F):
    o=f.astype(np.float32)
    if i in LN:
        Mi=(I+slope*(i-38)).reshape(2,3).astype(np.float32); a=cv2.warpAffine(off,Mi,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        # the light of the line falls on the bones just above it
        near=np.exp(-np.clip(LN[i]-y,0,None)/110)[...,None]; a=a*(1+1.1*near)+near*np.float32([20,24,10])*.5+rng.normal(0,1.6,(H,W,1)).astype(np.float32)
        q=np.clip((LN[i]-5-y)/7+.5,0,1)[...,None]; o=o*(1-q)+a*q
    cv2.imwrite(f"ho/{i:03d}.png",np.clip(o+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
S=[cv2.resize(cv2.imread(f"ho/{i:03d}.png"),(360,640),interpolation=cv2.INTER_AREA) for i in (5,6,10,14,18,22,26,30,36,38)]; cv2.imwrite("ho.jpg",np.vstack([np.hstack(S[:5]),np.hstack(S[5:])]))

"""Locks the handheld take to one frame (F8), completes the wall above it, and cleans the matte. pA,mA -> sA (1920x1980: 900 rows of wall on top), sM"""
import cv2,numpy as np,os
os.makedirs('sA',exist_ok=True);os.makedirs('sM',exist_ok=True); EXT=900; Z=8
F=[cv2.imread(f'pA/{i:04d}.jpg') for i in range(216)]; g0=cv2.cvtColor(F[Z],cv2.COLOR_BGR2GRAY)
roi=np.zeros_like(g0); roi[0:440,500:860]=255; roi[0:250,940:1360]=255; roi[540:730,1540:1700]=255
p0=cv2.goodFeaturesToTrack(g0,500,.01,8,mask=roi); M=[None]*216; M[Z]=np.float64([[1,0,0],[0,1,0]])
def go(seq):
    p=p0.copy(); ok=np.ones(len(p),bool); a=g0
    for i in seq:
        b=cv2.cvtColor(F[i],cv2.COLOR_BGR2GRAY); q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=3); ok&=s[:,0]>0; p=q; a=b
        M[i],_=cv2.estimateAffinePartial2D(p[ok],p0[ok],ransacReprojThreshold=1.5)
go(range(Z+1,216)); go(range(Z-1,-1,-1))
A=np.stack(M); k=cv2.getGaussianKernel(7,1.6)[:,0]; A=np.stack([np.tensordot(k,A[np.clip(np.arange(i-3,i+4),0,215)],1) for i in range(216)]); print('shift first/last',A[0,:,2],A[-1,:,2],'scale',A[-1,0,0])
# the wall above, in F8 coordinates
f=F[Z].astype(np.float32); row=f[3:12].mean(0); x=np.arange(1920); bad=((x>500)&(x<880))|((x>885)&(x<1185)); r=np.stack([cv2.GaussianBlur(np.interp(x,x[~bad],row[~bad,c])[None].astype(np.float32),(0,0),14)[0] for c in range(3)],1)
ext=np.zeros((EXT,1920,3),np.float32); rng=np.random.default_rng(4)
for y in range(EXT):
    Y=EXT-y; sh=np.where(x>1150,1.4*Y*np.clip((x-1150)/250.,0,1),0); xs=np.clip(x+sh,0,1919); ext[y]=np.stack([np.interp(xs,x,r[:,c]) for c in range(3)],1)*(1-.10*min(Y/700.,1))
ext=cv2.GaussianBlur(ext,(0,0),5)
def soft(cx,cy,R,w=1.3): yy,xx=np.mgrid[0:EXT,0:1920]; return np.clip((R-np.hypot(xx-cx,(yy-EXT)-cy))/w+.5,0,1)[...,None]
yy,xx=np.mgrid[0:EXT,0:1920]; Y=(yy-EXT).astype(np.float32); X=xx.astype(np.float32)
bd=((x>520)&(x<856))|((x>898)&(x<1170)); r2=np.stack([cv2.GaussianBlur(np.interp(x,x[~bd],row[~bd,c])[None].astype(np.float32),(0,0),5)[0] for c in range(3)],1); mm=np.exp(Y/55.)[...,None]; ext=ext*(1-mm)+r2[None]*mm
a=soft(933,-76,80); hl=np.exp(-((X-905)**2+(Y+105)**2)/900.)[...,None]; ext=ext*(1-a)+(np.float32([150,128,150])*(.62+.25*np.clip(-(Y+40)/120,0,1)[...,None])+60*hl)*a
B=(1055.5,57.,99.)                                                 # the red balloon the take cuts: its own lower half, turned round
m=soft(*B); ch=lambda q:np.sqrt(np.maximum(B[2]**2-(q-B[1])**2,1)); half=cv2.remap(F[Z],np.float32(B[0]+(X-B[0])*ch(-Y)/ch(Y)),np.float32(-Y+2),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ext=ext*(1-m)+half*m
pts=np.float32([[540,0],[842,38]]); d=np.float32([302,38])        # top edge of the picture frame
fr=np.zeros((EXT,1920),np.uint8); cv2.fillPoly(fr,[np.int32([[541,EXT+2],[541,EXT-2],[560,EXT],[560,EXT+2]])],255); fr=cv2.GaussianBlur(fr,(0,0),.8)[...,None]/255.; ext=ext*(1-fr)+np.float32([14,13,14])*fr
can=np.vstack([ext,f]); can[:EXT]+=rng.normal(0,1.2,(EXT,1920,1))
cv2.imwrite('can.jpg',can)
for i in range(216):
    D=A[i].copy(); D[1,2]+=EXT; w=cv2.warpAffine(F[i],D,(1920,EXT+1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); v=cv2.warpAffine(np.full((1080,1920),255,np.uint8),D,(1920,EXT+1080)); v=cv2.erode(v,np.ones((9,9)),borderValue=255)
    e=cv2.GaussianBlur(v.astype(np.float32)/255,(0,0),3)*(v>0); top=np.zeros_like(e); top[:EXT+200]=1; e=np.where(top>0,e,1)[...,None]; s=slice(EXT+2,EXT+60)
    o=can*(1-e)+w*e; cv2.imwrite(f'sA/{i:04d}.jpg',np.uint8(np.clip(o,0,255)),[1,97])
    q=cv2.warpAffine(cv2.imread(f'mA/{i:04d}.png',0),A[i],(1920,1080)).astype(np.float32)/255; z=np.uint8(np.clip(w[EXT:],0,255)); L=cv2.GaussianBlur(z.max(2),(0,0),2)
    dk=np.uint8((L<46)); dk[:640]=0; dk[:,:0]=0; dk[:,1050:]=0; dk=cv2.morphologyEx(cv2.morphologyEx(dk,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((25,25))); n,l,st,_=cv2.connectedComponentsWithStats(dk)
    if n>1: q=np.maximum(q,cv2.GaussianBlur(np.float32(l==1+st[1:,4].argmax()),(0,0),1.1))
    q[:,:750]=np.maximum(q[:,:750]*(np.arange(1080)[:,None]>640),0); yl=np.interp(x,[0,250,1000,1060,1920],[790,790,800,800,875])[None]; yr=np.arange(1080)[:,None]; q=np.maximum(q,np.where(x[None]<1060,np.clip((yr-yl)/3,0,1),0)); q[870:]=np.maximum(q[870:],1)*(1); q[930:]=0
    cv2.imwrite(f'sM/{i:04d}.png',np.uint8(q*255))

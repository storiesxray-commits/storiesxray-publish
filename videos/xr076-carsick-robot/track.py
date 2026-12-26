import cv2,numpy as np
pose=np.load('/home/claude/w/pose.npy'); f=pose[0]; R=cv2.Rodrigues(pose[1:4])[0]; t=pose[4:7]
K=np.array([[f,0,1920],[0,f,1080],[0,0,1.]]); s4=np.diag([.25,.25,1.])
# plane z=zp of the wheel -> image (at 960x540); rectified 256 px square covering +-.62 R
def Hm(zp,ext=.62,n=256): 
    A=np.array([[2*ext/n,0,-ext],[0,2*ext/n,-ext],[0,0,1.]]); return s4@K@np.c_[R[:,0],R[:,1],R[:,2]*zp+t]@A
c=cv2.VideoCapture('/home/claude/w/proxy.mp4'); F=[]
while 1:
    ok,x=c.read()
    if not ok: break
    F.append(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY))
ref=F[435]; m=np.zeros_like(ref); 
for a,b,cc,d in ((0,300,240,330),(480,330,960,540),(230,215,330,300)): m[b:d,a:cc]=255
cv2.fillPoly(m,[np.array([[190,0],[260,0],[560,220],[560,300],[640,320],[470,215]])],255)
m[330:,610:]=0; m[250:345,730:860]=255
P=cv2.goodFeaturesToTrack(ref,300,.004,6,mask=m); print(len(P))
AF=[]
for i,g in enumerate(F):
    q,st,_=cv2.calcOpticalFlowPyrLK(ref,g,P,None,winSize=(31,31),maxLevel=3); b,s2,_=cv2.calcOpticalFlowPyrLK(g,ref,q,None,winSize=(31,31),maxLevel=3)
    ok=(st[:,0]==1)&(np.linalg.norm(b-P,axis=2)[:,0]<.7)
    A,inl=cv2.estimateAffinePartial2D(P[ok],q[ok],ransacReprojThreshold=1.2); AF.append(A if A is not None else AF[-1])
AF=np.array(AF); print('drift px@4K',AF[::60,:,2].round(1).tolist())
# rotation by polar correlation of the rectified hub
def pol(i,zp=.0):
    A=np.vstack([AF[i],[0,0,1]]); H=A@Hm(zp); r=cv2.warpPerspective(F[i],H,(256,256),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    e=cv2.createCLAHE(3,(4,4)).apply(r); gx=cv2.Sobel(e,cv2.CV_32F,1,0);gy=cv2.Sobel(e,cv2.CV_32F,0,1); mag=cv2.magnitude(gx,gy)
    p=cv2.warpPolar(cv2.GaussianBlur(np.minimum(mag,300),(0,0),1.5),(100,720),(128,128),110,cv2.WARP_POLAR_LINEAR)[:,12:]; return r,(p-p.mean())/(p.std()+1e-6)
ang=np.zeros(len(F)); r0,_=pol(300)
prev=300
def step(a,b):  # b relative to a
    pa,pb=pol(a)[1],pol(b)[1]; best=(-1,0)
    for s in range(-60,61): 
        v=(np.roll(pa,s,0)*pb).mean(); best=max(best,(v,s))
    return best
KEY=5
idx=list(range(300,600,KEY)); a=0; ang2={300:0.}
for i in idx[1:]:
    v,s=step(i-KEY,i); a+=s*.5; ang2[i]=a
print({k:v for k,v in ang2.items()})
cv2.imwrite('/home/claude/w/rect.jpg',np.hstack([pol(i)[0] for i in (300,330,345,360,375,390,435,500,520,540,560)]))
np.savez('/home/claude/w/track.npz',AF=AF,k=np.array(list(ang2)),a=np.array(list(ang2.values())))
print('---- logo')
r=pol(300)[0]; b=(r>120).astype(np.uint8); n,l,s,cen=cv2.connectedComponentsWithStats(b)
k=[k for k in range(1,n) if 60<cen[k][0]*2 and 30<cen[k][0]<100 and 100<cen[k][1]<190 and s[k][4]>100]; k=max(k,key=lambda k:s[k][4]); x0,y0=cen[k]; T0=r[int(y0)-40:int(y0)+40,int(x0)-40:int(x0)+40].astype(np.float32)
TT=[]
for a in np.arange(-20,110,1.): 
    M=cv2.getRotationMatrix2D((40,40),-a,1); q=cv2.warpAffine(T0,M,(80,80),borderMode=cv2.BORDER_REFLECT)[12:68,12:68]; TT.append(q)
AN=np.arange(-20,110,1.); out=[]
for i in range(len(F)):
    g=pol(i)[0].astype(np.float32); g=g[60:220,10:250]
    v=[cv2.minMaxLoc(cv2.matchTemplate(g,q,cv2.TM_CCOEFF_NORMED))[1] for q in TT[::4]]; j=int(np.argmax(v))*4
    w=[(cv2.minMaxLoc(cv2.matchTemplate(g,TT[z],cv2.TM_CCOEFF_NORMED))[1],z) for z in range(max(0,j-4),min(len(TT),j+5))]; out.append((AN[max(w)[1]],max(w)[0]))
out=np.array(out); from scipy.ndimage import median_filter,gaussian_filter1d
a=gaussian_filter1d(median_filter(out[:,0],7),2.0); print([(i,round(a[i],1),round(out[i,1],2)) for i in range(0,len(F),20)]); print(a[390:560:6].round(1))
np.savez('/home/claude/w/track.npz',AF=np.array([gaussian_filter1d(AF[:,p,q],.8) for p in range(2) for q in range(3)]).T.reshape(-1,2,3),a=a)

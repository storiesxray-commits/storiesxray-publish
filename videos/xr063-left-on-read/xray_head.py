import cv2,numpy as np,subprocess,sys
cap=cv2.VideoCapture('c/s06b.mp4'); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
print(len(F)); W,H=1080,1920; g0=cv2.cvtColor(F[0],cv2.COLOR_BGR2GRAY); mk=np.zeros_like(g0); cv2.ellipse(mk,(330,560),(270,330),0,0,360,255,-1); cv2.ellipse(mk,(880,690),(130,170),0,0,360,255,-1); mk[cv2.GaussianBlur(g0,(0,0),4)>150]=0
cl=cv2.createCLAHE(4,(8,8)); eq=lambda f: cl.apply(cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.5)); p=cv2.goodFeaturesToTrack(eq(F[0]),160,.01,16,mask=mk); prev=eq(F[0]); q=p.copy(); ids=np.arange(len(p)); M=[np.float32([[1,0,0],[0,1,0]])]
for f in F[1:]:
    g=eq(f); n,st,_=cv2.calcOpticalFlowPyrLK(prev,g,q,None,winSize=(45,45),maxLevel=4); bk,s2,_=cv2.calcOpticalFlowPyrLK(g,prev,n,None,winSize=(45,45),maxLevel=4); k=(st[:,0]==1)&(np.linalg.norm((bk-q)[:,0],axis=1)<1.5); q,ids=n[k],ids[k]; A,_=cv2.estimateAffinePartial2D(p[ids],q,ransacReprojThreshold=5); prev=g
    if A is not None: sc=np.hypot(A[0,0],A[1,0]); an=np.arctan2(A[1,0],A[0,0]); sc=1+.5*(sc-1); c0=p[ids].mean(0)[0]; c1=q.mean(0)[0]; R=sc*np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]); A=np.hstack([R,(c1-R@c0)[:,None]])
    M.append(np.float32(A) if A is not None else M[-1])
print('kept',len(ids),'of',len(p))
M=np.array(M); ke=np.exp(-.5*(np.arange(-8,9)/3.5)**2); ke/=ke.sum(); P=np.pad(M,((8,8),(0,0),(0,0)),'edge'); M=np.stack([np.stack([np.convolve(P[:,r,c],ke,'valid') for c in range(3)],-1) for r in range(2)],1).astype(np.float32); print(M[-1])
CX,CY,SW=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); lut=np.zeros((1,256,3),np.uint8); x=np.linspace(0,1,256)[:,None]; mint=np.array([219.,232,134]); ink=np.array([24.,17,11]); lut[0]=np.clip(ink*(1-x)+mint*x**1.1,0,255)
w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','11','-pix_fmt','yuv420p','c/s06.mp4'],stdin=subprocess.PIPE); sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
for i in range(72):
    t=i/30; f=F[min(i,len(F)-1)]; m=M[min(i,len(M)-1)]; g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); b=cv2.GaussianBlur(g,(0,0),1.4); e=cv2.convertScaleAbs(cv2.Laplacian(b,cv2.CV_16S,ksize=5),alpha=.55); gx=cv2.magnitude(cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1)); v=cv2.addWeighted(g,.55,cv2.convertScaleAbs(gx,alpha=1.1),.65,0); v=cv2.addWeighted(v,1,e,.35,0); v=(v*(1-.58*cv2.GaussianBlur(g,(0,0),20).astype(np.float32)/255)).astype(np.uint8); X=cv2.LUT(cv2.merge([v]*3),lut).astype(np.float32)
    B=cv2.imread(f'../brain/{i+1:04d}.jpg').astype(np.float32)/255; B=B[:,::-1]; B=np.clip(B-.03,0,1)**1.55*1.05; s=SW/900.; A=np.float32([[s,0,CX-450*s],[0,s,CY-340*s]]); T=(np.vstack([m,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2]; B=cv2.warpAffine(B,T.astype(np.float32),(W,H),flags=cv2.INTER_AREA)
    X=255*(1-(1-np.clip(X/255*1.5*(1-.55*B.max(2,keepdims=True)),0,1))*(1-B)); y=H-(H+60)*sm(.32,1.22,t); Y=np.arange(H)[:,None]; a=np.clip((Y-y)/2.,0,1)[...,None]; o=f*(1-a)+X*a; ln=np.exp(-((Y-y)/2.2)**2)[...,None]+.16*np.exp(-np.abs(Y-y)/34.)[...,None]
    o=o+ln*np.array([232.,240,170])*(1 if 0<y<H else 0); z=1+.05*t/2.4; o=cv2.warpAffine(np.clip(o,0,255),cv2.getRotationMatrix2D((W*.45,H*.35),0,z),(W,H),flags=cv2.INTER_CUBIC); w.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
w.stdin.close(); w.wait()

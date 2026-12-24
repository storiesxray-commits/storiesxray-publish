"""The head of a real take seen through, its brain glued to it, and the alarm of the script pulsing from it.
xray_alarm.py in.mp4 out.mp4 brain_dir cx,cy,width t_line ellipse(cx,cy,rx,ry of the skin to track) dur [stills]"""
import cv2,numpy as np,subprocess,sys
cap=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
print(len(F)); W,H=1080,1920; g0=cv2.cvtColor(F[0],cv2.COLOR_BGR2GRAY); mk=np.zeros_like(g0); ex=[int(v) for v in sys.argv[6].split(',')]; cv2.ellipse(mk,tuple(ex[:2]),tuple(ex[2:4]),0,0,360,255,-1); mk[cv2.GaussianBlur(g0,(0,0),4)>150]=0
cl=cv2.createCLAHE(4,(8,8)); eq=lambda f: cl.apply(cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.5)); p=cv2.goodFeaturesToTrack(eq(F[0]),160,.01,16,mask=mk); prev=eq(F[0]); q=p.copy(); ids=np.arange(len(p)); M=[np.float32([[1,0,0],[0,1,0]])]
for f in F[1:]:
    g=eq(f); n,st,_=cv2.calcOpticalFlowPyrLK(prev,g,q,None,winSize=(45,45),maxLevel=4); bk,s2,_=cv2.calcOpticalFlowPyrLK(g,prev,n,None,winSize=(45,45),maxLevel=4); k=(st[:,0]==1)&(np.linalg.norm((bk-q)[:,0],axis=1)<1.5); q,ids=n[k],ids[k]; A,_=cv2.estimateAffinePartial2D(p[ids],q,ransacReprojThreshold=5); prev=g
    if A is not None: sc=np.hypot(A[0,0],A[1,0]); an=np.arctan2(A[1,0],A[0,0]); sc=1+.5*(sc-1); c0=p[ids].mean(0)[0]; c1=q.mean(0)[0]; R=sc*np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]); A=np.hstack([R,(c1-R@c0)[:,None]])
    M.append(np.float32(A) if A is not None else M[-1])
print('kept',len(ids),'of',len(p))
M=np.array(M); ke=np.exp(-.5*(np.arange(-8,9)/3.5)**2); ke/=ke.sum(); P=np.pad(M,((8,8),(0,0),(0,0)),'edge'); M=np.stack([np.stack([np.convolve(P[:,r,c],ke,'valid') for c in range(3)],-1) for r in range(2)],1).astype(np.float32); print(M[-1])
CX,CY,SW=[float(v) for v in sys.argv[4].split(',')]; TL=float(sys.argv[5]); D=float(sys.argv[7]); ST=[float(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else None; SF=cap.get(5); lut=np.zeros((1,256,3),np.uint8); x=np.linspace(0,1,256)[:,None]; lut[0]=np.clip(np.array([24.,17,11])*(1-x)+np.array([219.,232,134])*x**1.1,0,255); import glob; BR=sorted(glob.glob(sys.argv[3]+'/*.jpg'))[48:]
w=None if ST else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE); sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a)))); YY,XX=np.mgrid[0:H,0:W].astype(np.float32); PER=.92; T0=TL+.95
for n in range(int(D*60)+2):
    t=n/60
    if ST and not any(abs(t-s)<1/120 for s in ST): continue
    fi=min(len(F)-1,t*SF); i0=int(fi); i1=min(len(F)-1,i0+1); k=fi-i0; f=(F[i0].astype(np.float32)*(1-k)+F[i1]*k).astype(np.uint8) if k>.02 else F[i0]; m=M[i0]*(1-k)+M[i1]*k; g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); g=cv2.convertScaleAbs(g,alpha=float(min(2.2,95/max(20,np.percentile(g,85))))); b=cv2.GaussianBlur(g,(0,0),1.4); gx=cv2.magnitude(cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1)); v=cv2.addWeighted(g,.50,cv2.convertScaleAbs(gx,alpha=1.0),.65,0); v=(v*(1-.55*cv2.GaussianBlur(g,(0,0),20).astype(np.float32)/255)).astype(np.uint8); X=cv2.LUT(cv2.merge([v]*3),lut).astype(np.float32)/255*1.7
    B=cv2.imread(BR[min(len(BR)-1,int(t*14)%(2*len(BR)-2) if int(t*14)%(2*len(BR)-2)<len(BR) else 2*len(BR)-2-int(t*14)%(2*len(BR)-2))]).astype(np.float32)/255; B=B[:,::-1]; B=np.clip(B-.03,0,1)**1.55*1.05; s=SW/900.; A=np.float32([[s,0,CX-450*s],[0,s,CY-340*s]]); T=(np.vstack([m,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2]; B=cv2.warpAffine(B,T.astype(np.float32),(W,H),flags=cv2.INTER_AREA); c=T@np.array([450,330,1.])
    ph=max(0,t-T0); on=sm(T0,T0+.25,t); beat=on*np.exp(-((ph%PER)/PER)*3.2)*sm(0,.10,ph%PER); warm=np.array([.42,.50,1.0]); lum=B.max(2,keepdims=True); B=B*(1-.92*beat)+lum*np.array([.20,.26,1.0])*1.35*.92*beat                     # the brain itself lights up in the red of the logo, soft in, slow out
    X=1-(1-np.clip(X*(1-.6*lum),0,1))*(1-np.clip(B,0,1)); r=np.hypot(XX-c[0],(YY-c[1])*1.06)
    for q in range(3):
        a=ph-q*PER-0*PER if ph>=q*PER else -1; a=(ph%PER)+q*PER if ph>=q*PER else -1
        if a<0: continue
        R=SW*.50+a*330; amp=.55*np.exp(-a*1.25)*sm(0,.12,a)*on; X+=(np.exp(-((r-R)/3.2)**2)+.22*np.exp(-((r-R)/26)**2))[...,None]*warm*amp
    y=H-(H+60)*sm(TL,TL+.9,t); a=np.clip((YY-y)/2.,0,1)[...,None]; ln=(np.exp(-((YY-y)/2.2)**2)+.16*np.exp(-np.abs(YY-y)/34.))[...,None]*(1 if 0<y<H else 0); o=f.astype(np.float32)/255*(1-a)+X*a+ln*np.array([.91,.94,.67]); o=cv2.warpAffine(np.clip(o,0,1).astype(np.float32),cv2.getRotationMatrix2D((c[0]*.6+W*.2,c[1]+120),0,1+.055*t/D),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); o=(np.clip(o,0,1)*255).astype(np.uint8)
    if ST: cv2.imwrite(f'{sys.argv[2]}_{t:.2f}.jpg',o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()
print('ok')

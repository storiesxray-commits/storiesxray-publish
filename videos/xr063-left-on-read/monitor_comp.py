"""s13: a volunteer (real take, from behind) in front of our monitor: six rocks, one being chosen. python monitor_comp.py s13c.mp4 <dir with q0..q5/t_0.5.jpg> out.mp4 [stills]"""
import sys,cv2,numpy as np,subprocess,glob,mediapipe as mp
W,H=1080,1920; cap=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); best=None
for i,f in enumerate(F):
    b=cv2.resize(np.clip(f.astype(np.float32)*2.6,0,255).astype(np.uint8),(270,480)); m=seg.process(cv2.cvtColor(b,cv2.COLOR_BGR2RGB)).segmentation_mask.copy(); ar=(m[:330]>.5).sum()
    if best is None or ar>best[0]: best=(ar,i,m)
ar,k0,m=best; m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); m=(cv2.GaussianBlur(m,(0,0),5)>.5).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((91,91),np.uint8)); cs,_=cv2.findContours(m[:1150],cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea); hd=np.zeros((H,W),np.uint8); cv2.drawContours(hd,[c],-1,1,-1)
print('best',k0,ar,cv2.boundingRect(c)); g=lambda f: cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32); ref=g(F[k0]); Ms=[]
sh=np.zeros((H,W),np.uint8); cv2.fillPoly(sh,[np.int32([[-20,1920],[-20,1560],[120,1440],[330,1370],[500,1330],[640,1350],[760,1370],[860,1440],[1100,1500],[1100,1920]])],1); cv2.fillPoly(sh,[np.int32([[235,1090],[778,1090],[748,1190],[738,1290],[742,1390],[830,1440],[120,1460],[205,1390],[232,1290]])],1); base=np.maximum(hd,sh).astype(np.float32)
for f in F:
    A=np.float32([[1,0,0],[0,1,0]])
    try: _,A=cv2.findTransformECC(ref[250:1450:2,300:1080:2],g(f)[250:1450:2,300:1080:2],A,cv2.MOTION_EUCLIDEAN,(3,60,1e-4)); A[:,2]=A[:,2]*2+np.array([300,250])-A[:,:2]@np.array([300,250])
    except cv2.error: A=Ms[-1][1] if Ms else A
    Ms.append((None,A))
As=np.array([a for _,a in Ms]); As=np.array([As[max(0,i-3):i+4].mean(0) for i in range(len(As))]); print(As[0][:,2],As[-1][:,2]); Ms=[cv2.warpAffine(base,a.astype(np.float32),(W,H),borderMode=cv2.BORDER_REPLICATE) for a in As]
Q=[cv2.imread(f'{sys.argv[2]}/q{k}/t_0.5.jpg').astype(np.float32)/255 for k in range(6)]; ST=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4]!='-' else None; SN=cv2.imread(sys.argv[5]).astype(np.float32)/255 if len(sys.argv)>5 else None; DY=520; N=int((3.75 if len(sys.argv)<6 else 2.35)*60)
w=None if ST else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE); Y,X=np.mgrid[0:H,0:W].astype(np.float32); sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
SW,SH=1500,1180; TW,TH=440,500; px=lambda c:50+c*(TW+40); py=lambda r:70+r*(TH+40); order=[0,4,2,3,1,5]
def screen(t):
    if SN is not None: return guesses(t)
    im=np.zeros((SH,SW,3),np.float32)+np.float32([.030,.024,.020]); k=t/.42; a=int(k); u=sm(0,.45,k-a); A,B=order[a%6],order[(a+1)%6]
    for n in range(6):
        r,c=divmod(n,3); tile=cv2.resize(Q[n][400:1259,0:756],(TW,TH),interpolation=cv2.INTER_AREA); hot=(1-u if n==A else 0)+(u if n==B else 0); im[py(r):py(r)+TH,px(c):px(c)+TW]=tile*(.72+.38*hot)
    ra,ca=divmod(A,3); rb,cb=divmod(B,3); x=px(ca)+(px(cb)-px(ca))*u; y=py(ra)+(py(rb)-py(ra))*u; cv2.rectangle(im,(int(x)-9,int(y)-9),(int(x)+TW+9,int(y)+TH+9),(.86,.91,.53),9,cv2.LINE_AA); return im
def guesses(t):
    im=np.zeros((SH,SW,3),np.float32)+np.float32([.030,.024,.020]); P=[(0,1,-1.,.0),(1,5,.0,.45),(5,3,.95,1.35)]; A,B,a,b=[p for p in P if t>=p[2]][-1]; u=sm(a,b,t) if a>=0 else 1
    for n in range(6):
        r,c=divmod(n,3); tile=cv2.resize(Q[n][400:1259,0:756],(TW,TH),interpolation=cv2.INTER_AREA)
        for g,tt in ((5,.50),(3,1.40)):
            if n==g and t>tt: x=int(TW*sm(tt,tt+.35,t)); sn=cv2.resize(SN[400:1259,0:756],(TW,TH),interpolation=cv2.INTER_AREA); tile=tile.copy(); tile[:,:x]=sn[:,:x]*1.25; tile[:,max(0,x-3):x+1]=(.9,1.,.85)
        im[py(r):py(r)+TH,px(c):px(c)+TW]=tile*(1.1 if n in(A,B) else .78)
    ra,ca=divmod(A,3); rb,cb=divmod(B,3); x=px(ca)+(px(cb)-px(ca))*u; y=py(ra)+(py(rb)-py(ra))*u; cv2.rectangle(im,(int(x)-9,int(y)-9),(int(x)+TW+9,int(y)+TH+9),(.86,.91,.53),11,cv2.LINE_AA); return im
q=np.float32([[70,250],[1010,232],[1010,985],[70,978]])
for i in range(N):
    t=i/60
    if ST and not any(abs(t-s)<1/120 for s in ST): continue
    fi=min(len(F)-1,t*30); i0=int(fi); i1=min(len(F)-1,i0+1); fr=fi-i0; f=(F[i0].astype(np.float32)*(1-fr)+F[i1].astype(np.float32)*fr)/255; m=cv2.GaussianBlur(Ms[i0]*(1-fr)+Ms[i1]*fr,(0,0),2.6); T=np.float32([[1,0,20],[0,1,DY]]); f=cv2.warpAffine(f,T,(W,H),borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(m,T,(W,H))[...,None]
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[SW,0],[SW,SH],[0,SH]]),q); s=cv2.warpPerspective(screen(t),P,(W,H),flags=cv2.INTER_AREA); a=cv2.GaussianBlur(cv2.warpPerspective(np.ones((SH,SW),np.float32),P,(W,H)),(0,0),1.0)[...,None]; q2=q+np.float32([[-22,-22],[22,-22],[22,26],[-22,26]]); fr_=np.zeros((H,W),np.float32); cv2.fillConvexPoly(fr_,q2.astype(np.int32),1,cv2.LINE_AA); fr_=fr_[...,None]
    halo=cv2.resize(cv2.GaussianBlur(cv2.resize(s*a,(W//10,H//10)),(0,0),13),(W,H)); bg=np.array([.030,.025,.020])*(1-.4*Y[...,None]/H)+halo*.42; bg=bg*(1-fr_)+np.array([.012,.011,.010])*fr_; bg=bg*(1-a)+s*a*.95
    ed=cv2.GaussianBlur(1-m[...,0],(0,0),20)[...,None]*m; rim=np.clip(ed*2.2-.05,0,1)**2.0; per=f*.55+rim*np.array([.12,.36,.78])*.8*np.clip(1.25-np.abs(Y-1150)[...,None]/800,0,1)*(.35+f*2.2)
    o=bg*(1-m)+per*m; o=cv2.warpAffine(np.clip(o,0,1).astype(np.float32),cv2.getRotationMatrix2D((540,640),0,1+.03*t),(W,H),flags=cv2.INTER_CUBIC); o=(np.clip(o,0,1)*255).astype(np.uint8)
    if ST: cv2.imwrite(f'{sys.argv[3]}_{t:.2f}.jpg',o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()

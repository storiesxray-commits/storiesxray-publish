"""X-ray twins of the barista with a real skull whose jaw moves. body plate (face quiet) -> true 60 fps -> skull pasted per frame"""
import cv2,numpy as np,subprocess,sys,os,mediapipe as mp
sys.path.insert(0,'/home/claude/r/engine/flesh'); from smooth import resample
P='/home/claude/pl/'; H_='/home/claude/r/videos/xr075-no-cashier/hyperframes/'; W,H=1080,1920
J=np.clip(np.load('/home/claude/hd/jaw.npy')*255*1.05,0,255).astype(np.uint8); K=900/859.
SRC=np.float32([[363*K,432*K],[540*K,428*K],[448*K,722*K]])
def rd(p):
    c=cv2.VideoCapture(p)
    while True:
        k,f=c.read()
        if not k: return
        yield f
if not os.path.exists('lm.npy'):
    fm=mp.solutions.face_mesh.FaceMesh(refine_landmarks=True,max_num_faces=1,min_detection_confidence=.3);L=[];last=None
    for f in rd(P+'manx.mp4'):
        r=fm.process(cv2.cvtColor(f[:1000],cv2.COLOR_BGR2RGB))
        if r.multi_face_landmarks: q=np.array([[a.x*W,a.y*1000] for a in r.multi_face_landmarks[0].landmark]); last=np.array([q[468],q[473],q[152],q[10],q[234],q[454]])
        L.append(last)
    L=np.array(L);k=np.exp(-.5*(np.arange(-8,9)/3.5)**2);k/=k.sum();Q=np.pad(L,((8,8),(0,0),(0,0)),'edge');np.save('lm.npy',np.stack([[np.convolve(Q[:,i,j],k,'valid') for j in range(2)] for i in range(6)]).transpose(2,0,1))
L=np.load('lm.npy')
def quiet():
    for i,x in enumerate(rd(P+'manx_x.mp4')):
        l=L[i]; e=sorted([l[0].tolist(),l[1].tolist()]); c=(l[2]+l[3])/2; ax=(np.linalg.norm(l[4]-l[5])*.55,np.linalg.norm(l[2]-l[3])*.62); an=np.degrees(np.arctan2(e[1][1]-e[0][1],e[1][0]-e[0][0])); m=np.zeros((H//4,W//4),np.uint8); cv2.ellipse(m,(tuple((c/4).tolist()),(ax[0]/2,ax[1]/2),float(an)),255,-1); m=cv2.resize(cv2.GaussianBlur(m,(0,0),7),(W,H)); m3=cv2.merge([m]*3)
        yield cv2.add(cv2.multiply(x,255-m3,scale=1/255),cv2.multiply(cv2.multiply(cv2.convertScaleAbs(x,alpha=.22),(.95,1.,.65,0)),m3,scale=1/255))
EB=None
def ball(r):
    n=int(r*2.6)|1; c=n/2; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); d=np.hypot(xx+.5-c,yy+.5-c); a=np.clip(r-d+.5,0,1); sh=np.clip(1.08-.55*(d/r)**2.2-.16*((yy-c)/r),0,1); return a,sh
def eyes(y,l,look,pop=1.):
    e=np.float32(sorted([l[0].tolist(),l[1].tolist()])); D=np.linalg.norm(e[1]-e[0]); r=.155*D*pop; ang=np.arctan2(*(e[1]-e[0])[::-1])
    for q in e:
        n=int(r*2.6)|1; x0,y0=int(q[0]-n/2),int(q[1]-n/2+r*.12)
        if x0<0 or y0+n<=2: continue
        k0=max(0,-y0); a,sh=ball(r); R_=np.zeros((n,n,3),np.float32); R_[k0:]=y[y0+k0:y0+n,x0:x0+n]; W_=sh[...,None]*np.float32([246,255,240]); yy,xx=np.mgrid[0:n,0:n].astype(np.float32); px,py=n/2+look[0]*r*.42,n/2+look[1]*r*.42; d=np.hypot(xx+.5-px,yy+.5-py); ir=np.clip(r*.50-d+.5,0,1)[...,None]; pu=np.clip(r*.30-d+.5,0,1)[...,None]; gl=np.clip(r*.11-np.hypot(xx+.5-px+r*.14,yy+.5-py+r*.15)+.5,0,1)[...,None]
        c=W_*(1-ir)+np.float32([150,170,60])*ir; c=c*(1-pu)+np.float32([20,24,10])*pu; c=c*(1-gl)+255*gl; y[y0+k0:y0+n,x0:x0+n]=np.clip(R_*(1-a[...,None])+c*a[...,None],0,255).astype(np.uint8)[k0:]
    return y
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def skull(y,l,j):
    e=np.float32(sorted([l[0].tolist(),l[1].tolist()])); ch=np.float32(l[2]); up=e.mean(0)-ch; A=cv2.getAffineTransform(SRC,np.float32([e[0]+(e[0]-e[1])*.02,e[1]+(e[1]-e[0])*.02,ch-up*.02]))
    q=np.clip(j,0,1)*7; a=int(min(6,np.floor(q))); t=q-a; s=cv2.addWeighted(J[a],1-t,J[a+1],t,0) if t>.01 else J[a]; s=cv2.warpAffine(s,A,(W,H),flags=cv2.INTER_AREA)
    y=cv2.add(y,s); g=cv2.resize(cv2.GaussianBlur(cv2.resize(s,(W//4,H//4)),(0,0),7),(W,H)); return cv2.add(y,cv2.convertScaleAbs(g,alpha=.35))
def bump(t,a,up,hold,dn): return ss(a,a+up,t)*(1-ss(a+up+hold,a+up+hold+dn,t))
LOOK={'mx09':lambda t:(.8-.8*ss(3.35,3.45,t),.5-.4*ss(3.35,3.45,t)),'mx10':lambda t:(.5*np.sin(3*t),.25+.5*ss(.25,.4,t)),'mx01':lambda t:(.75,.15+.55*ss(.7,1.3,t)),'mx15':lambda t:(.75,.7-.55*ss(2.9,3.6,t)),'mx11':lambda t:(.8-1.4*bump(t,6.25,.12,.5,.12),.75),'mx03a':lambda t:(.75,-.5+1.2*((t*2.6)%1.0)**1.5 if t<1.95 else .7),'mx03b':lambda t:(.75-.9*ss(.32,.42,t),.7-.5*ss(.32,.42,t))}
def spring(t0,a,t):   # pops out with an overshoot and wobbles
    u=max(0.,t-t0); return 0. if u<=0 else a*(1-np.exp(-9*u)*np.cos(24*u))
POP={'mx01':lambda t:1+spring(1.20,.85,t)+.35*np.exp(-((t-1.98)/.10)**2),'mx15':lambda t:1+spring(1.02,.85,t)*(1-ss(2.7,3.2,t)),'mx09':lambda t:1+spring(3.42,.85,t),'mx10':lambda t:1.85+.12*np.sin(20*t)*np.exp(-3*t),'mx03a':lambda t:1.85-.85*ss(.05,.5,t)}
# name: frames, source speed (manx frames per second), skip, jaw(t in the clip)
R={'mx01':(190,30,0,lambda t: .55+.10*np.sin(9*t)*(1-ss(.9,1.2,t))+.45*ss(1.20,1.36,t)-.22*np.exp(-((t-1.98)/.09)**2)),
 'mx15':(226,30,0,lambda t:1.0*ss(1.02,1.16,t)-.45*ss(2.75,3.3,t)+.10*np.sin(9*(t-3.694))*ss(2.9,3.3,t)),
 'mx11':(547,60*256/546,0,lambda t: .85*(bump(t,5.05,.12,.05,.12)+bump(t,5.42,.12,.05,.12)+bump(t,5.79,.12,.08,.14))),
 'mx09':(312,30,24,lambda t:.12+.88*ss(3.42,3.56,t)),'mx10':(84,30,336,lambda t:1-.25*np.exp(-((t-.55)/.09)**2)),
 'mx03a':(143,30*.722,0,lambda t:1-ss(.1,.6,t)),'mx03b':(120,30*.722,140,lambda t:0*t)}
for n in (sys.argv[1:] or R):
    N,src,skip,jaw=R[n]; w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-g','30','-pix_fmt','yuv420p',H_+n+'.mp4'],stdin=-1)
    for i,f in enumerate(resample(quiet(),src,60,N+skip)):
        if i<skip: continue
        p=min(i*src/60,len(L)-1); a=int(p); b=min(a+1,len(L)-1); l=L[a]*(1-p+a)+L[b]*(p-a); t=(i-skip)/60; w.stdin.write(eyes(skull(f,l,float(jaw(t))),l,LOOK[n](t),float(POP.get(n,lambda t:1.)(t))).tobytes())
    w.stdin.close(); w.wait(); print(n,flush=True)

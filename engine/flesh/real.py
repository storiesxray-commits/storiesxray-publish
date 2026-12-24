"""Real takes of xr061, graded and with our light inside the body. /opt/fv/bin/python real.py <work> <shot,..>|all [--stills t,..]
Raw clips in /tmp/m61/<id>.mp4 (Mixkit) and /tmp/cv/*.mp4 (Coverr); see videos/xr061-piece-of-you/footage.json. Output 1080x1920 30 fps."""
import sys,os,subprocess,numpy as np,cv2
W0=sys.argv[1]; W,H=1080,1920; FL='/tmp/fl'
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1))
MI=np.float32([205,255,60])/255; AM=np.float32([40,150,255])/255   # BGR lights: mint = the son's cells, amber = the mother's
def read(src,a,d,crop,z=(1.,1.),fps=30):
    """crop = (x,y,w) of the 9:16 window in source pixels, or a function of u 0..1; z = push in"""
    f=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(d+.2),'-i',src,'-an','-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    w,h=[int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(',')[:2]]; n=int(round(d*fps))
    for i in range(n):
        b=f.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        im=np.frombuffer(b,np.uint8).reshape(h,w,3); u=i/max(n-1,1); x,y,cw=crop(u) if callable(crop) else crop; k=z[0]+(z[1]-z[0])*io(0,1,u); w2=cw/k; h2=w2*16/9; cx,cy=x+cw/2,y+cw*8/9; s=W/w2
        yield cv2.warpAffine(im,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f.kill()
def grade(f,look):
    x=f.astype(np.float32)/255
    if look=='now': x=x**.86; x=x*np.float32([1.05,1.,.955]); s=.88      # cool window light, lifted eyes
    else: x=x**.95; x=x*np.float32([.90,.985,1.06]); s=.96                # then: warm
    g=x.mean(2,keepdims=True); x=g+(x-g)*s; x=np.clip(x,0,1); x=x+(x*x*(3-2*x)-x)*.35; return np.clip(x*255,0,255).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def light(f,p,r,g,col=MI,core=1.):
    """a light UNDER skin or cloth: it brightens what is there (texture survives), reddens at the edge like a torch behind a hand"""
    x0,x1,y0,y1=[int(v) for v in(max(p[0]-r*4,0),min(p[0]+r*4,W),max(p[1]-r*4,0),min(p[1]+r*4,H))]
    if x1<=x0 or y1<=y0 or g<=.002: return f
    a=f[y0:y1,x0:x1].astype(np.float32)/255; d=np.hypot(xx[y0:y1,x0:x1]-p[0],yy[y0:y1,x0:x1]-p[1])/r; lum=a.mean(2,keepdims=True); L=np.exp(-d*d*1.6)[...,None]; M=np.exp(-d*d*.42)[...,None]; R=np.exp(-d*d*.17)[...,None]
    o=a+g*(col*(L*(.55+.9*lum)*core+M*(.10+1.0*lum)*.55)+np.float32([.10,.16,.62])*(R-M*.6).clip(0)*(.05+.8*lum)*.55); f=f.copy(); f[y0:y1,x0:x1]=np.clip(o/(1+.18*np.maximum(o-1,0))*255,0,255).astype(np.uint8); return f
def track(frames,p,half=90):
    """follow a hand-picked point with optical flow of its neighbourhood (frame 0 -> all), smoothed"""
    s=.5; g0=cv2.cvtColor(cv2.resize(frames[0],None,fx=s,fy=s),cv2.COLOR_BGR2GRAY); m=np.zeros_like(g0); cv2.circle(m,(int(p[0]*s),int(p[1]*s)),int(half*s),255,-1); q=cv2.goodFeaturesToTrack(g0,120,.004,4,mask=m); o=[np.float32(p)]; prev=g0
    for f in frames[1:]:
        g=cv2.cvtColor(cv2.resize(f,None,fx=s,fy=s),cv2.COLOR_BGR2GRAY); n,st,_=cv2.calcOpticalFlowPyrLK(prev,g,q,None,winSize=(25,25),maxLevel=3); ok=st[:,0]==1; d=np.median((n-q)[ok].reshape(-1,2),0)/s if ok.sum()>4 else np.zeros(2); o.append(o[-1]+d.astype(np.float32)); q=n[ok].reshape(-1,1,2) if ok.sum()>8 else q; prev=g
    P=np.array(o); k=np.exp(-.5*(np.arange(-9,10)/3.2)**2); k/=k.sum(); Q=np.pad(P,((9,9),(0,0)),'edge'); return np.stack([np.convolve(Q[:,i],k,'valid') for i in(0,1)],1)
def cool(x):   # X-ray twin in cold blue-grey, so the only mint thing is the son's light
    v=x.max(2).astype(np.float32)/255; o=np.stack([v*.86+.050,v*.70+.030,v*.52+.018],-1)*.86; return np.clip(o*255,0,255).astype(np.uint8)
def vid(p):
    c=cv2.VideoCapture(p)
    while True:
        ok,f=c.read()
        if not ok: return
        yield f
def scanline(f,y,k=1.):   # the mint line of the channel, horizontal, with a short soft trail above
    d=np.arange(H)-y; L=np.exp(-(d/2.6)**2)*1.0+np.exp(-(d/16.)**2)*.42+np.where(d<0,np.exp(d/90.),0)*.12; o=f.astype(np.float32)+(L*k*255)[:,None,None]*np.float32([.84,.93,.50]); return np.clip(o,0,255).astype(np.uint8)
C='/tmp/cv/pregnant-couple-4y9klkr1hg.mp4'; M=lambda i:f'/tmp/m61/{i}.mp4'
def mom(a,d,z=(1,1.03),x=1950,w=1215,y=0): return lambda:(grade(f,'now') for f in read(M(4573),a,d,(x,y,w),z))
def s02():
    A=[grade(f,'now') for f in vid(f'{W0}/m02.mp4')]; X=[cool(f) for f in vid(f'{W0}/m02_x.mp4')]; hrt=np.load(f'{W0}/m02_p.npy') if os.path.exists(f'{W0}/m02_p.npy') else None
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/30; y=-60+2150*io(2.42,3.75,t); p=hrt[i]; b=1+.16*np.exp(-(((t-3.35)*1.05%1-.12)/.10)**2)
        x=light(x,p,58*b,1.25*ss(2.9,3.3,t)); o=np.where((yy<y)[...,None],x,f) if y>0 else f; o=scanline(o,y,ss(-40,60,y)*(1-ss(1960,2080,y))) if y>-50 else o; k=1+.55*io(3.75,4.6,t); M_=cv2.getRotationMatrix2D((float(W/2+(p[0]-W/2)*min(1,(k-1)*1.6)),float(p[1])),0,k); yield cv2.warpAffine(o,M_,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s29():
    A=[grade(f,'now') for f in vid(f'{W0}/m29.mp4')]; X=[f for f in vid(f'{W0}/m29_x.mp4')]; P=np.load(f'{W0}/m29_p.npy'); BR=cv2.imread(f'{FL}/b_020.png',-1).astype(np.float32)
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/30; x=cool(x); (ex,ey),(mx,my)=P[i,:2],P[i,2:4]; L=np.hypot(mx-ex,my-ey); an=np.degrees(np.arctan2(mx-ex,my-ey)); s=L*3.05/400; T=cv2.getRotationMatrix2D((240,232),-an*-1.,s); T[:,2]+=np.float32([ex-(mx-ex)*.80,ey-(my-ey)*.80])-np.float32([240,232]); w=cv2.warpAffine(BR,T,(W,H),flags=cv2.INTER_CUBIC); a=np.clip(w[...,3:]/255,0,1)*(1-ss(ey+(my-ey)*.05,ey+(my-ey)*.45,yy))[...,None]; x=np.clip(x*(1-.80*a)+w[...,:3].clip(0,255)*a*.86,0,255).astype(np.uint8)
        q=(ex-(mx-ex)*.75+L*.35,ey-(my-ey)*.70); x=light(x,q,34*(1+.12*np.sin(t*9)),1.5*ss(1.0,1.35,t)); y=-60+1250*io(.55,1.35,t); band=(yy<y)&(yy>-1); o=np.where(band[...,None],x,f) if y>0 else f; o=scanline(o,y,ss(-40,60,y)*(1-ss(1000,1180,y))) if y>-50 else o
        if y>0: e=np.clip((yy-(y-150))/150,0,1)[...,None]*float(ss(1000,1180,y)); o=np.where((yy<y)[...,None],(x*(1-e)+f*e),o).astype(np.uint8)
        k=1+.95*io(1.35,2.1,t); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((float(q[0]),float(q[1])),0,k),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s05r():   # the hand slides away; the mint line opens the belly: baby, cord, placenta
    A=[grade(f,'then') for f in read(C,2.55,3.0,(1040,0,608),(1.,1.10))]; P=track(A,(620,860),200); vig=np.exp(-(((xx-590)/470)**4+((yy-900)/640)**4))
    for i,f in enumerate(A):
        t=i/30; x=np.clip((f.astype(np.float32)*.20)*np.float32([.72,.62,1.05])+np.float32([8,8,26]),0,255); b=cv2.imread(f'{FL}/baby_{min(i,101):03d}.png',-1).astype(np.float32); k=1.22; S=np.float32([[k,0,P[i,0]-315*k-10],[0,k,P[i,1]-470*k+30]]); rgb=cv2.warpAffine(b[...,:3],S,(W,H),flags=cv2.INTER_CUBIC); a=cv2.warpAffine(b[...,3],S,(W,H),flags=cv2.INTER_CUBIC).clip(0,255)[...,None]/255
        fl=np.exp(-(((xx-P[i,0])/430)**2+((yy-P[i,1])/600)**2))[...,None]*np.float32([22,34,120]); w=x+fl; w=w*(1-a)+rgb.clip(0,255)*1.0+0; cloth=cv2.GaussianBlur(f,(0,0),1.2).astype(np.float32); w=w+(cloth-cv2.GaussianBlur(f,(0,0),14).astype(np.float32))*.35; m=vig[...,None]; w=w*m+(f*.42)*(1-m); y=-60+2150*io(.12,1.05,t)
        o=np.where((yy<y)[...,None],np.clip(w,0,255),f).astype(np.uint8); o=scanline(o,y,ss(-40,60,y)*(1-ss(1960,2080,y))) if y>-50 else o; k2=1+1.5*io(2.15,2.95,t)**1.5; c=(P[i,0]-20,P[i,1]-430); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((float(c[0]),float(c[1])),0,float(k2)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s35():   # she listens, looks down, and the smile opens on "a little of her"; amber = her mother's cells
    A=[grade(f,'then') for f in vid(f'{W0}/y35.mp4')]; X=[cool(f) for f in vid(f'{W0}/y35_x.mp4')]; P=np.load(f'{W0}/y35_p.npy')
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/30; sh=P[i]; p=(sh[0]+20,sh[1]+175); y=-60+2150*io(.30,1.30,t); y2=-60+2150*io(2.45,3.35,t); xl=light(x,p,46*(1+.12*np.sin(t*6)),1.5*ss(1.15,1.6,t),AM); o=np.where(((yy<y)&(yy>=y2))[...,None],xl,f)
        for q in(y,y2): o=scanline(o,q,ss(-40,60,q)*(1-ss(1960,2080,q))) if q>-50 else o
        o=light(o,p,38,.50*ss(3.0,3.4,t)*(1-ss(4.0,4.5,t)),AM); k=1.03+.05*io(0,4.6,t); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((540,620),0,float(k)),(W,H),flags=cv2.INTER_CUBIC)
SH=dict(s02=(s02,4.6),s05r=(s05r,2.95),s11=(mom(18.15,1.35,(1.18,1.22)),1.35),s14=(mom(15.72,2.5,(1.32,1.42)),2.5),s19=(mom(12.85,2.9,(1.0,1.05)),2.9),s23=(mom(4.5,2.2,(1.22,1.28)),2.2),s29=(s29,2.1),s32=(mom(9.5,3.4,(1.10,1.20)),3.4),s35=(s35,4.6))
def pose(n,idx):   # body landmarks of a twin source, smoothed
    import mediapipe as mp; ps=mp.solutions.pose.Pose(model_complexity=1); o=[]; last=None
    for f in vid(f'{W0}/{n}.mp4'):
        r=ps.process(cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2RGB)); last=[(q.x*W,q.y*H) for q in r.pose_landmarks.landmark] if r.pose_landmarks else last; o.append(last)
    P=np.array(o); k=np.exp(-.5*(np.arange(-9,10)/3.)**2); k/=k.sum(); Q=np.pad(P,((9,9),(0,0),(0,0)),'edge'); P=np.stack([np.stack([np.convolve(Q[:,a,b],k,'valid') for b in(0,1)],-1) for a in range(33)],1); np.save(f'{W0}/{n}_p.npy',idx(P))
def run(n,ts):
    g,d=SH[n]; out=[]
    if ts:
        for i,f in enumerate(g()):
            if any(abs(i/30-t)<.0168 for t in ts): out.append(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
        cv2.imwrite(f'{W0}/{n}.jpg',np.hstack(out)); return
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/v_{n}.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL); k=0
    for f in g(): q.stdin.write(f.tobytes()); k+=1
    q.stdin.close(); q.wait(); print(n,k,round(d*30),flush=True)
if __name__=='__main__':
    if not os.path.exists(f'{W0}/m02_p.npy'):
        pose('m02',lambda P:(P[:,11]+P[:,12])/2*.72+(P[:,23]+P[:,24])/2*.28+np.array([26,0])); pose('m29',lambda P:np.concatenate([(P[:,2]+P[:,5])/2,(P[:,9]+P[:,10])/2],1)); pose('y35',lambda P:(P[:,11]+P[:,12])/2)
    ts=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
    for n in (SH if sys.argv[2]=='all' else sys.argv[2].split(',')): run(n,ts)

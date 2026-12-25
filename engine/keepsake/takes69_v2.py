"""Real takes of xr069 (Coverr, one actor): crop, one grade, and what we add on top. python takes69.py run|still <ids|all>"""
import sys,subprocess,glob,json,cv2,numpy as np,math,wave
S='/tmp/cv/';O='/tmp/w69/clips/';FP=24
#   out a,b | clip | source s | left edge of the 607 px window a->b | zoom a->b | exposure | warmth | up px
T=dict(
 r01=(0,2.6,'close-up-of-an',1.0,640,650,1,1.05,1.85,.15,0), r02=(2.6,4.6,'old-mans-face-y',2.75,735,740,1,1.05,1.40,.35,0),
 r03=(4.6,7.02,'an-old-man-answering',5.75,760,760,1.03,1.07,1.75,.1,-20), r05=(11.6,14.2,'old-man-making-a-call',9.0,870,880,1.05,1.1,1.55,.1,40),
 r06=(14.2,17.32,'an-old-man-looking-out',20.8,800,800,1,1.05,1.6,.1,0), r07=(17.32,20.4,'close-up-of-an',3.0,560,575,1,1.06,1.9,.15,0),
 r08=(20.4,23.42,'elderly-man-writ',2.0,640,660,1.18,1.24,3.0,.3,-60), r10=(27.95,30.48,'an-old-man-looking-out',13.7,980,1030,1,1.05,1.6,.1,0),
 r12=(33.95,35.95,'an-old-man-answering',11.9,770,775,1.12,1.17,1.75,.1,0), r13=(35.95,38.0,'old-man-concentrating',.3,850,840,1,1.04,1.28,.0,0),
 r14=(38.0,42.8,'old-man-entering',12.0,330,330,1,1.13,1.75,.25,0), r15=(42.8,46.6,'old-man-flipping',9.0,440,930,1,1.03,1.12,.0,0),
 r18=(54.55,57.2,'an-old-man-looking-out',.25,690,800,1,1.04,1.6,.1,0), r20=(62.33,64.13,'old-man-walking-out',1.5,670,660,1,1.06,1.5,.1,0),
 r22=(66.75,70.1,'old-man-making-a-call',12.2,870,870,1.0,1.05,1.55,.1,30), r23=(70.1,74.4,'old-man-standing-on-his',1.0,730,740,1,1.06,1.06,.0,0),
 r24=(74.4,76.35,'elderly-man-writ',7.0,640,650,1.24,1.28,3.0,.3,-60), r28=(84.3,87.75,'old-man-drawing-a',9.6,380,400,1,1.05,1.05,.1,0),
 r31=(94.4,97.55,'old-man-standing-on-a-',.6,600,700,1,1.06,1.10,.0,0), r32=(97.55,101.0,'old-man-greeting',.25,985,800,1,1.04,1.14,.0,0),
 r33=(101.0,102.85,'old-man-greeting',4.9,900,900,1,1.03,1.14,.0,0), r36=(108.5,111.05,'an-old-man-leaving',3.55,640,700,1.12,1.22,1.45,.15,-60))
SPD=dict(r14=.66)
W,H=1080,1920;X=np.arange(256)/255.;MINT=np.array([219,232,134],'f4')
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
def lut(ex,wm):
    x=np.clip(X*ex,0,None);x=x/(1+np.maximum(x-.70,0)*(.62 if ex>1.3 else .20));s=np.clip(x+(x-.5)*.06*(1-np.abs(2*x-1)),0,1);L=np.zeros((1,256,3),np.uint8)
    for c,(lo,hi) in enumerate([(.012,.955-.05*wm),(.006,.985),(.0,1.0+.04*wm)]):L[0,:,c]=np.clip((lo*(1-s)+s*hi)*255,0,255)
    return L
def aff(k,u):
    a,b,c,src,x0,x1,z0,z1,ex,wm,up=T[k];e=u*u*(3-2*u);z=z0+(z1-z0)*u;w,h=607.5/z,1080/z;cx=x0+(x1-x0)*e+303.75;cy=540-(1-1/z)*60-up;cx=min(max(cx,w/2),1920-w/2);cy=min(max(cy,h/2),1080-h/2);return np.float32([[W/w,0,540-cx*W/w],[0,H/h,960-cy*H/h]])
def shift(x,k): # float upscale helper: small float field -> full
    return cv2.resize(x.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
gy,gx=np.mgrid[0:240,0:135].astype('f4');gx=gx*8+4;gy=gy*8+4
def add(f,layer,k=1.): return cv2.add(f,np.clip(layer*k,0,255).astype(np.uint8))
def mul(f,m): return np.clip(f*shift(m,0)[...,None] if m.ndim==2 else f*cv2.resize(m,(W,H)),0,255).astype(np.uint8)
# --- the daughter's voice as one mint line that leaves the phone
_v={}
def envl(t):
    if 'e' not in _v:
        p=glob.glob('/home/claude/repo/out/xr069-last-conversation/voice*.wav');q=sorted(p,key=len)[0];w=wave.open(q);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4').reshape(-1,w.getnchannels()).mean(1);sr=w.getframerate();n=sr//60;e=np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,1));e=np.convolve(e,np.ones(3)/3,'same');_v['e']=e/np.percentile(e,98)
    i=int(t*60);e=_v['e'];return float(e[min(max(i,0),len(e)-1)])
def wavel(f,p,t,a,b,d=1,brk=None):
    """p phone (px), d direction (+1 right, -1 left). The line is the last 0.55 s of the voice travelling away"""
    n=260;L=(W-p[0]+60) if d>0 else p[0]+60;s=np.linspace(0,1,n);x=p[0]+d*s*L;am=np.array([envl(t-.55*q) for q in s]);am=np.convolve(am,np.ones(5)/5,'same')
    y=p[1]+np.sin(s*L/15.-t*30*1.0)*am*62*np.sin(np.pi*np.clip(s*1.05,0,1))**.6*(.65+.35*np.sin(s*L/47.+t*9));on=ss(a,a+.18,t)*(1-ss(b-.22,b,t));l=np.zeros((H,W),np.uint8);pts=np.stack([x,y],1)
    if brk is None or t<brk: cv2.polylines(l,[np.int32(pts*16)],False,255,4,cv2.LINE_AA,4)
    else:
        u=t-brk;r=np.random.default_rng(3);m=13
        for q in range(m):
            g=pts[q*n//m:(q+1)*n//m-3];c=g.mean(0);an=(r.uniform(-.9,.9))*(1-math.exp(-u*2.2));o=np.array([r.uniform(-55,75),r.uniform(-190,170)])*(1-math.exp(-u*1.7))+np.array([0,14*math.sin(u*1.6+q)]);R=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]]);cv2.polylines(l,[np.int32(((g-c)@R.T+c+o)*16)],False,int(255*(1-.45*min(u/2,1))),4,cv2.LINE_AA,4)
    s_=cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA);g1=cv2.resize(cv2.GaussianBlur(s_,(0,0),2.2),(W,H));g2=cv2.resize(cv2.GaussianBlur(s_,(0,0),9),(W,H));v=(l.astype('f4')*.95+g1*1.3+g2*1.5)/255*on;core=(l/255.*on)[...,None]
    f=f*(1-.55*np.clip(cv2.resize(cv2.GaussianBlur(s_,(0,0),7),(W,H)).astype('f4')/90,0,1)*on)[...,None]
    return np.clip(f+v[...,None]*MINT+core*(255-MINT)*.6,0,255).astype(np.uint8)
def track(frames,p):
    """follow a point of the phone through the crop"""
    g0=cv2.cvtColor(frames[0],cv2.COLOR_BGR2GRAY);m=np.zeros_like(g0);cv2.circle(m,tuple(map(int,p)),120,255,-1);q=cv2.goodFeaturesToTrack(g0,40,.01,8,mask=m);P=[np.array(p,float)]
    for f in frames[1:]:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);n,st,_=cv2.calcOpticalFlowPyrLK(g0,g,q,None,winSize=(31,31),maxLevel=3);ok=st.ravel()==1;P.append(P[-1]+np.median((n-q)[ok],0).ravel());q=n[ok].reshape(-1,1,2);g0=g
    P=np.array(P);k=np.ones(5)/5;return np.stack([np.convolve(np.pad(P[:,i],2,'edge'),k,'valid') for i in(0,1)],1)
PH=json.load(open('/tmp/w69/phone.json')) if glob.glob('/tmp/w69/phone.json') else {}
VO=dict(r03=(4.95,6.95),r05=(11.7,13.95),r12=(33.98,35.9),r22=(66.85,70.1))
def fx(k,t,i,f,trk):
    a,b=T[k][:2]
    if k in VO and k in PH:
        f=wavel(f,trk[i],t,*VO[k],d=PH[k][2],brk=68.19 if k=='r22' else None)
    if k=='r02': # a lamp comes on, from the left
        q=ss(3.05,4.1,t);m=np.stack([1+q*c*np.exp(-((gx+120)/620)**2-((gy-900)/900)**2) for c in(.10,.42,.85)],-1);f=mul(f,m)
    if k=='r06': # the light of the window opens on 'lucid' and closes again
        q=ss(16.0,16.45,t)*(1-ss(16.95,17.32,t));m=np.stack([1+q*c*np.exp(-((gx-180)/560)**2-((gy-820)/820)**2) for c in(.30,.36,.42)],-1);f=mul(f,m*(1-.13*(1-q)))
    if k=='r10': # the 124 lights in the dark of the room, as reflections
        r=np.random.default_rng(8);l=np.zeros((480,270,3),'f4');q=ss(a,a+.5,t);u=t-a
        for j in range(124):
            z=r.uniform(.5,1.3);x=(r.uniform(-20,1100)-u*22*z)/4;y=(r.uniform(180,1500)+u*6*z)/4;w=r.uniform(.35,1)*(.85+.15*math.sin(t*2+j));o=np.zeros((480,270),np.uint8);cv2.circle(o,(int(x*16),int(y*16)),int(z*6.2*16),255,-1,cv2.LINE_AA,4);l+=o[...,None]/255.*np.array([70,140,215])*w*.42
        l=cv2.resize(cv2.GaussianBlur(l,(0,0),.9),(W,H));g=cv2.resize(cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),9),(W,H)).astype('f4');k_=np.clip((125-g)/70,0,1)[...,None];f=np.clip(f+l*k_*q,0,255).astype(np.uint8)
    if k=='r18': # seasons cross the light of the window
        u=min(max((t-a)/(b-a),0),1);w=np.array([(1.02,1.0,.98),(1.10,1.0,.93),(.84,1.04,1.14),(.86,1.12,1.10)]);p=u*2.99;j=int(p);c=w[j]*(1-ss(0,1,p-j))+w[j+1]*ss(0,1,p-j);d=1+.16*math.sin(min(u,1)*2*math.pi*3);m=np.ones((240,135,3),'f4')*c*d
        sh=np.sin((gx+t*260)/46+np.sin(gy/70+t*3)*1.7)*np.sin((gy-t*70)/58+np.sin(gx/90)*1.4);sh=np.clip(sh*1.6,0,1)*.30*math.sin(math.pi*u)**.5;m*=cv2.GaussianBlur(1-sh,(0,0),1.4)[...,None].astype('f4');f=mul(f,m)
    if k=='r28': # the drawing was under the haze all the time
        import note;q=1-ss(85.7,87.2,t);c,m=note.cover(f,(t-a)*24);m=m*q;f=(f*(1-m)+c*m).astype(np.uint8)
    if k=='r31': # the sheer curtain is lifted off the picture, and the sun comes out behind him
        u=ss(95.3,97.0,t);y=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb);c_=cv2.resize(cv2.GaussianBlur(cv2.resize(y[...,1:],(135,240),interpolation=cv2.INTER_AREA).astype('f4'),(0,0),3.5),(W,H));Y=cv2.bilateralFilter(y[...,0],7,9,5).astype('f4');Y=np.clip((Y-46)*1.75+12,0,238)+np.random.default_rng(int(t*24)).normal(0,2.6,(H,W)).astype('f4');f=cv2.cvtColor(np.clip(np.dstack([Y,(c_-128)*1.5+128]),0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR);m=np.stack([1+u*c*np.exp(-((gx-820)/620)**2-((gy-520)/760)**2) for c in(.10,.30,.50)],-1);f=mul(f,m)
    if k=='r20': # five minutes: one ring closes in the light
        c=trk;q=ss(62.42,63.85,t);l=np.zeros((H,W),np.uint8);cv2.ellipse(l,(int(540*16),int(700*16)),(int(330*16),int(330*16)),-90,0,360*q,255,7,cv2.LINE_AA,4);cv2.ellipse(l,(int(540*16),int(700*16)),(int(330*16),int(330*16)),-90,0,360,60,3,cv2.LINE_AA,4) if False else None
        s_=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA);g1=cv2.resize(cv2.GaussianBlur(s_,(0,0),3),(W,H));v=(l+g1*1.2)/255.;f=np.clip(f*(1-.75*np.clip(v,0,1))[...,None]+np.clip(v,0,1.2)[...,None]*np.array([190,205,70]),0,255).astype(np.uint8)
    return f
def base(k):
    a,b,c,src=T[k][:4];sp=SPD.get(k,1.);n=int(np.ceil((b-a)*FP))+2;cap=cv2.VideoCapture(glob.glob(S+c+'*.mp4')[0]);cap.set(1,int(round(src*24)));L=lut(*T[k][8:10]);cur=-1;f=None;last=None
    for i in range(n):
        j=int(i*sp)
        while cur<j:
            ok,g=cap.read()
            if ok:f=g
            else:print(k,'source ends',i,n)
            cur+=1
        u=i/max(1,n-1);q=cv2.warpAffine(f,aff(k,u),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);s=cv2.GaussianBlur(q,(0,0),2.4);yield a+i/FP,i,cv2.LUT(cv2.addWeighted(q,1.55,s,-.55,0),L)
def writer(p,fps=24):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(fps),'-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-g','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    ks=list(T) if sys.argv[2]=='all' else sys.argv[2].split(',')
    if sys.argv[1]=='still': # one raw picture per take
        o=[]
        for k in ks:
            fs=[x for x in base(k)];n=len(fs);tr=track([x[2] for x in fs],PH[k][:2]) if k in PH and k in VO else None
            for q in(.0,.72):
                t,i,f=fs[int(q*(n-3))];o.append(cv2.putText(cv2.resize(fx(k,t,i,f,tr),(270,480),interpolation=cv2.INTER_AREA),f'{k} {t:.1f}',(8,24),0,.7,(0,255,255),2))
        while len(o)%11:o.append(o[0]*0)
        cv2.imwrite('/tmp/w69/R.jpg',np.vstack([np.hstack(o[i:i+11]) for i in range(0,len(o),11)]))
    else:
        for k in ks:
            fs=[x for x in base(k)];tr=track([x[2] for x in fs],PH[k][:2]) if k in PH and k in VO else None;w=writer(O+k+'.mp4')
            for t,i,f in fs:w.stdin.write(fx(k,t,i,f,tr).tobytes())
            w.stdin.close();w.wait();print(k,flush=True)

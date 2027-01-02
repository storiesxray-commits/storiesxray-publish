"""Real takes of xr071 with our light on them. /opt/fv/bin/python real.py <shot,..|all> [--stills]   -> /tmp/w71/v_<shot>.mp4, 1080x1920, 60 fps
Takes: /tmp/cv/*.mp4 (Coverr, see videos/xr071-heard-your-name/footage.json). Board plates: rendered by pool.c (python3 shots.py is not needed first)."""
import sys,os,glob,subprocess,numpy as np,cv2
D_=os.path.dirname(os.path.abspath(__file__));sys.path+= [D_+'/../flesh',D_+'/../street',D_]
from smooth import resample;import shots as P
cv2.setNumThreads(1);W,H=1080,1920;O='/tmp/w71/';FPS=60
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1));io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1))
MINT=np.float32([.80,1.,.36]);WHITE=np.float32([.66,.86,1.])   # BGR
C=lambda n:glob.glob(f'/tmp/cv/{n}*.mp4')[0]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);G=None
def read(src,a,d,crop,z=(1.,1.),y=0.,speed=1.):
    """crop=(x,w) or f(u); true in-between frames up to 60 fps, straight from the original"""
    nf=eval(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',src]).decode().strip().strip(','));n=int(round(d*FPS))
    f=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(d*speed+.4),'-i',src,'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def raw():
        while True:
            b=f.stdout.read(1920*1080*3)
            if len(b)<1920*1080*3:return
            q=np.frombuffer(b,np.uint8).reshape(1080,1920,3);x0,x1=X;yield q[:,x0:x1]
    U=[crop(u) if callable(crop) else crop for u in np.linspace(0,1,5)];X=(max(0,int(min(u for u in U))-4),min(1920,int(max(U))+612))
    for i,im in enumerate(resample(raw(),nf*speed,FPS,n)):
        u=i/max(n-1,1);x=crop(u) if callable(crop) else crop;k=z[0]+(z[1]-z[0])*float(io(-.15,1.15,u));w=607.5/k;h=1080/k;cx=x+303.75-X[0];cy=(1080-h)*y+h/2;s=W/w
        yield cv2.warpAffine(im,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f.kill()
def lut(ex,g=.86,con=.30,tint=(1.02,1.,.985)):
    x=np.linspace(0,1,256);L=np.zeros((1,256,3),np.uint8)
    for c in range(3):q=np.clip((x*ex)**g*tint[c],0,None);q=q/(1+np.maximum(q-.8,0)*.55);q=np.clip(q,0,1);q=q+(q*q*(3-2*q)-q)*con;L[0,:,c]=np.clip(q*255,0,255)
    return L
def fin(f,L):   # exposure, then the edges back (1080p enlarged 1.78x), gently
    g=cv2.LUT(f,L);return cv2.addWeighted(g,1.5,cv2.GaussianBlur(g,(0,0),2.1),-.5,0)
class Store:   # frames kept as high quality jpeg: long takes fit in memory
    def __init__(s,it):s.q=[cv2.imencode('.jpg',f,[1,98])[1] for f in it]
    def __len__(s):return len(s.q)
    def __getitem__(s,i):
        if isinstance(i,slice):return (s[j] for j in range(*i.indices(len(s.q))))
        if i>=len(s.q):raise IndexError
        return cv2.imdecode(s.q[i],1)
def vidf(p):
    c=cv2.VideoCapture(p)
    while True:
        ok,f=c.read()
        if not ok:return
        yield f
def takes(*a,ex=1.25,g=.86,**k):L=lut(ex,g);return Store(fin(f,L) for f in read(*a,**k))
_seg=None
def matte(f):
    global _seg
    if _seg is None:
        import mediapipe as mp;_seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);m=_seg.process(cv2.cvtColor(cv2.convertScaleAbs(s,alpha=1.4),cv2.COLOR_BGR2RGB)).segmentation_mask.astype(np.float32)
    h=cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(540,960));m=cv2.ximgproc.guidedFilter(h,m,9,60.);return np.clip((cv2.resize(m,(W,H))-.30)/.45,0,1)
class Mat:   # steadier edge over time
    def __init__(s):s.p=None
    def __call__(s,f):m=matte(f);s.p=m if s.p is None else s.p*.55+m*.45;return s.p
def track(A,p,half=110):
    s=.5;g0=cv2.cvtColor(cv2.resize(A[0],None,fx=s,fy=s),cv2.COLOR_BGR2GRAY);m=np.zeros_like(g0);cv2.circle(m,(int(p[0]*s),int(p[1]*s)),int(half*s),255,-1);q=cv2.goodFeaturesToTrack(g0,150,.004,4,mask=m);o=[np.float32(p)];pv=g0
    for f in A[1:]:
        g=cv2.cvtColor(cv2.resize(f,None,fx=s,fy=s),cv2.COLOR_BGR2GRAY);n,st,_=cv2.calcOpticalFlowPyrLK(pv,g,q,None,winSize=(25,25),maxLevel=3);ok=st[:,0]==1;d=np.median((n-q)[ok].reshape(-1,2),0)/s if ok.sum()>4 else np.zeros(2);o.append(o[-1]+d.astype(np.float32));q=n[ok].reshape(-1,1,2) if ok.sum()>8 else q;pv=g
    Q=np.array(o);k=np.exp(-.5*(np.arange(-15,16)/6.)**2);k/=k.sum();E=np.pad(Q,((15,15),(0,0)),'edge');return np.stack([np.convolve(E[:,i],k,'valid') for i in(0,1)],1)
def ring(f,c,r,g,m=None,col=MINT,w=95.,asp=1.,dots=0,body=.12,base=.13):
    """thin circles of light that fall on what is there: folds and walls keep their texture; the person covers them"""
    if g<=.003 or r<=1:return f
    dx,dy=xx-c[0],(yy-c[1])/asp;d=cv2.sqrt(dx*dx+dy*dy)-r;e=np.exp(-np.minimum((d/w)**2,30));q=.5+.5*np.cos(d*(2*np.pi/(w*.60)));q=q**4;q*=q
    if dots:q=q*(.5+.5*np.clip(np.cos(np.arctan2(dy,dx)*dots)*4,-1,1))
    L=e*(q*1.0+body)*g
    if m is not None:L=L*(1-m)
    a=f.astype(np.float32);lum=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.5).astype(np.float32)/255;K=L*(base+1.25*lum)*255;return np.clip(a+K[...,None]*col,0,255).astype(np.uint8)
_B=None
def brain():
    global _B
    if _B is None:
        from brain import make;v,a,h=make(900);v,a,h=[q[:,::-1].copy() for q in(v,a,h)];Y,X=np.mgrid[0:900,0:900]/900.;X=1-X
        hear=np.exp(-(((X-.55)/.12)**2+((Y-.50)/.07)**2))*h;st=1-np.clip((Y-.80)/.10,0,1);_B=(v*st,a*st,hear)
    return _B
def head(f,p,size,g,hear=0.,hcol=WHITE,clip_y=None,ang=0.,m=None):
    """p = middle of the skull; the brain is lit inside the real head: skin and hair stay as a dark glass over it"""
    if g<=.003:return f
    v,a,h=brain();s=size/760.;T=cv2.getRotationMatrix2D((450,400),-ang,s);T[:,2]+=np.float32([p[0]-450,p[1]-400]);w=lambda q:cv2.warpAffine(q,T,(W,H),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR)
    V,A_,E=np.minimum(w(v),.80),w(a),w(h);k=np.full((H,W),g,np.float32)
    if clip_y is not None:k=k*np.clip((clip_y-yy)/3.,0,1)
    x=f.astype(np.float32)/255;det=(x-cv2.GaussianBlur(x,(0,0),5))*(A_*k)[...,None];sk=np.exp(-(((xx-p[0])/(size*.66))**4+((yy-p[1]-size*.05)/(size*.62))**4))*k
    if m is not None:sk=sk*m
    x=x*(1-(.62*sk)[...,None]);x=x*(1-(A_*k*.52)[...,None])+(V*k*.74)[...,None]*MINT*np.float32([1.,1.,1.1])+((V**3)*k*.30)[...,None]+det*2.4
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(V*k,(270,480),interpolation=cv2.INTER_AREA),(0,0),14),(W,H));x=x+(gl*.42)[...,None]*MINT
    if hear>0:q=E*k*hear;gh=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(W,H));x=x+((q*(.35+1.1*V))+gh*.7)[...,None]*hcol
    return np.clip(x*255,0,255).astype(np.uint8)
def scan(f,y,k=1.):
    if k<=0:return f
    d=np.arange(H)-y;L=np.exp(-(d/2.6)**2)+np.exp(-(d/16.)**2)*.42+np.where(d<0,np.exp(np.minimum(d/90.,0)),0)*.12;return np.clip(f.astype(np.float32)+(L*k*255)[:,None,None].astype(np.float32)*np.float32([.84,.93,.50]),0,255).astype(np.uint8)
CA,SC,PO,US,LO,RE,WP,LI,SM=[lambda n=n:C(n) for n in('a-man-carefully','a-man-scanning','a-man-poring','a-man-using','a-man-looking','a-man-reading','woman-putting','listening','a-woman-reading-a-book-and')]
# ---- Danny
CX=250;SK=(395,425)   # skull centre in the carefully take, crop x=CX, zoom 1
def care(a,d,x=CX,z=(1.,1.05),y=0.,p=SK,ex=1.18):
    A=takes(CA(),a,d,x,z,y=y,ex=ex);return A
def s01():
    A=care(0.,1.6,x=265,z=(1.10,1.14),y=.10);M=Mat();c=(400,400)
    for i,f in enumerate(A):t=i/60;yield ring(f,c,330+250*t+120*t*t,.95*(1-.35*ss(1.1,1.6,t)),M(f),w=120)
def s01c(still=None):   # Danny from behind in the dark hallway of his own house; at the end of it, his name, lit
    BG=Store(resample(vidf('/tmp/w65/out/s01h.mp4'),30,60,76)) if still is None else [cv2.resize(still,(W,H))]*76
    src=C('walking-down-a-hallway');pr=subprocess.Popen(['ffmpeg','-v','error','-ss','4.80','-t','1.8','-i',src,'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def raw():
        while True:
            b=pr.stdout.read(1920*1080*3)
            if len(b)<1920*1080*3:return
            yield np.frombuffer(b,np.uint8).reshape(1080,1920,3)
    k=1.27;import onnxruntime as ort;net=ort.InferenceSession('/tmp/w71/u2net_human_seg.onnx',providers=['CPUExecutionProvider']);MT=[]   # u2net_human_seg (rembg release, Apache 2.0): white shirt on white tiles
    def cut(f):
        c=f[:,450:1620];x=(cv2.resize(c,(320,320),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225]);y=net.run(None,{net.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0].squeeze();y=(y-y.min())/(y.max()-y.min());m=np.zeros((1080,1920),np.float32);m[:,450:1620]=cv2.resize(y,(1170,1080),interpolation=cv2.INTER_CUBIC);return cv2.ximgproc.guidedFilter(f,m,5,40.)
    RW=Store(resample(raw(),24,60,75));RM=[cut(f) for f in RW];Q=[]
    for m in RM:   # where the head is, frame by frame, smoothed: he walks, the picture does not jump
        r=np.where((m[:,450:1620]>.5).sum(1)>40)[0][0];h_=m[r:r+190,450:1620]>.5;Q.append((450+np.where(h_)[1].mean(),r))
    Q=np.array(Q,float);kk=np.exp(-.5*(np.arange(-24,25)/3.)**2);kk/=kk.sum();Q=np.stack([np.convolve(np.pad(Q[:,j],24,'edge'),kk,'valid') for j in(0,1)],1)
    def both():
        for i,f in enumerate(RW):T=np.float32([[k,0,540-(Q[i,0]+5*np.sin(i/60*5.5))*k],[0,k,990-Q[i,1]*k+7*np.cos(i/60*11)]]);MT.append((np.clip(cv2.warpAffine(RM[i],T,(W,H)),0,1)*255).astype(np.uint8));yield cv2.warpAffine(f,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    A=Store(both());pr.kill()
    for i,f in enumerate(A):
        t=i/60;m=sum(MT[j].astype(np.float32) for j in(max(i-1,0),i,min(i+1,len(MT)-1)))/765;m=cv2.GaussianBlur(m,(0,0),1.6);m=np.clip((m-.40)/.45,0,1);lum=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
        fg=f.astype(np.float32)/255;fg=fg.mean(2,keepdims=True)*.72+fg*.28;v=(fg**1.55)*.40+.016;det=(lum-cv2.GaussianBlur(lum,(0,0),9))[...,None];v=np.clip(v+det*.22,0,1)*np.float32([1.10,1.05,.88])
        inn=cv2.GaussianBlur(m,(0,0),18);rim=np.clip((1-inn)*2.0,0,1)*m;up=np.clip((cv2.warpAffine(inn,np.float32([[1,0,0],[0,1,-30]]),(W,H))-inn)*2.2,0,1)*m;R=(rim**2*.10+up*.34)*(.30+1.3*lum)
        b=BG[min(i,75)].astype(np.float32)/255;o=b*(1-m[...,None])+(v+R[...,None]*np.float32([.92,1.,.55]))*m[...,None];yield np.clip(o*255,0,255).astype(np.uint8)
def s01d(still=None):   # his real face, eyes fixed; behind him, in the empty house, his name
    BG=Store(resample(vidf('/tmp/w65/out/s01h.mp4'),30,60,76)) if still is None else [cv2.resize(still,(W,H))]*76
    pr=subprocess.Popen(['ffmpeg','-v','error','-ss','15.60','-t','1.8','-i',CA(),'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def raw():
        while True:
            b=pr.stdout.read(1920*1080*3)
            if len(b)<1920*1080*3:return
            yield np.frombuffer(b,np.uint8).reshape(1080,1920,3)
    k=1.62;Lk=lut(1.18,.90);A=Store(fin(cv2.warpAffine(f,np.float32([[k,0,500-(545+26*i/75)*k],[0,k,880-45*k]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),Lk) for i,f in enumerate(resample(raw(),23.976,60,75)));pr.kill();M=Mat()
    for i,f in enumerate(A):
        m=M(f);m=cv2.GaussianBlur(m,(0,0),1.2);m=np.clip((m-.42)/.45,0,1)*(yy>860);lum=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;fg=f.astype(np.float32)/255
        v=(fg**1.22)*.62*np.float32([.92,.98,1.08])+.010;v=v/(1+np.maximum(v-.42,0)*1.4)
        inn=cv2.GaussianBlur(m,(0,0),12);rim=np.clip((1-inn)*2.0,0,1)*m;up=np.clip((cv2.warpAffine(inn,np.float32([[1,0,0],[0,1,-24]]),(W,H))-inn)*2.6,0,1)*m;R=(rim**2*.30+up*.45)*(.25+1.4*lum)
        b=cv2.GaussianBlur(BG[min(i,75)],(0,0),2.2).astype(np.float32)/255;o=b*(1-m[...,None])+(v+R[...,None]*np.float32([.85,1.,.42]))*m[...,None];yield np.clip(o*255,0,255).astype(np.uint8)
def name_plate(w,size,font=None):
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype(font or P.FONT,size);b=f.getbbox(w);im=Image.new('L',(b[2]+120,int(size*1.6)));ImageDraw.Draw(im).text((60,int(size*.12)),w,255,font=f);return np.asarray(im).astype(np.float32)/255
def s01b():   # his name lands on the curtain, right behind him, and he is alone
    A=care(0.,1.25,x=lambda u:300,z=(1.06,1.12),y=.08);M=Mat();g=name_plate('Danny',300);gh,gw=g.shape
    for i,f in enumerate(A):
        t=i/60;m=M(f);k=1.0+.10*t;T=np.float32([[k,0,430-30*t],[0,k,300-10*t]]);K=cv2.warpAffine(g,T,(W,H),flags=cv2.INTER_LINEAR)
        lum=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;sob=cv2.GaussianBlur(lum,(0,0),3)-cv2.GaussianBlur(lum,(0,0),16);K=cv2.remap(K,xx+sob*70,yy+sob*24,cv2.INTER_LINEAR)
        gl=cv2.resize(cv2.GaussianBlur(cv2.resize(K,(270,480),interpolation=cv2.INTER_AREA),(0,0),16),(W,H));L=(K*(.50+.95*lum)+gl*(.10+1.1*lum))*(1-m);spill=gl*m*.55*lum
        a=f.astype(np.float32)*(.80+.20*m[...,None])+((L+spill)*255)[...,None]*MINT*np.float32([1.,1.,1.25]);f=np.clip(a,0,255).astype(np.uint8);yield ring(f,(820,560),420+620*t,.55,m,w=80)
def s01e():   # 1/1/2027 opening: his name, made of light, goes into his ear; the room around him is empty
    from PIL import Image,ImageDraw,ImageFont
    A=takes(CA(),.35,2.16,lambda u:112+4*u,(1.,1.07),y=.10,ex=1.10);Q=track(A,(455,700),120);M=Mat();ft=ImageFont.truetype(P.FONT,420);L=[]
    for ch in 'DANNY':
        im=Image.new('L',(560,560));ImageDraw.Draw(im).text((280,280),ch,255,font=ft,anchor='mm');L.append(np.asarray(im).astype(np.float32)/255)
    E0=np.float32([447,702]);CT=np.float32([[0,0],[40,-330],[330,-520],[505,-400]])
    def at(u):a=1-u;return a**3*CT[0]+3*a*a*u*CT[1]+3*a*u*u*CT[2]+u**3*CT[3]
    U0=[.20,.38,.57,.78,1.0]
    for i,f in enumerate(A):
        t=i/60;e=E0+(Q[i]-Q[0]);K=np.zeros((H,W),np.float32);LT=np.zeros((H//4,W//4),np.float32);hit=0.
        for j,g in enumerate(L):
            u=U0[j]-.09*t-1.05*max(t-.95,0)**1.35
            if u<=0:hit=max(hit,float(np.exp(-max(-u,0)*5)));continue
            p=e+at(u)+np.float32([0,9*np.sin(t*5+j*1.3)*u]);sc=.11+.50*u**.9;d=at(min(u+.02,1.2))-at(max(u-.02,0));an=float(np.clip(-np.degrees(np.arctan2(d[1],d[0]))*.45*(1-u),-32,32))
            T=cv2.getRotationMatrix2D((280,280),an,sc);T[:,2]+=p-280;fd=float(ss(0,.10,u));K=np.maximum(K,cv2.warpAffine(g,T,(W,H),flags=cv2.INTER_AREA)*fd)
            dd=((xx[::4,::4]-p[0])**2+(yy[::4,::4]-p[1])**2);LT+=np.exp(-dd/(2*(240*sc+70)**2))*fd*sc
        LT+=np.exp(-((xx[::4,::4]-e[0])**2+(yy[::4,::4]-e[1])**2)/(2*95.**2))*hit*1.1
        small=cv2.resize(K,(270,480),interpolation=cv2.INTER_AREA);g1=cv2.resize(cv2.GaussianBlur(small,(0,0),5),(W,H));g2=cv2.resize(cv2.GaussianBlur(small,(0,0),20),(W,H));LT=cv2.resize(LT,(W,H))
        lum=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.2).astype(np.float32)/255;x=f.astype(np.float32)/255*.80;x=x+((lum*1.5+.02)*LT*.95)[...,None]*MINT
        x=x*(1-.55*K[...,None])+(K*.98)[...,None]*np.float32([.93,1.,.80])+(g1*.42+g2*.38)[...,None]*MINT;yield np.clip(x*255,0,255).astype(np.uint8)
def s02():
    A=takes(PO(),0.,2.78,745,(1.,1.05),ex=1.12);M=Mat()
    for i,f in enumerate(A):t=i/60;yield ring(f,(-260,620),330+2100*io(-.45,1.75,t),1.35*ss(0,.05,t)*(1-ss(.85,1.3,t)),M(f),w=150)
def s04():yield from takes(SC(),11.8,1.95,lambda u:585+45*u,(1.06,1.14),y=0.,ex=1.5,g=.80)
def s07():yield from takes(US(),0.,2.5,745,(1.,1.10),y=.55,ex=1.15)
def s07n():yield from takes(US(),2.,1.62,738,(1.10,1.18),y=.42,ex=1.18)   # a perfectly healthy person: him
def s08():yield from takes(CA(),6.55,1.5,lambda u:205-20*u,(1.12,1.17),y=.10,ex=1.22)   # eyes up, serious
def s02b():yield from takes(CA(),4.95,1.88,lambda u:268-45*u,(1.20,1.30),y=.12,ex=1.25)   # he blinks, and his eyes stay open: he heard it
def s12():yield from takes(SC(),8.9,2.32,lambda u:440+40*u,(1.,1.06),ex=1.5,g=.80)
def s17():yield from takes(SC(),3.4,1.85,lambda u:640+80*u,(1.,1.03),ex=1.5,g=.80)
def s20():yield from takes(C('man-looking-at'),9.1,2.35,lambda u:738-4*u,(1.10,1.18),y=.25,ex=.80,g=1.05)
def s33b():yield from takes(C('dr1080'),.2,1.60,lambda u:385+10*u,(1.0,1.05),y=.0,ex=2.1,g=.80)
def s22():yield from care(15.6,1.35,x=lambda u:330+10*u,z=(1.10,1.16),y=.05)
def s23():   # a real sound comes from outside, reaches the ear, wakes the place that hears
    A=care(3.4,3.3,x=235,z=(1.,1.05));P_=track(A,(420,330));M=Mat()
    for i,f in enumerate(A):
        t=i/60;m=M(f);p=P_[i]+HEAD;y=-60+900*io(.18,1.15,t);f=ring(f,(1500,760),1600*io(1.35,3.55,t),1.0*ss(1.4,1.8,t)*(1-ss(2.95,3.3,t)),m*.6,WHITE,w=120);f=head(f,p,BS,1.,1.15*ss(2.85,3.08,t),WHITE,y,m=m);yield scan(f,y,float(ss(-40,60,y)*(1-ss(700,830,y))))
def s25():   # now it starts inside
    A=care(7.5,2.4,x=290,z=(1.03,1.09));P_=track(A,(455,330));M=Mat()
    for i,f in enumerate(A):
        t=i/60;m=M(f);p=P_[i]+HEAD;h=ss(.95,1.25,t);f=ring(f,p+EAR,20+1500*io(1.0,3.0,t),1.25*ss(1.05,1.25,t),m*.55,MINT,w=120);yield head(f,p,BS,1.,1.2*h*(1-.35*ss(1.5,2.3,t)),MINT,m=m)
def s26():yield from takes(RE(),9.4,2.35,lambda u:560+20*u,(1.,1.06),ex=1.12)
def s27():   # five letters of light find their place on the wall in front of him
    from PIL import Image,ImageDraw,ImageFont
    A=takes(LO(),0.,3.5,lambda u:665+15*u,(1.,1.04),ex=1.10);M=Mat();ft=ImageFont.truetype(P.FONT,150);L=[];x=0
    for ch in 'Danny':
        im=Image.new('L',(260,260));ImageDraw.Draw(im).text((60,40),ch,255,font=ft);L.append((np.asarray(im).astype(np.float32)/255,x));x+=ft.getlength(ch)
    r=np.random.default_rng(4);S=[(r.uniform(-60,330),r.uniform(-330,260),r.uniform(-50,50)) for _ in L]
    for i,f in enumerate(A):
        t=i/60;m=M(f);K=np.zeros((H,W),np.float32)
        for j,(g,lx) in enumerate(L):
            k=float(io(1.35+.13*j,2.55+.10*j,t));bx,by=95+lx,300;sx,sy,an=S[j];px=(bx+sx+26*np.sin(t*.9+j*2))*(1-k)+bx*k;py=(by+300+sy+30*np.cos(t*.8+j*1.7))*(1-k)+by*k
            bl=.8+17*(1-k);q=cv2.GaussianBlur(g,(0,0),bl)*(1+3.0*(1-k)*.4);T=cv2.getRotationMatrix2D((130,130),an*(1-k),1.+.5*(1-k));T[:,2]+=np.float32([px-60,py-40]);K+=cv2.warpAffine(q,T,(W,H))*float(ss(.0,.7,t))*(.42+.58*k)
        g2=cv2.resize(cv2.GaussianBlur(cv2.resize(K,(270,480),interpolation=cv2.INTER_AREA),(0,0),8),(W,H));K=(K+.55*g2)*(1-m);lum=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
        yield np.clip(f.astype(np.float32)+(K*(.30+.9*lum)*255)[...,None]*np.float32([.62,.88,1.05]),0,255).astype(np.uint8)
def s30():yield from takes(US(),6.,2.65,745,(1.03,1.),y=.5,ex=1.12)
def s31():
    A=takes(PO(),3.,3.75,lambda u:735-15*u,(1.,1.06),y=.35,ex=1.12);P_=track(A,(600,720),90);M=Mat()
    for i,f in enumerate(A):
        t=i/60;m=M(f);c=P_[i];b=ss(.25,.9,t)
        for k,(r,ph) in enumerate(((150,0),(235,1.1),(320,2.3),(410,3.1))):f=ring(f,c,r+12*np.sin(t*1.5+ph)+26*t,float((.34-.05*k)*b*(1-.55*ss(2.2,2.7,t))),m,MINT,w=34,dots=26+8*k,body=0)
        yield ring(f,c,235+26*t+1100*io(2.05,4.3,t),1.30*ss(1.95,2.45,t),m,MINT,w=120)
def s32():yield from care(1.7,1.6,x=lambda u:262,z=(1.0,1.04))
def s36():yield from takes(PO(),9.,1.65,735,(1.06,1.),y=.6,ex=1.12)
def s37():   # the first picture again; this time the arc has a centre
    N=4.95;A=care(10.5,N,x=lambda u:285+75*io(-.1,1.1,u),z=(1.14,1.),y=.10);P_=track(A,(471,309));M=Mat()
    for i,f in enumerate(A):
        t=i/60;m=M(f);zz=1.14-.14*float(io(-.15,1.15,t/N));p=P_[i]+HEAD*zz;y=-60+1100*io(2.25,3.5,t);f=ring(f,p+EAR,330+80*np.sin(t*.9)*.5+95*t,.80*(1-ss(3.3,3.8,t)),m,MINT,w=120);f=ring(f,p+EAR,20+900*io(3.35,5.6,t),1.35*ss(3.4,3.65,t),m*.6,MINT,w=120)
        f=head(f,p,BS*zz,1.,1.0*np.exp(-((t-3.7)/.35)**2)+.35*ss(3.5,3.9,t),MINT,y,m=m) if y>0 else f;yield scan(f,y,float(ss(-40,60,y)*(1-ss(880,1030,y)))) if y>-50 else f
HEAD=np.float32([-48,80]);EAR=np.float32([-20,52]);BS=452
# ---- the volunteer: the panes of her window become the squares of the test
_PL=None
def plates():
    global _PL
    if _PL is None:
        cam=((0,2.34,3.2),(0,2.34,12),.60);L=[P.F(0.,cam[0],cam[1],cam[2],p) for p in(.075,.82)];q=list(P.shoot(L,1080,1920,24));_PL=[cv2.GaussianBlur(x[...,::-1],(0,0),2.2).astype(np.float32)/255 for x in q]
    return _PL
def vol(src,a,d,x,z,glow,speed=1.,y=0.,extra=None,py=-120,ps=1.):
    lo,hi=plates();first=None
    A=Store(read(src,a,d,x,z,y=y,speed=speed));Tk=track(A,(900,240),260);M=[]
    for i,f in enumerate(A):
        t=i/60;g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;k=np.clip((g-.085)/.10,0,1);k=cv2.GaussianBlur(k,(0,0),1.1);e=glow(t);pl=cv2.addWeighted(lo,1-e,hi,e,0);o=Tk[i]-Tk[0];zz=1.+.05*i/len(A)
        T=np.float32([[zz*ps,0,540-540*zz*ps+o[0]],[0,zz*ps,960-960*zz*ps+o[1]+py]]);pl=cv2.warpAffine(pl,T,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);fog=ss(1500,1050,yy)
        wrap=cv2.resize(cv2.GaussianBlur(cv2.resize(pl*k[...,None],(135,240),interpolation=cv2.INTER_AREA),(0,0),4.5),(W,H));body=np.clip(f.astype(np.float32)/255*1.05*(1-k[...,None]),0,.19)*np.float32([1.05,1.,.92])
        q=pl*k[...,None]*fog[...,None]+body+wrap*(.05+.17*(1-k[...,None]))+np.float32([.022,.017,.013]);q=np.clip(q*255,0,255).astype(np.uint8)
        yield extra(q,t,i,1-k,A) if extra else q
KW=([0,1,2,3,4,5,6.5,8,9,10,11,12,13,14,15,17],[750,735,715,700,690,680,675,625,592,585,615,705,802,870,890,890]);KL=([0,.6,1.2,1.8,2.4,3,3.6,4.2,4.8,5.4,6],[790,705,660,615,570,562,540,570,600,592,495])
def fol(K,a,d,off=0):
    T=np.linspace(a-1.2,a+d+1.2,97);Y=np.interp(T,*K);k=np.hanning(25);k/=k.sum();Y=np.convolve(np.pad(Y,12,'edge'),k,'valid');return lambda u:float(np.clip(np.interp(a+d*u,T,Y)-304+off,0,1312))
def pulse(t,a,d=.40):return ss(a-.02,a+.12,t)*(1-ss(a+d-.05,a+d+.30,t))
def s09():yield from vol(WP(),0.05,1.85,fol(KW,0,1.9),(1.,1.03),lambda t:0.)
def s14():   # squares and beep together: the ring closes on her ears
    def ex(q,t,i,b,A):
        for a in(.35,1.35,2.35):u=t-a;q=ring(q,(540,900),640*(1-io(0,.62,u))+150,1.5*ss(0,.08,u)*(1-ss(.5,.72,u)),None,WHITE,w=46,base=.55) if 0<u<.8 else q
        return q
    yield from vol(WP(),6.5,3.1,fol(KW,6.5,3.1),(1.,1.03),lambda t:max(pulse(t,a) for a in(.35,1.35,2.35)),extra=ex)
B15=[.10,.80,1.50];L15=2.52
def s15():
    def ex(q,t,i,b,A):
        for a in B15:u=t-a;q=ring(q,(540,900),640*(1-io(0,.42,u))+150,1.5*ss(0,.07,u)*(1-ss(.34,.48,u)),None,WHITE,w=46,base=.55) if 0<u<.5 else q
        return q
    yield from vol(WP(),9.6,3.4,fol(KW,9.6,3.4),(1.10,1.18),lambda t:max([pulse(t,a,.34)*.50 for a in B15]+[pulse(t,L15,.55)]),y=.25,extra=ex)
def s16():yield from vol(LI(),3.95,2.0,fol(KL,3.95,2.),(1.,1.04),lambda t:0.)
def s18():yield from vol(WP(),12.45,4.2,fol(KW,12.45,4.2),(1.,1.06),lambda t:0.)
def s19():   # the squares, no beep; the ring opens from inside her head
    def ex(q,t,i,b,A):
        y=-60+1500*io(.55,1.75,t);u=t-2.50;q=ring(q,(540,860),30+950*io(-.15,1.6,u),1.7*ss(0,.15,u),None,MINT,w=95,base=.75) if u>0 else q;return scan(q,y,float(ss(-40,60,y)*(1-ss(1250,1430,y))))
    yield from vol(LI(),0.,3.0,fol(KL,0,2.85),(1.02,1.10),lambda t:pulse(t,.10,.7)+.55*ss(2.3,2.6,t),speed=.95,extra=ex)
ST=lambda:C('a-student-studying');SL=lambda:C('girl-waking-up')
def s05b():yield from takes(ST(),1.0,1.40,lambda u:800-30*u,(1.06,1.12),y=.12,ex=1.05,g=.92)   # college students: one real one, late, alone
def s10b():yield from vol(LI(),.7,1.55,fol(KL,.7,1.55),(1.10,1.16),lambda t:0.)   # listen for a beep: she does it with us
def s28b():   # asleep, and something under the blanket stirs; night light
    b=lut(.92,.98,.30,(1.20,1.0,.80))
    for i,f in enumerate(read(SL(),1.75,1.66,lambda u:640+15*u,(1.12,1.20),y=.08)):yield fin(f,b)
# 2/1/2027: he takes the test himself, in his own room: the squares are thrown by light on his curtain and wall (no stranger with headphones any more)
_ck={}
def squares(f,m,e,t=0.,box=(300,1284,130,1278),sq=164,dim=.50,slope=.0):
    """a projector throws a board of light behind him: folds bend it, he stands in front of it and its light falls on him"""
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;lo=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(135,240),interpolation=cv2.INTER_AREA),(0,0),7),(W,H));cl=cv2.GaussianBlur(g,(0,0),2.2)/(lo+.03);bend=np.clip(cl-1,-.6,.6)*16
    u=(xx-box[0]+bend)/sq;v=(yy-box[2]+slope*(xx-540)+bend*.3)/sq;a=np.sin(u*np.pi)*np.sin(v*np.pi);k=np.clip(.5+a*9,0,1);x0,x1,y0,y1=box
    edge=np.clip((u*sq-7)/9,0,1)*np.clip((x1-x0-u*sq-7)/9,0,1)*np.clip((v*sq-7)/9,0,1)*np.clip((y1-y0-v*sq-7)/9,0,1)
    k=k*edge*np.clip(cl,.45,1.5);bg=1-m;wl=np.exp(-(((xx-700)/620)**2+((yy-700)/800)**2));x=f.astype(np.float32)/255
    base=x*(dim*bg+(dim*.92+.55*e*wl)*(1-bg))[...,None];return np.clip((base+((k*(.05+.80*e)+.07*e*wl)*bg)[...,None]*np.float32([.80,.95,1.]))*255,0,255).astype(np.uint8)
EAR=lambda a,d,px:(lambda u:363+8.2*(a+d*u)-px/1.78)
def danny(a,d,px,z=(1.,1.04),y=.10,ex=1.10):
    A=takes(CA(),a,d,EAR(a,d,px),z,y=y,ex=ex);return A,track(A,(px,395*1.78+2),130),Mat()
def s09n():   # "Try something": the lamp goes down and a board of light appears behind him
    A,Q,M=danny(8.0,1.85,330)
    for i,f in enumerate(A):t=i/60;k=float(io(.15,.95,t));g=squares(f,M(f),.42*float(io(.35,1.25,t)),dim=1-.50*k);yield cv2.addWeighted(f,1-k,g,k,0)
def s14n():   # square and beep together: a white ring closes on his ear
    A,Q,M=danny(9.7,3.1,330,(1.02,1.07))
    for i,f in enumerate(A):
        t=i/60;m=M(f);e=max(float(pulse(t,a)) for a in(.35,1.35,2.35));f=squares(f,m,.10+.90*e)
        for a in(.35,1.35,2.35):
            u=t-a
            if 0<u<.8:f=ring(f,tuple(Q[i]),760*(1-float(io(0,.62,u)))+34,1.45*float(ss(0,.08,u)*(1-ss(.5,.74,u))),None,WHITE,w=54,base=.50)
        yield f
def s16n():   # the question: the squares are dark again, his headphones on the table
    A=takes(LO(),9.6,2.0,lambda u:928+12*u,(1.,1.05),y=.0,ex=1.18);M=Mat()
    for i,f in enumerate(A):yield squares(f,M(f),.16,box=(190,1010,-60,1088),sq=164,dim=.62)
def s19n():   # the squares, no beep; the mint line finds it: a ring opens from inside his head. Then the lamp comes back: a healthy man at home
    A,Q,M=danny(12.9,4.45,400,(1.02,1.10))
    for i,f in enumerate(A):
        t=i/60;m=M(f);b=float(io(2.95,3.65,t));e=float(pulse(t,.10,.7))+.45*float(ss(2.0,2.4,t));g=squares(f,m,min(.10+.9*e,1.));f=cv2.addWeighted(f,b,g,1-b,0)
        y=-60+1500*float(io(.50,1.60,t));u=t-2.05;c=(Q[i][0]+70,Q[i][1]-90)
        if u>0:f=ring(f,c,26+1150*float(io(-.15,2.1,u)),1.7*float(ss(0,.15,u)*(1-ss(1.5,2.2,u))),None,MINT,w=95,base=.60)
        yield scan(f,y,float(ss(-40,60,y)*(1-ss(1250,1430,y))))
SH=dict(s09n=1.85,s14n=3.1,s16n=2.0,s19n=4.45,s07n=1.60,s01e=2.14,s02b=1.88,s33b=1.60,s05b=1.40,s10b=1.55,s28b=1.66,s01=1.6,s01b=1.25,s01c=1.25,s01d=1.25,s02=2.78,s04=1.95,s07=2.5,s08=1.5,s09=1.85,s12=2.32,s14=3.1,s15=3.4,s16=2.0,s17=1.85,s18=4.2,s19=3.0,s20=2.35,s22=1.35,s23=3.3,s25=2.4,s26=2.35,s27=3.5,s30=2.65,s31=3.75,s32=1.6,s36=1.65,s37=4.95)
def run(n,st):
    if st:
        a=[f for i,f in enumerate(globals()[n]())];k=[a[int(j)] for j in np.linspace(2,len(a)-3,5)];cv2.imwrite(f'{O}st_{n}.jpg',np.hstack([cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in k]));print(n,len(a),flush=True);return
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','30','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{O}v_{n}.part.mp4'],stdin=subprocess.PIPE);k=0
    for f in globals()[n]():q.stdin.write(f.tobytes());k+=1
    q.stdin.close();q.wait();os.replace(f'{O}v_{n}.part.mp4',f'{O}v_{n}.mp4');print('DONE',n,k,round(SH[n]*60),flush=True)
if __name__=='__main__':
    for n in(SH if sys.argv[1]=='all' else sys.argv[1].split(',')):run(n,'--stills' in sys.argv)

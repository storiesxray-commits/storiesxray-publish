"""Real takes of xr061, graded and with our light inside the body. /opt/fv/bin/python real.py <work> <shot,..>|all [--stills t,..]
Raw clips in /tmp/m61/<id>.mp4 (Mixkit) and /tmp/cv/*.mp4 (Coverr); see videos/xr061-piece-of-you/footage.json. Composed straight at 60 fps (the line and the light have to land on every frame; never interpolate a finished composite)."""
import sys,os,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from smooth import resample
W0=sys.argv[1]; W,H=1080,1920; FL='/tmp/fl'; FP=60
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1))
MI=np.float32([205,255,60])/255; AM=np.float32([40,150,255])/255   # BGR lights: mint = the son's cells, amber = the mother's
def read(src,a,d,crop,z=(1.,1.),fps=None):
    """crop = (x,y,w) of the 9:16 window in source pixels, or a function of u 0..1; z = push in"""
    f=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(d+.3),'-i',src,'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    w,h=[int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(',')[:2]]; fps=fps or FP; n=int(round(d*fps))
    nf=eval(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',src]).decode().strip().strip(','))
    def raw():
        while True:
            b=f.stdout.read(w*h*3)
            if len(b)<w*h*3: return
            yield np.frombuffer(b,np.uint8).reshape(h,w,3)
    for i,im in enumerate(resample(raw(),nf,fps,n)):
        u=i/max(n-1,1); x,y,cw=crop(u) if callable(crop) else crop; k=z[0]+(z[1]-z[0])*io(0,1,u); w2=cw/k; h2=w2*16/9; cx,cy=x+cw/2,y+cw*8/9; s=W/w2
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
    P=np.array(o); k=np.exp(-.5*(np.arange(-18,19)/6.4)**2); k/=k.sum(); Q=np.pad(P,((18,18),(0,0)),'edge'); return np.stack([np.convolve(Q[:,i],k,'valid') for i in(0,1)],1)
def cool(x):   # X-ray twin in cold blue-grey, so the only mint thing is the son's light
    v=x.max(2).astype(np.float32)/255; o=np.stack([v*.86+.050,v*.70+.030,v*.52+.018],-1)*.86; return np.clip(o*255,0,255).astype(np.uint8)
def vid(p):
    c=cv2.VideoCapture(p)
    while True:
        ok,f=c.read()
        if not ok: return
        yield f
def vid60(p): n=int(cv2.VideoCapture(p).get(cv2.CAP_PROP_FRAME_COUNT)); return resample(vid(p),30,FP,n*FP//30)
def at(P,i): u=min(i*30/FP,len(P)-1); j=int(u); return P[j]*(1-u+j)+P[min(j+1,len(P)-1)]*(u-j)   # a 30 fps track read at FP
def scanline(f,y,k=1.):   # the mint line of the channel, horizontal, with a short soft trail above
    d=np.arange(H)-y; L=np.exp(-(d/2.6)**2)*1.0+np.exp(-(d/16.)**2)*.42+np.where(d<0,np.exp(d/90.),0)*.12; o=f.astype(np.float32)+(L*k*255)[:,None,None]*np.float32([.84,.93,.50]); return np.clip(o,0,255).astype(np.uint8)
C='/tmp/cv/pregnant-couple-4y9klkr1hg.mp4'; M=lambda i:f'/tmp/m61/{i}.mp4'
def mom(a,d,z=(1,1.03),x=1950,w=1215,y=0): return lambda:(grade(f,'now') for f in read(M(4573),a,d,(x,y,w),z))
def s02():
    A=(grade(f,'now') for f in vid60(f'{W0}/m02.mp4')); X=(cool(f) for f in vid60(f'{W0}/m02_x.mp4')); hrt=np.load(f'{W0}/m02_p.npy') if os.path.exists(f'{W0}/m02_p.npy') else None
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/FP; y=-60+2150*io(2.42,3.75,t); p=at(hrt,i); b=1+.16*np.exp(-(((t-3.35)*1.05%1-.12)/.10)**2)
        x=light(x,p,58*b,1.25*ss(2.9,3.3,t)); o=np.where((yy<y)[...,None],x,f) if y>0 else f; o=scanline(o,y,ss(-40,60,y)*(1-ss(1960,2080,y))) if y>-50 else o; k=1+.55*io(3.75,4.6,t); M_=cv2.getRotationMatrix2D((float(W/2+(p[0]-W/2)*min(1,(k-1)*1.6)),float(p[1])),0,k); yield cv2.warpAffine(o,M_,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s29():
    A=(grade(f,'now') for f in vid60(f'{W0}/m29.mp4')); X=vid60(f'{W0}/m29_x.mp4'); P=np.load(f'{W0}/m29_p.npy'); BR=cv2.imread(f'{FL}/b_020.png',-1).astype(np.float32)
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/FP; x=cool(x); p_=at(P,i); (ex,ey),(mx,my)=p_[:2],p_[2:4]; L=np.hypot(mx-ex,my-ey); an=np.degrees(np.arctan2(mx-ex,my-ey)); s=L*2.02/451; T=cv2.getRotationMatrix2D((232,230),-an*-1.,s); T[:,2]+=np.float32([ex-(mx-ex)*.90,ey-(my-ey)*.90])-np.float32([232,230]); w=cv2.warpAffine(BR,T,(W,H),flags=cv2.INTER_CUBIC); a=np.clip(w[...,3:]/255,0,1)*(1-ss(ey-(my-ey)*.10,ey+(my-ey)*.12,yy))[...,None]; x0=x.astype(np.float32); x=np.clip(x0*(1-.80*a)+w[...,:3].clip(0,255)*a*.80+np.clip(x0-120,0,255)*a*.9,0,255).astype(np.uint8)
        q=(ex-(mx-ex)*.95+L*.38,ey-(my-ey)*.95); g_=float(ss(1.0,1.35,t)); m_=np.exp(-((xx-q[0])**2+(yy-q[1])**2)/(2*30.**2))[...,None]*g_; x=np.clip(x*(1-.92*m_)+np.float32([200,240,60])*m_*.95,0,255).astype(np.uint8); x=light(x,q,30*(1+.12*np.sin(t*9)),.55*g_); y=-60+1250*io(.55,1.35,t); band=(yy<y)&(yy>-1); o=np.where(band[...,None],x,f) if y>0 else f; o=scanline(o,y,ss(-40,60,y)*(1-ss(1000,1180,y))) if y>-50 else o
        if y>0: e=np.clip((yy-(y-150))/150,0,1)[...,None]*float(ss(1000,1180,y)); o=np.where((yy<y)[...,None],(x*(1-e)+f*e),o).astype(np.uint8)
        k=1+.95*io(1.35,2.1,t); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((float(q[0]),float(q[1])),0,k),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s05r():   # the hand slides away; the mint line opens the belly: baby, cord, placenta
    A=[grade(f,'then') for f in read(C,2.55,3.0,(1040,0,608),(1.,1.10))]; P=track(A,(620,860),200); vig=np.exp(-(((xx-590)/470)**4+((yy-900)/640)**4))
    for i,f in enumerate(A):
        t=i/FP; x=np.clip((f.astype(np.float32)*.20)*np.float32([.72,.62,1.05])+np.float32([8,8,26]),0,255); b=np.mean([cv2.imread(f'{FL}/baby_{min(j,101):03d}.png',-1).astype(np.float32) for j in(i*30//FP,(i*30+FP-1)//FP)],0,dtype=np.float32); k=1.22; S=np.float32([[k,0,P[i,0]-315*k-10],[0,k,P[i,1]-470*k+30]]); rgb=cv2.warpAffine(b[...,:3],S,(W,H),flags=cv2.INTER_CUBIC); a=cv2.warpAffine(b[...,3],S,(W,H),flags=cv2.INTER_CUBIC).clip(0,255)[...,None]/255
        fl=np.exp(-(((xx-P[i,0])/430)**2+((yy-P[i,1])/600)**2))[...,None]*np.float32([22,34,120]); w=x+fl; w=w*(1-a)+rgb.clip(0,255)*1.0+0; cloth=cv2.GaussianBlur(f,(0,0),1.2).astype(np.float32); w=w+(cloth-cv2.GaussianBlur(f,(0,0),14).astype(np.float32))*.35; m=vig[...,None]; w=w*m+(f*.42)*(1-m); y=-60+2150*io(.12,1.05,t)
        o=np.where((yy<y)[...,None],np.clip(w,0,255),f).astype(np.uint8); o=scanline(o,y,ss(-40,60,y)*(1-ss(1960,2080,y))) if y>-50 else o; k2=1+1.5*io(2.15,2.95,t)**1.5; c=(P[i,0]-40,P[i,1]-360); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((float(c[0]),float(c[1])),0,float(k2)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def s35():   # she listens, looks down, and the smile opens on "a little of her"; amber = her mother's cells
    A=(grade(f,'then') for f in vid60(f'{W0}/y35.mp4')); X=(cool(f) for f in vid60(f'{W0}/y35_x.mp4')); P=np.load(f'{W0}/y35_p.npy')
    for i,(f,x) in enumerate(zip(A,X)):
        t=i/FP; sh=at(P,i); p=(sh[0]+20,sh[1]+175); y=-60+2150*io(.30,1.30,t); y2=-60+2150*io(2.45,3.35,t); xl=light(x,p,46*(1+.12*np.sin(t*6)),1.5*ss(1.15,1.6,t),AM); o=np.where(((yy<y)&(yy>=y2))[...,None],xl,f)
        for q in(y,y2): o=scanline(o,q,ss(-40,60,q)*(1-ss(1960,2080,q))) if q>-50 else o
        o=light(o,p,38,.50*ss(3.0,3.4,t)*(1-ss(4.0,4.5,t)),AM); k=1.03+.05*io(0,5.45,t); yield cv2.warpAffine(o,cv2.getRotationMatrix2D((540,620),0,float(k)),(W,H),flags=cv2.INTER_CUBIC)
cv=lambda n:f'/tmp/cv/{n}.mp4'; KISS=cv('son-kisses-mom-zt3xwlo3qw'); HUG=cv('mom-hugs-her-son-near-the-christmas-tree-aau6cs4eaa'); HAT=cv('mom-dresses-son-in-a-santa-hat-zoqcqazf9j'); ECO=cv('pregnant-woman-decorating-the-babys-room-vmhgja0g2o'); FOLD=cv('folding-baby-clothes-5mxpnit1bk'); PACK=cv('mom-packing-baby-clothes-in-the-wardrobe-5rxsyws4ac'); THINK=cv('pregnant-woman-arranging-a-baby-room-c5ekreftif')
def crisp(f): return cv2.addWeighted(f,1.55,cv2.GaussianBlur(f,(0,0),2.2),-.55,0)          # 1080p sources are enlarged 1.8x: give the edges back, gently
def lerpK(K,t):   # smooth keyed values
    T=[k[0] for k in K]; Y=np.array([np.atleast_1d(k[1]) for k in K],float); i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); u=ss(T[i],T[i+1],t); return Y[i]*(1-u)+Y[i+1]*u
def then(src,a,d,crop,z=(1.,1.04)): return [crisp(grade(f,'then')) for f in read(src,a,d,crop,z)]
def s01():   # his kiss: the light goes from him into her on "you" (0.65) and stays when he pulls away
    A=then(KISS,2.3,2.6,(500,0,608),(1.,1.05)); H_=track(A,(960,820),130); M_=track(A,(270,880),130)
    for i,f in enumerate(A):   # his cheek -> their lips -> her cheek -> her neck, where it stays
        t=i/FP; a=H_[i]+(-10,70); l=M_[i]+(168,55); c=M_[i]+(25,95); e=M_[i]+(-20,330); k1,k2,k3=io(.30,.72,t),io(.72,1.12,t),io(1.12,2.05,t); p=((a*(1-k1)+l*k1)*(1-k2)+c*k2)*(1-k3)+e*k3; f=light(f,p,50,(1.05+.30*np.exp(-((t-.95)/.16)**2))*(1-.95*np.exp(-((t-.69)/.18)**4)),MI); yield f
def s04():   # she puts the scan of him on the shelf
    A=then(ECO,20.12,2.85,lambda u:(330+190*io(.15,.95,u),0,608),(1.,1.14)); yield from A
def s07():   # he lets go and is gone; she stays looking
    A=then(KISS,3.60,3.55,lambda u:(610-105*io(.05,.55,u),0,608),(1.,1.06)); yield from A
def s13():   # baby clothes kept for years: sun and night pass over them, slowly
    A=then(FOLD,3.95,3.42,(520,0,608),(1.,1.07))
    for i,f in enumerate(A):
        t=i/FP; o=f.astype(np.float32); w=np.zeros((H,W),np.float32); nt=np.zeros((H,W),np.float32)
        for k in range(4): c=-500+1050*(t-.25-.78*k)*1.25; w+=np.exp(-((xx+.35*yy-c-300)/210)**2)*(1 if t>.0 else 0); nt+=np.exp(-((xx+.35*yy-c+260)/230)**2)
        w=w.clip(0,1)[...,None]; nt=nt.clip(0,1)[...,None]*float(ss(.1,.5,t)); o=o*(1-.46*nt*np.float32([.35,.8,1.]))+o*w*np.float32([.05,.24,.46])*float(ss(.1,.5,t)); yield np.clip(o,0,255).astype(np.uint8)
def s15():   # down over her own skin: the light pulses, small pale ones under the surface turn to it
    A=then(PACK,14.95,2.6,lambda u:(640-20*u,0,608),(1.,1.06)); P=track(A,(560,1500),220) if False else None
    for i,f in enumerate(A):
        t=i/FP; y=lerpK([(0,1560),(.5,1500),(1.0,1130),(1.5,800),(2.0,560),(2.6,470)],t)[0]; p=np.array([float(lerpK([(0,430),(1.5,415),(1.95,250),(2.6,320)],t)[0]),y+45]); f=light(f,p,46,(.95+.22*np.sin(t*6.3))*ss(.05,.4,t))
        for k in range(5): an=k*1.26+.4; r=520*(1-.62*io(.5,2.5,t+k*.06))+30*np.sin(k*2+t*2); q=p+(np.cos(an)*r*.8,np.sin(an)*r*.62); f=light(f,q,27,.34*ss(.5+.08*k,1.0+.08*k,t),np.float32([225,238,255])/255)
        yield f
def incell(plate,src,a,d,crop,R,z=(1.,1.06),cy=860):   # a real take living inside a glowing cell, bent by its curve
    B=[f for f in read(plate,0,d,(0,0,1080))]; A=then(src,a,d,crop,z); r=np.hypot(xx-540,yy-960)
    for i,(b,f) in enumerate(zip(B,A)):
        t=i/FP; q=r/R; k=1/(1+.22*np.clip(q,0,1)**3); mx=(540+(xx-540)*1.0/k*.86).astype(np.float32); my=(cy+(yy-960)/k*.86).astype(np.float32); g=cv2.remap(f,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=(ss(1.0,.80,q)*float(ss(.0,.5,t)))[...,None]; tint=g.astype(np.float32)*np.float32([1.08,1.18,1.06])+np.float32([16,20,8]); o=b.astype(np.float32); sp=np.clip(o-150,0,255)*.5; o=o*(1-m*.90)+tint*m*.95+sp*m; yield np.clip(o,0,255).astype(np.uint8)
def s18(): yield from incell(f'{FL}/s18.mp4',HAT,2.1,2.9,(485,20,560),545)
def s09b(): yield from then(HAT,.10,1.6,(690,10,600),(1.02,1.07))   # "women who'd had sons": one of them, with hers
def s31(): yield from incell(f'{FL}/s31.mp4',HUG,2.55,2.25,(330,0,608),490,cy=560)
def s20():   # a real mother mouse over her pups (US Army film, 1957, public domain; cleaned and frozen to /tmp/p61/ph/mm.npy at 23.976 fps)
    A=np.load('/tmp/p61/ph/mm.npy',mmap_mode='r')[50:]; F=[]; k=1080/548.
    for i in range(92):   # dust: a speck lives in one frame only
        a,b,c=[A[j].astype(np.int16) for j in(i,i+1,i+2)]; m=((np.abs(b-a).max(2)>26)&(np.abs(b-c).max(2)>26)&(np.abs(a-c).max(2)<14)).astype(np.uint8); m=cv2.dilate(m,np.ones((3,3),np.uint8))[...,None]; F.append(np.where(m,(a+c)//2,b).astype(np.uint8)[4:470,2:604])
    v=np.clip((yy-400)/140,0,1)*np.clip((1330-yy)/140,0,1); v=(v*v*(3-2*v))[...,None]; dim=np.interp(yy[:,0],[0,330,620,1180,1500,1920],[.30,.62,1,1,.46,.30]).astype(np.float32)[:,None,None]
    for i,f in enumerate(resample(iter(F),24000/1001,FP,int(3.35*FP))):
        t=i/FP; z=1+.07*io(0,3.4,t); s=k*z; cx,cy=300+14*io(0,3.4,t),250; T=np.float32([[s,0,540-cx*s],[0,s,850-cy*s]]); g=cv2.warpAffine(f,T,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        g=cv2.addWeighted(g,1.5,cv2.GaussianBlur(g,(0,0),2.6),-.5,0); q=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(270,480),interpolation=cv2.INTER_AREA),(0,0),42),(W,H)).astype(np.float32); o=g.astype(np.float32)*v+q*(1-v)
        o=o/255; o=np.where(o>.5,.5+(o-.5)*.52,o)*np.float32([.84,.93,1.0])*dim*.92; o=np.clip(o,0,1)
        for p,r,col,a,b in(((230,256),17,MI,1.95,.10),((256,270),20,MI,2.05,.12),((274,250),15,MI,2.12,.10),((247,238),14,MI,2.2,.12),((345,292),40,np.float32([24,70,255])/255,2.6,.22)):   # the unborn ones (mint), then her heart (red, beating)
            x,y=(p[0]-cx)*s+540,(p[1]-cy)*s+850; G=float(ss(a-.15,a+.35,t))*(1+b*np.sin(t*(3 if r<30 else 15))); d=np.hypot(xx-x,(yy-y)*1.15)/r; M=(np.exp(-d*d*.8)*G).clip(0,1)[...,None]; o=o*(1-M*.80)+col*M*(.62+.55*o.mean(2,keepdims=True)); o=o+col*np.exp(-d*d*.10)[...,None]*(.10 if r>30 else .05)*G
        n=np.random.default_rng(i//2).normal(0,.012,(H//2,W//2)).astype(np.float32); o=o+cv2.resize(n,(W,H))[...,None]; yield np.clip(o*255,0,255).astype(np.uint8)
def s25():   # the scan reaches her chest, slows and gives up; she stays there, thinking, under the channel name
    A=then(THINK,11.35,6.65,lambda u:(float(lerpK([(0,1130),(.10,1240),(.24,1080),(.45,1050),(.75,1130),(1,1090)],u)[0]),0,608),(1.,1.05)); P=track(A,(560,1330),200)
    for i,f in enumerate(A):
        t=i/FP; f=light(f,P[i],34,.55*ss(.2,.8,t)*(1-ss(2.1,2.6,t))); y=-60+1330*io(.30,1.75,t); k=ss(-40,60,y)*(1-ss(1.55,2.25,t))*(1-.35*np.sin(t*34)*ss(1.3,1.6,t)); yield scanline(f,y,float(k)) if y>-50 else f
def s34():   # her light goes down into him
    A=then(C,5.55,2.95,(1060,0,608),(1.,1.05)); P=track(A,(560,840),220)
    for i,f in enumerate(A):
        t=i/FP; k=io(.35,2.05,t); a=P[i]+(150,-760); b=P[i]+(20,60); p=a*(1-k)+b*k; f=light(f,b,40,.55,MI); yield light(f,p,46,1.0*ss(.05,.4,t)*(1+.25*np.exp(-((t-2.1)/.2)**2)),AM)
def s36():   # the seconds before the kiss of frame 0: he comes to her, both lights lit; it ends exactly where the video begins
    A=then(KISS,0.,2.3,(500,0,608),(1.,1.0)); B=then(KISS,1.5,.85,(500,0,608),(1.,1.0)); b=track(B[::-1],(960,820),130)[::-1]; a=track(A[::-1],(270,880),130)[::-1]
    for i,f in enumerate(A):
        t=i/FP; k=i-(len(A)-len(B)); f=light(f,a[i]+(25,95),46*(1+.30*np.exp(-((t-.95)/.16)**2)),.80+.50*np.exp(-((t-.95)/.18)**2)); u=ss(1.5,1.75,t)*(1-ss(1.95,2.3,t))
        if k>=0: f=light(f,b[k]+(-10,70),44,.80*u,AM); f=light(f,b[k]+(-10,70),50,1.05*ss(1.95,2.3,t),MI)
        f=light(f,a[i]+(25,95),1,0); yield f
SH=dict(s01=(s01,2.6),s04=(s04,2.85),s07=(s07,3.55),s13=(s13,3.42),s15=(s15,2.6),s18=(s18,2.9),s20=(s20,3.35),s09b=(s09b,1.6),s25=(s25,6.65),s31=(s31,2.25),s34=(s34,2.95),s36=(s36,2.3),s02=(s02,4.6),s05r=(s05r,2.95),s11=(mom(18.15,1.35,(1.18,1.22)),1.35),s14=(mom(1.50,2.5,(1.46,1.56),y=-200),2.5),s19=(mom(12.85,2.9,(1.0,1.05)),2.9),s23=(mom(4.5,2.2,(1.22,1.28)),2.2),s29=(s29,2.1),s32=(mom(9.5,3.4,(1.10,1.20)),3.4),s35=(s35,5.45))
def pose(n,idx):   # body landmarks of a twin source, smoothed
    import mediapipe as mp; ps=mp.solutions.pose.Pose(model_complexity=1); o=[]; last=None
    for f in vid(f'{W0}/{n}.mp4'):
        r=ps.process(cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2RGB)); last=[(q.x*W,q.y*H) for q in r.pose_landmarks.landmark] if r.pose_landmarks else last; o.append(last)
    P=np.array(o); k=np.exp(-.5*(np.arange(-9,10)/3.)**2); k/=k.sum(); Q=np.pad(P,((9,9),(0,0),(0,0)),'edge'); P=np.stack([np.stack([np.convolve(Q[:,a,b],k,'valid') for b in(0,1)],-1) for a in range(33)],1); np.save(f'{W0}/{n}_p.npy',idx(P))
def run(n,ts):
    g,d=SH[n]; out=[]
    if ts:
        for i,f in enumerate(g()):
            if any(abs(i/FP-t)<.0084 for t in ts): out.append(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
        cv2.imwrite(f'{W0}/{n}.jpg',np.hstack(out)); return
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FP),'-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/v_{n}.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL); k=0
    for f in g(): q.stdin.write(f.tobytes()); k+=1
    q.stdin.close(); q.wait(); print(n,k,round(d*FP),flush=True)
if __name__=='__main__':
    if not os.path.exists(f'{W0}/m02_p.npy'):
        pose('m02',lambda P:(P[:,11]+P[:,12])/2*.72+(P[:,23]+P[:,24])/2*.28+np.array([26,0])); pose('m29',lambda P:np.concatenate([(P[:,2]+P[:,5])/2,(P[:,9]+P[:,10])/2],1)); pose('y35',lambda P:(P[:,11]+P[:,12])/2)
    ts=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
    for n in (SH if sys.argv[2]=='all' else sys.argv[2].split(',')): run(n,ts)

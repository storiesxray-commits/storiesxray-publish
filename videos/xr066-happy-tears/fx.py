"""Light inside the real takes of xr066: gold = joy, one blue thread = sadness, mint line = X-ray. /opt/fv/bin/python fx.py <work> <f05,..|all> [--stills t,..]"""
import sys,cv2,numpy as np,subprocess,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
W0=sys.argv[1]; sys.argv=[sys.argv[0],W0]+sys.argv[2:]
import takes as K
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../engine/flesh')); import smooth
FPS=60                                                             # the takes are 24: people get true in-between frames FIRST, then every light and line is drawn at 60 on top
W,H=1080,1920; YY,XX=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4
sm=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1))
GOLD=np.float32([70,168,255])/255; BLUE=np.float32([255,140,66])/255; MINT=np.float32([219,232,134])/255
def rd(p,n=None):
    c=cv2.VideoCapture(p); L=[]
    while True:
        ok,f=c.read()
        if not ok or (n and len(L)>=n): break
        L.append(f)
    return to60(L)
def to60(L):
    m=int(round(len(L)*2.5)); return list(smooth.resample(iter(L),24,60,m))
def up(m): return cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
def light(img,m,col,k):                                            # light that comes from inside the cloth: the texture stays on top of it
    if k<=0: return img
    f=img.astype(np.float32)/255; lum=cv2.GaussianBlur(f.mean(2),(0,0),1.2); tex=(.30+1.15*np.sqrt(lum))[...,None]; g=up(m)[...,None]*k*tex*col
    M=np.clip(up(m)*k,0,1)[...,None]; warm=1-M*np.clip((lum[...,None]-.42)/.4,0,1)*(1-np.clip(col*1.02+.10,0,1))*.72   # white cloth cannot get brighter: it gets warmer
    return np.uint8(np.clip((1-(1-f*warm*(1+.06*M))*(1-np.clip(g*(1-.45*np.clip((lum[...,None]-.55)/.35,0,1)),0,.93)))*255,0,255))
def blob(x,y,r,sq=1.,a=0.,t=0.):
    dx,dy=XX-x,YY-y; c,s=np.cos(a),np.sin(a); u,v=(dx*c+dy*s)/r,(-dx*s+dy*c)/(r*sq); n=.10*np.sin(XX*.013+t*1.7)*np.sin(YY*.011-t*1.3); return np.exp(-(u*u+v*v)*(1+n))
def spl(b,n):
    from scipy.interpolate import CubicSpline; b=np.array(b,float); return CubicSpline(np.linspace(0,1,len(b)),b)(np.linspace(0,max(n,.02),48))
def thread(P,w):                                                   # a hair of light along a curve
    m=np.zeros((H//2,W//2),np.uint8); Q=np.array(P,float); s=np.linspace(0,1,len(Q)); u=np.linspace(0,1,90); from_=np.stack([np.interp(u,s,Q[:,0]),np.interp(u,s,Q[:,1])],1); k=np.ones(9)/9; fx=np.stack([np.convolve(np.pad(from_[:,i],4,'edge'),k,'valid') for i in(0,1)],1)
    cv2.polylines(m,[np.int32(fx/2*16)],False,255,max(1,int(round(w))),cv2.LINE_AA,4); a=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)/255; b=cv2.GaussianBlur(m,(0,0),11).astype(np.float32)/255; return cv2.resize(np.clip(a*1.1+b*1.6,0,1.4),(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.resize(np.clip(a*1.1+b*1.6,0,1.4),(W,H))
def blue(img,P,w,k):
    if k<=0: return img
    _,m=thread(P,w); f=img.astype(np.float32)/255; lm=cv2.GaussianBlur(f.mean(2),(0,0),1.4); wd=cv2.GaussianBlur(lm,(0,0),9); m=m*np.clip(.72+2.6*(lm-wd),.30,1.05)*.80; return np.uint8(np.clip((1-(1-f*(1-.25*np.clip(m,0,1)[...,None]*k))*(1-np.clip(m[...,None]*k*BLUE*.86,0,.97)))*255,0,255))
def mline(img,y=None,x=None,k=1.):                                 # the mint line, never a flash
    d=(YY-y if y is not None else XX-x); m=np.exp(-(d/5.)**2)*1.0+np.exp(-(d/46.)**2)*.30; return light(img,m.astype(np.float32),MINT*1.0,k*1.25) if k>0 else img
def pose(L):
    import mediapipe as mp; p=mp.solutions.pose.Pose(model_complexity=1,min_detection_confidence=.4); o=[]; last=None
    for f in L:
        r=p.process(cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2RGB))
        if r.pose_landmarks: last=np.array([[q.x*W,q.y*H] for q in r.pose_landmarks.landmark])
        o.append(last)
    first=next(x for x in o if x is not None); o=np.array([first if x is None else x for x in o]); k=np.exp(-.5*(np.arange(-15,16)/6.)**2); k/=k.sum(); q=np.pad(o,((15,15),(0,0),(0,0)),'edge'); return np.stack([np.stack([np.convolve(q[:,j,c],k,'valid') for c in(0,1)],-1) for j in range(33)],1)
def track(L,box):                                                  # follow a patch of cloth: translation of many points, smoothed
    g0=cv2.cvtColor(L[0],cv2.COLOR_BGR2GRAY); m=np.zeros_like(g0); x,y,w,h=box; m[y:y+h,x:x+w]=255; p=cv2.goodFeaturesToTrack(g0,160,.01,9,mask=m); D=[np.zeros(2)]; prev=g0
    for f in L[1:]:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); q,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p,None,winSize=(35,35),maxLevel=4); ok=st[:,0]==1; d=np.median((q-p)[ok],0)[0] if ok.sum()>4 else np.zeros(2); D.append(D[-1]+d); p=q[ok] if ok.sum()>25 else cv2.goodFeaturesToTrack(g,160,.01,9,mask=np.roll(np.roll(m,int(D[-1][1]),0),int(D[-1][0]),1)); prev=g
        if p is None: p=q
    D=np.array(D); k=np.ones(13)/13; return np.stack([np.convolve(np.pad(D[:,i],6,'edge'),k,'valid') for i in(0,1)],1)
def writer(p): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',p],stdin=subprocess.PIPE)
def twin(a,b,mask): m=mask[...,None]; return np.uint8(a*(1-m)+b*m)
def f05():
    L=rd(f'{W0}/r05.mp4'); X=rd(f'{W0}/tw/r05_x.mp4'); P=pose(L)
    for i,f in enumerate(L):
        t=7.1+i/FPS; x=X[min(i,len(X)-1)]; q=P[i]; sh=(q[11]+q[12])/2; hp=(q[23]+q[24])/2; bottom=sh[1]+.86*(hp[1]-sh[1]); y=-60+(bottom+60)*sm(7.70,8.62,t); m=np.clip((y-np.arange(H))/26,0,1).astype(np.float32)[:,None]*np.ones((1,W),np.float32)
        c=sh+.36*(hp-sh); br=1+.06*np.sin((t-8.7)*4.2); g=blob(c[0],c[1],190,1.05,t=t); x=light(x,g,GOLD,1.05*sm(8.45,8.95,t)*br); o=twin(f,x,m); yield t,mline(o,y=y,k=sm(7.70,7.85,t)*(1-.75*sm(8.62,9.0,t)))
def f10():
    L=rd(f'{W0}/r10.mp4'); X=rd(f'{W0}/tw/r10_x.mp4'); P=pose(L); rng=np.random.default_rng(4); ph=rng.random(46); of=rng.normal(size=(46,2))
    for i,f in enumerate(L):
        t=20.05+i/FPS; x=X[min(i,len(X)-1)]; q=P[i]; sh=(q[11]+q[12])/2; hp=(q[23]+q[24])/2; low=sh[1]+.92*(hp[1]-sh[1]); y=low+(-80-low)*sm(20.30,21.10,t); m=(np.clip((np.arange(H)-y)/26,0,1)*np.clip((low+40-np.arange(H))/80,0,1)).astype(np.float32)[:,None]*np.ones((1,W),np.float32)*sm(20.28,20.36,t)
        c=sh+.36*(hp-sh); mo=(q[9]+q[10])/2; ey=(q[2]+q[5])/2; th=sh+np.array([0,-40.]); big=sm(20.95,21.75,t); g=blob(c[0],c[1]-60*big,170+90*big,1.1,t=t)*.95+blob(th[0],th[1],95,1.3)*.55*sm(21.6,22.2,t); g=g*(1-.35*sm(22.4,22.9,t))
        k=sm(22.46,22.95,t); g=np.maximum(g,(blob(mo[0],mo[1],78)*1.0+blob(ey[0],ey[1],78,.55)*1.0)*k*(1+.05*np.sin(t*7)))
        if t>21.6:                                                  # sparks of light climb the throat and split: mouth, eyes
            s=np.zeros((H//4,W//4),np.float32)
            for j in range(46):
                u=((t-21.6)*.95+ph[j])%1; goal=mo if j%2 else ey; a,b=(c,th) if u<.55 else (th,goal); v=u/.55 if u<.55 else (u-.55)/.45
                if u>=.55 and t<22.46: continue
                p=a+(b-a)*v+of[j]*(20 if u<.55 else 13)*np.sin(np.pi*min(v,.98)); cv2.line(s,tuple(np.int32(p/4)),tuple(np.int32((p+(a-b)/np.linalg.norm(a-b)*34)/4)),1.,1,cv2.LINE_AA)
            g=np.maximum(g,cv2.GaussianBlur(s,(0,0),1.1)*1.3)
        x=light(x,g.astype(np.float32),GOLD,1.05*sm(20.7,21.4,t)); yield t,mline(twin(f,x,m),y=y,k=sm(20.28,20.42,t)*(1-sm(21.05,21.15,t)))
def hug(r,t0,box,g,b,kg,kb,ref=None):                                       # g: gold anchors [(x,y,r,sq,angle)], b: points of the blue thread
    L=rd(f'{W0}/{r}.mp4'); D=track(L,box)
    if ref: D=D-D[int((ref-t0)*FPS)]
    for i,f in enumerate(L):
        t=t0+i/FPS; d=D[i]; m=np.zeros((H//4,W//4),np.float32)
        for x,y,rr,sq,a in g: m=np.maximum(m,blob(x+d[0],y+d[1],rr*(1+.03*np.sin(t*3)),sq,a,t))
        o=light(f,m,GOLD,kg(t)); 
        if b is not None and kb(t)[0]>0:
            k,w,n=kb(t); Q=spl(b,n)+d; Q[:,1]+=5*np.sin(np.linspace(0,7,48)+t*2.2); o=blue(o,Q,w,k)
        yield t,o
def f09():
    for t,o in hug('r09',16.8,(300,1150,600,500),[(560,1420,330,.72,-.35)],None,lambda t:.80*sm(18.65,19.5,t),None):
        y=520+640*sm(17.9,19.0,t); yield t,mline(o,y=y,k=.62*sm(17.85,18.1,t)*(1-sm(18.75,19.05,t)))
def f30():
    for t,o in hug('r30',77.65,(300,1200,600,480),[(800,1500,360,.72,.15),(330,1480,240,.8,0)],[(150,1420),(330,1375),(500,1450),(640,1405),(800,1440),(960,1390)],lambda t:.80*sm(78.8,79.4,t),lambda t:(.95*sm(79.10,79.45,t),3,sm(79.05,79.8,t)),79.45):
        x=-60+1220*sm(78.6,79.75,t); yield t,mline(o,x=x,k=.8*sm(78.6,78.75,t)*(1-sm(79.65,79.8,t)))
def f33():
    kb=lambda t:(.95*sm(89.55,90.2,t)*(1-.96*sm(91.25,91.95,t)),1+3*sm(89.6,90.9,t)-2*sm(91.2,91.9,t),sm(89.5,90.6,t))
    L=rd(f'{W0}/r33.mp4'); j=int((90.8-87.1)*FPS); D=track(L[100:],(520,1000,360,520)); D=D-D[j-100]
    for i,f in enumerate(L):
        t=87.1+i/FPS; d=D[max(0,i-100)]; m=np.maximum(blob(560+d[0],1130+d[1],330,.95,.2,t),blob(420+d[0],1010+d[1],220,1.,0,t)*.8); o=light(f,m,GOLD,.85*sm(88.9,89.6,t)); k,w,n=kb(t)
        if k>0: Q=spl([(330,1010),(450,1075),(520,1010),(610,1100),(720,1060),(800,1160),(770,1270)],n)+d; Q[:,0]+=5*np.sin(np.linspace(0,7,48)+t*2.2); o=blue(o,Q,w,k)
        yield t,o
def f35(): yield from hug('r35',95.2,(200,1000,500,500),[(400,1290,330,.9,.3)],None,lambda t:.95*sm(96.7,97.35,t),None,97.0)
def f26():
    L=rd(f'{W0}/r26.mp4'); P=pose(L); rng=np.random.default_rng(9); ph=rng.random(40); of=rng.normal(size=40)
    for i,f in enumerate(L):
        t=67.1+i/FPS; q=P[i]; c=(q[11]+q[12])/2*.62+(q[23]+q[24])/2*.38; right=q[16] if q[16][0]<q[15][0] else q[15]; el=q[14] if q[16][0]<q[15][0] else q[13]; s0=q[12] if q[16][0]<q[15][0] else q[11]; m=blob(c[0],c[1],210,1.,0,t); s=np.zeros((H//4,W//4),np.float32); pts=np.array([c,s0,el,right,right+(right-el)/np.linalg.norm(right-el)*420]); l=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pts,axis=0).T))])
        if t>68.7:
            for j in range(40):
                u=((t-68.7)*1.15+ph[j])
                if u<ph[j]*.0 or u>1.6: continue
                u=u%1.0; a=u*l[-1]; p=np.array([np.interp(a,l,pts[:,k]) for k in(0,1)]); p2=np.array([np.interp(max(0,a-46),l,pts[:,k]) for k in(0,1)]); p=p+of[j]*11; p2=p2+of[j]*11; cv2.line(s,tuple(np.int32(p/4)),tuple(np.int32(p2/4)),1.,1,cv2.LINE_AA)
            s=cv2.GaussianBlur(s,(0,0),2.6)*1.9*sm(68.7,68.95,t)
        yield t,light(f,np.maximum(m*.8,s),GOLD,.95*sm(68.2,68.8,t))
def crop(cl,src,n,x,y,w,h,ex):
    c=cv2.VideoCapture(f'{W0}/{cl}.mp4'); c.set(1,int(round(src*24))); L=[]; lt=K.lut(ex,.05)
    R=[]
    for i in range(int(np.ceil(n/2.5))+1):
        ok,f=c.read()
        if not ok: break
        R.append(f[max(0,y-8):y+h+8,max(0,x-8):x+w+8])
    y0,x0=min(8,y),min(8,x); R=[f[y0:y0+h,x0:x0+w] for f in to60(R)]; R=(R+[R[-1]]*n)[:n]
    for f in R:
        g=cv2.resize(f,(1080,957),interpolation=cv2.INTER_LANCZOS4); q=cv2.GaussianBlur(g,(0,0),2.2); L.append(cv2.LUT(cv2.addWeighted(g,1.45,q,-.45,0),lt))
    return L
def f13():                                                         # two halves, one light; then it behaves differently: out, and in
    n=int(np.ceil(5.3*FPS))+2; A=crop(K.GM,12.72,n,430,0,1219,1080,1.12); B=crop('daughter-surprising-mom-on-mothers-day-mwvuvsfvy5',13.0,n,760,288,894,792,1.18); full=rd(f'{W0}/r12.mp4')[-1]; rng=np.random.default_rng(12); th=rng.uniform(0,6.283,44); ph=rng.random(44); DA=track(A,(620,420,300,420)); DB=track(B,(350,300,420,420))
    for i in range(n):
        t=26.05+i/FPS; z=1+.06*sm(29.9,31.3,t); a=cv2.warpAffine(A[i],np.float32([[z,0,540*(1-z)],[0,z,480*(1-z)]]),(1080,957)); o=np.zeros((H,W,3),np.uint8); o[:957]=a; o[963:]=B[i]; o[957:963]=(150,165,96)
        s=int(round(963*(1-sm(26.05,26.40,t))))
        if s>0: o=np.vstack([o[s:s+H] if s==0 else np.vstack([full[:s],o[:H-s]])]) if False else np.vstack([o[:957],o[957:]])
        k=sm(26.7,27.25,t); br=1+.05*np.sin((t-27)*4.0)+.28*np.exp(-((t-28.95)/.42)**2); pa=np.array([770,650.])+DA[i]; pb=np.array([560,1430.])+DB[i]; dif=sm(30.05,30.7,t)
        m=np.maximum(blob(*pa,175,1.,0,t)*(YY<955)*(1-.25*dif),blob(*pb,175*(1-.12*dif),1.,0,t)*(YY>965)*(1+.25*dif)); st=np.zeros((H//4,W//4),np.float32)
        if dif>0:
            for j in range(44):
                u=((t-30.05)*.85+ph[j])%1; d=np.array([np.cos(th[j]),np.sin(th[j])]); r=60+u*u*620; p=pa+d*r; q=pa+d*(r+24+u*90)
                if p[1]<940 and q[1]<940: cv2.line(st,tuple(np.int32(p/4)),tuple(np.int32(q/4)),float(np.sin(np.pi*u)),1+int(u*2),cv2.LINE_AA)
                v=1-((t-30.05)*.45+ph[j])%1; e=np.array([np.cos(th[j]+v*2.6),np.sin(th[j]+v*2.6)]); e2=np.array([np.cos(th[j]+v*2.6+.10),np.sin(th[j]+v*2.6+.10)]); r=70+v*210; p=pb+e*r; q=pb+e2*(r+6)
                if min(p[1],q[1])>985: cv2.line(st,tuple(np.int32(p/4)),tuple(np.int32(q/4)),float(np.sin(np.pi*v))*.8,1,cv2.LINE_AA)
            st=(cv2.GaussianBlur(st,(0,0),1.0)*.55+cv2.GaussianBlur(st,(0,0),3.2)*1.5)*dif
        o=light(o,np.maximum(m*.95,st).astype(np.float32),GOLD,.95*k*br); fd=1-sm(31.05,31.33,t)
        if fd<1: o=np.uint8(o*fd)
        yield t,o
def f31():                                                         # one place, two times, joined by the mint line
    src='friends-hugging-each-other-vuerle0kes'; n=int(np.ceil(5.05*24))+3; c=cv2.VideoCapture(f'{W0}/{src}.mp4'); c.set(1,int(4.9*24)); T=[]
    while len(T)<n:
        ok,f=c.read()
        if not ok: T.append(T[-1]); continue
        T.append(f)
    T=to60(T); n=int(np.ceil(5.05*FPS))+2; c2=cv2.VideoCapture(f'{W0}/man-in-front-of-the-clouds-suu4v0qiue.mp4'); c2.set(1,int(2.95*24)); S=to60([c2.read()[1] for _ in range(72)]); fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
    def head(L):                                                    # the dark curls against the sky: centre of the top of the hair
        o=[]
        for f in L:
            g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[:, 900:1750]; d=(g<85).astype(np.uint8); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); ys=np.where(d[:560].sum(1)>60)[0]; y=ys[0] if len(ys) else 120; row=np.where(d[y:y+130].sum(0)>40)[0]; o.append((900+row.mean() if len(row) else 1250,y))
        o=np.array(o,float); k=np.ones(23)/23; return np.stack([np.convolve(np.pad(o[:,i],11,'edge'),k,'valid') for i in(0,1)],1)
    hT=head(T); lt=K.lut(1.03,.1); lc=K.lut(2.05,0)
    def alone(f,u):                                                 # the window follows him while he bows
        hx=float(np.interp(u,[0,.35,.75,1],[1330,1130,960,880]))+45; hh=1012/(1.02+.05*u); w=hh*9/16; x=min(max(hx-w/2,0),1920-w); y=(1012-hh)*.8; g=cv2.warpAffine(f,np.float32([[1080/w,0,-x*1080/w],[0,1920/hh,-y*1920/hh]]),(1080,1920),flags=cv2.INTER_CUBIC); return cv2.LUT(g,lc)
    def win(f,h,z,l):
        w,hh=607.5/z,1080/z; x=min(max(h[0]-40-w/2,0),1920-w); y=min(max(h[1]-hh*.20,0),1080-hh); g=cv2.warpAffine(f,np.float32([[1080/w,0,-x*1080/w],[0,1920/hh,-y*1920/hh]]),(1080,1920),flags=cv2.INTER_LANCZOS4); q=cv2.GaussianBlur(g,(0,0),2.4); return cv2.LUT(cv2.addWeighted(g,1.5,q,-.5,0),l)
    for i in range(n):
        t=79.9+i/FPS; a=win(T[i],hT[i],1.06,lt); a=light(a,blob(500,1120,300,1.,0,t),GOLD,.62*sm(80.4,81.2,t)); j=min(max(0,int((t-82.2)*FPS)),len(S)-1); xl=1140-1280*sm(82.23,82.95,t)+1280*sm(84.30,84.90,t)
        if 82.2<t<84.95:
            b=alone(S[j],j/(2.75*FPS)); gr=cv2.cvtColor(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); b=cv2.addWeighted(b,.62,gr,.38,0).astype(np.float32); b=np.uint8(np.clip(b*np.float32([1.16,1.0,.88]),0,255)); m=np.clip((np.arange(W)-xl)/22,0,1).astype(np.float32)[None,:]*np.ones((H,1),np.float32); a=twin(a,b,m); a=mline(a,x=xl,k=.95*min(1,sm(82.2,82.3,t))*(1 if -60<xl<1140 else 0))
        yield t,a
def f34(): yield from hug('r34',92.7,(300,900,420,500),[(430,1330,290,.9,.2)],None,lambda t:.85*sm(93.3,94.0,t),None,93.6)
ALL=dict(f05=f05,f09=f09,f10=f10,f13=f13,f26=f26,f30=f30,f31=f31,f33=f33,f34=f34,f35=f35)
if __name__=='__main__':
    st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
    for k in (ALL if sys.argv[2]=='all' else sys.argv[2].split(',')):
        w=None if st else writer(f'{W0}/fx60/{k}.mp4'); got=0
        for t,o in ALL[k]():
            if st:
                if got<len(st) and t>=st[got]-.001: cv2.imwrite(f'{W0}/fx_{k}_{got}.jpg',o); got+=1
                if got==len(st): break
            else: w.stdin.write(o.tobytes())
        if w: w.stdin.close(); w.wait()
        print(k,flush=True)

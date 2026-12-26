"""xr076: every picture of the film, shot by shot. python film.py s01 [s02 ..] | still <t> [<t> ..]     (needs the owner's Pexels take and track.npz / pose.npy)"""
import sys,os,subprocess,json,numpy as np,cv2,time
R0=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,R0+'/engine/ring')
from ring import *
W4=os.environ.get('XR076','/home/claude/w'); CLIP='/mnt/user-data/uploads/13650085_3840_2160_30fps.mp4'; FPS=30; W,H=1080,1920; RW,RH=720,1280
pose=np.load(W4+'/pose.npy'); FOC=pose[0]; RM=cv2.Rodrigues(pose[1:4])[0]; TV=pose[4:7]; TR=np.load(W4+'/track.npz'); AF=TR['AF']; ANG=np.radians(TR['a'])
CF=29.97
S=[('s01',0),('s02',4.62),('s03',8.85),('s04',14.15),('s05',18.2),('s06',27.55),('s07',34.85),('s08',38.15),('s09',42.35),('s10',48.45),('s11',54.6),('s12',59.75),('s13',71.95),('s14',76.55),('s15',92.3),('s16',97.5),('s17',104.25),('s18',111.1),('end',115.71)]
def sm(a,b,t): x=np.clip((t-a)/(b-a),0,1); return float(x*x*(3-2*x))
def sm5(a,b,t): x=np.clip((t-a)/(b-a),0,1); return float(x*x*x*(x*(x*6-15)+10))
def lerp(a,b,k): return np.array(a,float)*(1-k)+np.array(b,float)*k
# liquid that follows its ring late: first order drag, integrated once per ring motion
def lag(f,t0,t1,tau=1.15,dt=1/240):
    n=int((t1-t0)/dt)+2; x=np.array([f(t0+i*dt) for i in range(n)]); u=np.zeros(n); u[0]=x[0]; w=0
    for i in range(1,n): wr=(x[i]-x[i-1])/dt; w+=(wr-w)*dt/tau; u[i]=u[i-1]+w*dt
    return lambda t: float(np.interp(t,t0+np.arange(n)*dt,u))
wheel=lambda c: float(np.interp(c*CF,np.arange(len(ANG)),ANG)); wliq=lag(wheel,0,40.3,tau=1.4)
_c=[None,-1]
def take(c):
    i=int(round(c*CF)); i=min(max(i,0),1210)
    if _c[0] is None or i<_c[1] or i>_c[1]+40: _c[0]=cv2.VideoCapture(CLIP); _c[0].set(cv2.CAP_PROP_POS_FRAMES,i); _c[1]=i-1
    if i==_c[1]: return _c[2]
    while _c[1]<i: ok,f=_c[0].read(); _c[1]+=1
    if len(_c)<3: _c.append(f)
    _c[2]=f; return f
def view(f,cx,cy,sc,w=W,h=H): M=np.array([[sc,0,cx-w/2*sc],[0,sc,cy-h/2*sc]],np.float32); return cv2.warpAffine(f if sc<1.3 else cv2.blur(f,(2,2)),M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
CURVE=np.clip(((np.arange(256)/255.)**1.10*1.03+.0)*255,0,255); CURVE=(255*(lambda x:x+.10*np.sin((x-.5)*np.pi*2)*-.55)(CURVE/255)).clip(0,255).astype(np.uint8)
def grade(im): im=cv2.LUT(im,CURVE); return cv2.addWeighted(im,1,np.full_like(im,(6,4,0)),.6,-1)
def drift(c): i=min(int(round(c*CF)),len(AF)-1); A=AF[i]; p=np.array([383.,385.]); return (A[:,:2]@p+A[:,2]-p)*4
def over(bg,o,k=1.,bl=.22,dark=0):   # linear RGBA over an 8 bit BGR picture
    a=np.clip(o[...,3:]*k,0,1); 
    if a.max()<=0: return bg
    b=cv2.LUT(bg,GAM).astype(np.float32)/255. if False else (bg[...,::-1].astype(np.float32)/255)**2.2
    if dark: b=b*(1-dark*cv2.resize(cv2.GaussianBlur(cv2.resize(a,(270,480)),(0,0),9),(bg.shape[1],bg.shape[0]))[...,None])
    rgb=bloom(o[...,:3]*a,bl,.7); return ((np.clip(b*(1-a)+tone(rgb*1.1)**2.2,0,1)**(1/2.2))*255+.5).astype(np.uint8)[...,::-1]
def glass(im,c,cx,cy,sc,fillk=1.,k=1.,cut=None,gain=1.):
    dx,dy=drift(c); cam=[1,*RM.ravel(),*TV,FOC,cx-W/2*sc-1920-dx,cy-H/2*sc-1080-dy,sc]; a=wheel(c); o=scene(W,H,0,cam,[a+1.0,wliq(c)+2.5,.118,gain,fillk],2)
    if cut is not None: y=np.arange(H,dtype=np.float32)[:,None,None]; o*=np.clip((cut-y)/6,0,1)
    return over(im,o,k,.20,.35)
def line(im,y,k=1.):
    if k<=0 or y<-60 or y>H+60: return im
    yy=np.arange(H,dtype=np.float32)-y; g=(np.exp(-(yy/3.2)**2)*1.0+np.exp(-(yy/26)**2)*.34)*k; x=np.linspace(-1,1,W); e=np.clip(1.25-np.abs(x)**6,0,1); add=(g[:,None]*e)[...,None]*np.array([190,255,120],np.float32); return np.clip(im+add,0,255).astype(np.uint8)
def up(o): return cv2.resize(film(o),(W,H),interpolation=cv2.INTER_CUBIC)
def ringat(im,cx,cy,rad,ga,fa,white=0.,tilt=.35,k=1.,gain=1.,ry_=0,dark=0):   # one ring of the ear (or the white ring of the eyes) as a symbol, drawn in place
    if k<=.01 or rad<4: return im
    n=int(rad*2.7)//2*2; x0,y0=int(cx-n/2),int(cy-n/2); X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+n,W),min(y0+n,H)
    if X1<=X0 or Y1<=Y0: return im
    d=6.; o=scene(n,n,1,look((np.sin(ry_)*d,tilt*d*.5,np.cos(ry_)*d),(0,0,0),2*np.arctan(1.35/d)),[ga,0,0,fa,0,0,0,0,gain],2)
    if white>0: g=o[...,:3].mean(2,keepdims=True); o[...,:3]=o[...,:3]*(1-white)+white*(g*.35+o[...,3:]*.95)*np.float32([1.0,1.0,1.02])
    im=im.copy(); s=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0)); im[Y0:Y1,X0:X1]=over(im[Y0:Y1,X0:X1],o[s],k,.25,dark); return im
def eyes(w,h,cam): return scene(w,h,3,cam,[.55,0,0,0,0,0],2)
turn=lambda t:-.95*(t-30); tl=lambda t:.10+.012*np.sin(t*5.1)
def ears(w,h,cam,t,beam=0,ang=None,lean=None): return scene(w,h,3,cam,[turn(t) if ang is None else ang,tl(t) if lean is None else lean,beam,1,.004*np.sin(t*17)+.004,t],2)
# ear rings: the whole head turns at 24.9 (left), 26.1 (back)
hd=lambda t: 1.15*sm5(24.75,25.9,t)-1.15*sm5(26.2,27.4,t)+.10*np.sin(t*.9); hliq=lag(hd,18,28.5,tau=1.5)
_h={}
def headpic(ts):
    fr=[]; 
    for t in ts: k=sm5(18.1,21.3,t); cam=lerp([3.9,.25,1.5],[1.55,-.02,-.05],k); aim=lerp([0,-.12,-.05],[.45,-.09,-.24],k); f=np.zeros(32,np.float32); f[1:4]=cam; f[4:7]=aim; f[7:10]=[0,1,0]; f[10]=.95; f[11]=.85; f[12]=.9; f[13]=.7; f[0]=t; fr.append(f)
    r=subprocess.run(['/tmp/head','540','960'],input=b''.join(x.tobytes() for x in fr),capture_output=True,env={**os.environ,'HEADCACHE':'/tmp/head.cache'}).stdout; a=np.frombuffer(r,np.float32).reshape(len(fr),960,540,4)
    out=[]
    for f,x in zip(fr,a):
        cam,aim=f[1:4],f[4:7]; fw=(aim-cam)/np.linalg.norm(aim-cam); ri=np.cross(fw,[0,1,0]); ri/=np.linalg.norm(ri); u=np.cross(ri,fw); d=np.array([.56,-.09,-.26])-cam; z=d@fw; fv=np.tan(.475)
        px=W/2+d@ri/z/fv*H/2; py=H/2-d@u/z/fv*H/2; out.append(((np.clip(x[...,:3],0,1.4)**.62*np.float32([236,250,190])*.80).clip(0,255).astype(np.uint8),px,py,H/2/fv/z*.105))
    return out
STEP=[(63.55,.5),(64.35,0),(65.35,.5),(66.15,0),(66.95,.5),(67.85,0),(68.2,-.5),(69.15,0),(69.45,.5),(70.15,0),(70.95,-.5),(71.3,0)]
def cab(t):
    x=-4.2*(1-sm(59.6,61.0,t)); p=0
    for a,b in STEP: x+=(b-p)*sm(a,a+.42,t); p=b
    return x
def clean(t):
    if t<65: return 1.*(t>63) 
    return 1.
def pic(t):
    i=[k for k,(n,a) in enumerate(S[:-1]) if t>=a-1e-6][-1]; n,a=S[i]; b=S[i+1][1]; u=(t-a)/(b-a)
    if n=='s01':
        c=13.35+t; cx,cy,sc=1530-30*u,1120+60*sm(0,4.6,t),1.125-.10*sm5(0,4.6,t); cy=min(cy,2160-960*sc); return glass(grade(view(take(c),cx,cy,sc)),c,cx,cy,sc)
    if n=='s02': c=19.6+t-a; sc=1.125-.05*u; return grade(view(take(c),1010+260*sm(0,1,u),2160-960*sc,sc))
    if n=='s03':
        c=19.6+(t-S[1][1]); sc=1.075-.14*sm(0,.9,u); cx,cy=1270+270*sm(0,.35,u),2160-960*sc; im=grade(view(take(c),cx,cy,sc)); y=640+1330*sm(10.7,11.95,t)
        if t>10.7: im=glass(im,c,cx,cy,sc,fillk=sm(12.45,13.75,t),cut=y if t<12 else None)
        return line(im,y,sm(10.62,10.8,t)*(1-sm(11.85,12.0,t)))
    if n=='s04': c=13.2+t-a; sc=.935-.17*sm5(0,.75,u); cx,cy=1540-10*u,2160-960*.935-20*u; cy=min(cy,2160-960*sc); return glass(grade(view(take(c),cx,cy,sc)),c,cx,cy,sc,gain=1.1)
    if n=='s05':
        T=min(t,21.35); K=round(T*30)
        if K not in _h: _h.update({K+j:v for j,v in enumerate(headpic([(K+j)/30 for j in range(6) if (K+j)/30<=21.4] or [T]))})
        bg,px,py,rr=_h[K]; k=sm(20.9,22.0,t); im=cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC)
        if k>0: im=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA),(0,0),.4+9*k),(W,H),interpolation=cv2.INTER_CUBIC); im=cv2.convertScaleAbs(im,alpha=1-.62*k)
        im=np.maximum(im,(np.array([30,26,8])*np.ones((1,1,3))).astype(np.uint8))
        z=sm5(20.6,22.6,t); fly=sm5(18.15,19.5,t); q=sm(18.2,19.6,t)
        if z<=0: rad=600*(1-fly)+rr*1.0*fly; cx=520*(1-fly)+px*fly; cy=1330*(1-fly)+py*fly; return ringat(im,cx,cy,rad,1+3*fly,2.5+.6*fly,tilt=.35,ry_=.9*(1-fly))
        # three rings: one camera, scale jumps up from the ear
        sp=sm(21.3,22.5,t); zm=np.exp(np.log(rr/470.)*(1-z)); px=px*(1-z)+540*z; py=py*(1-z)+900*z; h=hd(t); an=.55+.18*np.sin((t-21)*.35)+h*.55; d=8.6-1.1*sm(22.5,27.4,t); yy=.30
        f=hliq(t); dim=1-.0*sm(26,26.5,t); o=scene(W,H,1,look((np.sin(an)*d,yy*d*.8,np.cos(an)*d),(.08*sp,-.28*sp,-.10*sp),.62),[1+h*1.3+.0,1+h*1.0,2+h*1.5,2.5+f*1.3-.0+4*(1-0)*0,1.4+f*1.0,.4+f*1.5,sp,0,1.05],2)
        if zm<.999: M=np.array([[zm,0,px-540*zm],[0,zm,py-900*zm]],np.float32); o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_AREA)
        return over(im,o,1,.28)
    if n=='s06':
        c=16.2+t-a; k=sm5(31.75,33.25,t); cam=look((-1.0,3.1,6.3),(.1,.05,.55),.62)
        if 'e' not in _h: _h['e']=up(eyes(RW,RH,cam))
        z=1+.05*sm(33,34.85,t); scr=cv2.warpAffine(_h['e'],np.array([[z,0,540-540*z],[0,z,1100-1100*z]],np.float32),(W,H)) if z>1 else _h['e']
        scr=ringat(scr,540,440,150,.4,0,white=1,tilt=.35)
        if k>=1: return scr
        bg=view(take(c),1500+420*np.sin((t-a)*.55),900,.95); bg=cv2.resize(cv2.GaussianBlur(cv2.resize(grade(bg),(270,480),interpolation=cv2.INTER_AREA),(0,0),4.5),(W,H),interpolation=cv2.INTER_CUBIC); bg=cv2.convertScaleAbs(bg,alpha=.72)
        e=sm(27.55,28.35,t); w=600+(1130-600)*k; h=w*16/9; cx=540; cy=1010-50*k+900*(1-e)**2; rot=np.radians((-5+5*k)*(1)); s=w/W; bz=26*(1-k)+0; 
        M=np.array([[s*np.cos(rot),-s*np.sin(rot),0],[s*np.sin(rot),s*np.cos(rot),0]]); M[:,2]=np.array([cx,cy])-M[:,:2]@[540,960]
        def rr_(pad,rad):
            m=np.zeros((H,W),np.uint8); p=pad/s; r=int(rad/s); big=np.zeros((H+int(4*p)+8,W+int(4*p)+8),np.uint8); o=int(2*p)+4; x0,y0,x1,y1=int(o-p),int(o-p),int(o+W+p),int(o+H+p); cv2.rectangle(big,(x0+r,y0),(x1-r,y1),255,-1); cv2.rectangle(big,(x0,y0+r),(x1,y1-r),255,-1)
            for X in (x0+r,x1-r):
                for Y in (y0+r,y1-r): cv2.circle(big,(X,Y),r,255,-1,cv2.LINE_AA)
            N=M.copy(); N[:,2]-=N[:,:2]@[o,o]; return cv2.warpAffine(big,N,(W,H),flags=cv2.INTER_AREA).astype(np.float32)[...,None]/255
        sh=cv2.GaussianBlur(rr_(bz+4,80),(0,0),40)[...,None]; im=bg*(1-.55*sh*(1-k)); mo=rr_(bz+5,74*(1-k)+2); im=im*(1-mo)+mo*np.float32([96,92,86]); mb=rr_(bz,70*(1-k)+2); im=im*(1-mb)+mb*np.float32([16,14,12]); ms=rr_(0,50*(1-k)+1); im=im*(1-ms)+ms*cv2.warpAffine(scr,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        g=np.clip(1-np.abs((np.arange(W)[None]-np.arange(H)[:,None]*.45+120-60*(t-a)))/160,0,1)[...,None]*ms*26*(1-k); return np.clip(im+g,0,255).astype(np.uint8)
    if n=='s07':
        an=-.35+.55*u; d=6.4-1.0*sm5(0,1,u); im=up(ears(RW,RH,look((np.sin(an)*d*.8,2.2,.6+np.cos(an)*d*.82),(.05,.10,.75),.60),t)); return ringat(im,540,440,165+10*np.sin(t*3),-turn(t)*1.6,-.2-turn(t)*.55,tilt=.35)
    if n=='s08':
        z=sm(0,.12,u); ca=look((-1.0,2.5,6.0),(.1,.10,.75),.42); A=film(eyes(720,640,ca)).copy() if 'e2' not in _h else _h['e2']; _h['e2']=A; B=film(ears(720,640,look((-.6+.5*u,2.5,6.0),(.1,.10,.75),.42),t)); A=cv2.resize(A,(W,960),interpolation=cv2.INTER_CUBIC); B=cv2.resize(B,(W,960),interpolation=cv2.INTER_CUBIC)
        o=sm5(40.05,40.6,t); s=np.sin((t-40.1)*7)*np.exp(-(t-40.1)*1.1)*(t>40.1)
        im=np.vstack([A,B]); im=ringat(im,850,250,120,.4,0,white=1); im=ringat(im,230,1210,120,-turn(t)*1.6,-turn(t)*.55)
        sx=int(round(46*s)); im[:960]=np.roll(im[:960],0,1); T=cv2.warpAffine(im[:960],np.float32([[1.09,0,-48-sx],[0,1.09,-40-14*o]]),(W,960),borderMode=cv2.BORDER_REPLICATE); Bt=cv2.warpAffine(im[960:],np.float32([[1.09,0,-48+sx],[0,1.09,-40+14*o]]),(W,960),borderMode=cv2.BORDER_REPLICATE); im=np.vstack([T,Bt])
        g=int(3+13*o+8*abs(s)); im[960-g:960+g]=(10,12,8); return im
    if n=='s09': c=16.75+t-a; sc=.98-.08*u; return grade(view(take(c),1460-560*sm(.12,.85,u),2160-960*sc,sc))
    if n=='s10': c=30.2+t-a; sc=1.05+.075*u; return grade(view(take(c),1560+60*u,2160-960*sc,sc))
    if n=='s11':
        go=sm(57.3,58.6,t); D=-(.25*(t-a)+.9*max(0,t-57.9)**1.6*.55); bm=sm5(55.15,56.3,t); an=-1.0+.55*sm5(0,1,u); im=up(ears(RW,RH,look((np.sin(an)*5.0,2.5-.3*u,1.0+np.cos(an)*4.4),(.45,.05,.85),.62),t,beam=bm,ang=D+.9,lean=-.05*sm(56.9,57.8,t)+.02)); return im
    if n=='s12':
        x=cab(t); h=.05; acc=(cab(t+h)-2*x+cab(t-h))/h/h; ln=-acc*.018+.05*np.sin(t*9)*sm(70.2,71.2,t); nx=[q for q,_ in STEP if q>t-.10]; lamp=0.
        if t<67.4 and nx: lamp=sm(nx[0]-.42,nx[0]-.30,t)*(1-sm(nx[0]+.0,nx[0]+.10,t))
        ppl=np.interp(t,[61.15,62.1],[0,17.99]); an=.42-.30*u; d=6.9-.7*sm(61,64,t)-.5*sm(69.5,71.5,t); im=up(scene(RW,RH,4,look((np.sin(an)*d+x*.25,1.75,np.cos(an)*d),(x*.72,.92,0),.64),[x,np.clip(ln,-.42,.42),sm(70.5,71.5,t),lamp,int(ppl)],2)); return im
    if n=='s13':
        bm=.9*(1-sm(74.3,74.95,t)); fl=.75+.25*np.sin(t*9)*(t>73.8); an=-.45+.5*u; w=sm(74.8,75.6,t); return up(ears(RW,RH,look((np.sin(an)*5.2,2.4-.5*u,.9+np.cos(an)*4.5),(.35,.08,.80),.62),t,beam=bm*fl,ang=-.75*(t-a)-.25*w*np.sin((t-74.8)*2.4),lean=.03+w*.13*np.sin((t-74.8)*2.4)))
    if n=='s14':
        L=-.22; dr=np.clip((t-83.05)/1.05,0,1); y=2.55-2.8*dr**1.7; sl=.35+1.6*np.exp(-max(0,t-84.05)*1.1)*(t>84.0); al=sm(84.25,85.1,t)*(1-sm(88.1,88.7,t))*(.82+.18*np.sin(t*7)); y+=.05*np.sin(t*3)*(t>84.1)
        sq=.05*np.sin((t-85.4)*8)*sm(85.4,86.4,t)*(t<87.6)+.13*sm(87.55,87.8,t)*(1-sm(87.95,88.4,t)); sl+=1.2*sm(85.5,87.5,t)*(1-sm(88.4,90,t))
        if t>87.85: e=t-87.85; y=-.25+2.25*sm5(0,.62,e)+.10*np.sin((t-88.4)*1.6)*sm(88.4,89,t)
        x=-.02-.10*np.clip((y-.25)/1.05,0,1.0)+(.13*sm(88.2,89.4,t) if t>88 else 0)+(.10*sm(83.9,84.4,t) if t<87.85 else 0); show=t>82.9
        r6=sm5(80.75,81.4,t)*(1-sm(83.0,83.35,t)); mg=(t-80)*2.2+3*sm(82,83,t); upk=sm5(88.0,89.6,t); an=-.35+.045*(t-a); d=7.4-1.0*sm(77,79.5,t)+.5*sm(80.5,81.5,t)-1.1*sm(83.2,85.6,t)+.9*upk
        im=up(scene(RW,RH,5,look((np.sin(an)*d,.75+.5*upk,np.cos(an)*d),(-.05,.55-.25*sm(83.4,85,t)+.62*upk+.18*sm(80.5,81.5,t)*(1-sm(83.2,85,t)),0),.62),[y,1. if show else 0,L,sq,al,t*1.3 if t>88 else .6*np.sin(t*2),r6,mg,sl,(t-80)*.8,t,x],2)); return im
    if n=='s15': c=26.6+t-a; k=sm5(95.2,96.7,t); sc=1.0-.36*k; return grade(view(take(c),1560+840*k,(2160-960)*(1-k)+615*k,sc))
    if n=='s16':
        c=26.6+t-S[14][1]; sc=.64-.03*u; im=grade(view(take(c),2400+30*u,615,sc)); a1=lambda t:1.5*np.sin((t-97.5)*1.15); k=sm(98.3,99.3,t); m=sm5(102.1,103.0,t); g=a1(t); f=RL(t)
        en=sm(97.6,98.2,t); e2=sm(100.0,100.6,t); dx=215*(1-m); im=ringat(im,540-dx,640,195+150*m,g*k,f*k,white=1,k=en*(1-sm(.55,.95,m)),tilt=.3,dark=.8); return ringat(im,540+dx,640,195+150*m,g,f,k=e2,tilt=.3,dark=.6)
    if n=='s17': c=28.3+t-a; k=sm5(107.6,109.7,t); sc=.60+.02*np.sin(u*3); return grade(view(take(c),2940-560*k,2160-960*sc-(2160-960*sc-600)*k,sc))
    if n=='s18': c=13.35-(b-t); cx,sc=1530,1.125-.0*u; cy=2160-960*sc; cy0=1120; cy=min(1120,cy); return glass(grade(view(take(c),cx,cy,sc)),c,cx,cy,sc)
RL=lag(lambda t:1.5*np.sin((t-97.5)*1.15),97.0,105,tau=.5)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for z in sys.argv[2:]: q=time.time(); cv2.imwrite(f"{W4}/s/st_{float(z):06.2f}.jpg",pic(float(z)),[1,92]); print(z,round(time.time()-q,1),flush=True)
    else:
        for n in sys.argv[1:]:
            i=[k for k,(m,_) in enumerate(S) if m==n][0]; f0,f1=round(S[i][1]*FPS),round(S[i+1][1]*FPS)+1; f0-=1 if i else 0; q=time.time(); f0=round(S[i][1]*FPS)
            p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'{W4}/s/{n}.mp4'],stdin=subprocess.PIPE)
            for f in range(f0,f1): p.stdin.write(np.ascontiguousarray(pic(min(max(f/FPS,S[i][1]),S[i+1][1]-1e-3))).tobytes())
            p.stdin.close(); p.wait(); print(n,f1-f0,'frames',round(time.time()-q),'s',flush=True)

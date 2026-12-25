"""the couple's photo, alive, close: v (she goes away / comes back), bx (the X-ray inside HER head), op (opening: her voice goes into the hole and he is there). living.py still <k> <t,..> | run <k..>"""
import sys,os,glob,math,subprocess;ARG=sys.argv[1:];sys.argv=['x','base0']
src=open('/tmp/w69/open2.py').read();src=src[:src.index("if MODE=='base':")].replace("MODE=sys.argv[1]","MODE='x'");exec(src)
import smooth,takes69 as K
W,H_=1080,1920;P2=np.load('pose2.npy')
def sm(a,s=2.5):
    a=a.copy();g=np.isfinite(a);i=np.arange(len(a));a=np.interp(i,i[g],a[g]);k=np.exp(-.5*(np.arange(-9,10)/s)**2);k/=k.sum();return np.convolve(np.pad(a,9,'edge'),k,'valid')
HE=np.stack([sm(P2[0][:,8,q],4.) for q in(0,1)],1);SE=np.stack([sm(P2[1][:,8,q],3.) for q in(0,1)],1);SN=np.stack([sm(P2[1][:,0,q],3.) for q in(0,1)],1)
r=np.random.default_rng(3);N=np.zeros((1080,1920),'f4')
for q,a in((70,.5),(26,.3),(10,.2)):N+=a*cv2.resize(r.uniform(-1,1,(1080//q+2,1920//q+2)).astype('f4'),(1920,1080),interpolation=cv2.INTER_CUBIC)
NF=np.zeros((1080,1920),'f4')
for q,a in((14,.45),(6,.35),(3,.3)):NF+=a*cv2.resize(r.uniform(-1,1,(1080//q+2,1920//q+2)).astype('f4'),(1920,1080),interpolation=cv2.INTER_CUBIC)
G=cv2.resize(r.uniform(0,1,(540,960)).astype('f4'),(1920,1080));yy,xx=np.mgrid[0:1080,0:1920].astype('f4');X0,X1=350,1570
E0=np.array(np.load('pose.npy')[0,8]);_pc={}
def pic(i):
    """(torn print, whole print, her mask, hole mask) for source frame i"""
    i=min(max(i,0),269)
    if i in _pc:return _pc[i]
    if len(_pc)>5:_pc.pop(next(iter(_pc)))
    f=cv2.imread(f'pr2/f{i:03d}.jpg').astype('f4')/255;m=cv2.imread(f'pr2/m{i:03d}.png',0).astype('f4')/255;ex,ey=HE[i];m=cv2.GaussianBlur(m,(0,0),3);mb=cv2.GaussianBlur(cv2.erode(m,np.ones((13,13))),(0,0),3.5);dx,dy=ex-E0[0],ey-E0[1];mv=lambda a:cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(1920,1080),borderMode=cv2.BORDER_REFLECT);Nn,Nf=mv(N),mv(NF)
    z=m*(xx>ex-215)*(xx<ex+230);g=np.clip((f-.03)*2.0,0,None);g=g/(1+np.maximum(g-.75,0)*.8);l=g.mean(-1,keepdims=True);g=(l*.02+g*.98)*np.array([1.02,1.0,1.03],'f4')*(.80+.40*np.clip(mb*1.2,0,1))[...,None]
    ln2=ey+236-(xx-ex+83)*.47+Nn*26+Nf*9;dd=np.minimum(cv2.GaussianBlur(cv2.dilate(z,np.ones((13,13))),(0,0),11)-.42+Nn*.10+Nf*.05,(ln2-yy)/70.);out_=np.clip(dd*26,0,1);wd_=.24+.20*Nn+.12*Nf;inn=np.clip((dd-np.maximum(wd_,.05))*30,0,1)
    fib=(.93+.10*(G-.5)+.07*Nf)[...,None]*np.array([.93,.97,1.0],'f4');lift=np.clip(dd/np.maximum(wd_,.05),0,1)[...,None];fib=fib*(1-.16*lift**3);hole=np.array([.040,.034,.030],'f4')*(1+.5*cv2.GaussianBlur(np.roll(1-inn,(26,18),(0,1)),(0,0),16)[...,None]);sh=cv2.GaussianBlur(np.roll(out_,(10,-7),(0,1)),(0,0),8)[...,None];o=g*(1-.42*sh);o=o*(1-out_[...,None])+fib*out_[...,None];o=o*(1-inn[...,None])+hole*inn[...,None]
    sx=(HE[i,0]+SE[min(i,269),0])/2 if i>=114 else HE[i,0]-250;her=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9)))*np.clip((HE[i,0]-205-xx)/40,0,1),(0,0),3);_pc[i]=tuple(a[:,X0:X1].astype('f4') for a in(o,g,her,inn));return _pc[i]
_fl={}
def at(q):
    """the same at a fractional source frame"""
    i=int(math.floor(q));u=q-i;A=pic(i)
    if u<.03:return [a.copy() for a in A]
    B=pic(i+1)
    if i not in _fl:
        _fl.clear();g=lambda P:np.clip(P[1]*255,0,255).astype(np.uint8);_fl[i]=smooth.flows(g(A),g(B))
    f,k=_fl[i];h,w=A[0].shape[:2];X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'));out=[]
    for a,b in zip(A,B):out.append(cv2.remap(a,X-f[...,0]*u,Y-f[...,1]*u,1,borderMode=1)*(1-u)+cv2.remap(b,X-k[...,0]*(1-u),Y-k[...,1]*(1-u),1,borderMode=1)*u)
    return out
_x,_y,_=proj(cam(2.7),quad(),1080,1920);hh,ww=1080,X1-X0;M0=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),np.float32(np.stack([_x,_y],1)));BASE=cv2.imread(sorted(glob.glob('fr/s01b/*.jpg'))[-1])
def mp_(M,p):v=M@np.array([p[0],p[1],1.]);return v[:2]/v[2]
def view(p,s,tg):
    """put source point p (full take coordinates) at screen tg, s screen px per source px"""
    q=np.array([p[0]-X0,p[1]]);a=mp_(M0,q);k=np.linalg.norm(mp_(M0,q+[10,0])-a)/10;z=s/k;return np.array([[z,0,tg[0]-z*a[0]],[0,z,tg[1]-z*a[1]],[0,0,1.]])
def put_(P,Z):
    M=Z@M0;b=cv2.warpPerspective(BASE,Z,(W,H_),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255;I=cv2.warpPerspective(P,M,(W,H_),flags=cv2.INTER_CUBIC);A=cv2.warpPerspective(np.pad(np.ones((hh-22,ww-22),'f4'),11),M,(W,H_))[...,None];l=cv2.warpPerspective(cv2.GaussianBlur(BASE,(0,0),14).astype('f4').mean(-1)/255,Z,(W,H_),borderMode=cv2.BORDER_REPLICATE)[...,None];lt=np.minimum(l/.78,1.14)*np.array([.97,1.,1.02],'f4');return np.clip(b*(1-A)+np.clip(I*lt*1.06,0,1)*A,0,1).astype('f4'),M
PAP=np.array([.70,.77,.80],'f4')
def fade(P,her,f):
    if f<=0:return P
    n=np.clip(f*1.5-.25+.5*(NF[:,X0:X1]*.5+N[:,X0:X1]*.8)*(1-abs(2*f-1)*.6),0,1)*(f>0);m=(her*np.clip(n if f<1 else 1,0,1))[...,None];g=P.mean(-1,keepdims=True);return P*(1-m)+(PAP*(.86+.10*G[:,X0:X1,None])+(g-.3)*.10)*m
def grain(o,t):q=np.random.default_rng(int(t*24));return o+cv2.resize(q.normal(0,1,(960,540)).astype('f4'),(W,H_))[...,None]*.012
OX,OY,OZ=1165,405,.93
_h={}
def head():
    if not _h:
        w=h=1100;D=7.;c=np.array([-math.sin(1.57),.06,math.cos(1.57)])*D+np.array([0,.1,-.2]);o=b''
        for kb,ks in((.95,.0),(.0,3.2)):f=np.zeros(32,np.float32);f[:13]=[0,*c,0,.1,-.2,0,1,0,2*np.arctan(1.45/D),kb,ks];o+=f.tobytes()
        I=np.frombuffer(subprocess.run(['./head',str(w),str(h)],input=o,stdout=-1,env={**os.environ,'HEADCACHE':'/tmp/w69/hc.bin'}).stdout,np.float32).reshape(2,h,w,4)[...,:3];_h['b'],_h['g']=I[0].copy(),I[1].copy();y,x=np.mgrid[0:h,0:w].astype('f4')/h;q=np.random.default_rng(12);n=lambda s:cv2.resize(cv2.GaussianBlur(q.normal(0,1,(h//8,w//8)).astype('f4'),(0,0),s),(w,h));a,b=n(7),n(3);_h['n']=a/a.std();_h['n2']=b/b.std();_h['x'],_h['y']=x,y
    return _h
MI=np.array([219,232,134],'f4')/255;GO=np.array([70,170,255],'f4')/255
def line(pts,wd=5):
    l=np.zeros((H_,W),np.uint8);cv2.polylines(l,[np.int32(np.asarray(pts)*16)],False,255,wd,cv2.LINE_AA,4);s=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA).astype('f4')/255;return l.astype('f4')/255+cv2.resize(cv2.GaussianBlur(s,(0,0),2.2)*1.3+cv2.GaussianBlur(s,(0,0),8)*1.5,(W,H_))
def wave(a,b,u0,u1,t,amp=26,k=5.):
    x=np.linspace(0,1,160);x=x[(x>=u0)&(x<=u1)]
    if len(x)<2:return None
    a,b=np.array(a,float),np.array(b,float);d=b-a;n=np.array([-d[1],d[0]])/np.linalg.norm(d);e=np.exp(-((x-.5*(u0+u1))/.22)**2);return a+d*x[:,None]+n*((amp*e*np.sin(x*k*2*np.pi-t*22)+0*x)[:,None])-np.array([0,1])*(60*4*x*(1-x))[:,None]
def scene(k,t):
    if k=='v':   # 33.4 -> 38.6  she looks away and goes pale; and she comes back
        q=132-62*ss(34.25,35.95,t)+66*ss(36.15,37.9,t);f=.96*ss(34.6,35.85,t)*(1-ss(36.2,37.15,t));o,g,her,inn=at(q);e=ss(33.4,38.4,t);o,M=put_(fade(o,her,f),view((1000,560),.90+.30*e,(540,900)));return grain(o*(1-.18*ss(34.6,35.8,t)*(1-ss(36.1,37.,t))),t)
    if k=='bx':
        q=140+min(max((t-66.2)/(77.0-66.2),0),1)*126;i=min(int(round(q)),268);ear,nose=SE[i],SN[i];hc=ear+np.array([18,-62]);o,g,her,inn=at(q)
        heal=ss(69.55,70.05,t)*(1-ss(70.6,71.3,t));fl=1-.35*(math.sin(t*47)>.3)*(heal<.98);o=o*(1-heal*fl)+g*heal*fl
        a=ss(66.5,67.9,t);b=ss(68.95,69.6,t);c=ss(74.3,76.4,t);s=.92+.95*a-.55*b+1.5*c;tg=np.array([540-60*a-190*b+250*c,880-20*a+40*b]);p=np.array([1010,470])*(1-a)+hc*a;o,M=put_(o,view(p,s,tg));o=grain(o,t)
        on=ss(67.1,67.95,t)
        if on<=0:return o
        Hh=head();d=nose-ear;L=np.linalg.norm(d);n0=np.array([343.,399.])/700*1100;n1=np.array([587.,399.])/700*1100;sc=L/(n1-n0)[0]*1.12;ro=math.atan2(d[1],d[0])*.55;R=sc*np.array([[math.cos(ro),-math.sin(ro)],[math.sin(ro),math.cos(ro)]]);T=np.eye(3);T[:2,:2]=R;T[:2,2]=ear-np.array([X0,0])-R@n0+np.array([-4,-8]);A=(M@T)
        dm=ss(68.15,68.95,t);dead=np.clip((Hh['n']-.95+1.45*dm)*3.,0,1)*dm;fk=1-.55*np.clip(dead*3*(1-dead),0,1)*(np.sin(t*38+Hh['n2']*7)>0)
        br=Hh['g'].mean(-1);r1=np.hypot(Hh['x']-.44,Hh['y']-.40);puls=.55+.45*np.sin(r1*46-t*9+Hh['n2']*1.3);live=br[...,None]*(MI*1.55*(1-dead)[...,None]*(.75+.55*puls*(1-dead))[...,None]*fk[...,None]+np.array([.30,.26,.22],'f4')*dead[...,None]*.35)
        # one way through: a bright road finds its way across the dead part, front to back to front
        go=ss(69.0,69.55,t)*(1-.55*ss(70.6,71.6,t))*(1+.0*t)+.0;go2=ss(74.3,75.2,t);xr=np.linspace(0,1,120);rx=.255+.275*xr;ry=.335+.055*np.sin(xr*7.5)-.03*xr;rd=np.zeros(br.shape,np.uint8);nn=int(120*max(go if t<70.6 else 1,go2));pt=np.stack([rx,ry],1)[:max(nn,0)]*br.shape[0]
        if len(pt)>1:cv2.polylines(rd,[np.int32(pt*16)],False,255,7,cv2.LINE_AA,4)
        rd=rd.astype('f4')/255;rg=cv2.GaussianBlur(rd,(0,0),9)*3.2+cv2.GaussianBlur(rd,(0,0),34)*5.5;lit=max(go,go2);live=live+(br[...,None]*(rg*1.7)[...,None]*GO*1.7+rd[...,None]*np.array([.62,.88,1.],'f4')*1.2)*lit
        v=Hh['b']*MI*.17*(1-.35*c)+live;v=cv2.warpPerspective(v.astype('f4'),A,(W,H_),flags=cv2.INTER_LINEAR);gl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(v-.25,0),(270,480)),(0,0),7),(W,H_));v=1-np.exp(-(v+gl*.8)*1.6)
        hx,hy=mp_(A,(.44*1100,.42*1100));R_=L*M[0,0]/M[2,2]*2.2;ym=hy-R_*1.05+R_*2.25*on;Y=np.arange(H_,dtype='f4')[:,None];Xs=np.arange(W,dtype='f4')[None];sf_=3+260*ss(.90,1,on);in_=np.clip((ym-Y)/sf_+.5,0,1);in_=in_*in_*(3-2*in_);hm=cv2.warpPerspective(her,M,(W,H_));hm=cv2.GaussianBlur(hm,(0,0),2)*np.clip(1.25-np.hypot((Xs-hx)/(R_*1.02),(Y-hy)/(R_*1.12)),0,.25)*4;k_=(in_*np.clip(hm,0,1))[...,None]
        und=o.mean(-1,keepdims=True)*np.array([.42,.40,.30],'f4')*.62;x=1-(1-und)*(1-np.clip(v,0,1)**.9);o=o*(1-k_)+x*k_;o=o+(v*(in_[...,None])*(1-k_)*.35)
        if on<1:d_=np.abs(Y-ym);wx=np.clip(1.15-np.abs(Xs-hx)/(R_*1.1),0,1);o+=((np.exp(-(d_/2.6)**2)+np.exp(-d_/26)*.30)*wx)[...,None]*MI*(1-ss(.9,1,on))
        # and it leaves her: a golden line to the hole where he was
        ho=mp_(M,(HE[i,0]-X0-60,HE[i,1]+10));fr_=mp_(M,(nose[0]-X0+2,nose[1]-62));u1=ss(69.35,69.75,t);u0=ss(69.6,70.15,t)
        if 0<u1 and u0<1:
            w_=wave(fr_,ho,u0,u1,t,18,3.)
            if w_ is not None:o+=line(w_)[...,None]*GO*1.1
        return o
    if k=='op':  # 0 -> 4.6 (from 2.1): her voice goes into the hole, and he is alive on the other side
        global _O
        if '_O' not in globals():
            t0=2.15;x_,y_,_=proj(cam(t0),quad(),1080,1920);e=ss(.35,2.75,t0);zz=1.78-.78*e;cx,cy=652+(566-652)*e,800+(930-800)*e;_O=dict(M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),np.float32(np.stack([x_,y_],1))),Z=np.array([[zz,0,540-cx*zz],[0,zz,(840+90*e)-cy*zz],[0,0,1.]]),b=cv2.imread(sorted(glob.glob('fr/s01b/*.jpg'))[32]),c=cv2.VideoCapture('/tmp/w69/clips/r02.mp4'),i=-1,f=None)
        global M0,BASE
        M0,BASE=_O['M'],_O['b'];q=203+24*t if t<2.4 else 203+24*(2.4+(t-2.4)*.16);o,g,her,inn=at(min(q,268));i=min(int(q),268);h0=np.array([HE[i,0]-X0-12,HE[i,1]+22])
        zf=(1+.34*ss(2.15,3.35,t))*math.exp(1.02*ss(3.15,4.55,t))*(1+.05*(t-2.15));a0=mp_(_O['Z']@M0,h0);w_=ss(2.3,4.3,t);tg=a0*(1-w_)+np.array([540,800])*w_;Zz=np.array([[zf,0,tg[0]-zf*a0[0]],[0,zf,tg[1]-zf*a0[1]],[0,0,1.]])@_O['Z'];o,M=put_(o,Zz)
        if 'old' not in _O:
            c=cv2.VideoCapture(glob.glob('/tmp/cv/an-old-man-looking-out*.mp4')[0]);c.set(1,int(21.35*24));_O['old']=list(smooth.resample((c.read()[1] for _ in range(76)),24,60,185))
        cs=np.where((inn>.5).sum(0)>25)[0];rs=np.where((inn>.5).sum(1)>25)[0];_O.setdefault('bx',(cs[0]-h0[0],cs[-1]-h0[0],rs[0]-h0[1],rs[-1]-h0[1]));bw=_O['bx'];sc=np.linalg.norm(mp_(M,h0+[10,0])-mp_(M,h0))/10;hs=mp_(M,h0);hf=mp_(M,h0+np.array([(bw[0]+bw[1])/2,(bw[2]+bw[3])/2]));zb=sc*(bw[1]-bw[0])*OZ/492
        f=_O['old'][min(max(int((t-2.1)*60),0),184)];B=cv2.warpAffine(f,np.float32([[zb,0,hf[0]-zb*OX],[0,zb,hf[1]-zb*OY]]),(W,H_),flags=cv2.INTER_AREA if zb<1 else 1,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255;B=np.clip(B*2.5,0,None);B=B/(1+np.maximum(B-.6,0)*.9);wm=ss(3.25,3.8,t);B=B*(1+wm*(np.array([.86,1.02,1.22],'f4')-1))
        m=cv2.warpPerspective(inn,M,(W,H_));sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480)),(0,0),6*max(1,zf*.7)),(W,H_));br=.42*ss(2.2,2.75,t)+.66*ss(3.30,3.75,t);o=o*(1-m[...,None])+B*(br*np.clip((sh-.45)*2.0,.12,1)*m)[...,None]
        li=mp_(M,np.array([SN[i,0]-X0-4,SN[i,1]+50]));ho=hs+np.array([-60*zf,-10]);u1,u0=ss(2.92,3.38,t),ss(3.12,3.62,t)
        if 0<u1 and u0<1:
            w2=wave(li,ho,u0,u1,t,20*zf,3.5)
            if w2 is not None:o=o+line(w2)[...,None]*GO*1.15
        return grain(o,t)
def writer(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
RG=dict(op=(2.15,5.0),v=(33.4,38.6),bx=(66.2,77.0));u8=lambda o:(np.clip(o,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    if ARG[0]=='still':cv2.imwrite('Q.jpg',np.hstack([cv2.resize(u8(scene(ARG[1],float(t))),(400,711),interpolation=cv2.INTER_AREA) for t in ARG[2].split(',')]))
    else:
        for k in ARG[1:]:
            a,b=RG[k];w=writer(f'/tmp/w69/clips/{k}.mp4')
            for i in range(int((b-a)*60)):w.stdin.write(u8(scene(k,a+i/60)).tobytes())
            w.stdin.close();w.wait();print(k,flush=True)

"""own shots: 15 -> 60 fps by optical flow, the X-ray sweep and the current that finds its way. join69.py <out ids|still>"""
import sys,os,cv2,glob,subprocess,math,numpy as np
sys.path[:0]=['/tmp/w69','/home/claude/repo/engine/flesh'];import smooth
from world import paths,dead,tr,proj,TB
import shots69 as Z
W,H=1080,1920;ss=Z.ss;GOLD=np.array([96,190,255],'f4');MINT=np.array([219,232,134],'f4')
def frames(k):
    if k=='gB':   # one take: they wake, and the tide goes out
        for i in range(51):yield cv2.imread(f'/tmp/w69/fr/g16/{i:04d}.jpg')
        for p in sorted(glob.glob('/tmp/w69/fr/g17/*.jpg')):yield cv2.imread(p)
        return
    for p in sorted(glob.glob(f'/tmp/w69/fr/{k}/*.jpg')):yield cv2.imread(p)
P=paths();PP=np.concatenate([P[k] for k in('in','a','b','c','d','e')]);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PP,axis=0),axis=1))];S_=s_/s_[-1];DD=dead()
def pol(l,Q,cam,w,v=255):
    x,y,z=proj(cam,tr(Q),W,H);ok=z>.05
    if ok.sum()>1:cv2.polylines(l,[np.int32(np.stack([x,y],1)[ok]*16)],False,v,w,cv2.LINE_AA,4)
def glow(f,l,k=1.,col=GOLD):
    a=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(a,(0,0),2.4),(W,H)).astype('f4')*1.5+cv2.resize(cv2.GaussianBlur(a,(0,0),13),(W,H)).astype('f4')*1.9;v=(l*.9+g)/255*k;return np.clip(f+v[...,None]*col+np.maximum(l/255.*k-.4,0)[...,None]*(255-col)*1.2,0,255).astype(np.uint8)
def part(a,b):
    m=(S_>=a)&(S_<=b);return PP[m]
TO=[S_[np.argmin(np.hypot(PP[:,0]-x,PP[:,2]-z)+np.abs(PP[:,1]-.066))] for x,z in TB]
def tubes(l,cam,t,on,hz=0):
    for i,(x,z) in enumerate(TB):
        q=on[i]
        if q<=.01:continue
        h=.10 if i%2==0 else .12;a=np.linspace(0,1,90);r=.0050;Q=np.stack([x+r*np.cos(a*14*6.283),.066+.030+a*(h*.66-.03),z+r*np.sin(a*14*6.283)],1);m=np.zeros_like(l);pol(m,Q,cam,5,int(255*min(1,q)));l[:]=cv2.max(l,m)
def cur27(f,t):
    cam=Z.D2(t);l=np.zeros((H,W),np.uint8)
    for j,(a,b) in((1,(81.68,82.02)),(3,(82.05,82.38))): # two dead wires tried first
        if a<=t<=b+.25:
            u=ss(a,b,t);Q=DD[j];n=len(Q);m=np.zeros_like(l);pol(m,Q[max(0,int(n*(u-.45))):max(2,int(n*u))],cam,7,int(255*(1-ss(b,b+.25,t))));l=cv2.max(l,m)
    u=ss(82.30,83.30,t)
    if u>0:
        m=np.zeros_like(l);pol(m,part(0,u),cam,6,int(150+60*ss(83.3,83.5,t)));l=cv2.max(l,m)
        if u<1:pol(l,part(max(0,u-.06),u),cam,11)
        tubes(l,cam,t,[ss(q,q+.10,u) for q in TO])
    f=glow(f,l,(1-.30*ss(83.3,83.6,t))*.95+.10*math.sin(t*31)*math.sin(t*13))
    if t>83.30: # it plays: the cone moves, rings of sound leave it, everything turns gold
        w=t-83.30;l=np.zeros((H,W),np.uint8);A=np.linspace(0,6.2832,90)
        for q in range(4):
            r=.030+((w*.16+q*.045)%.18);a=max(0,1-r/.19)*ss(0,.25,w);pol(l,np.stack([-.098+r*np.cos(A),.150+r*np.sin(A),np.full(90,.012)],1),cam,5,int(230*a)) if a>.03 else None
        f=glow(f,l,.7);x,y,_=proj(cam,tr(np.array([[-.03,.12,.09]])),W,H);yy,xx=np.mgrid[0:240,0:135];g=np.exp(-((xx*8-x[0])**2+(yy*8-y[0])**2)/(2*520.**2)).astype('f4');f=np.clip(f+cv2.resize(g,(W,H))[...,None]*GOLD*.17*ss(0,.45,w),0,255).astype(np.uint8)
    return f
JO=np.array([-.092,.040,.12]) # the joint we cannot see into
def cur30(f,t):
    """the joint is open: the current arrives, waits, and twice it jumps. Nobody touched anything"""
    cam=Z.D3(t);l=np.zeros((H,W),np.uint8);sj=S_[np.argmin(np.linalg.norm(PP-JO,axis=1))];g0,g1=sj-.016,sj+.016
    def pulse(a,b,s0,s1,v=255):
        if a<=t<=b+.3:u=(t-a)/(b-a);q=s0+(s1-s0)*min(u,1);m=np.zeros_like(l);pol(m,part(max(0,q-.05),q),cam,10,int(v*(1-ss(b,b+.3,t))));l[:]=cv2.max(l,m)
    J=(91.97,93.60);on=max(ss(q,q+.10,t)*(1-ss(q+.75,q+1.25,t)) for q in J)
    m=np.zeros_like(l);pol(m,part(0,g0),cam,6,135);l=cv2.max(l,m);m=np.zeros_like(l);pol(m,part(g1,1),cam,6,int(60+110*on));l=cv2.max(l,m)
    for a in(90.55,91.30,92.85):pulse(a,a+.66,max(0,g0-.36),g0)
    for a in J:pulse(a+.04,a+.66,g1,1)
    A_,B_=PP[np.argmin(abs(S_-g0))],PP[np.argmin(abs(S_-g1))];x,y,_=proj(cam,tr(np.stack([A_,B_])),W,H)
    for q in(0,1):cv2.circle(l,(int(x[q]*16),int(y[q]*16)),int((8+3*math.sin(t*14+q*2)+5*on)*16),235,-1,cv2.LINE_AA,4)
    arc=max((1-ss(q+.05,q+.42,t))*(t>=q) for q in J)
    if arc>.02:
        r=np.random.default_rng(int(t*30));n=9;u=np.linspace(0,1,n);L=math.hypot(x[1]-x[0],y[1]-y[0]);nx,ny=-(y[1]-y[0])/L,(x[1]-x[0])/L
        for w_ in(9,4):
            j_=r.uniform(-1,1,n)*np.sin(np.pi*u)*L*.32;pt=np.stack([x[0]+(x[1]-x[0])*u+nx*j_,y[0]+(y[1]-y[0])*u+ny*j_],1);cv2.polylines(l,[np.int32(pt*16)],False,int(255*arc),w_,cv2.LINE_AA,4)
    tubes(l,cam,t,[.26+.26*on]*5);f=glow(f,l,.6)
    if arc>.02:yy,xx=np.mgrid[0:240,0:135];g=np.exp(-((xx*8-x.mean())**2+(yy*8-y.mean())**2)/(2*230.**2)).astype('f4');f=np.clip(f+cv2.resize(g,(W,H))[...,None]*GOLD*.12*arc,0,255).astype(np.uint8)
    return f
def door(f,t):
    """the picture is the moonlit room; the light of the opened door and the man's shadow are worked out for every frame on the real surfaces"""
    import mitsuba as mi
    global _DF
    if '_DF' not in globals():_DF=Z.F_('ms34',lambda:Z.A('moon',((-.13,2.64,.6),)));x=np.linspace(0,8,40000)[:,None].repeat(3,1);y=Z.tone(x,1.12)[:,0];_DF.inv=np.interp(np.arange(256)/255.,y,x[:,0]).astype('f4')
    a,b=Z.T['s34'];u=(t-a)/(b-a);cam=(Z.mix((.98,1.36,.95),(.92,1.34,1.05),u),(.04,.93,2.8),46);P,_=_DF.center(cam,W,H);p=mi.Point3f(*[mi.Float(P[...,q].ravel()) for q in(0,1,2)]);g=np.array(Z.doorlight(p,t)).reshape(H,W).astype('f4');g=np.where(P[...,2]>5e3,0,g);R_=Z.RP;dl=(abs(P[...,0]-R_[0]-.112)<.089)&(abs(P[...,1]-R_[1]-.186)<.052)&(P[...,2]<R_[2]-Z.world.RD/2+.02);g=np.where(dl,g*.22,g);g=cv2.GaussianBlur(g,(0,0),1.5)[...,None]
    c=_DF.inv[f];c=c+c/1.05*g*np.array([.62,1.45,2.6],'f4')*1.5;return (Z.tone(c,1.12)*255).astype(np.uint8)
def rec(f,t):
    q=ss(58.75,58.95,t)*(1-ss(61.95,62.2,t))
    if q<=0:return f
    l=np.zeros((H,W),np.uint8);x0,x1,y0,y1,n=96,984,236,1236,84
    for x,y,a,b in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):cv2.polylines(l,[np.int32([[x,y+b*n],[x,y],[x+a*n,y]])],False,255,5,cv2.LINE_AA)
    f=cv2.addWeighted(f,1,cv2.cvtColor(l,8),.72*q,0);b=q*(1 if ((t-58.75)%1.)<.62 else .18);m=np.zeros((H,W),np.uint8);cv2.circle(m,(160*16,300*16),19*16,255,-1,cv2.LINE_AA,4);g=cv2.GaussianBlur(m[200:400,60:260],(0,0),16);m=m.astype('f4')/255;v=m;v[200:400,60:260]+=g/255.*.7;return np.clip(f*(1-np.minimum(v,1)[...,None]*b)+v[...,None]*b*np.array([52,48,235]),0,255).astype(np.uint8)
GEO=dict(s32=(lambda t:(*Z.path(Z.K32,t),46),2.74),s32l=(lambda t:(*Z.path(Z.K32,t),46),2.74),s33=(lambda t:(*Z.path(Z.K33,t),46),2.78),s33l=(lambda t:(*Z.path(Z.K33,t),46),2.78),wf=(lambda t:(*Z.path(Z.KF,t),46),3.02),wm=(lambda t:(*Z.path(Z.KM,t),46),3.02),dr=(lambda t:(*Z.path(Z.KD,t),44),None),sh=(lambda t:(*Z.path(Z.KS,t),39),2.86),s37=(lambda t:(*Z.path(Z.K37,t),44),2.76),s04=(lambda t:(*Z.path(Z.K4,t),46),2.74))
def geo(k):
    """between two rendered pictures the camera is KNOWN: both are moved to the exact view first, optical flow only handles what is left (depth, light)"""
    cf,zp=GEO[k];a,b=Z.T[k];fp=Z.FD.get(k,15);n=int(round((b-a)*60));F=list(sorted(glob.glob(f'/tmp/w69/fr/{k}/*.jpg')));pl=np.array([[-.45,.75,zp],[.45,.75,zp],[.45,1.75,zp],[-.45,1.75,zp]]) if zp else np.array([[-.2,.004,-.12],[.2,.004,-.12],[.2,.004,.26],[-.2,.004,.26]]);cur={}
    def im(j):
        j=min(j,len(F)-1)
        if j not in cur:
            for q in [q for q in cur if q<j-1]:cur.pop(q)
            cur[j]=cv2.imread(F[j])
        return cur[j]
    P=lambda t:np.stack(proj(cf(t),pl,W,H)[:2],1).astype('f4')
    def view(j,t):
        M=cv2.getPerspectiveTransform(P(a+j/fp),P(t));return cv2.warpPerspective(im(j),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpPerspective(np.full((H//4,W//4),255,np.uint8),np.diag([.25,.25,1])@M@np.diag([4,4,1]),(W//4,H//4))
    for i in range(n):
        q=i*fp/60;j=int(q+1e-6);u=q-j;t=a+i/60
        if u<.02 or j+1>=len(F):yield im(j).copy();continue
        A,ma=view(j,t);B,mb=view(j+1,t);w=cv2.erode(ma,np.ones((5,5)),borderValue=0) if ma.min()<255 else ma;wa=cv2.GaussianBlur(w,(0,0),3).astype('f4')/255;w=cv2.erode(mb,np.ones((5,5)),borderValue=0) if mb.min()<255 else mb;wb=cv2.GaussianBlur(w,(0,0),3).astype('f4')/255
        g=cv2.resize(cv2.cvtColor(A,6),(270,480),interpolation=cv2.INTER_AREA).astype('f4');cn=cv2.GaussianBlur(cv2.dilate(np.abs(g-cv2.GaussianBlur(g,(0,0),3)),np.ones((7,7))),(0,0),4);cn=cv2.resize(np.clip((cn-3)/6,0,1),(W,H))
        F2=[]
        for fl in smooth.flows(A,B):mg=np.hypot(fl[...,0],fl[...,1])+1e-6;F2.append(fl*(cn*np.minimum(1,26/mg))[...,None])
        o=smooth.between(A,B,u,F2)
        if min(wa.min(),wb.min())<.99:
            e=np.minimum(wa,wb);e=cv2.resize(e,(W,H))[...,None];s_=(1-u)*wa+u*wb+1e-4;x=cv2.resize(((1-u)*wa)/s_,(W,H))[...,None];o=np.clip(o*e+(A*x+B*(1-x))*(1-e),0,255).astype(np.uint8)
        yield o
def SIL():
    s=cv2.imread('/tmp/w69/sil.png',0);hd=s[:960].copy();hd=cv2.warpAffine(hd,np.float32([[1.05,0,-27],[0,1.05,28]]),(1080,960));hr=np.random.default_rng(5);[cv2.ellipse(hd,(int(540+240*math.cos(a)),int(560-285*math.sin(a))),(int(hr.uniform(16,34)),int(hr.uniform(10,20))),-math.degrees(a),0,360,255,-1) for a in np.linspace(.25,2.9,22)];s=s.copy();s[:960]=np.where(np.arange(960)[:,None]<930,hd,np.maximum(hd,s[:960]));cv2.fillPoly(s,[np.int32([[330,905],[750,905],[930,1060],[150,1060]])],255);s=cv2.GaussianBlur(s,(0,0),9).astype('f4')/255;y=np.arange(1920,dtype='f4')[:,None];x=np.arange(1080,dtype='f4')[None];S=lambda a,b,q:(lambda u:u*u*(3-2*u))(np.clip((q-a)/(b-a),0,1))
    hw=520-22*S(1180,1500,y)-30*S(1500,1900,y)+9*np.sin(y/95);s=s*np.where(y>1050,np.clip((hw-abs(x-540))/16+.5,0,1),1);g=(28*S(1330,1520,y)+10*np.sin(y/60))*(y>1330);c=372+16*S(1300,1900,y);s=s*(1-np.clip((g-abs(abs(x-540)-c))/12,0,1)*.0);return cv2.GaussianBlur(s,(0,0),9)
def roomv(k):
    """three small experiments in the same room: he comes and the radio lights; he comes and it does not; nobody comes and it does"""
    a,b=Z.T[k];cf=GEO[k][0];B=Z._S.setdefault('jr',None) or Z.A('moon',((-.13,2.64,.6),));Z._S['jr']=B;FL=Z.Film(B);x=np.linspace(0,8,40000)[:,None].repeat(3,1);y=Z.tone(x,1.12)[:,0];inv=np.interp(np.arange(256)/255.,y,x[:,0]).astype('f4');sil=SIL()
    for i,(m,l) in enumerate(zip(geo(k),geo(k+'l'))):
        t=a+i/60;ts=t+4.15 if k=='s32' else t;P,_=FL.center(cf(t),W,H);px,py,pz=(P[...,q].astype('f4') for q in(0,1,2));D=(.55,1.45,-1.6);kk=(3.05-D[2])/np.maximum(pz-D[2],.05);X=D[0]+(px-D[0])*kk;Y=D[1]+(py-D[1])*kk;S_=lambda a,b,q:(lambda u:u*u*(3-2*u))(np.clip((q-a)/(b-a),0,1))
        op=ss(103.02,103.42,ts)*(1-(ss(105.02,105.38,t) if k=='s33' else ss(102.2,102.78,t)));xr=.62;xl=xr-1.35*op;lit=S_(xl-.03,xl+.03,X)*(1-S_(xr-.04,xr+.04,X))*(1-S_(1.98,2.06,Y))*(op>.004);wk=ss(103.2,105.15,ts);xc=.95-.86*wk;by=.012*math.sin((ts-103)*7)*(1-ss(104.9,105.3,ts));sc=640/.36
        u=(X-xc)*sc+540;v=(1.70+by-Y)*sc+330;M=cv2.remap(sil,u.astype('f4'),np.minimum(v,1900).astype('f4'),1,borderMode=cv2.BORDER_CONSTANT);g=lit*(1-.90*M);g=np.where(pz>5e3,0,g);R_=Z.RP;dl=(abs(px-R_[0]-.112)<.089)&(abs(py-R_[1]-.186)<.052)&(pz<R_[2]-Z.world.RD/2+.02);g=np.where(dl,g*.22,g);g=cv2.GaussianBlur(g.astype('f4'),(0,0),1.6)[...,None]
        L=ss(101.55,102.1,t)*(1-ss(102.45,102.8,t)) if k=='s32' else .9*ss(106.0,107.0,t);c=inv[m];c=c*(1-(dl*.86*ss(102.4,102.75,t))[...,None].astype('f4')) if k=='s32' else c;c=c+c*g*np.array([.70,1.5,2.6],'f4')*2.0+inv[l]*L*1.05;yield (Z.tone(c,1.12)*255).astype(np.uint8)
def visit():
    """morning: the door opens once more, he comes in, sits down and stays. Same light, same shadow as in the two visits"""
    k='s37';a,b=Z.T[k];cf=GEO[k][0];FL=Z.Film(Z.A('moon',((-.255,2.61,.6),(-.075,2.60,2.5))));x=np.linspace(0,8,40000)[:,None].repeat(3,1);y=Z.tone(x,1.12)[:,0];inv=np.interp(np.arange(256)/255.,y,x[:,0]).astype('f4');sil=SIL()
    for i,m in enumerate(geo(k)):
        t=a+i/60;P,_=FL.center(cf(t),W,H);px,py,pz=(P[...,q].astype('f4') for q in(0,1,2));D=(.55,1.45,-1.6);kk=(3.05-D[2])/np.maximum(pz-D[2],.05);X=D[0]+(px-D[0])*kk;Y=D[1]+(py-D[1])*kk;S_=lambda a,b,q:(lambda u:u*u*(3-2*u))(np.clip((q-a)/(b-a),0,1))
        op=ss(109.55,110.15,t);xr=.62;xl=xr-1.6*op;lit=S_(xl-.03,xl+.03,X)*(1-S_(xr-.04,xr+.04,X))*(1-S_(1.98,2.06,Y))*(op>.004);wk=ss(109.95,111.75,t);xc=.95-1.08*wk;by=.012*math.sin((t-103)*7)*(1-ss(111.5,111.9,t))+.004*math.sin(t*1.7)-.37*ss(111.75,112.75,t);sc=640/.36*(1+.42*ss(111.7,112.75,t))
        u=(X-xc)*sc+540;v=(1.62+by-Y)*sc+330;M=cv2.remap(sil,u.astype('f4'),np.minimum(v,1900).astype('f4'),1,borderMode=cv2.BORDER_CONSTANT);g=lit*(1-.94*M);g=np.where(pz>5e3,0,g);g=cv2.GaussianBlur(g.astype('f4'),(0,0),1.6)[...,None]
        c=inv[m]*.55;c=c+c*g*np.array([.75,1.15,1.65],'f4')*1.15;yield (Z.tone(c,1.12)*255).astype(np.uint8)
def out(k):
    if k=='s37':
        yield from visit();return
    if k in('s32','s33'):
        yield from roomv(k);return
    if k=='d25':
        n=int(round((81.55-76.35)*60))+2;A=smooth.resample(frames('s25'),15,60,int((79.6-76.35)*60));B=smooth.resample(frames('x26'),15,60,int((81.65-78.3)*60)+1);a=b=None;y0=np.arange(H,dtype='f4')[:,None]
        for i in range(n):
            t=76.35+i/60;a=next(A,a)
            if t>=78.3-1e-6:b=next(B,b)
            if t<78.42 or b is None:yield a;continue
            u=(t-78.42)/1.03;u=u*(.55+.45*u) if u>0 else 0;y=1500-1620*u
            if t>79.5:o=b.copy()
            else:
                m=np.clip((y0-y)/2,0,1)[...,None];ln=(np.exp(-((y0-y)/2.4)**2)+.16*np.exp(-np.abs(y0-y)/34))[...,None];o=np.clip(a*(1-m)+b*m+ln*MINT,0,255).astype(np.uint8)
            if t>80.1: # dust; one spark waits at the edge
                l=np.zeros((H,W),np.uint8);r=np.random.default_rng(4)
                for j in range(26):x=r.uniform(120,960)+18*math.sin(t*.9+j);yv=r.uniform(620,1230)+(t-80)*r.uniform(-14,18);cv2.circle(l,(int(x*16),int(yv*16)),int(r.uniform(1.2,2.6)*16),int(120*ss(80.1,80.6,t)*r.uniform(.4,1)),-1,cv2.LINE_AA,4)
                q=ss(81.05,81.4,t);m=np.zeros_like(l);pol(m,part(0,.045),Z.D1(t),6,int(255*q));o=glow(np.clip(o+cv2.GaussianBlur(l,(0,0),1.2)[...,None]*.6,0,255).astype(np.uint8),m,.9)
            yield o
    elif k in GEO:
        for f in geo(k):yield f
    else:
        src=dict(s27='x27',s30='x30').get(k,k);a,b=(Z.T.get(src) or G.T[src]);n=int(round((b-a)*60))
        for i,f in enumerate(smooth.resample(frames(src),15,60,n)):
            t=a+i/60;yield cur27(f,t) if k=='s27' else cur30(f,t) if k=='s30' else door(f,t) if k=='s34' else f
import globeshots as G
if __name__=='__main__':
    if sys.argv[1]=='still':
        o=[]
        for k,t,i in(('x27',82.2,None),('x27',82.9,None),('x27',84.0,None),('x30',91.2,None),('x30',92.05,None)):
            f=cv2.imread(f'/tmp/w69/fr/{k}/{int(round((t-Z.T[k][0])*15)):04d}.jpg');o.append(cv2.resize((cur27 if k=='x27' else cur30)(f,t),(486,864),interpolation=cv2.INTER_AREA))
        cv2.imwrite('/tmp/w69/L.jpg',np.hstack(o))
    else:
        for k in sys.argv[1:]:
            p=f'/tmp/w69/clips/{k}.mp4';w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
            for f in out(k):w.stdin.write(f.tobytes())
            w.stdin.close();w.wait();print(k,flush=True)

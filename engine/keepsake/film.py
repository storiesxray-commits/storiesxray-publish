"""xr069 as ONE film: one timeline, every cut carries something across. film.py still <t,..> | cut <n,..> (sheet of a join) | run <ids|all>
Clips are 60 fps files with their own start time; the joins are pictures of ours (through, rack, pan, light), never a dissolve between strangers."""
import sys,os,cv2,math,subprocess,json,numpy as np
W,H,F=1080,1920,60;C='/tmp/w69/clips/';O='/tmp/w69/film/';os.makedirs(O,exist_ok=True);cv2.setNumThreads(2)
sys.path.insert(0,'/tmp/w69');import takes69 as K
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1));END=113.5
S=[('s01',0),('r02',2.6),('r03',4.6),('s04',7.02),('s05',11.6),('wf',17.32),('h07',20.4),('gA',23.42),('v12',33.95),('v13',36.05),('gW',38.0),('wm',42.8),('gB',46.6),('cal',54.55),('sh',57.2),('bx',66.75),('d25',76.35),('s27',81.55),('dr1',84.3),('dr2',87.65),('s30',90.5),('r31',94.4),('s32',97.55),('s33',102.85),('s35',105.35),('r36',108.5),('s37',110.25)]
T0=dict(s01=0,s01r=0,op=2.15,s04=7.02,wf=16.95,h07=20.1,gA=23.1,v=33.4,gW=37.6,wm=42.4,gB=46.6,cal=54.1,sh=56.9,bx=66.2,d25=76.35,s27=81.55,dr=83.9,x30=90.1,s30=90.1,s32=97.2,s33=102.45,s37=109.35);T0.update({k:v[0] for k,v in K.T.items() if k.startswith('r')})
OWN={'s04','h07','sh','d25','s37','s27','s30','s32','s33','wf','wm','dr'}
def cl(k,t):
    if k in('s01','r02'):return 's01r' if t<2.15 else 'op'
    return dict(s05='s04',v12='v',v13='v',dr1='dr',dr2='dr',s35='s33').get(k,k)
def _lampA():   # one of the 134 that stay lit, near the middle: the camera goes to it and it is the lamp beside the calendar
    import globeshots as G
    P=G.P2[G.K2];q=gproj('gB',54.5,np.c_[P[:,0],np.full(len(P),.064),P[:,1]]);i=int(np.argmin(np.hypot(q[:,0]-600,q[:,1]-960)));return tuple(q[i])
# join into shot: (kind, seconds before the cut, seconds after, options)
J=dict(r02=('cut',),r03=('thru',.24,.30,dict(a=(600,760),b=(560,640),z=1.55,zb=1.18,g=1.4,m=(.42,.62))),s04=('pan',.30,.34,dict(d=1)),s05=('cut',),wf=('match',.36,.50,{}),h07=('rack',.36,.40,dict(a=(330,900),b=(820,900))),gA=('thru',.36,.40,dict(a=(560,800),b=(560,900),z=2.6,zb=1.5)),
 v12=('thru',.34,.48,dict(a=(608,1000),b=(560,800),z=6.5,zb=1.25,g=1.5,m=(.55,.82))),v13=('cut',),gW=('thru',.52,.36,dict(a=(905,600),b=(540,900),z=7.0,zb=1.18,g=1.5,m=(.60,.86))),wm=('pan',.32,.36,dict(d=1)),gB=('thru',.42,.40,dict(r=24,a=(700,640),b=(540,1200),z=4.6,zb=1.4,g=1.5,m=(.52,.82))),
 cal=('thru',.46,.36,dict(a=_lampA,b=(872,1262),to=(872,1262),z=9.5,zb=1.22,g=1.5,m=(.55,.84))),sh=('tilt',.26,.34,dict(d=-1)),bx=('pan',.30,.40,dict(d=1)),d25=('thru',.52,.38,dict(a=(560,760),b=(540,900),z=4.2,zb=1.3,g=1.6,m=(.52,.82))),s27=('thru',.40,.34,dict(a=(560,960),b=(540,900),z=2.3,zb=1.2)),
 dr1=('tilt',.28,.36,dict(d=1)),dr2=('cut',),s30=('tilt',.28,.36,dict(d=-1)),r31=('rack',.32,.38,{}),s32=('pan',.30,.36,dict(d=1)),s33=('light',.26,.24,dict(d=1)),s35=('cut',),r36=('match',.40,.06,{}),s37=('light',.30,.36,dict(d=1)))
class R:
    def __init__(s,k):s.k=k;s.c=cv2.VideoCapture(C+k+'.mp4');s.n=int(s.c.get(7));s.i=-1;s.f=None
    def at(s,t):
        j=int(round((t-T0[s.k])*F));j=min(max(j,0),s.n-1)
        if j<s.i or j>s.i+40:s.c.set(1,j);s.i=j-1
        while s.i<j:
            ok,f=s.c.read();s.i+=1
            if ok:s.f=f
        return s.f
_r={};PUSH=dict(d25=(78.35,79.75,1.30,(560,960)))
def _lift(w):x=np.arange(256)/255.;return np.clip(255*(x*(1-w)+w*(1-(1-x)**2.0)*(1-.0*x)),0,255).astype(np.uint8)
# the camera leans in when something happens (word or light), then drifts back: (time, how much, where on screen)
LEAN=[(12.45,.17,(90,950)),(15.62,.15,(200,950)),(27.35,.13,(540,900)),(30.25,.13,(540,900)),(36.15,.11,(330,700)),(48.85,.11,(540,1000)),(52.6,.09,(540,900)),(81.98,.09,(540,900)),(86.5,.11,(620,560)),(92.0,.11,(540,860)),(99.18,.23,(520,1050)),(103.22,.27,(420,1080)),(106.12,.13,(560,1050)),(111.45,.10,(500,1000))]
def lean(f,t):
    for a,z,p in LEAN:
        q=ss(a-.10,a+.22,t)*(1-ss(a+.75,a+2.3,t))
        if q>0:f=zoom(f,p,1+z*q)
    return f
# an old radio does not switch on: it catches, drops, catches
GX,GY=np.meshgrid(np.arange(135,dtype='f4')*8,np.arange(240,dtype='f4')*8)
def catch(f,t,c,a,b,g,wd=1.):
    if not a<=t<=b:return f
    u=t-a;q=ss(0,.09,u)*(1-.75*ss(.13,.20,u)*(1-ss(.27,.35,u)))*(1-.45*ss(.55,.63,u)*(1-ss(.68,.76,u)))*(1-ss(b-.7,b,t));m=1+g*q*np.exp(-((GX-c[0])/560/wd)**2-((GY-c[1])/620/wd)**2);m=cv2.resize(np.stack([1+(m-1)*k for k in(.55,.85,1.)],-1).astype('f4'),(W,H));return np.clip(f*m,0,255).astype(np.uint8)
def get(k,t):
    k=cl(k,t)
    if k not in _r:
        for q in list(_r):
            if len(_r)>3:_r.pop(q)
        _r[k]=R(k)
    f=_r[k].at(t);over=max(0,(T0[k]-t),t-(T0[k]+(_r[k].n-1)/F))
    f=over_(k,f,t)
    if k=='sh' and t<60.6:f=cv2.LUT(f,_lift(1-ss(59.7,60.6,t)))
    if k=='r36' and t<109.3:f=cv2.convertScaleAbs(f,alpha=.66+.34*ss(108.4,109.3,t))   # the day comes up
    if k=='s04' and 12.3<t<14.4:f=catch(f,t,(1000,800),12.4,14.35,2.0,1.7)
    if k=='s04' and 15.6<t<17.2:f=catch(f,t,(1000,800),15.68,17.15,1.6,1.7)
    if k=='s33' and 105.9<t<108.6:f=catch(f,t,(760,1000),106.05,108.6,1.3,1.6)
    if k=='s32' and 101.4<t<103:f=catch(f,t,(860,960),101.62,103.6,.35)
    f=lean(f,t)
    if over>0:f=zoom(f,(540,900),1+.05*over)      # past the end of a clip the camera keeps going
    if k in PUSH:a_,b_,z_,p_=PUSH[k];u_=min(max((t-a_)/(b_-a_),0),1);f=zoom(f,p_,1+(z_-1)*u_*u_*(3-2*u_))
    if k in OWN:f=sway(f,t)
    return f
def SW(t):
    a=.10*math.sin(t*.9+1)+.05*math.sin(t*2.3);M=cv2.getRotationMatrix2D((540,960),a,1.014);M[0,2]+=5*math.sin(t*1.1)+2*math.sin(t*2.7+2);M[1,2]+=4.5*math.sin(t*.83+.6)+2*math.sin(t*3.1);return M
def sway(f,t):   # our worlds are filmed by the same hand as the real ones
    return cv2.warpAffine(f,SW(t),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def zoom(f,p,z,q=None):
    q=q or p;return cv2.warpAffine(f,np.float32([[z,0,q[0]-z*p[0]],[0,z,q[1]-z*p[1]]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
_k={}
def disc(r):
    if r not in _k:n=2*r+1;y,x=np.mgrid[-r:r+1,-r:r+1];m=np.clip(r+.5-np.hypot(x,y),0,1).astype('f4');_k[r]=m/m.sum()
    return _k[r]
def bokeh(f,r):
    """real defocus: a disc, in light, highlights open into balls"""
    if r<1.2:return f
    s=2 if r<10 else 4;x=cv2.resize(f,(W//s,H//s),interpolation=cv2.INTER_AREA).astype('f4')/255;x=x**2.2;l=x.max(-1,keepdims=True);w=1+7*np.clip(l-.55,0,1);q=r/s;a=int(q);k=disc(a)*(1-(q-a))
    if a<1:k=np.zeros((3,3),'f4');k[1,1]=1-q;b=disc(1)*q;k=k+b
    else:b=disc(a+1)*(q-a);b[1:-1,1:-1]+=k;k=b
    n=cv2.filter2D(x*w,-1,k);d=cv2.filter2D(w[...,0].astype('f4'),-1,k)[...,None];o=np.clip(n/d,0,1)**(1/2.2);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR);u=min(1,(r-1.2)/3);return cv2.addWeighted((o*255).astype(np.uint8),u,f,1-u,0) if u<1 else (o*255).astype(np.uint8)
def lmix(a,b,m):
    """mixed as light, not as paint"""
    if np.isscalar(m):return (255*np.sqrt((a/255.)**2*(1-m)+(b/255.)**2*m)).astype(np.uint8)
    return (255*np.sqrt((a.astype('f4')/255)**2*(1-m)+(b.astype('f4')/255)**2*m)).astype(np.uint8)
def rad(f,p,k,n=7):
    """motion blur of a camera that goes in"""
    if k<.004:return f
    s=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA);o=np.zeros((H//2,W//2,3),'f4');q=(p[0]/2,p[1]/2)
    for i in range(n):z=1+k*i/(n-1);o+=cv2.warpAffine(s,np.float32([[z,0,q[0]*(1-z)],[0,z,q[1]*(1-z)]]),(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    o=cv2.resize((o/n).astype(np.uint8),(W,H));u=min(1,k/.02);return cv2.addWeighted(o,u,f,1-u,0)
def holemask(f):
    g=cv2.cvtColor(f,6);d=(cv2.GaussianBlur(g,(0,0),1.5)<24).astype(np.uint8);d[:300]=0;d[1500:]=0;d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((9,9)));n,l,st,ce=cv2.connectedComponentsWithStats(d);b=[(st[i,4],i) for i in range(1,n) if 250<ce[i][0]<1000 and 400<ce[i][1]<1200 and st[i,2]<700];i=max(b)[1];m=cv2.morphologyEx((l==i).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)));return cv2.GaussianBlur(m*1.,(0,0),2.2).astype('f4'),(float(st[i,0]+st[i,2]/2),float(st[i,1]+st[i,3]/2)),st[i,2]
def _mw(c):
    import shots69 as Z
    x,y,_=Z.proj((*Z.path(Z.K4,c),46),Z.np.array([[-.30,Z.RP[1]+.10,2.80],[-.40,Z.RP[1]+.10,2.80],[-.20,Z.RP[1]+.10,2.80]]),W,H);x2,y2,_=Z.proj((*Z.path(Z.KF,c),46),Z.np.array([[0,1.5407,3.02],[-.1,1.5407,3.02],[.1,1.5407,3.02]]),W,H);M=lambda x,y:(SW(c)@np.array([x,y,1.])).tolist();a,b=M(x[0],y[0]),M(x2[0],y2[0]);return (a[0],a[1],float(x[2]-x[1])),(b[0],b[1],float(x2[2]-x2[1]))
MR=[(390,900,200),(690,650,680)]   # his head in the photo, his head at the door: centre and height on screen (measured)
MT=dict(wf=_mw,r36=lambda c:MR)
def join(k,pk,t,c):
    if callable(J[k][-1].get('a') if isinstance(J[k][-1],dict) else None):J[k][-1]['a']=J[k][-1]['a']()
    kd,p,q,o=J[k];u=min(max((t-c+p)/(p+q),0),1);A,B=get(pk,t),get(k,t)
    if kd=='mix':return lmix(A,B,ss(0,1,u))
    if kd=='rack':
        r=44*math.sin(math.pi*u)**1.3;m=ss(.30,.70,u);a,b=o.get('a',(540,900)),o.get('b',(540,900));x=ss(0,1,u);mv=(b[0]-a[0]),(b[1]-a[1])
        A=zoom(A,a,1+.16*x*x,(a[0]+mv[0]*x*.55,a[1]+mv[1]*x*.55));B=zoom(B,b,1+.16*(1-x)**2,(b[0]-mv[0]*(1-x)*.55,b[1]-mv[1]*(1-x)*.55));return lmix(bokeh(A,r),bokeh(B,r),m)
    if kd=='thru':
        g_=o.get('g',2.6);e=u**g_;z=o['z']**e;v=o['z']**((min(u+.03,1))**g_)/z-1;A=rad(zoom(A,o['a'],z,(o['a'][0]+(o.get('to',(540,900))[0]-o['a'][0])*e,o['a'][1]+(o.get('to',(540,900))[1]-o['a'][1])*e)),o.get('to',(540,900)),min(v*1.6,.16));y=(1-u)**2.6;zb=o['zb']**y;T_=o.get('to',(540,900));B=zoom(B,o['b'],zb,(o['b'][0]+(T_[0]-o['b'][0])*y,o['b'][1]+(T_[1]-o['b'][1])*y));r=o.get('r',34)*math.sin(math.pi*min(max((u-.18)/.82,0),1))**1.4;return lmix(bokeh(A,r),bokeh(B,r),ss(*o.get('m',(.38,.72)),u))
    if kd=='pan':
        d=o['d'];e=lambda w:ss(0,1,w)*.55+.45*ss(.12,.88,w);x=e(u);sp=(e(min(u+.02,1))-e(max(u-.02,0)))/.04/((p+q)*F)*W*1.10;bl=int(abs(sp)*.75)|1;g=int(.10*W);X=x*(W+g);o_=np.zeros((H,W*2+g,3),np.uint8);L,Rr=(A,B) if d>0 else (B,A);o_[:,:W]=L;o_[:,W+g:]=Rr
        s=np.linspace(0,1,g)[None,:,None];L1,R1=cv2.blur(L[:,-12:],(23,81))[:,-1:],cv2.blur(Rr[:,:12],(23,81))[:,:1];wl=(L1[:,:].astype('f4')*(1-s)+R1.astype('f4')*s)*(.10+.9*np.abs(2*s-1)**1.6);o_[:,W:W+g]=wl.astype(np.uint8);a=X if d>0 else (W+g)-X;f=cv2.warpAffine(o_,np.float32([[1,0,-a],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.blur(f,(bl,1)) if bl>2 else f
    if kd=='tilt':
        d=o['d'];e=lambda w:ss(0,1,w)*.55+.45*ss(.12,.88,w);x=e(u);sp=(e(min(u+.02,1))-e(max(u-.02,0)))/.04/((p+q)*F)*H;bl=int(abs(sp)*.7)|1;g=int(.05*H);X=x*(H+g);o_=np.zeros((H*2+g,W,3),np.uint8);L,Rr=(A,B) if d>0 else (B,A);o_[:H]=L;o_[H+g:]=Rr;s=np.linspace(0,1,g)[:,None,None];L1,R1=cv2.blur(L[-12:],(81,23))[-1:],cv2.blur(Rr[:12],(81,23))[:1];o_[H:H+g]=((L1.astype('f4')*(1-s)+R1.astype('f4')*s)*(.22+.78*np.abs(2*s-1)**1.6)).astype(np.uint8);a=X if d>0 else (H+g)-X;f=cv2.warpAffine(o_,np.float32([[1,0,0],[0,1,-a]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.blur(f,(1,bl)) if bl>2 else f
    if kd=='match':   # the same thing sits in the same place on both sides: the camera goes to it, and the world round it has changed
        a_,b_=MT[k](c)
        if k=='wf':   # the photo touches the left edge of her room: the wall comes to where the photo is, then settles
            z1=1.5;g=(a_[0]*z1,a_[1]+(b_[1]-a_[1])*.6);e=ss(0,p/(p+q),u);z=z1**e;A=zoom(A,a_[:2],z,(min(a_[0]+(g[0]-a_[0])*e,a_[0]*z),a_[1]+(g[1]-a_[1])*e));v=ss(p/(p+q)*.72,1,u);zb=(a_[2]*z1/b_[2])**(1-v);B=zoom(B,b_[:2],zb,(g[0]+(b_[0]-g[0])*v,g[1]+(b_[1]-g[1])*v));return lmix(A,B,ss(c-.09,c+.07,t))
        e=ss(0,p/(p+q),u);z=(b_[2]/a_[2])**e;tg=(a_[0]+(b_[0]-a_[0])*e,a_[1]+(b_[1]-a_[1])*e);Az=zoom(A,(a_[0],a_[1]),z,tg);v=1.35**((1-u)**3*(u>p/(p+q)))if False else 1;return Az if t<c-q else lmix(Az,B,ss(c-q,c+q,t))
    if kd=='light':
        xx=np.linspace(0,1,270,dtype='f4')[None];yy=np.linspace(0,1,480,dtype='f4')[:,None];s=xx*.8+yy*.2 if o['d']>0 else 1-xx*.8-yy*.2;pos=-.25+1.5*ss(0,1,u);m=np.clip((pos-s)/.42+.5,0,1);m=m*m*(3-2*m);m=cv2.resize(m,(W,H))[...,None];r=16*math.sin(math.pi*u);return lmix(bokeh(A,r),bokeh(B,r*.6),m)
    if kd=='hole':
        global _hm
        fz=get(pk,c-p)
        if '_hm' not in globals():_hm=holemask(get(pk,c-p))
        m,ce,w=_hm;e=u**2.2;z=9.0**e;q=(ce[0]+(540-ce[0])*ss(0,.8,u),ce[1]+(820-ce[1])*ss(0,.8,u));v=9.0**((min(u+.025,1))**2.2)/z-1;Az=zoom(fz,ce,z,q);mz=cv2.warpAffine(m,np.float32([[z,0,q[0]-z*ce[0]],[0,z,q[1]-z*ce[1]]]),(W,H),flags=cv2.INTER_LINEAR);x=ss(0,1,u);zb=.31+.69*x
        Bz=cv2.warpAffine(B,np.float32([[zb,0,q[0]*(1-x)+540*x-zb*540],[0,zb,q[1]*(1-x)+820*x-zb*820]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT);mz=np.maximum(mz,ss(.80,1,u))[...,None];br=ss(0,.35,u);sh=1-.45*(1-x)*(1-cv2.GaussianBlur(cv2.resize(mz[...,0],(135,240)),(0,0),7));sh=cv2.resize(sh.astype('f4'),(W,H))[...,None];Az=rad(Az,(int(q[0]),int(q[1])),min(v*1.5,.12));return np.clip(Az*(1-mz)+Bz*mz*br*sh,0,255).astype(np.uint8)
# --- the thread: a voice is a line of light. It crosses walls, lights lamps, draws the circle of a survey, visits one family after another
MINT=np.array([219,232,134],'f4')
def glow(f,l,c):
    s=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(s,(0,0),2.2),(W,H)).astype('f4')*1.2+cv2.resize(cv2.GaussianBlur(s,(0,0),8),(W,H)).astype('f4')*1.3;return np.clip(f+((l*.95+g)/255)[...,None]*c,0,255).astype(np.uint8)
def poly(P,wd=4,v=255):
    l=np.zeros((H,W),np.uint8)
    if len(P)>1:cv2.polylines(l,[np.int32(np.asarray(P)*16)],False,int(v),wd,cv2.LINE_AA,4)
    return l
def voice(P0,P1,t,a,b,gain=1.,bend=-70):
    """the last moment of a voice travelling from P0 to P1 between a and b"""
    u1=ss(a,a+.42,t);u0=ss(b-.30,b+.12,t);x=np.linspace(0,1,220);m=(x<=u1)&(x>=u0);d=np.subtract(P1,P0).astype(float);n=np.array([-d[1],d[0]])/np.linalg.norm(d);am=np.array([K.envl(t-.5*(1-0)*q) for q in x]);am=np.convolve(am,np.ones(7)/7,'same');y=np.sin(x*46-t*30)*am*46*gain*np.sin(np.pi*x)**.6;P=np.array(P0,float)+d*x[:,None]+n*y[:,None]+np.array([0,1.])*(bend*4*x*(1-x))[:,None];return P[m]
def gproj(k,t,X):
    import globeshots as G
    _,_,_,e,l,fv,_,_,_=G.state(k,t);e,l=np.array(e,float),np.array(l,float);w=l-e;w/=np.linalg.norm(w);r=np.cross(w,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,w);D=np.asarray(X)-e;z=D@w;tf=math.tan(math.radians(fv/2))*H/2;tf=(H/2)/math.tan(math.radians(fv/2));return np.stack([W/2+D@r/z*tf,H/2-D@u/z*tf],1)
GX2,GY2=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
def _wfv(t):
    import shots69 as Z
    c=[(q[0],q[1]+q[3]/2) for q in Z.WP];x,y,_=Z.proj((*Z.path(Z.KF,min(t,20.8)),46),np.array([(a,b,3.0) for a,b in c]),W,H);ok=[i for i in range(len(c)) if 60<x[i]<700 and 380<y[i]<1500]
    global _wfi
    if '_wfi' not in globals():r=np.random.default_rng(6);_wfi=list(r.permutation(ok)[:7])
    return [((float(x[i]),float(y[i])),19.88+.07*n) for n,i in enumerate(_wfi)]
_cl={}
def lampcal(f,t):
    """one of the lamps that stayed lit, out of focus in front of the calendar: six months go by and it is still on"""
    if not _cl:
        d=np.hypot(GX2-872,GY2-1262);a=np.clip((112-d)/9+.5,0,1);s=np.clip(1-d/112,0,1)**.5;_cl['a']=a[...,None];_cl['c']=np.stack([150+70*s,215+35*s,250+5*s],-1).astype('f4')
        b=((abs(GX2-872)<30)&(GY2>1340)).astype('f4');_cl['b']=cv2.GaussianBlur(b,(0,0),8)[...,None];_cl['g']=(np.exp(-(d/190)**2)*.42+np.exp(-(d/480)**2)*.20)[...,None]
    k=1-.10*sum(math.exp(-((t-q-.12)/.07)**2) for q in(54.72,54.98,55.24,55.50,55.74,55.96));o=f.astype('f4')*(1-_cl['b']*.93);o=o*(1-_cl['a'])+_cl['c']*_cl['a']*k;o=255-(255-o)*(1-_cl['g']*np.array([.35,.68,1.],'f4')*k);return np.clip(o,0,255).astype(np.uint8)
_st={}
def strip(f,t,lab,ts,y,a,b,gap):
    """time passes: a row of days (or months) that light up one after another"""
    if not a<=t<=b+.3:return f
    v=ss(a,a+.3,t)*(1-ss(b,b+.3,t));key=(lab,y)
    if key not in _st:
        from PIL import Image,ImageDraw,ImageFont
        F_=ImageFont.truetype('/home/claude/repo/assets/fonts/SpaceGrotesk-700.ttf',86);M=[]
        n=len(lab)
        for i,c in enumerate(lab):
            im=Image.new('L',(W,H));d=ImageDraw.Draw(im);x=540+(i-(n-1)/2)*gap
            if c=='.':d.ellipse((x-13,y-13,x+13,y+13),fill=255)
            else:d.text((x,y),c,font=F_,fill=255,anchor='mm')
            M.append(np.asarray(im)[y-60:y+60].copy())
        bk=np.exp(-((np.arange(H)-y)/(62. if '.' in lab else 104.))**4)[:,None]*np.clip(1.25-abs(np.arange(W)-540)/(gap*n/2+60),0,1)[None];_st[key]=(M,bk.astype('f4')[...,None])
    M,bk=_st[key];o=f.astype('f4')*(1-.90*bk*v);l=np.zeros((H,W),np.uint8);z=o[y-60:y+60]
    for m,q in zip(M,ts):on=ss(q-.04,q+.16,t);w_=(m/255.)[...,None]*v;z[:]=z*(1-w_*(.30+.70*on))+(np.array([255,255,255])*(1-on)+MINT*on)*w_*(.30+.70*on);l[y-60:y+60]=np.maximum(l[y-60:y+60],(m*(math.exp(-((t-q-.1)/.16)**2)*v)).astype(np.uint8))
    return glow(np.clip(o,0,255).astype(np.uint8),l,MINT)
def over_(k,f,t):
    if k=='s04':
        if 7.0<=t<=7.75:
            u=ss(7.12,7.50,t);x=np.linspace(0,1,120);X=-20+x*560;Y=1010+34*np.sin(x*9)*(1-x)-110*x**2*(3-2*x);a=max(0,ss(7.30,7.70,t));m=(x<=u)&(x>=a);return glow(f,poly(np.stack([X,Y],1)[m]),MINT*(1-u)+np.array([96,190,255],'f4')*u)
        if 11.8<=t<=14.1:
            import shots69 as Z;x,y,_=Z.proj((*Z.path(Z.K4,t),46),np.array([[Z.RP[0]-.07,Z.RP[1]+.13,Z.RP[2]-.11]]),W,H);return glow(f,poly(voice((-30,float(y[0])-150),(float(x[0]),float(y[0])),t,11.86,13.95)),MINT)
    if k=='h07' and 20.1<=t<=23.5:
        import shots69 as Z;a,b=Z.T['h07'];u=(t-a)/(b-a);cam=(Z.mix((-.10,1.12,1.42),(.47,1.075,2.33),u**1.5*(1.6-.6*u)),Z.mix((.10,.92,2.8),(.52,1.050,2.83),Z.ss(0,.62,u)),44);x,y,_=Z.proj(cam,np.array([[.52-.115,Z.RP[1]+.30,2.83]]),W,H);l=np.zeros((H,W),np.uint8)
        for n_,(y0,t0,bd) in enumerate(((560,20.25,-40),(900,20.45,-90),(330,20.65,40),(1120,20.9,-150),(700,21.15,-110),(420,21.5,-20),(1010,21.85,-160),(620,22.2,-100),(860,22.5,-130))):
            x_=np.linspace(0,1,150);h=ss(0,.42,t-t0);tl=ss(.42,.95,t-t0);m=(x_<=h)&(x_>=tl)
            if m.sum()<2:continue
            A=np.array([-30.,y0]);B=np.array([float(x[0]),float(y[0])+(n_%3-1)*26]);d=B-A;P=A+d*x_[:,None]+np.c_[np.zeros(150),bd*4*x_*(1-x_)*.6+20*np.sin(x_*30-t*30+n_*2)*np.sin(np.pi*x_)];l=cv2.max(l,poly(P[m],4))
        return glow(f,l,MINT)
    if k=='gA' and 23.7<=t<=26.2:
        import globeshots as G;P1,t1=G.P1,G.t1;d=(P1[:,1]*-1+.86)/1.72;on=23.95+1.35*d+.12*t1;l=np.zeros((H,W),np.uint8);q=gproj('gA',t,np.c_[P1[:,0],np.full(len(P1),.075),P1[:,1]]);o_=q[G.S0]
        for i in range(len(P1)):
            u=(t-on[i]+.42)/.42
            if i==G.S0 or not 0<u<1.6:continue
            x=np.linspace(0,1,40);h=min(u,1.);tl=max(0,(u-.45)/1.15);m=(x<=h)&(x>=tl);D_=float(np.hypot(*(q[i]-o_)))
            if m.sum()>1:P=(o_+(q[i]-o_)*x[:,None]-np.array([0,1.])*(min(.32*D_,210)*4*x*(1-x))[:,None])[m];cv2.polylines(l,[np.int32(P*16)],False,150,2,cv2.LINE_AA,4)
        return glow(f,l,MINT)
    if k=='gW' and t>=39.1:   # the survey draws its circle; then the circle opens and goes on to the families
        import globeshots as G;P1=G.P1;th=np.linspace(-.5*np.pi,1.5*np.pi,200);R0=np.hypot(P1[:,0],P1[:,1]/1.7).max()+.045;q=gproj('gW',t,np.c_[R0*np.cos(th),np.full(200,.02),R0*1.7*np.sin(th)]);n=int(200*ss(39.15,40.15,t));v=255*(.76+.24*math.sin(t*5));g_=ss(42.02,42.62,t);x=np.linspace(0,1,90)[1:];e0=q[-1];ex=np.c_[e0[0]+(W+60-e0[0])*x,e0[1]+(960-e0[1])*x*x-60*np.sin(np.pi*x)+10*np.sin(x*22-t*26)*np.sin(np.pi*x)];Q=np.concatenate([q,ex]);a0=int(200*ss(42.05,42.95,t));b0=max(n,2) if g_<=0 else 200+int(89*g_);return glow(f,poly(Q[a0:b0],5,v),MINT) if b0-a0>1 else f
    if k=='wf' and t>=19.85:   # voices leave the photos: the families are going to be asked
        import shots69 as Z;l=np.zeros((H,W),np.uint8)
        for n_,(ix,t0) in enumerate(_wfv(t)):
            u=t-t0
            if u<=0:continue
            x0,y0=ix;x=np.linspace(0,1,120);h=ss(0,.75,u);tl=ss(.45,1.2,u);m=(x<=h)&(x>=tl);P=np.stack([x0+(W+60-x0)*x,y0+(900-y0)*.55*x*x+22*np.sin(x*26-t*26+n_)*np.sin(np.pi*x)],1)[m]
            if len(P)>1:cv2.polylines(l,[np.int32(P*16)],False,230,3,cv2.LINE_AA,4)
        return glow(f,l,MINT)
    if k=='gB' and t<=47.45:   # the thread that visited the families lights the first lamp
        import globeshots as G
        global _gl0
        if '_gl0' not in globals():q=gproj('gB',46.75,np.c_[G.P2[:,0],np.full(len(G.P2),.064),G.P2[:,1]]);c_=np.where((q[:,0]>430)&(q[:,0]<760)&(q[:,1]<1500))[0];_gl0=int(c_[np.argmax(q[c_,1])])
        q=gproj('gB',t,np.array([[G.P2[_gl0,0],.064,G.P2[_gl0,1]]]))[0];x=np.linspace(0,1,160);h=ss(46.35,46.85,t);tl=ss(46.75,47.35,t);m=(x<=h)&(x>=tl);A=np.array([720.,-60.]);P=A+(q-A)*x[:,None]+np.c_[70*np.sin(x*7)*(1-x)+12*np.sin(x*30-t*28)*np.sin(np.pi*x),np.zeros(160)]
        f=glow(f,poly(P[m],4),MINT)
    if k=='cal':f=lampcal(f,t)
    if k=='r36' and 108.6<=t<=110.4:
        q=voice((-30,980),(330,700),t,108.72,110.05,1.25,60);f=np.clip(f*(1+.20*ss(109.0,109.7,t)*np.exp(-((GX2-380)/430)**2-((GY2-720)/470)**2)[...,None]*np.array([.6,.85,1.])),0,255).astype(np.uint8)
        if len(q)>1:f=glow(f,poly(q,5),np.array([96,190,255],'f4'))
        return f
    if k=='wm' and t>=42.7:
        import shots69 as Z;c=[(Z.WP[i][0],Z.WP[i][1]+Z.WP[i][3]/2,3.0) for i in Z.WR];tt=[Z.WT[i] for i in Z.WR];c=np.array([(-1.1,.95,3.0)]+c);tt=np.array([42.55]+tt);from_=Z._PI(tt,c);q=np.linspace(max(42.55,t-1.5),min(t,tt[-1]),160)
        if q[-1]>q[0]:
            P=from_(q);P[:,1]+=.012*np.sin(q*34);x,y,_=Z.proj((*Z.path(Z.KM,t),46),P,W,H);p=np.stack([x,y],1);f=glow(f,poly(p,3,110),MINT);f=glow(f,poly(p[-60:],5,255),MINT)
        return f
    if k=='s32' and 97.5<=t<=98.35:
        import shots69 as Z;x,y,_=Z.proj((*Z.path(Z.K32,t),46),np.array([[Z.RP[0]-.07,Z.RP[1]+.13,Z.RP[2]-.11]]),W,H);u=ss(97.62,98.0,t);a=ss(97.8,98.3,t);z=np.linspace(0,1,120);X=-20+z*(float(x[0])+20);Y=640+30*np.sin(z*9)*(1-z)+(float(y[0])-640)*z**2*(3-2*z);m=(z<=u)&(z>=a);return glow(f,poly(np.stack([X,Y],1)[m]),MINT)
    return f
def thread(f,t):return f
_x=np.arange(256)/255.;_L=np.zeros((1,256,3),np.uint8)
for _c,(lo,hi) in enumerate(((.020,.965),(.014,.985),(.008,1.0))):_y=_x+.012*np.sin((_x-.5)*2*np.pi);_L[0,:,_c]=np.clip((lo+(hi-lo)*np.clip(_y,0,1))*255,0,255)
def look(f):
    """one lens and one print for everything: soft halation round the lights, the same blacks, the same whites"""
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);h=cv2.subtract(s,np.full_like(s,150));h=cv2.addWeighted(cv2.GaussianBlur(h,(0,0),5),.6,cv2.GaussianBlur(h,(0,0),16),.5,0);h=cv2.multiply(h,np.array([.45,.65,1.,0.]),scale=.42);return cv2.LUT(cv2.add(f,cv2.resize(h,(W,H))),_L)
def strips(f,k,t):
    if k=='gA':return strip(f,t,'MTWTFSS',[30.75+.22*i for i in range(7)],1390,30.2,33.35,122)
    if k=='gB':return strip(f,t,'JFMAMJ',[50.95+.26*i for i in range(6)],1390,50.4,53.9,134)
    if k=='sh':return strip(f,t,'.'*20,[64.2+.105*i for i in range(20)],600,63.9,66.35,44)
    return f
def frame(t):
    i=max(q for q in range(len(S)) if S[q][1]<=t+1e-6);k,c=S[i]
    if i+1<len(S):
        n,cn=S[i+1];j=J[n]
        if j[0]!='cut' and t>=cn-j[1]:return look(thread(join(n,k,t,cn),t))
    if i>0:
        j=J[k]
        if j[0]!='cut' and t<c+j[2]:return look(thread(join(k,S[i-1][0],t,c),t))
    return look(strips(get(k,t),k,t))
def writer(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':cv2.imwrite('/tmp/w69/Q.jpg',np.hstack([cv2.resize(frame(float(t)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(',')]))
    elif m=='cut':
        rows=[]
        for k in sys.argv[2].split(','):
            c=dict(S)[k];p,q=(J[k][1:3] if J[k][0]!='cut' else (.1,.1));rows.append(np.hstack([cv2.putText(cv2.resize(frame(c-p-.05+(p+q+.1)*i/8),(200,356),interpolation=cv2.INTER_AREA),k if i==0 else '',(6,24),0,.7,(0,255,255),2) for i in range(9)]))
        cv2.imwrite('/tmp/w69/Q.jpg',np.vstack(rows))
    else:
        ids=[k for k,_ in S] if sys.argv[2]=='all' else sys.argv[2].split(',')
        for k in ids:
            i=[q for q,_ in S].index(k);a=int(round(S[i][1]*F));b=int(round((S[i+1][1] if i+1<len(S) else END)*F));w=writer(O+k+'.mp4')
            for n in range(a,b+(2 if i+1==len(S) else 0)):w.stdin.write(frame(n/F).tobytes())
            w.stdin.close();w.wait();print(k,b-a,flush=True)

"""xr069 as ONE film: one timeline, every cut carries something across. film.py still <t,..> | cut <n,..> (sheet of a join) | run <ids|all>
Clips are 60 fps files with their own start time; the joins are pictures of ours (through, rack, pan, light), never a dissolve between strangers."""
import sys,os,cv2,math,subprocess,json,numpy as np
W,H,F=1080,1920,60;C='/tmp/w69/clips/';O='/tmp/w69/film/';os.makedirs(O,exist_ok=True);cv2.setNumThreads(2)
sys.path.insert(0,'/tmp/w69');import takes69 as K
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1));END=113.5
S=[('s01',0),('r02',2.6),('r03',4.6),('s04',7.02),('s05',11.6),('wf',17.32),('h07',20.4),('gA',23.42),('v12',33.95),('v13',36.05),('gW',38.0),('wm',42.8),('gB',46.6),('cal',54.55),('sh',57.2),('bx',66.75),('d25',76.35),('s27',81.55),('dr1',84.3),('dr2',87.65),('s30',90.5),('r31',94.4),('s32',97.55),('s33',102.85),('s35',105.35),('r36',108.5),('s37',110.32)]
T0=dict(s01=0,s01r=0,op=2.15,s04=7.02,wf=16.95,h07=20.1,gA=23.1,v=33.4,gW=37.6,wm=42.4,gB=46.6,cal=54.1,sh=56.9,bx=66.2,d25=76.35,s27=81.55,dr=83.9,x30=90.1,s30=90.1,s32=97.2,s33=102.45,s37=109.35);T0.update({k:v[0] for k,v in K.T.items() if k.startswith('r')})
OWN={'s04','h07','sh','d25','s37','s27','s30','s32','s33','wf','wm','dr'}
def cl(k,t):
    if k in('s01','r02'):return 's01r' if t<2.15 else 'op'
    return dict(s05='s04',v12='v',v13='v',dr1='dr',dr2='dr',s35='s33').get(k,k)
def _lampA(t=54.5):   # one of the 134 that stay lit, near the middle: the camera goes to it and it is the lamp beside the calendar
    import globeshots as G
    P=G.P2[G.K2];X=np.c_[P[:,0],np.full(len(P),.064),P[:,1]];q=gproj('gB',54.5,X);i=int(np.argmin(np.hypot(q[:,0]-600,q[:,1]-960)));return tuple(gproj('gB',t,X)[i])
# join into shot: (kind, seconds before the cut, seconds after, options)
J=dict(r02=('cut',),r03=('thru',.24,.30,dict(a=(600,760),b=(560,640),z=1.55,zb=1.18,g=1.4,m=(.42,.62))),s04=('pan',.30,.34,dict(d=1)),s05=('cut',),wf=('match',.36,.50,{}),h07=('cut',),gA=('tilt',.30,.36,dict(d=1)),
 v12=('thru',.34,.48,dict(to=(330,700),a=(608,1000),b=(560,800),z=6.5,zb=1.25,g=1.5,m=(.55,.82))),v13=('cut',),gW=('thru',.52,.36,dict(a=(905,600),b=(540,900),z=7.0,zb=1.18,g=1.5,m=(.60,.86))),wm=('pan',.32,.36,dict(d=1)),gB=('thru',.42,.40,dict(r=24,a=(700,640),b=(540,1200),z=4.6,zb=1.4,g=1.5,m=(.52,.82))),
 cal=('thru',.46,.36,dict(a=_lampA,b=(872,1262),to=(872,1262),z=9.5,zb=1.22,g=1.5,m=(.55,.84))),sh=('pan',.36,.50,dict(d=1,open=.34,panel=1)),bx=('same',.62,.14,{}),d25=('thru',.52,.38,dict(a=(560,760),b=(540,900),z=4.2,zb=1.3,g=1.6,m=(.52,.82))),s27=('thru',.40,.34,dict(a=(560,960),b=(540,900),z=2.3,zb=1.2)),
 dr1=('tilt',.28,.36,dict(d=1)),dr2=('cut',),s30=('tilt',.28,.36,dict(d=-1)),r31=('cut',),s32=('pan',.30,.36,dict(d=1)),s33=('mix',.05,.05,{}),s35=('cut',),r36=('match',.40,.06,{}),s37=('pan',.26,.40,dict(d=-1,open=.12)))
class R:
    def __init__(s,k):s.k=k;s.c=cv2.VideoCapture(C+k+'.mp4');s.n=int(s.c.get(7));s.i=-1;s.f=None
    def at(s,t):
        j=int(round((t-T0[s.k])*F));j=min(max(j,0),s.n-1)
        if j<s.i or j>s.i+40:s.c.set(1,j);s.i=j-1
        while s.i<j:
            ok,f=s.c.read();s.i+=1
            if ok:s.f=f
        return s.f
_r={};PUSH=dict(bx=(73.95,74.55,1.10,(540,900)),d25=(78.45,79.6,1.40,(560,960)))
def _lift(w):x=np.arange(256)/255.;return np.clip(255*(x*(1-w)+w*(1-(1-x)**2.0)*(1-.0*x)),0,255).astype(np.uint8)
# the camera leans in when something happens (word or light), then drifts back: (time, how much, where on screen)
LEAN=[(21.55,.15,(540,640)),(12.45,.31,(90,950)),(27.35,.13,(540,900)),(30.25,.13,(540,900)),(36.15,.11,(330,700)),(48.85,.11,(540,1000)),(52.6,.09,(540,900)),(81.98,.09,(540,900)),(86.95,.24,(620,560)),(88.55,.14,(640,600)),(92.0,.11,(540,860)),(99.18,.23,(520,1050)),(103.22,.37,(420,1080)),(106.12,.18,(560,1050)),(111.45,.10,(500,1000))]
def lean(f,t):
    for a,z,p in LEAN:
        q=ss(a-.10,a+.22,t)*(1-ss(a+.75,a+2.3,t))
        if q>0:f=zoom(f,p,1+z*q)
    return f
# an old radio does not switch on: it catches, drops, catches
GX,GY=np.meshgrid(np.arange(135,dtype='f4')*8,np.arange(240,dtype='f4')*8)
def catch(f,t,c,a,b,g,wd=1.):
    if not a<=t<=b:return f
    u=t-a;q=ss(0,.34,u)*(1-.38*ss(.40,.62,u)*(1-ss(.66,.90,u)))*(1-ss(b-.7,b,t));m=1+g*q*np.exp(-((GX-c[0])/560/wd)**2-((GY-c[1])/620/wd)**2);m=cv2.resize(np.stack([1+(m-1)*k for k in(.55,.85,1.)],-1).astype('f4'),(W,H));return np.clip(f*m,0,255).astype(np.uint8)
_wv={}
def wallv(t):
    """the wall is dark; one family after another tells what it saw: the photo lights, its voice leaves it and falls"""
    import shots69 as Z
    if not _wv:
        a=Z.T['wf'][0];n1=57;n0=30;t1,t0=a+n1/15,a+n0/15;pl=np.array([[-1.,.8,3.02],[1.,.8,3.02],[1.,2.6,3.02],[-1.,2.6,3.02]]);P=lambda q:np.stack(Z.proj((*Z.path(Z.KF,q),46),pl,W,H)[:2],1).astype('f4')
        D=cv2.imread(f'fr/wf/{n1:04d}.jpg');L=cv2.warpPerspective(cv2.imread(f'fr/wf/{n0:04d}.jpg'),cv2.getPerspectiveTransform(P(t0),P(t1)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);C_=np.array([(q[0],q[1]+q[3]/2,3.0) for q in Z.WP]);sz=np.array([(q[2],q[3]) for q in Z.WP]);x,y,_=Z.proj((*Z.path(Z.KF,t1),46),C_,W,H);x2,_,_=Z.proj((*Z.path(Z.KF,t1),46),C_+[.1,0,0],W,H);s=(x2-x)/.1
        ok=[i for i in range(len(x)) if 90<x[i]<990 and 330<y[i]<1330];r=np.random.default_rng(12);r.shuffle(ok);ok=ok[:15];_wv.update(D=D,L=L,p=[(float(x[i]),float(y[i]),float(sz[i,0]*s[i]),float(sz[i,1]*s[i])) for i in ok],t=[20.42+.185*n for n in range(len(ok))])
    o=_wv['D'].copy();l=np.zeros((H,W),np.uint8);m=np.zeros((H//4,W//4),'f4')
    for n_,((x,y,w,h),q) in enumerate(zip(_wv['p'],_wv['t'])):
        on=ss(q,q+.18,t)*(1-.55*ss(q+.8,q+1.6,t))
        if on>0:b=np.zeros_like(m);cv2.rectangle(b,(int((x-w*.60)/4),int((y-h*.62)/4)),(int((x+w*.60)/4),int((y+h*.62)/4)),1.,-1);m=np.maximum(m,b*on)
        u=t-q-.06
        if u>0:
            arcs(l,x,y-h*.12,u,1 if n_%2 else -1,1.25);z=np.linspace(0,1,140);hd=ss(0,.95,u);tl=ss(.45,1.35,u);k=(z<=hd)&(z>=tl);X=x+(620-x)*.35*z**2+20*np.sin(z*24-t*26+n_)*np.sin(np.pi*z)**.5;Y=y+(H+80-y)*z**1.35
            if k.sum()>1:l=cv2.max(l,poly(np.stack([X,Y],1)[k],4))
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),3.2),(W,H))[...,None];o=o.astype('f4')*(1-m)+_wv['L']*m;o=glow(np.clip(o,0,255).astype(np.uint8),l,MINT);z=1.02+.035*(t-20.4)+.42*ss(20.95,21.6,t)*(1-ss(22.55,23.3,t));return lean(sway(zoom(o,(540,820),max(z,1.)),t),t)   # we lean in to hear them, and go back before their voices fall
def get(k,t):
    if k=='h07' or (k=='wf' and t>=20.4):return wallv(t)
    k=cl(k,t)
    if k not in _r:
        for q in list(_r):
            if len(_r)>3:_r.pop(q)
        _r[k]=R(k)
    f=_r[k].at(t);over=max(0,(T0[k]-t),t-(T0[k]+(_r[k].n-1)/F))
    f=over_(k,f,t)
    if k=='dr':g_=cv2.cvtColor(cv2.cvtColor(f,6),8);f=zoom(cv2.addWeighted(f,.80,g_,.18,0),(560,900),1.004+.016*(t-84))
    if k=='sh' and t<60.6:f=cv2.LUT(f,_lift(1-ss(59.7,60.6,t)))
    if k=='r03':f=torn(f,t,1.0+.10*ss(4.6,7.0,t)+.9*ss(6.7,7.35,t)**2,.9*ss(6.05,6.35,t)*(1-ss(6.7,7.1,t)))
    if k=='r31':z_=1.12+.05*ss(94.4,97.5,t);f=fore(table(f,FP[1]+z_*1322+2.5*math.sin(t*.9),(.50,.62,.76),3.),'fg_photo2.png',z_,FP[0],FP[1],2.2,(.50,.62,.76),t)
    if k=='r36':f=fore(f,'fg_cups.png',1.0+.03*ss(108.5,110.3,t),FC[0],FC[1],3.,(.86,.95,1.02),t)
    if k=='r36':   # it is night at his window, and then it is tomorrow
        d_=ss(108.72,109.75,t);x_=GX2/W;m=np.clip((d_*1.9-x_*.9)/.5,0,1);m=m*m*(3-2*m);n=f.astype('f4');g=n.mean(-1,keepdims=True);nt=(n*.35+g*.65)*np.array([.62,.43,.33],'f4');dy=n*np.array([.93,1.05,1.14],'f4')*(1+.16*np.exp(-((GX2-200)/520)**2))[...,None];f=np.clip(nt*(1-m[...,None])+dy*m[...,None],0,255).astype(np.uint8)
    if k=='s04' and 12.3<t<14.4:f=catch(f,t,(1000,470),12.4,14.6,1.6,1.5)
    if k=='s04' and 15.6<t<17.2:f=catch(f,t,(1000,800),15.68,17.15,1.6,1.7)
    if k=='s33' and t<103.45:q=1-ss(102.75,103.4,t);z_=1+.333*q;f=zoom(f,(263,1013),z_,(263+110*q,1013-129*q))
    if k=='s33' and 105.9<t<108.6:f=catch(f,t,(760,1000),106.05,108.6,1.3,1.6)
    if k=='s32' and 101.4<t<103:f=catch(f,t,(860,960),101.62,103.6,.35)
    if k=='s04' and 8.2<t<14.6:   # one step closer at every thing we learn
        z_=1+(.12*ss(8.35,8.85,t)-.12*ss(10.25,10.75,t)+.17*ss(12.4,12.95,t))*(1-ss(13.9,14.55,t));f=zoom(f,(330,1030),z_) if z_>1.0005 else f
    if k=='s04' and t>13.85:   # lucid: close on the photo, once
        q=ss(13.9,14.55,t);f=zoom(f,(250,1060),1+.62*q,(250+150*q,1060-110*q)) if q>0 else f
    if k=='gA' and 25.2<t<33.6:   # one step closer at every thing that is said of them
        z_=1+(.11*ss(25.35,25.9,t)+.13*ss(27.15,27.7,t))*(1-ss(28.5,29.8,t))+.15*ss(30.05,30.6,t)*(1-ss(32.4,33.5,t));f=zoom(f,(540,1060),z_) if z_>1.0005 else f
    if k=='gB' and 48.3<t<51.7:f=zoom(f,(540,1000),1+.13*ss(48.4,48.95,t)*(1-ss(50.4,51.6,t)))
    if k in('s32','s33') and 102.55<t<103.45:f=cv2.convertScaleAbs(f,alpha=.68**(ss(102.62,102.88,t)*(1-ss(102.90,103.12,t))))   # the light goes out, and the next visit starts in the same dark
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
SHR=[(540,950,720),(312,372,250)]
MR=[(390,900,200),(690,650,680)]   # his head in the photo, his head at the door: centre and height on screen (measured)
MT=dict(wf=_mw,sh=lambda c:SHR,r36=lambda c:MR)
_RW=[]
def regw(a,e):
    """the living photo has depth, the print does not: bend the print onto it"""
    if e<.3:return a
    if not _RW:
        L=np.float32([(177,372,-26,17),(95,293,-25,28),(15,540,-4,8),(204,650,-18,-14),(392,216,-40,5),(305,212,-42,20),(220,385,-25,17),(300,480,-20,12),(395,455,0,0),(450,450,0,0),(450,560,0,0),(335,650,4,-16)])/.45
        yy,xx=np.mgrid[0:H:8,0:W:8].astype('f4');u,v=xx/W,(yy/.45**0-422)/1058;base=(-8*(1-u)*0+0*u,((72*(1-u)+27*u)*(1-v)+(-2*(1-u)-32*u)*v)/.45);bx_=lambda p:((72*(1-p[0]/W)+27*p[0]/W)*(1-(p[1]-422)/1058)+(-2*(1-p[0]/W)-32*p[0]/W)*(p[1]-422)/1058)/.45
        w=[np.exp(-((xx-p[0])**2+(yy-p[1])**2)/(2*200**2)) for p in L];s=sum(w)+.02;tp=np.clip((yy-425)/70,0,1)*np.clip((1475-yy)/70,0,1);tp=tp*tp*(3-2*tp)
        rx=sum(w_*p[2] for w_,p in zip(w,L))/s*tp;ry=base[1]+sum(w_*(p[3]-bx_(p)) for w_,p in zip(w,L))/s*tp;_RW.extend(cv2.resize(q.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC) for q in(rx,ry))
    yy,xx=np.mgrid[0:H,0:W].astype('f4');k=((e-.3)/.7)**1.5;return cv2.remap(a,xx-_RW[0]*k,yy-_RW[1]*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def join(k,pk,t,c):
    if callable(J[k][-1].get('a') if isinstance(J[k][-1],dict) else None):J[k][-1]['a']=J[k][-1]['a']()
    kd,p,q,o=J[k];u=min(max((t-c+p)/(p+q),0),1);A,B=get(pk,t),get(k,t)
    if kd=='same':   # the photo on her shelf IS the photo of the two of them: corner on corner
        PB=np.load('/tmp/w69/pb2.npy');pb=PB[min(max(int(round((t-66.2)*60)),0),len(PB)-1)];pa=(np.load('/tmp/w69/pa2.npy')[0]*(t-66.5)+np.load('/tmp/w69/pa2.npy')[1]).reshape(4,2);e=ss(0,.76,u);e=e*e*(3-2*e)*.5+e*.5
        ca,cb=pa.mean(0),pb.mean(0);sa=np.linalg.norm(pa[1]-pa[0]);sb=np.linalg.norm(pb[1]-pb[0]);k_=(sb/sa)**e;P=(pa-ca)/sa*(1-e)*sa*k_+(pb-cb)*(e)*(sa*k_/sb)+ca+(cb-ca)*e
        Az=cv2.warpPerspective(A,cv2.getPerspectiveTransform(np.float32(pa),np.float32(P)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);Az=cv2.convertScaleAbs(regw(Az,e),alpha=1+.9*e);return lmix(Az,B,ss(c-.09,c+.10,t))
    if kd=='mix':return lmix(A,B,ss(0,1,u))
    if kd=='rack':
        r=44*math.sin(math.pi*u)**1.3;m=ss(.30,.70,u);a,b=o.get('a',(540,900)),o.get('b',(540,900));x=ss(0,1,u);mv=(b[0]-a[0]),(b[1]-a[1])
        A=zoom(A,a,1+.16*x*x,(a[0]+mv[0]*x*.55,a[1]+mv[1]*x*.55));B=zoom(B,b,1+.16*(1-x)**2,(b[0]-mv[0]*(1-x)*.55,b[1]-mv[1]*(1-x)*.55));return lmix(bokeh(A,r),bokeh(B,r),m)
    if kd=='thru':
        g_=o.get('g',2.6);e=u**g_;z=o['z']**e;v=o['z']**((min(u+.03,1))**g_)/z-1;A=rad(zoom(A,o['a'],z,(o['a'][0]+(o.get('to',(540,900))[0]-o['a'][0])*(e if 'to' not in o else ss(0,.62,u)),o['a'][1]+(o.get('to',(540,900))[1]-o['a'][1])*(e if 'to' not in o else ss(0,.62,u)))),o.get('to',(540,900)),min(v*1.6,.16));y=(1-u)**2.6;zb=o['zb']**y;T_=o.get('to',(540,900));B=zoom(B,o['b'],zb,(o['b'][0]+(T_[0]-o['b'][0])*y,o['b'][1]+(T_[1]-o['b'][1])*y));r=o.get('r',34)*math.sin(math.pi*min(max((u-.18)/.82,0),1))**1.4;return lmix(bokeh(A,r),bokeh(B,r),ss(*o.get('m',(.38,.72)),u))
    if kd=='pan':
        d=o['d'];e=lambda w:ss(0,1,w)*.55+.45*ss(.12,.88,w);x=e(u);sp=(e(min(u+.02,1))-e(max(u-.02,0)))/.04/((p+q)*F)*W*1.10;bl=int(abs(sp)*.75)|1;g=int(o.get('open',.10)*W);X=x*(W+g);o_=np.zeros((H,W*2+g,3),np.uint8);L,Rr=(A,B) if d>0 else (B,A);o_[:,:W]=L;o_[:,W+g:]=Rr
        s=np.linspace(0,1,g)[None,:,None];L1,R1=cv2.blur(L[:,-12:],(23,81))[:,-1:],cv2.blur(Rr[:,:12],(23,81))[:,:1];s_=s*s*(3-2*s);wl=(L1[:,:].astype('f4')*(1-s_)+R1.astype('f4')*s_)*(1. if o.get('open') else (.10+.9*np.abs(2*s-1)**1.6));o_[:,W:W+g]=wl.astype(np.uint8);
        if o.get('panel'):   # the side board of the shelf stands where the two pictures of the wall meet
            pw=150;yy_=np.linspace(0,1,H)[:,None];xx_=np.linspace(0,1,pw)[None];r_=np.random.default_rng(3);gr=cv2.resize(cv2.GaussianBlur(r_.normal(0,1,(60,pw)).astype('f4'),(0,0),1.1),(pw,H),interpolation=cv2.INTER_CUBIC);gr/=gr.std();sh=(.62+.5*np.exp(-((xx_-.06)/.05)**2)+.10*gr*.6)*(1.05-.45*xx_)*(.75+.5*np.exp(-((yy_-.45)/.35)**2));pn=np.clip(sh[...,None]*np.array([24,38,66.]),0,255);x9=W+g-pw;o_[:,x9:W+g]=pn.astype(np.uint8);dk=np.linspace(1,.45,60)[None,:,None];o_[:,x9-60:x9]=(o_[:,x9-60:x9]*dk).astype(np.uint8)
        a=X if d>0 else (W+g)-X;f=cv2.warpAffine(o_,np.float32([[1,0,-a],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.blur(f,(bl,1)) if bl>2 else f
    if kd=='tilt':
        d=o['d'];e=lambda w:ss(0,1,w)*.55+.45*ss(.12,.88,w);x=e(u);sp=(e(min(u+.02,1))-e(max(u-.02,0)))/.04/((p+q)*F)*H;bl=int(abs(sp)*.7)|1;g=int(.05*H);X=x*(H+g);o_=np.zeros((H*2+g,W,3),np.uint8);L,Rr=(A,B) if d>0 else (B,A);o_[:H]=L;o_[H+g:]=Rr;s=np.linspace(0,1,g)[:,None,None];L1,R1=cv2.blur(L[-12:],(81,23))[-1:],cv2.blur(Rr[:12],(81,23))[:1];o_[H:H+g]=((L1.astype('f4')*(1-s)+R1.astype('f4')*s)*(.22+.78*np.abs(2*s-1)**1.6)).astype(np.uint8);a=X if d>0 else (H+g)-X;f=cv2.warpAffine(o_,np.float32([[1,0,0],[0,1,-a]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.blur(f,(1,bl)) if bl>2 else f
    if kd=='match':   # the same thing sits in the same place on both sides: the camera goes to it, and the world round it has changed
        a_,b_=MT[k](c)
        if k=='wf':   # the photo touches the left edge of her room: the wall comes to where the photo is, then settles
            a_=(400+1.62*(a_[0]-250),950+1.62*(a_[1]-1060),a_[2]*1.62);z1=1.0;g=(a_[0]*z1,a_[1]+(b_[1]-a_[1])*.6);e=ss(0,p/(p+q),u);z=z1**e;A=zoom(A,a_[:2],z,(min(a_[0]+(g[0]-a_[0])*e,a_[0]*z),a_[1]+(g[1]-a_[1])*e));v=ss(p/(p+q)*.72,1,u);zb=(a_[2]*z1/b_[2])**(1-v);B=zoom(B,b_[:2],zb,(g[0]+(b_[0]-g[0])*v,g[1]+(b_[1]-g[1])*v));return lmix(A,B,ss(c-.09,c+.07,t))
        if k=='sh':   # the page of the calendar is a photo on her shelf: same rectangle, and the camera goes back
            v=ss(p/(p+q)*.6,1,u);zb=(720/b_[2])**(1-v);B=zoom(B,b_[:2],zb,(540+(b_[0]-540)*v,960+(b_[1]-960)*v));B=cv2.convertScaleAbs(B,alpha=1+.7*(1-v));return lmix(A,B,ss(c-.035,c+.035,t))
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
FP=(-260,250);FC=(-12,415)
_fg={}
def table(f,y0,gain,bl):
    if '_tbl' not in _fg:a=cv2.imread('/tmp/w69/fg_photo.png')[1345:1640,480:1060];_fg['_tbl']=cv2.resize(np.hstack([a[:,::-1],a]),(W+80,H-1300),interpolation=cv2.INTER_CUBIC)
    y0=int(y0);w=_fg['_tbl'];o=f.copy();n=H-y0;o[y0:]=np.clip(w[:n,40:40+W].astype('f4')*np.array(gain,'f4')*np.linspace(1.15,.55,n)[:,None,None],0,255).astype(np.uint8)
    y1=max(y0-30,0);g=cv2.GaussianBlur(o[y1:],(0,0),bl);o[y1:]=g*0+g;m=np.clip((np.arange(y1,H)-(y0-7))/14,0,1)[:,None,None];o[y1:]=(f[y1:]*(1-m)+o[y1:]*m).astype(np.uint8);return o
def fore(f,name,z,dx,dy,bl,gain,t):
    if name not in _fg:a=cv2.imread('/tmp/w69/'+name,-1);_fg[name]=a
    a=_fg[name];M=np.float32([[z,0,dx+3*math.sin(t*1.1)],[0,z,dy+2.5*math.sin(t*.9)]]);c=cv2.warpAffine(a[...,:3],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(a[...,3],M,(W,H)).astype('f4')/255
    if bl:c=cv2.GaussianBlur(c,(0,0),bl);m=cv2.GaussianBlur(m,(0,0),bl)
    m=m[...,None];return np.clip(f*(1-m)+c.astype('f4')*np.array(gain,'f4')*m,0,255).astype(np.uint8)
_tp={}
def torn(f,t,z,rim=0.):
    """we are still looking through the hole of the photo: its torn edge stays in the picture"""
    if not _tp:
        r=np.random.default_rng(9);a=np.arctan2(GY2-900,(GX2-540)*1.35);n=lambda s,q:cv2.resize(r.normal(0,1,(H//s+2,W//s+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*q
        e=.045*np.sin(a*3+1)+.035*np.sin(a*5+2)+.02*np.sin(a*9)+n(60,.013)+n(18,.0035);d=np.sqrt(((GX2-540)/640)**2+((GY2-880)/1010)**2)-1-e;_tp['d']=d.astype('f4');_tp['g']=(n(11,.012)+n(34,.045))
    d,g=[cv2.warpAffine(q,np.float32([[z,0,540*(1-z)],[0,z,880*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE) for q in(_tp['d'],_tp['g'])];o=np.clip(d*W/3+.5,0,1)[...,None];w=np.clip((d-.052-.5*g*.5)*W/3+.5,0,1)[...,None];fib=np.array([214,226,232],'f4')*(.96+g[...,None]*.8)
    sh=np.clip(1+d*4.5,0,1)[...,None]**2;b=f.astype('f4')*(1-.62*sh);yy=np.linspace(1,.72,H,dtype='f4')[:,None,None];ph=np.array([128,130,131],'f4')*yy*(1+g[...,None]*.25);out=b*(1-o)+(fib*(1-w)+ph*w)*o*.80
    if rim>0:out=out+np.exp(-(d/.012)**2)[...,None]*np.array([90,190,255],'f4')*rim*.75
    return np.clip(out,0,255).astype(np.uint8)
def arcs(l,x,y,u,d=1,s=1.):   # somebody speaks: two small arcs at the mouth
    for q in(0,.16):
        v=(u-q)/.5
        if 0<v<1:cv2.ellipse(l,(int(x*16),int(y*16)),(int((14+46*v)*s*16),int((14+46*v)*s*16)),0,-40 if d>0 else 140,40 if d>0 else 220,int(255*(1-v)),3,cv2.LINE_AA,4)
def wire(t,spark=False):
    y9=1500-1620*(lambda u:u*(.55+.45*u) if u>0 else 0)((t-78.42)/1.03);l=np.zeros((H,W),np.uint8);sw=6*math.sin(t*2.2);r=np.random.default_rng(6);E=[]
    for sd in(-1,1):
        z=np.linspace(0,1,80);ex=540+sd*(92+4*math.sin(t*1.7));X=(-60 if sd<0 else W+60)*(1-z)+ex*z;Y=(1130 if sd<0 else 1090)*(1-z)+(1000+sw*sd)*z+sd*70*np.sin(np.pi*z);E.append((ex,1000+sw*sd))
        for o_ in(-13,13):cv2.polylines(l,[np.int32(np.stack([X,Y+o_],1)*16)],False,235,5,cv2.LINE_AA,4)
        cv2.polylines(l,[np.int32(np.stack([X,Y],1)*16)],False,38,20,cv2.LINE_AA,4)
        for q in range(9):   # the copper opens like a brush
            an=r.uniform(-.75,.75);L_=r.uniform(38,82);s_=np.linspace(0,1,12);cv2.polylines(l,[np.int32(np.stack([ex-sd*s_*L_*np.cos(an*s_),1000+sw*sd+s_*L_*np.sin(an)*s_**.6+2*np.sin(t*5+q)],1)*16)],False,255,3,cv2.LINE_AA,4)
    if not spark:return l,y9
    s=np.zeros((H,W),np.uint8);rr=np.random.default_rng(int(t*30));x=np.linspace(E[0][0]+20,E[1][0]-20,14);y=1000+np.r_[0,rr.normal(0,17,12),0];cv2.polylines(s,[np.int32(np.stack([x,y],1)*16)],False,255,6,cv2.LINE_AA,4);return l,s
def wirein(f,t):
    """same wire, same place on the screen, while the camera goes from the drawing into the radio; then the spark jumps"""
    if not 81.15<=t<82.75:return f
    l,s=wire(t,True);z=1+.55*ss(81.25,82.0,t);tr=lambda q:zoom(sway(zoom(lean(cv2.merge([q]*3),t),(560,960),PUSH['d25'][2]),t),(540,1010),z)[...,0]
    f=glow(f,(tr(l)*(1-ss(82.3,82.72,t))).astype(np.uint8),MINT*.9);k=ss(81.86,81.92,t)*(1-ss(82.12,82.34,t))
    return glow(f,(tr(s)*k).astype(np.uint8),np.array([96,190,255],'f4')) if k>.01 else f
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
        import globeshots as G;P1,t1=G.P1,G.t1;d=(P1[:,1]*-1+.86)/1.72;on=23.95+1.35*d+.12*t1;l=np.zeros((H,W),np.uint8);q=gproj('gA',t,np.c_[P1[:,0],np.full(len(P1),.085),P1[:,1]]);r=np.random.default_rng(2);X0_=r.uniform(120,960,len(P1))
        for i in range(len(P1)):
            u=(t-on[i]+.45)/.45
            if i==G.S0 or not 0<u<1.7 or not(-80<q[i,0]<W+80):continue
            x=np.linspace(0,1,50);h=min(u,1.);tl=max(0,(u-.5)/1.2);m=(x<=h)&(x>=tl);a=np.array([X0_[i]*.55+q[i,0]*.45,-70.])
            if m.sum()>1:P=np.stack([a[0]+(q[i,0]-a[0])*x**1.6+6*np.sin(x*24-t*28+i)*np.sin(np.pi*x),a[1]+(q[i,1]-a[1])*x**1.25],1)[m];cv2.polylines(l,[np.int32(P*16)],False,150,2,cv2.LINE_AA,4)
        return glow(f,l,MINT)
    if k=='gW' and t>=38.3:   # the survey draws its circle; then the circle opens and goes on to the families
        import globeshots as G;P1=G.P1;th=np.linspace(-.5*np.pi,1.5*np.pi,200);R0=np.hypot(P1[:,0],P1[:,1]/1.7).max()+.045;q=gproj('gW',t,np.c_[R0*np.cos(th),np.full(200,.02),R0*1.7*np.sin(th)]);n=int(200*ss(38.35,39.35,t));v=255*(.76+.24*math.sin(t*5));g_=ss(42.02,42.62,t);x=np.linspace(0,1,90)[1:];e0=q[-1];ex=np.c_[e0[0]+(W+60-e0[0])*x,e0[1]+(960-e0[1])*x*x-60*np.sin(np.pi*x)+10*np.sin(x*22-t*26)*np.sin(np.pi*x)];Q=np.concatenate([q,ex]);a0=int(200*ss(42.05,42.95,t));b0=max(n,2) if g_<=0 else 200+int(89*g_);return glow(f,poly(Q[a0:b0],5,v),MINT) if b0-a0>1 else f
    if k=='gB' and t<=47.45:   # the thread that visited the families lights the first lamp
        import globeshots as G
        global _gl0
        if '_gl0' not in globals():q=gproj('gB',46.75,np.c_[G.P2[:,0],np.full(len(G.P2),.064),G.P2[:,1]]);c_=np.where((q[:,0]>430)&(q[:,0]<760)&(q[:,1]<1500))[0];_gl0=int(c_[np.argmax(q[c_,1])])
        q=gproj('gB',t,np.array([[G.P2[_gl0,0],.064,G.P2[_gl0,1]]]))[0];x=np.linspace(0,1,160);h=ss(46.35,46.85,t);tl=ss(46.75,47.35,t);m=(x<=h)&(x>=tl);A=np.array([720.,-60.]);P=A+(q-A)*x[:,None]+np.c_[70*np.sin(x*7)*(1-x)+12*np.sin(x*30-t*28)*np.sin(np.pi*x),np.zeros(160)]
        f=glow(f,poly(P[m],4),MINT)
    if k=='s30' and t>=93.9:   # the current that jumped runs out of the picture at the height of the phone
        x=np.linspace(0,1,160);h=ss(93.92,94.3,t);X=600+(W+60-600)*x;Y=900+(748-900)*(x*x*(3-2*x))+np.sin(x*40-t*34)*16*np.sin(np.pi*x);f=glow(f,poly(np.stack([X,Y],1)[x<=h],5),np.array([96,190,255],'f4'))
    if k=='r31' and t<=95.0:   # and there it is the daughter
        x=np.linspace(0,1,120);w_=1-ss(94.5,94.72,t);X=770+(W+60-770)*x;Y=748+np.sin(x*22-t*34)*12*np.sin(np.pi*x);c_=ss(94.42,94.6,t);f=glow(f,poly(np.stack([X,Y],1),5,255*w_),np.array([96,190,255],'f4')*(1-c_)+MINT*c_)
    if k=='v12' and t<34.9:   # the lamp was her
        w_=1-ss(34.1,34.85,t);g_=np.exp(-((GX2-330)/250)**2-((GY2-700)/300)**2)[...,None]*w_;f=np.clip(255-(255-f.astype('f4'))*(1-g_*np.array([.30,.55,.72],'f4')),0,255).astype(np.uint8)
    if k=='gB' and t>53.74:   # they all go down but one: that one is the lamp beside the calendar
        x,y=_lampA(t);s_=1-.11**ss(53.76,54.42,t);d=np.hypot(GX2-x,GY2-y);m=1-s_*(1-np.clip((34-d)/12,0,1));f=cv2.multiply(f,cv2.merge([m.astype('f4')]*3),dtype=cv2.CV_8U)
    if k=='d25' and 78.7<t<81.15:
        l,y9=wire(t);l[:int(min(max(y9,0),H))]=0;f=glow(cv2.convertScaleAbs(f,alpha=1-.35*ss(78.95,79.7,t)),l,MINT*.9)
    if k=='d25' and t>=81.15:f=cv2.convertScaleAbs(f,alpha=.65)
    if k=='cal':f=lampcal(f,t)
    if k=='wm' and t>=42.7:
        import shots69 as Z;c=[(Z.WP[i][0],Z.WP[i][1]+Z.WP[i][3]/2,3.0) for i in Z.WR];tt=[Z.WT[i] for i in Z.WR];c=np.array([(-1.1,.95,3.0)]+c);tt=np.array([42.55]+tt);from_=Z._PI(tt,c);q=np.linspace(max(42.55,t-1.5),min(t,tt[-1]),160)
        if q[-1]>q[0]:
            P=from_(q);P[:,1]+=.012*np.sin(q*34);x,y,_=Z.proj((*Z.path(Z.KM,t),46),P,W,H);p=np.stack([x,y],1);f=glow(f,poly(p,3,110),MINT);f=glow(f,poly(p[-60:],5,255),MINT)
        l=np.zeros((H,W),np.uint8);xx_,yy_,_=Z.proj((*Z.path(Z.KM,t),46),c,W,H)
        for n_ in range(1,len(c)):   # the family it touches answers: a small voice of its own
            u=t-tt[n_]-.10
            if 0<u<1.0 and -50<xx_[n_]<W+50:
                X=np.linspace(-1,1,70);am=np.exp(-(X/.45)**2)*np.sin(np.pi*min(u/.9,1));l=cv2.max(l,poly(np.stack([xx_[n_]+X*105,yy_[n_]+34*am*np.sin(X*17-t*34+n_)],1),4,int(255*(1-ss(.65,1.,u)))));arcs(l,xx_[n_],yy_[n_]-20,u,1 if n_%2 else -1,1.3)
        f=glow(f,l,np.array([200,240,255],'f4'))
        return f
    if k=='s32' and 97.5<=t<=98.35:
        import shots69 as Z;x,y,_=Z.proj((*Z.path(Z.K32,t),46),np.array([[Z.RP[0]-.07,Z.RP[1]+.13,Z.RP[2]-.11]]),W,H);u=ss(97.62,98.0,t);a=ss(97.8,98.3,t);z=np.linspace(0,1,120);X=-20+z*(float(x[0])+20);Y=760+30*np.sin(z*9)*(1-z)+(float(y[0])-760)*z**2*(3-2*z);m=(z<=u)&(z>=a);return glow(f,poly(np.stack([X,Y],1)[m]),MINT)
    return f
def thread(f,t):return f
_x=np.arange(256)/255.;_L=np.zeros((1,256,3),np.uint8)
for _c,(lo,hi) in enumerate(((.020,.965),(.014,.985),(.008,1.0))):_y=_x+.012*np.sin((_x-.5)*2*np.pi);_L[0,:,_c]=np.clip((lo+(hi-lo)*np.clip(_y,0,1))*255,0,255)
def look(f):
    """one lens and one print for everything: soft halation round the lights, the same blacks, the same whites"""
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);h=cv2.subtract(s,np.full_like(s,150));h=cv2.addWeighted(cv2.GaussianBlur(h,(0,0),5),.6,cv2.GaussianBlur(h,(0,0),16),.5,0);h=cv2.multiply(h,np.array([.45,.65,1.,0.]),scale=.42);return cv2.LUT(cv2.add(f,cv2.resize(h,(W,H))),_L)
_lb={}
def label(f,txt,x,y,v,size=46,c=(255,255,255),dark=.6):
    if v<=.01:return f
    k=(txt,size)
    if k not in _lb:
        from PIL import Image,ImageDraw,ImageFont
        F_=ImageFont.truetype('/home/claude/repo/assets/fonts/SpaceGrotesk-700.ttf',size);w=int(F_.getlength(txt))+80;h=size*2;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((w/2,h/2),txt,font=F_,fill=255,anchor='mm');a=np.asarray(im).astype('f4')/255;s=cv2.GaussianBlur(cv2.dilate(a,np.ones((25,25))),(0,0),12);_lb[k]=(a[...,None],np.clip(s*1.5,0,1)[...,None])
    a,s=_lb[k];h,w=a.shape[:2];x0,y0=int(x-w/2),int(y-h/2);x1,y1=max(x0,0),max(y0,0);x2,y2=min(x0+w,W),min(y0+h,H)
    if x2<=x1 or y2<=y1:return f
    A=a[y1-y0:y2-y0,x1-x0:x2-x0]*v;S_=s[y1-y0:y2-y0,x1-x0:x2-x0]*v*dark;o=f.copy();z=o[y1:y2,x1:x2].astype('f4');o[y1:y2,x1:x2]=np.clip(z*(1-S_)*(1-A)+np.array(c,'f4')*A,0,255).astype(np.uint8);return o
def mayo(f,t):   # who is asking
    import shots69 as Z;c=[(Z.WP[i][0],Z.WP[i][1]+Z.WP[i][3]/2,3.0) for i in Z.WR];tt=np.array([42.55]+[Z.WT[i] for i in Z.WR]);c=np.array([(-1.1,.95,3.0)]+c);q=np.array([min(t,tt[-1])]);x,y,_=Z.proj((*Z.path(Z.KM,t),46),Z._PI(tt,c)(q),W,H);px=SW(t)@np.array([float(x[0]),float(y[0]),1.]);return label(f,'Mayo Clinic',min(max(px[0]+30,190),W-190),px[1]-66,ss(43.1,43.4,t)*(1-ss(46.0,46.3,t)),50,(219,232,134),.95)
def shname(f,t):
    import shots69 as Z
    v=1-ss(62.0,62.35,t)
    for n,(q,nm) in enumerate(zip((60.37,60.71,60.94,61.30,61.52),('my daughter','my grandson','my son','Christmas','us'))):
        x,y,w,h=Z.SH[n][:2]+Z.SH[n][3:5] if False else (Z.SH[n][0],Z.SH[n][1],Z.SH[n][3],Z.SH[n][4]);a,b,_=Z.proj((*Z.path(Z.KS,t),39),np.array([[x,y-.045,Z.SZ-.06]]),W,H);M=SW(t);px=M@np.array([float(a[0]),float(b[0]),1.]);z=ss(q,q+.22,t)*v
        f=label(f,nm,min(max(px[0],210),W-210),px[1]+4,z,62,(255,255,255) if nm=='us' else (219,232,134),.9)
    return f
def strips(f,k,t):
    if k=='gW':v=ss(39.9,40.3,t)*(1-ss(42.0,42.3,t));f=label(f,'partly hospices',540,1470,v,64,(219,232,134),.95);return label(f,'everyone else',540,735,ss(40.7,41.1,t)*(1-ss(42.0,42.3,t)),96,(255,255,255),1.)
    if k=='wm' and 43.0<t<46.4:return mayo(f,t)
    if k=='sh' and 60.3<t<63.95:
        f=shname(f,t)
        v=ss(62.15,62.4,t)*(1-ss(63.7,63.95,t));mm=max(0,300*(1-ss(62.3,63.55,t)));return label(f,f'{int(mm)//60}:{int(mm)%60:02d}',540,330,v,110,(255,255,255),.9)
    if k=='gA':return strip(f,t,'MTWTFSS',[30.75+.22*i for i in range(7)],1390,30.2,33.35,122)
    if k=='gB':return strip(f,t,'AMJJAS',[50.95+.26*i for i in range(6)],1390,50.4,53.55,134)
    if k=='sh':return strip(f,t,'.'*20,[64.2+.105*i for i in range(20)],600,63.9,66.35,44)
    return f
CUT2=dict(a=(54.06,54.8,84.57,84.99),b=(89.88,90.33,108.57,108.83))
def _th(A,B,u,a,b,to,z,zb,r,m,g):
    e=u**g;zz=z**e;v=z**(min(u+.03,1)**g)/zz-1;k=ss(0,.75,u);A=rad(zoom(A,a,zz,(a[0]+(to[0]-a[0])*k,a[1]+(to[1]-a[1])*k)),to,min(v*1.6,.12));y=(1-u)**2.6;B=zoom(B,b,zb**y,(b[0]+(to[0]-b[0])*y,b[1]+(to[1]-b[1])*y));r=r*math.sin(math.pi*min(max((u-.18)/.82,0),1))**1.4;return lmix(bokeh(A,r),bokeh(B,r),ss(*m,u))
def cut2(t):
    for k,(p,c,c2,q) in CUT2.items():
        if p<=t<=c or c2<=t<q:
            ta=t if t<=c else t-c2+c;tb=ta-c+c2;u=(ta-p)/(c-p+q-c2)
            if k=='a':return look(_th(get('gB',ta),get('dr',tb),u,_lampA(ta),(693,440),(693,440),4.6,1.22,18,(.55,.86),1.5))   # the one lamp that is left lights the piece in the drawer
            e=ss(0,.80,u);e=e*.5+e*e*.5;A=zoom(get('dr',ta),(301,741),1+.67*e,(301-81*e,741+134*e));y=(1-u)**2;B=zoom(get('r36',tb),(540,960),1+.06*y)
            return look(lmix(A,B,ss(.50,.92,u)))   # his young face becomes his old one, nose on nose
    return None
BR,DI=(190,850),(560,760)
def frame(t):
    x=cut2(t)
    if x is not None:return x
    i=max(q for q in range(len(S)) if S[q][1]<=t+1e-6);k,c=S[i]
    if i+1<len(S):
        n,cn=S[i+1];j=J[n]
        if j[0]!='cut' and t>=cn-j[1]:return look(wirein(thread(join(n,k,t,cn),t),t))
    if i>0:
        j=J[k]
        if j[0]!='cut' and t<c+j[2]:return look(wirein(thread(join(k,S[i-1][0],t,c),t),t))
    if 10.95<t<11.9:   # short version: the camera goes to the photo by itself, and the next sentence starts there
        e=ss(11.0,11.84,t);e=e*.35+e*e*.65;M=np.load('/tmp/w69/pre.npy');z=float(np.hypot(M[0,0],M[1,0]));zz=z**e;q=(zz-1)/(z-1)
        return look(cv2.warpAffine(get(k,t),np.float32([[zz,0,M[0,2]*q],[0,zz,M[1,2]*q]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT))
    return look(wirein(strips(get(k,t),k,t),t))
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

"""xr069 own shots. shots69.py run <id..> | still <id> <t..>   frames at 15 fps -> fr/<id>/%04d.jpg"""
from world import *
import world,sys,time
FPS=15
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
mix=lambda a,b,u:tuple(np.array(a,float)*(1-u)+np.array(b,float)*u)
im=lambda n:np.asarray(Image.open(f'/tmp/w69/{n}.png').convert('RGB'))
CUP=flat([.80,.77,.70],.22);TEA=flat([.16,.06,.02],.1)
def cup(S,x,z,ry=0):
    y=RP[1];c=(x,y,z)
    v,f,n=lathe([(.0001,.004),(.030,.004),(.055,.012),(.074,.016),(.075,.018),(.055,.0145),(.028,.008),(.0001,.008)],c,'y',64);S.add(mesh(v,f[:,::-1],v[:,:2],CUP,-n))
    v,f,n=lathe([(.022,.008),(.026,.012),(.036,.030),(.040,.055),(.0415,.070),(.0395,.070),(.037,.052),(.030,.028),(.0001,.018)],c,'y',64);S.add(mesh(v,f,v[:,:2],CUP,n))
    v,f,n=lathe([(.0001,.060),(.0384,.060)],c,'y',48);S.add(mesh(v,f,v[:,:2],TEA,n))
    a=np.linspace(-1.35,1.35,24);q=np.stack([.036+.022*np.cos(a),.040+.021*np.sin(a),0*a],1);co,si=math.cos(ry),math.sin(ry);q=np.stack([q[:,0]*co,q[:,1],q[:,0]*si],1)+np.array(c);v,f,n=tube(q,.0040,10);S.add(mesh(v,f,None,CUP,n))
def A(group,cups):
    bd=Scene.build;Scene.build=lambda s,e={}:s;_p=world.photo;world.photo=lambda S,c,w,h,img,ry=0,tilt=.16,fr=None:_p(S,(-.30,RP[1],2.80),.205,.1815,im('torn'),.10,.13,fr);S=room(group,im('torn'));world.photo=_p;Scene.build=bd
    for c in cups:cup(S,*c)
    return S.build()
SH=[(-.135,1.62,'sd',.150,.168,.13),(.125,1.62,'sg',.158,.192,-.10),(-.120,1.27,'ss',.205,.164,.08),(.130,1.27,'sf',.208,.161,-.08),(-.02,.94,'whole',.200,.177,.04)]
SY=1.27;SZ=2.90
from scipy.interpolate import PchipInterpolator as _PI
def path(K,t):
    """a hand-held path through key positions: it goes in, it stays, it comes back"""
    T_=[k[0] for k in K];e=_PI(T_,np.array([k[1] for k in K]))(min(max(t,T_[0]),T_[-1]));g=_PI(T_,np.array([k[2] for k in K]))(min(max(t,T_[0]),T_[-1]));return tuple(map(float,e)),tuple(map(float,g))
KS=[(56.9,(.06,1.37,.98),(.03,1.33,2.9)),(58.7,(.03,1.40,1.16),(.0,1.37,2.9)),(60.15,(-.10,1.66,2.02),(-.115,1.69,2.9)),(60.55,(-.07,1.63,2.02),(-.08,1.66,2.9)),(61.75,(.06,1.24,1.96),(.01,1.16,2.9)),(62.15,(.05,1.23,1.92),(.01,1.17,2.9)),(63.25,(.0,1.34,1.16),(.0,1.31,2.9)),(67.1,(.25,1.40,1.33),(.0,1.31,2.9))]
K4=[(7.0,(-.14,1.18,1.25),(.0,.93,2.8)),(8.05,(-.145,1.17,1.29),(-.01,.93,2.8)),(8.95,(-.245,1.06,1.98),(-.185,.895,2.8)),(10.15,(-.25,1.05,2.05),(-.19,.892,2.8)),(10.95,(-.21,1.13,1.55),(-.115,.91,2.8)),(11.9,(-.20,1.12,1.53),(-.10,.91,2.8)),(13.6,(-.16,1.11,1.50),(-.085,.908,2.8)),(14.9,(-.19,1.10,1.60),(-.11,.905,2.8)),(16.35,(-.245,1.06,1.98),(-.185,.895,2.8)),(17.8,(-.262,1.045,2.05),(-.20,.892,2.8))]
K32=[(97.2,(-.80,1.40,.98),(.12,1.12,2.9)),(99.5,(-.74,1.38,1.06),(.10,1.10,2.9)),(102.0,(-.56,1.28,1.38),(-.04,.99,2.85)),(103.3,(-.52,1.26,1.44),(-.06,.98,2.85))]
K37=[(109.35,(-.56,1.27,1.02),(-.04,1.09,2.85)),(110.6,(-.51,1.22,1.18),(-.08,1.03,2.84)),(112.0,(-.36,1.11,1.62),(-.155,.90,2.81)),(113.5,(-.30,1.07,1.80),(-.175,.87,2.8))]
K33=[(102.4,(.90,1.38,.98),(.05,1.10,2.85)),(104.9,(.80,1.34,1.12),(.02,1.04,2.85)),(106.3,(.46,1.24,1.40),(-.04,.96,2.8)),(107.5,(-.10,1.08,1.92),(-.17,.90,2.8)),(108.9,(-.235,.985,2.28),(-.215,.895,2.8))]
_TX={}
def face(F,k):
    """the couple's photo: 0 = his head torn out, 1 = he is there"""
    if not _TX:_TX['a'],_TX['b']=[np.asarray(im(n)).astype('f4')/255 for n in('torn','whole')]
    if id(F) not in _TX:
        P=mi.traverse(F.S.sc);sh=_TX['a'].shape;q=[x for x in P.keys() if x.endswith('.data') and tuple(getattr(P[x],'shape',()))[:2]==sh[:2]];assert len(q)==1,q;_TX[id(F)]=(P,q[0],[None])
    P,q,l=_TX[id(F)];k=round(float(k),2)
    if l[0]!=k:
        x=_TX['a']*(1-k)+_TX['b']*k;x=(x*255+.5).astype(np.uint8);P[q]=type(P[q])(x);P.update();l[0]=k
    return F
def faceon(sid,t):
    if sid=='s04':return ss(8.35,8.95,t)*(1-ss(10.25,10.75,t))+.6*ss(12.75,13.3,t)*(1-ss(14.3,14.7,t))+ss(16.1,16.6,t)*(1-ss(16.95,17.3,t))
    if sid in('s32','s32l'):return ss(101.75,102.35,t)
    if sid in('s33','s33l'):return ss(106.75,107.5,t)
    if sid=='s35':return ss(106.9,107.8,t)
    return 1. if sid=='s37' else 0.
def doorlight(p,t):
    """someone opens the door behind us and comes in: warm light and a man's shadow on the wall (point light in the corridor)"""
    D=(.55,1.45,-1.6);k=(3.05-D[2])/dr.maximum(p.z-D[2],.05);x=D[0]+(p.x-D[0])*k;y=D[1]+(p.y-D[1])*k
    e=lambda a,b,q:dr.square(dr.clip((q-a)/(b-a),0,1))*(3-2*dr.clip((q-a)/(b-a),0,1))
    o=ss(102.85,103.75,t);xr=.62;xl=xr-1.35*o;lit=e(xl-.03,xl+.03,x)*(1-e(xr-.04,xr+.04,x))*(1-e(1.98,2.06,y))
    xc=.86-.80*ss(103.25,105.2,t);by=.012*math.sin((t-103)*7)
    head=dr.sqrt(dr.square((x-xc)/(.098-.018*dr.clip((1.62+by-y)/.12,0,1)))+dr.square((y-1.605-by)/.128));ear=dr.sqrt(dr.square((dr.abs(x-xc)-.088)/.013)+dr.square((y-1.595-by)/.026));head=dr.minimum(head,ear);neck=dr.maximum(dr.abs(x-xc)/(.062+.5*dr.square(dr.clip(1.47+by-y,0,.2))*4),dr.abs(y-1.43-by)/.12);v=dr.clip((1.445+by-y)/.24,0,1);sw=.245*dr.sqrt(dr.sqrt(dr.maximum(1-dr.square(dr.square(1-v)),0))*dr.sqrt(v));body=dr.select(y<1.445+by,dr.abs(x-xc)/dr.maximum(sw,.01),9.)
    m=dr.minimum(dr.minimum(head,neck),body);return .02+o*lit*(.10+.90*e(.93,1.10,m))
def C(group):
    S=Scene();Zb=3.05;S.add(quad((0,1.6,Zb),(-2,0,0),(0,1.2,0),pbr('beige_wall_001',.6,tint=(.62,.66,.60))));wd=pbr('oak_veneer_01',1.1,rough=.34,tint=(.72,.50,.33))
    for y in(1.62,1.27,.94,.60,1.98):smoothbox(S,(-1.05,y-.026,2.76),(1.05,y,3.05),.006,wd,1.3)
    for x,y,p,w,h,r in SH:photo(S,(x,y,SZ-.02),w,h,im(p),r,.13)
    S.put('book_encyclopedia_set_01',(-.72,1.62,2.95),0,.9);S.put('book_encyclopedia_set_01',(.17,.94,2.95),0,.85);S.put('book_encyclopedia_set_01',(-.30,1.98,2.95),0,.9)
    if group=='amb':S.add(quad((-1.7,1.9,.5),(.5,0,.6),(0,.8,0),em=(6.5,9.0,13.5)))
    else:S.add(quad((.25,1.75,.55),(.45,0,0),(0,.45,0),em=(25,16.5,8.6)))
    return S.build()
import json as _js;_FW=_js.load(open('/tmp/w69/fw.json'));_w=np.random.default_rng(21);WP=[(0.,1.45,.205,.1815,'torn',0.)]
for _c in range(-4,5): # a wall of families
    for _r in range(-5,6):
        _x=_c*.262+(.131 if _r%2 else 0);_y=1.5455+_r*.245
        if abs(_x)<.20 and abs(_y-1.5455)<.15:continue
        _nb={_FW[int(q[4][2:])] for q in WP if q[4]!='torn' and np.hypot(q[0]-_x,q[1]+q[3]/2-_y)<.40};_us=[int(q[4][2:]) for q in WP if q[4]!='torn'];_op=[q for q in range(len(_FW)) if _FW[q] not in _nb] or list(range(len(_FW)));_nr={int(q[4][2:]) for q in WP if q[4]!='torn' and np.hypot(q[0]-_x,q[1]+q[3]/2-_y)<.80};_op=[q for q in _op if q not in _nr] or _op;_mn=min(_us.count(q) for q in _op);_op=[q for q in _op if _us.count(q)==_mn];_q=int(_op[int(_w.integers(0,len(_op)))]);_im=cv2.imread(f'/tmp/w69/fw{_q}.png').shape;_h=.190*_w.uniform(.88,1.08);_wd=_h*_im[1]/_im[0]
        if _wd>.208:_h*=.208/_wd;_wd=.208
        WP.append((_x+_w.uniform(-.012,.012),_y-_h/2+_w.uniform(-.012,.012),_wd,_h,f'fw{_q}',float(_w.uniform(-.035,.035))))
WO=[0]+[float(np.clip(1-np.hypot(p[0]/1.0,(p[1]+.09-1.55)/1.25)+_w.uniform(-.15,.15),0,1)) for p in WP[1:]]
KF=[(16.9,(-.03,1.56,2.27),(-.005,1.545,3.03)),(17.45,(-.02,1.56,2.20),(-.005,1.545,3.03)),(19.0,(.06,1.60,.95),(.0,1.56,3.03)),(20.9,(.10,1.62,.62),(.0,1.56,3.03))]
KM=[(42.3,(-.55,1.18,1.72),(-.42,1.24,3.03)),(43.1,(-.50,1.22,1.70),(-.38,1.28,3.03)),(46.0,(.42,1.80,1.62),(.36,1.78,3.03)),(47.1,(.50,1.86,1.40),(.44,1.84,3.03))]
def _route():
    c=[(-.55,1.12),(-.30,1.33),(-.42,1.60),(-.13,1.75),(.10,1.55),(.16,1.30),(.40,1.52),(.30,1.78),(.55,1.92),(.42,2.10)];o=[]
    for x,y in c:
        i=min((i for i in range(len(WP)) if i not in o),key=lambda i:np.hypot(WP[i][0]-x,WP[i][1]+WP[i][3]/2-y));o.append(i)
    return o
WR=_route();WT={i:43.05+3.2*k/(len(WR)-1) for k,i in enumerate(WR)}
def Wl(group):
    S=Scene();Zb=3.05;S.add(quad((0,1.55,Zb),(-2.4,0,0),(0,1.9,0),pbr('beige_wall_001',.6,tint=(.60,.64,.58))))
    for n_,(x,y,w,h,k,a) in enumerate(WP):photo(S,(x,y,Zb-.022),w,h,im(k),0.,0.,flat([.50,.33,.14],.35,metal=1) if n_%3 else flat([.10,.075,.05],.3))
    if group=='amb':S.add(quad((-1.9,2.3,.6),(.7,0,.9),(0,.9,0),em=(5.0,7.2,11)))
    else:S.add(quad((.35,2.6,.4),(.6,0,0),(0,.35,-.35),em=(17,11.2,5.9)))
    return S.build()
KD=[(83.8,(.02,.52,-.40),(.0,.03,-.06)),(85.2,(.02,.46,-.33),(.0,.02,.0)),(87.4,(.0,.335,-.085),(.02,.0,.135)),(89.0,(.0,.345,-.12),(.02,.0,.12)),(91.0,(.01,.36,-.16),(.02,.0,.10))]
def Dr(group):
    """the drawer under the radio: old prints near the front, and far back the piece that was torn out"""
    S=Scene();wd=pbr('oak_veneer_01',1.4,rough=.42,tint=(.62,.43,.28));fr=pbr('oak_veneer_01',1.1,rough=.34,tint=(.72,.50,.33));X=.235;Z0,Z1=-.17,.27
    S.add(quad((0,0,(Z0+Z1)/2),(X,0,0),(0,0,-(Z1-Z0)/2),wd))
    smoothbox(S,(-X-.014,0,Z0),(-X,.105,Z1),.003,wd,1.3);smoothbox(S,(X,0,Z0),(X+.014,.105,Z1),.003,wd,1.3);smoothbox(S,(-X-.014,0,Z1),(X+.014,.105,Z1+.014),.003,wd,1.3);smoothbox(S,(-X-.03,-.02,Z0-.022),(X+.03,.128,Z0),.004,fr,1.3)
    smoothbox(S,(-.013,.040,Z0-.044),(.013,.064,Z0-.022),.004,flat([.075,.045,.028],.45),1.3);S.add(quad((0,-.5,-.3),(2,0,0),(0,0,-2),flat([.10,.075,.06],.8)))
    def pr(k,cx,cz,w,a,y):
        i=im(k);h=w*i.shape[0]/i.shape[1];c,s_=math.cos(a),math.sin(a);n=14;u=np.linspace(-.5,.5,n);U,V=np.meshgrid(u,u)
        for bb,tex,dy in((.006,flat([.80,.77,.70],.8),0.),(0.,two({'type':'diffuse','reflectance':bmp(i)}),.0006)):
            x=U.ravel()*(w+2*bb);z=-V.ravel()*(h+2*bb);yy=y+dy+.010*(np.abs(U.ravel())*2)**3+.006*(np.abs(V.ravel())*2)**4;P=np.stack([cx+x*c-z*s_,yy,cz+x*s_+z*c],1);j=np.arange(n-1)[:,None]*n+np.arange(n-1)[None];j=j.ravel();F=np.r_[np.stack([j,j+1,j+n],1),np.stack([j+1,j+n+1,j+n],1)];S.add(mesh(P,F,np.stack([U.ravel()+.5,V.ravel()+.5],1),two(tex) if bb else tex))
    pr('p2',-.135,-.085,.105,.30,.003);pr('p3',.10,-.10,.15,-.22,.003);pr('p4',-.02,-.055,.135,.10,.009);pr('p1',-.12,.045,.13,-.42,.003)
    C_=np.load('/tmp/w69/piece.npy');i=im('piece');w=.108;h=w*i.shape[0]/i.shape[1]*1.42;a=-.10;c,s_=math.cos(a),math.sin(a);m=C_.mean(0);nr=9
    Q=np.concatenate([m+(C_-m)*q/nr for q in range(nr+1)]);x=(Q[:,0]-.5)*w;z=-(Q[:,1]-.5)*h;d=np.hypot(x,z)/(w*.55);yy=.0085+.0045*np.clip(d,0,1.3)**2.2+.004*np.sin(x*60);P=np.stack([.035+x*c-z*s_,yy,.168+x*s_+z*c],1);N=len(C_);F=[]
    for q in range(nr):
        k0=np.arange(N);k1=(k0+1)%N;F+=[np.stack([q*N+k0,(q+1)*N+k0,(q+1)*N+k1],1),np.stack([q*N+k0,(q+1)*N+k1,q*N+k1],1)]
    S.add(mesh(P,np.concatenate(F),Q,two({'type':'diffuse','reflectance':bmp(i)})))
    if group=='amb':S.add(quad((-.9,.9,.2),(0,0,-.5),(.25,.35,0),em=(3.2,4.6,7.2)))
    else:S.add(quad((.25,1.0,-.75),(.22,0,0),(0,.14,.17),em=(26,17,8.6)))
    return S.build()
def XR():
    S=Scene();radio_in(S);return S.build()
MINT=np.array([.525,.91,.86])
_S={}
def F_(key,mk,**k):
    if key not in _S:_S[key]=Film(mk(),1080,1920,div=2,spp=5,hs=4,warm=8,amin=.10,**k)
    return _S[key]
XC=lambda i:SH[i][0]
def lampA(t,sid):
    if sid=='s04':u=ss(7.55,8.95,t)*(1-ss(10.2,10.95,t))+(.24+.05*math.sin(t*9)+.03*math.sin(t*23))*ss(12.0,12.7,t)*(1-ss(14.3,14.85,t))+.95*ss(15.6,16.3,t)*(1-ss(16.9,17.35,t));return u,max(.055,u)
    if sid=='s32':return 0,max(.055,ss(101.55,102.1,t))
    if sid=='s33':return 0,max(.055,.9*ss(106.0,107.0,t))
    if sid in('s32l','s33l'):return 1.,0
    if sid=='h07':u=.30+.70*ss(20.5,22.6,t);return u,max(.055,u*.4)
    if sid=='s35':u=ss(105.9,107.9,t)*.85;return u,max(.055,u)
    return 0,.055
def frame(sid,t):
    a,b=T[sid];u=(t-a)/(b-a)
    if sid in('s32','s33','s32l','s33l'): # two layers: the moonlit room, and what the lamp adds. The door and the visitor's shadow come later, 60 times a second
        cam=(*path(K32 if sid[:3]=='s32' else K33,t),46);cups=((-.13,2.64,.6),);f=face(F_('v'+sid[-1]+sid[:3],lambda:A('lamp' if sid[-1]=='l' else 'moon',cups)),faceon(sid,t));ev=2 if (sid[:3]=='s33' and t>105.4) else 4
        if sid[-1]=='l':return tone(f(cam,every=ev)*.62,1.12)
        L,k=lampA(t,sid);return tone(bloom(f(cam,every=ev,extra=lambda si,al,ok:dialglow(si,al,ok,k*1.15))*1.0,.05),1.12)
    if sid in('wf','wm'):
        if sid=='wf':
            cam=(*path(KF,t),46);on=[1-ss(18.75+.95*WO[i],19.15+.95*WO[i],t)*(0 if i==0 else 1) for i in range(len(WP))];amb=.55
        else:
            cam=(*path(KM,t),46);on=[ss(WT[i]-.05,WT[i]+.35,t) if i in WT else .0 for i in range(len(WP))];amb=.95
        g=lambda p:.05+sum(dr.exp(-dr.square((p.x-WP[i][0])/(.62*WP[i][2]+.02))-dr.square((p.y-WP[i][1]-WP[i][3]/2)/(.62*WP[i][3]+.02)))*on[i] for i in range(len(WP)) if on[i]>.004)
        return tone(bloom(F_('wa',lambda:Wl('amb'))(cam,every=2)*amb+F_('wl',lambda:Wl('lamp'))(cam,gain=g,every=2)*(1.05 if sid=='wf' else 1.5),.05),1.1)
    if sid=='dr':
        cam=(*path(KD,t),44);yf=-.18+.50*ss(84.6,87.2,t)-.225*ss(87.75,89.2,t)
        g=lambda p:.02+1.0/(1+dr.exp((p.z+.12*p.x-yf)/.013))
        return tone(bloom(F_('da',lambda:Dr('amb'))(cam)*.42+F_('dl',lambda:Dr('lamp'))(cam,gain=g)*1.0,.05),1.1)
    if sid in('s04','s34','s35','s37','s25','h07'):
        cam={'s04':(*path(K4,t),46),
             's34':(mix((.98,1.36,.95),(.92,1.34,1.05),u),(.04,.93,2.8),46),'s35':(mix((.36,1.26,1.22),(.10,1.16,1.50),u),mix((.0,.93,2.8),(-.07,.91,2.8),u),46),
             's37':(*path(K37,t),44),'s25':D1(t),'h07':(mix((-.10,1.12,1.42),(.47,1.075,2.33),u**1.5*(1.6-.6*u)),mix((.10,.92,2.8),(.52,1.050,2.83),ss(0,.62,u)),44)}[sid]
        cups={'s04':((-.13,2.64,.6),),'s34':((-.13,2.64,.6),),'s35':((-.13,2.64,.6),),'s37':((-.255,2.61,.6),(-.075,2.60,2.5)),'s25':(),'h07':((-.13,2.64,.6),)}[sid]
        L,k=lampA(t,sid);fo=faceon(sid,t);m=face(F_('m'+sid,lambda:A('moon',cups)),fo)(cam,every=1 if sid=='h07' else 2 if sid=='s04' and t>8 else 4,extra=lambda si,al,ok:dialglow(si,al,ok,k*1.15))
        if sid=='s37':c=m*np.array([2.5,2.05,1.5])*1.6
        else:
            c=m*{'s04':.95,'s34':1.05,'s35':.85,'s25':1.05,'h07':.9}[sid]
            if L>.001 or sid in('s04','s35','h07'):c=c+face(F_('l'+sid,lambda:A('lamp',cups)),fo)(cam,every=1 if sid=='h07' else 2 if sid=='s04' and t>8 else 4)*L*.62
        return tone(bloom(c,.07),1.12)
    if sid=='sh': # one long look at her shelf: named one by one, five minutes, then the months go by as one band of sun
        e1=ss(57.2,62.6,t);e2=ss(62.2,67.0,t);cam=(*path(KS,t),39);v=ss(63.55,64.25,t)
        on=[ss(q-.10,q+.38,t)*(1-v) for q in(60.37,60.71,60.94,61.30,61.52)];xb=-.75+1.55*(t-64.0)/2.75
        g=lambda p:.045+sum(dr.exp(-dr.square((p.x-SH[i][0])/.12)-dr.square((p.y-SH[i][1]-.09)/.13))*on[i] for i in range(5))*1.2+1.6*v*dr.exp(-dr.square((p.x-xb+(p.y-SY)*.45)/.17))
        return tone(bloom(F_('ash',lambda:C('amb'))(cam,every=2 if 58.6<t<63.4 else 4)*(.80+.35*v)+F_('wsh',lambda:C('lamp'))(cam,gain=g,every=2 if 58.6<t<63.4 else 4)*(np.array([1.,1.,1.])+v*np.array([.15,.08,0])),.05),1.08)
    if sid in('s19','s21','s29'):
        cam={'s19':(mix((.03,1.34,1.02),(.0,1.32,1.22),u),mix((.03,1.33,2.9),(.0,1.30,2.9),u),38),
             's21':(mix((.42,1.44,1.25),(.24,1.40,1.32),u),mix((.03,1.32,2.9),(.0,1.32,2.9),u),40),
             's29':(mix((-.22,1.02,1.30),(-.12,1.24,1.42),u),mix((.0,1.17,2.9),(.05,1.44,2.9),u),38)}[sid]
        if sid=='s19':
            on=[ss(q-.10,q+.38,t) for q in(60.37,60.71,60.94,61.30,61.52)]
            g=lambda p:.045+sum(dr.exp(-dr.square((p.x-SH[i][0])/.12)-dr.square((p.y-SH[i][1]-.09)/.13))*on[i] for i in range(5))*1.2
        elif sid=='s21':
            xb=-.62+1.24*(t-a+.1)/(b-a);g=lambda p:.16+1.5*dr.exp(-dr.square((p.x-xb+(p.y-SY)*.45)/.17))
        else:
            yl=.80+.93*ss(a+.05,89.35,t);dm=1-.25*ss(89.4,90.4,t);g=lambda p:(.03+1.15/(1+dr.exp((p.y+(p.x)*.9-yl-.03)/.022)))*dm
        m=F_('a'+sid,lambda:C('amb'))(cam);l=F_('w'+sid,lambda:C('lamp'))(cam,gain=g)
        return tone(bloom(m*({'s19':1.15,'s29':.5}.get(sid,1.0))+l*(np.array([1.15,1.08,1.0]) if sid=='s21' else 1.),.05),1.05)
    if sid in('x26','x27','x30'):
        S=_S.setdefault('XR',None) or XR();_S['XR']=S;cam={'x26':D1,'x27':D2,'x30':D3}[sid](t)
        c=xray(S,cam,1080,1920,4,int(t*100),layers=16,pw=2.4,base=.010,fade=.35);b_=~np.isfinite(c);c=np.where(b_,cv2.medianBlur(np.nan_to_num(c,nan=0,posinf=0,neginf=0).astype('f4'),5),c);c=c*(.72 if sid=='x30' else 1.05)
        g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(c,1.5),(270,480),interpolation=cv2.INTER_AREA),(0,0),6),(1080,1920));d=c*.85+g*.35
        o=d[...,None]*MINT+np.maximum(d-.75,0)[...,None]*.7;yy=np.linspace(0,1,1920)[:,None,None];bg=np.array([.010,.022,.030])*(1.25-abs(yy-.45));return np.clip(1-np.exp(-(o*1.25+bg)),0,1)**(1/1.55)
def D1(t):e=ss(76.35,82.2,t)*.6+.4*(t-76.35)/5.5;return (mix((.13,1.10,1.18),(.03,.96,1.52),e),mix((.05,.90,2.8),(.05,.888,2.8),e),40)
def D2(t):u=(t-81.55)/2.75;return (mix((.30,1.02,2.20),(-.18,.95,2.24),u),mix((.12,.84,2.80),(-.02,.85,2.80),u),44)
def D3(t):u=ss(90.1,94.8,t);J=np.array([-.0426,.789,2.822]);return (mix(tuple(J+np.array([-.125,.085,-.265])),tuple(J+np.array([-.070,.050,-.185])),u),mix(tuple(J+np.array([.004,.004,0])),tuple(J),u),42)
FD=dict(s32=7.5,s32l=7.5,s33=10,s33l=10,dr=10)
T=dict(s32=(97.2,103.2),s32l=(97.2,103.2),s33=(102.45,108.9),s33l=(102.45,108.9),wf=(16.95,20.85),wm=(42.4,47.0),dr=(83.9,90.95),h07=(20.1,23.6),sh=(56.9,67.1),s04=(7.02,17.75),s34=(102.85,105.35),s35=(105.35,108.6),s37=(109.35,113.5),s25=(76.35,79.6),s19=(57.2,62.35),s21=(64.13,66.8),s29=(87.75,90.6),x26=(78.3,81.65),x27=(81.55,84.4),x30=(90.1,94.9))
if __name__=='__main__':
    T0=time.time()
    if sys.argv[1]=='fix':
        k=sys.argv[2];a=T[k][0]
        for i in map(int,sys.argv[3].split(',')):cv2.imwrite(f'fr/{k}/{i:04d}.jpg',(frame(k,a+i/FPS)*255).astype(np.uint8)[...,::-1],[1,96])
    elif sys.argv[1]=='still':
        o=[]
        for t in map(float,sys.argv[3:]):o.append(cv2.resize((frame(sys.argv[2],t)*255).astype(np.uint8)[...,::-1],(540,960),interpolation=cv2.INTER_AREA));print(t,time.time()-T0,flush=True)
        cv2.imwrite(f'st_{sys.argv[2]}.jpg',np.hstack(o))
    else:
        for k in sys.argv[2:]:
            _S.clear();_TX.clear();a,b=T[k];os.makedirs(f'fr/{k}',exist_ok=True);fp=FD.get(k,FPS);n=int(round((b-a)*fp))+1
            if len(os.listdir(f'fr/{k}'))>=n:continue
            for i in range(n):
                p=f'fr/{k}/{i:04d}.jpg'
                if os.path.exists(p) and os.path.getsize(p)>9000 and os.path.exists(f'fr/{k}/{i+1:04d}.jpg'):continue
                cv2.imwrite(p,(frame(k,a+i/fp)*255).astype(np.uint8)[...,::-1],[1,96])
                if i%10==0:print(k,i,n,round(time.time()-T0),flush=True)

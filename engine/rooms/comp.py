"""xr065: every shot, frame by frame, tied to the words. /opt/rt/bin/python comp.py [shot ids] [--still t]   ->  cut/<id>.mp4"""
import sys,os,json,re,math,subprocess,random
from looks import *
FPS=60;ROOT='/home/claude/storiesxray-publish';ID='xr065-deja-vu-layout'
SC=json.load(open(f'{ROOT}/videos/{ID}/script.json'))['sentences']
def timing():
    p=f'{ROOT}/out/{ID}/timing.json';o=[]
    if os.path.exists(p):
        t=json.load(open(p))
        for s in t['sentences']:o.append((s['words'][0]['s'],s['words'][-1].get('e',s['words'][-1]['s']+.3),[(re.sub(r'[^a-z0-9éà\']','',(w.get('w') or '').lower()),w['s']) for w in s['words']]))
        o.insert(6,(o[6][0],o[6][0],[]));return o,t['total']   # sentence 6 was dropped: numbers stay as in script.json
    t=0
    for x in SC:
        w=re.sub(r'\[.*?\]','',x[0]).split();d=len(w)/2.6+.2;o.append((t,t+d,[(re.sub(r"[^a-z0-9éà']",'',q.lower()),t+d*i/len(w)) for i,q in enumerate(w)]));t+=d+x[1]
    return o,t
TM,TOTAL=timing()
def w(i,k,n=0):
    c=[s for q,s in TM[i][2] if q==k];assert c,(i,k,TM[i][2]);return c[n]
S=lambda i:TM[i][0]-.12 if i else 0.
c_=lambda i,k,n=0:w(i,k,n)-.10
CUTS=[('s01',0),('s02',S(1)),('s03',S(2)),('s04',S(3)),('s05',S(4)),('s06',S(5)),('s08',S(7)),('s08b',c_(7,'people')),('s09',c_(7,'a')),('s10',S(8)),('s11',c_(8,'stepped')),('s12',S(9)),('s13',S(10)),('s14',S(11)),('s15',c_(11,'different')),('s16',S(12)),('s17a',S(13)),('s17',c_(13,'remember')),('s18',c_(13,'but')),('s19a',S(14)),('s19',c_(14,'27')-.25),('s20',S(15)),('s21',S(16)),('s22',c_(16,'the',2)),('s23',S(17)),('s24',S(18)),('s25',S(19)),('s26',c_(19,'people')),('s27',c_(19,'then')),('s28',S(20)),('s29a',S(21)),('s29',c_(21,'about')),('s30',S(22)),('s31',S(23)),('s32',S(24)),('s33',S(25)),('s34',c_(25,'this')),('s35',S(26)),('s36',S(27)),('s37',c_(27,'this')),('s38',S(28)),('s39',c_(28,'ask',1))]
CUTS=[(a,round(b*30)/30) for a,b in CUTS];END=dict((a,CUTS[i+1][1] if i+1<len(CUTS) else TOTAL) for i,(a,b) in enumerate(CUTS));BEG=dict(CUTS)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a+1e-9),0),1))
sys.path.insert(0,ROOT+'/engine/flesh');import smooth
_im={};_fl={}
def img_(p):
    if p not in _im:
        if len(_im)>5:_im.pop(next(iter(_im)))
        _im[p]=cv2.imread(p)
    return _im[p]
def mid(a,b,u,key):
    if key not in _fl:
        if len(_fl)>3:_fl.pop(next(iter(_fl)))
        _fl[key]=smooth.flows(a,b)
    return smooth.between(a,b,u,_fl[key])
def pick(P,i):
    """picture at a fractional place in a list of files: real in-between, not a repeat"""
    i=min(max(i,0),len(P)-1);j=int(i+1e-6);u=i-j
    return img_(P[j]) if u<.04 or j+1>=len(P) else mid(img_(P[j]),img_(P[j+1]),u,(P[j],))
_ls={}
def files(n):
    if n not in _ls:_ls[n]=[f'fr/{n}/{q}' for q in sorted(os.listdir(f'fr/{n}'))]
    return _ls[n]
def fr(n,i):return pick(files(n),i).astype('f4')
def at(n,k):  # by absolute frame number
    P=files(n);return pick(P,k-int(os.path.basename(P[0])[:4])).astype('f4')
_v={}
def rv(k,g=False):
    q=k+('_m' if g else '')
    if q not in _v:
        if len(_v)>3:_v.clear()
        _v[q]=rd(f'real/{k}_m.mkv' if g else f'real/{k}.mp4',g)
    return _v[q]
def rf(k,i):  # i counts 30ths of a second; the takes are real 60
    v=rv(k);i=min(max(i*2,0),len(v)-1);j=int(i+1e-6);u=i-j
    return v[j] if u<.06 or j+1>=len(v) else v[j+1] if u>.94 else mid(v[j],v[j+1],u,(k,j))
def mk(k,i):
    v=rv(k,True);i=min(max(i*2,0),len(v)-1);j=int(i);u=i-j;m=v[j].astype('f4')*(1-u)+v[min(j+1,len(v)-1)]*u;return cv2.resize(m,(W,H))/255
YY,XX=np.mgrid[0:H,0:W].astype('f4')
DARK=np.dstack([np.full((H,W),v,'f4') for v in(20,14,9)])*(1.25-.75*np.clip(np.hypot((XX-540)/1000,(YY-900)/1300),0,1))[...,None]
def scanline(img,y,a=1.,horiz=True):
    """the mint line of the channel"""
    d=np.abs((YY if horiz else XX)-y);return img+ramp((np.exp(-(d/2.6)**2)*1.35+np.exp(-d/26)*.42)*a)
def push(img,k,cx=540,cy=820):
    return cv2.warpAffine(img,np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# ---- X-ray passes, made when needed
_x={}
def X():
    import xr;return xr
def skel(*a):
    if a not in _x:
        if len(_x)>8:_x.clear()
        _x[a]=X().skel(*a)
    return _x[a]
def xpass(a,cam,k=1.,spp=3,**kw):
    m=X();c=sum(m.xray(skel(*a),cam,W,H,1,seed=j,layers=12,**kw) for j in range(spp))*(k/spp);g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(c,1.5),(270,480),interpolation=cv2.INTER_AREA),(0,0),5),(W,H));return c*.95+g*.55
soft=lambda v:.98*(1-np.exp(-v*1.05))
def pj(cam,P):
    from lib import proj
    x,y,z=proj(cam,np.asarray(P,float).reshape(-1,3),W,H);return np.stack([x,y],1),z
def poly(P,v,closed=True,r=3):
    """anti-aliased light line, density layer"""
    c=np.zeros((H,W),np.uint8);cv2.polylines(c,[np.round(np.asarray(P)*16).astype(np.int32)],closed,255,r,cv2.LINE_AA,4);c=c.astype('f4')/255;return (c+cv2.GaussianBlur(c,(0,0),10)*1.6)*v
def rect_units(cam,y=.02,grow=1.):
    from rooms import UN
    o=[]
    for x,z,a in UN:hx,hz=(.42,.93) if abs(x)>1 else (.93,.42);o.append(pj(cam,[(x-hx,y,z-hz),(x+hx,y,z-hz),(x+hx,y,z+hz),(x-hx,y,z+hz)])[0])
    return o
def partial(P,u):
    P=np.vstack([P,P[:1]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=np.linspace(0,L[-1]*u,60);return np.stack([np.interp(n,L,P[:,0]),np.interp(n,L,P[:,1])],1)
def plan(sz,lay=None):
    """little floor plan: five places in a room (density)"""
    a=np.zeros((int(sz*1.9),sz),np.uint8);h,w_=a.shape;R_=lambda x0,y0,x1,y1,t:cv2.rectangle(a,(int(x0*w_),int(y0*h)),(int(x1*w_),int(y1*h)),255,t,cv2.LINE_AA);R_(.05,.03,.95,.97,max(2,sz//50))
    for q in(lay or [(.10,.58,.28,.80),(.10,.28,.28,.50),(.72,.58,.90,.80),(.72,.28,.90,.50),(.30,.07,.70,.16)]):R_(*q,max(2,sz//34))
    return a.astype('f4')/255
def paste(v,p,x,y,k=1.):
    h,w_=p.shape;x,y=int(x-w_/2),int(y-h/2);x0,y0,x1,y1=max(x,0),max(y,0),min(x+w_,W),min(y+h,H)
    if x1>x0 and y1>y0:v[y0:y1,x0:x1]+=p[y0-y:y1-y,x0-x:x1-x]*k
    return v
def twin(k,i,lag,A,amt,behind=True):
    """his X-ray, `lag` frames ahead of him, placed by the 2x3 matrix A"""
    f=rf(k,i).astype('f4');m=mk(k,i);A=np.float32(A);g=cv2.warpAffine(ghost(rf(k,i+lag),mk(k,i+lag)),A,(W,H));mg=cv2.warpAffine(mk(k,i+lag),A,(W,H));o=(1-m)[...,None] if behind else 1
    return f*(1-.42*amt*mg[...,None]*o)+g*amt*.92*o
def scaleat(s,dx,cx=540,cy=1920):return [[s,0,cx*(1-s)+dx],[0,s,cy*(1-s)]]
# ---- the shots. t seconds inside the shot, D its length, e(abs time) -> time inside the shot
def s01(t,D,e):return push(twin('s01',9+t*30,10,scaleat(.95,285),1),1+.03*t/D)
def s02(t,D,e):return rf('s02',2+t*30).astype('f4')
def s03(t,D,e):  # the turn of the head lands on KNOW
    return push(rf('s03',t*30+max(0,round((1.30-e(w(2,'know')))*30))).astype('f4'),1.02+.02*t/D)
def s04(t,D,e):
    f=rf('s04',t*30).astype('f4');a=ss(e(w(3,'place')),e(w(3,'feels'))+.5,t);import old
    return f if a<=0 else f*(1-.18*a)+ramp(old.layer(t))*a
def s05(t,D,e):
    a=ss(.25,.9,t);n=e(w(4,'next'));lag=int(16*a);return twin('s05',t*30*.80,lag,scaleat(1.0,35+185*ss(.3,max(n,1.2),t)),a,True)
def s06(t,D,e):
    b=e(w(5,'scientists'));u=ss(b-.1,b+1.5,t);x=X();cam=(tuple(np.array((0,.75,-5.4))+np.array((0,.80,5.3))*(.35*t/D+.65*ss(0,D,t))),(0,1.1,5),62)
    g=.30+.70*ss(0,1.0,t);v=xpass(('E','grid'),cam,1.25,clip=lambda p:(p.y<.03+2.9*u)&((p.x*p.x+(p.z-3)*(p.z-3))<(1+13*g)**2),fade=.05);return DARK+ramp(v)
def s07(t,D,e):return rf('s07',t*30+4).astype('f4')
def lens(f,k,col):
    """light on the face of the headset (pale grey plate)"""
    g=cv2.cvtColor(np.clip(f,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV);m=((g[...,1]<70)&(g[...,2]>58)&(YY<1150)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15))));
    if n<2:return f
    m=(lb==1+np.argmax(st[1:,4])).astype('f4');s=cv2.GaussianBlur(m,(0,0),5)[...,None];gl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480)),(0,0),22),(W,H))[...,None]
    c=caus(XX/210,YY/210,0)[...,None] if False else 1;return f*(1-.35*k*s)+np.array(col,'f4')*(s*.62*c+gl*.30)*k
def s08(t,D,e):return lift(rf('s08',t*30).astype('f4'))
def lift(f,k=1.35,g=.80):return 255*np.power(np.clip(f/255.,0,1),g)*min(k,1.12)
def s08b(t,D,e):return lift(rf('s08b',t*30).astype('f4'))
def s17a(t,D,e):return lift(rf('s17a',t*30).astype('f4'))
def s29a(t,D,e):
    a=ss(.1,.7,t);return push(twin('s29a',t*30,12,scaleat(.96,-290),a),1.02+.03*t/D)
def s19a(t,D,e):
    f=rf('s19a',t*30).astype('f4')*1.1;a=ss(.15,.7,t);b=ss(e(w(14,'layout')),e(w(14,'layout'))+.5,t);v=np.zeros((H,W),'f4');p=plan(230);d=0
    paste(v,p,850,430,a);paste(v,p,850,900,ss(.45,1.0,t));v*=(1+.35*b*math.sin(min(max(t-e(w(14,'layout')),0)*4,math.pi)));return f*(1-.55*a*np.clip((XX-600)/200,0,1)[...,None])+ramp(v+cv2.GaussianBlur(v,(0,0),9)*.8)
def s09(t,D,e):return at('A_K1',min((t*30),114))
def s10(t,D,e):
    f=rf('s10',t*30).astype('f4')*1.15;b=1-ss(.05*D,.42*D,t);a=ss(.55*D,.92*D,t);return lens(lens(f,b,(235,150,40)),a,(120,185,235))
def s11(t,D,e):return at('B_K1',min((t*30),131))
def s12(t,D,e):
    i=t*30;a,b=fr('A_K2',i),fr('B_K2',i);return np.vstack([a,b])
KT=lambda t:min((t*30),83)/101.
def s13(t,D,e):
    from shots import K3
    x0=e(w(10,'strip'));x1=e(w(10,'down'))+.45;L=-20+1960*ss(x0,x1,t)**1.05;b=at('B_K3',min((t*30),83))
    if L<0:return b
    v=soft(xpass(('B','all'),K3(min((t*30),83)/101.),1.15,clip=lambda p:p.y<2.85));m=(YY<L)[...,None];return scanline(np.where(m,DARK+ramp(v),b),L,1-ss(1900,1935,L))
def X2(u):
    from shots import mix,ez
    q=ez(min(max(u,0),1));return (mix((-.1,1.75,.0),(.0,8.2,-1.9),q),mix((0,.7,5.6),(0,.2,4.9),q),74-14*q)
def s14(t,D,e):
    from shots import K3
    d13=END['s13']-BEG['s13'];cam=X2(ss(0,D*.92,t)) if True else 0;c0=K3(KT(d13));k=ss(0,.9,t);cam=(tuple(np.array(c0[0])*(1-k)+np.array(cam[0])*k),tuple(np.array(c0[1])*(1-k)+np.array(cam[1])*k),c0[2]*(1-k)+cam[2]*k)
    c=ss(e(w(11,'couch'))-.1,e(w(11,'couch'))+.3,t);v=soft(xpass(('B','room'),cam,.55,clip=lambda p:p.y<2.85)+xpass(('B','units'),cam,.9+.55*c));t0=.05;t1=e(w(11,'tank'))+.45;wh=np.zeros((H,W),'f4')
    for j,i in enumerate((0,2,1,3,4)):
        a=t0+(t1-t0-.42)*j/4;q=min(max((t-a)/.42,0),1)
        if t<a:continue
        dy=2.6*(1-q)**2.2;cc=((cam[0][0],cam[0][1]-dy,cam[0][2]),(cam[1][0],cam[1][1]-dy,cam[1][2]),cam[2]);wh+=X().xray(skel('T',i),cc,W,H,2,layers=9)*ss(0,.35,q)*(1+1.2*math.exp(-max(t-a-.42,0)*7)*(q>=1))
    wh=wh+cv2.GaussianBlur(wh,(0,0),9)*.6;return DARK+ramp(v)+np.array([255,250,240],'f4')*np.clip(1-np.exp(-wh*.8),0,.92)[...,None]
def s15(t,D,e):
    from shots import TOP
    N=95;i=min((t*30),N);cam=TOP(i/N);a,b=at('A_TOP',i),at('B_TOP',i);sm=e(w(11,'same'));L=-30+1990*ss(.25,1.15,t);img=np.where((YY<L)[...,None],b,a)
    L2=-30+1990*ss(sm+.55,sm+1.25,t);img=np.where((YY<L2)[...,None],a,img)
    for q in(L,L2):
        if 0<q<1930:img=scanline(img,q)
    u=ss(sm-.05,sm+.5,t)
    if u>0:
        v=sum(poly(partial(P,u),1.,False,5) for P in rect_units(cam));img=img*(1-.25*u)+ramp(v*1.2)
    return img
def s16(t,D,e):
    from shots import mix
    u=t/D;cam=(mix((-.5,1.35,-1.2),(.15,1.35,-.2),.5*u+.5*ss(0,1,u)),mix((.2,.75,8),(0,.8,9),u),66);v=soft(xpass(('AB',),cam,1.0,clip=lambda p:p.z>.9));bg=DARK+ramp(v)
    i=10+t*24;f=rf('s01',i).astype('f4');m=mk('s01',i);m=np.clip((cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),2.2)-.12)/.8,0,1)[...,None];lum=f.mean(-1,keepdims=True);g=(f*.55+lum*.45)*np.array([.98,.80,.62],'f4')*.62;d=cv2.distanceTransform((m[...,0]>.5).astype(np.uint8),cv2.DIST_L2,3);rim=(np.exp(-d/16.)*(m[...,0]))[...,None];g=g+MINT*rim*.42;return bg*(1-m)+g*m
def k4x(i):
    from shots import K4
    return xpass(('B','units'),K4(i/233.),.8)*.5+xpass(('E',),K4(i/233.),.9)*.7+sum(poly(P,.5,True,3) for P in rect_units(K4(i/233.),.02))
def s17(t,D,e):
    i=min(((BEG['s17']-BEG['s17a']+t)*30),98);a=ss(D-.9,D-.1,t);f=at('A_K4',i);return f*(1-.9*a)+DARK*.8*a+(ramp(k4x(i)*.8)*a if a>0 else 0)
def s18(t,D,e):
    i=min(((END['s17']-BEG['s17a']+t)*30),229);r=ss(.15,1.25,t);dv=e(w(13,'déjà'));g=1-ss(.3,1.4,t)+.75*ss(dv-.1,dv+.25,t)*(1-ss(dv+.55,dv+1.1,t));b=at('B_K4',max(i,96))
    return DARK*.8*(1-r)+b*r*(1-.45*g*r)+(ramp(k4x(i)*.8)*g if g>.01 else 0)
def s19(t,D,e):
    from shots import W1
    import props;i=min((t*30),155);img=at('W1',i);cam=W1(i/155.);TW,TH,TD,TY=props.TW,props.TH,props.TD,props.TY;ks=[q for q,_ in TM[14][2]]
    a27=e(w(14,'27'));a17=e(TM[14][2][-1][1])
    for (x,z),lv,t0 in zip(props.TKS,(.27,.17),(a27+.10,a17-.10)):
        q=max(t-t0,0);y=TY+TH*lv*(1-math.exp(-q*3.4)*(math.cos(q*5.2)))*(q>0);y=min(y,TY+TH*lv*1.05)
        if q<=0:continue
        sl=.012*math.exp(-q*1.8)*math.sin(q*9);c,_=pj(cam,[(x-TW,y-sl,-TD),(x+TW,y+sl,-TD),(x+TW,y+sl,TD),(x-TW,y-sl,TD),(x-TW,TY,-TD),(x+TW,TY,-TD)])
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(c[[0,1,5,4]]*16)],255,cv2.LINE_AA,4);m=m.astype('f4')[...,None]/255;s=np.zeros((H,W),np.uint8);cv2.fillPoly(s,[np.int32(c[[0,1,2,3]]*16)],255,cv2.LINE_AA,4);s=s.astype('f4')[...,None]/255
        ca=(np.abs(np.sin(XX/46+np.sin(YY/39+t*1.7)+t*1.3)+np.sin(YY/52-t*1.1+np.sin(XX/61)))<.16).astype('f4');ca=cv2.GaussianBlur(ca,(0,0),5)[...,None]
        img=img*(1-m)+(img*np.array([.98,.70,.16],'f4')*(.62+.5*ca)+np.array([34,18,2],'f4'))*m;img=img*(1-s*.75)+np.array([250,232,170],'f4')*s*.62;img+=ramp(poly(c[[0,1]],.55,False,3))
    tk=np.zeros((H,W),np.uint8)
    for (x,z),sg in zip(props.TKS,(1,-1)):   # same scale on both tanks, on the edge that faces the other one
        for k in range(21):
            y=TY+TH*k/20;ln=.075 if k%5==0 else .035;a_,_=pj(cam,[(x+sg*(TW-.012),y,-TD-.003),(x+sg*(TW-.012-ln),y,-TD-.003)]);cv2.line(tk,tuple(np.int32(a_[0]*16)),tuple(np.int32(a_[1]*16)),255,4,cv2.LINE_AA,4)
    img=img*(1-tk.astype('f4')[...,None]/255*.8)
    v=np.zeros((H,W),'f4');A=plan(118);B2=plan(118,[(.12,.70,.55,.80),(.68,.45,.88,.70),(.15,.30,.33,.55),(.42,.10,.62,.30),(.70,.12,.90,.24)])
    for k,(x,z) in enumerate(props.TKS):
        o=ss(.0,.35,t) if k==0 else ss(a17-1.0,a17-.6,t)
        for j,dx in enumerate((-.125,.125)):p,_=pj(cam,[(x+dx,.62,-.42)]);paste(v,A if k==0 or j==0 else B2,p[0][0],p[0][1],o*.95)
    return img+ramp(v+cv2.GaussianBlur(v,(0,0),8)*.7)
def s20(t,D,e):
    i=(t*30*min(1,72/(D*30)));f=rf('s20',i).astype('f4');m=mk('s20',i);b=e(w(15,'part'));ys,xs=np.where(cv2.resize(m,(270,480))>.6);top=np.percentile(ys,1)*4;y1=top+430;cols=np.where((cv2.resize(m,(270,480))>.6)[int(top/4):int(top/4)+60].any(0))[0];cx=(cols.min()+cols.max())*2 if len(cols) else 540
    L=W+40-(W+80)*ss(b-.25,b+.45,t);L2=W+40-(W+80)*ss(D-.62,D-.08,t);on=((XX>L)&~(XX>L2)).astype('f4');hd=on*np.clip((y1-YY)/90,0,1)*1.;g=ghost(rf('s20',i),m)
    img=f*(1-.80*(hd*m)[...,None])+g*(hd*m)[...,None]*.85
    p=np.zeros((H,W),'f4');paste(p,plan(150),cx,top+215);p*=on*m;img=img+ramp((p+cv2.GaussianBlur(p,(0,0),7))*1.2)
    for q in(L,L2):
        if -20<q<W+20:img=scanline(img,q,.9*1.,False)
    return img
def fog(t,s=1.):
    v=0
    for a,b,c in((1/310,1/270,.35),(1/170,1/190,-.5),(1/95,1/88,.7)):v=v+np.sin(XX*a*s*2+np.sin(YY*b*2+t*c)*1.6+t*c)*np.cos(YY*b*s*2-t*c*.8+np.sin(XX*a*1.7))*(300*a+.2)
    return np.clip(v*.5+.5,0,1)
def s21(t,D,e):
    a=math.radians(-24+40*ss(0,D,t)*.5+20*t/D);r=6.4;cam=((math.sin(a)*r,3.5,5.0-math.cos(a)*r),(0,.45,5.0),56);v=soft(xpass(('B','units'),cam,1.35)+xpass(('E',),cam,.9));n=e(w(16,'not'));k=ss(n-.1,n+.55,t)*(1-ss(D-.55,D,t))
    img=DARK+ramp(v)
    if k>0:
        # a colour tries to settle on it, first water blue, then the green of the couches, and slides off
        s_=np.clip(cv2.GaussianBlur(cv2.resize(v,(270,480)),(0,0),4)*1.9,0,1);s_=cv2.resize(s_,(W,H));u=(t-n)/max(D-n,.1);x_=XX/W;band=lambda q:np.exp(-((x_-(-.45+1.95*q))/.34)**2)
        img=img*(1-.35*(s_*k*(band(u*1.25)+band(u*1.25-.45)).clip(0,1))[...,None])+np.array([190,112,22],'f4')*(s_*band(u*1.25)*k)[...,None]+np.array([84,112,52],'f4')*(s_*band(u*1.25-.45)*k)[...,None]
    return img
def s22(t,D,e):
    """the picture in the old frame is the aquarium, already out of focus; on 'without' it is gone and only the lamp stays"""
    from shots import F1
    i=min((t*30),113);f=fr('F1',i);cam=F1(i/113.);a=1-ss(e(w(16,'without'))-.25,e(w(16,'without'))+.55,t)
    if a<=0:return f
    if 'mem' not in _v:
        m=at('A_K1',110)[640:1240,300:760];m=cv2.resize(m,(460,600));_v['mem']=cv2.GaussianBlur(m,(0,0),11)*1.25+12
    X_=.352;y0,y1=1.6124-.462,1.6124+.452;q,_=pj(cam,[(-X_,y1,-.024),(X_,y1,-.024),(X_,y0,-.024),(-X_,y0,-.024)]);q=q[np.argsort(q[:,0])];l=q[:2][np.argsort(q[:2,1])];r=q[2:][np.argsort(q[2:,1])];dst=np.float32([l[0],r[0],r[1],l[1]])
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[460,0],[460,600],[0,600]]),dst);im=cv2.warpPerspective(_v['mem'],P,(W,H));mk_=np.zeros((H,W),np.uint8);cv2.fillPoly(mk_,[np.int32(dst*16)],255,cv2.LINE_AA,4);k=(cv2.GaussianBlur(mk_,(0,0),1.5).astype('f4')/255*a)[...,None]
    sh=np.clip(f.mean(-1,keepdims=True)/95,.35,1.5);return f*(1-k)+(im*(.55+.45*sh)*np.array([.80,.95,1.05],'f4'))*k
def depthring(k):return np.hypot((XX-540)/1.05,(YY-770))*k
def s23(t,D,e):
    f=rf('s23',t*30).astype('f4')*1.12;c=e(w(17,'coming'));l=lines(rf('s23',t*30));l[1890:]=0;d=np.hypot((XX-540),(YY-770)*.62);r=560-430*ss(.1,c+.1,t);ring=np.exp(-((d-r)/150)**2)+.35*(d<r)*ss(c-.2,c+.3,t);return f*(1-.25*np.clip(ring,0,1))[...,None]+l*np.clip(ring,0,1)[...,None]
def s24(t,D,e):return rf('s23',(END['s23']-BEG['s23']+t)*30).astype('f4')*1.12
def s25(t,D,e):return rf('s25',t*30*min(1,72/(D*30))).astype('f4')
def thread(cam,scn,h=0.,s0=0,s1=99,k=1.):
    """the mint thread on the floor along the walk line; hidden where a wall hides it"""
    import props
    from lib import mi
    P=np.array(props.PTS,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.linspace(s0,min(s1,L[-1]-2.6),700);q=np.stack([np.interp(s,L,P[:,0]),np.full(700,.015+h),np.interp(s,L,P[:,1])],1);kr=np.exp(-.5*(np.arange(-24,25)/9)**2);kr/=kr.sum();q[:,0]=np.convolve(np.pad(q[:,0],24,'edge'),kr,'valid');q[:,2]=np.convolve(np.pad(q[:,2],24,'edge'),kr,'valid')
    xy,z=pj(cam,q);o=np.array(cam[0]);d=q-o;n=np.linalg.norm(d,axis=1);vis=np.ones(700,bool)
    if scn is not None:
        hit=scn.sc.ray_intersect(mi.Ray3f(mi.Point3f(*[mi.Float(np.full(700,c,'f4')) for c in o]),mi.Vector3f(*[mi.Float((d[:,j]/n).astype('f4')) for j in range(3)])));vis=np.array(hit.t)>n*.985-.05
    v=np.zeros((H,W),'f4');c=np.zeros((H,W),np.uint8)
    for i in range(699):
        if z[i]>.15 and z[i+1]>.15 and (vis[i] or h>.05) and (vis[i+1] or h>.05):
            a,b=xy[i],xy[i+1]
            if max(abs(a).max(),abs(b).max())<6000:cv2.line(c,tuple(np.int32(a*16)),tuple(np.int32(b*16)),255,int(np.clip(26/z[i],2,26)),cv2.LINE_AA,4)
    c=c.astype('f4')/255;return (c+cv2.GaussianBlur(c,(0,0),12)*1.1)*k
def geo(n):
    if ('g',n) not in _x:
        import shots;_x.clear();_x[('g',n)]=shots.scene(n)
    return _x[('g',n)]
def s26(t,D,e):
    import shots;i=min((t*30*min(1,125/(D*30))),125);cam=shots.R['C1'][1](i/125.);v=thread(cam,geo('gal'),0,0,99);f=at('C1',i);g=f.mean(-1,keepdims=True);f=(g+(f-g)*.66)*np.array([1.10,1.0,.92],'f4');return f+ramp(v*.95)   # quieter brick, so the thread leads
def s27(t,D,e):
    from shots import C2H
    i=min((t*30),107);sm=e(w(19,'same'));h=4.2*(1-ss(.35,sm+.25,t))**1.5;v=thread(C2H(i/107.),geo('hed') if h<.05 else None,h,0,99,ss(.1,.5,t));f=at('C2H',i);return f*(1-.12*ss(.1,.5,t))+ramp(v*1.1)
def s28(t,D,e):
    i=min((t*30),148);f=at('C2E',i);l,r=e(w(20,'left')),e(w(20,'right'));k=lambda a:ss(a-.12,a+.22,t)
    gl=np.clip((330-XX)/300,0,1)*np.clip(1-np.abs(YY-900)/760,0,1);gr=np.clip((XX-750)/300,0,1)*np.clip(1-np.abs(YY-900)/760,0,1);warm=np.array([.55,.95,1.15],'f4');a=k(l)*(1-.55*k(r));return f*(1-.18*k(l)+(gl*a+gr*k(r))[...,None]*warm*.95)
def s29(t,D,e):
    from shots import H1
    import props;i=min((t*30),105);f=at('H1',i);cam=H1(i/110.);S_=geo('she');hf,kn=e(w(21,'half')),e(w(21,'knew'));on=[1,0,0,1,1,0,0,1,1,0];v=np.zeros((H,W),'f4');add=np.zeros((H,W,3),'f4')
    for j,(p,ry) in enumerate(S_.pos):
        M=props.rig(p,ry);u=ss(hf-.1+.07*(j%5),hf+.35+.07*(j%5),t)*on[j]
        for sx in(-1,1):
            c=(M[:3,:3]@np.array([sx*.034,.002,-.0475]))+M[:3,3];ex=M[:3,:3]@np.array([.0245,0,0]);ey=np.array([0,.0245,0]);a=np.linspace(0,2*np.pi,40);P,z=pj(cam,[c+ex*math.cos(q)+ey*math.sin(q) for q in a]);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(P*16)],255,cv2.LINE_AA,4);m=m.astype('f4')/255
            f=f*(1-.72*m[...,None])   # the studio light mirrored in a lens must not read as 'on'
            add+=m[...,None]*np.array([150,92,26],'f4')*(.42+.9*u)*(.9+.1*math.sin(t*2+j))
            if u>0:
                d=-1 if j in(0,4,8) else 1;ar=[(-.55*d,0),(.50*d,0),(.12*d,.36),(.50*d,0),(.12*d,-.36)];Q,_=pj(cam,[c+ex*x_*.92+ey*y_*.92 for x_,y_ in ar]);v+=poly(Q,1.,False,5)*ss(kn-.45,kn-.1,t)*u;v+=m*.10*u
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(add,(270,480)),(0,0),9),(W,H));return f+add+gl*.7+ramp(v)
def s30(t,D,e):return rf('s30',t*30*min(1,48/(D*30))).astype('f4')
def s31(t,D,e):
    land=2.2;g=e(TM[23][2][-1][1])+.25;f=at('G1',min(max(((t-g+land)*30),16),95));r_=np.maximum(f[...,2],f[...,0]);ex=np.maximum(f[...,1]-1.06*r_,0)*np.clip((YY-770)/40,0,1)*.88   # metal reflects the hedge, but it must stay a silver coin
    f=f.copy();f[...,1]-=ex*.72;f[...,0]+=ex*.24;f[...,2]+=ex*.30;w_=(np.clip(ex/10,0,1)*.62)[...,None];f=f*(1-w_)+f.mean(-1,keepdims=True)*np.array([1.16,1.14,1.12],'f4')*w_;return push(f,1.0+.045*t/D,430,1060)
def s32(t,D,e):
    c=e(w(24,"can't"));k=1-ss(c-.1,c+.75,t);lag=round(13*k);o=1-ss(c+.75,c+1.15,t);i=t*30
    f=rf('s32',i).astype('f4')
    if o<=0:return f
    q=1-ss(.0,.30,k);A=twin('s32',i,lag,scaleat(1-.10*k,150*k,540,1500),o,True) if q<1 else f   # the double slides in behind him, then he lights up and lets go: no jump
    return A if q<=0 else A*(1-q)+(f*(1-.3*o*mk('s32',i)[...,None])+ghost(f.astype(np.uint8),mk('s32',i))*o*.8)*q
def s33(t,D,e):
    f=rf('s33',t*30).astype('f4');a=e(w(25,'may'));L=-40+2000*ss(a-.2,a+.75,t);
    if L<=0:return f
    m=(YY<L)[...,None];return scanline(np.where(m,f*.42+lines(rf('s33',t*30),1.15),f),L,float(L<1935))
def s34(t,D,e):
    import many;return DARK*.7+ramp(many.layer(t,D,e(w(25,'before')),e(w(25,"can't"))))
def s35(t,D,e):return rf('s35',t*30).astype('f4')*1.15
def s36(t,D,e):
    f=rf('s36',t*30).copy();r=f[440:700,250:425];m=cv2.dilate((r.max(-1)>42).astype(np.uint8),np.ones((13,13)));f[440:700,250:425]=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA)   # a shop sign (third-party brand) is painted out
    return f.astype('f4')*1.1
def s37(t,D,e):
    from shots import DOLL
    i=min((t*30),101);cam=DOLL(i/101.);f=at('B_DOLL',i);g=geo('Bt');from lib import mi;import lib
    F_=lib.Film.__new__(lib.Film);F_.S=g;P,n=lib.Film.center(F_,cam,W,H);sky=(P[...,0]>5e3);b=e(w(27,'cause'));h=-.1+3.1*ss(b-.1,b+.9,t);v=xpass(('E','grid'),cam,.8,fade=.02);wall=(np.abs(np.abs(P[...,0])-2.15)<.13)|(P[...,2]<.06)|(P[...,2]>9.54);kill=((P[...,1]<h)&wall).astype('f4');kill=cv2.GaussianBlur(kill,(0,0),1.2)[...,None]
    img=np.where(sky[...,None],DARK,f);img=img*(1-kill*.86)+DARK*kill*.5;vis=np.where(sky,1,kill[...,0]);return img+ramp(v*vis)
def s38(t,D,e):return rf('s38',t*30*min(1,89/(D*30))).astype('f4')
def s39(t,D,e):
    """a room he has never been in; its layout draws itself, and he is already there"""
    i=t*30;f=rf('s39',i).astype('f4');a=e(w(28,'seen'));L=-40+2000*ss(a-.25,a+1.1,t);g=ss(e(w(28,'before'))-.35,e(w(28,'before'))+.25,t)
    m=(YY<L).astype('f4')[...,None];img=f*(1-.55*m)+lines(rf('s39',i),1.15)*m*np.clip((1900-YY)/20,0,1)[...,None]
    if g>0:
        k=min(max(6+(t-e(w(28,'before')))*20,0),46);A=np.float32([[.56,0,40],[0,.56,860]]);G=cv2.warpAffine(ghost(rf('s30',k),mk('s30',k)),A,(W,H));mg=cv2.warpAffine(mk('s30',k),A,(W,H))[...,None];img=img*(1-.6*mg*g)+G*g
    return scanline(img,L) if -20<L<1940 else img
def grain(img,i):
    n=np.random.default_rng(i).normal(0,3.0,(H//2,W//2)).astype('f4');return img+cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
OURS={'s09','s11','s12','s13','s14','s15','s16','s17','s18','s19','s21','s22','s26','s27','s28','s29','s31','s34','s37','s06'}
def make(k,still=None):
    b,D=BEG[k],END[k]-BEG[k];f=globals()[k];e=lambda T:T-b
    if still is not None:return np.clip(f(still*D,D,e),0,255).astype(np.uint8)
    os.makedirs('cut',exist_ok=True);o=F_writer(f'cut/{k}.mp4');n=round(D*FPS)+(2 if k!='s39' else 0)
    for i in range(n):
        img=f(min(i,round(D*FPS)-1)/FPS,D,e);img=grain(img,i) if k in OURS else img;o.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes())
    o.stdin.close();o.wait();print(k,n,flush=True);_x.clear();_v.clear();_im.clear();_fl.clear()
def F_writer(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','12','-preset','medium','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='--sheet':
        for k in a[2:]:
            r=np.concatenate([cv2.resize(make(k,u),(360,640),interpolation=cv2.INTER_AREA) for u in(.02,.35,.62,.95)],1);cv2.putText(r,k,(8,30),0,.9,(255,255,255),2);cv2.imwrite(f'{a[1]}_{k}.jpg',r);print(k,flush=True)
    elif a and a[0]=='--list':[print(k,round(b,2),round(END[k]-b,2)) for k,b in CUTS];print(TOTAL)
    else:
        for k in(a or [c[0] for c in CUTS]):make(k)

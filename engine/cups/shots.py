"""Shots of xr068. cd /tmp/w68; /opt/rt/bin/python shots.py <name,..> [--still t,t,..] [--w 1080]"""
import sys,os; os.makedirs('ply',exist_ok=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cups import *; from cups import _ns
arg=lambda k,d:(sys.argv[sys.argv.index(k)+1] if k in sys.argv else d)
W=int(arg('--w','1080'))//2*2;H=W*16//9;FPS=30;LOW=W<700
def film(S,**k): return film_(S,W,H,div=2 if W>=700 else 1,**{'warm':6 if LOW else 12,'amin':.06,'spp':5,'hs':3,**k})
fin=lambda c,ex=1.,bl=.05:tone(bloom(c,bl),ex)
class film_(Film):
    tol=.35
    def __call__(s,cam,**k):
        if s.p is not None and STILL: s.p=None
        c=super().__call__(cam,**k); P,_=s.center(cam,W,H); z=np.minimum(np.linalg.norm(P-np.array(cam[0],'f4'),axis=-1),50).astype('f4'); K3=np.ones((3,3),np.uint8)
        e=(cv2.dilate(z,K3)-cv2.erode(z,K3))>.035*z; e=cv2.dilate(e.astype(np.uint8),np.ones((5,5),np.uint8)); m=cv2.GaussianBlur(e.astype('f4'),(0,0),.8)[...,None]   # silhouettes only: no broken bright dots
        md=cv2.GaussianBlur(cv2.medianBlur(np.ascontiguousarray(c.astype('f4')),5),(0,0),.6); lim=np.minimum(c,md*1.12+.002); return (c*(1-m)+lim*m).astype('f4')
STILL='--still' in sys.argv
_S={}
def sc(k,f):
    if k not in _S:_S[k]=f()
    return _S[k]
KC=((0,.232,-.145),(0,.058,.118),62.)      # frame 0 = last frame
def table(t,cam,pic=None,pk=1.,glow=0.,wob=1.,st=1.,F={},stt=0.,shade=1.,sh=.20):
    if 'a' not in F: F['a']=film(sc('kr',lambda:kitchen('room')));F['b']=film(sc('kg',lambda:kitchen('glow')),hs=2)
    c=F['a'](cam,extra=picture(cam,W,H,pic,t,pk,wob=wob) if pic is not None and pk>0 else None)*shade
    if glow>.004: 
        g=F['b'](cam); P,_=F['b'].center(cam,W,H); on=(np.abs(P[...,1]-LV)<6e-4)&(np.hypot(P[...,0],P[...,2])<R_-.003); on=cv2.GaussianBlur(on.astype('f4'),(0,0),1.2)[...,None]; c=c+g*glow*(1-on*(.90 if pic is not None else .93))
    return steam(c,cam,W,H,t+stt,k=st,hgt=sh) if st>0 else c
KO=((.004,.182,-.082),(0,.062,.036),60.)      # frame 0
def s01(t,d=2.1):
    P=sc('p1',lambda:Pic('face01.npz',.80,t0=.10,rate=.60,look=(1.72,1.02,.54),gam=1.26,drops=((-.021,-.014,-.34,1.),(-.034,.006,.95,.22)))); k=io(.75,2.25,t); q=.10*t/2.1; cam=(mix(mix(KO[0],(0,.174,-.066),q),(0,.162,-.045),k),mix(KO[1],(0,LV,.008),k),60-8*k); return fin(table(t,cam,P,1.0,.10+.08*k,wob=.8,st=.75*(1-.8*k)),1.15)
def s39(t,d=2.2):
    k=io(0,2.6,t); g=.80+.06*np.sin(t*2.1); return fin(table(t,(mix((0,.225,-.135),KO[0],k),mix((0,.060,.075),KO[1],k),60.),None,0,g,st=1.,stt=30,F=_PL),1.15)
_PL={}
def s39film():
    for n,k in(('a','room'),('b','glow')): 
        S=kitchen(k,extra=plate); _PL[n]=film(S)
def plate(S):
    q=[(0,.0035),(.052,.0035),(.075,.009),(.088,.0125),(.0905,.0125),(.0895,.0100),(.076,.0055),(.050,0.),(0,0)][::-1]; V,F,N=lathe(q,110); o=np.array([-.098,.0005,.125]); S.add(mesh(V*[.86,1,.86]+o,F,None,CER(),N)); S.put('croissant',tuple(o+[0,.010,0]),ry=.6,sc=.80)
def s24(t,d=2.8): return fin(table(t,((.0,.215-.010*t/2.8,-.085),(0,LV-.01,.010),50.),None,0,.05,st=.5,stt=9,shade=.75),1.1)
def s27(t,d=2.35):
    k=io(0,2.2,t); return fin(table(t,(mix((.10,.27,-.20),(.02,.215,-.10),k),mix((0,.07,.10),(0,LV,.03),k),58.),None,0,0,st=0,shade=.85),1.2)
KD=((.0,.245,-.150),(0,.055,.075),58.)
def bare(): return kitchen('room',cup=False,extra=lambda S:wet(S))
def wet(S):
    S.add(soft((.06,.62,.52),(0,0,0),.07,.07,(9.,6.3,3.8)))   # what the wet ring shines with
    a=np.linspace(0,2*np.pi,97); r=np.random.default_rng(4); w=1+.10*np.interp(a,np.linspace(0,2*np.pi,9),np.r_[r.uniform(-1,1,8),0]*np.r_[0,np.ones(7),0]); V=np.concatenate([np.stack([(.0318+(q-.0318)*w)*np.cos(a),np.full(97,h),(.0318+(q-.0318)*w)*np.sin(a)],1) for q,h in((.0282,.0002),(.0300,.0012),(.0336,.0013),(.0356,.0002))]); F=np.array([f for k in range(3) for i in range(96) for f in((k*97+i,k*97+i+1,k*97+97+i),(k*97+i+1,k*97+98+i,k*97+97+i))]); S.add(mesh(V,F,None,two({'type':'roughplastic','diffuse_reflectance':{'type':'rgb','value':[.050,.020,.009]},'alpha':.04})))
_xr={}
def flipP(p): p.v=p.v[:,:,::-1].copy();p.al=p.al[:,:,::-1].copy();p.c=p.c.copy();p.c[:,0]=p.v.shape[2]-1-p.c[:,0];return p
def outline(cam,S,clip):
    a=xray(S,cam,W,H,spp=6,pw=2.2,base=.02,fade=0,clip=clip); return np.clip(np.nan_to_num(a),0,1.6)[...,None]*np.array([.42,1.,.88])
def dis(t0,t1,t,cam,seed=0,at=(0,0)):   # noise mask that eats the cup from the rim down
    x0,y0,z0=[float(v[0]) for v in proj(cam,np.array([[at[0],H_,at[1]]]),W,H)]; _,y1,_=[float(v[0]) for v in proj(cam,np.array([[at[0],0,at[1]]]),W,H)]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); s=5./W; n=cv2.remap(_ns[seed%64],(xx*s*2+3)%64,(yy*s*2+t*.8)%64,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)*.6+cv2.remap(_ns[(seed+9)%64],(xx*s*5)%64,(yy*s*5+t*1.7)%64,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)*.4; q=(yy-y0)/(y1-y0+1); k=np.clip((t-t0)/(t1-t0),0,1); return ss(-.42,.42,q*.9+n*.55-(k*2.35-.45))   # 1 = cup still there
_R={}
def ring_room(cam):
    if 'f' not in _R: _R['f']=film(bare())
    return _R['f'](cam)
def s31(t,d=3.0):   # s31 + s31b in one take: outline, Dad, gone, ring. words: Dad .15, not 1.63, remember 1.94
    cam=(mix((.0,.270,-.185),KD[0],io(0,3,t)),KD[1],KD[2]); P=sc('p31',lambda:flipP(Pic('face.npz',.74,look=(1.45,1.10,.74),t0=.95))); sol=ss(.10,.42,t); c=ring_room(cam); 
    full=table(t,cam,P,1.0*sol*(1-ss(1.45,1.85,t)),.16*sol*(1-ss(1.45,1.95,t)),st=0); e=dis(1.75,2.55,t,cam); o=outline(cam,sc('kr',lambda:kitchen('room')),lambda p:(p.y>.0005)&(p.y<.10)&(dr.sqrt(p.x*p.x+p.z*p.z)<.09)); a=(sol*e*(1-ss(2.25,2.6,t)))[...,None] if np.ndim(e) else sol; c=c*(1-a)+full*a+o*.9*(1-sol)
    ed=np.clip(1-np.abs(e-.5)*2.6,0,1)*(1 if 1.72<t<2.7 else 0); y=proj(cam,np.array([[0,.05,0]]),W,H); m=outline_mask(cam); c=c+cv2.GaussianBlur((ed*m).astype('f4'),(0,0),5)[...,None]*np.array([.9,.80,.66])*.35
    c=steam(c,cam,W,H,t,k=.7*sol*(1-ss(1.6,2.,t))+1.9*ss(1.8,2.2,t)*(1-ss(2.3,3.1,t)),hgt=.24); return fin(c,1.15)
_om={}
def outline_mask(cam):
    P,_=sc('kf',lambda:film(sc('kr',lambda:kitchen('room')))).center(cam,W,H); return ((P[...,1]>.001)&(P[...,1]<.10)&(np.hypot(P[...,0],P[...,2])<.09)).astype('f4')
def s32(t,d=1.2):
    cam=(mix(KD[0],(.03,.185,-.115),io(-.2,1.3,t)),mix(KD[1],(0,.035,.02),io(-.2,1.3,t)),54.); c=ring_room(cam); o=outline(cam,sc('kr',lambda:kitchen('room')),lambda p:(p.y>.0005)&(p.y<.10)&(dr.sqrt(p.x*p.x+p.z*p.z)<.09)); x=np.arange(W)/W; X=-.15+1.3*io(.25,.85,t); lit=(ss(.0,.06,X-x)*(1-ss(.55,1.1,t)*.35))[None,:,None]; c=c+o*1.0*lit; L=np.exp(-((x-X)*W/3.)**2)+.35*np.exp(-((x-X)*W/16.)**2); return fin(c+(L[None,:,None]*np.array([.42,1.,.88])*.8),1.15)
# ---- the long table
def fld(n,c,vals=None,room=1.,P2=None,key='f',mk=None,glowk=1.):
    F=_xr.setdefault(key,{}); 
    if 'a' not in F: F['a']=film(mk('room') if mk else field('room'));F['b']=film(mk('glow') if mk else field('glow'));F['g']=ggain(second() if P2 is None else P2,None)
    a=F['a'](c)*room; return a if vals is None or np.max(vals)<.004 else a+F['b'](c,gain=F['g'](vals))*np.array([1.,1.,1.])*glowk
L7=np.array([(.00,.0),(.105,.20),(-.10,.36),(.09,.55),(-.12,.74),(.13,.92),(-.03,1.12),(.22,1.30),(-.22,1.42),(.06,1.62),(-.12,1.9),(.30,1.86),(-.34,2.05),(.12,2.25),(-.05,2.6),(.34,2.7),(-.36,2.8),(.15,3.1),(-.2,3.3),(.45,3.4),(-.5,3.5)]); 
def s07(t,d=2.3):
    on=np.array([0.,1.00]+[1.50+.035*i for i in range(len(L7)-2)]); v=ss(0,.28,t-on); v[0]=1; v=v*(1+.05*np.sin(t*3+np.arange(len(L7)))); k=io(0,2.5,t); cam=(mix((-.06,.150,-.27),(-.02,.178,-.23),k),mix((.02,.055,.25),(.0,.05,.42),k),46.); mk=lambda kd:field(kd,np.zeros((0,2)),L7,A2=np.linspace(-.6,5,len(L7))); c=fld(7,cam,v*.62,.42,L7,'l7',mk); return fin(steam_many(c,cam,W,H,t,[(*L7[0],.8,1,.17),(*L7[1],.7*v[1],5,.17),(*L7[2],.5*v[2],8,.17)]),1.35,.07)
CN=PP[NEAR]
def rise(t):
    k=io(.55,4.6,t); c2=(PP[NEAR]+second()[NEAR])/2; a=((c2[0]-.02,.235,c2[1]-.30),(c2[0],.045,c2[1]+.05),46.); b=((0,3.30,-.55),(0,0,1.75),57.); e=mix(a[0],b[0],k**1.25); return (e,mix(a[1],b[1],k),float(mix(a[2],b[2],k)))
def s10(t,d=4.75): 
    cam=rise(t); c=fld(10,cam,None,1.); q=second()[NEAR]; f=1-ss(1.2,2.4,t); return fin(steam_many(c,cam,W,H,t,[(*PP[NEAR],.8*f,2,.17),(*q,.8*f,7,.17)]) if f>0 else c,1.15)
def s13(t,d=2.95):   # '86' = .14
    S2=second(); r=np.hypot(PP[:,0],PP[:,1]+.6); on=.10+r/5.4*.95; v=np.where(DARK,0,ss(0,.30,t-on))*(1+.05*np.sin(t*2.6+np.arange(268)*1.7)); k=io(-.3,3.4,t); cam=(mix((0,3.35,-.60),(0,2.95,-.50),k),mix((0,0,1.75),(0,0,1.65),k),57.); return fin(fld(13,cam,v,.42,glowk=1.5),1.45,.09)
def s26(t,d=3.3):
    q=second()[ALONE]; v=np.where(DARK,0,1.)*(1+.05*np.sin(t*2.6+np.arange(268)*1.7)); k=1-(1-np.clip(t/3.25,0,1))**2.6; a=np.array([q[0]-.30,.36,q[1]-2.6]); cam=(mix(a,(q[0]-.03,.250,q[1]-.27),k),mix((q[0]+.05,.03,q[1]-1.2),(q[0]-.02,.045,q[1]+.03),k),50.); return fin(fld(26,cam,v,.36,glowk=.68),1.4,.07)
# ---- morning sill
def dawn(S,sun,sky): S.add(soft((-1.3,1.3,-1.5),(0,-.1,0),.7,.6,np.array(sky)*4.2)); S.add(soft((1.6,.4,-1.5),(0,-.1,0),.5,.6,np.array([1.,.72,.46])*sun*.08)); return S.build()
COL=np.array([(.18,.55,1.),(1.,.30,.25),(.35,1.,.55),(.75,.40,1.),(1.,.56,.22)]); X29=[-.222,-.111,0.,.111,.222]
def s29(t,d=3.5):  # remember 1.22, ANY 1.90, dream 2.56
    F=_xr.setdefault('29',{}); y2=-.29
    if 'a' not in F:
        cu=[(x,0.,0.,-.5+i*.23) for i,x in enumerate(X29)]; ri=[(x+.006*(-1)**i,y2,-.03+.012*(i%3)) for i,x in enumerate(X29)]
        for n,kd in(('a','room'),('b','glow')): F[n]=film(dawn(sill(kd,cu,ri if kd=='room' else [],((0.,),(y2,))),*((0,(0,0,0)) if kd=='glow' else (60,(1.6,1.9,2.6)))) if kd=='room' else sill(kd,cu,[],((0.,),(y2,))).build())
        F['g']=ggain([(x,0) for x in X29],None,.22,False)
    k=io(0,3.6,t); cam=(mix((.03,.36,-1.24),(-.01,.33,-1.13),k),(0,-.045,0),50.); on=1.05+np.arange(5)*.17; v=ss(0,.28,t-on)*(1+.45*ss(1.85,2.1,t)*(1-ss(2.5,3.3,t)*.5)); v=v*(1+.05*np.sin(t*3+np.arange(5)*2)); c=F['a'](cam)*.17+F['b'](cam,gain=F['g'](COL*v[:,None]))*1.0
    for i,x in enumerate(X29):
        if v[i]>.02: c=steam(c,cam,W,H,t,(x,0),.75*min(v[i],1),tuple(COL[i]*.8+.25),.13,i*3)
    return fin(c,1.15,.07)
N33=11; X33=[(-.0+.012*((i*7)%5-2),.125*i) for i in range(N33)]; STAY=(3,8)
def ledge(kind,cu,ri):
    S=Scene(); S.add(rbox((-.16,-.045,-.8),(.16,0,2.6),.006,flat((.62,.60,.57),.45))); S.add(quad((-.165,.9,.9),(0,0,1.8),(0,-.86,0),flat((.44,.45,.48),.9))) if 0 else None
    V=[(c[0],c[1]) for c in cu]
    if V: cups(S,V,[-.3+.5*i for i in range(len(V))],glow=None if kind=='room' else 3.2,n=80)
    for x,z in ri:
        a=np.linspace(0,2*np.pi,65);v=np.concatenate([np.stack([r*np.cos(a)+x,np.full(65,h),r*np.sin(a)+z],1) for r,h in((.0290,.0003),(.0305,.0011),(.0335,.0012),(.0352,.0003))]);S.add(mesh(v,np.array([f for k in range(3) for i in range(64) for f in((k*65+i,k*65+i+1,k*65+65+i),(k*65+i+1,k*65+66+i,k*65+65+i))]),None,two({'type':'roughplastic','diffuse_reflectance':{'type':'rgb','value':[.10,.045,.020]},'alpha':.05})))
    return S
def pane(k,cx=.3):
    """out of focus window: night blue (0) to sunrise (1)"""
    w,h=W//8,H//8;y,x=np.mgrid[0:h,0:w].astype('f4');y/=h;x/=w;top=mix((.020,.034,.085),(.52,.62,.86),k);bot=mix((.050,.075,.15),(1.7,1.02,.56),k);g=np.clip(y/.42,0,1)[...,None];o=top*(1-g)+bot*g;s_=np.exp(-(((x-.62)*1.2)**2+((y-.33)*1.9)**2)/.030)[...,None]*np.array([3.4,2.1,1.1])*k**1.5;o=o+s_
    b=np.ones((h,w),'f4')
    for q in(.05,.53,1.02): b*=1-.86*np.clip(1-abs(x-q+.05*y)/.026,0,1)
    b*=1-.86*np.clip(1-abs(y-.115)/.013,0,1); o=o*cv2.GaussianBlur(b,(0,0),w*.016)[...,None]; return cv2.resize(cv2.GaussianBlur(o.astype('f4'),(0,0),w*.012),(W,H),interpolation=cv2.INTER_CUBIC)
def behind(c,P,k):
    m=cv2.GaussianBlur(((P[...,2]>2.72)|(P[...,0]>5e3)|(P[...,1]<-.06)|(abs(P[...,0])>1.)).astype('f4'),(0,0),1.1)[...,None]; return np.where(m>.98,0,c)*(1-m)+pane(k)*m
def night(S): S.add(soft((1.9, 0.9, 1.2),(0,.05,.4),2.2,1.0,(.10,.15,.28)));S.add(soft((-1.7, 0.8, 0.6),(0,.05,.4),2.0,0.8,(.05,.05,.06)));S.add(soft((0, 1.0, 3.6),(0,.05,.4),1.8,1.3,(.06,.09,.17)));return S.build()
def sunup(S): S.add(soft((1.9, 0.9, 1.2),(0,.05,.4),2.2,1.0,(.85,.90,1.05)));S.add(soft((2.6, 0.75, 3.2),(0,.05,.4),0.25,0.35,(60,36,18)));S.add(soft((0, 1.0, 3.6),(0,.05,.4),1.8,1.3,(1.6,1.15,.80)));S.add(soft((-1.7, 0.8, 0.6),(0,.05,.4),2.0,0.8,(.20,.20,.22)));return S.build()
def s33(t,d=2.85):  # gone 1.12, morning 1.63
    F=_xr.setdefault('33',{})
    if 'n' not in F: F['n']=film(night(ledge('room',X33,[])));F['g']=film(ledge('glow',X33,[]).build());F['c']=film(sunup(ledge('room',X33,[])));F['r']=film(sunup(ledge('room',[X33[i] for i in STAY],[x for i,x in enumerate(X33) if i not in STAY])));F['G']=ggain(X33,None)
    k=io(0,3.,t); cam=(mix((.17,.245,-.36),(.13,.225,-.27),k),mix((-.01,.02,.35),(0,.02,.42),k),50.); sun=.45+1.05*(1-np.array([z for x,z in X33])/1.25)  # the far end first
    P,_=F['n'].center(cam,W,H); zz=np.where(P[...,0]>5e3,3.,P[...,2]); tz=.45+1.15*(1-np.clip(zz,-.4,1.35)/1.35); w=cv2.GaussianBlur(ss(-.18,.35,t-tz).astype('f4'),(0,0),W/60)[...,None]
    v=np.array([1. if i in STAY else 1-ss(-.05,.40,t-sun[i]) for i in range(N33)])*(1+.05*np.sin(t*3+np.arange(N33))); n=F['n'](cam)*.9; g=F['g'](cam,gain=F['G'](v*.62)); c1=F['c'](cam); r=F['r'](cam); o=n*(1-w)+c1*w; eat=np.zeros((H,W),'f4')
    for i in reversed(range(N33)):
        if i in STAY: continue
        x,z=X33[i]; q=1-dis(sun[i]+.02,sun[i]+.62,t,cam,i*5,(x,z)); m=((np.hypot(P[...,0]-x,P[...,2]-z)<.098)).astype('f4'); eat=np.maximum(eat,q*m)
    done=np.array([ss(.5,.7,t-sun[i]) if i not in STAY else 0 for i in range(N33)]); near=np.zeros((H,W),'f4')
    fl=(P[...,1]<.0012)&(P[...,1]>-.06); fz=ss(.05,.85,t-tz); eat=np.where(fl,cv2.GaussianBlur(fz.astype('f4'),(0,0),W/70),eat); e=cv2.GaussianBlur(eat.astype('f4'),(0,0),1.2)[...,None]; o=o*(1-e)+r*e+g*(1-e*.9); o=behind(o,P,float(ss(.2,1.9,t)))
    for i in range(N33):
        x,z=X33[i]; 
        if i in STAY: k_=.55
        else: k_=.55*(1-ss(0,.3,t-sun[i]))+1.7*ss(0,.3,t-sun[i])*(1-ss(.45,1.1,t-sun[i]))
        if k_>.02 and z<1.: o=steam(o,cam,W,H,t,(x,z),k_,(1.,.88,.72),.17,i*4)
    return fin(o,1.05,.06)
def s35(t,d=1.9):  # answer 1.12
    F=_xr.setdefault('35',{})
    if 'a' not in F: q=[(0.,0.)]; F['a']=film(sunup(ledge('room',q,[(.01,.30),(-.02,.52),(.02,.75)])));F['b']=film(ledge('glow',q,[]).build())
    cam=(mix((.16,.215,-.30),(.13,.200,-.27),io(0,2,t)),(0,.075,.03),48.); c=F['a'](cam)*.62+F['b'](cam)*(.60+.03*np.sin(t*3)); c=behind(c,F['a'].center(cam,W,H)[0],1.); x0,y0,_=[float(v[0]) for v in proj(cam,np.array([[-.052,.06,0]]),W,H)]; X=-60*W/1080+(x0+60*W/1080)*io(.1,1.12,t); x=np.arange(W)-X; f=1-.85*ss(1.15,1.75,t); u=W/1080; L=(np.exp(-(x/(2.6*u))**2)+.45*np.exp(-(x/(15*u))**2)+np.where(x<0,np.exp(x/(120*u)),0)*.10)*f; return fin(steam(c,cam,W,H,t,(0,0),.8,(1.,.88,.7),.18,3)+L[None,:,None]*np.array([.42,1.,.88])*.9,1.05,.06)
# ---- our cups in front of a real take: colour + alpha (premultiplied), composited in takes.py
def fg(kind,ps,cam,gl,st,t,key,bright=1.):
    F=_xr.setdefault(key,{})
    if 'a' not in F:
        def mk(kd):
            S=Scene();S.add(rbox((-1.2,-.04,-.6),(1.2,0,.20),.006,pbr('dark_wood',1.0,rough=.38,tint=(.55,.55,.53),nor=False)));cups(S,ps,[.5+2.2*i for i in range(len(ps))],glow=None if kd=='room' else 3.2)
            if kd=='room':
                if kind=='window': S.add(soft((0, 0.8, 1.6),(0,.05,.4),1.1,0.8,(1.5,2.0,2.6)));S.add(soft((-1.5, 0.9, -0.6),(0,.05,.4),0.5,0.4,(1.0,.95,.95)))
                else: S.add(soft((1.3, 0.9, 0.5),(0,.05,.4),0.5,0.5,(2.6,3.4,3.0)));S.add(soft((-1.4, 0.9, -0.3),(0,.05,.4),0.4,0.4,(.5,.55,.6)))
            return S.build()
        F['a']=film(mk('room'));F['b']=film(mk('glow'));F['g']=ggain(ps,None)
    c=F['a'](cam)*bright+F['b'](cam,gain=F['g'](np.array(gl))); 
    P,_=F['a'].center(cam,W,H); on=(P[...,0]<5e3)&(P[...,2]<.9); a=cv2.GaussianBlur(on.astype('f4'),(0,0),1.1)[...,None]; c=np.where(on[...,None],c,0); s=np.zeros_like(c)
    for (x,z),k_ in zip(ps,st):
        if k_>.01: s=steam(s,cam,W,H,t,(x,z),k_,(.9,.92,1.) if kind=='window' else (1.,.86,.66),.17,int(x*90)+9)
    return tone(c*a+s,1.1),a
P2=[(-.058,.03),(.052,.0)]
def s12(t): k=io(0,2,t); return fg('window',P2,((.0,.135,-.42+.03*k),(0,.128,.3),46.),[0,0],[.9,.9*(1-ss(.35,.95,t))],t,'w')
def s36(t): k=io(0,2.6,t); return fg('window',P2,((.02,.137,-.40+.03*k),(0,.128,.3),46.),[0,.62*ss(1.55,2.05,t)],[.5,0],t+20,'w')
def s25(t): return fg('night',[(-.03,.0)],((-.02,.160,-.42),(0,.120,.3),44.),[0],[0],t,'n',.8+.9*ss(.75,1.35,t))
SH=dict(s01=(s01,2.1),s07=(s07,2.3),s10=(s10,4.75),s13=(s13,2.95),s24=(s24,2.8),s26=(s26,3.3),s27=(s27,2.35),s29=(s29,3.5),s31=(s31,3.0),s32=(s32,1.2),s33=(s33,2.85),s35=(s35,1.9),s39=(s39,2.3),s12=(s12,1.8),s36=(s36,2.5),s25=(s25,2.7))
if __name__=='__main__':
    for n in sys.argv[1].split(','):
        f,d=SH[n]; al=n in('s12','s36','s25')
        if n=='s39': s39film()
        if '--still' in sys.argv:
            im=[f(float(t)) for t in arg('--still','').split(',')]; im=[(q[0]*1. if al else q) for q in im]; save(f'st_{n}.jpg',np.hstack(im)); print(n,flush=True); continue
        os.makedirs(f'fr/{n}',exist_ok=True); import time; N=int(round((d+.1)*FPS)); t0=time.time(); warmf=[i for i in range(N)]
        SL=n in('s24','s35','s39','s12','s36','s25','s27','s29'); ext='png' if al else 'jpg'   # nearly still cameras: every other frame, the rest from optical flow
        for i in range(N):
            p=f'fr/{n}/{i:04d}.'+ext
            if SL and i%2 and i<N-1: continue
            q=f(i/FPS)
            if al: cv2.imwrite(p,(np.dstack([np.clip(q[0],0,1)[...,::-1],q[1]])*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
            else: cv2.imwrite(p,(np.clip(q,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
        if SL:
            D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); y_,x_=np.mgrid[0:H,0:W].astype('f4')
            for i in range(1,N-1,2):
                A,B=[cv2.imread(f'fr/{n}/{j:04d}.{ext}',-1) for j in(i-1,i+1)]; g=lambda q:cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY); f1,f2=[cv2.GaussianBlur(D_.calc(a,b,None),(0,0),3) for a,b in((g(A),g(B)),(g(B),g(A)))]; w_=lambda I,f:cv2.remap(I,(x_-f[...,0]*.5).astype('f4'),(y_-f[...,1]*.5).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(f'fr/{n}/{i:04d}.{ext}',cv2.addWeighted(w_(A,f1),.5,w_(B,f2),.5,0),[cv2.IMWRITE_PNG_COMPRESSION,1] if al else [1,97])
        open(f'fr/{n}/done','w').write(str(N)); print(n,N,round((time.time()-t0)/N,2),'s/frame',flush=True)

"""xr082: one take along one forearm. The ink is alive. film.py still t1,t2 out.jpg [--w 270 --spp 12] | world dir --part i/n [--range a-b] | comp dir out"""
import os,sys,time,numpy as np,cv2
V=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,V+'/../../engine/skin'); import skin as S
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt as edt
Z=S.Z;mi=S.mi;T=S.T;ss=Z.ss; END=40.0; AT=(.125,-.004); SP=.084; RO=-90.; A0,A1=S.U0,S.U1
cl=lambda x:float(np.clip(x,0,1)); mx=lambda a,b,k:np.asarray(a,float)*(1-k)+np.asarray(b,float)*k; bump=lambda c,w,t:float(np.exp(-((t-c)/w)**2))
def se(a,b,t): u=cl((t-a)/(b-a)); return u*u*u*(u*(u*6-15)+10)
N=1200; _d={}
def glyph(c,n=N,wg=520):
    """line drawing out of Noto Emoji (OFL), n px"""
    def f():
        from PIL import Image,ImageDraw,ImageFont
        f=ImageFont.truetype(S.HERE+'/a/NotoEmoji.ttf',int(n*.74)); f.set_variation_by_axes([wg]); im=Image.new('L',(n,n),0); ImageDraw.Draw(im).text((n/2,n/2),c,font=f,fill=255,anchor='mm'); return np.float32(im)/255
    return _d.setdefault((c,n,wg),None) if _d.get((c,n,wg)) is not None else _d.__setitem__((c,n,wg),f()) or _d[(c,n,wg)]
def heart():
    if 'h' not in _d: M=S.design(S=2400); _d['h']={k:cv2.resize(v,(N,N),interpolation=cv2.INTER_AREA) for k,v in M.items()}
    return _d['h']
def sdf(k):
    if ('s',k) not in _d: m=heart()['line'] if k=='H' else glyph(k); _d['s',k]=np.float32(edt(m<.5)-edt(m>=.5))
    return _d['s',k]
NZ=S.fract((N,N),9,21)-.5; NF=S.fract((N,N),46,22)-.5
def line(a,b,k):
    """line map between two drawings while the ink runs from one to the other"""
    if k<=0: return heart()['line'] if a=='H' else glyph(a)
    if k>=1: return line(b,b,0)
    q=4*k*(1-k); s=np.minimum(sdf(a)+k*k*34,sdf(b)+(1-k)**2*34)+q*(NZ*26+NF*12); return np.clip(.5-s/1.6,0,1).astype(np.float32)
def put(c,m,at,span,k=1.,col=(.045,.060,.085),age=0.,b=1.2):
    n=m.shape[0]; x0=(at[0]-A0)*S.PX; y0=(at[1]+S.VW/2)*S.PX; r=int(span*S.PX*.76); X0,X1,Y0,Y1=max(0,int(x0-r)),min(S.NX,int(x0+r)),max(0,int(y0-r)),min(S.NY,int(y0+r)); A=cv2.getRotationMatrix2D((n/2,n/2),RO,span*S.PX/n); A[:,2]+=[x0-X0-n/2,y0-Y0-n/2]; w=gaussian_filter(cv2.warpAffine(m,A,(X1-X0,Y1-Y0),flags=cv2.INTER_AREA),b+2.2*age)*k; w=w*(.95+.06*S.relief(0)[Y0:Y1,X0:X1]); w=np.clip(w,0,1)[...,None]; c[Y0:Y1,X0:X1]=c[Y0:Y1,X0:X1]*(1-w)+c[Y0:Y1,X0:X1]*w*.06+np.float32(col)*w*.94
def heart_in(c,at,k,age=0.,mask=None,ln=1.):
    M=heart(); mk=1. if mask is None else mask; f=1-.25*age
    put(c,M['ban']*mk*.35,at,SP,k,(.86,.66,.55),age); put(c,M['red']*mk,at,SP,.93*k*f,(.78,.085,.105),age); put(c,M['shade']*mk*.85,at,SP,k*f,(.15,.06,.08),age); ln and put(c,M['line']*mk,at,SP,k*f,age=age,b=1.1+.6*age)
# ---------------------------------------------------------------- what the ink does
PAST=['🎧','🐉','🌙','⛵']; CH=[(8.80,'H','🎧',.34),(9.62,'🎧','🐉',.34),(10.42,'🐉','🌙',.34),(11.14,'🌙','⛵',.34),(12.0,'⛵','H',.50)]   # the last ten years: a lot
CH2=[(18.16,'H','💀',.34),(19.02,'💀','🦁',.34),(19.72,'🦁','🦋',.34)]
SLV=[('🌊',(.045,.018),.060,20.35),('🦅',(.205,.012),.060,20.50),('🌹',(.190,-.036),.052,20.66),('🧭',(.062,-.036),.054,20.80),('🐙',(.005,-.010),.062,20.95),('🌵',(.248,-.010),.050,21.10),('🔥',(.130,.046),.050,21.05),('🍄',(.215,.048),.042,21.25),('⭐',(.160,-.052),.030,21.30),('🎲',(.022,-.052),.040,21.20)]
fn=S.fract((600,600),7,9)
def fr(x,y): return x*.80+(1-y)*.10+.30*(map_coordinates(fn,[np.clip(np.asarray(y)*599,0,599),np.clip(np.asarray(x)*599,0,599)],order=1)-.5)
def gone_k(t):                                                        # front of the escape over the word, 1.05 = nothing leaves
    return .71-.13*t/1.5 if t<1.5 else .58-.32*se(1.3,3.9,t) if t<3.9 else .26+.80*se(3.9,5.2,t) if t<20 else .95-.33*se(38.3,40.0,t)
yy,xx=np.mgrid[0:N,0:N]/N; FR=fr(xx,yy)
def leap(P,uv,a,b,at0,at1,sp0,sp1,u,n=80,seed=0,h=.018):
    """drops that jump from one drawing to the next one"""
    r=np.random.default_rng(seed); pk=lambda k:np.argwhere((heart()['line'] if k=='H' else glyph(k))[::4,::4]>.6)[:,::-1]*4/N; a_,b_=pk(a),pk(b); p=a_[r.integers(len(a_),size=n)]; q=b_[r.integers(len(b_),size=n)]; d=r.random(n)*.35; v=(u-d)/.65; ok=(v>0)&(v<1.12); p,q,v,h_=p[ok],q[ok],v[ok],h*(.35+r.random(n)[ok]); rw=r.random(n)[ok]
    if not len(p): return None
    W=lambda s,at,sp:skinpt(P,uv,np.stack([at[0]+(.5-s[:,1])*sp,at[1]*-1-(s[:,0]-.5)*sp],1)); (A,Na),(B,Nb)=W(p,at0,sp0),W(q,at1,sp1)
    f=lambda w:(lambda k:A*(1-k)+B*k+(Na*(1-k)+Nb*k)*4*k*(1-k)*h_[:,None])(np.clip(w,0,1)[:,None]); C=[[],[],[],[]]; R=.0006+.0013*rw**2
    for s in range(4): w0,w1=v-.020*s,v-.020*(s+1); C[0].append(f(w0));C[1].append(f(w1));C[2].append(R*(1-.22*s));C[3].append(R*(1-.22*(s+1)))
    return tuple(np.concatenate(c).astype(np.float32) for c in C)
def skinpt(P,uv,q):
    from scipy.spatial import cKDTree
    if 'kt' not in _d: I=np.where(P[:,2]>-.01)[0]; _d['kt']=(cKDTree(uv[I]),I,Z.normals(P,S.F))
    k,I,Nn=_d['kt']; i=I[k.query(q)[1]]; return P[i].astype(float),Nn[i].astype(float)
def sleeve(c,t,age):
    off=1-ss(21.95,23.2,t)
    for g,at,sp,t0 in SLV:
        k=ss(t0,t0+.38,t)
        if k>0 and off>0: m=glyph(g); put(c,m*np.clip((k*1.5-(np.hypot(xx-.5,yy-.5)*1.1+NZ*.5))*6,0,1),at,sp,off,age=age)
def skinmap(t,age):
    c=S.albedo(age).copy(); M=heart(); cur=None
    for t0,a,b,d in CH+CH2:
        if t>=t0: cur=(a,b,cl((t-t0)/d))
    if t>=20.3 and t>=21.95: cur=('🦋','H',cl((t-22.2)/.9))
    if 5.1<t<8.80: cur=('H','H',1.)
    if t<5.2 or t>38.2:                                              # the letters come loose
        g=ss(0,.10,(FR-gone_k(t))/.30); mk=np.float32(1-.95*g); heart_in(c,AT,1,age,np.float32(1-.6*ss(.2,1.,(FR-gone_k(t))/.30)),ln=0); put(c,M['line']*mk,AT,SP,1,age=age)
        return c
    a,b,k=cur or ('H','H',1.); hk=(1-k if a=='H' else 0)+(k if b=='H' else 0) if a!=b else float(a=='H'); q=max(0,1-4*k*(1-k)*.5)
    if hk>0: heart_in(c,AT,cl(hk*1.3-.3) if a!=b else 1,age,ln=0)
    wob=(0,0)
    put(c,line(a,b,k) if a!=b else line(a,a,0),AT,SP if 'H' in(a,b) and k in(0.,1.) else SP,1,age=age); sleeve(c,t,age); return c
def drops(t,P,uv):
    L=[]
    for i,(t0,a,b,d) in enumerate(CH+CH2+[(22.2,'🦋','H',.9)]):
        if t0<t<t0+d*1.25: L.append(leap(P,uv,a,b,AT,AT,SP,SP,(t-t0)/(d*1.25),90,i))
    for i,(g,at,sp,t0) in enumerate(SLV):
        if t0-.35<t<t0+.25: L.append(leap(P,uv,'🦋',g,AT,at,SP,sp,(t-t0+.35)/.6,46,40+i,.026))
    if 14.0<t<15.2:                                                   # barely: one drop lifts, thinks about it, and goes back
        u=(t-14.05)/1.05
        if 0<u<1: p,n=skinpt(P,uv,np.array([[AT[0]+.020,.030]])); h=.0105*np.sin(np.pi*u)**.8; L.append((p+n*h,p+n*max(0,h-.006),np.array([.0016]),np.array([.0006])))
    if 13.25<t<15.15:                                                 # the next ten: the whole drawing stirs, and settles where it was
        r=np.random.default_rng(5); pk=np.argwhere(heart()['line'][::4,::4]>.6)[:,::-1]*4/N; p_=pk[r.integers(len(pk),size=70)]; d_=r.random(70)*.55; v_=np.clip((t-13.25-d_)/1.15,0,1); ok=(v_>0)&(v_<1); p_=p_[ok]
        if len(p_): A_,N_=skinpt(P,uv,np.stack([AT[0]+(.5-p_[:,1])*SP,-AT[1]-(p_[:,0]-.5)*SP],1)); h_=(.0035+.006*r.random(70)**2)[ok]*np.sin(np.pi*v_[ok])**.7; R_=(.0007+.0011*r.random(70)**2)[ok]; L.append((A_+N_*h_[:,None],A_+N_*np.maximum(h_-.004,0)[:,None],R_,R_*.35))
    L=[x for x in L if x is not None]; return tuple(np.concatenate([np.asarray(x[j],np.float32) for x in L]) for j in range(4)) if L else None
# ---------------------------------------------------------------- the others: a crowd of forearms, every one with its own drawing
GL='⚓🌹🕊💀🦋🗡🌙⛵🎸🐍🍄🦅🐺🌵'; G2='🐢🦉🔥🧭🐉🎧⚓🌻🦁🎲🐙🌊⭐🪶'; TONE=[(1,1,1),(.62,.52,.46),(.88,.84,.80),(.36,.28,.25),(1.05,1.03,1.02),(.50,.41,.36),(.95,.90,.86),(.74,.66,.60),(.30,.23,.20),(1.02,.97,.95),(.84,.76,.70),(.44,.35,.31),(.98,.95,.92),(.68,.58,.52)]
def light_mesh():
    if 'lm' not in _d:
        P,F=S.D['young'],S.D['F']; g=np.round(P/.0032).astype(int); _,i,inv=np.unique(g,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); f=inv[F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; _d['lm']=(P[i],S.D['old'][i],np.unique(f,axis=0),S.frame_uv(P)[i])
    return _d['lm']
def crowd(o,t):
    Y,O,F,uv=light_mesh(); r=np.random.default_rng(12); q=np.stack([(uv[:,0]-A0)/(A1-A0),1-(uv[:,1]+S.VW/2)/S.VW],1); n=len(TONE); k=cl((t-7.25)/1.0)
    for i in range(n):
        ag=[0,.3,.8,0,1,.5,.1,.9,.2,.6,0,1,.4,.7][i]; key=('cs',i)
        if key not in _d: a=cv2.resize(S.albedo(ag),(1000,600),interpolation=cv2.INTER_AREA); _d[key]=a*np.float32(TONE[i])
        c=_d[key].copy(); kk=cl(k*1.5-.5*((i*5)%n)/n); m=cv2.resize(line(GL[i],G2[i],kk),(300,300),interpolation=cv2.INTER_AREA); m=cv2.rotate(m,cv2.ROTATE_90_CLOCKWISE); x0=int((AT[0]-A0)/(A1-A0)*1000); s=c[150:450,x0-150:x0+150]; w=m[...,None]*.94; c[150:450,x0-150:x0+150]=s*(1-w)+np.float32([.03,.035,.05])*w
        b=mi.load_dict({'type':'twosided','b':{'type':'principled','base_color':{'type':'bitmap','filename':S.save(f'cr{i}',c),'raw':False,'wrap_mode':'mirror'},'roughness':.45,'specular':.45}}); o[f'grp{i}']=mi.load_dict({'type':'shapegroup','s':Z.shape(f'cw{i}',Y*(1-ag)+O*ag,F,q,b)})
    j=0
    for a in range(40):
        for b in range(-17,18):
            if a==0 and b==0: continue
            x=.050*a+.05*(r.random()-.5)-.01; y=b*.134+(.067 if a%2 else 0)+.025*(r.random()-.5); z=-.135*a+.05*(r.random()-.5); i=int(r.integers(n)); f=-1 if r.random()<.5 else 1; sw=2.2*np.sin(t*.9+r.random()*6.3)
            if abs(y)>.42+.20*a*.9+.5: continue
            o[f'i{j}']={'type':'instance','g':o[f'grp{i}'],'to_world':T().translate([x,y,z]).rotate([0,0,1],float(6*(r.random()-.5)+sw)).scale([1,f,1]).rotate([1,0,0],float(16*(r.random()-.5)))}; j+=1
# ---------------------------------------------------------------- camera: one take
KEY=[(0,(.085,-.030,.385),(.136,.000,.02),26.),(1.5,(.085,-.034,.350),(.138,-.002,.02),26.),(3.2,(.095,-.045,.335),(.145,-.010,.02),26.),(5.2,(.33,-.08,1.10),(.245,-.02,-.3),30.),(7.3,(.52,-.04,1.36),(.300,-.01,-.6),31.),(8.45,(.40,-.03,1.10),(.250,0,-.35),31.),(9.35,(.10,-.030,.43),(.128,.004,.02),27.),(12.4,(.090,.020,.385),(.126,.003,.02),27.),(14.4,(.080,-.050,.300),(.128,.002,.025),27.),(15.3,(.085,-.060,.33),(.130,.002,.02),27.),(17.3,(.095,-.030,.37),(.138,.000,.015),27.),(19.8,(.085,.015,.45),(.125,.002,.015),28.),(21.4,(.09,-.015,.66),(.115,.004,.0),30.),(23.0,(.10,-.050,.50),(.125,.000,.01),28.),(24.9,(.080,-.055,.48),(.104,.002,.02),28.),(27.3,(.095,-.020,.46),(.118,.002,.02),28.),(29.8,(.17,.020,.43),(.205,.004,.01),28.),(31.6,(.19,-.030,.40),(.215,.000,.01),28.),(33.4,(.10,-.020,.47),(.130,-.010,.01),28.),(36.3,(.11,-.075,.80),(.130,-.066,.0),30.),(37.6,(.10,-.110,.62),(.132,-.100,.01),29.),(38.9,(.085,-.158,.385),(.136,-.128,.02),26.),(40.0,(.085,-.158,.385),(.136,-.128,.02),26.)]
from scipy.interpolate import PchipInterpolator as PI
_k=np.array([k[0] for k in KEY]); _c=[PI(_k,np.array([k[1] for k in KEY])),PI(_k,np.array([k[2] for k in KEY])),PI(_k,np.array([k[3] for k in KEY]))]
OLD=(0,-.128,0)                                                       # where the one you have not met stands
def sketch(t):                                                        # the drawing you cannot finish
    k=ss(28.9,30.2,t)*(1-ss(31.0,31.9,t)); f=NZ*(1-.5*np.sin(t*.9))+.42*np.roll(NZ,int(t*26),0)+.16*NF; R=np.hypot(xx-.5,yy-.5); w=sum(np.exp(-(np.abs(f-l)/np.maximum(np.hypot(*np.gradient(f)),2e-4)/2.3)**2) for l in(-.16,0,.16)); return np.float32(np.clip(w,0,1)*np.clip((.40+.10*NZ*3-R)*14,0,1)*np.clip((k*1.5-(.5+NF*1.2))*3,0,1)*.9)
def xmap(t):
    """what the mint line shows, in skin coordinates"""
    g=np.zeros((S.NY//4,S.NX//4),np.float32); px=S.PX/4
    def p(m,at,sp,k): n=m.shape[0]; A=cv2.getRotationMatrix2D((n/2,n/2),RO,sp*px/n); A[:,2]+=[(at[0]-A0)*px-n/2,(at[1]+S.VW/2)*px-n/2]; np.maximum(g,cv2.warpAffine(m,A,(g.shape[1],g.shape[0]),flags=cv2.INTER_AREA)*k,out=g)
    for i,(c,at,sp) in enumerate([('🎧',(.010,-.020),.050),('🐉',(.036,.016),.058),('🌙',(.056,-.026),.044),('⛵',(.082,.006),.050),('🎸',(-.022,.016),.050)]): p(glyph(c),at,sp,.85)
    p(heart()['line'],AT,SP,1.); p(sketch(t),(.218,.000),.066,.75); return g
def frame(t,W,H,spp,seed=0):
    cam=(_c[0](t),_c[1](t)); fov=float(_c[2](t)); fib=.0006; cam=(cam[0]+np.array([np.sin(t*1.7),np.sin(t*1.3+1),0])*fib,cam[1]); o={}
    age=.95*(se(15.45,17.3,t)-se(21.9,23.0,t)); last=t>35.2
    P=S.D['young']*(1-age)+S.D['old']*age; 
    if 15.4<t<23.4 or age: _d.pop('kt',None)
    c=skinmap(t,age) if t<38.2 else skinmap(37.,0.); P,uv=S.arm(o,c,age); S.hair(o,P,uv,2300,grey=age*.8); S.lights(o,1.25); C=drops(t,P,uv)
    go=t<5.2
    if go: g0=gone_k(t); C=S.escape(hm(),P,uv,AT,SP,RO,lambda x,y:np.clip((fr(x,y)-g0)/.30,0,1),t=t*.25,n=130)
    if t>34.6:                                                        # the older you, beside you
        c2=S.albedo(1).copy(); ok=ss(36.0,37.5,t); mk=None; sh=T().translate(list(OLD)); 
        if t>38.2: g=ss(0,.10,(FR-gone_k(t))/.30); heart_in(c2,AT,.92,1.,ln=0); put(c2,heart()['line']*np.float32(1-.95*g),AT,SP,.86,age=1.)
        elif ok>0: m=np.clip((ok*1.5-(np.hypot(xx-.5,yy-.5)*1.1+NZ*.5))*5,0,1); heart_in(c2,AT,.92*cl(ok*1.4-.4),1.,m,ln=0); put(c2,heart()['line']*m,AT,SP,.86,age=1.)
        q={}; P2=S.D['old']; S.arm(q,c2,1.,'arm2',pos=P2+np.float32(OLD)); o['arm2']=q['arm2']; h={}; S.hair(h,P2,uv,900,seed=7,grey=.85); _hair_shift(h,o,P2,uv)
        if 35.9<t<37.9: C=cross(t,P,P2,uv)
        if t>38.2: g0=gone_k(t); C=S.escape(hm(),P2,uv,AT,SP,RO,lambda x,y:np.clip((fr(x,y)-g0)/.30,0,1),t=t*.25-10.,n=130); C=(C[0]+np.float32(OLD),C[1]+np.float32(OLD),C[2],C[3]) if len(C[0]) else None
    if 22.5<t<28.0:                                                   # it is coming, out of focus, behind you
        off=np.float32([.02,-.52+.465*se(22.5,24.0,t)-.45*se(25.9,28.0,t),-.34+.07*ss(23.6,25.9,t)]); q={}; c3=S.albedo(1)*np.float32([.62,.58,.56]); S.arm(q,c3,1.,'arm3',pos=S.D['old']*np.float32([1,1,1])+off); o['arm3']=q['arm2'] if 'arm2' in q else q['arm3']
    if C is not None and len(C[0]): Vv,Ff=S.ink_mesh(C,.00026 if t<4.7 or t>35 else .00022); o['ink']=Z.shape('ink',Vv,Ff,None,S.INK())
    if 3.25<t<9.4: crowd(o,t); o['top']=mi.load_dict({'type':'rectangle','to_world':T().look_at([1.3,-.6,-1.0],[.1,0,-1.6],[0,0,1]).scale(1.0),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(a*1.5*se(3.3,4.6,t)) for a in(1.,.88,.74)]}}})
    dist=float(np.linalg.norm(cam[0]-cam[1])); im,a=S.render(o,cam,fov,W,H,spp,lens=.0032 if dist<.8 else .004,focus=max(.05,dist-.008),seed=seed,guides=True)
    sc=-.07+.40*se(24.55,28.9,t) if 24.3<t<33.6 else None
    if sc is not None:                                                # mint line: what is under the skin
        _,a=S.render({'arm':o['arm']},cam,fov,W,H,12,seed=seed,guides=True,depth=1); cv=np.clip(np.linalg.norm(a[...,6:9],axis=2)/.86,0,1); cv_=np.maximum(cv,.05); gb=cv2.GaussianBlur; a=a.copy(); w_=gb(np.float32(cv),(0,0),W/1080*1.3)+1e-3; a[...,9]=gb(np.ascontiguousarray(a[...,9]),(0,0),W/1080*1.3)/w_*cv; a[...,10]=gb(np.ascontiguousarray(a[...,10]),(0,0),W/1080*1.3)/w_*cv; u=a[...,9]/cv_; v=a[...,10]/cv_; on=np.clip(cv*1.05,0,1); X=A0+u*(A1-A0); G=xmap(t); gl=map_coordinates(G,[np.clip(v*G.shape[0],0,G.shape[0]-1),np.clip(u*G.shape[1],0,G.shape[1]-1)],order=1)*on; off=1-se(32.3,33.3,t); e=W*.0008; k=on*ss(sc+.0006,sc-.0006,X)*off; nz=np.abs(a[...,8])/cv_; rim=(1-np.clip(nz,0,1))**1.6
        x=im*.13+(rim*.30)[...,None]*Z.MINT*.7+gl[...,None]*np.float32([.55,1.0,.88])*1.15+cv2.GaussianBlur(np.float32(gl),(0,0),W*.008)[...,None]*Z.MINT*.5; im=im*(1-k[...,None])+np.float32(x)*k[...,None]; ln=np.exp(-np.abs(X-sc)/.0005)*on*(1-ss(28.6,29.0,t)); im=im+(np.float32(ln)[...,None]+cv2.GaussianBlur(np.float32(ln),(0,0),W*.01)[...,None]*.8)*np.float32(Z.MINT)*1.2
    g=cv2.GaussianBlur(np.maximum(im-1.1,0),(0,0),W*.02); return Z.tone(np.float32(im+.2*g),1.15)
def hm(): return {'line':cv2.resize(heart()['line'],(2400,2400))}
def _hair_shift(h,o,P2,uv): 
    p=f'{Z.TMP}/hair_{os.getpid()}.txt'; s=[l for l in open(p).read().split('\n')]; open(p,'w').write('\n'.join((lambda v:'%s %.6f %s %s'%(v[0],float(v[1])+OLD[1],v[2],v[3]))(l.split()) if l else '' for l in s)); o['hair2']=mi.load_dict({'type':'bsplinecurve','filename':p,'bsdf':{'type':'principled','base_color':{'type':'rgb','value':[.46,.44,.41]},'roughness':.4,'specular':.5}})
def cross(t,P,P2,uv):                                                 # your ink goes over to them
    r=np.random.default_rng(77); n=150; pk=np.argwhere(heart()['line'][::4,::4]>.6)[:,::-1]*4/N; i=r.integers(len(pk),size=n); p=pk[i]; q=np.stack([AT[0]+(.5-p[:,1])*SP,-AT[1]-(p[:,0]-.5)*SP],1); A,Na=skinpt(P,uv,q); B,Nb=skinpt(P2,uv,q); B=B+np.array(OLD); d=r.random(n)*.45; v=((t-35.95)/1.75-d)/.55; ok=(v>0)&(v<1.25); A,B,Na,Nb,v=A[ok],B[ok],Na[ok],Nb[ok],v[ok]; h=(.030+.035*r.random(n))[ok]; w=.0007+.0015*(r.random(n)[ok])**2
    if not len(A): return None
    f=lambda u:(lambda k:A*(1-k)+B*k+(Na*(1-k)+Nb*k)*4*k*(1-k)*h[:,None])(np.clip(u,0,1)[:,None]); C=[[],[],[],[]]
    for s in range(6): a_,b_=v-.014*s,v-.014*(s+1); C[0].append(f(a_));C[1].append(f(b_));C[2].append(w*(1.25-.17*s));C[3].append(w*(1.25-.17*(s+1)))
    return tuple(np.concatenate(c).astype(np.float32) for c in C)
if __name__=='__main__':
    opt=lambda k,q:type(q)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else q
    if sys.argv[1]=='still':
        W=opt('--w',270); I=[]
        for x in sys.argv[2].split(','): t0=time.time(); im=frame(float(x),W,W*16//9,opt('--spp',12)).copy(); cv2.putText(im,x,(6,20),0,.6,(0,0,255),2); I.append(im); print(x,round(time.time()-t0,1),flush=True)
        n=min(opt('--n',8),len(I)); I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,93])
    elif sys.argv[1]=='world':
        OD=sys.argv[2]; W=opt('--w',1080); pi,pn=map(int,opt('--part','0/1').split('/')); os.makedirs(OD,exist_ok=True); rg=[tuple(map(float,x.split('-'))) for x in opt('--range','').split(',') if x]; L=[i for i in range(0,round(END*60),opt('--every',1)) if not rg or any(a<=i/60<b for a,b in rg)][pi::pn]
        for i in L:
            p=f'{OD}/{i:05d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p,frame(i/60,W,W*16//9,opt('--spp',12),i),[1,96]); print(i,flush=True)
    elif sys.argv[1]=='comp':                                          # frames -> one mp4, dust in the light
        import subprocess; WD,OUT=sys.argv[2],sys.argv[3]; n=round(END*60); q=f'{WD}/list.txt'; ev=opt('--every',1); open(q,'w').write(''.join(f"file '{os.path.abspath(WD)}/{min(i-i%ev,(n-1)-(n-1)%ev):05d}.jpg'\nduration {1/60:.8f}\n" for i in range(n+2)))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',q,'-stream_loop','-1','-i',opt('--dust','/home/claude/w78/take/dust.mp4'),'-filter_complex',"[0:v]scale=1080:1920:flags=lanczos,fps=60,format=gbrp[a];[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=60,eq=brightness=-.04:contrast=1.1,format=gbrp,colorchannelmixer=rr=.34:gg=.31:bb=.27[b];[a][b]blend=all_mode=screen:shortest=1,format=yuv420p[v]",'-map','[v]','-t',str(END),'-r','60','-c:v','libx264','-preset','medium','-crf','14','-g','30','-bf','0',f'{OUT}/film.mp4'],check=True)

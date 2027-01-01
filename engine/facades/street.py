"""FACADES (xr077): a street where every house has a face. The smiling ones are plywood fronts held up from behind; behind each front stands a sad house.
Everything is procedural geometry, path traced with Mitsuba 3 + OIDN; textures and skies from Poly Haven (CC0). Street along X, fronts look to -Y, up +Z, metres."""
import os,numpy as np,cv2,mitsuba as mi
mi.set_variant('scalar_rgb'); T=mi.ScalarTransform4f
PH=os.environ.get('XR_PH','/home/claude/w77/ph'); TMP=os.environ.get('XR_TMP','/tmp/fac'); os.makedirs(TMP,exist_ok=True)
W2,HW,HP=2.1,6.3,8.9                                                  # half width, wall height, peak
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def ply(name,V,F,uv=None,smooth=False):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int64); uv=np.zeros((len(V),2),np.float32) if uv is None else np.asarray(uv,np.float32)
    if not smooth: V=V[F].reshape(-1,3); uv=uv[F].reshape(-1,2); F=np.arange(len(V)).reshape(-1,3)
    e=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],e) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    p=f'{TMP}/{name}.ply'
    with open(p,'wb') as f:
        f.write((f'ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\n'+''.join(f'property float {k}\n' for k in('x','y','z','nx','ny','nz','u','v'))+f'element face {len(F)}\nproperty list uchar uint vertex_indices\nend_header\n').encode()); f.write(np.hstack([V,N,uv]).astype('<f4').tobytes()); q=np.empty(len(F),dtype=[('n','u1'),('i','<u4',3)]); q['n']=3; q['i']=F; f.write(q.tobytes())
    return p
class M:                                                              # a small mesh builder; uv in metres
    def __init__(s): s.V=[];s.F=[];s.U=[];s.n=0
    def add(s,V,F,U): s.V.append(np.float32(V)); s.F.append(np.int64(F)+s.n); s.U.append(np.float32(U)); s.n+=len(V); return s
    def box(s,c,h,R=None):                                            # centre, half sizes, 3x3
        c,h=np.float32(c),np.float32(h)
        for a in range(3):
            for g in(-1,1):
                b,d=(a+1)%3,(a+2)%3; q=np.zeros((4,3),np.float32); q[:,a]=g; q[:,b]=[-1,1,1,-1]; q[:,d]=[-1,-1,1,1]; P=q*h; L=max((b,d),key=lambda k:h[k]); S=b if L==d else d; U=np.stack([P[:,S],P[:,L]],1)+c[[S,L]]; P=P if R is None else P@np.float32(R).T; s.add(P+c,[[0,1,2],[0,2,3]] if g>0 else [[0,2,1],[0,3,2]],U)
        return s
    def beam(s,a,b,w,t):                                              # a timber from a to b
        a,b=np.float32(a),np.float32(b); z=b-a; L=np.linalg.norm(z); z/=L; x=np.cross(z,[0,0,1.] if abs(z[2])<.95 else [1.,0,0]); x/=np.linalg.norm(x); y=np.cross(z,x); return s.box((a+b)/2,(w/2,t/2,L/2),np.stack([x,y,z],1))
    def poly(s,P,y0,y1):                                              # a convex outline in xz, extruded in y
        P=np.float32(P); n=len(P); A=np.stack([P[:,0],np.full(n,y0),P[:,1]],1); B=A.copy(); B[:,1]=y1; f=[[0,i,i+1] for i in range(1,n-1)]; s.add(A,f,P); s.add(B,[x[::-1] for x in f],P)
        for i in range(n): j=(i+1)%n; s.add([A[i],A[j],B[j],B[i]],[[0,2,1],[0,3,2]],[[0,0],[1,0],[1,.1],[0,.1]])
        return s
    def strip(s,A,B,y0,y1):                                           # a band between two curves in xz, extruded
        A,B=np.float32(A),np.float32(B); n=len(A); q=lambda P,y:np.stack([P[:,0],np.full(n,y),P[:,1]],1)
        for P,Q,g in((q(A,y0),q(B,y0),0),(q(A,y0),q(A,y1),1),(q(B,y0),q(B,y1),0),(q(A,y1),q(B,y1),1)):
            i=np.arange(n-1); F=np.concatenate([np.stack([i,i+1,i+n+1],1),np.stack([i,i+n+1,i+n],1)]); s.add(np.concatenate([P,Q]),F if g else F[:,::-1],np.concatenate([P,Q])[:,[0,2]])
        return s
    def warp(s,f): s.V=[f(v) for v in s.V]; return s
    def save(s,name): return ply(name,np.concatenate(s.V),np.concatenate(s.F),np.concatenate(s.U))
# ---------------------------------------------------------------- materials
def _im(k): return cv2.imread(f'{PH}/{k}.jpg').astype(np.float32)/255
def _save(n,a): p=f'{TMP}/{n}.png'; cv2.imwrite(p,np.uint8(np.clip(a,0,1)*255+.5)); return p
_m={}
def siding(col,age,N=1536):
    """painted clapboard, 2.2 m per tile: age 0 = fresh paint, 1 = the same paint after years"""
    key='sd_%02x%02x%02x_%d'%(*[int(255*c) for c in col],int(age*100))
    if key in _m: return _m[key]
    y,x=np.mgrid[0:N,0:N]/N; n=14; v=(1-y)*n; f=v%1; lap=f**1.0; edge=ss(.0,.06,f); g=cv2.resize(_im('weathered_planks_diff'),(N,N)).mean(2); g=g/g.mean(); pe=cv2.resize(_im('wood_peeling_paint_weathered_diff'),(N,N)); pl=pe.mean(2); hv=cv2.cvtColor(pe,cv2.COLOR_BGR2HSV)[...,1]
    c=np.float32(col)[::-1]; seed=np.random.default_rng(5).random(n)[np.int32(v)%n]; base=c*(1+.05*(seed-.5))[...,None]*(1+.07*(g-1))[...,None]*(.60+.40*edge)[...,None]
    lo=sum(a*cv2.resize(np.random.default_rng(3+j).random((m,m)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC) for j,(a,m) in enumerate(((.5,6),(.3,17),(.2,48)))); wood=cv2.resize(_im('weathered_planks_diff'),(N,N)).mean(2,keepdims=True)*np.float32([.92,1.,1.06])*1.25; bare=ss(.72,.78,cv2.GaussianBlur(g,(0,0),2)*.30+lo*.72+.07*(1-f))*age
    dirt=(1-.35*age*ss(.3,.9,lo[::-1]))[...,None]; a=(base*(1-.25*age)*dirt)*(1-bare[...,None])+wood*bare[...,None]*dirt*.8; h=lap*.85-.18*bare+.04*(g-1)
    _m[key]=(_save(key+'_c',a**(1/1.0)),_save(key+'_h',h*.8+.1)); return _m[key]
def tex(k,rep,rough=.8,bump=0.,tint=None,spec=.3):
    f=f'{PH}/{k}_diff.jpg'
    if tint is not None:
        q=_save(f'{k}_{abs(hash(tuple(tint)))%9999}',_im(k+'_diff')*np.float32(tint)[::-1]); f=q
    b={'type':'principled','base_color':{'type':'bitmap','filename':f,'to_uv':T().scale([rep,rep,1])},'roughness':rough,'specular':spec}
    return {'type':'twosided','b':{'type':'bumpmap','t':{'type':'bitmap','raw':True,'filename':f'{PH}/{k}_disp.jpg','to_uv':T().scale([rep,rep,1])},'scale':bump,'b':b} if bump else b}
def paint(c,rough=.45,spec=.5): return {'type':'twosided','b':{'type':'principled','base_color':{'type':'rgb','value':[float(x) for x in c]},'roughness':rough,'specular':spec}}
def wall(col,age):
    a,b=siding(col,age); s=T().scale([1/2.2,1/2.2,1]); return {'type':'twosided','b':{'type':'bumpmap','t':{'type':'bitmap','raw':True,'filename':b,'to_uv':s},'scale':.10,'b':{'type':'principled','base_color':{'type':'bitmap','filename':a,'to_uv':s},'roughness':.5+.35*age,'specular':.4}}}
def glow(c,k): return {'type':'area','radiance':{'type':'rgb','value':[float(x*k) for x in c]}}
WARM,COLD,CREAM=(1.,.66,.30),(.30,.48,.78),(.86,.83,.76)
# ---------------------------------------------------------------- the face
def mouth(k,w=1.16,z=2.92,n=40):                                      # k: 1 a wide smile ... -1 a deep frown
    x=np.linspace(-1,1,n); c=.62*k; mid=c*(x**2-.5)*1.; th=(.10+.50*abs(k)**.7)*(1-np.abs(x)**2.6)**.75+.03; flat=.5+.5*np.clip(abs(k),0,1); up=np.where(k>=0,mid*(1-.62*flat)+c*.25*flat,mid)+th*.30; lo=up-th
    if k<0: up=mid*.95+th*.42; lo=up-th*.72
    return np.stack([x*w,z+up],1),np.stack([x*w,z+lo],1)
def face(out,key,k,lid,brow,gaze,y=0.,look=(1.,),trim=None,light=WARM,power=2.2,pupil=.20,tilt=0.,lash=True):
    """adds the parts of one face in front of the wall plane y. k smile, lid 0 open..1 shut, brow>0 kind, <0 worried, gaze (x,z) in -1..1"""
    tr=trim or paint(CREAM); fr,gl,dk,bl=M(),M(),M(),M(); ya=y-.10
    a,b=mouth(k); gl.strip(a,b,y-.02,y-.015); m=.085
    for P,Q in((a+[0,m],a-[0,.0]),(b+[0,.0],b-[0,m])): fr.strip(P,Q,ya,y)
    L=len(a)
    for u in(.14,.26,.38,.5,.62,.74,.86): i=int(u*(L-1)); fr.beam((a[i,0],y-.05,a[i,1]),(b[i,0],y-.05,b[i,1]),.045,.05)
    for s in(-1,1): fr.box((s*1.19,y-.05,(a[0,1]+b[0,1])/2 if s<0 else (a[-1,1]+b[-1,1])/2),(.075,.06,.12))
    for s in(-1,1):                                                   # eyes: a sash window, a round shade for the pupil, a roller blind for the lid, a small roof for the brow
        cx,cz,hw,hh=s*.98,4.85,.50,.62; gl.box((cx,y-.012,cz),(hw,.006,hh))
        for c,h in(((cx-hw-.05,ya+.05,cz),(.06,.055,hh+.10)),((cx+hw+.05,ya+.05,cz),(.06,.055,hh+.10)),((cx,ya+.05,cz+hh+.05),(hw+.10,.055,.06)),((cx,ya+.02,cz-hh-.06),(hw+.17,.10,.055))): fr.box(c,h)
        g=(cx+gaze[0]*.22,cz-.06+gaze[1]*.26); t=np.linspace(0,2*np.pi,28,endpoint=False); dk.poly(np.stack([g[0]+pupil*np.cos(t),g[1]+pupil*1.12*np.sin(t)],1),y-.045,y-.03)
        h=(lid[0 if s<0 else 1] if np.ndim(lid) else lid)*hh*2
        if h>.01: bl.box((cx,y-.062,cz+hh-h/2),(hw,.008,h/2)); fr.box((cx,y-.066,cz+hh-h),(hw,.016,.022))
        ang=-s*brow*.42; c,d=np.cos(ang),np.sin(ang); R=np.array([[c,0,d],[0,1,0],[-d,0,c]]); fr.box((cx,y-.19,cz+hh+.30+.05*abs(brow)),(hw+.20,.20,.055),R)
    o=lambda n,m_,b,**q: out.__setitem__(f'{key}{n}',{'type':'ply','filename':m_.save(f'{key}{n}'),'bsdf':b,**q})
    o('fr',fr,tr); o('gl',gl,paint((.02,.02,.02)),emitter=glow(light,power)); o('dk',dk,paint((.012,.014,.02),.25)); bl.n and o('bl',bl,paint((.55,.50,.42) if power>1 else (.30,.32,.36),.8))
    return out
def door(col,y=0.,old=False):
    d,f=M(),M(); d.box((0,y-.03,1.0),(.46,.03,1.0)); f.box((-.54,y-.06,1.02),(.08,.06,1.10)); f.box((.54,y-.06,1.02),(.08,.06,1.10)); f.box((0,y-.06,2.10),(.66,.08,.085)); f.box((0,y-.35,.09),(.85,.35,.09)); f.box((0,y-.55,.03),(1.0,.55,.045))
    for z in(.50,1.45): f.box((0,y-.07,z),(.30,.012,.33 if z>1 else .28))
    return d,f
OUT=[(-W2,0),(W2,0),(W2,HW),(0,HP),(-W2,HW)]
def trim(y,t=.13):                                                    # corner boards and the sloping edge of the roof
    m=M()
    for s in(-1,1): m.box((s*(W2-.07),y-.03,HW/2),(.09,.035,HW/2)); m.beam((s*(W2+.28),y-.10,HW-.36),(0,y-.10,HP+.04),.24,.30)
    t=np.linspace(0,2*np.pi,30); m.strip(np.stack([.36*np.cos(t),7.05+.36*np.sin(t)],1),np.stack([.27*np.cos(t),7.05+.27*np.sin(t)],1),y-.08,y); return m
def front(key,col,k=1.,lid=.10,brow=-.22,gaze=(0,0),dcol=(.55,.10,.07),back=True,age=0.,power=2.2,light=WARM):
    """a smiling front: 18 mm of plywood, painted on one side, timber and braces on the other"""
    o={}; o[key+'w']={'type':'ply','filename':M().poly(OUT,0,.004).save('fw'),'bsdf':wall(col,age)}; o[key+'t']={'type':'ply','filename':trim(0).save('ft'),'bsdf':paint(CREAM)}
    d,f=door(dcol); o[key+'d']={'type':'ply','filename':d.save('fd'),'bsdf':paint(dcol,.3)}; o[key+'f']={'type':'ply','filename':f.save('ff'),'bsdf':paint(CREAM)}; face(o,key,k,lid,brow,gaze,light=light,power=power)
    if back:
        o[key+'p']={'type':'ply','filename':M().poly(OUT,.006,.030).save('fp'),'bsdf':tex('plywood',.42,.75,tint=(1.15,1.0,.82))}; b=M(); z=np.linspace(.3,HW,5)
        for x in(-W2+.06,-.72,.72,W2-.06): b.box((x,.075,(HW if abs(x)>1 else 7.7)/2),(.045,.045,(HW if abs(x)>1 else 7.7)/2))
        for h in z: b.box((0,.075,h),(W2,.045,.045))
        for x in(-1.55,0,1.55): b.beam((x,.10,5.3),(x,2.55,.05),.09,.07); b.beam((x,.10,2.7),(x,1.35,2.55),.07,.05); b.box((x,1.35,.045),(.07,1.30,.045))
        o[key+'b']={'type':'ply','filename':b.save('fb'),'bsdf':tex('brown_planks_09',.9,.8,tint=(1.5,1.35,1.15))}; s=M(); r=np.random.default_rng(2)
        g,G=ball(18); 
        for x in(-1.55,0,1.55):
            for j in range(3): s.add(g*np.float32([.30,.17,.10])*(1+.12*np.sin(g[:,[1]]*5))+np.float32([x+.04*j,2.45+.02*j,.10+.15*j]),G,g[:,:2])
        o[key+'s']={'type':'ply','filename':ply('fs',np.concatenate(s.V),np.concatenate(s.F),None,True),'bsdf':paint((.34,.29,.20),.95,.1)}
    return o
def ball(n):
    u=np.linspace(0,np.pi,n); v=np.linspace(0,2*np.pi,2*n); U,V=np.meshgrid(u,v,indexing='ij'); P=np.stack([np.sin(U)*np.cos(V),np.sin(U)*np.sin(V),np.cos(U)],-1).reshape(-1,3); i=np.arange(n*2*n).reshape(n,2*n); a,b,c,d=[q.ravel() for q in(i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:])]; return P.astype(np.float32),np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])
def house(key,col,age=1.,k=-.85,lid=.42,brow=-.8,gaze=(0,-.5),dcol=(.16,.17,.19),power=.55,light=COLD,depth=7.5,sag=1.,y0=0.):
    """a whole house: walls, roof, chimney. age/sag 1 = tired; 0 = new"""
    s=.9 if sag else 1.; f=lambda V:V+np.stack([.10*sag*np.sin(V[:,2]*.45)*(V[:,2]/9),0*V[:,0],-.22*sag*np.exp(-((V[:,1]-y0-depth*.5)/2.4)**2)*ss(6,9,V[:,2])-.05*sag*ss(-2,2,V[:,0])*V[:,2]/6],1).astype(np.float32)
    w=M(); w.poly(OUT,y0,y0+.01)
    for g in(-1,1): w.add([(g*W2,y0,0),(g*W2,y0+depth,0),(g*W2,y0+depth,HW),(g*W2,y0,HW)],[[0,1,2],[0,2,3]],[(0,0),(depth,0),(depth,HW),(0,HW)])
    w.poly(OUT,y0+depth,y0+depth+.01); r=M(); n=24; L=np.hypot(W2+.35,HP-HW+.45)
    for g in(-1,1):
        yy=np.linspace(y0-.30,y0+depth+.3,n); A=np.stack([np.zeros(n),yy,np.full(n,HP+.10)],1); B=np.stack([np.full(n,g*(W2+.38)),yy,np.full(n,HW-.40)],1); i=np.arange(n-1); F=np.concatenate([np.stack([i,i+1,i+n+1],1),np.stack([i,i+n+1,i+n],1)]); r.add(np.concatenate([A,B]),F,np.concatenate([np.stack([yy,np.zeros(n)],1),np.stack([yy,np.full(n,L)],1)]))
    c=M().box((1.1,y0+depth*.62,8.6),(.34,.34,1.15)); t=trim(y0); d,fr=door(dcol,y0); o={}
    for nme,m,b in(('w',w,wall(col,age)),('r',r,tex('roof_slates_02',.34,.75,.06,tint=(.72,.74,.82) if age>.3 else (1.1,.9,.8))),('c',c,tex('weathered_planks',.5,tint=(.9,.5,.4))),('t',t,paint(np.float32(CREAM)*(1-.45*age),.8)),('d',d,paint(dcol,.6)),('f',fr,paint(np.float32(CREAM)*(1-.5*age),.8))): o[key+nme]={'type':'ply','filename':m.warp(f).save('h%d%s'%(int(age*9+sag),nme)),'bsdf':b}
    face(o,key,k,lid,brow,gaze,y=y0,trim=paint(np.float32(CREAM)*(1-.45*age),.75),light=light,power=power); return o
# ---------------------------------------------------------------- the street
_hg=None
def hedge(name,L,h,d,seed=1):
    r=np.random.default_rng(seed); m=M(); n=int(L*h*260); P=np.stack([r.uniform(-L/2,L/2,n),r.uniform(-d/2,d/2,n),r.uniform(0,h,n)],1); q=np.abs(P/np.array([L/2,d/2,h/2])-np.array([0,0,1])); P=P[q.max(1)>.72]; n=len(P); a=r.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(a,r.normal(size=(n,3))); b/=np.linalg.norm(b,axis=1,keepdims=True); s=r.uniform(.035,.07,(n,1)); V=np.stack([P-a*s,P+b*s*.5,P+a*s,P-b*s*.5],1).reshape(-1,3); i=np.arange(n)[:,None]*4; return ply(name,V,np.concatenate([i+[0,1,2],i+[0,2,3]]),None)
def ground(y_lawn=-3.2,wide=700.):
    o={}; q=lambda n,y0,y1,z,b:o.__setitem__(n,{'type':'ply','filename':ply(n,[(-wide,y0,z),(wide,y0,z),(wide,y1,z),(-wide,y1,z)],[[0,1,2],[0,2,3]],[(-wide,y0),(wide,y0),(wide,y1),(-wide,y1)]),'bsdf':b})
    q('g_lawn',y_lawn,900,0.,tex('leafy_grass',.45,.95,.05,tint=(.56,.86,.44))); q('g_walk',y_lawn-1.7,y_lawn,.02,tex('concrete_pavement',.33,.9,.03,tint=(1.25,1.2,1.12))); q('g_road',y_lawn-9.5,y_lawn-1.85,-.12,tex('asphalt_02',.25,.9,.03)); q('g_far',y_lawn-500,y_lawn-9.5,0.,tex('leafy_grass',.45,.95,tint=(.56,.86,.44)))
    o['g_curb']={'type':'ply','filename':M().box((0,y_lawn-1.77,-.04),(wide,.08,.075)).save('curb'),'bsdf':paint((.62,.60,.56),.9)}; return o
def denoise(c,a,n): import pyoidn; return np.asarray(pyoidn.denoise(c,a,n,hdr=True))
def rays(cam,fov,W,H):
    o,t=map(lambda v:np.array(v,float),cam); f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(fov/2)); x=(np.arange(W)+.5-W/2)/(H/2)*k; y=-(np.arange(H)+.5-H/2)/(H/2)*k; D=f+x[None,:,None]*r+y[:,None,None]*u; return o,D/np.linalg.norm(D,axis=2,keepdims=True)
def render(objs,cam,fov,W,H,spp=8,env='qwantani_late_afternoon_puresky',az=0.,light=1.,lens=0.,focus=10.,depth=4,seed=0):
    """linear picture, depth (0 = sky)"""
    o,t=cam; d={'type':'scene','integrator':{'type':'aov','aovs':'dd:depth,al:albedo,nn:sh_normal','img':{'type':'path','max_depth':depth}},'env':memo(('env',env,round(az,2),round(light,3)),lambda:mi.load_dict({'type':'envmap','filename':f'{PH}/{env}_4k.hdr','scale':light,'to_world':T().rotate([0,0,1],az).rotate([1,0,0],90)}))}
    G={id(v['g']):v['g'] for v in objs.values() if isinstance(v,dict) and v.get('type')=='instance'}; d.update({f'zz{i}':g for i,g in enumerate(G.values())}); d.update(objs); d['sensor']={'type':'thinlens' if lens else 'perspective','fov':fov,'fov_axis':'y','near_clip':.02,'far_clip':2000,'to_world':T().look_at(origin=[float(x) for x in o],target=[float(x) for x in t],up=[0,0,1]),'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'},'sampler':{'type':'independent','sample_count':spp},**({'aperture_radius':lens,'focus_distance':focus} if lens else {})}
    a=np.array(mi.render(mi.load_dict(d),spp=spp,seed=seed)).astype(np.float32); c=np.minimum(np.nan_to_num(a[...,:3]),40); return np.nan_to_num(denoise(np.ascontiguousarray(c),np.ascontiguousarray(a[...,4:7]),np.ascontiguousarray(a[...,7:10]))),a[...,3]
def tone(c,ex=1.):
    c=np.maximum(c*ex,0); L=c.max(2,keepdims=True); K=np.where(L>.5,.5+.52*(1-np.exp(-np.log2(np.maximum(L,.5)/.5)*.60)),L); c=c*K/np.maximum(L,1e-5); return np.ascontiguousarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255+.5)[...,::-1])

# ---------------------------------------------------------------- everything that does not change is loaded once
_mm={}
def memo(k,f,cap=900):
    if k not in _mm:
        if len(_mm)>cap: [_mm.pop(q) for q in list(_mm)[:300] if q[0]=='face']
        _mm[k]=f()
    return _mm[k]
def load(o):                                                          # dict of parts -> a shape group and its panes of light
    sub=lambda v:{**{a:b for a,b in v.items() if a!='bsdf'},'bsdf':memo(('b',repr(v['bsdf'])),lambda:mi.load_dict(v['bsdf']))}
    return mi.load_dict({'type':'shapegroup',**{k.replace('.','_').replace('-','m'):sub(v) for k,v in o.items() if 'emitter' not in v}}),[v for v in o.values() if 'emitter' in v]
FACEKEYS=('fr','gl','dk','bl')
def put(o,k,kind,col,A,face_=None,**q):
    """kind 'front' | 'house'; A: transform; face_: k, lid, brow, gaze, power, light"""
    st=memo(('st',kind,tuple(col),repr(sorted(q.items()))),lambda:load({n:v for n,v in(front('q',col,**q) if kind=='front' else house('q',col,**q)).items() if n[1:] not in FACEKEYS})[0]); o[k]={'type':'instance','to_world':A,'g':st}
    if face_ is None: return
    f=dict(face_); f.update({a:tuple(np.round(f[a],2)) if np.ndim(f[a]) else round(float(f[a]),2) for a in('k','lid','brow','gaze','power') if a in f}); tr=f.pop('old',0.); y=f.pop('y',0.); warp=kind=='house' and q.get('sag',1.)
    def mk():
        key='v%d'%len(_mm); d=face({},key,y=y,trim=paint(np.float32(CREAM)*(1-.45*tr),.5+.25*tr),**f); g,p=load(d); return g,p[0]['filename']
    g,pane=memo(('face',repr(sorted(f.items())),y,tr),mk); o[k+'f']={'type':'instance','to_world':A,'g':g}; o[k+'l']={'type':'ply','filename':pane,'to_world':A,'bsdf':memo(('b','pane'),lambda:mi.load_dict(paint((.02,.02,.02)))),'emitter':glow(f.get('light',WARM),f.get('power',2.2))}
def window_wall(o,k,A,shut,light,power,cols=5,rows=3,col=(.50,.60,.70),age=1.,up=0.,t=0.):
    """the side of a house with cols x rows windows; shut[i] 0..1 = how far its two shutters have closed"""
    W,H=6.2,9.6; dx,dz=W/cols,2.75; o[k+'w']={'type':'ply','filename':M().box((0,.05,H/2),(W/2+4,.05,H/2+5)).save('ww'),'to_world':A,'bsdf':memo(('b','ww',tuple(col),age),lambda:mi.load_dict(wall(col,age)))}; gl,fr,sh,ob=M(),M(),M(),M(); r=np.random.default_rng(4)
    for i in range(cols*rows):
        cx=(i%cols-(cols-1)/2)*dx; cz=H-1.9-(i//cols)*dz; w,h=.36,.74; gl.box((cx,-.012,cz),(w,.006,h)); [fr.box(c,q) for c,q in(((cx-w-.05,-.06,cz),(.055,.06,h+.10)),((cx+w+.05,-.06,cz),(.055,.06,h+.10)),((cx,-.06,cz+h+.05),(w+.1,.06,.055)),((cx,-.09,cz-h-.06),(w+.16,.09,.05)),((cx,-.03,cz),(.018,.015,h)),((cx,-.03,cz+.1),(w,.015,.018)))]
        m=[1,-1,1,-1,1,1,-1][i%7]; L=(.17+.05*(i%3))*(1-up)*m; hz=cz-.06-.16*(1-up)+.06*up; th=np.linspace(0,2*np.pi,24,endpoint=False); ob.poly(np.stack([cx+L+.125*np.cos(th),hz+.155*np.sin(th)],1),-.030,-.020); ph=np.linspace(0,np.pi,16); ob.poly(np.concatenate([np.stack([cx+L*.35+.255*np.cos(ph),cz-h+.20+(.30+.05*up)*np.sin(ph)**.75],1),[(cx+L*.35-.255,cz-h),(cx+L*.35+.255,cz-h)]]),-.030,-.020)   # somebody inside: head down on a bad day, head up on a good one
        a=(1-shut[i])*np.radians(172)
        for s in(-1,1):
            R=np.array([[np.cos(a),s*np.sin(a),0],[-s*np.sin(a),np.cos(a),0],[0,0,1.]]); hinge=np.array([cx+s*(w+.03),-.135,cz]); c=np.array([-s*(w/2+.008),0,0]); 
            sh.box(hinge+R@c,(w/2,.018,h+.03),R); 
            for q in np.linspace(-h+.10,h-.10,9): sh.box(hinge+R@(c+np.array([0,-.026 if 1 else 0,q])),(w/2-.05,.012,.035),R)
    lid=.46-.34*up+.5*float(np.exp(-(((t*.9)%3.1-1.5)/.08)**2)); bl,dk=M(),M()                    # the eyes of the house, above its windows
    for s in(-1,1):
        ex,ez,hw,hh=s*1.15,10.05,.62,.60; gl.box((ex,-.012,ez),(hw,.006,hh)); [fr.box(c,q) for c,q in(((ex-hw-.06,-.06,ez),(.07,.06,hh+.10)),((ex+hw+.06,-.06,ez),(.07,.06,hh+.10)),((ex,-.06,ez+hh+.06),(hw+.1,.06,.07)),((ex,-.09,ez-hh-.06),(hw+.18,.09,.06)))]
        th=np.linspace(0,2*np.pi,28,endpoint=False); dk.poly(np.stack([ex+.12*np.sin(t*1.1)+.23*np.cos(th),ez-.20+.14*up+.26*np.sin(th)],1),-.045,-.03); q=lid*2*hh; bl.box((ex,-.062,ez+hh-q/2),(hw,.008,q/2)); fr.box((ex,-.066,ez+hh-q),(hw,.016,.025)); an=s*.36*(1-.7*up); c_,s_=np.cos(an),np.sin(an); fr.box((ex,-.19,ez+hh+.34),(hw+.22,.20,.06),np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]))
    o[k+'e']={'type':'ply','filename':dk.save('wd'),'to_world':A,'bsdf':paint((.012,.014,.02),.25)}; o[k+'b']={'type':'ply','filename':bl.save('wb'),'to_world':A,'bsdf':paint((.36,.37,.39),.8)}
    o[k+'g']={'type':'ply','filename':gl.save('wg'),'to_world':A,'bsdf':paint((.02,.02,.02)),'emitter':glow(light,power)}; o[k+'o']={'type':'ply','filename':ob.save('wo'),'to_world':A,'bsdf':paint((.03,.035,.05),.9)}; o[k+'f']={'type':'ply','filename':fr.save('wf'),'to_world':A,'bsdf':paint(np.float32(CREAM)*.8,.7)}; o[k+'s']={'type':'ply','filename':sh.save('ws'),'to_world':A,'bsdf':paint((.13,.20,.24),.6)}
def project(cam,fov,W,H,p):
    o,t=map(lambda v:np.array(v,float),cam); f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=np.array(p,float)-o; z=q@f; k=(H/2)/np.tan(np.radians(fov/2)); return W/2+k*(q@r)/z,H/2-k*(q@u)/z,k/z,z

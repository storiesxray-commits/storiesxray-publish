"""THE LONG SOFA (xr079): one seat is one month. Our own modular sofa (procedural cushions, piping, woven cloth) path-traced with Mitsuba 3 + OIDN,
standing in a real field (Poly Haven HDRI, CC0) whose ground is projected so the camera can travel. Axis of the sofa = +Y, front = -X, up = +Z. Metres."""
import os,sys,numpy as np,cv2,mitsuba as mi
mi.set_variant('llvm_ad_rgb' if os.environ.get('XR_LLVM') else 'scalar_rgb'); T=mi.ScalarTransform4f
PH=os.environ.get('XR_PH','/home/claude/w79/ph'); TMP=os.environ.get('XR_TMP','/tmp/sofa'); os.makedirs(TMP,exist_ok=True)
S=.74                                                                 # one seat
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def vnoise(p,seed=0):
    r=np.random.default_rng(seed).random((64,64,64)).astype(np.float32); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+r[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return o*2-1
def sphere_box(n):                                                    # cube sphere grid: 6 faces, points in [-1,1]^3
    u=np.linspace(-1,1,n); U,W=np.meshgrid(u,u,indexing='ij'); P=[];F=[]
    for k,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        q=np.zeros((n,n,3)); q[...,ax]=sg; q[...,(ax+1)%3]=U*sg; q[...,(ax+2)%3]=W; P.append(q.reshape(-1,3)); i=np.arange(n*n).reshape(n,n); a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); F.append(np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])+k*n*n)
    return np.concatenate(P),np.concatenate(F)
def ply(name,V,F,uv):
    V=V.astype(np.float32); e=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],e) for k in range(3)]
    key=np.round(V*20000).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); M=np.zeros((inv.max()+1,3)); np.add.at(M,inv,N); N=M[inv]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12   # seams between faces are smooth
    p=f'{TMP}/{name}.ply'
    with open(p,'wb') as f:
        f.write((f'ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\n'+''.join(f'property float {k}\n' for k in('x','y','z','nx','ny','nz','u','v'))+f'element face {len(F)}\nproperty list uchar uint vertex_indices\nend_header\n').encode()); f.write(np.hstack([V,N,uv]).astype('<f4').tobytes()); q=np.empty(len(F),dtype=[('n','u1'),('i','<u4',3)]); q['n']=3; q['i']=F; f.write(q.tobytes())
    return p
def cushion(name,a,b,c,r=.055,crown=.05,wr=.006,seed=1,n=150,sit=0.,tile=.42):
    """a soft box (half sizes a,b,c; c = thickness): rounded, crowned in the middle, pinched corners, creases, dent where somebody sits"""
    q,F=sphere_box(n); B=np.array([a,b,c]); core=np.maximum(B-r,1e-4); p=np.sign(q)*(1-(1-np.abs(q))**1.0)*B; k=np.clip(p,-core,core); d=p-k; L=np.linalg.norm(d,axis=1,keepdims=True); V=k+np.where(L>1e-9,d/np.maximum(L,1e-9)*np.minimum(r,1),0)*(L>1e-9)
    V=np.where(L>1e-9,V,p); x,y,z=V[:,0]/a,V[:,1]/b,V[:,2]/c; m=(1-np.clip(np.abs(x),0,1)**3.2)*(1-np.clip(np.abs(y),0,1)**3.2); V[:,2]+=np.sign(z)*ss(.15,1,np.abs(z))*crown*m
    V[:,0]+=np.sign(x)*ss(.5,1,np.abs(x))*.012*(1-np.abs(y)**2); V[:,1]+=np.sign(y)*ss(.5,1,np.abs(y))*.010*(1-np.abs(x)**2)
    cor=np.abs(x*y)**3; w=vnoise(np.stack([x*2.1+seed,y*2.1,z*1.1],1)*1.3,seed)*.6+vnoise(np.stack([x*4.7+seed,y*4.7+3,z*2],1)*1.2,seed+1)*.4
    cr=np.sin((x*np.sign(y)+y*np.sign(x))*9+w*3)*cor; V[:,2]+=np.sign(z)*(wr*1.6*w*m+wr*1.1*cr*ss(.2,.9,np.abs(z)))
    if sit: V[:,2]-=sit*np.exp(-((x+.05)**2/.35+(y/.62)**2/.55)**1.3)*(z>0)+sit*.25*np.exp(-((np.hypot(x,y)-.78)/.16)**2)*np.sin(np.arctan2(y,x)*9+seed)*(z>0)*.5
    nx=np.abs(q); ax=np.argmax(nx,1); uv=np.where((ax==0)[:,None],V[:,[1,2]],np.where((ax==1)[:,None],V[:,[0,2]],V[:,[0,1]]))/tile; return ply(name,V,F,uv),V
def piping(name,a,b,z,r=.0068,n=420,cr=.055):                         # the cord sewn round the top edge
    t=np.linspace(0,2*np.pi,n,endpoint=False); e=.16; c,s=np.cos(t),np.sin(t); P=np.stack([a*np.sign(c)*np.abs(c)**e,b*np.sign(s)*np.abs(s)**e,np.full(n,z)],1); D=np.roll(P,-1,0)-np.roll(P,1,0); D/=np.linalg.norm(D,axis=1,keepdims=True); A=np.cross(D,[0,0,1.]); m=10; th=np.linspace(0,2*np.pi,m,endpoint=False); V=(P[:,None]+r*(A[:,None]*np.cos(th)[None,:,None]+np.array([0,0,1.])*np.sin(th)[None,:,None])).reshape(-1,3); i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,0); k=np.roll(i,-1,1); l=np.roll(j,-1,1); F=np.concatenate([np.stack([i.ravel(),j.ravel(),l.ravel()],1),np.stack([i.ravel(),l.ravel(),k.ravel()],1)]); L=np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1)); uv=np.stack([np.repeat(L,m)/.42,np.tile(th,n)*.02],1); return ply(name,V,F,uv)
def cloth(tint,key='poly_wool_herringbone',rep=1.,dark=1.):
    d=cv2.imread(f'{PH}/{key}_diff_2k.jpg').astype(np.float32)/255; g=d.mean(2,keepdims=True); g=g/g.mean(); d=np.clip((.35+.65*g)**1.25*np.float32(tint)[None,None,::-1]*dark,0,1); p=f'{TMP}/cl_{abs(hash((tuple(tint),key,dark)))%99991}.png'; cv2.imwrite(p,np.uint8(d**(1/2.2)*255))
    bm={'type':'bumpmap','arbitrary':{'type':'bitmap','raw':True,'filename':f'{PH}/{key}_disp_2k.jpg','to_uv':T().scale([rep,rep,1])},'scale':.0016,'bsdf':{'type':'principled','base_color':{'type':'bitmap','filename':p,'to_uv':T().scale([rep,rep,1])},'roughness':.92,'specular':.18,'sheen':.9,'sheen_tint':.6}}
    return {'type':'twosided','bsdf':bm}
BROWN=(.235,.135,.080)
_kit=None
def kit():
    global _kit
    if _kit: return _kit
    c={'type':'ref','id':'cloth'}; g={}
    for v in range(3):                                                # three different seats, so no two neighbours are twins
        sh,i={},0
        def add(p,tf=None,b=c):
            nonlocal i; sh[f's{i}']={'type':'ply','filename':p,'bsdf':b,**({'to_world':tf} if tf is not None else {})}; i+=1
        a,b_,h=.345,S/2-.004,.082; p,_=cushion(f'seat{v}',a,b_,h,seed=11+v,crown=.040+.006*v,sit=.0); add(p,T().translate([-.085,0,.40]).rotate([0,0,1],[0,.35,-.3][v]))
        add(piping(f'pa{v}',a+.006,b_+.002,.052),T().translate([-.085,0,.40])); add(piping(f'pb{v}',a+.006,b_+.002,-.056),T().translate([-.085,0,.40]))
        p,_=cushion(f'back{v}',.235,S/2-.006,.085,seed=31+v,crown=.060,wr=.010); B=T().translate([.262,0,.685]).rotate([0,1,0],-76).rotate([0,0,1],[.4,-.5,.2][v]); add(p,B); add(piping(f'pc{v}',.241,S/2-.004,.050),B)
        p,_=cushion(f'base{v}',.43,S/2,.170,seed=3,crown=.0,r=.02,wr=.0015,n=60); add(p,T().translate([.0,0,.150])); p,_=cushion(f'spine{v}',.33,S/2,.055,seed=4,crown=.0,r=.03,wr=.001,n=60); add(p,T().translate([.405,0,.47]).rotate([0,1,0],-80))
        g[f'mod{v}']={'type':'shapegroup',**sh}
    p,_=cushion('arm',.43,.095,.155,seed=8,crown=.022,r=.07,wr=.004,n=110); q=piping('parm',.437,.075,.10); g['arm']={'type':'shapegroup','a':{'type':'ply','filename':p,'bsdf':c,'to_world':T().translate([.0,0,.435])},'b':{'type':'ply','filename':p,'bsdf':c,'to_world':T().translate([.0,0,.245])},'e':{'type':'ply','filename':p,'bsdf':c,'to_world':T().translate([.0,0,.130])}}
    _kit=g; return g
def scene(seats,arms=(),extra=None,tint=BROWN,sun_az=0.,W=540,H=960,spp=16,cam=None,fov=52,env='spruit_sunrise_4k.hdr',light=1.):
    """seats: list of (y, dz, yaw, lean, variant); arms: list of y. cam=(origin,target)"""
    d={'type':'scene','integrator':{'type':'aov','aovs':'dd:depth,si:shape_index,al:albedo,nn:sh_normal','img':{'type':'path','max_depth':4}},'cloth':{**cloth(tint),'id':'cloth'}}
    d.update(kit())
    d['env']={'type':'envmap','filename':f'{PH}/{env}','scale':light,'to_world':T().rotate([0,0,1],sun_az).rotate([1,0,0],90)}
    d['plane']={'type':'rectangle','to_world':T().scale([600,600,1]),'bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[.5,.5,.5]}}}
    for i,(y,dz,yaw,lean,v) in enumerate(seats): d[f'i{i}']={'type':'instance','to_world':T().translate([0,y,dz]).rotate([0,0,1],yaw).rotate([1,0,0],lean),'g':{'type':'ref','id':f'mod{v%3}'}}
    for i,a in enumerate(arms):
        y,dz=(a,0) if np.isscalar(a) else a; d[f'a{i}']={'type':'instance','to_world':T().translate([0,y,dz]),'g':{'type':'ref','id':'arm'}}
    if extra: d.update(extra)
    o,t=cam; d['sensor']={'type':'perspective','fov':fov,'fov_axis':'y','near_clip':.02,'far_clip':2000,'to_world':T().look_at(origin=list(o),target=list(t),up=[0,0,1]),'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'gaussian'},'pixel_format':'rgb'},'sampler':{'type':'independent','sample_count':spp}}
    return d
def rays(cam,fov,W,H):
    o,t=map(lambda v:np.array(v,float),cam); f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(fov/2)); x=(np.arange(W)+.5-W/2)/(H/2)*k; y=-(np.arange(H)+.5-H/2)/(H/2)*k; D=f+x[None,:,None]*r+y[:,None,None]*u; return o,D/np.linalg.norm(D,axis=2,keepdims=True)
_E={}
def envmap(name,sc=1.):
    if name not in _E: _E[name]=cv2.imread(f'{PH}/{name}',-1)
    return _E[name]
def sample(V,sun_az,e):                                                # world directions -> radiance of the field (calibrated against Mitsuba: 0.007 log error)
    eh,ew=e.shape[:2]; az=(np.degrees(np.arctan2(V[...,1],V[...,0]))-sun_az)/360; u=((.25-az)%1)*ew-.5; v=np.arccos(np.clip(V[...,2],-1,1))/np.pi*eh-.5; return cv2.remap(e,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[...,::-1]
def background(cam,fov,W,H,sun_az,env,hc=1.65,far=60.,centre=(0,0)):
    """the real field: sky at infinity, ground on a plane seen from the height of the real camera, blended to infinity near the horizon"""
    e=envmap(env); o,D=rays(cam,fov,W,H); t=np.where(D[...,2]<-1e-4,-o[2]/np.minimum(D[...,2],-1e-4),1e6); k=ss(far*2.5,far*.6,t)[...,None]; P=o+D*np.minimum(t,far*2.5)[...,None]; G=np.stack([P[...,0]-centre[0],P[...,1]-centre[1],np.full(P.shape[:2],-hc)],-1); G/=np.linalg.norm(G,axis=2,keepdims=True); V=D*(1-k)+G*k; V/=np.linalg.norm(V,axis=2,keepdims=True); return sample(V,sun_az,e),t
SUN=125.7                                                             # azimuth of the real sun in spruit_sunrise when sun_az=0 is -125.7
def proxy(y,x=-.02,big=1.,i=0):                                       # an invisible helper the size of a seated body: it only throws the shadow
    b={'type':'diffuse','reflectance':{'type':'rgb','value':[.12,.07,.05]}}; q,F=sphere_box(24); q=q/np.linalg.norm(q,axis=1,keepdims=True); fn=ply('ball',q,F,q[:,:2]); E=lambda p,r:{'type':'ply','filename':fn,'to_world':T().translate(p).scale([r[0]*big,r[1]*big,r[2]*big]),'bsdf':b}
    return {f'px{i}a':E([x,y,.80],[.11,.15,.30]),f'px{i}b':E([x-.02,y,1.20],[.085,.075,.11]),f'px{i}c':E([x-.26,y-.08,.54],[.26,.065,.065]),f'px{i}d':E([x-.26,y+.09,.54],[.26,.065,.065])}
def denoise(c,a,n): import pyoidn; return np.asarray(pyoidn.denoise(c,a,n,hdr=True))
def shot(cam,seats,arms=(),fov=58,W=1080,H=1920,spp=12,sun_to=102.,env='spruit_sunrise_4k.hdr',bg_env=None,extra=None,tint=BROWN,light=1.,centre=(0,0),far=60.,haze=None,bgk=None,bgsun=None,shmin=.22,grass=(.008,.075)):
    """linear picture with the real field behind, plus the mask and depth of what we built"""
    saz=sun_to+SUN; d=scene(seats,arms,extra,tint,saz,W,H,spp,cam,fov,env,light); a=np.array(mi.render(mi.load_dict(d),spp=spp)).astype(np.float32); c=a[...,:3]; dd=a[...,3]; al=a[...,5:8]; nn=a[...,8:11]; c=np.nan_to_num(denoise(np.ascontiguousarray(c),np.ascontiguousarray(al),np.ascontiguousarray(nn)))
    bg,t=background(cam,fov,W,H,saz if bgsun is None else bgsun+SUN,bg_env or env,centre=centre,far=far); o,D=rays(cam,fov,W,H); plane=(D[...,2]<0); m=np.where(dd<=0,0,np.where(plane,np.clip((1-dd/np.maximum(t,1e-3))*60,0,1),1.)).astype(np.float32); m=np.where(t>400,np.where(dd>0,(dd<390)*1.,0),m).astype(np.float32); al1=al.mean(2); m=np.clip(np.where(np.abs(al1-.5)<.004,0,m),0,1); hb=np.abs(D[...,2])<max(.0045,1.6*np.radians(fov)/H); rw=np.flatnonzero(hb.any(1));
    if len(rw) and rw[0]>3 and rw[-1]<H-4: m[rw[0]:rw[-1]+1]=np.minimum(m[rw[0]-2],m[rw[-1]+2])[None]
    m=m+0; hard=cv2.erode(np.float32(m>.97),np.ones((3,3))); k3=(0,0); num=cv2.GaussianBlur(c*hard[...,None],k3,1.6); den=cv2.GaussianBlur(hard,k3,1.6)[...,None]; c=np.where((hard>0)[...,None],c,np.where(den>.02,num/np.maximum(den,1e-3),c)); m=np.clip(cv2.GaussianBlur(np.float32(m>.55),k3,.55),0,1)
    free=plane&(m<.01); ref=np.percentile(c[free].mean(1),80) if free.sum()>200 else 1.; rat=np.clip(c.mean(2)/max(ref,1e-4),0,1.05); rat=np.where(free,rat,1.); rat=np.where(np.abs(D[...,2])<.014,1.,rat); rat=cv2.erode(rat.astype(np.float32),np.ones((3,3))); sh=(shmin+(1-shmin)*np.clip(rat,0,1))[...,None]*np.float32([1,1,1])
    g=bg*np.where(plane[...,None],sh,1.)
    zz=o[2]+D[...,2]*dd; P=o+D*np.minimum(dd,80.)[...,None]; near=(dd>0)&(dd<22)&(zz<.34)&plane                 # the grass stands in front of the base, and the base presses on the grass
    if near.any():
        nz=vnoise(np.stack([P[...,0]*120+zz*9,P[...,1]*120+zz*6,np.zeros_like(zz)],-1),3)+.6*vnoise(np.stack([P[...,0]*310-zz*14,P[...,1]*310,np.zeros_like(zz)],-1),5); nz=(np.clip(nz,nz[near].min(),nz[near].max())-nz[near].min())/max(np.ptp(nz[near]),1e-6); pt=.35+.65*np.clip(.5+.9*vnoise(np.stack([P[...,0]*5.3,P[...,1]*5.3,np.zeros_like(zz)],-1),9),0,1); hg=(grass[0]+grass[1]*nz**1.3*pt)*np.clip((22-dd)/8,0,1); m=np.where(near,m*ss(hg-.012,hg+.022,zz),m).astype(np.float32)
    sc=H/1920
    if grass[0]>.05:                                                    # tall grass: no outline of the hidden base through it
        bm=cv2.GaussianBlur(m,(0,0),34*sc); dm=cv2.GaussianBlur(np.where(dd<390,dd,0).astype(np.float32)*m,(0,0),34*sc)/np.maximum(bm,1e-3); q=(np.clip(bm*14,0,1)*np.clip(2-np.abs(t-dm)/1.2,0,1)*plane)[...,None]; g=g*(sh+(1-sh)*q)/np.maximum(sh,1e-3)
    for sg,ka in((9*sc,.50),(30*sc,.38)):
        bm=cv2.GaussianBlur(m,(0,0),sg); dm=cv2.GaussianBlur(np.where(dd<390,dd,0).astype(np.float32)*m,(0,0),sg)/np.maximum(bm,1e-3); cl=np.clip(1.25-np.abs(t-dm)/.55,0,1)*plane; g=g*(1-ka*(.35 if grass[0]>.05 else 1.)*np.clip(bm*1.9,0,1)*cl)[...,None]
    if bgk is not None: g=g*np.float32(bgk)
    if haze is not None: hh=np.where(plane,(1-np.exp(-np.maximum(t-haze[3],0)/haze[4]))*.93,.0)[...,None]; up=ss(.10,.0,D[...,2])[...,None]*(~plane)[...,None]*.93; hh=np.maximum(hh,up); g=g*(1-hh)+np.float32(haze[:3])*hh
    hz=(1-np.exp(-np.maximum(dd-9,0)/95.))[...,None]; fog=bg[np.clip(int(H*.5),0,H-1)].mean(0) if 0 else np.float32([1.35,1.12,.80])*(1 if bgk is None else np.float32(bgk)); c=c*(1-hz*.92)+fog*hz*.92
    mm=m[...,None]; return c*mm+g*(1-mm),m,np.where(dd>0,dd,1e6)
def tone(c,ex=1.):                                                     # the sun keeps its colour: brightness is rolled off, hue is not
    c=np.maximum(c*ex,0); L=c.max(2,keepdims=True); K=np.where(L>.55,.55+.47*(1-np.exp(-np.log2(np.maximum(L,.55)/.55)*.62)),L); c=c*K/np.maximum(L,1e-5); w=ss(1.9,7.,L).astype(np.float32); c=c*(1-w*.72)+K*w*.72*np.float32([1.,.97,.90]); return np.ascontiguousarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255+.5)[...,::-1])   # bgr
def project(cam,fov,W,H,p):
    o,t=map(lambda v:np.array(v,float),cam); f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=np.array(p,float)-o; z=q@f; k=(H/2)/np.tan(np.radians(fov/2)); return W/2+k*(q@r)/z,H/2-k*(q@u)/z,k/z,z
def person(c,plate,alpha,at,ppm,anchor,cam,fov,ex=1.6,wb=(1.0,.97,.90),fog=None,wrap=.55,dark=0.,cut=None):
    """a real person (plate + their own alpha) sitting at a point of our world: size from the lens, light that wraps round the edges from the real sun behind.
    at: world point of the hip on the seat; ppm: pixels per metre of the plate at the body; anchor: that same hip in the plate"""
    H,W=c.shape[:2]; x,y,k,z=project(cam,fov,W,H,at); s=k/ppm; M=np.float32([[s,0,x-anchor[0]*s],[0,s,y-anchor[1]*s]]); f=(plate.astype(np.float32)/255)**2.2; a=alpha.astype(np.float32)/255
    if s<.6: q=.5/s*.8; f=cv2.GaussianBlur(f,(0,0),q); a=cv2.GaussianBlur(a,(0,0),q)
    f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC if s>.8 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,::-1]; a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR); a=ss(.12,.92,a).astype(np.float32)
    if cut is not None: a=a*cut
    f=np.maximum(f,0)*ex*np.float32(wb); f=f*(1-dark)
    r=max(2.,.016*k); b=cv2.GaussianBlur(c,(0,0),r*1.6); inner=np.clip(1-cv2.GaussianBlur(a,(0,0),r),0,1)*a; f=f+np.minimum(b,3.2)*inner[...,None]*wrap*np.float32([1,.93,.80])
    if fog is not None: h=(1-np.exp(-max(z-9,0)/95.))*.92; f=f*(1-h)+np.float32(fog)*h
    a=a[...,None]; return c*(1-a)+f*a
# ---- things that stand in the field
def gltf(name,at,yaw=0.,sc=1.,dz=0.):
    """a Poly Haven chair (CC0) as mitsuba shapes"""
    import json; d=json.load(open(f'{PH}/{name}/{name}.gltf')); B=open(f'{PH}/{name}/'+d['buffers'][0]['uri'],'rb').read(); o={}
    def acc(i):
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; x=np.frombuffer(B,t,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)); return x.reshape(-1,n) if n>1 else x
    k=0
    for m in d['meshes']:
        for p in m['primitives']:
            V=acc(p['attributes']['POSITION'])[:,[0,2,1]]*np.float32([1,-1,1]); uv=acc(p['attributes']['TEXCOORD_0'])*np.float32([1,-1])+np.float32([0,1]); F=acc(p['indices']).reshape(-1,3).astype(np.int64); mt=d['materials'][p['material']]; tx=d['images'][d['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']
            o[f'{name}{k}']={'type':'ply','filename':ply(f'{name}{k}',V,F,uv),'to_world':T().translate([at[0],at[1],dz]).rotate([0,0,1],yaw).scale([sc]*3),'bsdf':{'type':'twosided','bsdf':{'type':'principled','base_color':{'type':'bitmap','filename':f'{PH}/{name}/{tx}'},'roughness':.6,'specular':.35}}}; k+=1
    return o
_dec={}
def decal(text,v,font,size=.30,col=(.95,.90,.78)):
    """a number embroidered on a back cushion: its own piece of cushion surface, 2 mm above, with thread relief"""
    from PIL import Image,ImageDraw,ImageFont; key=f'{text}_{v}'
    if key not in _dec:
        N=512; im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(font,{1:400,2:360}.get(len(text),215)); d.text((N/2,N/2),text,font=f,fill=255,anchor='mm'); a=np.asarray(im).astype(np.float32)/255; y,x=np.mgrid[0:N,0:N]; th=.5+.5*np.sin((x*.9+y*.42)*.55+np.sin(y*.05)); cv2.imwrite(f'{TMP}/da_{key}.png',np.uint8(np.clip(a*1.3-.1,0,1)*255)); cv2.imwrite(f'{TMP}/db_{key}.png',np.uint8(255*a*(.985+.015*th))); c=np.float32(col)[None,None,::-1]*(.96+.04*th[...,None]); cv2.imwrite(f'{TMP}/dc_{key}.png',np.uint8(c**(1/2.2)*255))
        _,V=cushion(f'back{v}',.235,S/2-.006,.085,seed=31+v,crown=.060,wr=.010); n=150; q=V[4*n*n:5*n*n].reshape(n,n,3); i=(np.abs(q[...,0]).min(1)<size/2); j=(np.abs(q[...,1]).min(0)<size/2); G=q[np.ix_(i,j)]; G=G+np.array([0,0,.007]); h,w=G.shape[:2]; uv=np.stack([.5-G[...,1]/size,.5-G[...,0]/size],-1).reshape(-1,2); I=np.arange(h*w).reshape(h,w); a_,b_,c_,d_=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel(); _dec[key]=ply('dec'+key,G.reshape(-1,3),np.concatenate([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)]),uv)
    bm={'type':'bumpmap','t':{'type':'bitmap','raw':True,'filename':f'{TMP}/db_{key}.png'},'scale':.02,'b':{'type':'principled','base_color':{'type':'bitmap','filename':f'{TMP}/dc_{key}.png'},'roughness':.45,'specular':.5,'sheen':.5}}
    return lambda y,dz=0.:{'type':'ply','filename':_dec[key],'to_world':T().translate([0,y,dz]).translate([.262,0,.685]).rotate([0,1,0],-76).rotate([0,0,1],[.4,-.5,.2][v]),'bsdf':{'type':'mask','opacity':{'type':'bitmap','raw':True,'filename':f'{TMP}/da_{key}.png'},'b':{'type':'twosided','b':bm}}}
# ---- what is inside (X-ray): coil springs in every seat and one long spring that holds the two ends together
def tube(name,P,r,m=8):
    n=len(P); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); A=np.cross(D,[.13,.27,.95]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(D,A); th=np.linspace(0,2*np.pi,m,endpoint=False); V=(P[:,None]+r*(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])).reshape(-1,3); i=np.arange(n*m).reshape(n,m); a=i[:-1].ravel(); b=i[1:].ravel(); c=np.roll(i,-1,1)[1:].ravel(); d=np.roll(i,-1,1)[:-1].ravel(); return ply(name,V,np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]),np.zeros((len(V),2)))
def inside(F,cam,fov,W,H,spp,wave=None):
    """grey picture of the springs only: 0 = nothing. wave: metre where the pulse is"""
    st={'type':'twosided','b':{'type':'diffuse','reflectance':{'type':'rgb','value':[.8,.8,.8]}}}; t=np.linspace(0,1,150); th=t*2*np.pi*5.5; R=.052+.012*np.cos(2*np.pi*t); coil=tube('coil',np.stack([R*np.cos(th),R*np.sin(th),t*.20],1),.0042,6)
    d={'type':'scene','integrator':{'type':'aov','aovs':'dd:depth,nn:sh_normal','img':{'type':'direct','hide_emitters':True}},'e':{'type':'constant','radiance':{'type':'rgb','value':[1,1,1]}},'g':{'type':'shapegroup'}}
    k=0; sd={'type':'twosided','b':{'type':'diffuse','reflectance':{'type':'rgb','value':[.26,.26,.26]}}}
    for a in(-.30,-.10,.10):
        for b in(-.20,.0,.20): d['g'][f's{k}']={'type':'ply','filename':coil,'to_world':T().translate([a-.02,b,.285]),'bsdf':sd}; k+=1
    fr=lambda P,r:tube(f'fr{abs(hash(str(P)+str(r)))%99999}',np.linspace(P[0],P[1],6),r,6)
    for q in (((-.40,-.36,.20),(-.40,.36,.20)),((.36,-.36,.20),(.36,.36,.20)),((-.40,.35,.20),(.36,.35,.20)),((.33,-.36,.52),(.40,-.36,.92)),((.39,-.36,.90),(.39,.36,.90))): d['g'][f's{k}']={'type':'ply','filename':fr(q,.013),'bsdf':st}; k+=1
    n=int(F/S)+2
    for i in range(n): d[f'i{i}']={'type':'instance','to_world':T().translate([0,F-(n-1-i)*S,0]),'g':{'type':'ref','id':'g'}}
    N=int(F/.155*26); y=np.linspace(-.1,F+.1,N); th=2*np.pi*y/.155; r=.085*np.ones(N)
    if wave is not None: w=np.exp(-((y-wave)/.55)**2); r=r*(1+.9*w); th=th+w*3.5
    d['long']={'type':'ply','filename':tube('long',np.stack([-.05+r*np.cos(th),y,.40+r*np.sin(th)],1),.0125,8),'bsdf':st}
    o,t_=cam; d['sensor']={'type':'perspective','fov':fov,'fov_axis':'y','near_clip':.02,'far_clip':400,'to_world':T().look_at(origin=list(o),target=list(t_),up=[0,0,1]),'film':{'type':'hdrfilm','width':W,'height':H,'pixel_format':'rgba','rfilter':{'type':'gaussian'}},'sampler':{'type':'independent','sample_count':spp}}
    a=np.array(mi.render(mi.load_dict(d),spp=spp)).astype(np.float32); al=a[...,3]; dd=a[...,4]; cov=cv2.GaussianBlur(np.float32(dd>.01),(0,0),.5); return np.clip(a[...,0]*np.float32(dd>.01),0,1)*cov*np.exp(-np.maximum(dd-2.5,0)/26.),dd

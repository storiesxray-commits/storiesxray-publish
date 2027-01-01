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
    bm={'type':'bumpmap','arbitrary':{'type':'bitmap','raw':True,'filename':f'{PH}/{key}_disp_2k.jpg','to_uv':T().scale([rep,rep,1])},'scale':.0035*1.0,'bsdf':{'type':'principled','base_color':{'type':'bitmap','filename':p,'to_uv':T().scale([rep,rep,1])},'roughness':.92,'specular':.18,'sheen':.9,'sheen_tint':.6}}
    return {'type':'twosided','bsdf':bm}
BROWN=(.175,.118,.085)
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
        p,_=cushion(f'base{v}',.43,S/2,.115,seed=3,crown=.0,r=.02,wr=.0015,n=60); add(p,T().translate([.0,0,.205])); p,_=cushion(f'spine{v}',.33,S/2,.055,seed=4,crown=.0,r=.03,wr=.001,n=60); add(p,T().translate([.405,0,.47]).rotate([0,1,0],-80))
        g[f'mod{v}']={'type':'shapegroup',**sh}
    p,_=cushion('arm',.43,.095,.155,seed=8,crown=.022,r=.07,wr=.004,n=110); q=piping('parm',.437,.075,.10); g['arm']={'type':'shapegroup','a':{'type':'ply','filename':p,'bsdf':c,'to_world':T().translate([.0,0,.435])},'b':{'type':'ply','filename':p,'bsdf':c,'to_world':T().translate([.0,0,.245])}}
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
def background(cam,fov,W,H,sun_az,env,hc=1.65,far=70.,centre=(0,0)):
    """the real field: sky at infinity, ground on a plane seen from the height of the real camera, blended to infinity at the horizon"""
    e=envmap(env); o,D=rays(cam,fov,W,H); t=np.where(D[...,2]<-1e-4,-o[2]/np.minimum(D[...,2],-1e-4),1e6); k=ss(far*2.2,far*.5,t)[...,None]; P=o+D*np.minimum(t,far*2.2)[...,None]; G=np.stack([P[...,0]-centre[0],P[...,1]-centre[1],np.full(P.shape[:2],-hc)],-1); G/=np.linalg.norm(G,axis=2,keepdims=True); V=D*(1-k)+G*k; V/=np.linalg.norm(V,axis=2,keepdims=True)
    az=np.degrees(np.arctan2(V[...,1],V[...,0]))-sun_az; u=(-(az-90)/360+.25+1)%1; return u,V

"""xr065 worlds: Mitsuba 3 (CPU) + OIDN + Poly Haven CC0 scans. x right, y up, z forward."""
import mitsuba as mi, drjit as dr, numpy as np, trimesh, os, math
mi.set_variant('llvm_ad_rgb')
from mitsuba import ScalarTransform4f as T
import pyoidn
P='/tmp/w65/ph/'
_c={}
def bmp(arr,raw=False):
    a=np.asarray(arr); a=a[...,None] if a.ndim==2 else a
    return {'type':'bitmap','bitmap':mi.Bitmap(a.astype(np.uint8)),'raw':raw,'wrap_mode':'repeat'}
def tex(name,s=1.0,k='Diffuse',raw=False,rot=0):
    return {'type':'bitmap','filename':f'{P}{name}/{k}.jpg','raw':raw,'to_uv':T().rotate([0,0,1],rot).scale([s,s,1])}
def tint_tex(name,s,tint,rot=0):
    import PIL.Image as I
    a=np.asarray(I.open(f'{P}{name}/Diffuse.jpg').convert('RGB').resize((1024,1024))).astype(float);a=np.clip(((a/255)**2.2*np.array(tint))**(1/2.2)*255,0,255);return {**bmp(a),'to_uv':T().rotate([0,0,1],rot).scale([s,s,1])}
def two(b):return {'type':'twosided','bsdf':b}
def pbr(name,s=1.,rough=None,tint=None,nor=True,spec=.5,rot=0):
    """rough None or >= .7 -> diffuse; else rough plastic"""
    c=tex(name,s,rot=rot) if tint is None else tint_tex(name,s,tint,rot)
    b={'type':'diffuse','reflectance':c} if rough is None or rough>=.7 else {'type':'roughplastic','diffuse_reflectance':c,'alpha':rough**2+.02,'nonlinear':False}
    if nor:b={'type':'normalmap','normalmap':tex(name,s,'nor_gl',True,rot),'bsdf':b}
    return two(b)
def flat(c,r=.5,sp=.5,metal=0.):
    c={'type':'rgb','value':list(c)}
    if metal:return two({'type':'roughconductor','specular_reflectance':c,'alpha':r**2+.01})
    return two({'type':'diffuse','reflectance':c} if r>=.7 else {'type':'roughplastic','diffuse_reflectance':c,'alpha':r**2+.01})
def model(name,to=np.eye(4),tint=None,sel=None,rough=None,nor=True,recolor=None):
    """glTF -> [(verts,faces,uv,bsdf)] world space"""
    if name not in _c:_c[name]=trimesh.load(f'{P}{name}/{name}.gltf')
    s=_c[name];out=[]
    for i,n in enumerate(s.graph.nodes_geometry):
        if sel is not None and i not in sel:continue
        M,g=s.graph[n];m=s.geometry[g];v=trimesh.transform_points(m.vertices,to@M);mt=m.visual.material
        uv=np.asarray(m.visual.uv) if m.visual.uv is not None else np.zeros((len(v),2))
        N=(np.linalg.inv((to@M)[:3,:3]).T@np.asarray(m.vertex_normals).T).T;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        img=getattr(mt,'baseColorTexture',None);al=None
        if img is not None:
            im=img if img.mode in('RGB','RGBA') else img.convert('RGB');im=im.resize((min(im.size[0],1024),min(im.size[1],1024)));a=np.asarray(im)
            if a.shape[2]==4 and a[...,3].min()<200:al=a[...,3]
            c=a[...,:3];lin=(c/255.)**2.2
            if recolor is not None:l=lin.mean(-1,keepdims=True);l=l/np.percentile(l,60);lin=np.minimum(l,1.7)*np.array(recolor)
            if tint is not None:lin=lin*np.array(tint)
            col=bmp((np.clip(lin,0,1)**(1/2.2)*255)[::-1])
        else:
            f=getattr(mt,'baseColorFactor',None);col={'type':'rgb','value':[float(x)/255 for x in (f[:3] if f is not None else(150,150,150))]}
        mr=getattr(mt,'metallicRoughnessTexture',None);ro=rough;me=0
        if mr is not None:
            q=np.asarray(mr.convert('RGB').resize((64,64)))/255.;ro=ro if ro is not None else float(q[...,1].mean());me=float(q[...,2].mean())
        ro=.6 if ro is None else ro
        if me>.6:b={'type':'roughconductor','specular_reflectance':col,'alpha':ro**2+.02}
        elif ro>=.7:b={'type':'diffuse','reflectance':col}
        else:b={'type':'roughplastic','diffuse_reflectance':col,'alpha':ro**2+.02}
        nt=getattr(mt,'normalTexture',None)
        if nt is not None and nor:b={'type':'normalmap','normalmap':bmp(np.asarray(nt.convert('RGB').resize((1024,1024)))[::-1],True),'bsdf':b}
        b=two(b)
        if al is not None:b={'type':'mask','opacity':bmp(al[::-1],True),'bsdf':b}
        out.append((v,np.asarray(m.faces),uv,b,N))
    return out
_n=[0];BONES=[False]   # BONES: X-ray scenes keep only the shapes (no textures in memory)
def mesh(v,f,uv=None,b=None,N=None,em=None):
    if BONES[0]:b=uv=N=None
    _n[0]+=1;p=f'ply/{os.getpid()}_{_n[0]}.ply';v=np.asarray(v,'f4');f=np.asarray(f,'i4');c=[v];pr=['x','y','z']
    if N is not None:c.append(np.asarray(N,'f4'));pr+=['nx','ny','nz']
    if uv is not None:c.append(np.asarray(uv,'f4'));pr+=['u','v']
    fa=np.zeros(len(f),dtype=[('n','u1'),('i','<i4',3)]);fa['n']=3;fa['i']=f
    open(p,'wb').write((f"ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\n"+''.join(f'property float {q}\n' for q in pr)+f"element face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n").encode()+np.concatenate(c,1).astype('<f4').tobytes()+fa.tobytes())
    d={'type':'ply','filename':p,'face_normals':N is None,'bsdf':b if b else flat([.6]*3)}
    if em is not None:d['emitter']={'type':'area','radiance':{'type':'rgb','value':list(em)}}
    m=mi.load_dict(d);os.remove(p);return m
def box(lo,hi,b,uvs=1.,em=None):
    """axis box with metric uvs"""
    lo,hi=np.array(lo,float),np.array(hi,float);V=[];F=[];U=[]
    for ax in range(3):
        u,w=[(2,1),(0,2),(0,1)][ax]
        for sd in(0,1):
            k=len(V);
            for a,c in((0,0),(1,0),(1,1),(0,1)):
                p=np.zeros(3);p[ax]=(lo,hi)[sd][ax];p[u]=(lo,hi)[a][u];p[w]=(lo,hi)[c][w];V.append(p);U.append((p[u]*uvs,p[w]*uvs))
            q=[k,k+1,k+2,k+3]
            e=np.cross(V[k+1]-V[k],V[k+2]-V[k]);
            if (e[ax]>0)!=(sd==1):q=q[::-1]
            F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    return mesh(np.array(V),F,np.array(U),b,em=em)
def rbox(lo,hi,r,b,n=3):
    lo,hi=np.array(lo,float),np.array(hi,float);m=trimesh.creation.box(extents=hi-lo-2*r);s=trimesh.creation.icosphere(n,r);pts=np.concatenate([s.vertices+c for c in m.vertices]);h=trimesh.convex.convex_hull(pts);h.apply_translation((lo+hi)/2)
    return mesh(h.vertices,h.faces,h.vertices[:,[0,2]],b,N=None)
def cyl(c,r,h,b,n=96,em=None):
    m=trimesh.creation.cylinder(radius=r,height=h,sections=n);v=m.vertices[:,[0,2,1]]*[1,1,-1]+np.array(c)+[0,h/2,0];return mesh(v,m.faces,v[:,[0,2]],b,em=em)
def quad(c,u,w,b=None,em=None,uv=1.):
    c,u,w=[np.array(x,float) for x in(c,u,w)];V=[c-u-w,c+u-w,c+u+w,c-u+w];lu,lw=np.linalg.norm(u)*2,np.linalg.norm(w)*2
    return mesh(np.array(V),[[0,1,2],[0,2,3]],np.array([[0,0],[lu*uv,0],[lu*uv,lw*uv],[0,lw*uv]]),b,em=em)
def rig(pos,ry=0,s=1.):
    c,q=math.cos(ry),math.sin(ry);M=np.eye(4);M[:3,:3]=np.array([[c,0,q],[0,1,0],[-q,0,c]])*np.array(s if np.ndim(s) else[s]*3);M[:3,3]=pos;return M
class Scene:
    def __init__(s):s.o=[];s.glass=[]
    def add(s,*m):s.o+=m
    def put(s,name,pos,ry=0,sc=1.,**k):
        for v,f,uv,b,N in model(name,rig(pos,ry,sc),**k):s.o.append(mesh(v,f,uv,b,N))
    def build(s,extra={}):
        d={'type':'scene'};[d.__setitem__(f'o{i}',m) for i,m in enumerate(s.o)];d.update(extra);s.sc=mi.load_dict(d)
        if s.glass:s.gl=mi.load_dict({'type':'scene',**{f'g{i}':m for i,m in enumerate(s.glass)}})
        return s
def rays(cam,W,H,spp,seed,ap=0.,foc=4.,win=None):
    """cam=(eye,look,vfov deg,roll)"""
    e,l,fov=cam[:3];roll=cam[3] if len(cam)>3 else 0;e,l=np.array(e,float),np.array(l,float);w=l-e;w/=np.linalg.norm(w);up=np.array(cam[4] if len(cam)>4 else(0,1,0),float);r=np.cross(up,w);r/=np.linalg.norm(r);u=np.cross(w,r);r=-r*-1
    if roll:c,q=math.cos(roll),math.sin(roll);r,u=r*c+u*q,u*c-r*q
    x0_,y0_,w_,h_=win or (0,0,W,H);N=w_*h_*spp;sm=mi.load_dict({'type':'independent','sample_count':spp});sm.seed(dr.opaque(mi.UInt32,seed),N);i=dr.arange(mi.UInt32,N)//spp
    j=sm.next_2d();x=mi.Float(i%w_)+j.x+x0_;y=mi.Float(i//w_)+j.y+y0_;t=math.tan(math.radians(fov)/2);X0=(2*x/W-1)*W/H;Y0=(1-2*y/H)
    R,U,Wv,E=[mi.Vector3f(*[dr.opaque(mi.Float,float(c_)) for c_ in q]) for q in(r,u,w,e)];t,ap_,foc_=dr.opaque(mi.Float,t),dr.opaque(mi.Float,float(ap)),dr.opaque(mi.Float,float(foc));X,Y=X0*t,Y0*t;d=Wv+R*X+U*Y
    o=mi.Point3f(E)
    if ap>0:
        q=mi.warp.square_to_uniform_disk(sm.next_2d());off=(R*q.x+U*q.y)*ap_;pf=o+d*foc_;o=o+off;d=pf-o
    ray=mi.Ray3f(o,dr.normalize(d))
    return ray,sm,i
def acc(v,i,W,H,spp):
    out=[]
    for c in(v if isinstance(v,(list,tuple)) else[v.x,v.y,v.z]):
        b=dr.zeros(mi.Float,W*H);dr.scatter_reduce(dr.ReduceOp.Add,b,c,i);out.append(np.array(b).reshape(H,W)/spp)
    return np.stack(out,-1).astype(np.float32)
_I={}
def shoot(S,cam,W,H,spp,seed=0,depth=6,ap=0.,foc=4.,clampv=12.,den=True,win=None):
    ray,sm,i=rays(cam,W,H,spp,seed,ap,foc,win)
    if win:W,H=win[2:]
    I=_I.setdefault(depth,mi.load_dict({'type':'path','max_depth':depth,'rr_depth':4}));sc=S.sc
    si=sc.ray_intersect(ray);ok=si.is_valid();ft=si.bsdf().eval_features(si,ok);al=dr.select(ok,ft.diffuse_albedo+ft.specular_reflectance,0);nn=dr.select(ok,ft.sh_frame.n,0)
    L,_=I.sample(sc,sm,ray,None,True);L=dr.minimum(L,clampv)
    if S.glass:
        g=S.gl.ray_intersect(ray);hit=g.is_valid()&(g.t<dr.select(ok,si.t,1e9));cs=dr.abs(dr.dot(g.n,ray.d));F=(.045+.955*dr.power(1-cs,5));F=dr.select(hit,dr.minimum(F*1.6,.95),0)
        rd=ray.d-2*dr.dot(ray.d,g.n)*g.n;r2=mi.Ray3f(g.p+rd*1e-4,rd);L2,_=I.sample(sc,sm,r2,None,hit);L=L*(1-F)+dr.minimum(L2,clampv)*F
        al=dr.lerp(al,mi.Color3f(.1),F)
    c,a,n=acc(L,i,W,H,spp),acc(al,i,W,H,spp),acc(nn,i,W,H,spp)
    return denoise(c,np.clip(a,0,1),n) if den else c
def denoise(c,a,n): return np.asarray(pyoidn.denoise(np.ascontiguousarray(c),np.ascontiguousarray(a),np.ascontiguousarray(n),hdr=True))
def tone(x,ex=1.):
    x=np.maximum(x*ex,0);y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);return np.clip(y,0,1)**(1/2.2)
def xray(S,cam,W,H,spp=4,seed=0,layers=14,pw=2.6,base=.012,fade=.10,clip=None):
    """true multi-layer X-ray: every surface the ray crosses adds its rim"""
    ray,sm,i=rays(cam,W,H,spp,seed);sc=S.sc;A=mi.Float(0);D=mi.Float(0)
    for k in range(layers):
        si=sc.ray_intersect(ray);ok=si.is_valid();c=dr.abs(dr.dot(si.n,ray.d));D=D+dr.select(ok,si.t,0);A=A+dr.select(ok if clip is None else ok&clip(si.p),(base+dr.power(1-c,pw))*dr.exp(-fade*D),0);r=mi.Ray3f(dr.select(ok,si.p,ray.o)+ray.d*2e-3,ray.d);ray=r;dr.eval(ray,A,D)
    return acc([A],i,W,H,spp)[...,0]

import cv2
def basis(cam):
    e,l=np.array(cam[0],float),np.array(cam[1],float);w=l-e;w/=np.linalg.norm(w);up=np.array(cam[4] if len(cam)>4 else(0,1,0),float);r=np.cross(up,w);r/=np.linalg.norm(r);u=np.cross(w,r)
    if len(cam)>3 and cam[3]:c,q=math.cos(cam[3]),math.sin(cam[3]);r,u=r*c+u*q,u*c-r*q
    return e,r,u,w,math.tan(math.radians(cam[2])/2)
def proj(cam,P,W,H):
    e,r,u,w,t=basis(cam);d=P-e;z=np.maximum(d@w,1e-6);return ((d@r)/z/(t*W/H)+1)*W/2-.5,(1-(d@u)/z/t)*H/2-.5,d@w
class Film:
    tol=1.   # scale of the world for the "same surface" tests: 1 = a room, ~.35 = a cup
    """light at low resolution (path traced, reused from frame to frame, denoised) x surface at full resolution"""
    def __init__(s,S,W=1080,H=1920,div=2,spp=4,hs=4,depth=4,amin=.07,clampv=14.,warm=12):
        s.warm=warm
        s.S,s.W,s.H,s.w,s.h,s.spp,s.hs,s.depth,s.amin,s.cl=S,W,H,W//div,H//div,spp,hs,depth,amin,clampv;s.p=None;s.I=mi.load_dict({'type':'path','max_depth':depth,'rr_depth':5});s.n=0
    def center(s,cam,W,H):
        i=dr.arange(mi.UInt32,W*H);e,r,u,w,t=basis(cam);op=lambda q:[dr.opaque(mi.Float,float(c_)) for c_ in q];t=dr.opaque(mi.Float,t);X=(2*(mi.Float(i%W)+.5)/W-1)*t*W/H;Y=(1-2*(mi.Float(i//W)+.5)/H)*t;R,U,Wv=[mi.Vector3f(*op(q)) for q in(r,u,w)]
        si=s.S.sc.ray_intersect(mi.Ray3f(mi.Point3f(*op(e)),dr.normalize(Wv+R*X+U*Y)));ok=si.is_valid();P=dr.select(ok,si.p,mi.Point3f(1e4));n=dr.select(ok,si.n,0);return np.array(P).T.reshape(H,W,3).astype('f4'),np.array(n).T.reshape(H,W,3).astype('f4')
    def light(s,cam,spp,seed):
        S,w,h=s.S,s.w,s.h;ray,sm,i=rays(cam,w,h,spp,seed);sc=S.sc;si=sc.ray_intersect(ray);ok=si.is_valid();ft=si.bsdf().eval_features(si,ok);al=dr.select(ok,ft.diffuse_albedo+ft.specular_reflectance,0);em=si.emitter(sc).eval(si,ok)
        al=dr.select(dr.max(em)>0,1,dr.maximum(al,.02));L,_=s.I.sample(sc,sm,ray,None,True);E=dr.minimum(L,s.cl)/al;E=dr.minimum(dr.select(ok,E,L),s.cl*1.5);nn=dr.select(ok,si.n,0)
        e,nl=acc(E,i,w,h,spp),acc(nn,i,w,h,spp);R=np.zeros_like(e)
        if S.glass:
            g=S.gl.ray_intersect(ray);hit=g.is_valid()&(g.t<dr.select(ok,si.t,1e9));rd=ray.d-2*dr.dot(ray.d,g.n)*g.n;L2,_=s.I.sample(sc,sm,mi.Ray3f(g.p+rd*1e-4,rd),None,hit);R=acc(dr.select(hit,dr.minimum(L2,s.cl),0),i,w,h,spp)
        return e,nl,R
    def __call__(s,cam,seed=None,extra=None,every=4,gain=None):
        """each frame is denoised on its own, then averaged over time along the real surfaces (independent blotches cancel out)"""
        full=cam;OV=1.10;cam=(cam[0],cam[1],math.degrees(2*math.atan(OV*math.tan(math.radians(cam[2])/2))),*cam[3:])   # the light is kept a little wider than the picture: nothing enters unlit
        S,w,h=s.S,s.w,s.h;s.n+=1;key=s.p is None or s.n%every==0
        if key:
            q=[s.light(cam,s.spp,1000*s.n+j) for j in range(1 if s.p is not None else s.warm)];e,nl,R=[np.ascontiguousarray(np.mean([x[k] for x in q],0,dtype='f4')) for k in range(3)]
            e=denoise(e,np.full_like(e,.5),nl);R=denoise(R,np.zeros_like(R),nl) if S.glass else None;R=R if R is None or s.p is None else s.R*.6+R*.4;s.R=R
        else:e=None;R=s.R
        P,nc=s.center(cam,w,h);A=e;N=np.full((h,w),s.warm,'f4')
        if s.p is not None:
            pc,pP,pA,pN=s.p;x,y,z=proj(pc,P.reshape(-1,3),w,h);x=x.reshape(h,w).astype('f4');y=y.reshape(h,w).astype('f4')
            q=cv2.remap(pP,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(1e5,1e5,1e5));d=np.linalg.norm(P-np.array(cam[0],'f4'),axis=-1);good=(np.linalg.norm(q-P,axis=-1)<(.012*d+.004)*s.tol)&(z.reshape(h,w)>0)
            good|=(P[...,0]>5e3)&(q[...,0]>5e3)&(q[...,0]<5e4)
            n=np.where(good,cv2.remap(pN,x,y,cv2.INTER_NEAREST),0);pa=cv2.remap(pA,x,y,cv2.INTER_CUBIC);k_=np.ones((2,2),np.uint8);x0,y0=np.floor(x),np.floor(y);f_=lambda q:cv2.remap(q,x0,y0,cv2.INTER_NEAREST);pa=np.clip(pa,f_(cv2.erode(pA,k_,anchor=(0,0))),f_(cv2.dilate(pA,k_,anchor=(0,0))))   # never past its four neighbours: no halo builds up
            if key:
                lo=cv2.blur(e,(9,9));dv=cv2.sqrt(np.maximum(cv2.blur((e-lo)**2,(9,9)),0));pa=np.clip(pa,lo-2.2*dv-.03*lo,lo+2.2*dv+.03*lo)
                a=np.maximum(1/(n+1),s.amin)[...,None];A=np.where(good[...,None],pa*(1-a)+e*a,e).astype('f4');N=(n+1).astype('f4')
            else: # no new light this frame: carry it along the surfaces, close the small openings from their neighbours on the same plane
                g=good.astype('f4');A=pa*g[...,None];cp=(P*nc).sum(-1)
                acc_=np.zeros_like(A);wt=np.zeros((h,w),'f4')
                for dx,dy in [(i*r,j*r) for r in(1,2,4,8,16) for i in(-1,0,1) for j in(-1,0,1) if i or j]:
                    M=np.float32([[1,0,dx],[0,1,dy]]);sh=lambda q:cv2.warpAffine(q,M,(w,h));gg=sh(g);nn=(sh(nc)*nc).sum(-1);pl=np.abs((sh(P)*nc).sum(-1)-cp);ww=gg*(np.exp(-(pl/((.01*d+.004)*s.tol))**2)*np.clip(nn,0,1)**4+1e-4)/(dx*dx+dy*dy);acc_+=sh(A)*ww[...,None];wt+=ww
                A=np.where(good[...,None],pa,acc_/np.maximum(wt,1e-9)[...,None]).astype('f4');N=np.where(good,n,1).astype('f4')
        A[P[...,0]>5e3]=np.asarray(getattr(S,'sky',(0,0,0)),'f4');s.p=(cam,P,A,N);D=A
        # full resolution surface
        sc=S.sc;W,H,k=s.W,s.H,s.hs;ray,sm,i=rays(full,W,H,k,7);si=sc.ray_intersect(ray);ok=si.is_valid();ft=si.bsdf().eval_features(si,ok);al=dr.select(ok,ft.diffuse_albedo+ft.specular_reflectance,1);em=si.emitter(sc).eval(si,ok);al=dr.select(dr.max(em)>0,1,dr.maximum(al,.02))
        sx=(((mi.Float(i%W)+.5)*2/W-1)/OV+1)*w/2-.5;sy=(((mi.Float(i//W)+.5)*2/H-1)/OV+1)*h/2-.5;x0=dr.floor(sx);y0=dr.floor(sy);fx,fy=sx-x0,sy-y0
        b=lambda q:mi.Float(np.ascontiguousarray(q,dtype='f4').ravel());Db,Pb,Nb=b(D),b(P),b(nc);Rb=b(R) if R is not None else None
        ac=mi.Color3f(0);wt=mi.Float(0);rr=mi.Color3f(0);tol=(.006*si.t+.002)*s.tol
        for dx in range(-1,3):
            for dy in range(-1,3):
                ix=mi.UInt32(dr.clip(x0+dx,0,w-1));iy=mi.UInt32(dr.clip(y0+dy,0,h-1));j=iy*w+ix;q=dr.gather(mi.Point3f,Pb,j);n=dr.gather(mi.Vector3f,Nb,j)
                gx=dx-fx;gy=dy-fy;we=dr.exp(-(gx*gx+gy*gy)*1.1);ge=dr.exp(-dr.square(dr.dot(q-si.p,si.n)/tol))*dr.power(dr.maximum(dr.dot(n,si.n),0),8);ge=dr.select(ok,ge,dr.select(q.x>5e3,1,0));ww=we*(ge+1e-5);ac+=dr.gather(mi.Color3f,Db,j)*ww;wt+=ww
                if Rb is not None:rr+=dr.gather(mi.Color3f,Rb,j)*we*.13
        c=dr.select(ok,ac/wt*al,si.emitter(sc).eval(si))   # the real sky, at full resolution
        if gain is not None:c=c*gain(si.p)
        if extra is not None:c=c+extra(si,al,ok)
        if S.glass:
            g=S.gl.ray_intersect(ray);hit=g.is_valid()&(g.t<dr.select(ok,si.t,1e9));F=dr.select(hit,dr.minimum(1.5*(.04+.96*dr.power(1-dr.abs(dr.dot(g.n,ray.d)),5)),.9),0);c=c*(1-F)+rr*F
        # exposure curve per sample keeps bright edges clean
        c=c/(1+dr.max(c)*.25);o=acc(c,i,W,H,k);return o/np.maximum(1-.25*o.max(-1,keepdims=True),.02)
def bloom(c,k=.05):
    s=cv2.resize(np.minimum(c,8),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);b=sum(cv2.GaussianBlur(s,(0,0),q) for q in(3,9,27))/3;return c*(1-k)+cv2.resize(b,(c.shape[1],c.shape[0]))*k

def caustic(x,z,t):
    """thin moving light ripples"""
    v=0.
    for k,(a,f,sp) in enumerate(((.3,3.1,.8),(1.7,3.9,-.9),(2.6,4.7,1.1),(4.0,5.9,-.7))):
        u=x*math.cos(a)+z*math.sin(a);w=-x*math.sin(a)+z*math.cos(a);v=v+dr.sin(u*f+1.3*dr.sin(w*f*.45+t*sp)+t*sp*1.3)
    return dr.power(dr.maximum(1-dr.abs(v)*.8,0),2.2)

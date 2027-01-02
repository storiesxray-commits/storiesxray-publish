"""MARBLE (xr078): a sculptor's studio where uncarved marble behaves like a sheet over somebody who is still inside.
Path traced with Mitsuba 3 + OIDN. Her and the other statue: museum scans by Three D Scans (free of copyright restrictions). Textures, props, light: Poly Haven (CC0).
x right, y away from us, z up, metres. The block stands at the origin on a timber stand; its front is the plane y=-BD/2."""
import os,json,numpy as np,cv2,mitsuba as mi
from scipy.ndimage import map_coordinates,gaussian_filter
mi.set_variant('scalar_rgb'); T=mi.ScalarTransform4f
HERE=os.path.dirname(os.path.abspath(__file__)); A=HERE+'/a'; PH=os.environ.get('XR_PH','/home/claude/w78/ph'); TMP=os.environ.get('XR_TMP','/dev/shm/marble'); os.makedirs(TMP,exist_ok=True)
BW,BD,BH,ST=1.42,1.22,1.86,.42                                        # the block and its stand
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
_m={}
def memo(k,f):
    if k not in _m:
        if len(_m)>260: [_m.pop(q) for q in list(_m)[:80] if q[0]=='tmp']
        _m[k]=f()
    return _m[k]
def normals(V,F):
    e=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.stack([sum(np.bincount(F[:,k],e[:,c],len(V)) for k in range(3)) for c in range(3)],1); return (N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)).astype(np.float32)
def ply(name,V,F,uv=None,smooth=True,N=None):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int64); uv=np.zeros((len(V),2),np.float32) if uv is None else np.asarray(uv,np.float32)
    if not smooth: V=V[F].reshape(-1,3); uv=uv[F].reshape(-1,2); F=np.arange(len(V)).reshape(-1,3)
    N=normals(V,F) if N is None else N; p=f'{TMP}/{name}_{os.getpid()}.ply'
    with open(p,'wb') as f:
        f.write((f'ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\n'+''.join(f'property float {k}\n' for k in('x','y','z','nx','ny','nz','u','v'))+f'element face {len(F)}\nproperty list uchar uint vertex_indices\nend_header\n').encode()); f.write(np.hstack([V,N,uv]).astype('<f4').tobytes()); q=np.empty(len(F),dtype=[('n','u1'),('i','<u4',3)]); q['n']=3; q['i']=F; f.write(q.tobytes())
    return p
def shape(name,V,F,uv,b,smooth=True,A_=None,**k):                      # loaded at once, so the same file name can be written again
    p=ply(name,V,F,uv,smooth); d={'type':'ply','filename':p,'bsdf':b,**k}
    if A_ is not None: d['to_world']=A_
    o=mi.load_dict(d); os.remove(p); return o
# ---------------------------------------------------------------- materials
def _im(k): return cv2.imread(f'{PH}/{k}.jpg').astype(np.float32)/255
def _save(n,a): p=f'{TMP}/{n}_{os.getpid()}.png'; cv2.imwrite(p,np.uint8(np.clip(a,0,1)*255+.5)); return p
def bm(p,rep=(1,1),raw=False): return {'type':'bitmap','filename':p,'raw':raw,'to_uv':T().scale([rep[0],rep[1],1])}
def pr(c,rough=.5,spec=.5,bump=None,bs=.02,two=True,**k):
    b={'type':'principled','base_color':c if isinstance(c,dict) else {'type':'rgb','value':[float(x) for x in c]},'roughness':rough,'specular':spec,**k}
    if bump: b={'type':'bumpmap','t':bump,'scale':bs,'b':b}
    return mi.load_dict({'type':'twosided','b':b} if two else b)
def marble(kind):
    """raw: quarry face, dull and dusty; worn: carved skin; old: the other statue, warmer; uv in metres"""
    def f():
        N=2048; v=cv2.resize(_im('marble_01_diff'),(N,N)).mean(2); v=v/v.mean(); r=np.random.default_rng(3); lo=sum(a*cv2.resize(r.random((m,m)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC) for a,m in((.55,5),(.30,13),(.15,41)))
        y,x=np.mgrid[0:N,0:N]/N; ve=0
        for k in range(5):                                            # long grey veins: they bend with the stone when it stretches
            c=.1+.2*k+.16*(cv2.resize(r.random((7,7)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)-.5)+.035*(lo-.5); w=.0016+.006*cv2.resize(r.random((9,9)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)**2; ve=ve+np.exp(-np.abs((x*.8+y*.45)%1-c)/np.maximum(w,.0008))*(.35+.65*lo)
        ve=np.clip(ve,0,1); g=cv2.resize(_im('marble_cliff_04_diff'),(N,N)).mean(2); g=g/g.mean(); base=dict(raw=(.70,.685,.655),skin=(.80,.785,.755),old=(.74,.69,.615))[kind]
        k=1+.16*(v-1)+.18*(lo-.5)+(.22 if kind=='raw' else .05)*(g-1); c=np.float32(base)[::-1]*k[...,None]; c=c*(1-ve[...,None]*np.float32([.30,.36,.42])*(1. if kind!='old' else .7))
        return pr(bm(_save('mb'+kind,c),(1/2.,1/2.)),dict(raw=.72,skin=.42,old=.5)[kind],.5,bm(f'{PH}/marble_cliff_04_disp.jpg',(1/.8,1/.8),True),dict(raw=.020,skin=.004,old=.006)[kind])
    return memo(('b','marble',kind),f)
def tx(k,rep,rough=.85,bs=.02,tint=None): return memo(('b',k,rep,rough,tint),lambda:pr(bm(f'{PH}/{k}_diff.jpg' if tint is None else _save('t_'+k,_im(k+'_diff')*np.float32(tint)[::-1]),(rep,rep)),rough,.3,bm(f'{PH}/{k}_disp.jpg',(rep,rep),True),bs))
def col(c,rough=.6,spec=.4,**k): return memo(('b','c',tuple(np.round(c,3)),rough,spec,repr(k)),lambda:pr(c,rough,spec,**k))
MINT=np.array([.28,1.,.80])
# ---------------------------------------------------------------- the block
_r=np.random.default_rng(11); _g=[_r.random((24,24,24)).astype(np.float32)*2-1 for _ in range(5)]
def noise(P,f,k): return map_coordinates(_g[k],((P*f+7.3)%23).T,order=1,mode='wrap')
def rock(P):                                                          # height of the quarry face, metres
    big=noise(P,1.6,0)*.030+noise(P,3.7,1)*.016; fl=noise(P,9.,2); ch=np.abs(noise(P,17.,3)); return big+np.sign(fl)*np.abs(fl)**.6*.0065+.0045*ch+noise(P,48.,4)*.0016
D_=None
def depth():
    global D_
    if D_ is None:
        y=cv2.imread(A+'/her_depth.png',-1).astype(np.float32)/65535*2-1; y=np.where(y>.9,9.,y); z=1.90-(np.arange(1900)+.5)/1000; cut=(z<.19)[:,None]; y=np.where(cut,9.,y); D_={}
        f=np.minimum(y,.34)                                           # behind her: the sheet falls back to the block
        D_[0]=f; D_[1]=gaussian_filter(f,3.); D_[2]=gaussian_filter(f,9.); D_[3]=gaussian_filter(f,24.); D_['m']=(y<5).astype(np.float32)
    return D_
def samp(k,x,z): return map_coordinates(depth()[k],[(1.90-z)*1000-.5,(x+.70)*1000-.5],order=1,mode='nearest')
FACE=(.06,1.47); HAND=(.17,1.30)                                       # her face and her hand, in block coordinates (z above the stand)
def front_y(x,z,out,tight,who=(1.,.0),P=None,seed=0):
    """where the front of the stone is. out: metres she pushes out of it (<=0: nothing shows); tight 0 = a loose thick sheet .. 1 = the finished surface.
    who=(face, body): which part of her pushes"""
    base=-BD/2-rock(np.stack([x,np.full_like(x,-BD/2),z],1)) if P is None else P
    if np.max(out)<=-.4: return base,np.zeros_like(x)
    d=tight*3; lv=[samp(3,x,z),samp(2,x,z),samp(1,x,z),samp(0,x,z)]; i=int(min(d,2.999)); y=lv[i]*(1-(d-i))+lv[i+1]*(d-i)
    f,b=who; w=np.exp(-(((x-.05)/.27)**2+((z-1.38)/.30)**2)**1.3); g=np.clip(f*w+b*(1-w),0,1.2)
    yb=y-.0; near=-.02                                                # her face is at about y=-.02: bring it to the surface first, then out
    lift=(BD/2+near)*1.; s=yb-lift-out*g+(1-g)*.55                    # where she would be
    k=.012+.055*(1-tight); h=np.clip(.5+.5*(base-s)/k,0,1); q=base*(1-h)+s*h-k*h*(1-h); return q,h
def grid(nx,nz): i=np.arange(nx*nz).reshape(nz,nx); a,b,c,d=[q.ravel() for q in(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1])]; return np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])
def rbox(P):                                                          # round the edges of the box a little, and chip them
    h=np.array([BW/2,BD/2,BH/2]); c=np.array([0,0,BH/2]); q=P-c; r=.035+.045*np.clip(noise(P,4.3,1)+.25,0,1)[:,None]; k=np.clip(q,-(h-r),h-r); v=q-k; L=np.linalg.norm(v,axis=1,keepdims=True); return np.where(L>1e-6,k+v/np.maximum(L,1e-6)*r,q)+c
def sides(step=.012):
    def f():
        o=[]; u=lambda n:int(round(n/step))+1
        for ax,s in((0,-1),(0,1),(1,1),(2,1)):
            a,b=[i for i in range(3) if i!=ax]; L=(BW,BD,BH); ga=np.linspace(-L[a]/2,L[a]/2,u(L[a])) if a!=2 else np.linspace(0,BH,u(BH)); gb=np.linspace(-L[b]/2,L[b]/2,u(L[b])) if b!=2 else np.linspace(0,BH,u(BH)); X,Y=np.meshgrid(ga,gb); P=np.zeros((X.size,3)); P[:,a]=X.ravel(); P[:,b]=Y.ravel(); P[:,ax]=s*L[ax]/2 if ax!=2 else BH
            F=grid(len(ga),len(gb)); n=np.zeros(3); n[ax]=s; Q=rbox(P)+n*rock(P)[:,None]
            if ax==0: Q[:,0]-=s*.020*np.clip(1-np.abs(((P[:,1]+.06)%.135)/.0675-1)*2.6,0,1)**.5*ss(.9,1.2,P[:,2]+.25*noise(P,2.,2)*1)        # the drill marks of the quarry
            V=Q[F[0]]; 
            if np.dot(np.cross(V[1]-V[0],V[2]-V[0]),n)<0: F=F[:,::-1]
            o.append((Q,F,np.stack([P[:,1]+.3 if ax==0 else P[:,0]+.7,P[:,2] if ax!=2 else P[:,1]],1)))
        return o
    return memo(('sides',step),f)
def block(o,key,t_,out=-.5,tight=0.,who=(1.,0.),step=.004,A_=None,bsdf=None,dent=None,cached=False,text=None):
    """adds the whole block. out, tight, who: see front_y; dent: extra (x,z,r,h) knocks from inside"""
    b=bsdf or marble('raw'); W=A_ if A_ is not None else T().translate([0,0,ST])
    for j,(V,F,U) in enumerate(sides(.012)): o[f'{key}s{j}']={'type':'instance','to_world':W,'g':memo(('bs',j,id(b)),lambda:mi.load_dict({'type':'shapegroup','m':shape(f'bs{j}',V,F,U,b)}))}
    def mk():
        nx,nz=int(round(BW/step))+1,int(round(BH/step))+1; X,Z=np.meshgrid(np.linspace(-BW/2,BW/2,nx),np.linspace(0,BH,nz)); x,z=X.ravel(),Z.ravel(); P0=np.stack([x,np.full_like(x,-BD/2),z],1); R=memo(('rock',step),lambda:(rbox(P0),rock(P0))); Q=R[0].copy(); base=Q[:,1]-R[1]; y,h=front_y(x,z,out,tight,who,P=base)
        e=ss(0,.07,np.minimum.reduce([x+BW/2,BW/2-x,z,BH-z])); y=base*(1-e)+y*e
        for (dx,dz,dr,dh) in dent or (): y=y-dh*np.exp(-((x-dx)**2+(z-dz)**2)/(2*dr*dr))
        if text: y=y+.045*map_coordinates(carved(text),[(BH-z)*500,(x+BW/2)*500],order=1,mode='nearest')
        Q[:,1]=y; F=grid(nx,nz); return shape('bf'+key,Q,F,np.stack([x+.7,z],1),b)
    if cached: o[key+'f']={'type':'instance','to_world':W,'g':memo(('bfront',text,round(out,3),round(tight,2),tuple(np.round(who,2)),step,id(b)),lambda:mi.load_dict({'type':'shapegroup','m':mk()}))}
    else: o[key+'f']={'type':'instance','to_world':W,'g':mi.load_dict({'type':'shapegroup','m':mk()})}
def carved(text):                                                      # letters cut into the front of a block, 2 mm per pixel
    def f():
        m=np.zeros((int(BH*500),int(BW*500)),np.uint8); L=text.split('\n')
        for i,w in enumerate(L): k=min(4.6,570/cv2.getTextSize(w,cv2.FONT_HERSHEY_TRIPLEX,1,3)[0][0]); (a,h),_=cv2.getTextSize(w,cv2.FONT_HERSHEY_TRIPLEX,k,26); cv2.putText(m,w,((m.shape[1]-a)//2,360+i*190),cv2.FONT_HERSHEY_TRIPLEX,k,255,26,cv2.LINE_AA)
        return gaussian_filter(m.astype(np.float32)/255,1.6)
    return memo(('carved',text),f)
def dusty(w):                                                          # planks under w (0..1) of fine dust: nothing but the colour changes, so it settles without an edge
    w=round(float(w),2)
    def f():
        q=cv2.resize(_im('brown_planks_09_diff'),(1024,1024))*.55+np.float32([.40,.45,.48])*.45; g=cv2.resize(_im('marble_cliff_04_diff'),(1024,1024)).mean(2,keepdims=True); d=q*.28+np.float32([.43,.475,.50])*(.72*(.8+.2*g/g.mean())); a=_im('brown_planks_09_diff'); a=cv2.resize(a,(1024,1024)); m=a.mean(2,keepdims=True); gap=np.clip(m/m.mean()*1.5,0,1); d=a*(1-gap*.97)+d*gap*.97
        return pr(bm(_save('du%d'%int(w*100),a*(1-w)+d*w),(.8,.8)),.8+.15*w,.3*(1-w),bm(f'{PH}/brown_planks_09_disp.jpg',(.8,.8),True),.02*(1-.6*w))
    return memo(('tmp','dusty',w),f)
def stand(o,key,A_=None,h=ST,b=None):
    def f():
        V,F,U=[],[],[]; n=0
        def box(c,s):
            nonlocal n
            for a in range(3):
                for g in(-1,1):
                    b,d=(a+1)%3,(a+2)%3; q=np.zeros((4,3)); q[:,a]=g; q[:,b]=[-1,1,1,-1]; q[:,d]=[-1,-1,1,1]; P=q*s+c; L=max((b,d),key=lambda k:s[k]); S=b if L==d else d; V.append(P); U.append(np.stack([P[:,S]*1.,P[:,L]*1.],1)); F.append((np.array([[0,1,2],[0,2,3]]) if g>0 else np.array([[0,2,1],[0,3,2]]))+n); n+=4
        for i in range(6): box(np.array([-.70+.28*i,0,h-.03]),np.array([.134,.76,.028]))
        for y in(-.55,.55): box(np.array([0,y,h-.11]),np.array([.80,.055,.05]))
        for x in(-.68,.68):
            for y in(-.60,.60): box(np.array([x,y,(h-.16)/2]),np.array([.06,.06,(h-.16)/2]))
        for y in(-.60,.60): box(np.array([0,y,.10]),np.array([.66,.03,.045]))
        return mi.load_dict({'type':'shapegroup','m':shape('stand',np.concatenate(V),np.concatenate(F),np.concatenate(U),b or tx('brown_planks_09',.8,.8,.02),smooth=False)})
    o[key]={'type':'instance','to_world':A_ if A_ is not None else T(),'g':memo(('stand',h),f) if b is None else f()}
# ---------------------------------------------------------------- people of stone
def npz(n): return memo(('npz',n),lambda:(lambda d:(d['v'],d['f']))(np.load(f'{A}/{n}.npz')))
def figure(o,key,name,A_,b=None,inv=False):
    b=b or marble('skin' if name=='her' else 'old')
    def f(): V,F=npz(name); return mi.load_dict({'type':'shapegroup','m':shape(name,V,F,np.stack([V[:,0]+V[:,1]*.5+1,V[:,2]],1),b)})
    o[key]={'type':'instance','to_world':A_,'g':memo(('fig',name,id(b)),f)}
# ---------------------------------------------------------------- props (glTF from Poly Haven)
def gltf(name):
    def f():
        D=f'{PH}/m/{name}'; d=json.load(open(f'{D}/{name}.gltf')); B=[open(f"{D}/{b['uri']}",'rb').read() for b in d['buffers']]; ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; nc={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
        def acc(i): a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; n=nc[a['type']]; dt=np.dtype(ty[a['componentType']]); off=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or dt.itemsize*n; return np.stack([np.frombuffer(B[v['buffer']],dt,a['count'],off+k*dt.itemsize) if st==dt.itemsize*n and n==1 else np.ndarray((a['count'],),dt,B[v['buffer']],off+k*dt.itemsize,(st,)) for k in range(n)],1)
        out={}
        for j,nd in enumerate(d['nodes']):
            if 'mesh' not in nd: continue
            for i,p in enumerate(d['meshes'][nd['mesh']]['primitives']):
                V=acc(p['attributes']['POSITION']).astype(np.float64)*np.array(nd.get('scale',[1,1,1]))
                if 'rotation' in nd: x,y,z,w=nd['rotation']; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); V=V@R.T
                V=V+np.array(nd.get('translation',[0,0,0])); V=np.stack([V[:,0],-V[:,2],V[:,1]],1); U=acc(p['attributes']['TEXCOORD_0']).astype(np.float32).copy(); U[:,1]=1-U[:,1]; F=acc(p['indices']).reshape(-1,3).astype(np.int64); q=d['images'][d['textures'][d['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri'] if 'baseColorTexture' in d['materials'][p['material']].get('pbrMetallicRoughness',{}) else None
                out[f'{j}_{i}']=shape(f'{name}{j}{i}',V,F,U,pr(bm(f'{D}/{q}') if q else (.3,.3,.3),.6,.4))
        return mi.load_dict({'type':'shapegroup',**{'p'+k:v for k,v in out.items()}})
    return memo(('gltf',name),f)
def prop(o,key,name,pos,rz=0,s=1.,rx=0,ry=0): o[key]={'type':'instance','to_world':T().translate([float(x) for x in pos]).rotate([0,0,1],rz).rotate([0,1,0],ry).rotate([1,0,0],rx).scale(s),'g':gltf(name)}
def chisel(o,key,A_,w=0.):
    """a point chisel, 24 cm, lying along x"""
    def f():
        n=20; t=np.linspace(0,2*np.pi,n,endpoint=False); X=np.array([0,.004,.03,.05,.07,.19,.232,.24]); R=np.array([.0125,.0135,.0115,.0095,.0095,.0095,.003,.0006]); V=np.concatenate([np.stack([np.full(n,x),r*np.cos(t),r*np.sin(t)],1) for x,r in zip(X,R)]); F=[]
        for a in range(len(X)-1):
            for i in range(n): j=(i+1)%n; F+=[[a*n+i,a*n+j,a*n+n+j],[a*n+i,a*n+n+j,a*n+n+i]]
        c=len(V); V=np.vstack([V,[[0,0,0]]]); F+=[[c,(i+1)%n,i] for i in range(n)]; return mi.load_dict({'type':'shapegroup','m':shape('chisel',V,np.array(F),None,pr(tuple(np.array([.20,.19,.185])*(1-w)+np.array([.50,.475,.43])*w),.42+.5*w,.6*(1-w),metallic=.85*(1-w)))})
    o[key]={'type':'instance','to_world':A_,'g':memo(('chisel',round(w,2)),f)}
# ---------------------------------------------------------------- the room
def quad(P,uv): return np.float32(P),np.array([[0,1,2],[0,2,3]]),np.float32(uv)
def room(o,wall=3.4,left=-4.2,right=4.6,top=5.2,front=-9.,win=True):
    def f():
        g={}; L=lambda n,q,b:g.__setitem__(n,shape(n,*q,b,smooth=False))
        L('floor',quad([(left,front,0),(right,front,0),(right,wall,0),(left,wall,0)],[(left,front),(right,front),(right,wall),(left,wall)]),tx('concrete_floor_worn_001',.42,.75,.03,tint=(1.05,1.0,.94))); L('back',quad([(left,wall,0),(right,wall,0),(right,wall,top),(left,wall,top)],[(left,0),(right,0),(right,top),(left,top)]),tx('rough_plaster_brick_02',.36,.95,.02,tint=(.66,.62,.60)))
        L('right',quad([(right,wall,0),(right,front,0),(right,front,top),(right,wall,top)],[(0,0),(wall-front,0),(wall-front,top),(0,top)]),tx('worn_plaster_wall',.36,.95,.04)); L('ceil',quad([(left,wall,top),(right,wall,top),(right,front,top),(left,front,top)],[(0,0),(9,0),(9,12),(0,12)]),tx('brown_planks_09',.5,.9,.02,tint=(.5,.47,.44)))
        y0,y1,z0,z1=-2.6,.5,1.1,4.5; b=tx('worn_plaster_wall',.36,.95,.04)  # the wall with the window
        for n,(a,c,d,e) in dict(wa=(front,y0,0,top),wb=(y1,wall,0,top),wc=(y0,y1,0,z0),wd=(y0,y1,z1,top)).items(): L(n,quad([(left,a,d),(left,c,d),(left,c,e),(left,a,e)],[(a,d),(c,d),(c,e),(a,e)]),b)
        V,F=[],[]; n=0
        for c,s in [((left,y,2.8),(.05,.028,1.7)) for y in np.linspace(y0,y1,6)]+[((left,-1.05,z),(.05,1.55,.026)) for z in np.linspace(z0,z1,6)]:
            for a in range(3):
                for q_ in(-1,1): bb,d=(a+1)%3,(a+2)%3; q=np.zeros((4,3)); q[:,a]=q_; q[:,bb]=[-1,1,1,-1]; q[:,d]=[-1,-1,1,1]; V.append(q*np.array(s)+np.array(c)); F.append((np.array([[0,1,2],[0,2,3]]) if q_>0 else np.array([[0,2,1],[0,3,2]]))+n); n+=4
        g['bars']=shape('bars',np.concatenate(V),np.concatenate(F),None,col((.10,.11,.12),.5),smooth=False); return mi.load_dict({'type':'shapegroup',**g})
    o['room']={'type':'instance','to_world':T(),'g':memo(('room',wall,left,right,top,front),f)}
def dress(o):
    """the things of somebody who works here"""
    prop(o,'lad','wooden_ladder',(2.7,2.75,0),12,1.); prop(o,'cr1','wooden_crate_01',(-2.9,2.5,0),14); prop(o,'cr2','wooden_crate_01',(-3.0,2.55,.62),-9,.8); prop(o,'stl','wooden_stool_01',(1.55,.85,0),30); prop(o,'bkt','wooden_bucket_01',(-1.75,1.25,0),0); r=np.random.default_rng(5)
    def f():
        V,F=[],[]; n=0; ico=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); fc=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
        for _ in range(900): a=r.uniform(0,6.28); d=.75+abs(r.normal())*.7; s=.004+.016*r.random()**4; V.append(ico*s*r.uniform(.4,1.2,(6,3))+[d*np.cos(a)*1.1,d*np.sin(a)-.1,s*.35]); F.append(fc+n); n+=6
        return mi.load_dict({'type':'shapegroup','m':shape('chips',np.concatenate(V),np.concatenate(F),None,col((.72,.70,.66),.8),smooth=False)})
    o['chips']={'type':'instance','to_world':T(),'g':memo(('chips',),f)}
def sun(o,k=1.,pos=(-9.2,-3.45,4.6),to=(0,-.65,1.5),c=(1.,.93,.82),r=.38): d=np.array(pos,float); o['sun']={'type':'disk','to_world':T().look_at([float(x) for x in pos],[float(x) for x in to],[0,0,1]).scale(r),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(x*k*1900) for x in c]}},'bsdf':col((0,0,0))}
def panel(o,key,pos,to,w,h,c,k): o[key]={'type':'rectangle','to_world':T().look_at([float(x) for x in pos],[float(x) for x in to],[0,0,1]).scale([w/2,h/2,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(x*k) for x in c]}},'bsdf':col((0,0,0))}
def orb(o,key,pos,r,c,k): o[key]={'type':'sphere','center':[float(x) for x in pos],'radius':float(r),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(x*k) for x in c]}}}
def spot(o,key,pos,to,c,k,cut=24.,beam=14.): o[key]={'type':'spot','to_world':T().look_at([float(x) for x in pos],[float(x) for x in to],[0,1,0] if abs(pos[0]-to[0])+abs(pos[1]-to[1])<1e-3 else [0,0,1]),'intensity':{'type':'rgb','value':[float(x*k) for x in c]},'cutoff_angle':cut,'beam_width':beam}
def dust(o,key,d,x0=-.25,x1=.72,y0=-.765,y1=-.60,CH=None):
    """what the years leave on the stand and on the chisel; d metres thick"""
    if d<=1e-5: return
    nx,ny=800,420; X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); z=np.zeros_like(X); 
    if CH: cx,cy,a=CH; c,s=np.cos(a),np.sin(a); u=((X-cx)*c+(Y-cy)*s)/1.35; v=(-(X-cx)*s+(Y-cy)*c)/1.35; r=.0080+.0025*ss(.04,.0,u); z=np.where((u>0)&(u<.235)&(np.abs(v)<r),.0095+np.sqrt(np.maximum(r*r-v*v,0)),0.); z=gaussian_filter(z*1.35,(.5,1.5))
    P=np.stack([X.ravel(),Y.ravel(),np.zeros(X.size)],1); n=.60+.22*noise(P,31.,2)+.16*noise(P,140.,3)+.34*noise(P,6.,0)+.10*noise(P,300.,4); h=z.ravel()+ST+d*n-.0042*(1-ss(.0,.013,d)*.8); e=np.minimum.reduce([P[:,0]-x0,x1-P[:,0],P[:,1]-y0,y1-P[:,1]]); P[:,2]=np.where(e<.004,ST-.01,h); o[key]=shape('dust',P,grid(nx,ny),P[:,:2],col((.50,.475,.43),.95,.1))
def pools(o,key,lit,pos=(-16.,-22.,58.),to=(0,14.,0),span=46.,k=1.,N=900):
    """light from high above, one pool per plinth: lit = [(x,y,r,(r,g,b))]. One emitter, so a hundred pools cost the same as one"""
    im=np.zeros((N,N,3),np.float32); cam=(pos,to); D=np.linalg.norm(np.array(pos)-np.array(to)); fov=np.degrees(2*np.arctan(span/2/D))
    for x,y,r,c in lit:
        if max(c)<.004: continue
        u,v,kk,_=project(cam,fov,N,N,(x,y,1.0)); cv2.circle(im,(int(u*16),int(v*16)),int(r*kk*16),[float(q) for q in c],-1,cv2.LINE_AA,4)
    im=cv2.GaussianBlur(im,(0,0),N/span*.13); o[key]={'type':'projector','irradiance':{'type':'bitmap','bitmap':mi.Bitmap(im[:,::-1].copy() if 0 else im),'raw':True},'scale':float(k*D*D),'fov':float(fov),'to_world':T().look_at([float(x) for x in pos],[float(x) for x in to],[0,0,1])}
# ---------------------------------------------------------------- picture
def denoise(c,a,n): import pyoidn; return np.asarray(pyoidn.denoise(c,a,n,hdr=True))
def render(objs,cam,fov,W,H,spp=12,env=('artist_workshop',.05,0.),lens=0.,focus=3.,depth=5,seed=0,guides=False):
    o,t=cam; d={'type':'scene','integrator':{'type':'aov','aovs':'dd:depth,al:albedo,nn:sh_normal','img':{'type':'path','max_depth':depth}},'env':memo(('env',)+tuple(np.round(env[1:],3)),lambda:mi.load_dict({'type':'constant','radiance':{'type':'rgb','value':[.0003,.0004,.0006]}} if env[1]<0 else {'type':'envmap','filename':f'{PH}/{env[0]}_4k.hdr','scale':float(env[1]),'to_world':T().rotate([0,0,1],env[2]).rotate([1,0,0],90)}))}
    G={id(v['g']):v['g'] for v in objs.values() if isinstance(v,dict) and v.get('type')=='instance'}; d.update({f'zz{i}':g for i,g in enumerate(G.values())}); d.update(objs)
    d['sensor']={'type':'thinlens' if lens else 'perspective','fov':float(fov),'fov_axis':'y','near_clip':.02,'far_clip':300,'to_world':T().look_at([float(x) for x in o],[float(x) for x in t],[0,0,1]),'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'},'sampler':{'type':'independent','sample_count':spp},**({'aperture_radius':float(lens),'focus_distance':float(focus)} if lens else {})}
    a=np.array(mi.render(mi.load_dict(d),spp=spp,seed=seed)).astype(np.float32); c=np.minimum(np.nan_to_num(a[...,:3]),25); c=np.nan_to_num(denoise(*[np.ascontiguousarray(x) for x in(c,a[...,4:7],a[...,7:10])])); return (c,a) if guides else c
def tone(c,ex=1.):
    c=np.maximum(c*ex,0); L=c.max(2,keepdims=True); K=np.where(L>.45,.45+.57*(1-np.exp(-np.log2(np.maximum(L,.45)/.45)*.55)),L); c=c*K/np.maximum(L,1e-5); return np.ascontiguousarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255+.5)[...,::-1])
def project(cam,fov,W,H,p):
    o,t=map(lambda v:np.array(v,float),cam); f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=np.array(p,float)-o; z=q@f; k=(H/2)/np.tan(np.radians(fov/2)); return W/2+k*(q@r)/z,H/2-k*(q@u)/z,k/z,z

from kit import *
def loft(pts,rad,n=20,cl=True):
    """pts (k,3) centres, rad (k,2) half-widths (side, vertical); smooth-resampled tube"""
    P=np.array(pts,float); R=np.array(rad,float); 
    if R.ndim==1: R=np.stack([R,R],1)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=max(24,len(P)*7); u=np.linspace(0,d[-1],m)
    def sp(y):
        k=np.gradient(y,d); i=np.clip(np.searchsorted(d,u,side='right')-1,0,len(d)-2); h=d[i+1]-d[i]; t=(u-d[i])/h; return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h*k[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h*k[i+1]
    Q=np.stack([sp(P[:,j]) for j in range(3)],1); W=np.maximum(np.stack([sp(R[:,j]) for j in range(2)],1),.004); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    V=[];F=[]
    for i in range(m):
        s_=np.cross(T[i],(0,0,1)) if abs(T[i][2])<.93 else np.cross(T[i],(1,0,0))*-1; s_=np.array(s_); s_/=np.linalg.norm(s_); 
        if abs(s_[1])>.3 and s_[1]<0: s_=-s_
        w=np.cross(s_,T[i]); 
        for k in range(n): a=2*math.pi*k/n; V.append(Q[i]+s_*math.cos(a)*W[i,0]+w*math.sin(a)*W[i,1])
    for i in range(m-1):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    F.append(tuple(range(n))[::-1]); F.append(tuple((m-1)*n+k for k in range(n))); return V,F
AX={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}
_M={}
def cloth(col,rough=.9,sc=60,stripe=None):
    k=('c',tuple(col),stripe)
    if k in _M: return _M[k]
    m=mat('cl',col,rough,Sheen_Weight=.3); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=7.,Detail=7.); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs['Fac'],[(.3,[q*.55 for q in col]),(.7,[min(1,q*1.25) for q in col])]); L(r.outputs[0],b.inputs['Base Color']); w=N(t,'ShaderNodeTexWave',Scale=9.,Distortion=5.,Detail=3.); w.inputs['Detail Scale'].default_value=1.2; L(tc.outputs['Object'],w.inputs[0]); f=N(t,'ShaderNodeTexNoise',Scale=320.); L(tc.outputs['Object'],f.inputs[0]); ad=N(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(f.outputs['Fac'],ad.inputs[0]); ad.inputs[1].default_value=.12; L(w.outputs['Fac'],ad.inputs[2]); bp=N(t,'ShaderNodeBump',Strength=.3,Distance=.018); L(ad.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); _M[k]=m; return m
def skinm(col):
    k=('s',tuple(col))
    if k in _M: return _M[k]
    m=mat('sk',col,.5,Subsurface_Weight=.12,Subsurface_Scale=.01); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=14.,Detail=8.); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs['Fac'],[(.3,[q*.72 for q in col]),(.7,[min(1,q*1.18) for q in col])]); L(r.outputs[0],b.inputs['Base Color']); v=N(t,'ShaderNodeTexNoise',Scale=160.,Detail=4.); L(tc.outputs['Object'],v.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.25,Distance=.004); L(v.outputs['Fac'],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); _M[k]=m; return m
def rot(a,bone,ax,deg):
    pb=a.pose.bones[bone]; bpy.context.view_layer.update(); M=pb.matrix.copy(); h=M.to_translation(); v=AX[ax] if isinstance(ax,str) else Vector(ax); pb.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,v)@Matrix.Translation(-h)@M; bpy.context.view_layer.update()
def limb(a,s,up,fwd=0,bend=0):
    """arm: up = degrees the arm drops from the rest pose toward the body, fwd swing, elbow bend"""
    k=1 if s=='L' else -1; rot(a,f'upperarm01.{s}','y',k*up); rot(a,f'upperarm01.{s}','x',-fwd)
    if bend: rot(a,f'lowerarm01.{s}','x',-bend)
def fist(a,s,deg=62):
    """curl the fingers around something"""
    for f in range(1,6):
        for j in range(1,4):
            pb=a.pose.bones.get(f'finger{f}-{j}.{s}')
            if pb: pb.matrix_basis=pb.matrix_basis@Matrix.Rotation(math.radians(deg*(.5 if f==1 else 1.)),4,'X')
    bpy.context.view_layer.update()
def leg(a,s,fwd,knee=0):
    rot(a,f'upperleg01.{s}','x',-fwd); 
    if knee: rot(a,f'lowerleg01.{s}','x',knee); rot(a,f'foot.{s}','x',(fwd-knee)*.6)
def strands(V,NV,rest,mem,F,col,n,beard,seed,parts,hl=.19):
    """real strands: they leave the scalp, fall with gravity and keep off the skull and the shoulders"""
    rg=np.random.RandomState(seed+7); L=list(mem['helper-l-eye']); Q=list(mem['helper-r-eye']); ez=rest[L][:,2].mean(); fy=rest[L][:,1].min(); sc=list(mem['scalp']); C=V[sc].mean(0); eyes=(V[L].mean(0)+V[Q].mean(0))/2; fw=eyes-C; up=np.array([0,0,1.]); f0=fw; sd=V[L].mean(0)-V[Q].mean(0); print('skew',(C-eyes)@(sd/np.linalg.norm(sd)),sd,fw); sd=sd-up*(sd@up); sd/=np.linalg.norm(sd); fw=np.cross(up,sd); fw*=np.sign(fw@f0); C=C-sd*((C-eyes)@sd); ez2=eyes[2]; C=C-up*.055+fw*.0; R0=np.linalg.norm(V[sc]-C,axis=1).mean(); FF=((V[sc]-C)@fw).max()
    hm=mat('strand',col,.42); hm2=mat('strand2',tuple(q*.55 for q in col),.5); bd=mem['body']
    def grow(ids,n_,ln,th,nm,mode):
        ids=set(ids); fs=[f for f in F if all(i in ids for i in f)]
        if not fs: return
        ar=np.array([np.linalg.norm(np.cross(rest[f[1]]-rest[f[0]],rest[f[2]]-rest[f[0]])) for f in fs]); pk=rg.choice(len(fs),n_,p=ar/ar.sum())
        for k,m in((0,hm),(1,hm2)):
            cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=th; cu.bevel_resolution=0; cu.materials.append(m)
            clump=rg.randn(60,3)
            for j in pk[k::2]:
                f=fs[j]; w_=rg.dirichlet(np.ones(len(f))); p=(V[list(f)]*w_[:,None]).sum(0); nv=(NV[list(f)]*w_[:,None]).sum(0); nv/=np.linalg.norm(nv)+1e-9; l=ln*rg.uniform(.6,1.15); seg=8 if mode=='hair' else 5; st=l/seg; cl=clump[int(j)//7%60]
                if mode=='hair': fr=(p-C)@fw; s_=np.sign((p-C)@sd+rg.randn()*.01); k_=max(0,min(1,(fr+.03)/.07)); d=nv*(.55-.05*k_)+up*.12+(sd*s_*rg.uniform(.15,.8)-fw*.45)*k_; g_=.40
                else: d=nv*.7-up*.55+fw*.12; g_=.18
                P=[p-nv*.002]
                for i in range(seg):
                    d=d/np.linalg.norm(d)+np.array([0,0,-g_])+cl*.09+rg.randn(3)*.10; q=P[-1]+d/np.linalg.norm(d)*st
                    if mode=='hair':
                        v=q-C; r=np.linalg.norm(v); lo=R0*1.05+.004*(i%3)
                        if q[2]>C[2]-.07 and r<lo: q=C+v/r*lo
                        f0_=(q-C)@fw-(FF+.004+.003*(i%3))     # hair lies on the forehead, it does not stand out like a visor
                        if f0_>0: q=q-fw*f0_
                        if q[2]<ez2+.040 and (q-C)@fw>-.05: # leave the face open
                            s1=(q-C)@sd; s2=np.sign(s1) or 1.; w2=.080+.004*(i%4)
                            if abs(s1)<w2: q=q+sd*(s2*w2-s1)
                            f1=(q-C)@fw; lim=-.040+.004*(i%3); q=q-fw*max(0,f1-lim)
                        if q[2]<C[2]-.05: # beside the neck, never over the face
                            fr=(q-C)@fw
                            if fr>.045: q=q-fw*(fr-.045)
                    P.append(q)
                sp=cu.splines.new('POLY'); sp.points.add(len(P)-1)
                for i,(a_,q) in enumerate(zip(sp.points,P)): a_.co=(*q,1); a_.radius=1-.75*i/seg
            o=link(bpy.data.objects.new(nm,cu)); parts.append(o)
    if n: grow(sc,n,hl,.0009,'hr','hair')
    if beard:
        x=np.abs(rest[:,0]); z=rest[:,2]-ez; y=rest[:,1]-fy
        grow([i for i in bd if y[i]<.085 and ((x[i]<.032 and -.128<z[i]<-.074) or (.032<=x[i]<.075 and -.125<z[i]<-.045+.5*(max(0,y[i]-.03))) or (x[i]<.030 and -.064<z[i]<-.050))],beard,.05,.0008,'bh','beard')
def person(pose=None,top=None,skirt=None,skirtlen=.45,pants=None,hair=(.02,.012,.008),long=False,male=1.,skin=(.36,.19,.11),seed=0,age=.5,sleeve=1.,hood=None,sub=1,weight=.45,asset='person',shoes=None,wild=0,beard=0,gaze=0.,hl=.19):
    H=di("mpfb.services.humanservice","HumanService"); r=random.Random(seed)
    h=human(gender=male,age=min(1,max(0,age+r.uniform(-.04,.10))),weight=weight+r.uniform(-.08,.12),muscle=.6+r.uniform(-.1,.2),proportions=.6,african=.33,asian=.33,caucasian=.34); a=H.add_builtin_rig(h,"default")
    bpy.context.view_layer.update(); rest=np.array([v.co[:] for v in h.data.vertices]) if not h.data.shape_keys else None
    dg=bpy.context.evaluated_depsgraph_get(); rest=np.array([v.co[:] for v in h.evaluated_get(dg).to_mesh().vertices])
    if pose: pose(a)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=h.evaluated_get(dg).to_mesh(); V=np.array([v.co[:] for v in me.vertices]); NV=np.array([v.normal[:] for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]
    G={g.name:g.index for g in h.vertex_groups}; inv={v:k for k,v in G.items()}; mem={}
    want={'body','helper-tights','helper-skirt','helper-hair','scalp','helper-l-eye','helper-r-eye'}
    for i,v in enumerate(h.data.vertices):
        for g in v.groups:
            n=inv.get(g.group)
            if n in want and g.weight>.5: mem.setdefault(n,set()).add(i)
    zmin,zmax=rest[:,2].min(),rest[list(mem['body']),2].max(); Ht=zmax; parts=[]
    def part(ids,off,m,name,solid=0):
        fs=[f for f in F if all(i in ids for i in f)]
        if not fs: return
        used=sorted({i for f in fs for i in f}); mp={q:k for k,q in enumerate(used)}; o=mesh(name,V[used]+NV[used]*off,[[mp[i] for i in f] for f in fs],m)
        if solid: q=o.modifiers.new('t','SOLIDIFY'); q.thickness=solid; q.offset=1
        if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
        parts.append(o)
    part(mem['body'],0,skinm(skin),'body')
    for q in('helper-l-eye','helper-r-eye'):
        if q not in mem: continue
        part(mem[q],0,_M.setdefault('scl',None) or _M.__setitem__('scl',mat('scl',(.62,.58,.54),.12)) or _M['scl'],'eye'); ids=list(mem[q]); fr_=min(ids,key=lambda i:rest[i,1]); c_=V[ids].mean(0); d_=V[fr_]-c_; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068 if not gaze else .0079,segments=24,ring_count=12,location=tuple(c_+d_*(.62 if not gaze else .60)+np.array([0,0,gaze]))); o=bpy.context.object; o.name='iris'; o.data.shade_smooth(); o.data.materials.append(_M.get('iris') or _M.setdefault('iris',mat('iris',(.018,.010,.006),.08))); o.data.transform(Matrix.Translation(o.location)); o.location=(0,0,0); parts.append(o)
    ti=mem.get('helper-tights',set()); hx=np.abs(rest[:,0]); hand=hx.max()
    if top: part({i for i in ti if rest[i,2]>Ht*.50 and hx[i]<.17+sleeve*(hand*.80-.17)},.012,cloth(top),'top',.004)
    if pants: part({i for i in ti if rest[i,2]<Ht*.58 and rest[i,2]>Ht*.05},.012,cloth(pants),'pants',.004)
    if shoes: part({i for i in mem['body'] if rest[i,2]<Ht*.062},.011,cloth(shoes),'shoe',.006)
    if skirt: part({i for i in mem['helper-skirt'] if rest[i,2]>Ht*(.60-skirtlen)},.01,cloth(skirt),'skirt',.005)
    hm=mat('hair',hair,.55); 
    if wild or beard: strands(V,NV,rest,mem,F,hair,wild,beard,seed,parts,hl)
    if wild: part(mem['scalp'],.004,hm,'cap',.003)
    elif hood:
        hc=rest[list(mem['scalp'])]; yf=np.quantile(hc[:,1],.30); part({i for i in mem['helper-hair'] if rest[i,2]>Ht*.72 and not(rest[i,1]<yf and hx[i]<.075 and rest[i,2]<Ht*.972)},.02,cloth(hood),'hood',.03); o=parts[-1]; o.modifiers.clear(); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.035; q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.014; q=o.modifiers.new('s','SMOOTH'); q.iterations=14; q.factor=.7
    elif long: hc=rest[list(mem['scalp'])]; yf=np.quantile(hc[:,1],.12); part({i for i in mem['helper-hair'] if not(rest[i,1]<yf and hx[i]<.085 and rest[i,2]<Ht*.965)},.004,hm,'hair',.012); part(mem['scalp'],.012,hm,'cap',.006)
    elif hair: part(mem['scalp'],.008,hm,'hair',.006)
    hd=h.data; bpy.data.objects.remove(h); bpy.data.objects.remove(a); bpy.data.meshes.remove(hd)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in parts:
        if o.type!='MESH': continue
        nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); od=o.data; o.modifiers.clear(); o.data=nm; bpy.data.meshes.remove(od)
    e=bpy.data.objects.new(asset,None); link(e)
    for i_,o in enumerate(parts): o.parent=e; o['i']=i_
    return e
def copies(e,loc,rz=0,sc=1.):
    n=link(bpy.data.objects.new('i',None)); n.location=loc; n.rotation_euler[2]=rz; n.scale=(sc,)*3
    for c in e.children:
        k=c.copy(); link(k); k.parent=n; k['i']=c.get('i',0)
    return n
def stride(p,A):
    """leg angle: during contact (straight knee, cos(p)>0) the foot moves at constant speed, like the ground under a walking body. Cycles are PLAYED WITH FALLING PHASE: the bent leg is the one that swings forward"""
    p=(p+math.pi/2)%(2*math.pi)-math.pi/2
    return math.degrees(math.asin(p/(math.pi/2)*math.sin(math.radians(A)))) if p<=math.pi/2 else A*math.sin(p)
def walk(ph,arm=33,swing=25,A=28.):
    def f(a):
        s=math.sin(ph); limb(a,'L',arm,-swing*s,18); limb(a,'R',arm,swing*s,18); leg(a,'L',stride(ph,A),max(0,-math.cos(ph))*45); leg(a,'R',stride(ph+math.pi,A),max(0,math.cos(ph))*45)
    return f
def pull(ph):
    def f(a):
        s=math.sin(ph); rot(a,'spine05','x',26); limb(a,'L',26,52,42); limb(a,'R',26,34,62); leg(a,'L',34*s,max(0,s)*30); leg(a,'R',-34*s,max(0,-s)*30); rot(a,'neck01','x',-14)
    return f
if __name__=='__main__':
    boot(); s=scene((1280,640),20,3)
    P=[person(walk(1.2),skirt=(.75,.70,.60),skirtlen=.22,seed=1),person(pull(1.2),skirt=(.75,.70,.60),skirtlen=.22,seed=2),person(walk(.6),top=(.30,.13,.06),skirt=(.30,.13,.06),skirtlen=.5,seed=3),person(walk(2.4),top=(.16,.10,.06),pants=(.10,.08,.06),skirt=(.16,.10,.06),skirtlen=.18,hair=(.30,.14,.05),long=True,seed=4,skin=(.62,.36,.26)),person(walk(.2),male=0.,top=(.45,.36,.25),skirt=(.45,.36,.25),skirtlen=.55,long=True,seed=5,hood=(.5,.42,.3))]
    for i,e in enumerate(P): e.location=(-2.6+i*1.3,0,0); e.rotation_euler[2]=.5-.2*i
    mesh('fl',[(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[(0,1,2,3)],mat('f',(.35,.3,.25)))
    world([(0,(.3,.25,.2)),(.5,(.6,.5,.4)),(1,(.2,.3,.5))],.7); sun((50,0,-40),4,(1,.85,.7)); cam((0,-6.5,1.5),(0,0,.95),42); out('/tmp/b/ppl',False)

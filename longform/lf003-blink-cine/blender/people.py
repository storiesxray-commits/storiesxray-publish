from kit import *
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
def leg(a,s,fwd,knee=0):
    rot(a,f'upperleg01.{s}','x',-fwd); 
    if knee: rot(a,f'lowerleg01.{s}','x',knee); rot(a,f'foot.{s}','x',(fwd-knee)*.6)
def person(pose=None,top=None,skirt=None,skirtlen=.45,pants=None,hair=(.02,.012,.008),long=False,male=1.,skin=(.36,.19,.11),seed=0,age=.5,sleeve=1.,hood=None,sub=1,weight=.45,asset='person',shoes=None):
    H=di("mpfb.services.humanservice","HumanService"); r=random.Random(seed)
    h=human(gender=male,age=min(1,max(0,age+r.uniform(-.04,.10))),weight=weight+r.uniform(-.08,.12),muscle=.6+r.uniform(-.1,.2),proportions=.6,african=.33,asian=.33,caucasian=.34); a=H.add_builtin_rig(h,"default")
    bpy.context.view_layer.update(); rest=np.array([v.co[:] for v in h.data.vertices]) if not h.data.shape_keys else None
    dg=bpy.context.evaluated_depsgraph_get(); rest=np.array([v.co[:] for v in h.evaluated_get(dg).to_mesh().vertices])
    if pose: pose(a)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=h.evaluated_get(dg).to_mesh(); V=np.array([v.co[:] for v in me.vertices]); NV=np.array([v.normal[:] for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]
    G={g.name:g.index for g in h.vertex_groups}; inv={v:k for k,v in G.items()}; mem={}
    want={'body','helper-tights','helper-skirt','helper-hair','scalp'}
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
    ti=mem.get('helper-tights',set()); hx=np.abs(rest[:,0]); hand=hx.max()
    if top: part({i for i in ti if rest[i,2]>Ht*.50 and hx[i]<.17+sleeve*(hand*.80-.17)},.012,cloth(top),'top',.004)
    if pants: part({i for i in ti if rest[i,2]<Ht*.58 and rest[i,2]>Ht*.05},.012,cloth(pants),'pants',.004)
    if shoes: part({i for i in mem['body'] if rest[i,2]<Ht*.062},.011,cloth(shoes),'shoe',.006)
    if skirt: part({i for i in mem['helper-skirt'] if rest[i,2]>Ht*(.60-skirtlen)},.01,cloth(skirt),'skirt',.005)
    hm=mat('hair',hair,.55); 
    if hood:
        hc=rest[list(mem['scalp'])]; yf=np.quantile(hc[:,1],.30); part({i for i in mem['helper-hair'] if rest[i,2]>Ht*.72 and not(rest[i,1]<yf and hx[i]<.075 and rest[i,2]<Ht*.972)},.02,cloth(hood),'hood',.03); o=parts[-1]; o.modifiers.clear(); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.035; q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.014; q=o.modifiers.new('s','SMOOTH'); q.iterations=14; q.factor=.7
    elif long: hc=rest[list(mem['scalp'])]; yf=np.quantile(hc[:,1],.12); part({i for i in mem['helper-hair'] if not(rest[i,1]<yf and hx[i]<.085 and rest[i,2]<Ht*.965)},.004,hm,'hair',.012); part(mem['scalp'],.012,hm,'cap',.006)
    elif hair: part(mem['scalp'],.008,hm,'hair',.006)
    hd=h.data; bpy.data.objects.remove(h); bpy.data.objects.remove(a); bpy.data.meshes.remove(hd)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in parts:
        nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); od=o.data; o.modifiers.clear(); o.data=nm; bpy.data.meshes.remove(od)
    e=bpy.data.objects.new(asset,None); link(e)
    for i_,o in enumerate(parts): o.parent=e; o['i']=i_
    return e
def copies(e,loc,rz=0,sc=1.):
    n=link(bpy.data.objects.new('i',None)); n.location=loc; n.rotation_euler[2]=rz; n.scale=(sc,)*3
    for c in e.children:
        k=c.copy(); link(k); k.parent=n; k['i']=c.get('i',0)
    return n
def walk(ph,arm=33,swing=25):
    def f(a):
        s=math.sin(ph); limb(a,'L',arm,-swing*s,18); limb(a,'R',arm,swing*s,18); leg(a,'L',28*s,max(0,-math.cos(ph))*45); leg(a,'R',-28*s,max(0,math.cos(ph))*45)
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

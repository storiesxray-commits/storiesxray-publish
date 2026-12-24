import bpy, sys, importlib, logging, numpy as np, os
def boot():
    import addon_utils
    try:
        bpy.context.preferences.extensions.repos
    except Exception as e: print(e)
    r=addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    print("enabled",bool(r))
def di(p,k):
    for a in list(sys.modules):
        if a.endswith(p): return getattr(importlib.import_module(a),k)
    raise ValueError(p)
def human(**kw):
    H=di("mpfb.services.humanservice","HumanService"); T=di("mpfb.services.targetservice","TargetService"); P=di("mpfb.entities.objectproperties","HumanObjectProperties")
    h=H.create_human(mask_helpers=False)
    for k,v in kw.items(): P.set_value(k,v,entity_reference=h)
    T.reapply_macro_details(h); return h
import math, random
from mathutils import Vector
def nt(m): 
    m.use_nodes=True; return m.node_tree
def N(t,ty,**k):
    n=t.nodes.new(ty)
    for a,b in k.items():
        if a in n.inputs: n.inputs[a].default_value=b
        else: setattr(n,a,b)
    return n
def build(env,close=0.0,res=(1280,720),spp=48,rx=1.0,strength=1.4,rot=0.0):
    boot(); s=bpy.context.scene
    h=human(gender=0.0,age=0.52,weight=0.5,muscle=0.5,proportions=0.8,caucasian=0.7,african=0.15,asian=0.15)
    T=di("mpfb.services.targetservice","TargetService")
    import glob
    TG='/root/.config/blender/5.3/extensions/user_default/mpfb/data/targets/expression/units/caucasian/eye-%s-closure.target.gz'
    if close:
        for sd in('left','right'): T.load_target(h,TG%sd,weight=close,name='cl'+sd)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=h.evaluated_get(dg).to_mesh(); V=np.array([q.co[:] for q in me.vertices])
    def grp(n):
        i=h.vertex_groups[n].index; return np.array([k for k,q in enumerate(h.data.vertices) if any(g.group==i and g.weight>.5 for g in q.groups)])
    eye=V[grp('helper-l-eye')]; C=(eye.min(0)+eye.max(0))/2; R=(eye.max(0)-eye.min(0))[0]/2
    print('C',C,'R',R)
    lash={k:V[grp(f'helper-l-eyelashes-{k}')] for k in (1,2)}
    # bake body only
    body=set(grp('body').tolist()); faces=[tuple(p.vertices) for p in me.polygons if all(i in body for i in p.vertices)]
    m=bpy.data.meshes.new('skin'); idx=sorted({i for f in faces for i in f}); mp={a:b for b,a in enumerate(idx)}
    m.from_pydata([V[i] for i in idx],[],[[mp[i] for i in f] for f in faces]); o=bpy.data.objects.new('skin',m); s.collection.objects.link(o)
    bpy.data.objects.remove(h)
    for p in m.polygons: p.use_smooth=True
    sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=2
    # --- skin
    k=bpy.data.materials.new('skin'); t=nt(k); b=t.nodes['Principled BSDF']; L=t.links.new
    tc=N(t,'ShaderNodeTexCoord'); 
    n1=N(t,'ShaderNodeTexNoise',Scale=60.,Detail=8.); n2=N(t,'ShaderNodeTexNoise',Scale=900.,Detail=4.)
    cr=N(t,'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[0].color=(.40,.20,.13,1); cr.color_ramp.elements[1].color=(.68,.42,.30,1)
    L(tc.outputs['Object'],n1.inputs['Vector']); L(tc.outputs['Object'],n2.inputs['Vector']); L(n1.outputs['Fac'],cr.inputs['Fac'])
    mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs['Factor'].default_value=.35; mx.blend_type='OVERLAY'; L(cr.outputs[0],mx.inputs['A']); L(n2.outputs['Fac'],mx.inputs['B'])
    # reddish near the lid margin
    geo=N(t,'ShaderNodeNewGeometry'); vd=N(t,'ShaderNodeVectorMath',operation='DISTANCE'); vd.inputs[1].default_value=C; L(geo.outputs['Position'],vd.inputs[0]); mr=N(t,'ShaderNodeMapRange'); L(vd.outputs['Value'],mr.inputs['Value']); mr.inputs['From Min'].default_value=R*1.0; mr.inputs['From Max'].default_value=R*1.42; mr.inputs['To Min'].default_value=.55; mr.inputs['To Max'].default_value=0
    m2=N(t,'ShaderNodeMix',data_type='RGBA'); m2.inputs['B'].default_value=(.50,.17,.13,1); L(mr.outputs[0],m2.inputs['Factor']); L(mx.outputs['Result'],m2.inputs['A']); 
    # the fold of the upper lid: an arc above the eye, darker and pressed in
    of=N(t,'ShaderNodeVectorMath',operation='SUBTRACT'); of.inputs[1].default_value=C; L(geo.outputs['Position'],of.inputs[0]); sx=N(t,'ShaderNodeSeparateXYZ'); L(of.outputs[0],sx.inputs[0])
    def mt(op,x,y=None,z=None):
        n=N(t,'ShaderNodeMath',operation=op)
        for i,v in enumerate((x,y,z)):
            if v is None: continue
            if hasattr(v,'links'): L(v,n.inputs[i])
            else: n.inputs[i].default_value=float(v)
        return n.outputs[0]
    nw=N(t,'ShaderNodeTexNoise',Scale=110.,Detail=3.); L(tc.outputs['Object'],nw.inputs['Vector'])
    qx=mt('DIVIDE',sx.outputs[0],R*1.62); qz=mt('DIVIDE',sx.outputs[2],R*.86); rr=mt('SQRT',mt('ADD',mt('MULTIPLY',qx,qx),mt('MULTIPLY',qz,qz))); rr=mt('ADD',rr,mt('MULTIPLY',mt('SUBTRACT',nw.outputs['Fac'],.5),.07))
    cg=mt('EXPONENT',mt('MULTIPLY',mt('POWER',mt('ABSOLUTE',mt('DIVIDE',mt('SUBTRACT',rr,1.),.045)),1.6),-1.)); up=N(t,'ShaderNodeMapRange'); L(qz,up.inputs['Value']); up.inputs['From Min'].default_value=.25; up.inputs['From Max'].default_value=.6; crs=mt('MULTIPLY',cg,up.outputs[0])
    m4=N(t,'ShaderNodeMix',data_type='RGBA'); m4.inputs['B'].default_value=(.13,.055,.038,1); L(mt('MULTIPLY',crs,.72),m4.inputs['Factor']); L(m2.outputs['Result'],m4.inputs['A']); L(m4.outputs['Result'],b.inputs['Base Color'])
    v1=N(t,'ShaderNodeTexVoronoi',Scale=1500.); v2=N(t,'ShaderNodeTexVoronoi',Scale=2600.,feature='DISTANCE_TO_EDGE'); w=N(t,'ShaderNodeTexNoise',Scale=340.,Detail=6.)
    for q in(v1,v2,w): L(tc.outputs['Object'],q.inputs['Vector'])
    st=N(t,'ShaderNodeMapping'); st.inputs['Scale'].default_value=(.35,1,1.6); L(tc.outputs['Object'],st.inputs[0]); L(st.outputs[0],v2.inputs['Vector'])
    ad=N(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(v1.outputs['Distance'],ad.inputs[0]); ad.inputs[1].default_value=.55; L(w.outputs['Fac'],ad.inputs[2])
    a2=N(t,'ShaderNodeMath',operation='ADD'); L(ad.outputs[0],a2.inputs[0]); mm=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(v2.outputs['Distance'],mm.inputs[0]); mm.inputs[1].default_value=.25; L(mm.outputs[0],a2.inputs[1])
    bp=N(t,'ShaderNodeBump',Strength=.55,Distance=.00013); L(mt('SUBTRACT',a2.outputs[0],mt('MULTIPLY',crs,5.)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value=.22; b.inputs['Subsurface Radius'].default_value=(1,.35,.18); b.inputs['Subsurface Scale'].default_value=.0022
    b.inputs['Roughness'].default_value=.42; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.28
    o.data.materials.append(k)
    # --- eyeball: lathe around the view axis (-Y)
    def lathe(prof,name,seg=128):
        vs=[];fs=[]
        for r,y in prof:
            for i in range(seg): a=2*math.pi*i/seg; vs.append((C[0]+r*math.cos(a),C[1]+y,C[2]+r*math.sin(a)))
        for j in range(len(prof)-1):
            for i in range(seg): i2=(i+1)%seg; fs.append((j*seg+i,j*seg+i2,(j+1)*seg+i2,(j+1)*seg+i))
        me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); ob=bpy.data.objects.new(name,me); s.collection.objects.link(ob)
        for p in me.polygons: p.use_smooth=True
        uv=me.attributes.new('polar','FLOAT_VECTOR','POINT')
        for j,(r,y) in enumerate(prof):
            for i in range(seg): a=2*math.pi*i/seg; uv.data[j*seg+i].vector=(math.cos(a),math.sin(a),r/(R*.46))
        return ob
    Ri=R*.47; er=R*.985
    scl=[(er*math.sin(a),-er*math.cos(a)) for a in np.linspace(math.asin(Ri*.98/er),math.pi-.01,60)]
    sc=lathe(scl,'sclera'); ks=bpy.data.materials.new('scl'); t=nt(ks); b=t.nodes['Principled BSDF']; L=t.links.new; tc=N(t,'ShaderNodeTexCoord')
    ns=N(t,'ShaderNodeTexNoise',Scale=260.,Detail=6.,Distortion=1.2); L(tc.outputs['Object'],ns.inputs['Vector']); vs=N(t,'ShaderNodeTexVoronoi',Scale=230.,feature='DISTANCE_TO_EDGE'); mxv=N(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); L(ns.outputs['Color'],mxv.inputs[0]); mxv.inputs[1].default_value=(.004,.004,.004); L(tc.outputs['Object'],mxv.inputs[2]); L(mxv.outputs[0],vs.inputs['Vector'])
    cr=N(t,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(.55,.10,.07,1); e[0].position=0; e[1].color=(.80,.77,.74,1); e[1].position=.035; L(vs.outputs['Distance'],cr.inputs['Fac'])
    at=N(t,'ShaderNodeAttribute',attribute_name='polar'); sp=N(t,'ShaderNodeSeparateXYZ'); L(at.outputs['Vector'],sp.inputs[0]); mr=N(t,'ShaderNodeMapRange'); L(sp.outputs['Z'],mr.inputs['Value']); mr.inputs['From Min'].default_value=1.25; mr.inputs['From Max'].default_value=2.1; mr.inputs['To Max'].default_value=.45
    mx=N(t,'ShaderNodeMix',data_type='RGBA'); L(mr.outputs[0],mx.inputs['Factor']); mx.inputs['A'].default_value=(.82,.80,.78,1); L(cr.outputs[0],mx.inputs['B'])
    lr=N(t,'ShaderNodeMapRange'); L(sp.outputs['Z'],lr.inputs['Value']); lr.inputs['From Min'].default_value=1.0; lr.inputs['From Max'].default_value=1.12; lr.inputs['To Min'].default_value=1; lr.inputs['To Max'].default_value=0
    m3=N(t,'ShaderNodeMix',data_type='RGBA'); L(lr.outputs[0],m3.inputs['Factor']); L(mx.outputs['Result'],m3.inputs['A']); m3.inputs['B'].default_value=(.10,.07,.06,1); L(m3.outputs['Result'],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.0; b.inputs['Subsurface Scale'].default_value=.001; b.inputs['Roughness'].default_value=.35; sc.data.materials.append(ks)
    # iris bowl
    pr=[(Ri*q,-er*math.cos(math.asin(Ri/er))+R*.035*(1-q)*2.2) for q in np.linspace(.36,1,40)]
    ir=lathe(pr,'iris',256); ki=bpy.data.materials.new('iris'); t=nt(ki); b=t.nodes['Principled BSDF']; L=t.links.new
    at=N(t,'ShaderNodeAttribute',attribute_name='polar'); sp=N(t,'ShaderNodeSeparateXYZ'); L(at.outputs['Vector'],sp.inputs[0])
    cmb=N(t,'ShaderNodeCombineXYZ'); 
    for q,mul,ix in(('X',1,0),('Y',1,1)): L(sp.outputs[q],cmb.inputs[ix])
    mz=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(sp.outputs['Z'],mz.inputs[0]); mz.inputs[1].default_value=.10; L(mz.outputs[0],cmb.inputs[2])
    f1=N(t,'ShaderNodeTexNoise',Scale=22.,Detail=8.,Roughness=.72,Distortion=.6); f2=N(t,'ShaderNodeTexNoise',Scale=6.,Detail=5.); L(cmb.outputs[0],f1.inputs['Vector']); L(cmb.outputs[0],f2.inputs['Vector'])
    crp=N(t,'ShaderNodeValToRGB'); e=crp.color_ramp; e.elements[0].position=.36; e.elements[0].color=(.02,.10,.12,1); e.elements[1].position=.68; e.elements[1].color=(1.,1.,.85,1); q=e.elements.new(.5); q.color=(.12,.46,.50,1); L(f1.outputs['Fac'],crp.inputs['Fac'])
    ring=N(t,'ShaderNodeValToRGB'); e=ring.color_ramp; e.elements[0].position=.36; e.elements[0].color=(.02,.01,.005,1); e.elements[1].position=1.0; e.elements[1].color=(.02,.05,.055,1); q=e.elements.new(.43); q.color=(1.5,.72,.20,1); q=e.elements.new(.58); q.color=(1.15,.95,.6,1); q=e.elements.new(.86); q.color=(.75,.95,.95,1); L(sp.outputs['Z'],ring.inputs['Fac'])
    mu=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs['Factor'].default_value=1; L(crp.outputs[0],mu.inputs['A']); L(ring.outputs[0],mu.inputs['B']); br=N(t,'ShaderNodeBrightContrast',Bright=.02,Contrast=.25); L(mu.outputs['Result'],br.inputs[0]); L(br.outputs[0],b.inputs['Base Color'])
    bp=N(t,'ShaderNodeBump',Strength=1.,Distance=.0005); L(f1.outputs['Fac'],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.5; ir.data.materials.append(ki)
    # pupil
    pu=lathe([(Ri*.37,-er*.80),(0.00001,-er*.79)],'pupil'); kp=bpy.data.materials.new('p'); t=nt(kp); t.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); t.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; pu.data.materials.append(kp)
    # cornea + tear film: thin clear shell (transparent + sharp fresnel gloss)
    oR=R*1.0; bul=[]
    for a in np.linspace(.001,2.0,140):
        r=oR*math.sin(a); y=-oR*math.cos(a); d=max(0,1-(r/(Ri*1.12))**2) if a<1.4 else 0; bul.append((r,y-R*.13*d*d*(1.6-.6*d)))
    co=lathe(bul,'cornea',192); kc=bpy.data.materials.new('co'); t=nt(kc); L=t.links.new; tr=N(t,'ShaderNodeBsdfTransparent'); gl=N(t,'ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value=.012; fr=N(t,'ShaderNodeFresnel',IOR=1.38); ms=N(t,'ShaderNodeMixShader'); L(fr.outputs[0],ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(gl.outputs[0],ms.inputs[2]); L(ms.outputs[0],t.nodes['Material Output'].inputs['Surface'])
    nb=N(t,'ShaderNodeTexNoise',Scale=420.,Detail=2.); bp=N(t,'ShaderNodeBump',Strength=.05,Distance=.0002); L(nb.outputs['Fac'],bp.inputs['Height']); L(bp.outputs[0],gl.inputs['Normal']); co.data.materials.append(kc)
    # lashes
    random.seed(4); cu=bpy.data.curves.new('lash','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.000075; cu.bevel_resolution=2; cv=Vector(C)
    for kk,cnt,ln in((2,120,.0084),(1,70,.0033)):
        P=lash[kk]; d=np.linalg.norm(P-C,axis=1); xs=np.linspace(P[:,0].min(),P[:,0].max(),13); pts=[]
        for i in range(12):
            q=(P[:,0]>=xs[i]-1e-6)&(P[:,0]<=xs[i+1]+1e-6)
            if q.any(): pts.append(P[q][np.argmin(d[q])])
        pts=np.array(pts); u=np.linspace(0,1,len(pts)); 
        cf=[np.polyfit(u,pts[:,j],4) for j in range(3)]
        for i in range(cnt):
            z=min(1,max(0,(i+random.random())/cnt)); p=Vector([np.polyval(c,z) for c in cf]); up=1 if kk==2 else -1
            side=(z-.5)*1.25; clump=(.16 if kk==2 else .07)*math.sin(z*70+kk); l=ln*random.uniform(.65 if kk==2 else .45,1.08)*(.62+.5*math.sin(math.pi*min(1,z*.85+.12)))
            dr=Vector((side+clump+random.gauss(0,.07),-1.0,up*.18+random.gauss(0,.05))).normalized(); 
            sp_=cu.splines.new('BEZIER'); sp_.bezier_points.add(2)
            for j,(f,lift) in enumerate(((0,0),(.5,.10),(1,.62))):
                q=sp_.bezier_points[j]; q.co=p+dr*l*f*(1-.12*f)+Vector((0,0,up*l*lift)); q.handle_left_type=q.handle_right_type='AUTO'; q.radius=(1,.75,.12)[j]*(1 if kk==2 else .68)
    lo=bpy.data.objects.new('lash',cu); s.collection.objects.link(lo); kl=bpy.data.materials.new('l'); t=nt(kl); t.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.012,.008,.006,1); t.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35; cu.materials.append(kl)
    # world
    w=bpy.data.worlds.new('w'); s.world=w; t=nt(w); t.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1); t.nodes['Background'].inputs[1].default_value=.35
    def area(loc,size,pw,col):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; ob=bpy.data.objects.new('a',l); ob.location=Vector(C)+Vector(loc); ob.rotation_euler=(Vector(C)-ob.location).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(ob); return ob
    s['C']=list(C); s['R']=R
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); s.collection.objects.link(cam); s.camera=cam; cam.location=Vector(C)+Vector((-.006*rx,-.135,.004)); cam.rotation_euler=(Vector(C)+Vector((.0015,-R,.0005))-cam.location).to_track_quat('-Z','Y').to_euler(); cd.lens=100; cd.clip_start=.001; cd.dof.use_dof=True; cd.dof.focus_distance=.135-R*.92; cd.dof.aperture_fstop=9.
    s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=8; s.render.resolution_x,s.render.resolution_y=res
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=94
    return s,area

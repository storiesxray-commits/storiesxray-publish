import sys; sys.path.insert(0,'/tmp/b')
from hum import *
import math, random, time
from mathutils import Vector, Matrix
TX='/tmp/a/three.js/examples/textures/'
def N(t,ty,**k):
    n=t.nodes.new(ty)
    for a,b in k.items():
        a2=a.replace('_',' ') if a.replace('_',' ') in n.inputs else a
        if a2 in n.inputs: n.inputs[a2].default_value=b
        else: setattr(n,a,b)
    return n
def scene(res=(1280,720),spp=24,bounces=4,exp=0,look='AgX - Medium High Contrast'):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=bounces; c.diffuse_bounces=min(3,bounces); c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp; s.render.use_persistent_data=True
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,mat=None,smooth=True):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(x) for x in v],[],f); m.update(); o=link(bpy.data.objects.new(name,m))
    if smooth: m.shade_smooth()
    if mat: m.materials.append(mat)
    return o
def mat(name,col=(.5,.5,.5),rough=.7,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,q in k.items(): b.inputs[a.replace('_',' ')].default_value=q
    return m
def ramp(t,fac,stops):
    r=N(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
    if fac is not None: t.links.new(fac,r.inputs['Fac'])
    return r
def rock(name,stops,scale=1.,bump=.3,rough=.85,dist=.1,coord='Object'):
    m=mat(name,rough=rough); t=m.node_tree; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=scale,Detail=10.,Roughness=.62); t.links.new(tc.outputs[coord],n.inputs['Vector']); r=ramp(t,n.outputs['Fac'],stops); t.links.new(r.outputs[0],b.inputs['Base Color'])
    n2=N(t,'ShaderNodeTexNoise',Scale=scale*6,Detail=8.); t.links.new(tc.outputs[coord],n2.inputs['Vector']); bp=N(t,'ShaderNodeBump',Strength=bump,Distance=dist); t.links.new(n2.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal']); return m
_r=np.random.RandomState(7); _P=_r.rand(256,256)
def vn(x,y):
    xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); g=lambda a,b:_P[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,o=6,ridge=False,g=.5):
    a=1;s=0;t=0
    for i in range(o):
        q=vn(x*2**i+i*17.3,y*2**i+i*9.1); q=(1-abs(2*q-1))**2 if ridge else q; s+=a*q; t+=a; a*=g
    return s/t
def terrain(name,x0,x1,y0,y1,n,fn,mt):
    X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,n)); Z=fn(X,Y); m=bpy.data.meshes.new(name); v=np.stack([X,Y,Z],-1).reshape(-1,3)
    i=np.arange(n*n).reshape(n,n); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f').ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel().astype('i')); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i')); m.update(); m.validate(); m.shade_smooth(); m.materials.append(mt); return link(bpy.data.objects.new(name,m))
def box(c,d,mt,rot=0,bev=0):
    x,y,z=[q/2 for q in d]; o=mesh('b',[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mt,False); o.location=c; o.rotation_euler[2]=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def sun(rot,power,col=(1,1,1),ang=.01):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.color=col; l.angle=ang; o=link(bpy.data.objects.new('s',l)); o.rotation_euler=[math.radians(q) for q in rot]; return o
def light(loc,pw,col,size=.3,target=None,ty='POINT'):
    l=bpy.data.lights.new('l',ty); l.energy=pw; l.color=col
    if ty=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l)); o.location=loc
    if target: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(loc,to,lens=28,f=None,focus=None):
    cd=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',cd)); bpy.context.scene.camera=o; o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.clip_end=100000; cd.clip_start=.01
    if f: cd.dof.use_dof=True; cd.dof.aperture_fstop=f; cd.dof.focus_distance=focus or (Vector(to)-Vector(loc)).length
    return o
def world(stops,strength=1.,sunglow=None,stars=0):
    """vertical gradient sky (stops on -1..1 elevation mapped 0..1), optional glow (dir,color,power)"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); sp=N(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); mr=N(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-1; L(sp.outputs['Z'],mr.inputs['Value']); r=ramp(t,mr.outputs[0],stops); out=r.outputs[0]
    if sunglow:
        for d,c,p in sunglow:
            dt=N(t,'ShaderNodeVectorMath',operation='DOT_PRODUCT'); dt.inputs[1].default_value=Vector(d).normalized(); L(tc.outputs['Generated'],dt.inputs[0]); mx=N(t,'ShaderNodeMath',operation='MAXIMUM'); mx.inputs[1].default_value=0; L(dt.outputs['Value'],mx.inputs[0]); pw=N(t,'ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=p; L(mx.outputs[0],pw.inputs[0]); m=N(t,'ShaderNodeVectorMath',operation='SCALE'); m.inputs[0].default_value=c; L(pw.outputs[0],m.inputs['Scale']); ad=N(t,'ShaderNodeVectorMath',operation='ADD'); L(out,ad.inputs[0]); L(m.outputs[0],ad.inputs[1]); out=ad.outputs[0]
    if stars:
        v=N(t,'ShaderNodeTexVoronoi',Scale=170.); L(tc.outputs['Generated'],v.inputs['Vector']); r2=ramp(t,v.outputs['Distance'],[(0,(stars,)*3),(.055,(0,0,0))]); g=N(t,'ShaderNodeVectorMath',operation='MULTIPLY'); L(r2.outputs[0],g.inputs[0]); L(v.outputs['Color'],g.inputs[1]); ad=N(t,'ShaderNodeVectorMath',operation='ADD'); L(out,ad.inputs[0]); L(g.outputs[0],ad.inputs[1]); out=ad.outputs[0]
    L(out,t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=strength; return w
def out(path,exr=True):
    s=bpy.context.scene; vl=s.view_layers[0]; vl.use_pass_z=True; t=time.time()
    if exr:
        try: s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        except Exception: pass
        s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth='16'; s.render.filepath=path+'.exr'; bpy.ops.render.render(write_still=True)
    else:
        s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=94; s.render.filepath=path+'.jpg'; bpy.ops.render.render(write_still=True)
    print('RENDER',path,round(time.time()-t,1))
def fogify(D,col,start=0,mx=1.,skip=()):
    """per-pixel exact distance haze inside every material (camera rays only)"""
    for m in bpy.data.materials:
        if m.name in skip or not m.node_tree or m.get('fg'): continue
        t=m.node_tree; o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; L=t.links.new; cd=N(t,'ShaderNodeCameraData'); a=N(t,'ShaderNodeMath',operation='SUBTRACT'); a.inputs[1].default_value=start; L(cd.outputs['View Distance'],a.inputs[0]); a2=N(t,'ShaderNodeMath',operation='MAXIMUM'); a2.inputs[1].default_value=0; L(a.outputs[0],a2.inputs[0]); b=N(t,'ShaderNodeMath',operation='DIVIDE'); b.inputs[1].default_value=-D; L(a2.outputs[0],b.inputs[0]); e=N(t,'ShaderNodeMath',operation='EXPONENT'); L(b.outputs[0],e.inputs[0]); s=N(t,'ShaderNodeMath',operation='SUBTRACT'); s.inputs[0].default_value=1; L(e.outputs[0],s.inputs[1]); lp=N(t,'ShaderNodeLightPath'); k=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(s.outputs[0],k.inputs[0]); L(lp.outputs['Is Camera Ray'],k.inputs[1]); k2=N(t,'ShaderNodeMath',operation='MULTIPLY'); k2.inputs[1].default_value=mx; L(k.outputs[0],k2.inputs[0]); em=N(t,'ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); ms=N(t,'ShaderNodeMixShader'); L(k2.outputs[0],ms.inputs[0]); L(src,ms.inputs[1]); L(em.outputs[0],ms.inputs[2]); L(ms.outputs[0],o.inputs[0]); m['fg']=1

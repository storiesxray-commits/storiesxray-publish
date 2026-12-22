from people import *
boot(); s=scene((1280,720),28,4)
woodm=rock('wood',[(.3,(.035,.018,.009)),(.7,(.13,.07,.035))],3.,.5,.6,.02); dark=mat('dk',(.02,.014,.01),.6)
# sea
bpy.ops.mesh.primitive_plane_add(); w=bpy.context.object; o=w.modifiers.new('o','OCEAN'); o.geometry_mode='GENERATE'; o.repeat_x=o.repeat_y=3; o.resolution=o.viewport_resolution=14; o.spatial_size=100; o.wave_scale=1.35; o.choppiness=1.1; o.wind_velocity=9; o.time=3.; w.location=(0,0,0); bpy.context.view_layer.update(); _e=w.evaluated_get(bpy.context.evaluated_depsgraph_get()); _b=[Vector(q) for q in _e.bound_box]; _x0=min(q.x for q in _b); _x1=max(q.x for q in _b); _y0=min(q.y for q in _b); print('OCEAN',_x0,_x1,_y0,max(q.y for q in _b)); w.location=(-(_x0+_x1)/2,-12-_y0,0)
sea=mat('sea',(.012,.028,.032),.10,IOR=1.33,Specular_IOR_Level=.6); t=sea.node_tree; n=N(t,'ShaderNodeTexNoise',Scale=2.5,Detail=6.); tc=N(t,'ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],n.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.35,Distance=.12); t.links.new(n.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']); w.data.materials.append(sea)
# sail cloth: broad red and cream stripes, weathered
mesh('sf',[(-6000,285,-.4),(6000,285,-.4),(6000,9000,-.4),(-6000,9000,-.4)],[(0,1,2,3)],sea)
sail=mat('sail',rough=.95); t=sail.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; uv=N(t,'ShaderNodeAttribute',attribute_name='uvw'); sp=N(t,'ShaderNodeSeparateXYZ'); L(uv.outputs['Vector'],sp.inputs[0]); m=N(t,'ShaderNodeMath',operation='MULTIPLY'); m.inputs[1].default_value=4.5; L(sp.outputs['X'],m.inputs[0]); fr=N(t,'ShaderNodeMath',operation='FRACT'); L(m.outputs[0],fr.inputs[0]); r=ramp(t,fr.outputs[0],[(0,(.33,.035,.02)),(.5,(.62,.54,.40))]); r.color_ramp.interpolation='CONSTANT'; nz=N(t,'ShaderNodeTexNoise',Scale=5.,Detail=9.); L(uv.outputs['Vector'],nz.inputs[0]); r2=ramp(t,nz.outputs[0],[(.3,(.45,.42,.38)),(.65,(1,1,1))]); mx=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=1; L(r.outputs[0],mx.inputs['A']); L(r2.outputs[0],mx.inputs['B']); L(mx.outputs['Result'],b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value=0; b.inputs['Transmission Weight'].default_value=0
shc=[mat('s%d'%i,c,.6) for i,c in enumerate(((.30,.03,.02),(.45,.30,.06),(.05,.09,.13),(.5,.44,.33)))]; iron=mat('iron',(.3,.3,.3),.35,Metallic=1.)
crew=[person(pose=lambda a:(limb(a,'L',30,10,20),limb(a,'R',30,40,60)),top=c,pants=(.08,.06,.05),skirt=c,skirtlen=.2,long=True,hair=hr,skin=(.60,.36,.27),seed=40+i) for i,(c,hr) in enumerate((((.16,.05,.03),(.32,.15,.05)),((.07,.09,.10),(.10,.05,.025)),((.20,.15,.08),(.45,.27,.11))))]
for e in crew: e.location=(0,-900,0)
def ship(loc,rz,sc=1.,furl=0):
    root=link(bpy.data.objects.new('ship',None)); col=[]
    Ln=11.; prof=[]
    nu,nv=60,22; V=[];F=[]
    for i in range(nu+1):
        u=-1+2*i/nu; a=abs(u); hw=2.35*(1-a**2.1)**1.05; keel=-.75+1.9*a**4+3.4*max(0,a-.9)*10*a; top=1.0+1.25*a**3+3.6*max(0,a-.88)*8
        for j in range(nv+1):
            v=-1+2*j/nv; sv=abs(v); y=hw*math.copysign(math.sin(sv*math.pi/2)**.75,v) if v else 0; z=keel+(top-keel)*sv**1.7; strake=.028*((sv*7)%1); V.append((u*Ln,y+math.copysign(strake,v)*(hw>.1),z))
    for i in range(nu):
        for j in range(nv): k=i*(nv+1)+j; F.append((k,k+nv+1,k+nv+2,k+1))
    h=mesh('hull',V,F,woodm,False); q=h.modifiers.new('s','SOLIDIFY'); q.thickness=.09; col.append(h)
    # stem and stern posts with a carved head
    def post(pts,rs,mm):
        cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1.; cu.bevel_resolution=4; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
        for bpnt,p,r in zip(sp.bezier_points,pts,rs): bpnt.co=p; bpnt.radius=r; bpnt.handle_left_type=bpnt.handle_right_type='AUTO'
        cu.materials.append(mm); o=link(bpy.data.objects.new('p',cu)); col.append(o)
    post([(10.0,0,1.6),(11.1,0,2.9),(11.25,0,4.1),(11.55,0,4.95),(12.15,0,5.05),(12.65,0,4.78)],[.17,.16,.14,.19,.17,.06],woodm); post([(12.1,0,4.86),(12.4,0,4.62),(12.62,0,4.5)],[.09,.07,.03],woodm)
    for k in range(6): post([(11.05+k*.03+.1*k,0,3.7+k*.27),(10.72+k*.13,0,3.95+k*.29),(10.7+k*.17,0,4.1+k*.3)],[.06,.045,.01],dark)
    for sgn in(-1,1): post([(11.7,sgn*.1,5.12),(11.5,sgn*.16,5.42),(11.62,sgn*.17,5.62)],[.05,.035,.008],dark)
    post([(-10.0,0,1.6),(-11.1,0,2.9),(-11.2,0,4.3),(-10.8,0,5.0),(-10.35,0,4.8),(-10.5,0,4.5)],[.17,.15,.12,.09,.06,.02],woodm)
    post([(0,0,0),(0,0,10.2)],[.17,.10],woodm); post([(0.1,-5.2,9.3),(0.1,5.2,9.3)],[.09,.09],woodm)
    n=40; V=[];F=[];U=[]
    for i in range(n+1):
        for j in range(n+1):
            a=i/n; c=j/n; y=(-1+2*a)*(5.0-.35*(1-c)); z=9.2-6.0*(1-c); bul=1.7*math.sin(math.pi*min(1,.12+c*.88))**.8*(1-(2*a-1)**2*.55)*(.35+.65*math.sin(math.pi*(1-c*.86))); V.append((.1+bul+.06*math.sin(a*40+c*6),y,z)); U.append((a,c,0))
    for i in range(n):
        for j in range(n): k=i*(n+1)+j; F.append((k,k+n+1,k+n+2,k+1))
    sl=mesh('sail',V,F,sail); at=sl.data.attributes.new('uvw','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array(U).ravel()); q=sl.modifiers.new('s','SOLIDIFY'); q.thickness=.02; col.append(sl)
    for y in(-5,5):
        post([(0.1,y,9.3),(-6.,y*.42,1.6)],[.022,.022],dark); post([(.2,y*.93,3.2),(-3.4,y*.44,1.4)],[.02,.02],dark)
    for x in(-9.8,10.6): post([(0,0,10.),(x,0,2.6)],[.025,.025],dark)
    for sgn in(-1,1):
        for k in range(14):
            u=-.62+1.24*k/13; a=abs(u); hw=2.35*(1-a**2.1)**1.05; bpy.ops.mesh.primitive_cylinder_add(radius=.46,depth=.07,vertices=36,location=(u*Ln,sgn*(hw+.14),1.02+1.25*a**3),rotation=(math.pi/2+sgn*.16,0,0)); o=bpy.context.object; o.data.materials.append(shc[(k+(sgn>0))%4]); col.append(o); bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(u*Ln,sgn*(hw+.2),1.02+1.25*a**3),segments=16,ring_count=8); o=bpy.context.object; o.data.materials.append(iron); col.append(o)
    rr=random.Random(int(loc[0]*10))
    for k in range(13):
        e=copies(crew[k%3],(-7+k*1.15,rr.uniform(-1.1,1.1),.15),rr.uniform(-.5,.5)+math.pi/2); col.append(e)
    for o in col: o.parent=root
    root.location=loc; root.rotation_euler=(rr.uniform(-.03,.03),rr.uniform(-.04,.02),rz); root.scale=(sc,)*3; return root
S=[ship((8.5,29,-.1),-2.15)]+[ship((-15,56,0),-1.85),ship((34,86,0),-1.9),ship((-52,120,0),-1.8),ship((6,130,0),-1.7)]
world([(0,(.05,.06,.07)),(.5,(.50,.36,.25)),(.53,(.36,.31,.28)),(.62,(.15,.18,.22)),(1,(.035,.055,.085))],.85,[((-.25,1,.10),(2.6,1.35,.6),70)])
sun((83,0,192),3.4,(1,.66,.40),.02)
C=cam((0,3,1.7),(3.2,34,5.6),32)

fogify(75,(.50,.335,.205),4,.97)
B=[(r.location.copy(),r.rotation_euler.copy()) for r in S]; OC=o_=w.modifiers['o'] if 'o' in w.modifiers else w.modifiers[0]; OC.wave_scale=1.0
def frame(t):
    OC.time=3+t*1.15
    for i,(r,(l,e)) in enumerate(zip(S,B)):
        d=Vector((math.cos(e[2]),math.sin(e[2]),0)); r.location=l+d*(2.3*t)+Vector((0,0,.16*math.sin(t*1.7+i*2)-.05)); r.rotation_euler=(e[0]+.035*math.sin(t*1.3+i),e[1]+.045*math.sin(t*1.7+i*2+1.2),e[2])
    C.location=(-.25*t,3+.55*t,1.62+.05*t+.05*math.sin(t*1.6))

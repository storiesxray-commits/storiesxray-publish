"""1926: street, blister, tennis lawn, sickroom, pills"""
from people import *
def street():
    boot(); s=scene(bounces=4); br=rock('brick',[(.3,(.10,.035,.022)),(.7,(.22,.085,.05))],1.4,.4,.9,.03); br2=rock('brick2',[(.3,(.14,.10,.07)),(.7,(.28,.21,.15))],1.4,.4,.9,.03); stn=rock('stn',[(.3,(.28,.25,.20)),(.7,(.42,.38,.31))],2,.3,.8,.02); gl=mat('gl',(.02,.025,.03),.05,Specular_IOR_Level=.8); road=rock('road',[(.3,(.055,.05,.045)),(.7,(.11,.10,.085))],1.5,.5,.8,.03); awn=[mat('aw%d'%i,c,.85) for i,c in enumerate(((.25,.04,.03),(.05,.14,.08),(.30,.22,.10)))]; iron=mat('iron',(.02,.02,.02),.5)
    mesh('rd',[(-5.5,-6,0),(5.5,-6,0),(5.5,240,0),(-5.5,240,0)],[(0,1,2,3)],road,False)
    for sd in(-1,1): box((sd*7.3,117,.08),(3.6,246,.18),stn)
    random.seed(9)
    for sd in(-1,1):
        y=-6
        while y<210:
            w_=random.uniform(7,11); h=random.choice((9.5,12.5,12.5,16)); m=random.choice((br,br,br2)); x=sd*(9.1+7); box((x,y+w_/2,h/2),(14,w_-.05,h),m); f=sd*9.06
            box((f-sd*.2,y+w_/2,h-.25),(.7,w_,.5),stn,0,.03); box((f-sd*.08,y+w_/2,3.55),(.35,w_,.35),stn,0,.02); box((f,y+w_/2,1.65),(.1,w_-1.2,2.6),gl)
            k=awn[random.randrange(3)]; mesh('aw',[(f,y+.6,3.3),(f,y+w_-.6,3.3),(f-sd*1.7,y+w_-.6,2.45),(f-sd*1.7,y+.6,2.45)],[(0,1,2,3)],k,False)
            for fl in range(int((h-4)/3)):
                for q in range(int(w_/2.2)):
                    yy=y+1.1+q*(w_-2.2)/max(1,int(w_/2.2)-1); z=5.1+fl*3; box((f-sd*.0,yy,z),(.12,1.0,1.7),gl); box((f-sd*.08,yy,z-.95),(.3,1.3,.14),stn); box((f-sd*.08,yy,z+.95),(.25,1.3,.2),stn); box((f-sd*.07,yy,z),(.06,1.0,.05),stn)
            y+=w_
    for y in range(4,200,16):
        for sd in(-1,1): bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=4,location=(sd*5.9,y,2),vertices=12); bpy.context.object.data.materials.append(iron); bpy.ops.mesh.primitive_uv_sphere_add(radius=.24,location=(sd*5.9,y,4.15)); bpy.context.object.data.materials.append(mat('globe',(.8,.76,.65),.4))
    # Model T
    bk=mat('car',(.006,.006,.007),.18,Coat_Weight=1.); wd=mat('spoke',(.30,.17,.07),.5); tyre=mat('ty',(.03,.03,.03),.9); br_=mat('brs',(.8,.55,.22),.2,Metallic=1.); can=mat('can',(.03,.028,.025),.9)
    def car(loc,rz):
        R=[]; B=lambda c,d,m,bev=.03:R.append(box(c,d,m,0,bev)); B((0,.95,.95),(.78,.95,.62),bk,.08); B((0,1.46,.98),(.76,.07,.70),br_); B((0,1.49,.98),(.62,.05,.56),can); B((0,-.5,.98),(1.15,1.95,.66),bk,.08); B((0,.1,.60),(1.0,3.3,.12),bk); B((0,.42,1.55),(1.1,.04,.55),gl,.005); B((0,-.55,2.02),(1.32,2.1,.09),can,.04)
        for sx in(-1,1):
            for y0 in(.42,-.45,-1.5): B((sx*.6,y0,1.6),(.04,.04,.85),bk,.005)
            B((sx*.78,0,.52),(.30,1.5,.04),bk,.01)
            for y0 in(1.28,-1.3):
                bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.045,location=(sx*.72,y0,.40),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(tyre); o.data.shade_smooth(); R.append(o)
                for k in range(6): o=box((sx*.72,y0,.40),(.03,.03,.72),wd); o.rotation_euler[0]=k*math.pi/6; R.append(o)
                V=[];F=[]
                for i in range(13):
                    a=-.2+i/12*(math.pi+.2); 
                    for dx in(-.17,.17): V.append((sx*.74+dx,y0+math.cos(a)*.50,.42+math.sin(a)*.47))
                for i in range(12): F.append((2*i,2*i+1,2*i+3,2*i+2))
                R.append(mesh('fen',V,F,bk))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(sx*.38,1.58,1.0)); o=bpy.context.object; o.data.materials.append(br_); R.append(o)
        e=link(bpy.data.objects.new('car',None)); 
        for o in R: o.parent=e
        e.location=loc; e.rotation_euler[2]=rz; return e
    CARS=[(car((1.9,16,0),math.pi),-1,5.2),(car((-2.1,9,0),0),1,4.6),(car((2.0,42,0),math.pi),-1,5.),(car((-4.2,24,0),0),0,0),(car((-4.2,31,0),0),0,0),(car((4.3,30,0),math.pi),0,0),(car((-2.,48,0),0),1,4.)]
    felt=[(.045,.042,.045),(.12,.10,.085),(.06,.05,.04),(.10,.10,.12)]; NP=14; WK=[]
    hatm=mat('hat',(.07,.06,.05),.9)
    for v_,c in enumerate(felt[:3]):
        ph=[]
        for k in range(NP):
            e=person(walk(2*math.pi*k/NP),top=c,pants=c if v_!=1 else None,skirt=c if v_<3 else None,skirtlen=.16 if v_!=1 else .34,male=0. if v_==1 else 1.,seed=100+v_,skin=(.58,.36,.27),shoes=(.02,.015,.012),sub=0,long=False)
            z=max(max(q[2] for q in o.bound_box) for o in e.children)
            for r,h,zz in((.155,.012,z-.075),(.098,.12,z-.02)): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(0,-.02,zz),vertices=28); o=bpy.context.object; o.data.materials.append(hatm); o.parent=e; o['i']=90+int(r*100)
            for o in e.children: o.location.x+=0
            e.location=(0,-700,0); ph.append(e)
        WK.append(ph)
    W_=[]
    for i in range(26):
        sd=random.choice((-1,1)); dr=random.choice((-1,1)); y=random.uniform(4,80); v=random.randrange(3); W_.append((copies(WK[v][0],(sd*random.uniform(6.3,8.2),y,.17),math.pi if dr>0 else 0),v,random.randrange(NP),dr,y))
    world([(0,(.35,.28,.2)),(.5,(1.,.78,.52)),(.55,(.78,.70,.58)),(.7,(.36,.47,.58)),(1,(.12,.24,.42))],.8,[((.12,1,.24),(1.7,1.1,.6),30)]); sun((66,0,152),4.8,(1,.76,.5),.01); fogify(170,(.95,.74,.50),10,.85); C=cam((-.9,-2.5,1.62),(.35,40,3.6),27)
    def fr(t):
        for e,d,v in CARS: 
            if not hasattr(fr,'b'): fr.b={}
            b=fr.b.setdefault(e.name,e.location.y); e.location.y=b+d*v*t
        for e,v,p,dr,y in W_:
            for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(WK[v][(p+int(round(t*12)))%NP].children,key=lambda o:o['i'])): c.data=sc.data
            e.location.y=y+dr*1.25*t
        C.location.y=-2.5+.5*t
    return fr
def foot():
    boot(); s=scene(); 
    def p(a): rot(a,'upperleg01.R','x',0)
    e=person(None,seed=5,skin=(.62,.38,.28),sub=2,weight=.4); 
    m=[o for o in e.children if o.name.startswith('body')][0]; V=np.array([v.co[:] for v in m.data.vertices]); f=V[(V[:,2]<.09)&(V[:,0]>0)]; toe=f[np.argmin(f[:,1])]; big=f[(f[:,1]<toe[1]+.03)]; x0=big[:,0].min(); print('TOE',toe,x0,f[:,0].max())
    B=Vector((toe[0]+.004,toe[1]+.034,.036)); hit=m.ray_cast(Vector((B.x,B.y,.2)),Vector((0,0,-1))); P=hit[1]
    bl=mat('bl',(.86,.50,.34),.16,Subsurface_Weight=.6,Subsurface_Scale=.004,Coat_Weight=1.); 
    k=m.data.materials[0].node_tree; L=k.links.new; b=k.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; g=N(k,'ShaderNodeNewGeometry'); d=N(k,'ShaderNodeVectorMath',operation='DISTANCE'); d.inputs[1].default_value=P; L(g.outputs['Position'],d.inputs[0]); r=ramp(k,None,[(.0,(1,1,1)),(.32,(1,1,1)),(1,(0,0,0))]); mr=N(k,'ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.024; L(d.outputs['Value'],mr.inputs['Value']); L(mr.outputs[0],r.inputs['Fac']); mx=N(k,'ShaderNodeMix',data_type='RGBA'); mx.inputs['B'].default_value=(.62,.09,.06,1); L(r.outputs[0],mx.inputs['Factor']); L(src,mx.inputs['A']); L(mx.outputs['Result'],b.inputs['Base Color'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0066,location=P-Vector((0,0,.0030)),segments=48,ring_count=24); o=bpy.context.object; o.scale=(1,1.15,.62); o.data.shade_smooth(); o.data.materials.append(bl)
    fl=rock('fl',[(.3,(.10,.045,.02)),(.7,(.24,.12,.055))],6,.3,.35,.004)
    for i in range(12): box((-.55+i*.1,-.2,-.012),(.098,3,.02),fl,0,.002)
    world([(0,(.1,.08,.06)),(.5,(.5,.4,.3)),(1,(.2,.25,.35))],.35); light((-.35,-.55,.42),7,(1,.78,.52),.12,P,'AREA'); light((.5,.1,.5),4,(.5,.68,1),.3,P,'AREA'); cam((P.x-.15,P.y-.24,.175),(P.x+.02,P.y+.045,.022),58,4.,None)
def tennis(anim=''):
    boot(); s=scene(); gr=rock('gr',[(.3,(.035,.085,.018)),(.7,(.08,.17,.04))],2.,.7,.9,.03); wh=mat('wh',(.82,.80,.74),.6); gl=mat('gl',(.03,.035,.04),.1); line=mat('ln',(.85,.85,.82),.9)
    mesh('g',[(-300,-20,0),(300,-20,0),(300,400,0),(-300,400,0)],[(0,1,2,3)],gr,False)
    for a,b,c,d in((-5.5,0,.05,24),(5.5,0,.05,24),(-4.1,0,.05,24),(4.1,0,.05,24),(0,-0.,.05,12.8)): box((a,14+b,.004),(c,d,.006),line)
    for y in(2,7.6,20.4,26): box((0,y,.004),(11 if y in(2,26) else 8.2,.05,.006),line)
    netm=mat('net',(.03,.03,.03),.9); 
    for i in range(110): box((-6+i*.11,14,.48),(.008,.008,.9),netm)
    for z in np.arange(.08,.9,.09): box((0,14,z),(12,.008,.008),netm)
    box((0,14,.95),(12.1,.03,.07),line); 
    for sd in(-1,1): bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=1.1,location=(sd*6.1,14,.55)); bpy.context.object.data.materials.append(wh)
    # the house (south portico, simplified)
    X,Y=4,150; box((X,Y,8),(52,24,16),wh); box((X,Y,16.4),(53.5,25.5,.9),wh)
    for i in range(11):
        for z in(4.6,11.2):
            x=X-23+i*4.6
            if abs(x-X)<8: continue
            box((x,Y-12.05,z),(1.7,.2,3.6),gl); box((x,Y-12.2,z+2.2),(2.3,.4,.4),wh)
    for k in range(6): a=math.pi*(.02+.96*k/5); bpy.ops.mesh.primitive_cylinder_add(radius=.75,depth=12.4,location=(X-math.cos(a)*8,Y-12-math.sin(a)*6,8.6),vertices=32); bpy.context.object.data.materials.append(wh); bpy.context.object.data.shade_smooth()
    for z,r,h in((1.3,9.2,2.6),(15.4,9.2,1.6)): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(X,Y-12,z),vertices=64); bpy.context.object.data.materials.append(wh)
    lf=rock('lf',[(.3,(.018,.045,.012)),(.7,(.06,.12,.03))],.5,1.,.9,.5)
    random.seed(2)
    for i in range(60):
        x=random.uniform(-150,150); y=random.uniform(60,190)
        if abs(x-X)<36: continue
        r=random.uniform(5,9); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=r,location=(x,y,r*1.15)); o=bpy.context.object; o.data.materials.append(lf); q=o.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('t','CLOUDS'); tx.noise_scale=2.2; q.texture=tx; q.strength=3.5; q=o.modifiers.new('d2','DISPLACE'); t2=bpy.data.textures.new('t','CLOUDS'); t2.noise_scale=.6; q.texture=t2; q.strength=1.6; q=o.modifiers.new('d3','DISPLACE'); t3=bpy.data.textures.new('t','CLOUDS'); t3.noise_scale=.22; q.texture=t3; q.strength=.7
    ez=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
    def srv(a,t=None):
        if t is None: limb(a,'L',20,40,20); limb(a,'R',-70,20,30); fist(a,'R'); leg(a,'L',22,10); leg(a,'R',-18,14); return
        w=ez(t/1.0); h=ez((t-1.05)/.42); f=ez((t-1.45)/.9)   # reach back, hit, follow through
        rot(a,'spine05','x',-9*w+20*h+8*f); limb(a,'L',20-30*w+34*h,40+30*w-50*h,20); limb(a,'R',-20-55*w+8*h+62*f,-14*w+48*h+40*f,30+58*w-80*h+14*f); fist(a,'R'); leg(a,'L',10+14*w,10+8*w-8*h); leg(a,'R',-10-10*w+26*f,14+12*w+10*f)
    def rdy(a): rot(a,'spine05','x',16); limb(a,'L',30,50,50); limb(a,'R',26,46,40); fist(a,'R'); leg(a,'L',16,34); leg(a,'R',-8,30)
    w=(.80,.77,.70)
    mkA=lambda t=None:person((lambda a:srv(a,t)),top=w,pants=w,seed=8,skin=(.62,.40,.30),shoes=(.7,.68,.62),hair=(.16,.08,.03),wild=6500,hl=.05,age=.42)
    A=mkA(None if not anim else 0.); A.location=(1.5,4.4,0); A.rotation_euler[2]=math.pi-.25
    Bp=person(rdy,top=w,pants=w,seed=9,skin=(.62,.40,.30),shoes=(.7,.68,.62),hair=(.05,.03,.02),wild=2500,hl=.05,age=.45); Bp.location=(-1.2,24,0); Bp.rotation_euler[2]=.1
    ash=rock('ash',[(.3,(.22,.12,.05)),(.7,(.45,.28,.13))],9,.4,.45,.004); gut=mat('gut',(.75,.68,.5),.4); grip=mat('grip',(.10,.05,.03),.7)
    def racket(e,up):
        """a wooden racket of the time, held in the right hand"""
        b=next(o for o in e.children if o.name.startswith('body')); P=np.array([v.co[:] for v in b.data.vertices]); tip=P[P[:,0].argmin()]; d=np.linalg.norm(P-tip,axis=1); palm=P[d<.10].mean(0); wr=P[(d>.17)&(d<.23)].mean(0); u=Vector(palm-wr).normalized(); u=(u+Vector(up)).normalized(); n=u.cross(Vector((1,0,0))).normalized(); s_=u.cross(n).normalized(); o=Vector(palm)-u*.10
        def tb(pts,r,m,cyc=False): cu=bpy.data.curves.new('rk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); [setattr(a,'co',(*q,1)) for a,q in zip(sp.points,pts)]; sp.use_cyclic_u=cyc; cu.materials.append(m); k=link(bpy.data.objects.new('rk',cu)); k.parent=e
        c=o+u*.53; ell=[c+u*(.165*math.cos(a))+s_*(.115*math.sin(a)) for a in np.linspace(0,2*math.pi,48,endpoint=False)]; tb(ell,.009,ash,True); tb([o,o+u*.20],.016,grip); tb([o+u*.18,o+u*.37],.011,ash); tb([o+u*.30,c-u*.12+s_*.08],.007,ash); tb([o+u*.30,c-u*.12-s_*.08],.007,ash)
        for i in range(-6,7): x=i*.0165; h=.165*math.sqrt(max(0,1-(x/.115)**2)); tb([c+s_*x-u*h,c+s_*x+u*h],.0009,gut)
        for i in range(-9,10): x=i*.0165; h=.115*math.sqrt(max(0,1-(x/.165)**2)); tb([c+u*x-s_*h,c+u*x+s_*h],.0009,gut)
        bpy.context.view_layer.update(); return e.matrix_world@c
    racket(A,(0,0,.9)); racket(Bp,(0,0,.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.034,location=(1.0,6.6,2.25)); bpy.context.object.data.materials.append(line); BL_=bpy.context.object
    world([(0,(.3,.35,.2)),(.5,(.75,.80,.80)),(.56,(.42,.60,.78)),(1,(.10,.26,.55))],.85); sun((48,0,-52),4.6,(1,.92,.78),.01); fogify(420,(.70,.78,.84),20,.7); C=cam((3.6,-.4,1.35),(0,30,2.9),30,5.6,5.)
    if anim:
        st_=[A]
        def pose(t):
            old=st_[0]; ds=[c.data for c in old.children]
            for c in list(old.children): bpy.data.objects.remove(c)
            bpy.data.objects.remove(old); [(bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.curves).remove(d) for d in ds if d.users==0]
            st_[0]=mkA(t); st_[0].location=(1.5,4.4,0); st_[0].rotation_euler[2]=math.pi-.25; return racket(st_[0],(0,0,.9*(1-ez((t-1.3)/.6))))
        P1=pose(1.30); P0=Vector((1.22,4.85,1.55)); P2=Vector((-1.0,23.5,1.3))
        def fr(t):
            pose(t)
            if t<.45: BL_.location=P0
            elif t<1.30: v=(t-.45)/.85; BL_.location=P0.lerp(P1,v)+Vector((0,0,1.9*v*(1-v)))
            else: v=min(1.25,(t-1.30)/1.15); BL_.location=P1.lerp(P2,v)+Vector((0,0,1.6*v*(1-v)))
            C.location=(3.6-.06*t,-.4+.10*t,1.35)
        return fr
def sick():
    boot(); s=scene(bounces=5); wall=rock('w',[(.3,(.15,.16,.13)),(.7,(.22,.235,.19))],1.2,.06,.9,.01); fl=rock('fl',[(.3,(.06,.028,.013)),(.7,(.15,.075,.035))],5,.3,.4,.004); brass=mat('br',(.75,.50,.20),.25,Metallic=1.); lin=mat('lin',(.70,.68,.62),.9,Sheen_Weight=.3); dkw=rock('dw',[(.3,(.05,.02,.01)),(.7,(.11,.05,.025))],5,.3,.35,.004)
    box((0,0,-.02),(9,9,.04),fl); box((0,3.0,1.6),(9,.1,3.2),wall); box((-3.2,0,1.6),(.1,9,3.2),wall)
    # window with thin curtain on the left wall
    em=mat('win',(0,0,0),1.,Emission_Color=(.62,.78,1,1),Emission_Strength=1.5); box((-3.13,.8,1.65),(.05,1.2,1.7),em)
    for q in(-.6,0,.6): box((-3.09,.8+q,1.65),(.05,.05,1.8),lin)
    for z in(.8,1.65,2.5): box((-3.09,.8,z),(.05,1.25,.05),lin)
    X=np.linspace(0,1,120); V=[(-2.98+.04*math.sin(x*50),.02+x*.5 if k==0 else 1.12+x*.5,z) for k in(0,1) for z in(.35,2.6) for x in X]; F=[(k*240+i,k*240+i+1,k*240+121+i,k*240+120+i) for k in(0,1) for i in range(119)]; mesh('c',V,F,mat('cu',(.62,.60,.54),.95,Transmission_Weight=0.))
    # iron bed
    def tube(pts,r,m): cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); [setattr(a,'co',(*b,1)) for a,b in zip(sp.points,pts)]; cu.materials.append(m); link(bpy.data.objects.new('t',cu))
    for y,h in((2.7,1.35),(.55,.95)):
        for x in(-1.05,.15): tube([(x,y,0),(x,y,h)],.022,brass)
        tube([(-1.05,y,h),(.15,y,h)],.02,brass); [tube([(-1.05+.15*k,y,.45),(-1.05+.15*k,y,h)],.009,brass) for k in range(1,8)]
    box((-.45,1.62,.52),(1.14,2.1,.22),lin,0,.06)
    def cov(x,y): b=.265*np.exp(-((x+.45)**2/.15))*np.clip((2.16-y)/.10,0,1)**.5*np.clip((y-.62)/.35,0,1)**.6; return .645+b+.012*fbm(x*6,y*5,4)-np.clip((np.abs(x+.45)-.56)/.06,0,1)**1.4*.42
    terrain('cov',-1.12,.22,.6,2.12,260,cov,lin); 
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.3,location=(-.45,2.42,.70),segments=48,ring_count=24); o=bpy.context.object; o.scale=(1.25,.72,.33); o.data.shade_smooth(); o.data.materials.append(lin)
    # the boy asleep: only head and shoulders show
    B=person(lambda a:(limb(a,'L',47,0,0),limb(a,'R',47,0,0),rot(a,'neck01','z',-16)),top=(.62,.62,.58),seed=14,age=.40,skin=(.66,.46,.37),hair=(.17,.09,.04),wild=6500,hl=.05,sub=1); z=max(max(q[2] for q in o.bound_box) for o in B.children)
    import bmesh
    for o in B.children:      # arms and legs would only push through the blanket; every cut edge lies under it
        if o.type!='MESH': continue
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<z-.66 or (abs(v.co.x)>.165 and v.co.z<z-.245)],context='VERTS'); bm.to_mesh(o.data); bm.free()
    B.rotation_euler=(-math.pi/2,0,0); B.location=(-.45,2.58-z,.735)
    # the father, from behind, hand on the rail
    D=person(lambda a:(rot(a,'spine05','x',7),rot(a,'neck01','x',22),limb(a,'L',34,6,8),limb(a,'R',34,4,8)),top=(.028,.026,.030),pants=(.025,.024,.028),skirt=(.028,.026,.030),skirtlen=.14,seed=15,age=.72,skin=(.60,.40,.31),hair=(.05,.04,.035),shoes=(.01,.01,.01)); D.location=(.62,1.25,0); D.rotation_euler[2]=-2.05
    # night stand, lamp, clock, useless medicine
    box((.55,2.55,.34),(.44,.42,.68),dkw,0,.01); lm=mat('lm',(0,0,0),1.,Emission_Color=(1,.62,.28,1),Emission_Strength=2.6); bpy.ops.mesh.primitive_cone_add(radius1=.15,radius2=.09,depth=.18,location=(.55,2.6,1.06),vertices=48); bpy.context.object.data.materials.append(lm); tube([(.55,2.6,.68),(.55,2.6,.98)],.012,brass); light((.55,2.6,.98),11,(1,.60,.28),.06)
    gb=mat('gb',(.05,.02,.006),.08,Coat_Weight=1.); 
    for x,h in((.42,.13),(.50,.10),(.66,.15)): bpy.ops.mesh.primitive_cylinder_add(radius=.024,depth=h,location=(x,2.44,.68+h/2),vertices=32); bpy.context.object.data.materials.append(gb)
    world([(0,(.02,.02,.02)),(1,(.03,.04,.06))],.5); a=light((-2.9,.8,1.7),46,(.55,.74,1),1.2,(-.2,1.8,.7),'AREA'); a.visible_camera=False; a=light((1.6,-1.6,2.6),5,(1,.7,.45),1.5,(0,1.6,.8),'AREA'); cam((1.75,-1.55,1.42),(-.35,1.95,.82),33,3.2,3.6)
def germs(kind='strep'):
    boot(); s=scene(bounces=5); random.seed(4 if kind=='strep' else 6)
    m=mat('g',(.62,.50,.16) if kind=='strep' else (.30,.05,.12),.35,Subsurface_Weight=1.,Subsurface_Scale=.25,Coat_Weight=.6); t=m.node_tree; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=9.,Detail=6.); t.links.new(tc.outputs['Object'],n.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.5,Distance=.06); t.links.new(n.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    rbc=mat('rbc',(.42,.018,.012),.3,Subsurface_Weight=1.,Subsurface_Scale=.3,Coat_Weight=.4)
    if kind=='strep':   # clusters of round cocci among red blood cells
        for c in range(9):
            cx,cy,cz=random.uniform(-4.5,4.5),random.uniform(-1,9),random.uniform(-2.4,2.4)
            for k in range(random.randint(9,22)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.36,location=(cx+random.gauss(0,.52),cy+random.gauss(0,.52),cz+random.gauss(0,.52)),segments=32,ring_count=16); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m)
        prof=[(0,.10),(.5,.13),(1.,.30),(1.45,.34),(1.7,.20),(1.76,0)]
        for c in range(16):
            V=[];F=[]; n=40; full=prof+[(r,-z) for r,z in prof[-2::-1]]
            for r,z in full:
                for i in range(n): a=2*math.pi*i/n; V.append((r*math.cos(a),r*math.sin(a),z))
            for j in range(len(full)-1):
                for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            o=mesh('r',V,F,rbc); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; o.location=(random.uniform(-9,9),random.uniform(5,20),random.uniform(-5,5)); o.rotation_euler=[random.uniform(0,3) for _ in range(3)]
    else:   # Yersinia pestis: short plump rods
        for c in range(46):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.42,segments=40,ring_count=24); o=bpy.context.object
            for v in o.data.vertices: v.co.z+= .55 if v.co.z>0 else -.55
            o.data.shade_smooth(); o.data.materials.append(m); o.location=(random.uniform(-7,7),random.uniform(-.5,17),random.uniform(-3.8,3.8)); o.rotation_euler=[random.uniform(0,3.14) for _ in range(3)]
            if abs(o.location.x)<1.2 and o.location.y<2: o.location.x+=2.5
        fb=mat('fib',(.20,.05,.06),.5,Subsurface_Weight=.5)
        for c in range(26): v,f=loft([(random.uniform(-12,12),random.uniform(4,20),-7),(random.uniform(-8,8),random.uniform(6,18),random.uniform(-2,2)),(random.uniform(-12,12),random.uniform(4,20),7)],[.05,.07,.05],10); mesh('f',v,f,fb)
    w=bpy.data.worlds.new('w'); s.world=w; world([(0,(.05,.004,.006)),(.5,(.16,.02,.02)),(1,(.05,.004,.012))],.7); light((-6,-5,6),1500,(1,.55,.40),2.); light((7,8,3),1900,(1,.25,.18),2.); light((0,-6,-5),380,(.45,.65,1),2.); cam((0,-6.5,.2),(0,3,0),38,2.,5.6)
    fogify(16,(.12,.012,.014),7,.95)
def pills():
    boot(); s=scene(bounces=8); s.cycles.transmission_bounces=8; sh=mat('sh',(.75,.78,.80),.25); 
    am=mat('am',(.95,.36,.05),.03,Transmission_Weight=1.,IOR=1.45); capm=mat('cap',(.85,.85,.85),.35); lab=mat('lab',(.80,.80,.78),.7); p1=mat('p1',(.75,.10,.08),.18,Coat_Weight=1.); p2=mat('p2',(.88,.84,.74),.2,Coat_Weight=1.)
    box((0,.3,-.02),(4,1.2,.04),sh); random.seed(3)
    def cyl(r,h,loc,m,b=.004,v=72): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,vertices=v); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=3; q.limit_method='ANGLE'; return o
    cyl(.034,.085,(0,0,.0435),am); cyl(.0375,.022,(0,0,.097),capm); 
    V=[];F=[]
    for i in range(41):
        a=-2.3+1.5*i/40; V+= [(math.cos(a)*.0346,math.sin(a)*.0346,.022),(math.cos(a)*.0346,math.sin(a)*.0346,.066)]
    for i in range(40): F.append((2*i,2*i+2,2*i+3,2*i+1))
    mesh('lb',V,F,lab)
    def cap(loc,rot_,):
        for m,s_ in((p1,1),(p2,-1)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.0036,segments=32,ring_count=16); o=bpy.context.object
            for v in o.data.vertices: v.co.z=max(0,v.co.z)+(.0055 if v.co.z>1e-5 else 0)
            o.scale=(1.02 if s_>0 else 1,)*2+(s_,); o.data.shade_smooth(); o.data.materials.append(m); o.location=loc; o.rotation_euler=rot_
    for k in range(16): cap((random.uniform(-.024,.024),random.uniform(-.024,.024),.006+k*.0034),[random.uniform(0,3) for _ in range(3)])
    for x,y,r in((.055,-.045,.4),(.072,-.02,1.9),(.045,-.068,2.7),(-.06,-.05,1.1)): cap((x,y,.0037),(math.pi/2,0,r))
    for i in range(26): x=-1.2+i*.095+random.uniform(-.01,.01); y=random.uniform(.32,.5); h=random.uniform(.07,.14); m=mat('bx%d'%i,random.choice(((.7,.72,.74),(.10,.30,.45),(.60,.12,.10),(.15,.42,.30),(.75,.62,.2))),.45); box((x,y,h/2),(.07,.05,h),m,random.uniform(-.1,.1),.002)
    world([(0,(.5,.52,.55)),(1,(.9,.95,1))],.55); light((-.35,-.25,.45),5,(1,.97,.92),.35,(0,0,.05),'AREA'); light((.3,.28,.25),3.5,(.75,.88,1),.2,(0,0,.05),'AREA'); cam((.06,-.36,.12),(.012,0,.046),50,3.6,.35)

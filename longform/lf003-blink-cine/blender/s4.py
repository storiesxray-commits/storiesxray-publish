"""The last day, the swamp, the ice, the crash, the first light, home"""
from s3 import *
def valley(mode='rain',anim=''):
    """the same North Dakota valley minutes after: red sky, glass falling, the river running back"""
    src=open('/tmp/b/a_dino.py').read(); src=src[:src.index('fogify(')]; src=src.replace("from creature import *","").replace("NG=26","NG=1").replace("0,1,17","0,1,2" if not anim else "0,1,13")
    red=mode!='quake'
    src=src.split("world([(0,(.10,.07,.04))")[0]; g_=dict(globals()); exec(src,g_); s=bpy.context.scene
    for o in bpy.data.objects:
        if o.get('zz'): pass
    world([(0,(.10,.03,.01)),(.5,(1.0,.26,.06)),(.54,(.62,.13,.035)),(.66,(.20,.045,.022)),(1,(.035,.012,.012))],.95,[((.10,1,.10),(2.6,.8,.2),60)]); sun((80,0,174),2.6,(1,.45,.2),.05)
    gm=mat('bead',(1.,.55,.2),.05,Emission_Color=(1,.42,.10,1),Emission_Strength=.9); r=random.Random(9); V=[];F=[]   # streaks of falling glass
    for i in range(2000 if mode!='wave' else 900):
        y=r.uniform(1.6,40); x=r.uniform(-.62,.62)*y; z=r.uniform(-.3,.45)*y+1.7; l=.045*y**.35*r.uniform(.6,1.4); w_=.0009*y**.8; b=len(V); V+=[(x-w_,y,z),(x+w_,y,z),(x+w_+l*.10,y,z+l),(x-w_+l*.10,y,z+l)]; F.append((b,b+1,b+2,b+3))
    RN=mesh('rain',V,F,gm,False); RV=np.array(V,np.float32)
    if mode=='wave':
        wm=mat('wave',(.045,.026,.016),.12,Specular_IOR_Level=.7); t=wm.node_tree; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=.9,Detail=10.); t.links.new(tc.outputs['Object'],n.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.9,Distance=.5); t.links.new(n.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
        def wf(u,v): return 0
        n1,n2=300,90; X,U=np.meshgrid(np.linspace(-70,80,n1),np.linspace(0,1,n2)); a=U*2.2; H_=(10.5+3.*fbm(X*.05,U*0+2,4)); Y=46-np.sin(a*1.25)*6.*U**1.4+3*fbm(X*.12,U*2,5)-U*3; Z=-1+H_*np.sin(np.minimum(a,1.75)/1.75*math.pi/2)-np.maximum(0,a-1.75)*4+.9*fbm(X*.4,U*5,5); V=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(n1*n2).reshape(n2,n1); WV=mesh('wv',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist(),wm); foam=mat('foam',(.55,.38,.28),.9); 
        FO=sph(1.,(0,-90,0),foam); FM=[]
        for k in range(1900):
            x=r.uniform(-66,76); u=1-r.random()**2*.45; a=u*2.2; h=10.5+3.*float(fbm(np.array([x*.05]),np.array([2.]),4)[0]); y=46-math.sin(a*1.25)*6.*u**1.4+3*float(fbm(np.array([x*.12]),np.array([u*2]),5)[0])-u*3-r.random()*1.2; z=-1+h*math.sin(min(a,1.75)/1.75*math.pi/2)-max(0,a-1.75)*4+r.uniform(-.3,1.); q=FO.copy(); link(q); q.location=(x,y,z); q.scale=(.05+.24*r.random()**2,)*3; q.parent=WV; FM.append((q,x,y,z,r.uniform(0,6.28),r.uniform(3,7)))
    fogify(70 if mode!='wave' else 190,(.70,.20,.06) if mode!='wave' else (.52,.15,.05),7,.95,('bead',)); C=cam((0,0,1.7),(1.4,30,3.9 if mode!='wave' else 5.5),30 if mode!='wave' else 27)
    if anim:
        P=3.; GR=g_['GR']; H=g_['HERO']; LO=[o for o in bpy.data.objects if o.type=='MESH' and o.data in [e.data for e in g_['E']] and o.location.y>0]; base={o.name:o.rotation_euler.copy() for o in LO}; yy=RV[::4,1].repeat(4); lo=RV[:,2].reshape(-1,4).min(1).repeat(4); rel=RV[:,2]-lo; span=.78*yy; z0=-.32*yy+1.7; q0=(lo-z0)/span
        def fr(t):
            v=RV.copy(); k=np.round(np.clip(26./span,1,None)).clip(1,40)     # whole falls per loop, so the loop has no seam
            v[:,2]=z0+((q0-k*t/P)%1.)*span+rel; RN.data.vertices.foreach_set('co',v.ravel()); RN.data.update()
            u=.5-.5*math.cos(2*math.pi*t/P); u=u*u*(3-2*u)
            if mode=='wave': u=min(1,max(0,(t-.25)/.8)); u=u*u*(3-2*u)      # it hears it, looks up, and never grazes again
            if mode=='rain': u=.86+.14*math.cos(2*math.pi*t/P)      # heads up: they are looking at the sky
            H.data=GR[int(round(u*(len(GR)-1)))].data
            for i,o in enumerate(LO):
                b=base[o.name]; w=2*math.pi*t/P+i*1.7; o.rotation_euler=(b[0],b[1]+.018*math.sin(w),b[2]+.05*math.sin(w+1.))
            if mode=='wave':
                WV.location=(0,-4.2*t-1.0*t*t,0); WV.scale=(1,1,1+.13*t)
                for q,x,y,z,ph,sp in FM: q.location=(x+.3*math.sin(ph+t*sp*.5),y-.5*abs(math.sin(ph+t*sp*.4)),z+.45*math.sin(ph+t*sp))
                C.location=(0,-.25*t,1.7+.05*t)
            else: C.location=(.10*math.sin(2*math.pi*t/P),0,1.7)
        return fr
def fish(anim=''):
    boot(); s=scene(bounces=4); sc=mat('fish',(.20,.22,.20),.26,Metallic=.35,Coat_Weight=.6); t=sc.node_tree; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); v=N(t,'ShaderNodeTexVoronoi',Scale=70.); mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.6,1,1.1); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],v.inputs['Vector']); bp=N(t,'ShaderNodeBump',Strength=.45,Distance=.005); L(v.outputs['Distance'],bp.inputs['Height']); L(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']); sp=N(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); r=ramp(t,None,[(.32,(.34,.33,.28)),(.62,(.045,.055,.05))]); mr=N(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.22; mr.inputs['From Max'].default_value=.22; L(sp.outputs['Z'],mr.inputs['Value']); L(mr.outputs[0],r.inputs['Fac']); L(r.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    gl=mat('bead',(1.,.55,.18),.03,Transmission_Weight=.5,Emission_Color=(1,.45,.12,1),Emission_Strength=1.6); gill=mat('gill',(.15,.028,.022),.75,Subsurface_Weight=.2)
    PD=[]
    def pad(loc,rz,sc_):   # paddlefish: long flat snout, open mouth
        P=[loft([(-1.5,0,.02),(-1.1,0,.02),(-.6,0,0),(0,0,0),(.42,0,.02),(.72,0,.05)],[(.03,.05),(.08,.11),(.13,.18),(.17,.22),(.17,.20),(.12,.11)]),loft([(.66,0,.09),(1.,0,.11),(1.4,0,.13),(1.62,0,.13)],[(.10,.05),(.085,.022),(.095,.016),(.05,.012)]),loft([(.35,0,-.10),(.62,0,-.15),(.80,0,-.13)],[(.13,.08),(.11,.035),(.07,.02)])]; o=fuse(P,'fish',sc,.018,5)
        for sd in(-1,1):
            v,f=loft([(.02,.185*sd,.10),(.0,.195*sd,0),(.05,.165*sd,-.13)],[(.012,.05),(.014,.075),(.010,.04)],14); q=mesh('op',v,f,gill); q.parent=o
            q=mesh('fin',[(-.0,.15*sd,-.10),(-.12,.16*sd,-.12),(-.30,.40*sd,-.24)],[(0,1,2)],sc,False); q.parent=o
        for a,b,c in(((-1.45,0,.04),(-1.35,0,.10),(-1.85,0,.38)),((-1.45,0,0),(-1.35,0,-.06),(-1.72,0,-.25)),((-.85,0,.13),(-.55,0,.17),(-.95,0,.38))): q=mesh('fin',[a,b,c],[(0,1,2)],sc,False); q.parent=o
        q=sph(.022,(.62,.128,.075),mat('ey',(.01,.01,.01),.05)); q.parent=o; q=sph(.022,(.62,-.128,.075),mat('ey',(.01,.01,.01),.05)); q.parent=o
        o.location=loc; o.rotation_euler=(0,0,rz); o.scale=(sc_,)*3; PD.append((o,loc,rz))
    pad((-.15,1.75,.0),.12,1.); pad((1.5,3.6,.35),.3,.9); pad((-2.4,4.4,-.3),-.1,1.); pad((-.4,5.6,.7),.2,.9); r=random.Random(3)
    BD=[]
    for i in range(1500):
        y=r.uniform(.55,7); x=r.uniform(-.75,.75)*y; z=r.uniform(-.45,.45)*y; q=BB.copy() if i else None
        if i==0: BB=sph(.0065,(x,y,z),gl); continue
        link(q); q.location=(x,y,z); q.scale=(r.uniform(.6,1.5),)*3; BD.append((q,x,y,z))
    for i in range(70): q=BB.copy(); link(q); q.location=(-.15+r.uniform(-.06,.10),1.75-.20+r.uniform(-.02,.02),r.uniform(-.13,.10)); q.scale=(r.uniform(.9,1.6),)*3
    bed=rock('bed',[(.3,(.04,.025,.015)),(.7,(.12,.08,.05))],1.,1.,.95,.1); terrain('b',-14,14,0,18,200,lambda x,y:-1.5+.5*fbm(x*.5,y*.5,6),bed)
    world([(0,(.03,.014,.008)),(.5,(.16,.065,.028)),(.75,(.50,.20,.07)),(1,(.95,.45,.16))],.8); a=light((0,2.2,3.),160,(1,.62,.32),1.2,(0,2,0),'AREA'); light((-1.8,-.3,.6),18,(.7,.8,1),.5,(-.1,1.7,0),'AREA'); fogify(3.6,(.17,.070,.030),1.4,.95,('bead',)); C=cam((.62,-.45,.16),(.34,1.75,.03),32,4.,2.0)
    if anim:
        P=3.; me={}
        for o,loc,rz in PD:
            for c in [o]+list(o.children_recursive):
                co=np.empty(len(c.data.vertices)*3,np.float32); c.data.vertices.foreach_get('co',co); me[c.name]=(c,co.reshape(-1,3).copy(),c.location.x)
        GB=[(q,q.location.copy()) for q in bpy.data.objects if q.data==BB.data and q.name!=BB.name and q.name not in {b[0].name for b in BD}]
        def fr(t):
            w=2*math.pi*t/P
            for i,(o,loc,rz) in enumerate(PD):
                for c in [o]+list(o.children_recursive):
                    _,V0,x0=me[c.name]; V=V0.copy(); X=V[:,0]+(x0 if c is not o else 0); k=np.clip((.55-X)/2.,0,1)**1.6; V[:,1]+=.16*k*np.sin(2*w+X*3.2+i*1.3); c.data.vertices.foreach_set('co',V.ravel()); c.data.update()
                o.location=(loc[0]+.03*math.sin(w+i),loc[1],loc[2]+.025*math.sin(w+i*2)); o.rotation_euler[2]=rz+.025*math.sin(2*w+i*1.3)
            for q,x,y,z in BD: s_=.9*y; q.location.z=-.45*y+((z+.45*y)/s_-round(max(1,.9/s_*1.2))*t/P)%1.*s_
            for q,l in GB: q.location=l+Vector((.03*math.sin(w),0,.025*math.sin(w)))
        return fr
def burrow():
    boot(); s=scene(bounces=5); so=rock('so',[(.3,(.05,.028,.015)),(.7,(.16,.095,.055))],9,1.,.95,.02); ft=mat('ft',(.12,.065,.032),.8); hm=mat('hm',(.15,.082,.042),.75); 
    n=150; V=[];F=[]
    for j in range(110):
        y=-.02+j*.0062
        for i in range(n): a=2*math.pi*i/n; R=.115+.035*fbm(np.array([math.cos(a)*2+5]),np.array([math.sin(a)*2+y*9]),6)[0]+.012*fbm(np.array([math.cos(a)*9+5]),np.array([math.sin(a)*9+y*30]),5)[0]; k=math.sqrt(max(.001,1-max(0,(y-.34)/.33)**2)); V.append((math.cos(a)*R*1.25*k,y,.09+math.sin(a)*R*.88*k))
    for j in range(109):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    mesh('b',V,F,so); r=random.Random(4); rt=mat('rt',(.22,.14,.08),.8)
    for k in range(16): x=r.uniform(-.13,.13); y=r.uniform(.1,.5); tube([(x,y,.21),(x+r.uniform(-.02,.02),y,.17),(x+r.uniform(-.03,.03),y+.01,r.uniform(.10,.15))],r.uniform(.0006,.0018),rt)
    # a shrew-sized mammal, crouched, looking at us (faces -Y)
    P=[loft([(0,.150,.030),(0,.125,.036),(0,.090,.041),(0,.058,.037),(0,.036,.034),(0,.018,.030),(0,.004,.0235),(0,-.008,.0205)],[(.010,.012),(.026,.030),(.031,.035),(.025,.027),(.019,.020),(.0145,.0145),(.0075,.0075),(.0038,.004)],28)]
    for sd in(-1,1): P.append(loft([(.020*sd,.045,.020),(.022*sd,.032,.009),(.020*sd,.020,.0045)],[(.007,.009),(.0045,.005),(.0045,.003)])); P.append(loft([(.026*sd,.118,.022),(.031*sd,.110,.010),(.029*sd,.092,.005)],[(.012,.015),(.008,.008),(.006,.0035)]))
    m=fuse(P,'mam',ft,.0021,4); hairs(m,hm,26000,.0092,.00011,3,.45,.006); pk=mat('pk',(.50,.24,.19),.45,Subsurface_Weight=.5,Subsurface_Scale=.004)
    for sd in(-1,1):
        sph(.0040,(.0098*sd,.0145,.0355),mat('ey',(.006,.004,.004),.02,Coat_Weight=1.)); o=sph(.0085,(.0165*sd,.036,.049),pk,(.75,.28,1)); o.rotation_euler=(-.25,0,.45*sd)
        for k in range(9): a=-.5+k*.13; tube([(.0045*sd,-.002,.0225),(.018*sd,-.006+a*.006,.0235+a*.008),(.036*sd,-.001+a*.01,.021+a*.022)],.00011,mat('wk',(.55,.5,.45),.5))
        for k in range(4): tube([(.020*sd+(k-1.5)*.0022,.018,.0045),(.020*sd+(k-1.5)*.0032,.010,.003)],.0008,pk)
    sph(.0032,(0,-.0092,.0215),pk,(1.1,.8,.8)); tube([(0,.150,.028),(.030,.165,.014),(.055,.140,.009),(.065,.10,.008)],.0026,pk)
    world([(0,(0,0,0)),(1,(.01,.004,.002))],1.); light((-.05,-.10,.21),.75,(1,.46,.17),.03,(0,.05,.03),'AREA'); light((.10,-.05,.12),.16,(.5,.62,1),.05,(0,.05,.03),'AREA'); cam((.022,-.150,.052),(0,.03,.034),50,4.5,.166)
def space(mode='impact'):
    """planets seen from space: the 66 Ma strike, the frozen Earth, the giant impact, the Moon leaving"""
    boot(); s=scene(bounces=3); E=TX+'planets/'
    def ball(r,loc,m,seg=256): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m); return o
    def tex(t,f,nc=False): i=N(t,'ShaderNodeTexImage'); i.image=bpy.data.images.load(E+f); i.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return i
    if mode in('impact','quiet'):
        m=mat('e',rough=.7); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; a=tex(t,'earth_day_4096.jpg'); L(a.outputs[0],b.inputs['Base Color']); sp=tex(t,'earth_specular_2048.jpg',True); mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.85; mr.inputs['To Max'].default_value=.32; L(sp.outputs[0],mr.inputs['Value']); L(mr.outputs[0],b.inputs['Roughness']); o=ball(10,(0,0,0),m); cm=mat('c',(1,1,1),1.); t=cm.node_tree; L=t.links.new; c=tex(t,'earth_clouds_1024.png'); b=t.nodes['Principled BSDF']; L(c.outputs[1] if False else c.outputs[0],b.inputs['Alpha']); cl=ball(10.07,(0,0,0),cm)
        lat,lon=math.radians(21.3),math.radians(-89.5); d=Vector((math.cos(lat)*math.cos(lon),math.cos(lat)*math.sin(lon),math.sin(lat))); # Blender UV sphere: u=0 at -X..
        for q in(o,cl): q.rotation_euler[2]=0
        X=Vector((-math.cos(lat)*math.cos(lon),-math.cos(lat)*math.sin(lon),math.sin(lat))); X=Vector((math.cos(lat)*math.cos(lon),math.cos(lat)*math.sin(lon),math.sin(lat))); X=Vector((-X.x,-X.y,X.z)) if False else X
        fire=mat('fi',(0,0,0),1.,Emission_Color=(1,.55,.2,1),Emission_Strength=30.); 
        T1=X.cross(Vector((0,0,1))).normalized(); T2=X.cross(T1).normalized(); r=random.Random(2); ej=mat('ej',(0,0,0),1.,Emission_Color=(1,.35,.08,1),Emission_Strength=9.); q=ball(.34,X*10.02,fire,48)
        for k in range(420):
            a=r.uniform(0,6.283); el=r.gauss(.9,.16); l=r.uniform(.8,4.2)*r.random()**.5; di=(X*math.sin(el)+(T1*math.cos(a)+T2*math.sin(a))*math.cos(el)).normalized(); p0=X*10.03+di*.25; v,f=loft([p0,p0+di*l*.5-X*.02*l*l,p0+di*l-X*.09*l*l],[.012,.010,.002],6); mesh('j',v,f,ej)
        ring=mat('ri',(1,.9,.8),1.,Emission_Color=(1,.72,.45,1),Emission_Strength=.8)
        for R_ in(1.5,2.4): 
            pts=[]; 
            for k in range(97): a=2*math.pi*k/96; w=R_/10; p=(X*math.cos(w)+(T1*math.cos(a)+T2*math.sin(a))*math.sin(w))*10.09; pts.append(p)
            tube(pts,.012,ring,'POLY')
        light(X*10.9,2600,(1,.55,.25),.4); S=(X+T1*.9+Vector((0,0,.5))).normalized(); l=bpy.data.lights.new('s','SUN'); l.energy=4.2; l.angle=.01; ob=link(bpy.data.objects.new('s',l)); ob.rotation_euler=S.to_track_quat('Z','Y').to_euler(); world([(0,(0,0,0)),(1,(0,0,0))],1.,None,1.3); C=X*26+Vector((0,0,-3))+T1*-7; cam(C,X*4.6+Vector((0,0,1.4)),40); return
    if mode=='ice':
        m=mat('i',rough=.45); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=.22,Detail=12.,Roughness=.62); L(tc.outputs['Object'],n.inputs[0]); v=N(t,'ShaderNodeTexVoronoi',Scale=.55,feature='DISTANCE_TO_EDGE'); w=N(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); L(n.outputs['Color'],w.inputs[0]); w.inputs[1].default_value=(4,4,4); L(tc.outputs['Object'],w.inputs[2]); L(w.outputs[0],v.inputs['Vector']); r=ramp(t,n.outputs[0],[(.36,(.42,.60,.74)),(.52,(.80,.86,.92)),(.70,(.95,.96,.97))]); r2=ramp(t,v.outputs['Distance'],[(0,(.30,.48,.62)),(.03,(1,1,1))]); mx=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=.8; L(r.outputs[0],mx.inputs['A']); L(r2.outputs[0],mx.inputs['B']); L(mx.outputs['Result'],b.inputs['Base Color']); bp=N(t,'ShaderNodeBump',Strength=.7,Distance=.12); L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); ball(10,(0,0,0),m); cm=mat('c',(1,1,1),1.); t=cm.node_tree; c=tex(t,'earth_clouds_1024.png'); mm=N(t,'ShaderNodeMath',operation='MULTIPLY'); mm.inputs[1].default_value=.35; t.links.new(c.outputs[0],mm.inputs[0]); t.links.new(mm.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha']); ball(10.06,(0,0,0),cm); sun((64,0,-58),4.6,(1,.95,.88),.005); world([(0,(0,0,0)),(1,(0,0,0))],1.,None,1.6); cam((0,-34,3),(4.4,0,1.),38); return
    def molten(nm,sc,em,rough_=.9):
        m=mat(nm,rough=rough_); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=sc,Detail=10.,Distortion=.8); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs[0],[(.3,(.02,.012,.010)),(.7,(.10,.06,.045))]); L(r.outputs[0],b.inputs['Base Color']); r2=ramp(t,n.outputs[0],[(.40,(0,0,0)),(.52,(.45,.03,0)),(.62,(1,.26,.03)),(.74,(1,.72,.25))]); L(r2.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em; bp=N(t,'ShaderNodeBump',Strength=.6,Distance=.15); L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
    if mode=='crash':   # a Mars-sized world hits the young Earth (radius ratio about 0.53)
        ball(10,(0,0,0),molten('A',.30,2.0)); D=Vector((.72,-.42,.55)).normalized(); ball(5.3,D*13.6,molten('B',.45,1.1)); hot=mat('hot',(0,0,0),1.,Emission_Color=(1,.62,.28,1),Emission_Strength=26.); r=random.Random(7); T1=D.cross(Vector((0,0,1))).normalized(); T2=D.cross(T1).normalized(); rk=molten('C',1.6,3.2)
        for k in range(240): a=r.uniform(0,6.283); w=.39+r.gauss(0,.035); p=(D*math.cos(w)+(T1*math.cos(a)+T2*math.sin(a))*math.sin(w))*r.uniform(9.9,10.4); sph(r.uniform(.12,.55),p,hot)
        for k in range(900): a=r.uniform(0,6.283); o=(T1*math.cos(a)+T2*math.sin(a)); di=(o+D*r.gauss(.25,.28)).normalized(); l=r.uniform(.3,1.)**2*17; p=D*9.3+o*3.9+di*l; sph(.05+.5*r.random()**6*(1-l/22),p,rk if r.random()<.5 else hot,(1,1,1))
        light(D*9.5+Vector((0,-6,2)),60000,(1,.55,.25),2.); sun((60,0,-70),2.4,(1,.92,.82),.01); world([(0,(0,0,0)),(1,(0,0,0))],1.,None,1.5); cam((-4,-46,5),(4.5,0,2.6),34); return
    if mode=='moon':    # the Moon leaving: a line of positions, Earth today
        m=mat('e',rough=.6); t=m.node_tree; a=tex(t,'earth_day_4096.jpg'); t.links.new(a.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); e=ball(3.,(-7.5,0,-.6),m); e.rotation_euler=(.3,.2,2.3); cm=mat('c',(1,1,1),1.); t=cm.node_tree; c=tex(t,'earth_clouds_1024.png'); t.links.new(c.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha']); c=ball(3.03,(-7.5,0,-.6),cm); c.rotation_euler=(.3,.2,2.3)
        mm=mat('mo',rough=1.); t=mm.node_tree; a=tex(t,'moon_1024.jpg'); t.links.new(a.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); q=ball(.82,(8.3,0,1.5),mm,128); q.rotation_euler=(0,0,1.7); dm=mat('d',(0,0,0),1.,Emission_Color=(.24,.80,.70,1),Emission_Strength=1.3)
        for k in range(46): u=k/45; sph(.022+.012*(k%5==0),(-4.2+u*11.4,0,-.05+u*1.35),dm)
        sun((62,0,-48),4.2,(1,.95,.88),.004); world([(0,(0,0,0)),(1,(0,0,0))],1.,None,1.6); cam((0,-30,1),(0,0,.4),50); return
def swamp(mode='log',hide=''):
    boot(); s=scene(bounces=4); bark=mat('lep',rough=.85); t=bark.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); v=N(t,'ShaderNodeTexVoronoi',Scale=5.,distance='MANHATTAN',feature='F1'); mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,1.5,.75); mp.inputs['Rotation'].default_value=(0,0,0); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],v.inputs['Vector']); r=ramp(t,v.outputs['Distance'],[(0,(.12,.10,.05)),(.55,(.035,.040,.018)),(.8,(.012,.014,.007))]); L(r.outputs[0],b.inputs['Base Color']); bp=N(t,'ShaderNodeBump',Strength=1.,Distance=.12); bp.invert=True; L(v.outputs['Distance'],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    wat=mat('wat',(.012,.018,.008),.035,Specular_IOR_Level=.7); mud=rock('mud',[(.3,(.018,.022,.009)),(.7,(.055,.055,.022))],1.,.9,.8,.08); lf=mat('fern',(.040,.105,.022),.55); lf2=mat('fern2',(.07,.12,.03),.6); r_=random.Random(8)
    g=lambda x,y:.55*fbm(x*.22,y*.22,6)-.30+.35*np.exp(-((x+.2)/3.2)**2-((y-6.4)/1.6)**2)
    terrain('g',-60,60,-3,120,700,g,mud); mesh('w',[(-300,-6,-.02),(300,-6,-.02),(300,400,-.02),(-300,400,-.02)],[(0,1,2,3)],wat,False)
    for i in range(120):   # scale trees: straight trunks, crown only at the top
        y=r_.uniform(9,110); x=r_.uniform(-.85,.85)*y+r_.uniform(-3,3); R=r_.uniform(.35,.75); h=r_.uniform(22,34)
        if abs(x)<2.2+y*.03: continue
        vv,f=loft([(x,y,-.8),(x+r_.uniform(-.1,.1),y,h*.33),(x+r_.uniform(-.2,.2),y,h*.66),(x+r_.uniform(-.4,.4),y,h)],[R*1.25,R*1.,R*.85,R*.6],18); mesh('tr',vv,f,bark)
    V=[];F=[]
    def frond(bx,by,bz,a,l,up=1.,ln=22,wd=.20):
        for j in range(ln):
            u=j/ln; c=np.array((bx+math.cos(a)*l*u*.9,by+math.sin(a)*l*u*.9,bz+l*up*(1.05*u-.85*u*u))); w=l*wd*math.sin(math.pi*min(1,u*.86+.14)); sd=np.array((-math.sin(a),math.cos(a),0)); q=np.array((math.cos(a),math.sin(a),.1))*l*.020
            for s_ in(-1,1): b_=len(V); V.extend([c-q,c+q,c+sd*s_*w+q*2.-np.array((0,0,w*.3))]); F.append((b_,b_+1,b_+2))
    for i in range(130):
        y=r_.uniform(2.2,40); x=r_.uniform(-.8,.8)*y; 
        if (abs(x)<2.8 and y<8.6): continue
        z=float(g(np.array([[x]]),np.array([[y]]))[0,0])
        if z<-.05: continue
        for k in range(r_.randint(6,11)): frond(x,y,z,r_.uniform(0,6.28),r_.uniform(.6,1.6))
    for sd in(-1,1):
        for k in range(8): frond(sd*1.9,1.6,.2,(math.pi if sd>0 else 0)+r_.uniform(-.8,.8),r_.uniform(.7,1.15),1.05)
    mesh('fr',V,F,lf,False)
    world([(0,(.05,.06,.03)),(.5,(.85,.82,.48)),(.56,(.62,.66,.42)),(.75,(.35,.42,.28)),(1,(.18,.26,.18))],.75,[((.2,1,.35),(1.6,1.35,.7),14)]); sun((52,0,158),3.4,(1,.92,.66),.02)
    if mode=='log':   # Arthropleura, about 2.6 m
        a1=mat('ar',rough=.42,Coat_Weight=.25); t=a1.node_tree; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=6.,Detail=9.); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs[0],[(.3,(.075,.034,.016)),(.7,(.20,.095,.042))]); L(r.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); bp=N(t,'ShaderNodeBump',Strength=.7,Distance=.02); L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']); lg=mat('lg',(.13,.055,.022),.5); NS=30; segs=[]; legs=[]
        def plate():
            V=[];F=[]; n1,n2=36,8
            for j in range(n2):
                v_=j/(n2-1)
                for i in range(n1): u=-1+2*i/(n1-1); x=u*.245; z=.115*(1-abs(u)**2.6)+.020-.012*(1-v_)+.012*math.cos(u*9)*(1-abs(u)); y=(v_-.5)*.115+.022*abs(u)**3; V.append((x,y,z))
            for j in range(n2-1):
                for i in range(n1-1): k=j*n1+i; F.append((k,k+1,k+n1+1,k+n1))
            o=mesh('pl',V,F,a1); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.012; q=o.modifiers.new('b','SUBSURF'); q.levels=q.render_levels=1; return o
        P0=plate()
        for k in range(NS):
            o=P0 if k==0 else P0.copy(); 
            if k: link(o)
            segs.append(o); 
            for sd in(-1,1): v,f=loft([(0,0,.02),(.075*sd,0,.045),(.12*sd,0,-.045)],[.014,.011,.004],8); q=mesh('lg',v,f,lg); legs.append((q,k,sd))
        hd=sph(.105,(0,0,0),a1,(1.35,1.,.62)); an=[tube([(.05*sd,-.08,.02),(.13*sd,-.20,.10),(.24*sd,-.27,.05)],.0065,lg) for sd in(-1,1)]; ey=[sph(.013,(0,0,0),mat('e',(.01,.01,.01),.05)) for _ in(0,1)]
        if hide:    # moss, bark and ferns: nothing that gives it away until it walks
            mb=rock('mossb',[(.32,(.045,.032,.018)),(.52,(.075,.052,.028)),(.62,(.050,.085,.022)),(.80,(.075,.13,.030))],5.,1.,.95,.05)
            for o in segs: o.data=o.data; o.data.materials.clear(); o.data.materials.append(mb)
            for q,_,_ in legs: q.hide_render=True
            for q in [hd]+an+ey: q.hide_render=True
        path=lambda d:Vector((-1.75+d*.985,6.55-.35*d*.5+.26*math.sin(d*1.9),0))
        fogify(26,(.62,.64,.40),4,.93); C=cam((.25,2.5,.62),(-.15,6.4,.42),30,5.6,3.8)
        def fr(t):
            sl=max(0,t-.6); base=.34*sl
            for k,o in enumerate(segs):
                d=base+k*.092; p=path(d); q=path(d+.04)-p; z=float(g(np.array([[p.x]]),np.array([[p.y]]))[0,0]); sc_=min(1,.62+.38*math.sin(math.pi*min(1,(k+2)/(NS+1)))**.6); o.location=(p.x,p.y,z+.03+.010*math.sin(k*.7-t*9)*(sl>0)); o.rotation_euler=(0,0,math.atan2(q.y,q.x)-math.pi/2); o.scale=(sc_,1,sc_)
            for q,k,sd in legs:
                o=segs[k]; q.location=o.location+Vector((math.cos(o.rotation_euler[2]),math.sin(o.rotation_euler[2]),0))*sd*.235*o.scale.x; q.rotation_euler=(.42*math.sin(k*.9-t*13+(sd>0)*.4)*(1 if sl>0 else .3),0,o.rotation_euler[2])
            d=base+NS*.092+.01; p=path(d); z=float(g(np.array([[p.x]]),np.array([[p.y]]))[0,0]); a=segs[-1].rotation_euler[2]; hd.location=(p.x,p.y,z+.085); hd.rotation_euler=(0,0,a)
            for i,q in enumerate(an): q.location=hd.location; q.rotation_euler=(.18*math.sin(t*6+i),0,a+math.pi+.12*math.sin(t*4+i*2))
            for i,q in enumerate(ey): sd=(-1,1)[i]; q.location=hd.location+Vector((math.cos(a),math.sin(a),0))*sd*.085+Vector((-math.sin(a),math.cos(a),0))*.07+Vector((0,0,.035))
            C.location=(.25-.05*t,2.5+.12*t,.62)
        if hide:
            fr(0.); bpy.context.view_layer.update(); V2=[];F2=[]; rr=random.Random(3)
            c0=segs[0].location.copy(); c1=segs[-1].location.copy(); ax=(c1-c0).normalized()
            P2=[c0-ax*.45,c0-ax*.10]+[segs[k].location+Vector((0,0,.03)) for k in range(0,NS,3)]+[c1+ax*.12,c1+ax*.42]     # one rough trunk lying where it rests
            vv,ff=loft([tuple(p+Vector((0,0,.035))) for p in P2],[.10]+[.155]*(len(P2)-2)+[.11],26); vv=[(a+.018*math.sin(b*31+c*17),b,c+.016*math.sin(a*37)+.012*math.sin(a*83+b*21)) for a,b,c in vv]; mesh('trunk',vv,ff,mb)
            for o in segs: o.hide_render=True
            for sx,u,l in((-.05,.25,.32),(.04,.62,.22),(.0,.86,.28)): p=c0.lerp(c1,u); vv,ff=loft([tuple(p),tuple(p+Vector((sx,-.05,l*.6))),tuple(p+Vector((sx*3,-.10,l)))],[.030,.022,.012],10); mesh('stub',vv,ff,mb)
            for k in range(26):
                p=c0.lerp(c1,rr.uniform(-.05,1.05))+Vector((rr.uniform(-.1,.1),-rr.uniform(.10,.35),0)); z=float(g(np.array([[p.x]]),np.array([[p.y]]))[0,0]); 
                for q in range(5):
                    a=rr.uniform(0,6.28); l=rr.uniform(.12,.30)
                    for j_ in range(12):
                        u=j_/12; c=np.array((p.x+math.cos(a)*l*u*.9,p.y+math.sin(a)*l*u*.9,z+l*(1.05*u-.85*u*u))); w=l*.2*math.sin(math.pi*min(1,u*.86+.14)); sd_=np.array((-math.sin(a),math.cos(a),0)); q_=np.array((math.cos(a),math.sin(a),.1))*l*.02
                        for s_ in(-1,1): b_=len(V2); V2.extend([c-q_,c+q_,c+sd_*s_*w+q_*2.-np.array((0,0,w*.3))]); F2.append((b_,b_+1,b_+2))
            mesh('fr2',V2,F2,lf2,False)
        return fr
    # griffinfly on your forearm, first person
    A=person(lambda a:(limb(a,'L',8,72,16),rot(a,'lowerarm01.L','z',-16),rot(a,'wrist.L','x',12)),seed=77,skin=(.58,.36,.26),sub=2); A.location=(-.34,.10,.05); A.rotation_euler[2]=math.pi
    import bmesh
    for o in A.children:
        if o.name.startswith('body'):
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not(v.co.x>.11 and v.co.y<-.13 and v.co.z>.9)],context='VERTS'); bm.to_mesh(o.data); bm.free(); vs=np.array([o.matrix_world@v.co for v in o.data.vertices]) if len(o.data.vertices) else None
        else: o.location=(0,-90,0)
    bpy.context.view_layer.update(); vs=np.array([A.matrix_world@v.co for o in A.children if o.name.startswith('body') for v in o.data.vertices]); print('ARM',vs.min(0),vs.max(0)); ym=np.quantile(vs[:,1],.22); sel=vs[np.abs(vs[:,1]-ym)<.03]; P=Vector((sel[:,0].mean(),ym,sel[:,2].max()))
    bd=mat('bd',(.16,.045,.018),.25,Coat_Weight=.8); bk=mat('bk',(.02,.03,.025),.2,Coat_Weight=1.); ey=mat('ey',(.02,.16,.12),.06,Coat_Weight=1.); wg=mat('wg',(.75,.80,.62),.12); wg.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.26; vn_=mat('vn',(.045,.03,.015),.5)
    G=link(bpy.data.objects.new('fly',None)); G.location=P+Vector((0,0,.035)); G.rotation_euler=(.10,0,.35); parts=[]
    v,f=loft([(0,.085,.012),(0,.04,.018),(0,-.01,.016),(0,-.035,.012)],[(.018,.020),(.027,.030),(.022,.024),(.010,.010)],20); parts.append(mesh('th',v,f,bk)); v,f=loft([(0,-.03,.012),(0,-.10,.014),(0,-.20,.008),(0,-.31,-.004),(0,-.335,-.007)],[(.010,.010),(.0125,.012),(.010,.0095),(.0085,.008),(.003,.003)],16); parts.append(mesh('ab',v,f,bd))
    for k in range(8): bpy.ops.mesh.primitive_torus_add(major_radius=.0112-.0003*k,minor_radius=.0012,location=(0,-.06-.034*k,.013-.0025*k),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(bk); parts.append(o)
    parts.append(sph(.016,(0,.105,.012),bk,(1.2,.8,1.))); [parts.append(sph(.0155,(.013*sd,.110,.018),ey,(.95,1.,1.15))) for sd in(-1,1)]
    for sd in(-1,1):
        for k in range(3): parts.append(tube([(.012*sd,.075-.026*k,.0),(.050*sd,.095-.045*k,.012),(.052*sd,.105-.062*k,-.034)],.0022,bk))
    W=[]
    for sd in(-1,1):
        for q,(y,sw,L_) in enumerate(((.048,.10,.345),(.022,-.20,.325))):
            V=[];F=[]; n=30
            for i in range(n):
                u=i/(n-1); w1=.020*math.sin(math.pi*min(1,.12+u*.93))**.5; w2=(.060 if q else .046)*math.sin(math.pi*min(1,.10+u*.90))**.62; V+=[(sd*u*L_,w1,.012*math.sin(u*3)),(sd*u*L_,-w2,.012*math.sin(u*3)-.004)]
            for i in range(n-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
            o=mesh('wing',V,F,wg); vv=[]
            tube_=[tube([V[2*i] for i in range(n)],.0013,vn_,'POLY'),tube([V[2*i+1] for i in range(n)],.0006,vn_,'POLY'),tube([tuple(np.array(V[2*i])*.62+np.array(V[2*i+1])*.38) for i in range(n)],.0008,vn_,'POLY'),tube([tuple(np.array(V[2*i])*.3+np.array(V[2*i+1])*.7) for i in range(2,n)],.0006,vn_,'POLY')]+[tube([V[2*i],V[2*i+1]],.00035,vn_,'POLY') for i in range(2,n-1)]
            for z in tube_: z.parent=o
            o.location=(.012*sd,y,.032); o.rotation_euler=(0,-.10*sd,sd*sw); o.parent=G; W.append((o,sd,q,sw))
    for o in parts: o.parent=G
    fogify(20,(.62,.64,.40),3.5,.93); CP=P+Vector((.26,-.50,.27)); C=cam(tuple(CP),tuple(P+Vector((0,.05,.045))),30,4.5,(P-CP).length)
    def fr(t):
        for o,sd,q,sw in W: ld=max(0,1-t/.9); a=.20*math.sin(t*2.6+q*.45)+.30*ld*ld*math.sin(t*9.+q*.5); o.rotation_euler=(0,-sd*(.13+a),sd*sw)
        dn=max(0,1-t/.9)**2; G.location=P+Vector((.25*dn,.10*dn,.035+.30*dn)); G.rotation_euler=(.10-.3*dn,.0,.35+.05*math.sin(t*3)); C.location=CP+Vector((.004*math.sin(t*7),0,.004*math.sin(t*9)))
    return fr
def icefield(mode='wide'):
    boot(); s=scene(bounces=5); ice=mat('ice',rough=.18,Specular_IOR_Level=.6); t=ice.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); I=lambda f,nc=True:(lambda i:(setattr(i,'image',bpy.data.images.load(TX+'ambientcg/'+f)),setattr(i.image.colorspace_settings,'name','Non-Color' if nc else 'sRGB'),i)[2])(N(t,'ShaderNodeTexImage')); mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.16,)*3 if mode=='wide' else (.5,)*3; L(tc.outputs['Object'],mp.inputs[0]); c=I('Ice002_1K-JPG_Color.jpg',False); L(mp.outputs[0],c.inputs[0]); ro=I('Ice002_1K-JPG_Roughness.jpg'); L(mp.outputs[0],ro.inputs[0]); n=N(t,'ShaderNodeTexNoise',Scale=.09,Detail=9.); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs[0],[(.46,(0,0,0)),(.60,(1,1,1))]); mx=N(t,'ShaderNodeMix',data_type='RGBA'); L(r.outputs[0],mx.inputs['Factor']); L(c.outputs[0],mx.inputs['A']); mx.inputs['B'].default_value=(.84,.88,.93,1); L(mx.outputs['Result'],b.inputs['Base Color']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.08; mr.inputs['To Max'].default_value=.7; L(r.outputs[0],mr.inputs['Value']); L(mr.outputs[0],b.inputs['Roughness'])
    if mode=='wide':
        terrain('g',-160,160,-5,330,900,lambda x,y:.5*fbm(x*.05,y*.05,6)+.10*fbm(x*.6,y*.6,5)-.4+3.2*np.maximum(0,fbm(x*.11,y*.11,6,True)-.62)*np.clip(y/12,0,1),ice); mesh('f',[(-5000,320,-.3),(5000,320,-.3),(5000,9000,-.3),(-5000,9000,-.3)],[(0,1,2,3)],ice,False); berg=mat('berg',(.42,.66,.80),.25,Subsurface_Weight=.5,Subsurface_Scale=.6); random.seed(5)
        for i in range(34):
            y=random.uniform(26,240); x=random.uniform(-.8,.8)*y; 
            if abs(x)<4+y*.08: continue
            h=random.uniform(1.5,8)*(1+y/140); n=9; V=[(x+math.cos(2*math.pi*k/n)*h*random.uniform(.5,.9),y+math.sin(2*math.pi*k/n)*h*random.uniform(.5,.9),-.6) for k in range(n)]+[(x+math.cos(2*math.pi*k/n+.2)*h*random.uniform(.2,.5),y+math.sin(2*math.pi*k/n+.2)*h*random.uniform(.2,.5),h*random.uniform(.45,.75)) for k in range(n)]+[(x+random.uniform(-.2,.2)*h,y,h)]; F=[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[(n+k,n+(k+1)%n,2*n) for k in range(n)]; mesh('bg',V,F,berg,False)
        world([(0,(.35,.45,.6)),(.5,(.80,.86,.92)),(.54,(.52,.68,.84)),(.66,(.17,.33,.60)),(1,(.03,.10,.30))],.8,[((.28,1,.17),(2.6,2.4,2.1),500),((.28,1,.17),(.5,.55,.6),18)]); sun((79,0,164),3.6,(1,.93,.84),.008); fogify(260,(.70,.80,.90),12,.85); cam((0,-1,1.65),(2.,40,4.2),25); return
    # inside a crack: blue walls, a meltwater pool, a living cell
    wl=mat('wl',(.18,.50,.68),.22,Subsurface_Weight=1.,Subsurface_Scale=.35,Coat_Weight=.6); t=wl.node_tree; wl.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.25,.7,1.); tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=3.,Detail=9.); t.links.new(tc.outputs['Object'],n.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.6,Distance=.08); t.links.new(n.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    if mode=='crack':
        for sd in(-1,1):
            Y,Z=np.meshgrid(np.linspace(-2,14,260),np.linspace(-1.2,7,200)); X=sd*(.62+.20*Z*.5+.75*fbm(Y*.45+sd*7,Z*.45,7,True)-.25+.05*np.maximum(0,Y-8)*-6*np.clip((Y-8)/6,0,1)); V=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(Y.size).reshape(Y.shape); mesh('w',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist(),wl)
        w=mat('w',(.008,.05,.07),.02,Specular_IOR_Level=.8); mesh('p',[(-4,-3,-.35),(4,-3,-.35),(4,15,-.35),(-4,15,-.35)],[(0,1,2,3)],w,False); world([(0,(.0,.02,.05)),(.5,(.15,.35,.5)),(.8,(.7,.88,1)),(1,(1.2,1.25,1.3))],1.); light((0,4,8.5),1500,(.85,.95,1),1.5,(0,4,0),'AREA'); gl_=light((0,3.4,-.1),30,(.25,.95,.80),.25); gl_.visible_camera=False; gl_.visible_glossy=False; fogify(12,(.12,.36,.50),3,.9); cam((.05,-1.3,.75),(0,4.6,.55),26); return
    s.cycles.transmission_bounces=6; r=random.Random(5); shell=mat('sh',(.55,.95,.80),.05,Transmission_Weight=.92,IOR=1.12,Coat_Weight=1.); nu=mat('nu',(.05,.35,.22),.4,Emission_Color=(.10,.75,.42,1),Emission_Strength=.8); gd=mat('gd',(.6,.5,.1),.4,Emission_Color=(.9,.62,.12,1),Emission_Strength=.9); bub=mat('bu',(.8,.95,1),.02,Transmission_Weight=1.,IOR=1.1)
    for (x,y,z,R) in((0,2.2,0,.62),(1.75,4.6,.65,.52),(-1.95,5.2,-.45,.55),(-1.2,7.4,1.1,.5),(2.6,8,-1.,.6)):
        o=sph(R,(x,y,z),shell,(1.1,1,.96)); sph(R*.36,(x-.10*R,y,z+.06*R),nu); 
        for k in range(26): a,b_=r.uniform(0,6.28),r.uniform(-1,1); q=R*r.uniform(.5,.86); c=math.sqrt(1-b_*b_); sph(R*r.uniform(.035,.085),(x+math.cos(a)*c*q,y+math.sin(a)*c*q,z+b_*q),gd if k%3 else nu)
        tube([(x+R*1.05,y,z),(x+R*1.6,y-.05,z+R*.28),(x+R*2.1,y,z-R*.22),(x+R*2.7,y-.05,z+R*.12)],R*.022,nu)
    for k in range(140): y=r.uniform(1.,10); sph(r.uniform(.008,.05),(r.uniform(-.7,.7)*y,y,r.uniform(-.4,.4)*y),bub)
    world([(0,(.004,.03,.05)),(.5,(.02,.13,.19)),(1,(.10,.42,.55))],.9); light((-1.5,2.8,3.2),190,(.75,.95,1),1.2,(0,2.2,0),'AREA'); light((1.6,3.6,-1.6),60,(.2,1,.7),.6,(0,2.2,0),'AREA'); light((0,-.6,.6),9,(.9,1,1),.5,(0,2.2,0),'AREA'); fogify(6,(.015,.11,.16),2,.93); cam((0,-.75,.05),(.12,2.2,.0),30,2.8,2.4)
def roof():
    boot(); s=scene(bounces=4); rf=rock('rf',[(.3,(.018,.016,.018)),(.7,(.055,.05,.052))],3.,.6,.85,.02); wl=mat('wl',(.16,.17,.19),.8); al=mat('al',(.55,.57,.60),.28,Metallic=1.); br=rock('br',[(.3,(.07,.03,.022)),(.7,(.15,.07,.05))],5,.5,.9,.02); random.seed(3)
    for sd in(-1,1):
        for i in range(17):
            for j in range(26): u=i*.24; x=sd*(.0+u*.86); z=-u*.52; o=box((x,1.2+j*.42+(i%2)*.2,z+.02),(.30,.40,.022),rf,0); o.rotation_euler[1]=sd*.545
    box((0,6.6,-2.6),(6.4,10.6,3.),wl); box((1.45,4.2,.15),(.62,.62,1.5),br); mast=tube([(0,3.4,-.1),(0,3.4,2.35)],.024,al,'POLY'); tube([(-1.05,3.4,2.25),(1.15,3.4,2.25)],.016,al,'POLY')
    for k,(x,l) in enumerate(((-1.0,.72),(-.68,.64),(-.36,.56),(-.05,.50),(.25,.45),(.54,.41),(.82,.37),(1.10,.33))): tube([(x,3.4-l,2.25),(x,3.4+l,2.25)],.009,al,'POLY')
    tube([(.02,3.42,2.2),(.10,3.44,1.),(.35,3.5,.0),(.9,3.6,-.5)],.007,mat('cb',(.02,.02,.02),.6)); wn=mat('wn',(0,0,0),1.,Emission_Color=(1,.62,.28,1),Emission_Strength=1.6); hs=rock('hs',[(.3,(.012,.014,.02)),(.7,(.03,.035,.045))],.2,.2,.9,.1)
    for i in range(70):
        y=random.uniform(26,150); x=random.uniform(-1.,1.)*y; z=-7-y*.03; w=random.uniform(6,9); box((x,y,z),(w,7,5),hs); mesh('r',[(x-w/2-.4,y-3.9,z+2.4),(x+w/2+.4,y-3.9,z+2.4),(x+w/2+.4,y,z+5.2),(x-w/2-.4,y,z+5.2)],[(0,1,2,3)],hs,False); 
        for q in range(2):
            if random.random()<.55: box((x-w*.25+q*w*.5,y-3.55,z+.6),(1.,.1,1.2),wn)
    world([(0,(.01,.012,.02)),(.5,(.12,.14,.24)),(.55,(.06,.08,.17)),(.70,(.018,.03,.08)),(1,(.005,.010,.035))],1.,[((-.55,1,.55),(.30,.38,.55),200)],1.9); light((-30,30,30),14000,(.55,.70,1),4.); light((2.2,-1,2.5),16,(1,.68,.42),.6,(0,3.4,1.2),'AREA'); fogify(95,(.075,.095,.17),12,.85,('wn',)); cam((-.9,-.9,.42),(.25,4.6,1.75),27,8.,4.6)
def chest(xr='0'):
    """hand on the chest, then the hydrogen inside"""
    boot(); s=scene(bounces=5); 
    if xr=='0':
        def knit():      # a plain fine-knit sweater: the wide folds of the cloth material read as stains this close
            for m in bpy.data.materials:
                if not m.name.startswith('cl'): continue
                for n in m.node_tree.nodes:
                    if n.type=='TEX_WAVE': n.inputs['Scale'].default_value=62.; n.inputs['Distortion'].default_value=.6
                    if n.type=='VALTORGB': n.color_ramp.elements[0].color=(.115,.15,.23,1); n.color_ramp.elements[1].color=(.17,.22,.335,1)
                    if n.type=='BUMP': n.inputs['Strength'].default_value*=.45
        P=person(lambda a:(limb(a,'L',30,6,6),limb(a,'R',30,29,40),rot(a,'lowerarm01.R','z',80)),top=(.16,.21,.32),pants=(.05,.06,.09),seed=12,skin=(.60,.38,.28),hair=(.03,.02,.015),sub=2,sleeve=.95); knit(); H_=max(max(q[2] for q in o.bound_box) for o in P.children); box((0,1.5,1.4),(6,.1,4),mat('wl',(.07,.09,.13),.9)); light((-1.2,-1.2,H_-.1),16,(.62,.78,1),.5,(0,0,H_-.4),'AREA'); light((1.1,-.3,H_+.1),10,(1,.60,.32),.3,(0,0,H_-.4),'AREA'); world([(0,(.01,.012,.02)),(1,(.03,.04,.07))],1.); cam((.16,-1.18,H_-.32),(-.01,0,H_-.42),52,3.2,1.05); return
    r=random.Random(6); em=lambda n,c,e:mat(n,(0,0,0),1.,Emission_Color=(*c,1),Emission_Strength=e); pr=em('p',(1,.72,.36),7.); el=em('e',(.45,.95,.88),5.); sh=mat('sh',(.9,.75,.5),.05,Transmission_Weight=1.,IOR=1.04); A=sph(.05,(0,-60,0),pr); B=sph(.017,(0,-60,0),el); C_=sph(.30,(0,-60,0),sh)
    for k in range(560):
        y=r.uniform(1.2,24); x=r.uniform(-.8,.8)*y; z=r.uniform(-.46,.46)*y; a=r.uniform(0,6.28); b=r.uniform(-1,1); c=math.sqrt(1-b*b)
        o=A.copy(); link(o); o.location=(x,y,z); o=B.copy(); link(o); o.location=(x+.28*math.cos(a)*c,y+.28*math.sin(a)*c,z+.28*b)
        if y<9: o=C_.copy(); link(o); o.location=(x,y,z)
    world([(0,(.012,.010,.018)),(.5,(.035,.028,.035)),(1,(.012,.012,.03))],1.); light((-2,1,3),60,(1,.7,.4),1.); fogify(11,(.045,.032,.034),3,.92,()); cam((0,-1.2,0),(0,6,0),30,2.,3.6)

def bones():
    """an excavated Neanderthal burial: long low skull with brow ridge, ribs, arm bone that ends early"""
    boot(); s=scene(bounces=4); so=rock('so',[(.3,(.055,.038,.024)),(.7,(.17,.125,.082))],9,1.,.95,.015); bn=rock('bn',[(.3,(.30,.21,.12)),(.7,(.60,.48,.32))],13,.5,.6,.004); dk=mat('dk',(.012,.008,.005),.95)
    terrain('g',-1.6,1.6,-1.,2.2,800,lambda x,y:.05*fbm(x*4,y*4,7)+.012*fbm(x*24,y*24,5)-.07*np.exp(-((x-.1)**2/.55+(y-.45)**2/.22))+.10*np.clip((np.abs(x)-.95)/.2,0,1),so)
    # skull on its side, facing the camera (faces -Y)
    P=[loft([(0,.135,.0),(0,.10,.012),(0,.03,.028),(0,-.045,.026),(0,-.085,.012)],[(.030,.030),(.062,.055),(.074,.066),(.064,.058),(.046,.040)],28),loft([(-.056,-.082,.024),(0,-.100,.030),(.056,-.082,.024)],[(.012,.011),(.014,.013),(.012,.011)],14),loft([(0,-.075,.0),(0,-.095,-.030),(0,-.098,-.062)],[(.040,.030),(.036,.026),(.027,.018)],20)]
    for sd in(-1,1): P.append(loft([(.030*sd,-.082,-.022),(.056*sd,-.055,-.020),(.066*sd,.0,-.018)],[(.012,.012),(.008,.009),(.007,.008)],12))
    P.append(loft([(-.052,.0,-.055),(-.046,-.050,-.092),(0,-.092,-.100),(.046,-.050,-.092),(.052,.0,-.055)],[(.009,.017),(.010,.014),(.013,.014),(.010,.014),(.009,.017)],14)); k=fuse(P,'skull',bn,.0035,5)
    def hole(loc,sc_): o=sph(.017,loc,dk,sc_); q=k.modifiers.new('b','BOOLEAN'); q.object=o; q.operation='DIFFERENCE'; q.solver='EXACT'; o.hide_render=True; return o
    H=[hole((.027*sd,-.098,.004),(1.12,1.5,.98)) for sd in(-1,1)]+[hole((0,-.108,-.024),(.62,1.1,1.05))]
    r=random.Random(2); T=[]
    for z,j in((-.066,0),(-.080,1)):
        for i in range(12): a=(i-5.5)*.115; T.append(sph(.0052,(math.sin(a)*.036*1.15,-.110+.030*(1-math.cos(a*1.7)),z),mat('t',(.62,.52,.36),.35),(.8,.7,1.25)))
    e=link(bpy.data.objects.new('sk',None))
    for o in [k]+H+T: o.parent=e
    e.location=(-.40,.30,.035); e.rotation_euler=(-.62,.30,.42)
    for i in range(10):   # rib cage pressed flat
        y=.62-.0; x=-.14+i*.047
        for sd in(-1,1): v,f=loft([(x,.46+.02*sd,.012),(x+.02,.46+.10*sd,.040-.001*i),(x+.045,.46+.155*sd,.020),(x+.075,.46+.13*sd,-.012)],[.0055,.006,.006,.0045],10); mesh('r',v,f,bn)
    for i in range(15): sph(.0125,(-.20+i*.040,.46,.004+.004*math.sin(i)),bn,(.85,1.25,.9))
    B=lambda a,b,w:(lambda q:mesh('b',*q,bn))(loft([a,tuple(np.array(a)*.88+np.array(b)*.12),tuple((np.array(a)+np.array(b))/2),tuple(np.array(a)*.12+np.array(b)*.88),b],[w*1.7,w*1.05,w*.85,w*1.05,w*1.6],14))
    B((-.15,.64,.008),(.16,.74,.004),.0105); B((.18,.745,.004),(.38,.66,.002),.0075); B((.18,.765,.004),(.39,.69,.002),.007); v,f=loft([(-.15,.27,.012),(-.06,.20,.012),(.045,.155,.010),(.075,.143,.009)],[(.018,.017),(.0105,.0105),(.0085,.0085),(.0035,.004)],14); mesh('stump',v,f,bn)
    B((.46,.50,.005),(.86,.56,.0),.0145); B((.46,.42,.005),(.85,.34,.0),.0145); sph(.06,(.42,.46,.0),bn,(.7,1.35,.45))
    wd=mat('wd',(.30,.16,.07),.5); tube([(-.02,-.10,.16),(-.12,.04,.075)],.0085,wd,'POLY'); br=mat('br',(.45,.36,.22),.9)
    for i in range(60): a=r.uniform(0,6.28); q=r.uniform(0,.011); tube([(-.12+math.cos(a)*q,.04+math.sin(a)*q,.077),(-.158+math.cos(a)*q*1.5,.085+math.sin(a)*q*1.6,.036)],.0007,br,'POLY')
    world([(0,(.1,.09,.08)),(1,(.25,.30,.40))],.5); light((-1.3,1.2,.9),32,(1,.82,.60),.15,(0,.45,0),'AREA'); light((1.2,-.6,.9),7,(.6,.75,1),.4,(0,.45,0),'AREA'); cam((-.22,-.52,.42),(-.12,.36,.0),40,4.5,.98)

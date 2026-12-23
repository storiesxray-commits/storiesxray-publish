from people import fist
"""Arctic, White Sands, the cave, the last day"""
from creature import *
from s2 import tube,cyl,sph
def fur(name,a,b,sc=1.): 
    m=mat(name,rough=.95,Sheen_Weight=.5); t=m.node_tree; L=t.links.new; bs=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9*sc,9*sc,.9*sc); L(tc.outputs['Object'],mp.inputs[0]); n=N(t,'ShaderNodeTexNoise',Scale=3.,Detail=9.,Roughness=.7); L(mp.outputs[0],n.inputs[0]); r=ramp(t,n.outputs[0],[(.32,a),(.68,b)]); L(r.outputs[0],bs.inputs['Base Color']); bp=N(t,'ShaderNodeBump',Strength=1.,Distance=.10/sc); L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal']); return m
def hairs(o,m,n,ln,rad,seed=0,droop=.9,zmin=0):
    """long guard hairs as curves on a mesh"""
    r=random.Random(seed); me=o.data; me.calc_loop_triangles(); tr=me.loop_triangles; ar=np.array([t.area for t in tr]); cum=np.cumsum(ar); cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=0
    for _ in range(n):
        t=tr[int(np.searchsorted(cum,r.random()*cum[-1]))]; a,b=r.random(),r.random(); 
        if a+b>1: a,b=1-a,1-b
        v=[me.vertices[i].co for i in t.vertices]; p=v[0]+(v[1]-v[0])*a+(v[2]-v[0])*b
        if p.z<zmin: continue
        nm=t.normal; l=ln*r.uniform(.5,1.2)*(1.35 if nm.z<.1 else .8); s=cu.splines.new('POLY'); s.points.add(3); d=Vector((r.gauss(0,.25),r.gauss(0,.25),0)); q=p.copy()
        for k in range(4): s.points[k].co=(*q,1); s.points[k].radius=(1,.9,.7,.15)[k]; q=q+(nm*(1-droop*k/3)*.55+Vector((0,0,-1))*droop*(.35+.5*k/3)+d*.5+Vector((-.18,0,0)))*l/3
    cu.materials.append(m); h=link(bpy.data.objects.new('hair',cu)); h.parent=o; return h
def mammoth(ph=0.,mt=None,hm=None,hair=9000,vox=.045,s_=1.,trunk=0.):
    """woolly mammoth, about 3 m at the shoulder, faces +X"""
    P=[loft([(-1.75,0,1.75),(-1.35,0,1.95),(-.55,0,2.0),(.35,0,2.15),(1.0,0,2.25),(1.45,0,2.35)],[(.28,.45),(.62,.85),(.78,1.0),(.80,1.10),(.62,.88),(.42,.5)])]
    P.append(loft([(1.15,0,2.55),(1.55,0,2.75),(1.95,0,2.55),(2.15,0,2.2)],[(.36,.45),(.44,.60),(.36,.48),(.22,.25)])); P.append(loft([(1.5,0,2.95),(1.58,0,3.28)],[(.34,.34),(.14,.10)]))
    w=.10*math.sin(ph+trunk); P.append(loft([(2.08,0,2.3),(2.38,0,1.85),(2.45+w,0,1.25),(2.36+w*1.6,0,.75),(2.55+w*2,0,.42),(2.78+w*2,0,.46)],[(.22,.24),(.17,.18),(.13,.13),(.10,.10),(.075,.075),(.045,.045)]))
    P.append(loft([(-1.7,0,1.9),(-1.95,.02,1.6),(-2.0,.03,1.05)],[(.12,.12),(.07,.07),(.05,.05)]))
    for k,(x,sd) in enumerate(((.95,1),(.95,-1),(-1.15,1),(-1.15,-1))):
        q=ph+(0,math.pi,math.pi*1.5,math.pi*.5)[k]; f=.30*math.sin(q); l=max(0,math.cos(q))*.16; y=.42*sd; P.append(loft([(x,y,1.75),(x+f*.4,y,1.05+l*.4),(x+f*.9,y,.42+l),(x+f*1.05,y,.10+l),(x+f*1.05+.02,y,.03+l)],[(.36,.42),(.25,.27),(.20,.21),(.23,.24),(.22,.23)]))
    mt=mt or fur('mam',(.055,.026,.012),(.20,.10,.05),.8); o=fuse(P,'mammoth',mt,vox); iv=mat('ivory',(.72,.62,.44),.35)
    for sd in(-1,1):
        v,f=loft([(1.95,.24*sd,2.05),(2.3,.42*sd,1.55),(2.85,.62*sd,1.22),(3.35,.58*sd,1.35),(3.6,.34*sd,1.78),(3.55,.10*sd,2.1)],[.115,.11,.095,.075,.05,.012],16); t=mesh('tusk',v,f,iv); t.parent=o
        v,f=loft([(1.42,.42*sd,2.72),(1.38,.60*sd,2.62),(1.36,.66*sd,2.42)],[(.05,.12),(.05,.14),(.02,.05)],14); t=mesh('ear',v,f,mt); t.parent=o
        t=sph(.036,(1.93,.335*sd,2.62),mat('eye',(.02,.01,.005),.05)); t.parent=o
    if hair: hairs(o,hm or mat('hr',(.10,.048,.022),.8),hair,.42,.0075,1,1.,.45)
    return o
def arctic():
    boot(); s=scene(bounces=3); snow=mat('snow',(.78,.82,.88),.6,Subsurface_Weight=.3,Subsurface_Scale=.05); t=snow.node_tree; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=6.,Detail=9.); t.links.new(tc.outputs['Object'],n.inputs[0]); b=N(t,'ShaderNodeBump',Strength=.35,Distance=.08); t.links.new(n.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    g=lambda x,y:.9*fbm(x*.03,y*.03,5)+.10*fbm(x*.5,y*.5,4)-.4+np.clip((y-130)/160,0,1)**1.4*62*fbm(x*.008+3,y*.008,7,True)
    terrain('g',-260,260,-5,520,800,g,snow); gz=lambda x,y:float(g(np.array([[x]]),np.array([[y]]))[0,0]); NP=22; mt=fur('mam',(.050,.024,.012),(.19,.095,.048),.8); hm=mat('hr',(.095,.045,.021),.85)
    A=[mammoth(2*math.pi*k/NP,mt,hm,5200,.06) for k in range(NP)]
    for q in A: q.location=(0,-700,0)
    W=[]
    def dup(o,loc,rz,sc):
        k=o.copy(); link(k); k.location=loc; k.rotation_euler[2]=rz; k.scale=(sc,)*3
        for c in o.children: d=c.copy(); link(d); d.parent=k
        return k
    random.seed(4)
    for x,y,rz,sc in((-5.4,11.5,.05,1.05),(3.2,19,.15,.95),(-1.8,18.5,.1,.52),(-15,27,.1,1.),(12,33,.12,1.),(-7,42,.1,.9),(22,52,.1,1.),(3,60,.1,1.)): W.append((dup(A[0],(x,y,0),rz,sc),x,y,rz,sc,random.randrange(NP)))
    gm=mat('gr',(.35,.27,.14),.9); V=[];F=[]
    for i in range(1500):
        x,y=random.uniform(-14,14),random.uniform(1.5,20); z=gz(x,y); h=random.uniform(.10,.34); a=random.uniform(0,6.28); q=random.uniform(.02,.14); b_=len(V); V+=[(x-.004,y,z),(x+.004,y,z),(x+math.cos(a)*q,y+math.sin(a)*q,z+h)]; F.append((b_,b_+1,b_+2))
    mesh('gr',V,F,gm,False)
    world([(0,(.4,.45,.55)),(.5,(1.0,.72,.50)),(.54,(.72,.68,.70)),(.66,(.28,.42,.62)),(1,(.07,.17,.38))],.8,[((.45,1,.09),(3.0,1.6,.7),120)]); sun((83,0,156),4.2,(1,.72,.46),.012); fogify(95,(.80,.64,.55),9,.93); C=cam((.2,-.6,1.35),(.3,20,3.0),31)
    def fr(t):
        for e,x,y,rz,sc,p in W:
            k=(p+int(round(t*12)))%NP; e.data=A[k].data; x2=x+math.cos(rz)*.95*t*sc; y2=y+math.sin(rz)*.95*t*sc; e.location=(x2,y2,gz(x2,y2)-.03)
            for c,q in zip(e.children,A[k].children): c.data=q.data; c.matrix_local=q.matrix_local
        C.location=(.2+.35*t,-.6+.35*t,1.35+.05*t); C.rotation_euler=(Vector((.3+.25*t,20,3.))-C.location).to_track_quat('-Z','Y').to_euler()
    return fr
# ---------------- White Sands
def playa():
    m=mat('mud',rough=.32); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=.5,Detail=9.); L(tc.outputs['Object'],n.inputs[0]); r=ramp(t,n.outputs[0],[(.35,(.13,.095,.075)),(.65,(.30,.235,.19))]); L(r.outputs[0],b.inputs['Base Color']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.4; mr.inputs['From Max'].default_value=.6; mr.inputs['To Min'].default_value=.24; mr.inputs['To Max'].default_value=.62; L(n.outputs[0],mr.inputs['Value']); L(mr.outputs[0],b.inputs['Roughness']); n2=N(t,'ShaderNodeTexNoise',Scale=16.,Detail=8.); L(tc.outputs['Object'],n2.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.28,Distance=.03); L(n2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def stamp(Z,X,Y,x,y,rz,ln,dp,adult=True):
    """press a bare foot into the height field"""
    c,s_=math.cos(rz),math.sin(rz); w=(np.abs(X-x)<ln)&(np.abs(Y-y)<ln)
    if not w.any(): return
    u=((X[w]-x)*c+(Y[w]-y)*s_)/ln; v=(-(X[w]-x)*s_+(Y[w]-y)*c)/ln; e=lambda cu,cv,a,b:np.exp(-(((u-cu)/a)**2+((v-cv)/b)**2)**1.6); f=np.maximum.reduce([e(0,-.32,.155,.18),.72*e(.055,-.05,.12,.24),e(.0,.16,.20,.17),e(-.115,.40,.075,.085),.9*e(-.015,.435,.05,.06),.85*e(.065,.415,.045,.055),.8*e(.13,.38,.042,.05),.75*e(.185,.33,.038,.045)]); rim=e(0,.0,.36,.62)-np.clip(f*1.2,0,1); Z[w]+=-dp*f+dp*.22*np.clip(rim,0,1)
def tracks(mode='pair'):
    boot(); s=scene(bounces=3); m=playa(); n=1500; big=mode in('pair','slip','ghost'); x0,x1,y0,y1=(-1.6,1.6,-.4,4.4); g=np.linspace; X,Y=np.meshgrid(g(x0,x1,n),g(y0,y1,int(n*1.5))); Z=.010*fbm(X*1.6,Y*1.6,6)+.0025*fbm(X*22,Y*22,4)
    for k in range(9):
        y=-.1+k*.56; sd=1 if k%2 else -1; stamp(Z,X,Y,-.12+sd*.09+.02*math.sin(k),y,(.10 if sd>0 else -.10),.245,.030)
        if mode=='slip' and k in(3,4): [stamp(Z,X,Y,-.12+sd*.09,y-.03*j,(.10*sd),.245,.010) for j in range(7)]
    if mode in('pair','slip'):
        for k in range(3): sd=1 if k%2 else -1; stamp(Z,X,Y,.34+sd*.055,1.05+k*.20,(-.12 if sd<0 else .14),.135,.016)
    i=np.arange(X.size).reshape(X.shape); me=bpy.data.meshes.new('m'); V=np.stack([X,Y,Z],-1).reshape(-1,3); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i')); me.update(); me.shade_smooth(); me.materials.append(m); link(bpy.data.objects.new('m',me))
    [mesh('far',[(a,c,.004),(b,c,.004),(b,d,.004),(a,d,.004)],[(0,1,2,3)],m,False) for a,b,c,d in((-400,400,4.38,900),(-400,-1.59,-9,4.4),(1.59,400,-9,4.4),(-1.6,1.6,-9,-.39))]
    world([(0,(.3,.2,.15)),(.5,(1.1,.60,.36)),(.55,(.62,.46,.44)),(.68,(.24,.28,.42)),(1,(.05,.08,.19))],.8,[((.35,1,.06),(3.,1.5,.7),110)]); sun((84,0,160),4.6,(1,.64,.36),.006); light((-1.6,.2,1.2),8,(.5,.65,1),1.,(0,1.3,0),'AREA')
    if mode=='pair': cam((.10,-.35,.62),(.10,1.35,.0),33,5.6,1.65)
    elif mode=='slip': cam((-.75,.55,.42),(-.02,1.65,.0),36,5.,1.2)
    else: cam((-.10,-.6,.34),(-.06,3.,.10),28,8.,1.4)
def plain(mode='walk'):
    """dusk plain by the lake: the woman, the child, the sloth"""
    boot(); s=scene(bounces=3); m=playa(); g=lambda x,y:.10*fbm(x*.15,y*.15,5)+.012*fbm(x*2,y*2,4); X=None
    terrain('g',-70,70,-4,120,900,g,m); wat=mat('w',(.02,.025,.035),.03,Specular_IOR_Level=.8); mesh('lk',[(-900,46,.115),(900,46,.115),(900,420,.115),(-900,420,.115)],[(0,1,2,3)],wat,False); mt=rock('mt',[(.3,(.05,.045,.07)),(.7,(.12,.10,.13))],.01,.5,.9,3.); terrain('mt',-900,900,420,900,300,lambda x,y:np.clip((y-430)/160,0,1)*120*fbm(x*.005,y*.005,7,True)-3,mt); random.seed(3); gm=mat('gr',(.20,.15,.07),.9); V=[];F=[]
    for i in range(2600):
        x,y=random.uniform(-26,26),random.uniform(3,46); 
        if fbm(np.array([x*.2+9.]),np.array([y*.2]),3)[0]<.52: continue
        z=float(g(np.array([[x]]),np.array([[y]]))[0,0]); h=random.uniform(.12,.42); a=random.uniform(0,6.28); q=random.uniform(.02,.16); b=len(V); V+=[(x-.005,y,z),(x+.005,y,z),(x+math.cos(a)*q,y+math.sin(a)*q,z+h)]; F.append((b,b+1,b+2))
    mesh('gr',V,F,gm,False); gz=lambda x,y:float(g(np.array([[x]]),np.array([[y]]))[0,0])
    world([(0,(.25,.17,.13)),(.5,(1.15,.58,.32)),(.54,(.72,.45,.38)),(.66,(.26,.25,.40)),(1,(.045,.07,.17))],.85,[((.22,1,.045),(3.6,1.7,.7),130)]); sun((86,0,168),4.4,(1,.62,.34),.012); f=light((-6,-3,5),420,(.55,.65,1),3.,(0,8,1),'AREA'); hide_=(.19,.115,.065); C=None
    if mode=='walk':
        NP=14; WK=[]
        for k in range(NP):
            q=2*math.pi*k/NP
            def p(a,q=q): s_=math.sin(q); rot(a,'spine05','x',7); limb(a,'L',34,-14*s_,24); limb(a,'R',38,26,78); rot(a,'lowerarm01.R','z',62); fist(a,'R',26); leg(a,'L',31*s_,max(0,-math.cos(q))*46); leg(a,'R',-31*s_,max(0,math.cos(q))*46)
            W=person(p,male=0.,top=hide_,skirt=hide_,skirtlen=.30,wild=2600,hair=(.03,.02,.015),seed=201,skin=(.40,.22,.13),age=.42,sleeve=.3,sub=0)
            def c(a): limb(a,'L',10,50,30); limb(a,'R',24,30,40); leg(a,'L',62,60); leg(a,'R',50,50); rot(a,'spine05','x',6)
            if k==0: K=person(c,top=(.24,.15,.09),skirt=(.24,.15,.09),skirtlen=.2,hair=(.015,.010,.008),seed=202,skin=(.40,.22,.13),age=.12,sub=0,sleeve=.4); K.location=(0,-700,0)
            for o in list(K.children): n_=o.copy(); link(n_); n_.parent=W; n_.matrix_local=Matrix.Translation((-.20,-.05,.60))@Matrix.Rotation(.9,4,'Z')@Matrix.Scale(.56,4); n_['i']=50+o['i']
            W.location=(0,-700,0); WK.append(W)
        E=copies(WK[0],(0,0,0),0)
        for a,b in zip(E.children,WK[0].children): a.matrix_local=b.matrix_local
        C=cam((1.2,-.8,1.25),(-1.,9,1.3),62,4.,6.)
        rz=.55
        def fr(t):
            k=int(round(t*12))%NP; src=sorted(WK[k].children,key=lambda o:o['i'])
            for a,b in zip(sorted(E.children,key=lambda o:o['i']),src): a.data=b.data; a.matrix_local=b.matrix_local
            x,y=1.9-math.sin(-rz)*0-1.55*t*math.sin(rz)*1.,8.2-1.55*t*math.cos(rz); x=2.6-1.55*t*math.sin(rz); E.location=(x,y,gz(x,y)-.085); E.rotation_euler[2]=-rz; C.location=(.9-.25*t,-.8,1.2); C.rotation_euler=(Vector((x*.8,y,1.12))-C.location).to_track_quat('-Z','Y').to_euler(); C.data.dof.focus_distance=(Vector((x,y,1.2))-C.location).length
        return fr
    if mode=='alone':
        W=person(walk(1.3),male=0.,top=hide_,skirt=hide_,skirtlen=.30,long=True,hair=(.015,.010,.008),seed=201,skin=(.40,.22,.13),age=.42,sleeve=.3); W.location=(1.2,17,gz(1.2,17)); W.rotation_euler[2]=math.pi+.1; cam((.2,-1,1.1),(.9,20,2.2),40,5.6,18)
        return
    # the sloth: 0 on all fours .. 1 reared up, head turning
    mt=fur('slo',(.040,.022,.012),(.15,.085,.045),1.); hm=mat('hr',(.075,.042,.022),.9); cl=mat('claw',(.10,.08,.06),.4)
    def sloth(u,hair=6500):
        L_=lambda a,b:tuple(x+(y-x)*u for x,y in zip(a,b)); hip=(-1.0,0,1.05); mid=L_((0,0,1.45),(-.62,0,1.95)); sh=L_((1.0,0,1.45),(-.42,0,2.85)); nk=L_((1.55,0,1.62),(-.22,-.05*u,3.3)); hd=L_((1.95,0,1.62),(-.02,-.22*u,3.62)); sn=L_((2.55,0,1.38),(.50,-.40*u,3.52)); P=[loft([(-2.4,0,.35),(-1.75,0,.62),hip,mid,sh,nk],[(.12,.12),(.36,.36),(.72,.80),(.76,.86),(.58,.64),(.30,.32)]),loft([nk,hd,L_((2.25,0,1.52),(.24,-.31*u,3.60)),sn],[(.27,.28),(.25,.27),(.19,.19),(.12,.10)])]
        for sd in(-1,1):
            P.append(loft([(-1.0,.42*sd,1.0),(-.62,.52*sd,.62),(-.92,.52*sd,.20),(-.45,.55*sd,.09)],[(.40,.46),(.27,.30),(.20,.20),(.17,.10)])); e_=L_((1.15,.50*sd,.82),(.12,.66*sd,2.55)); h_=L_((1.42,.50*sd,.16),(.62,.48*sd,2.95)); P.append(loft([L_((.95,.40*sd,1.35),(-.36,.44*sd,2.75)),e_,h_],[(.26,.30),(.18,.19),(.13,.12)]))
        o=fuse(P,'sloth',mt,.045)
        for sd in(-1,1):
            h_=Vector(L_((1.42,.50*sd,.16),(.62,.48*sd,2.95))); d=Vector(L_((1,0,-.15),(.75,-.1*sd,-.55)))
            for q in(-1,0,1): v,f=loft([h_+Vector((0,q*.06,0)),h_+d*.20+Vector((0,q*.085,.05)),h_+d*.40+Vector((0,q*.09,-.03))],[.028,.022,.004],8); t=mesh('claw',v,f,cl); t.parent=o
            t=sph(.026,Vector(hd)+Vector((.13,.215*sd-.08*u,.07)),mat('eye',(.02,.01,.005),.05)); t.parent=o
        hairs(o,hm,hair,.24,.0055,2,1.,.3); return o
    U=[sloth(u*u*(3-2*u)) for u in np.linspace(0,1,20)]
    for q in U: q.location=(0,-700,0)
    H=U[0].copy(); link(H); cs=[c.copy() for c in U[0].children]; [link(c) for c in cs]; [setattr(c,'parent',H) for c in cs]; X0,Y0=.4,9.2
    C=cam((-.6,-.4,1.15),(.3,9,1.6),30,5.6,9.)
    def fr(t):
        k=int(round(min(1,max(0,(t-.5)/1.6))*19)); H.data=U[k].data
        for c,q in zip(cs,U[k].children): c.data=q.data; c.matrix_local=q.matrix_local
        H.location=(X0,Y0,gz(X0,Y0)); H.rotation_euler[2]=math.pi+.75; C.location=(-.6+.05*t,-.4+.25*t,1.15); C.rotation_euler=(Vector((.3,9,1.6+.22*min(2.,t)))-C.location).to_track_quat('-Z','Y').to_euler()
    return fr
# ---------------- Zagros cave, 50,000 years
def cave(mode='wide'):
    boot(); s=scene(bounces=5); rk=rock('rk',[(.3,(.09,.065,.045)),(.7,(.26,.195,.14))],.9,1.,.92,.10); fl=rock('fl',[(.3,(.06,.043,.03)),(.7,(.16,.115,.08))],2.,.8,.95,.05); hd=[cloth(c) for c in((.16,.095,.05),(.22,.15,.09),(.11,.07,.045))]
    if mode=='out':
        terrain('mtn',-120,120,-8,150,800,lambda x,y:np.clip((y-16)/30,0,1)**.8*46*(.45+.55*fbm(x*.02+2,y*.02,8,True))+.8*fbm(x*.15,y*.15,5)-6*np.exp(-((x-1)/6)**2-((y-24)/7)**2)*1.,rk); em=mat('gl',(0,0,0),1.,Emission_Color=(1,.34,.07,1),Emission_Strength=1.3); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(1,22.6,3.4)); o=bpy.context.object; o.scale=(3.4,1.6,2.7); o.data.materials.append(em); light((1,17.5,3.2),2600,(1,.42,.12),1.); 
        for x,y,r in((-.6,18.3,.3),(2.2,18.8,-.4),(3.2,19.4,.2)): e=person(lambda a:(limb(a,'L',36,8,14),limb(a,'R',36,12,20)),top=(.05,.03,.02),skirt=(.05,.03,.02),skirtlen=.3,long=True,seed=int(20+x*3),skin=(.2,.12,.08)); e.location=(x,y,2.1); e.rotation_euler[2]=r
        random.seed(5); [sph(random.uniform(.3,1.6),(random.uniform(-14,14),random.uniform(6,17),random.uniform(-.1,.8)),rk,(1,random.uniform(.7,1.2),.75)) for _ in range(26)]
        world([(0,(.01,.012,.02)),(.5,(.12,.13,.20)),(.58,(.045,.06,.12)),(1,(.006,.012,.032))],1.,None,1.6); light((-40,-20,60),52000,(.45,.6,1.),6.); fogify(120,(.085,.10,.16),10,.85,('gl',)); cam((-3.2,-2.5,1.9),(1.2,20,5.2),30); return
    n=170; V=[];F=[]   # cave shell: a noisy tunnel around the camera axis
    for j in range(150):
        y=-3+j*.075
        for i in range(n):
            a=2*math.pi*i/n; R=2.9+.9*fbm(np.array([math.cos(a)*1.3+5]),np.array([math.sin(a)*1.3+y*.45]),6)[0]+.25*fbm(np.array([math.cos(a)*6+5]),np.array([math.sin(a)*6+y*2]),5)[0]; k=1-max(0,(y-5.2)/2.974)**2; V.append((math.cos(a)*R*1.35*max(.0005,k),y,1.55+math.sin(a)*R*.82*max(.0005,k)))
    for j in range(149):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    mesh('cv',V,F,rk); terrain('fl',-6,6,-3,9,300,lambda x,y:.10*fbm(x*.8,y*.8,6)-.06,fl)
    fx,fy=(.55,3.2); fire=mat('fire',(0,0,0),1.,Emission_Color=(1,.36,.05,1),Emission_Strength=18.); lg=rock('lg',[(.3,(.02,.012,.008)),(.7,(.08,.045,.025))],6,.8,.9,.02)
    for k in range(6): a=k*1.05; v,f=loft([(fx+math.cos(a)*.42,fy+math.sin(a)*.42,.06),(fx+math.cos(a)*.05,fy+math.sin(a)*.05,.26)],[.05,.04],10); mesh('l',v,f,lg)
    random.seed(2)
    for k in range(13): a=k*.483; sph(random.uniform(.08,.13),(fx+math.cos(a)*.62,fy+math.sin(a)*.62,.05),rk,(1,1.1,.75))
    for k in range(9):
        x,y=fx+random.gauss(0,.11),fy+random.gauss(0,.11); h=random.uniform(.25,.62); v,f=loft([(x,y,.10),(x+random.uniform(-.05,.05),y,.10+h*.45),(x+random.uniform(-.07,.07),y,.10+h)],[.075,.055,.003],10); mesh('f',v,f,fire)
    FL=[light((fx,fy,.62),190,(1,.42,.12),.16)]; FL[0].visible_camera=False; neck=lambda a,k:rot(a,'neck01','x',k)
    sit=lambda f1,f2,bd=60,cut=0:(lambda a:(rot(a,'spine05','x',14),limb(a,'L',46,f1*.62,bd*.55),rot(a,'lowerarm01.L','z',-26),*((limb(a,'R',34,f2,bd),) if cut else (limb(a,'R',46,f2*.62,bd*.55),rot(a,'lowerarm01.R','z',26))),leg(a,'L',84,96),leg(a,'R',80,92)))
    skn=(.46,.27,.18); T=[(.16,.095,.05),(.22,.15,.09),(.11,.07,.045)]
    def man(pose): return person(pose,top=T[0],skirt=T[0],skirtlen=.34,wild=8200,beard=3200,hair=(.13,.10,.075),gaze=-.0030,seed=301,age=.80,skin=skn,sub=2,weight=.62,sleeve=.55)
    def cut_arm(e):   # the healed stump below the right elbow
        import bmesh
        for o in e.children:
            if o.type!='MESH': continue
            bm=bmesh.new(); bm.from_mesh(o.data); 
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<-.20 and v.co.y<cut_arm.y],context='VERTS'); es=[q for q in bm.edges if q.is_boundary]; 
            if o.name.startswith('body') and es:      # a healed, rounded end
                rv=[q for q in {v for ed in es for v in ed.verts} if q.co.x<-.19 and abs(q.co.y-cut_arm.y)<.035]; hi=min([q for q in rv if q.co.z>1.02],key=lambda q:q.co.z)
                rv=[q for q in rv if (q.co-hi.co).length<.068]; c0=sum((q.co for q in rv),Vector())/len(rv); rr=min(.05,sum((q.co-c0).length for q in rv)/len(rv)); print('STUMP',len(rv),c0[:],rr)
                bmesh.ops.holes_fill(bm,edges=es,sides=200)
                ax_=Vector((0,-.82,.57)); lth=rock('wrap',[(.3,(.030,.016,.008)),(.7,(.085,.045,.022))],9,.5,.9,.003); PT=[(-.105,1.16),(-.085,1.34),(-.05,1.30),(-.015,1.36),(.012,1.30),(.032,1.0),(.043,.45),(.046,.06)]
                v_,f_=loft([tuple(c0+ax_*a_) for a_,_r in PT],[rr*_r for a_,_r in PT],28); q_=mesh('wrap',v_,f_,lth); q_.parent=e      # a hide wrap, tied twice
                for a_ in(-.068,-.030): v_,f_=loft([tuple(c0+ax_*(a_+d_)) for d_ in(-.005,-.002,.002,.005)],[rr*1.30,rr*1.43,rr*1.43,rr*1.30],28); q_=mesh('tie',v_,f_,mat('tie',(.20,.12,.06),.8)); q_.parent=e

            if o.name.startswith('body'):      # loose fingertips left on the far side of the cut
                seen=set(); dead=[]
                for v0 in bm.verts:
                    if v0 in seen: continue
                    st=[v0]; seen.add(v0); isl=[]
                    while st:
                        q=st.pop(); isl.append(q)
                        for ed in q.link_edges:
                            z_=ed.other_vert(q)
                            if z_ not in seen: seen.add(z_); st.append(z_)
                    c_=sum((q.co for q in isl),Vector())/len(isl)
                    if len(isl)<len(bm.verts)*.06 and c_.y<-.30: dead+=isl
                bmesh.ops.delete(bm,geom=dead,context='VERTS')
            bm.to_mesh(o.data); bm.free()
    cut_arm.y=-.36
    M=man(sit(26,22,64,1)); cut_arm(M)
    if mode=='man':
        irs=[o for o in M.children if o.name.startswith('iris')]; blind=min(irs,key=lambda o:sum(v.co.x for v in o.data.vertices)); blind.data=blind.data.copy(); blind.data.materials.clear(); blind.data.materials.append(mat('cloud',(.55,.56,.54),.35,Subsurface_Weight=.4))
        c_=sum((v.co for v in blind.data.vertices),Vector())/len(blind.data.vertices); sc_=mat('scar',(.60,.34,.25),.5,Subsurface_Weight=.5)
        import mathutils
        b_=next(o for o in M.children if o.name.startswith('body')); kd=mathutils.kdtree.KDTree(len(b_.data.vertices)); [kd.insert(v.co,v.index) for v in b_.data.vertices]; kd.balance()
        for dx,z0,z1,r_ in((.004,.040,.014,.0010),(-.007,-.012,-.036,.0011),(.012,-.014,-.028,.0008)):
            pts=[]
            for q in range(7): u_=q/6; p_=c_+Vector((dx+.007*u_,-.012,z0+(z1-z0)*u_)); co,ix,_d=kd.find(p_); pts.append(tuple(co+b_.data.vertices[ix].normal*.0006))
            v_,f_=loft(pts,[r_*.5]+[r_]*5+[r_*.4],8); q_=mesh('scar',v_,f_,sc_); q_.parent=M
    if mode in('wide','feed'):
        M.location=(-1.55,3.6,-.44); M.rotation_euler[2]=1.0; sph(.42,(-1.75,3.75,.12),rk,(1.2,1,.62))
        o1=person(sit(40,44),male=0.,top=T[1],skirt=T[1],skirtlen=.36,wild=3600,beard=0,hair=(.10,.05,.03),seed=302,skin=skn); o1.location=(1.9,4.2,-.40); o1.rotation_euler[2]=-1.0; o2=person(sit(30,50),top=T[2],skirt=T[2],skirtlen=.3,wild=3600,beard=1800,hair=(.13,.06,.03),seed=303,skin=skn); o2.location=(.75,4.75,-.40); o2.rotation_euler[2]=-.1; o3=person(sit(40,40),top=T[1],skirt=T[1],skirtlen=.3,wild=3600,beard=0,hair=(.12,.06,.03),seed=304,age=.16,skin=skn); o3.location=(1.45,4.65,-.14); o3.rotation_euler[2]=-.5
        if mode=='feed':
            g_=person(lambda a:(rot(a,'spine05','x',30),limb(a,'L',26,62,16),limb(a,'R',26,60,18),leg(a,'L',12,30),leg(a,'R',-8,26),neck(a,-10)),male=0.,top=T[1],skirt=T[1],skirtlen=.36,wild=3600,beard=0,hair=(.10,.05,.03),seed=305,skin=skn); g_.location=(-.66,3.02,0); g_.rotation_euler[2]=-2.15; o1.location=(0,-99,0); sph(.075,(-1.17,3.36,.99),mat('meat',(.22,.06,.03),.5),(1.5,1,.7)); light((-3.4,.6,2.2),30,(1,.55,.25),.8,(-1.2,3.4,.8),'AREA'); light((-.95,2.15,1.05),9,(1,.50,.20),.25,(-1.35,3.45,1.0),'AREA'); cam((-2.75,1.05,1.12),(-1.15,3.45,.78),38,4.,2.9)
        else: cam((-.25,-1.2,1.30),(.05,3.8,.75),27,5.6,4.7)
    elif mode=='man': M.location=(-.35,3.5,-.44); M.rotation_euler[2]=.45; FL[0].location=(1.0,2.2,.9); [setattr(o,'location',(0,-60,0)) for o in bpy.data.objects if o.name.startswith(('f.','f','l.')) and o.type=='MESH' and not o.name.startswith('fl')]; sph(.42,(-.5,3.7,.12),rk,(1.2,1,.62)); light((-1.8,2.6,1.9),16,(.4,.5,.9),.5,(-.3,3.4,.9),'AREA'); cam((.50,1.45,1.12),(-.30,3.25,.93),44,3.5,1.95)
    world([(0,(0,0,0)),(1,(.004,.006,.012))],1.); light((0,-2,2.4),9,(.4,.5,.9),1.,(0,3,.8),'AREA')

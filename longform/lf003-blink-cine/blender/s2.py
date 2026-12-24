"""London, Vikings, Jerusalem"""
from people import *
def tube(pts,r,m,ty='BEZIER'):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new(ty)
    if ty=='POLY': sp.points.add(len(pts)-1); [setattr(a,'co',(*b,1)) for a,b in zip(sp.points,pts)]
    else:
        sp.bezier_points.add(len(pts)-1)
        for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    cu.materials.append(m); return link(bpy.data.objects.new('t',cu))
def cyl(r,h,loc,m,rot_=(0,0,0),b=0,v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot_,vertices=v); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); q=o.modifiers.new('b','BEVEL'); q.width=b or r*.06; q.segments=2; q.limit_method='ANGLE'; return o
def sph(r,loc,m,sc=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=40,ring_count=20); o=bpy.context.object; o.scale=sc; o.data.shade_smooth(); o.data.materials.append(m); return o
def beak(show='1'):
    import a_london as A
    for o in [A.CT,A.LAN,A.CC,A.A,A.B]:
        o.location=(0,-400,0)
    A.LL.location=(0,-400,0)
    if show=='1':
        blk=cloth((.018,.016,.018)); lea=rock('lea',[(.3,(.05,.03,.02)),(.7,(.13,.085,.055))],22,.4,.5,.004); gls=mat('gls',(.02,.02,.02),.03,Coat_Weight=1.)
        D=person(lambda a:(limb(a,'L',30,14,10),limb(a,'R',27,40,20)),top=(.018,.016,.018),skirt=(.018,.016,.018),skirtlen=.57,seed=80,shoes=(.01,.01,.01),sub=1); H_=max(max(q[2] for q in o.bound_box) for o in D.children)
        P=[]; v,f=loft([(0,-.02,H_-.15),(0,-.12,H_-.135),(0,-.20,H_-.15),(0,-.32,H_-.20),(0,-.43,H_-.275)],[(.10,.13),(.088,.10),(.062,.07),(.034,.036),(.006,.006)],28); P.append(mesh('bk',v,f,lea))
        for sx in(-1,1): P.append(sph(.027,(sx*.052,-.128,H_-.095),gls,(1,.5,1))); bpy.ops.mesh.primitive_torus_add(major_radius=.029,minor_radius=.005,location=(sx*.053,-.135,H_-.095),rotation=(math.pi/2,0,sx*.35)); o=bpy.context.object; o.data.materials.append(lea); P.append(o)
        P+= [cyl(.235,.016,(0,.0,H_-.022),blk),cyl(.105,.15,(0,.01,H_+.055),blk)]
        # shoulder cape
        V=[];F=[]; n=60
        for j,(r,z) in enumerate(((.10,H_-.21),(.16,H_-.26),(.25,H_-.34),(.30,H_-.48),(.33,H_-.66))):
            for i in range(n): a=2*math.pi*i/n; q=1+.05*math.sin(a*9)*j/4; V.append((math.cos(a)*r*q,math.sin(a)*r*q*.72,z))
        for j in range(4):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        P.append(mesh('cape',V,F,blk)); P.append(tube([(-.36,-.30,1.25),(-.37,-.32,0)],.012,lea))
        for o in P: o.parent=D
        D.location=(.1,3.6,0); D.rotation_euler[2]=.05; l=light((-1.0,2.0,2.0),26,(1,.5,.2),.2); l2=light((1.4,4.9,2.2),30,(.4,.55,1),.3)
    A.C.location=(-.1,.5,1.35); A.C.rotation_euler=(Vector((.08,3.6,1.42))-A.C.location).to_track_quat('-Z','Y').to_euler(); A.C.data.lens=30; A.C.data.dof.focus_distance=3.0
def trench():
    boot(); s=scene(bounces=4); soil=rock('soil',[(.3,(.030,.019,.012)),(.7,(.095,.062,.040))],1.6,1.,.95,.12); shr=cloth((.60,.56,.48)); wd=rock('wd',[(.3,(.03,.018,.01)),(.7,(.09,.055,.032))],4,.6,.85,.02)
    def g(x,y): ed=np.clip((np.abs(x-.2*np.sin(y*.5))-2.1)/.35,0,1); far=np.clip((y-34)/1.5,0,1); d=np.minimum(1,ed+far); return -1.9*(1-d)+.16*fbm(x*1.1,y*1.1,6)+.55*np.exp(-((np.abs(x)-3.3)/.7)**2)*(.5+fbm(x*.7,y*.7,4))*(1-far)
    terrain('g',-16,16,-2,60,700,g,soil); random.seed(8); n=20
    for lay in range(2):
        for i in range(13):
            y=2.2+i*2.45+lay*.9; 
            for k in range(4):
                x=-1.35+k*.86+random.uniform(-.08,.08); V=[];F=[]; P=[(-.92,.10,.10),(-.74,.14,.14),(-.55,.10,.10),(-.36,.24,.16),(0,.22,.16),(.32,.17,.13),(.7,.12,.11),(.9,.10,.15),(.97,.04,.05)]
                for a,(yy,rw,rh) in enumerate(P):
                    for q in range(n): t=2*math.pi*q/n; V.append((math.cos(t)*rw,yy,math.sin(t)*rh+.015*math.sin(a*2+q)))
                for a in range(len(P)-1):
                    for q in range(n): F.append((a*n+q,a*n+(q+1)%n,(a+1)*n+(q+1)%n,(a+1)*n+q))
                F+=[tuple(range(n))[::-1],tuple((len(P)-1)*n+q for q in range(n))]; o=mesh('s',V,F,shr); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; o.location=(x,y+(k%2)*.55+random.uniform(-.15,.15),-1.68+lay*.27); o.rotation_euler=(0,random.uniform(-.2,.2),random.uniform(-.09,.09))
    def dig(a): rot(a,'spine05','x',18); limb(a,'L',26,40,20); limb(a,'R',30,22,40); rot(a,'neck01','x',20)
    for i,(x,y,r) in enumerate(((-3.6,10,1.4),(3.9,15,-1.7),(-3.4,24,1.2))):
        e=person(dig if i!=1 else (lambda a:(limb(a,'L',36,30,70),limb(a,'R',36,30,70),rot(a,'neck01','x',26))),top=(.10,.07,.05),skirt=(.10,.07,.05),skirtlen=.32,pants=(.05,.04,.03),hood=(.08,.06,.045),shoes=(.03,.02,.015),seed=90+i,skin=(.55,.34,.25)); e.location=(x,y,float(g(np.array([[x]]),np.array([[y]]))[0,0])); e.rotation_euler[2]=r
        if i!=1: dx=.42 if x<0 else -.42; tube([(x+dx,y-.1,1.3),(x+dx*1.3,y-.15,-.05)],.02,wd,'POLY'); box((x+dx*1.33,y-.16,.0),(.2,.03,.28),wd)
    for x,y in((-6,30),(5,38),(-9,46),(8,50),(1.5,54)): box((x,y,.7),(.12,.12,1.6),wd,random.uniform(-.1,.1)); box((x,y,1.05),(.75,.1,.12),wd,random.uniform(-.1,.1))
    for x,y,h in((-13,44,11),(12,52,14),(-20,56,13)):   # bare trees
        r=random.Random(int(h)); 
        def br(p,d,l,w,k):
            q=p+d*l; v,f=loft([p,p+d*l*.5+Vector((r.uniform(-.1,.1),r.uniform(-.1,.1),0))*l*.5,q],[w,w*.8,w*.62],8); mesh('b',v,f,wd)
            if k: [br(q,(d+Vector((r.uniform(-.9,.9),r.uniform(-.9,.9),r.uniform(-.1,.5)))).normalized(),l*r.uniform(.55,.8),w*.6,k-1) for _ in range(3)]
        br(Vector((x,y,0)),Vector((0,0,1)),h*.3,h*.022,4)
    for x,y in((-2.7,6.5),(2.75,11),(-2.7,17.5)): tube([(x,y,-.1),(x,y,1.5)],.03,wd,'POLY'); sph(.085,(x,y,1.62),mat('fl',(0,0,0),1.,Emission_Color=(1,.4,.08,1),Emission_Strength=22.),(1,1,1.9)); light((x*.93,y,1.7),110,(1,.42,.12),.1)
    world([(0,(.01,.01,.015)),(.5,(.10,.13,.18)),(.57,(.045,.065,.11)),(1,(.008,.014,.03))],1.); light((-30,70,40),26000,(.5,.65,1),6.); fogify(38,(.075,.092,.125),6,.93,('fl',)); cam((.35,-1.1,1.75),(-.1,11,-.9),26,8.,9.)
def candles(dead=0):
    dead=int(dead); R2=random.Random(9)
    boot(); s=scene(bounces=3); wax=mat('wax',(.80,.70,.52),.5,Subsurface_Weight=1.,Subsurface_Scale=.03,Emission_Color=(1,.45,.12,1),Emission_Strength=.10); fl=mat('fl',(0,0,0),1.,Emission_Color=(1,.55,.16,1),Emission_Strength=30.); st=rock('st',[(.3,(.02,.018,.016)),(.7,(.06,.052,.045))],2,.3,.35,.02)
    mesh('g',[(-40,-4,0),(40,-4,0),(40,70,0),(-40,70,0)],[(0,1,2,3)],st,False); random.seed(5)
    c=cyl(.055,1.,(0,-50,0),wax,b=.008,v=24); c.modifiers.clear(); cold=cyl(.055,1.,(1,-50,0),mat('wax2',(.62,.55,.42),.5),b=.008,v=24); cold.modifiers.clear(); f=sph(.022,(0,-50,0),fl,(1,1,2.3))
    for j in range(34):
        for i in range(-20,21):
            x=i*.62+random.uniform(-.13,.13)+(j%2)*.3; y=1.1+j*.62+random.uniform(-.13,.13); h=random.uniform(.16,.5)
            if abs(x)>1.3+y*.75: continue
            o=c.copy(); link(o); o.location=(x,y,h/2); o.scale=(1,1,h)
            if dead and R2.random()<.45:
                o.data=cold.data; continue
            q=f.copy(); link(q); q.location=(x,y,h+.05)
    world([(0,(0,0,0)),(1,(.004,.006,.012))],1.); [light((x,y,1.4),60 if not dead else 32,(1,.5,.18),1.) for x,y in((-3,5),(3,5),(0,11),(-6,13),(6,13))]; cam((0,-.6,1.12),(0,6,.05),30,2.2,3.2)
def ground_lock(e,data=False):
    """the lowest foot of every phase of a walk touches the floor (the body rises and falls instead of the feet hovering)"""
    b=[o for o in e.children if o.name.startswith(('body','shoe'))]; dz=-min(min(v.co.z for v in o.data.vertices) for o in b)
    for o in e.children:
        if data: o.data.transform(Matrix.Translation((0,0,dz)))
        else: o.location.z+=dz
def warriors():
    boot(); s=scene(bounces=3); sand=rock('sand',[(.3,(.11,.095,.075)),(.7,(.23,.20,.16))],.8,.4,.35,.05); sea=mat('sea',(.02,.035,.04),.08,Specular_IOR_Level=.7); iron=mat('iron',(.42,.42,.42),.28,Metallic=1.); wd=rock('wd',[(.3,(.06,.03,.015)),(.7,(.17,.10,.05))],6,.4,.6,.01); lea=mat('lea',(.06,.03,.015),.6); wool=[(.17,.05,.03),(.06,.085,.10),(.20,.15,.08),(.09,.10,.05)]
    gf=lambda x,y:.18*fbm(x*.2,y*.2,5)-.03*np.maximum(0,y-14)**.9; gz=lambda x,y:float(gf(np.array([[x]]),np.array([[y]]))[0,0]); terrain('g',-60,60,-6,90,300,gf,sand); mesh('w',[(-600,22,-.25),(600,22,-.25),(600,900,-.25),(-600,900,-.25)],[(0,1,2,3)],sea,False)
    NP=14; hairs=[(.36,.17,.05),(.12,.06,.03),(.50,.30,.13)]
    def gait(k):
        def f(a): q=2*math.pi*k/NP; s_=math.sin(q); limb(a,'L',28,20,70); limb(a,'R',26,30-10*s_,60); leg(a,'L',stride(q,24),max(0,-math.cos(q))*42); leg(a,'R',stride(q+math.pi,24),max(0,math.cos(q))*42); rot(a,'spine05','x',6)
        return f
    WK=[]
    for v in range(3):
        ph=[]
        for k in range(NP):
            e=person(gait(k),top=wool[v],pants=wool[(v+1)%4],skirt=wool[v],skirtlen=.24,long=v!=2,wild=1300*(v==2),beard=620,hair=hairs[v],seed=130+v,skin=(.60,.36,.26),shoes=(.05,.03,.02),sub=0); H_=max(max(q[2] for q in o.bound_box) for o in e.children); P=[]
            q=2*math.pi*k/NP; sw=.03*math.sin(q)
            if v!=2:   # helmet
                o=sph(.112,(0,.0,H_-.085),iron,(1,1.12,1.05)); P.append(o); P.append(box((0,-.128,H_-.12),(.02,.012,.10),iron,0,.004))
            pass
            # axe on the right, round shield on the left
            hx,hy,hz=-.27,-.36-sw,1.12; P.append(tube([(hx,hy+.10,hz-.45),(hx,hy-.08,hz+.55)],.016,wd,'POLY')); 
            V=[(0,.0,-.045),(0,.0,.045),(0,-.13,.05),(0,-.20,.13),(0,-.205,-.12),(0,-.13,-.045)]; w=[.018,.018,.012,.0015,.0015,.012]; VV=[(sx*q_,p[1],p[2]) for p,q_ in zip(V,w) for sx in(-1,1)]; ax=mesh('ax',VV,[(0,2,4,6,8,10),(11,9,7,5,3,1)]+[(2*i,(2*i+2)%12,(2*i+3)%12,2*i+1) for i in range(6)],iron,False); ax.location=(hx,hy-.075,hz+.48); P.append(ax)
            sh=mat('sh%d'%v,((.32,.035,.02),(.45,.33,.10),(.05,.10,.14))[v],.6); c=cyl(.42,.03,(.33,-.49+sw,1.08),sh,(math.pi/2,0,.55)); P.append(c); P.append(sph(.085,(.33+.02,-.52+sw,1.08),iron,(1,.7,1))); bpy.ops.mesh.primitive_torus_add(major_radius=.42,minor_radius=.014,location=(.33,-.49+sw,1.08),rotation=(math.pi/2,0,.55)); c=bpy.context.object; c.data.materials.append(iron); P.append(c)
            if v==0:
                iv=mat('ivr',(.70,.55,.34),.5); cx,cy,cz=-.150,-.245-sw*.3,.66
                P.append(tube([(cx,cy+.03,cz+.24),(cx,cy,cz+.10)],.004,lea,'POLY')); P.append(box((cx,cy,cz+.075),(.150,.016,.045),iv,0,.004)); P.append(box((cx-.066,cy,cz+.020),(.016,.014,.085),iv,0,.002)); P.append(box((cx+.066,cy,cz+.020),(.016,.014,.085),iv,0,.002)); [P.append(box((cx-.048+.0137*q_,cy,cz+.012),(.0058,.010,.092),iv,0)) for q_ in range(8)]
                P.append(tube([(-.20,-.12-sw*.2,1.03),(0,-.20,1.02),(.20,-.12+sw*.2,1.03)],.018,lea,'POLY'))
            bpy.context.view_layer.update()
            for i,o in enumerate(P): o.parent=e; o['i']=40+i
            ground_lock(e); e.location=(0,-700,0); ph.append(e)
        WK.append(ph)
    random.seed(4); W=[]
    for i,(x,y) in enumerate(((-.7,5.6),(1.0,7.2),(-2.3,8.4),(2.8,9.6),(.2,11),(-3.8,12.4),(4.6,13),(-1.4,14.5),(2.0,15.6),(-5.6,16.5),(6.6,17),(.6,18.5))): v=i%3; W.append((copies(WK[v][0],(x,y,.1),random.uniform(-.1,.1)),v,random.randrange(NP),y))
    # beached ships
    import re
    src=open('/tmp/b/a_viking.py').read(); src=src[src.index('woodm='):src.index('w=bpy.context.object')].split('# sea')[0]+src[src.index('# sail cloth'):src.index('S=[ship(')]; g_=dict(globals()); g_['sea']=sea; src='\n'.join(q for q in src.split('\n') if not q.startswith("mesh('sf'")); exec(src,g_); [g_['ship'](l,r) for l,r in(((-9,33,-.2),-1.75),((8,36,-.2),-1.45),((25,46,-.2),-1.4),((-27,50,-.2),-1.8))]
    world([(0,(.05,.06,.07)),(.5,(.62,.52,.42)),(.54,(.46,.44,.42)),(.66,(.20,.24,.29)),(1,(.05,.07,.10))],.95,[((-.15,1,.12),(1.6,1.0,.55),50)]); sun((80,0,188),2.6,(1,.74,.52),.03); f=light((-3,-3,4),160,(.75,.85,1),2.5,(0,7,1),'AREA'); fogify(34,(.55,.46,.37),5,.95); C=cam((.25,.4,1.35),(-.1,8,1.42),34,4.,5.)
    def fr(t):
        for e,v,p,y in W:
            for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(WK[v][(p-int(round(t*12)))%NP].children,key=lambda o:o['i'])): c.data=sc.data; c.matrix_local=sc.matrix_local.copy()
            e.location.y=y-1.15*t; e.location.z=gz(e.location.x,e.location.y)-.012
        C.location.y=.4-.35*t
    return fr
def grave():
    boot(); s=scene(bounces=4); soil=rock('soil',[(.3,(.035,.024,.016)),(.7,(.11,.078,.052))],14,1.,.95,.006); brz=mat('brz',(.42,.36,.16),.35,Metallic=.9); ant=rock('ant',[(.3,(.42,.32,.20)),(.7,(.66,.54,.37))],25.,.35,.45,.0015); bead=[mat('b%d'%i,c,.15,Coat_Weight=1.) for i,c in enumerate(((.05,.20,.35),(.55,.30,.05),(.30,.05,.04),(.5,.5,.42)))]
    def h(x,y): return .012*fbm(x*14,y*14,6)+.004*fbm(x*60,y*60,4)-.010*np.exp(-(x*x+(y-.02)**2)/.035)
    terrain('g',-.5,.5,-.35,.5,900,h,soil); random.seed(3)
    for i in range(130): x,y=random.uniform(-.4,.4),random.uniform(-.25,.42); r=random.uniform(.002,.009); o=sph(r,(x,y,.004),soil,(1,random.uniform(.6,1.2),.7)); 
    e=link(bpy.data.objects.new('comb',None)); P=[]; L=.108; n=50; arch=lambda x:.0135*(1-(2*x/L)**2)**.6
    for y in(-.0032,.0032):
        V=[];F=[]
        for i in range(n+1):
            x=-L/2+L*i/n
            for yy,z in((y-.0016,0),(y-.0016,arch(x*.985)+.0032),(y+.0016,arch(x*.985)+.0032),(y+.0016,0)): V.append((x,yy,z))
        for i in range(n):
            for k in range(4): a=i*4+k; b=i*4+(k+1)%4; F.append((a,b,b+4,a+4))
        P.append(mesh('pl',V,F,ant,False))
    for i in range(47):
        if i in(11,12,30,41): continue
        P.append(box((-L/2+.004+(L-.008)*i/46,0,-.011),(.00125,.0026,.030),ant))
    for x in(-.036,-.018,0,.018,.036): bpy.ops.mesh.primitive_torus_add(major_radius=.003,minor_radius=.0003,location=(x,-.0049,.0068),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(mat('dk',(.05,.03,.015),.7)); P.append(o)
    for o in P: o.parent=e
    e.rotation_euler=(-math.pi/2+.08,0,.22); e.location=(-.045,.045,.011)
    # tweezers, ear spoon, beads
    tube([(.045,.095,.010),(.050,.045,.013),(.054,-.012,.009)],.0017,brz); tube([(.048,.095,.012),(.060,.045,.016),(.0585,-.012,.010)],.0017,brz); bpy.ops.mesh.primitive_torus_add(major_radius=.006,minor_radius=.0011,location=(.0455,.101,.011),rotation=(.2,.1,0)); bpy.context.object.data.materials.append(brz)
    tube([(.095,.10,.010),(.092,.05,.011),(.091,.0,.010)],.0015,brz); sph(.0046,(.0908,-.005,.0105),brz,(1,1.25,.5)); bpy.ops.mesh.primitive_torus_add(major_radius=.005,minor_radius=.0011,location=(.0955,.105,.0105),rotation=(.2,.1,0)); bpy.context.object.data.materials.append(brz)
    for i in range(9): a=-.6+i*.33; sph(.0052,(-.02+.075*math.cos(a+3.4),-.03+.05*math.sin(a+3.4),.010),bead[i%4],(1,1,.85))
    # a paintbrush enters the frame
    world([(0,(.2,.2,.2)),(1,(.4,.5,.65))],.45); light((-.35,.35,.32),3.4,(1,.86,.68),.07,(0,.02,0),'AREA'); cam((.03,-.20,.20),(.022,.034,.006),52,4.,None)
def monk(anim=''):
    boot(); s=scene(bounces=5); st=rock('st',[(.3,(.06,.05,.042)),(.7,(.15,.13,.11))],2.2,.5,.9,.03); wd=rock('wd',[(.3,(.05,.026,.013)),(.7,(.13,.07,.036))],5,.4,.45,.006); pg=rock('pg',[(.3,(.50,.41,.27)),(.7,(.68,.58,.41))],8,.1,.8,.002); ink=mat('ink',(.03,.018,.01),.6)
    box((0,2.6,1.6),(7,.2,4),st); box((0,.75,.74),(1.9,.95,.06),wd,0,.01)
    for x in(-.8,.8): box((x,.75,.36),(.09,.7,.72),wd)
    def mk(q=0.): return person(lambda a:(rot(a,'spine05','x',22),rot(a,'neck01','x',20+1.6*math.sin(q)),limb(a,'L',28,30,40),limb(a,'R',28,34,44),rot(a,'lowerarm01.L','z',-42),rot(a,'lowerarm01.R','z',46+5.5*math.sin(q)+1.1*math.sin(q*9)),rot(a,'wrist.R','x',30),rot(a,'wrist.L','x',30),leg(a,'L',82,82),leg(a,'R',82,82)),top=(.060,.040,.026),skirt=(.060,.040,.026),skirtlen=.55,hood=(.055,.036,.023),seed=33,skin=(.58,.38,.28),age=.68)
    M=mk(); M.location=(0,1.52,-.36)
    b=box((0,.72,.785),(.62,.42,.028),pg,0,.004); box((0,.72,.80),(.004,.42,.004),ink); random.seed(1)
    for pgx in(-.155,.155):
        for r in range(13):
            x=pgx-.12; 
            while x<pgx+.12: w=random.uniform(.012,.034); box((x+w/2,.555+r*.026,.8005),(w,.007,.0006),ink); x+=w+.007
    red=mat('red',(.45,.04,.02),.5); gd=mat('gd',(.9,.6,.2),.3,Metallic=1.); box((-.262,.87,.801),(.034,.036,.001),red); box((-.262,.87,.802),(.018,.020,.001),gd)
    Q_=tube([(-.09,.86,.95),(.03,.79,.87),(.075,.755,.806)],.003,mat('qu',(.75,.72,.66),.6)); cyl(.03,.05,(.40,.84,.795),mat('pot',(.04,.03,.025),.4)); cyl(.022,.17,(-.48,.80,.86),mat('wax',(.8,.7,.5),.5,Subsurface_Weight=1.,Subsurface_Scale=.02)); sph(.011,(-.48,.80,.972),mat('fl',(0,0,0),1.,Emission_Color=(1,.5,.13,1),Emission_Strength=60.),(1,1,2.4)); light((-.46,.76,1.0),7.5,(1,.52,.20),.02)
    world([(0,(.01,.01,.012)),(1,(.02,.03,.05))],1.); a=light((2.2,.4,2.6),26,(.42,.58,1),.7,(0,1.2,.9),'AREA'); C=cam((.62,-.62,1.22),(-.03,1.0,.95),44,2.8,1.65)
    if anim:
        st_=[M]
        def fr(t):
            q=2*math.pi*t/3.; old=st_[0]; ds=[c.data for c in old.children]
            for c in list(old.children): bpy.data.objects.remove(c)
            bpy.data.objects.remove(old); [bpy.data.meshes.remove(d) for d in ds if d.users==0 and isinstance(d,bpy.types.Mesh)]
            st_[0]=mk(q); st_[0].location=(0,1.52,-.36); Q_.location=(-.034*math.sin(q)-.006*math.sin(q*9),.0,.0015*(1+math.sin(q*9)))
        return fr
def bath():
    boot(); s=scene(bounces=5); wd=rock('wd',[(.3,(.06,.03,.015)),(.7,(.17,.09,.045))],3,.5,.6,.012); wt=mat('wt',(.12,.15,.14),.03,Transmission_Weight=.0,Specular_IOR_Level=.8); iron=mat('ir',(.25,.24,.22),.4,Metallic=1.); 
    for i in range(34): box((-3.6+i*.22,2.3,1.5),(.21,.09+.03*(i%2),3.2),wd,0,.012)
    box((0,0,-.03),(9,9,.06),wd)
    n=26
    for i in range(n): a=2*math.pi*i/n; o=box((math.cos(a)*.82,.9+math.sin(a)*.82,.42),(.05,.21,.84),wd,a,.008)
    for z in(.18,.62): bpy.ops.mesh.primitive_torus_add(major_radius=.852,minor_radius=.014,location=(0,.9,z),major_segments=80); bpy.context.object.data.materials.append(iron)
    o=cyl(.80,.02,(0,.9,.70),wt); B=person(lambda a:(limb(a,'L',2,16,28),limb(a,'R',2,16,28),leg(a,'L',80,80),leg(a,'R',80,80),rot(a,'neck01','x',-12)),wild=5200,beard=2600,hair=(.36,.17,.06),seed=22,skin=(.64,.40,.30),weight=.55); B.location=(0,1.22,-.42); H_=max(max(q[2] for q in o.bound_box) for o in B.children)
    # wall: shields, a lamp, steam in comp
    for i,(x,c) in enumerate(((-1.7,(.32,.035,.02)),(0,(.45,.33,.10)),(1.7,(.05,.10,.14)))): cyl(.40,.04,(x,2.2,1.95),mat('s%d'%i,c,.6),(math.pi/2,0,0)); sph(.09,(x,2.15,1.95),iron,(1,.7,1))
    for x in(-1.55,1.45): sph(.035,(x,1.3,1.35),mat('fl',(0,0,0),1.,Emission_Color=(1,.45,.1,1),Emission_Strength=45.),(1,1,1.9)); cyl(.05,.05,(x,1.3,1.27),iron); tube([(x,1.3,0),(x,1.3,1.25)],.018,iron,'POLY'); light((x*.96,1.2,1.42),42,(1,.48,.16),.05)
    world([(0,(.02,.015,.01)),(1,(.03,.03,.04))],1.); light((0,-2.2,2.8),30,(1,.72,.48),1.6,(0,1,.8),'AREA'); cam((-.35,-1.55,1.32),(0,1.05,.86),34,3.2,2.5)
def temple():
    boot(); s=scene(bounces=3); lime=rock('lime',[(.3,(.42,.33,.22)),(.7,(.62,.52,.37))],.7,.4,.85,.04); slab=rock('slab',[(.3,(.38,.31,.22)),(.7,(.56,.47,.34))],1.5,.35,.55,.02); wh=mat('wh',(.80,.74,.62),.5); gd=mat('gd',(1.,.68,.24),.2,Metallic=1.); dk=mat('dk',(.03,.022,.015),.8); random.seed(12)
    ST=lambda y:max(0,int((y-3)/1.35))*.17
    for i in range(52):
        y=3+i*1.35; z=i*.17
        x=-4.2
        while x<4.2: w=random.uniform(.9,1.9); w=min(w,4.2-x+.01); box((x+w/2,y+.7,z-.25),(w-.02,1.38,.5+random.uniform(0,.012)),slab,0,.02); x+=w
    box((0,.8,-.27),(8.4,4.6,.5),slab)
    for sd in(-1,1):
        y=-2
        while y<72:
            w=random.uniform(4,7); h=random.uniform(4,6.5); z=ST(y+w/2); x=sd*(4.2+2.5); box((x,y+w/2,z+h/2-1),(5,w-.05,h+2),lime,0,.05); f=sd*4.18; box((f,y+w*.5,z+1.1),(.12,1.7,2.2),dk); a=cloth(random.choice(((.35,.08,.05),(.10,.16,.24),(.45,.34,.16),(.22,.24,.12)))); mesh('aw',[(f,y+.5,z+2.7),(f,y+w-.5,z+2.7),(f-sd*1.5,y+w-.5,z+2.2),(f-sd*1.5,y+.5,z+2.2)],[(0,1,2,3)],a,False)
            for q in range(2): box((f,y+w*(.3+.4*q),z+h-1.2),(.12,.6,.9),dk)
            y+=w
    # temple platform and sanctuary (Herod's Temple, after Josephus' description)
    Z=8.8; box((0,130,Z-6),(150,90,30),lime); box((0,86,Z+9.6),(150,2,1.4),lime)
    for i in range(38): cyl(.55,7,(-55+i*3,90,Z+12.6),wh,v=20)
    box((0,90,Z+16.6),(116,3,1.1),wh); box((0,140,Z+24),(38,20,34),wh); box((0,150,Z+22),(24,40,30),wh); box((0,129.8,Z+18),(8,.6,18),gd); box((0,129.7,Z+41.2),(38.5,.6,1.),gd)
    for x in(-15,-10,10,15): cyl(1.,28,(x,129.4,Z+22),wh,v=24)
    for i in range(16): box((-18.5+i*2.47,130,Z+42.4),(1.2,.6,1.4),gd)
    cols=[(.52,.44,.32),(.34,.14,.08),(.15,.20,.26),(.42,.36,.20),(.60,.55,.46),(.22,.13,.20)]; NP=14; WK=[]
    for v in range(4):
        WK.append([person(walk(2*math.pi*k/NP,33,18,16.),male=0. if v%2 else 1.,top=cols[v],skirt=cols[v],skirtlen=.52,hood=cols[(v+3)%6] if v!=2 else None,long=(v==2),seed=160+v,skin=(.42,.25,.16),shoes=(.10,.06,.03),sub=0) for k in range(NP)])
    for q in WK:
        for e in q: ground_lock(e,True); e.location=(0,-700,0)
    W=[]
    for i in range(105):
        y=random.uniform(3.6,34)**1.0; x=random.uniform(-3.5,3.5)
        if y<5.5 and abs(x)<.9: continue
        v=random.randrange(4); W.append((copies(WK[v][0],(x,y,0),math.pi+random.uniform(-.12,.12),random.uniform(.92,1.06)),v,random.randrange(NP),y,random.uniform(.55,.8)))
    world([(0,(.4,.3,.2)),(.5,(.95,.76,.52)),(.55,(.62,.66,.64)),(.68,(.24,.42,.62)),(1,(.07,.20,.44))],.85,[((-.5,1,.5),(1.3,.95,.55),25)]); sun((52,0,-32),5.2,(1,.82,.58),.01); fogify(210,(.86,.70,.50),12,.75); C=cam((.2,-.8,2.05),(.0,40,10.2),27)
    def fr(t):
        for e,v,p,y,sp in W:
            for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(WK[v][(p-int(round(t*12)))%NP].children,key=lambda o:o['i'])): c.data=sc.data
            y2=y+sp*t; q=(y2-3)/1.35; k=math.floor(q); u=q-k; e.location.y=y2; e.location.z=max(0,k)*.17+(.17*min(1,max(0,(u-.72)/.28)) if k>=0 else 0)
        C.location=(.2,-.8+.5*t,2.05+.05*t)
    return fr
def under(anim=''):
    """cross-section of the street: feet above, coins trapped in the soil below"""
    boot(); s=scene(bounces=4); slab=rock('slab',[(.3,(.36,.29,.20)),(.7,(.56,.47,.34))],2.2,.5,.6,.02); soil=rock('soil',[(.3,(.06,.036,.02)),(.7,(.17,.105,.06))],3,1.,.95,.05); gold=mat('coin',(.75,.42,.16),.30,Metallic=1.); random.seed(6)
    for i in range(5): box((-3.6+i*1.75+.0,1.2,-.13),(1.73,2.6,.26),slab,0,.018)
    def face(x,z): return .05*fbm(x*2.5,z*2.5,6)+.02*fbm(x*12,z*12,4)
    X,Z=np.meshgrid(np.linspace(-5,5,420),np.linspace(-2.2,-.255,150)); V=np.stack([X,-.04+.10*(1-0)*fbm(X*2.2+3,Z*2.2,6)-.06,Z],-1).reshape(-1,3); i=np.arange(X.size).reshape(X.shape); mesh('soil',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist(),soil)
    for k in range(60): x,z=random.uniform(-3,3),random.uniform(-1.6,-.34); sph(random.uniform(.015,.06),(x,-.02,z),slab if k%2 else soil,(1.3,.7,.8))
    for k in range(64):
        x=random.gauss(0,1.05); z=-.36-abs(random.gauss(0,.24)); c=cyl(.026,.006,(x,-.055,z),gold,(math.pi/2+random.uniform(-.9,.9),random.uniform(-.6,.6),0),.0015,32)
    cols=[(.52,.44,.32),(.34,.14,.08),(.15,.20,.26),(.42,.36,.20)]
    if not anim:
        for j,(x,y,p) in enumerate(((-1.7,.55,.8),(-.55,1.0,2.4),(.5,.45,3.9),(1.55,.9,5.2),(2.5,.6,1.4),(-2.7,1.1,4.4))): e=person(walk(p,33,18),male=j%2,top=cols[j%4],skirt=cols[j%4],skirtlen=.50,seed=170+j,skin=(.42,.25,.16),shoes=(.13,.07,.035),sub=1); e.location=(x,y,0); e.rotation_euler[2]=math.pi/2
    else:
        NP=16; HP=float(__import__('os').environ.get('UH','0')); print('PHASE',HP); WK=[[person(walk(2*math.pi*(k+HP)/NP,33,18),male=v%2,top=cols[v],skirt=cols[v],skirtlen=.50,seed=170+v,skin=(.42,.25,.16),shoes=(.13,.07,.035),sub=0 if v==3 else 1) for k in range(NP)] for v in range(4)]
        for q in WK:
            for e in q: ground_lock(e,True); e.location=(0,-700,0)
        W=[]
        for j,(x,y,p) in enumerate(((-1.7,.55,3),(-.55,1.0,7),(.5,.45,11),(1.55,.9,1),(2.5,.6,5),(-2.7,1.1,13),(-3.7,.5,9),(-4.8,.95,2),(-5.8,.55,6),(3.5,1.05,12),(-6.9,1.0,10),(-7.8,.5,3),(-8.9,.9,14),(-9.9,.55,8),(-11.0,1.,1),(-12.1,.5,11))): v=j%4; W.append((copies(WK[v][0],(x,y,0),math.pi/2),v,p,x))
    world([(0,(.2,.15,.1)),(.5,(.9,.72,.5)),(1,(.4,.5,.6))],.7); sun((44,0,-30),4.,(1,.82,.58),.02); light((-1.2,-1.6,-.2),46,(1,.75,.45),.3,(0,0,-.5),'AREA'); light((1.6,-1.4,-.9),18,(1,.62,.3),.4,(0,0,-.6),'AREA'); C=cam((0,-2.75,-.18),(0,0,-.12),30,8.,2.7)
    if anim:
        def fr(t):
            for e,v,p,x in W:
                for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(WK[v][(p-int(round(t*12-HP))-(1 if HP else 0))%NP].children,key=lambda o:o['i'])): c.data=sc.data
                e.location.x=x+1.25*t
            C.location=(-.10+.07*t,-2.75+.03*t,-.18)
        return fr
def coin():
    """a small bronze coin of the governor's years: plant motif, worn (own relief, not a copy)"""
    boot(); s=scene(bounces=4); brz=rock('cu',[(.35,(.20,.10,.045)),(.6,(.62,.36,.15)),(.75,(.10,.22,.16))],70,.35,.38,.0004); brz.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.9; soil=rock('soil',[(.3,(.035,.022,.013)),(.7,(.11,.07,.042))],60,1.,.95,.002)
    n=520; g=np.linspace(-1.08,1.08,n); X,Y=np.meshgrid(g,g); R=np.sqrt(X*X+Y*Y); edge=.97+.035*np.sin(3*np.arctan2(Y,X)+1)+.02*np.sin(7*np.arctan2(Y,X)); Z=np.zeros_like(X)
    dots=np.cos(np.arctan2(Y,X)*46); Z+=.045*np.exp(-((R-.84)/.025)**2)*np.clip(dots+.35,0,1)
    def seg(x0,y0,x1,y1,w,h):
        global_=None; dx,dy=x1-x0,y1-y0; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1); d=np.hypot(X-x0-t*dx,Y-y0-t*dy); return h*np.exp(-(d/w)**2)
    for a in(-.42,0,.42):
        ex,ey=math.sin(a)*.62,-.55+math.cos(a)*1.08; Z=np.maximum(Z,seg(0,-.55,ex*.62,-.55+(ey+.55)*.62,.028,.06))
        for k in range(7):
            u=.60+.40*k/6; cx,cy=ex*u,-.55+(ey+.55)*u
            for sd in(-1,1): px,py=cx+sd*.055*math.cos(a),cy-sd*.055*math.sin(a); Z=np.maximum(Z,.085*np.exp(-(((X-px)*math.cos(a)-(Y-py)*math.sin(a))/.036)**2-(((X-px)*math.sin(a)+(Y-py)*math.cos(a))/.060)**2))
    Z+=.022*fbm(X*7,Y*7,6)+.03*fbm(X*2,Y*2,3); Z=np.where(R<edge,Z+.10*np.sqrt(np.clip(1-(R/edge)**14,0,1)),-.16); r=.0085
    V=np.stack([X*r,Y*r,Z*r],-1).reshape(-1,3); i=np.arange(n*n).reshape(n,n); m=(R<edge*1.0); keep=m[:-1,:-1]&m[1:,1:]&m[:-1,1:]&m[1:,:-1]; F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1)[keep].tolist(); o=mesh('coin',V,F,brz); o.location=(0,0,.0016); o.rotation_euler=(.10,.05,.2); c=cyl(.0081,.0014,(0,0,.0011),brz,(.10,.05,0),.0003,80)
    terrain('g',-.06,.06,-.04,.08,700,lambda x,y:.0032*fbm(x*90,y*90,6)-.0022*np.exp(-(x*x+y*y)/.00012),soil)
    world([(0,(.2,.2,.2)),(1,(.35,.4,.5))],.25); light((-.05,.035,.022),.035,(1,.80,.55),.008,(0,0,0),'AREA'); light((.05,-.02,.05),.02,(.6,.75,1),.02,(0,0,0),'AREA'); cam((.003,-.022,.030),(.0002,.0004,.0022),52,22.,.0357)
def pilate():
    boot(); s=scene(bounces=4); mar=rock('mar',[(.3,(.55,.50,.43)),(.7,(.78,.74,.67))],1.2,.05,.25,.01); red=cloth((.30,.02,.025)); lime=rock('l',[(.3,(.42,.33,.22)),(.7,(.62,.52,.37))],.7,.3,.9,.04); gd=mat('gd',(1.,.68,.24),.2,Metallic=1.)
    box((0,1,-.05),(9,7,.1),mar)
    for x in(-2.3,2.3): cyl(.30,4.2,(x,3.4,2.1),mar,v=56); cyl(.42,.16,(x,3.4,.08),mar); box((x,3.4,4.25),(.9,.9,.2),mar)
    box((0,3.6,.92),(4.4,.28,.14),mar,0,.02)
    for i in range(13): x=-2.+i*.333; v,f=loft([(x,3.6,.0),(x,3.6,.18),(x,3.6,.42),(x,3.6,.72),(x,3.6,.86)],[.07,.09,.045,.07,.06],20); mesh('b',v,f,mar)
    # city in evening haze
    random.seed(2)
    for i in range(420):
        x=random.uniform(-150,150); y=random.uniform(24,260); h=random.uniform(4,8); z=-15+(y-24)*.05; box((x,y,z+h/2),(random.uniform(5,10),random.uniform(5,10),h),lime,random.uniform(-.2,.2))
    box((18,250,9),(120,60,24),lime); box((18,250,34),(24,20,28),mat('w',(.85,.78,.65),.5)); box((18,239.6,48.5),(24.6,.6,1.),gd)
    T=person(lambda a:(limb(a,'L',31,18,42),limb(a,'R',35,-4,6),leg(a,'L',4,0),leg(a,'R',-4,0)),top=(.72,.68,.60),skirt=(.72,.68,.60),skirtlen=.57,seed=55,skin=(.55,.35,.25),hair=(.09,.075,.065),age=.66,shoes=(.12,.06,.03),sub=2); T.location=(.15,2.35,0); T.rotation_euler[2]=math.pi+.12; H_=max(max(q[2] for q in o.bound_box) for o in T.children)
    # toga: a broad cloth strip wound over the left shoulder, purple border
    V=[];F=[]; n=150; m=26
    for i in range(n):
        u=i/(n-1); a=-1.2+u*7.4; z0=H_-.30-.62*(.5-.5*math.cos(a-.4)) ; 
        for j in range(m):
            w=j/(m-1); z=z0-w*(.72+.25*math.sin(a*.5)); r=.245+.045*w+.020*math.sin(j*1.4+a*2.2)+.018*math.sin(a*9+w*3); V.append((math.cos(a)*r*1.02,math.sin(a)*r*.80,z))
    for i in range(n-1):
        for j in range(m-1): k=i*m+j; F.append((k,k+1,k+m+1,k+m))
    tg=mesh('toga',V,F,cloth((.80,.76,.68))); tg.data.materials.append(cloth((.26,.015,.05))); 
    for k,p in enumerate(tg.data.polygons): p.material_index=1 if k%(m-1)<3 else 0
    q=tg.modifiers.new('s','SOLIDIFY'); q.thickness=.010; q=tg.modifiers.new('s2','SUBSURF'); q.levels=q.render_levels=1; tg.parent=T
    world([(0,(.3,.18,.1)),(.5,(1.25,.62,.26)),(.54,(.85,.50,.30)),(.64,(.35,.33,.38)),(1,(.06,.11,.22))],.95,[((.25,1,.05),(3.2,1.7,.6),90)]); sun((85,0,166),3.6,(1,.62,.34),.02); a=light((-2.5,-2,3),60,(.6,.72,1),2.,(0,2.3,1.2),'AREA'); fogify(130,(1.0,.58,.30),14,.9); cam((-.75,-1.0,1.55),(.5,3.5,1.42),36,3.5,3.4)

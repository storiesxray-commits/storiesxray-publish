from people import *
boot(); s=scene((1280,720),40,5)
pl=rock('plaster',[(.3,(.10,.085,.065)),(.7,(.26,.225,.175))],1.2,.6,.95,.03); tim=rock('tim',[(.3,(.016,.010,.006)),(.7,(.05,.032,.02))],4.,.6,.8,.02); th=rock('roof',[(.3,(.02,.015,.010)),(.7,(.06,.045,.03))],3.,.9,.95,.08)
cob=mat('cob',rough=.35); t=cob.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); v=N(t,'ShaderNodeTexVoronoi',Scale=4.6,feature='DISTANCE_TO_EDGE'); v2=N(t,'ShaderNodeTexVoronoi',Scale=4.6); L(tc.outputs['Object'],v.inputs['Vector']); L(tc.outputs['Object'],v2.inputs['Vector']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.16; L(v.outputs['Distance'],mr.inputs['Value']); mr.interpolation_type='SMOOTHSTEP'; bp=N(t,'ShaderNodeBump',Strength=1.,Distance=.05); L(mr.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); sp=N(t,'ShaderNodeSeparateColor'); L(v2.outputs['Color'],sp.inputs[0]); r=ramp(t,sp.outputs[0],[(0,(.030,.027,.024)),(1,(.10,.09,.078))]); L(r.outputs[0],b.inputs['Base Color']); n=N(t,'ShaderNodeTexNoise',Scale=.7,Detail=5.); L(tc.outputs['Object'],n.inputs[0]); mr2=N(t,'ShaderNodeMapRange'); mr2.inputs['From Min'].default_value=.35; mr2.inputs['From Max'].default_value=.62; mr2.inputs['To Min'].default_value=.06; mr2.inputs['To Max'].default_value=.6; L(n.outputs['Fac'],mr2.inputs['Value']); L(mr2.outputs[0],b.inputs['Roughness'])
terrain('st',-9,9,-3,90,300,lambda x,y:-.10*np.exp(-(x/.55)**2)+.05*fbm(x*.8,y*.8,4)+.035*np.abs(x)*.6,cob)
glow=mat('win',(0,0,0),1.,Emission_Color=(1,.42,.12,1),Emission_Strength=3.2); dk=mat('dk',(.004,.004,.005),.3); random.seed(11)
def house(sd,y,w,lit):
    x0=3.1*sd; dpt=5; hs=[2.6,2.5,2.4 if random.random()<.75 else 0]; z=0; j=0
    for k,h in enumerate(hs):
        if not h: continue
        x=x0-sd*j; box((x+sd*dpt/2,y+w/2,z+h/2),(dpt,w-.04,h),pl)
        fx=x-sd*.03
        for yy in np.linspace(y+.1,y+w-.1,max(3,int(w/1.15))): box((fx,yy,z+h/2),(.12,.17,h),tim,0,.01)
        for zz in(.09,h-.09)+((h*.45,) if k else ()): box((fx,y+w/2,z+zz),(.14,w,.18),tim,0,.01)
        if k:
            for q in range(int(w/2.4)+1):
                yy=y+.9+q*2.2; 
                if yy>y+w-.8: break
                m=glow if random.random()<lit else dk; box((fx-sd*.02,yy,z+h*.68),(.05,.62,.72),m); box((fx-sd*.05,yy,z+h*.68),(.05,.05,.74),tim); box((fx-sd*.05,yy,z+h*.68),(.05,.64,.05),tim)
                o=box((fx-sd*.04,yy+.55,z+h*.18),(.08,.13,1.5),tim); o.rotation_euler[0]=.7*random.choice((-1,1))
            for yy in np.arange(y+.25,y+w,.55): box((x-sd*(-.18),yy,z-.07),(.75,.13,.15),tim,0,.01)
        else:
            yy=y+w*.35; box((fx-sd*.04,yy,1.0),(.08,.95,2.0),tim,0,.01); box((fx-sd*.02,yy+1.5,1.45),(.05,.7,.7),dk)
        z+=h; j+=.42
    x=x0-sd*(j-.42); m=mesh('rf',[(x-sd*.45,y-.15,z-.12),(x-sd*.45,y+w+.15,z-.12),(x+sd*2.4,y+w+.15,z+2.7),(x+sd*2.4,y-.15,z+2.7),(x+sd*5.2,y-.15,z-.1),(x+sd*5.2,y+w+.15,z-.1)],[(0,1,2,3),(3,2,5,4)],th,False); q=m.modifiers.new('s','SOLIDIFY'); q.thickness=.22
    mesh('gb',[(x,y,z-.1),(x+sd*4.8,y,z-.1),(x+sd*2.4,y,z+2.6)],[(0,1,2)],pl,False); mesh('gb',[(x,y+w,z-.1),(x+sd*4.8,y+w,z-.1),(x+sd*2.4,y+w,z+2.6)],[(0,1,2)],pl,False)
for sd in(-1,1):
    y=-2.
    while y<78: w=random.uniform(4.2,6.6); house(sd,y,w,.20); y+=w+(.0 if random.random()<.8 else 1.1)
# church tower at the end of the street
box((-.6,96,13),(9,9,26),pl); mesh('sp',[(-5.4,91.2,26),(4.2,91.2,26),(4.2,100.8,26),(-5.4,100.8,26),(-.6,96,47)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],th,False); box((-.6,91.4,19),(1.6,.2,4),dk)
TL=[]
# torches
for x,y,z,p in((-2.5,8.5,2.45,120),(2.45,16.5,2.5,130),(-2.4,29,2.5,150),(2.4,43,2.5,170),(-2.3,60,2.5,200)):
    sd=1 if x>0 else -1; box((x+sd*.25,y,z-.35),(.55,.05,.05),tim); fl=loft_flame=None
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.10,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,2.1); o.data.materials.append(mat('fl',(0,0,0),1.,Emission_Color=(1,.40,.08,1),Emission_Strength=26.)); l=light((x-sd*.12,y,z+.15),p,(1,.42,.12),.12); l.visible_camera=False; TL.append((l,p))
# the cart: shrouded dead, two hooded porters, a woman in a doorway
shr=cloth((.62,.57,.48)); 
def cart(x,y,rz):
    R=[]; R.append(box((0,0,.82),(1.25,2.3,.08),tim)); 
    for sd in(-1,1):
        R.append(box((sd*.62,0,1.0),(.06,2.3,.34),tim)); bpy.ops.mesh.primitive_torus_add(major_radius=.55,minor_radius=.05,location=(sd*.76,.15,.55),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(tim); R.append(o)
        for k in range(5): o=box((sd*.76,.15,.55),(.05,.05,1.05),tim); o.rotation_euler[0]=k*math.pi/5; R.append(o)
        R.append(box((sd*.42,-1.9,.86),(.07,1.7,.07),tim))
    rr=random.Random(2)
    for i,(dx,dz,ro) in enumerate(((-.36,.02,.03),(.02,.0,-.05),(.38,.03,.04),(-.18,.26,-.10),(.2,.27,.08))):
        V=[];F=[]; P=[(-1.02,.10,.10),(-.82,.13,.13),(-.62,.10,.10),(-.40,.24,.15),(0,.22,.15),(.35,.17,.13),(.75,.12,.11),(.98,.10,.15),(1.06,.05,.06)]; n=20
        for a,(yy,rw,rh) in enumerate(P):
            for k in range(n): q=2*math.pi*k/n; V.append((math.cos(q)*rw*(1+.05*math.sin(k*3+a)),yy,math.sin(q)*rh+.02*math.sin(a*2+k)))
        for a in range(len(P)-1):
            for k in range(n): F.append((a*n+k,a*n+(k+1)%n,(a+1)*n+(k+1)%n,(a+1)*n+k))
        o=mesh('sh',V,F,shr); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2; o.location=(dx,.05,1.02+dz); o.rotation_euler=(0,0,ro); R.append(o)
        for yy in(-.55,.0,.5): bpy.ops.mesh.primitive_torus_add(major_radius=.19,minor_radius=.012,location=(dx,yy+.05,1.02+dz),rotation=(math.pi/2,0,ro)); o=bpy.context.object; o.scale=(1.1,.75,1); o.data.materials.append(tim); R.append(o)
    e=link(bpy.data.objects.new('cart',None))
    for o in R: o.parent=e
    e.location=(x,y,0); e.rotation_euler[2]=rz; return e
CT=cart(.35,8.8,.0)
def carry(a): rot(a,'spine05','x',14); limb(a,'L',34,24,30); limb(a,'R',34,24,30); leg(a,'L',26,4); leg(a,'R',-24,20); rot(a,'neck01','x',18)
def lant(a): limb(a,'L',34,8,10); limb(a,'R',10,62,28); leg(a,'L',-20,14); leg(a,'R',22,3); rot(a,'neck01','x',12)
def mourn(a): limb(a,'L',38,40,105); limb(a,'R',38,36,110); rot(a,'neck01','x',24)
NP=14
def gait(base,k,am):
    def f(a):
        base(a); s_=math.sin(2*math.pi*k/NP); c_=math.cos(2*math.pi*k/NP); leg(a,'L',stride(2*math.pi*k/NP,17)*am,max(0,-c_)*38*am); leg(a,'R',stride(2*math.pi*k/NP+math.pi,17)*am,max(0,c_)*38*am)
    return f
def carry(a): rot(a,'spine05','x',14); limb(a,'L',28,-22,12); limb(a,'R',28,-22,12); rot(a,'neck01','x',10)
from people import fist
def lant(a): limb(a,'L',34,8,10); limb(a,'R',26,50,34); fist(a,'R'); rot(a,'neck01','x',10)
AA=[person(gait(carry,k,1.),top=(.075,.055,.04),skirt=(.075,.055,.04),skirtlen=.30,pants=(.05,.04,.03),hood=(.06,.045,.035),seed=61,skin=(.55,.34,.25),shoes=(.03,.02,.015)) for k in range(NP)]
BB=[person(gait(lant,k,1.),top=(.13,.07,.04),skirt=(.13,.07,.04),skirtlen=.5,hood=(.10,.06,.04),seed=62,skin=(.55,.34,.25),shoes=(.03,.02,.015)) for k in range(NP)]
CC=person(mourn,male=0.,top=(.20,.17,.13),skirt=(.20,.17,.13),skirtlen=.58,hood=(.30,.27,.22),seed=63,skin=(.6,.38,.28),shoes=(.03,.02,.015)); CC.location=(2.15,9.0,0); CC.rotation_euler[2]=-1.0
D=[person(walk(p),top=c,skirt=c,skirtlen=.52,hood=c,seed=70+i,shoes=(.03,.02,.015)) for i,(p,c) in enumerate(((1.2,(.06,.05,.045)),(4.2,(.09,.06,.045))))]
D[0].location=(-1.2,24,0); D[1].location=(1.1,33,0); D[1].rotation_euler[2]=3.1
for e in AA+BB: e.location=(0,-300,0)
A=copies(AA[0],(.35,6.4,0)); B=copies(BB[0],(-1.35,7.0,0),.12)
LAN=box((-1.62,6.42,1.12),(.14,.14,.24),mat('lan',(0,0,0),1.,Emission_Color=(1,.5,.14,1),Emission_Strength=9.),0,.02); LL=light((-1.62,6.30,1.12),26,(1,.5,.18),.06)
_cu=bpy.data.curves.new('hnd','CURVE'); _cu.dimensions='3D'; _cu.bevel_depth=.006; _sp=_cu.splines.new('POLY'); _pt=[(-.065,0,.12),(-.055,0,.19),(-.02,0,.235),(.02,0,.235),(.055,0,.19),(.065,0,.12)]; _sp.points.add(len(_pt)-1); [setattr(a,'co',(*b,1)) for a,b in zip(_sp.points,_pt)]; _im=mat('irn',(.05,.045,.04),.5,Metallic=1.); _cu.materials.append(_im); _h=bpy.data.objects.new('hnd',_cu); link(_h); _h.parent=LAN
for _z in(-.125,.125): _b=box((0,0,0),(.165,.165,.02),_im,0,.004); _b.parent=LAN; _b.location=(0,0,_z)
def palm(e):
    b=next(o for o in e.children if o.name.startswith('body')); P=np.array([v.co[:] for v in b.data.vertices]); P=P[(P[:,2]>.55)]; tip=P[P[:,0].argmin()] if P[:,0].min()<-.45 else P[(P[:,0]<-.12)][P[(P[:,0]<-.12)][:,1].argmin()]; d=np.linalg.norm(P-tip,axis=1); return Vector(P[d<.10].mean(0))
PM=[palm(e) for e in BB]; print('palms',[tuple(round(q,2) for q in p) for p in PM[:3]])
world([(0,(.004,.006,.01)),(.5,(.055,.075,.115)),(.56,(.028,.042,.078)),(1,(.004,.008,.02))],1.,[((.10,1,.55),(.25,.32,.45),60)],1.)
m=light((3.,70,60),42000,(.45,.6,1.),6.); 
f=light((0,-1.5,5.5),70,(.35,.5,.95),3.,(0,8,.5),'AREA'); f.visible_camera=False
fogify(46,(.075,.085,.105),5,.93,('fl','win'))
C=cam((-.55,-.6,1.55),(.12,12,2.35),25,5.6,8.)

BC=CT.location.copy()
def frame(t):
    mv=-.85*t
    for e,src,x,y in((A,AA,.35,6.4),(B,BB,-1.35,7.0)):
        k=-int(round(t*12))%NP
        for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(src[k].children,key=lambda o:o['i'])): c.data=sc.data
        e.location=(x,y+mv,0)
    CT.location=BC+Vector((.012*math.sin(t*9),mv,.012*math.sin(t*13))); kk=-int(round(t*12))%NP; pw=Vector((-1.35,7.0+mv,0))+Matrix.Rotation(.12,3,'Z')@PM[kk]; LAN.location=pw+Vector((.012*math.sin(t*5.5),0,-.225)); LAN.rotation_euler=(0,.10*math.sin(t*5.5),0); LL.location=LAN.location+Vector((0,-.13,0)); LL.data.energy=26*(1+.12*math.sin(t*23)+.08*math.sin(t*37))
    for i,(q,p) in enumerate(TL): q.data.energy=p*(1+.16*math.sin(t*19+i*2)+.10*math.sin(t*31+i*5)+.06*math.sin(t*47+i))
    C.location=(-.55+.04*t,-.6+.30*t,1.55); C.rotation_euler=(Vector((.12,12,2.35-.05*t))-C.location).to_track_quat('-Z','Y').to_euler()

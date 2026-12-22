from people import *
boot(); s=scene((1280,720),24,3)
sand=rock('sand',[(.3,(.55,.36,.19)),(.7,(.70,.49,.28))],.02,.25,.95,.3)
def ripple(o): pass
GF=lambda x,y:-3+9*fbm(x*.006,y*.006,3)+.35*np.sin(y*.55+4*fbm(x*.03,y*.03,3))*np.exp(-np.abs(y)/120)*fbm(x*.02+4,y*.02,2)+14*np.clip((np.abs(x-60)-330)/250,0,1)*fbm(x*.004+2,y*.004,4,True)
terrain('d',-900,900,-20,1400,900,GF,sand)
terrain('far',-6000,6000,1600,6000,300,lambda x,y:120*fbm(x*.0009+5,y*.0009,5,True)-20,sand)
# pyramid: polished white casing, true Great Pyramid proportions 230.4 x 146.6 m, visible fine joints
cas=mat('casing',(.86,.80,.70),.32,Coat_Weight=.35,Coat_Roughness=.12); t=cas.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; g=N(t,'ShaderNodeNewGeometry'); sp=N(t,'ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); ad=N(t,'ShaderNodeMath',operation='ADD'); L(sp.outputs['X'],ad.inputs[0]); L(sp.outputs['Y'],ad.inputs[1]); cb=N(t,'ShaderNodeCombineXYZ'); L(ad.outputs[0],cb.inputs[0]); L(sp.outputs['Z'],cb.inputs[1]); br=N(t,'ShaderNodeTexBrick',Scale=1.); br.inputs['Color1'].default_value=(.90,.84,.74,1); br.inputs['Color2'].default_value=(.80,.73,.62,1); br.inputs['Mortar'].default_value=(.45,.37,.28,1); br.inputs['Mortar Size'].default_value=.035; br.inputs['Brick Width'].default_value=2.6; br.inputs['Row Height'].default_value=1.4; L(cb.outputs[0],br.inputs['Vector']); nz=N(t,'ShaderNodeTexNoise',Scale=.05,Detail=8.); L(g.outputs['Position'],nz.inputs['Vector']); mx=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=.35; L(br.outputs[0],mx.inputs['A']); r=ramp(t,nz.outputs[0],[(.3,(.75,.66,.54)),(.65,(1,1,1))]); L(r.outputs[0],mx.inputs['B']); L(mx.outputs['Result'],b.inputs['Base Color'])
gold=mat('gold',(1,.70,.25),.16,Metallic=1.)
def pyr(cx,cy,w,hh,m,cap=True,rot=.52):
    q=w/2; k=.955 if cap else 1; o=mesh('p',[(-q,-q,0),(q,-q,0),(q,q,0),(-q,q,0)]+[(a*q*(1-k),c*q*(1-k),hh*k) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,False); o.location=(cx,cy,-1); o.rotation_euler[2]=rot
    if cap: u=q*(1-k); o=mesh('c',[(-u,-u,0),(u,-u,0),(u,u,0),(-u,u,0),(0,0,hh*(1-k))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],gold,False); o.location=(cx,cy,-1+hh*k); o.rotation_euler[2]=rot
pyr(95,330,230.4,146.6,cas)
st=rock('stone',[(.3,(.42,.32,.21)),(.7,(.62,.51,.37))],.6,.5,.9,.05); wood=rock('wood',[(.3,(.10,.05,.02)),(.7,(.22,.12,.06))],4.,.4,.7,.01)
random.seed(3)
# temple wall, causeway and stacked blocks give scale
for i in range(26): box((-70+i*2.7,150+i*7,1.2),(2.5,6.8,2.6),st,-.35,.05)
for i in range(60):
    a=random.uniform(-60,150); d=random.uniform(60,230)
    for k in range(random.choice((1,1,2,3))): box((a+random.uniform(-.2,.2),d,.3+k*1.32),(2.3,1.6,1.3),st,random.uniform(-.2,.2),.06)
# hauling crew, foreground
NP=16
CY=[[person(pull(2*math.pi*k/NP),skirt=(.80,.74,.62),skirtlen=.2,seed=i,skin=c,sub=0) for k in range(NP)] for i,c in enumerate(((.30,.15,.08),(.22,.11,.06),(.34,.18,.10)))]
for q in CY:
    for e in q: e.location=(0,-500,0)
MV=[]
def gz(x,y): return 0
random.seed(5); ang=1.02; d=Vector((math.sin(ang),math.cos(ang)*.55,0)).normalized(); nrm=Vector((-d.y,d.x,0)); base=Vector((-3.4,11.5,0))
rz=math.atan2(d.x,-d.y)
import bpy as _b
dg=_b.context.evaluated_depsgraph_get()
def ground(x,y): return float(GF(np.array([[x]]),np.array([[y]]))[0,0])
def put(e,p,r=0,sc=1.): copies(e,(p.x,p.y,ground(p.x,p.y)),rz+r,sc)
for side in(-1,1):
    for i in range(7):
        p=base+d*(3.6+i*1.25+random.uniform(-.1,.1))+nrm*(side*.62+random.uniform(-.08,.08)); v_=(i*2+(side>0)+i//3)%3; ph_=random.randrange(NP); e_=copies(CY[v_][ph_],(p.x,p.y,ground(p.x,p.y)),rz+random.uniform(-.06,.06),random.uniform(.96,1.05)); MV.append((e_,v_,ph_,Vector((p.x,p.y,0))))
for side in(-1,1):
    for i in range(7):
        p=base+Vector((15,17,0))+d*(3.6+i*1.25)+nrm*side*.62; v_=(i+(side>0)*2)%3; ph_=random.randrange(NP); e_=copies(CY[v_][ph_],(p.x,p.y,ground(p.x,p.y)),rz,random.uniform(.96,1.05)); MV.append((e_,v_,ph_,Vector((p.x,p.y,0))))
z0=ground(base.x,base.y)
SL=[]
def bx(off,z,dims,m,b=.04): p=base+off; return box((p.x,p.y,z0+z),dims,m,math.atan2(d.y,d.x),b)
for k in(-.6,.6): SL.append(bx(nrm*k,.16,(4.4,.24,.28),wood))
for k in(-1.6,-.5,.6,1.7): SL.append(bx(d*k,.36,(.2,1.7,.14),wood))
SL.append(bx(Vector((0,0,0)),1.18,(2.7,1.5,1.5),st,.06))
cu=bpy.data.curves.new('r','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.028
for side in(-1,1):
    sp=cu.splines.new('POLY'); sp.points.add(1); p=base+d*2.1+nrm*side*.45; q=base+d*12.6+nrm*side*.42; sp.points[0].co=(p.x,p.y,z0+.42,1); sp.points[1].co=(q.x,q.y,ground(q.x,q.y)+1.05,1)
SL.append(link(bpy.data.objects.new('r',cu))); cu.materials.append(mat('rope',(.42,.30,.16),.95))
_b2=base; base=base+Vector((15,17,0)); z0=ground(base.x,base.y); SL.append(bx(Vector((0,0,0)),1.18,(2.7,1.5,1.5),st,.06)); SL.append(bx(nrm*.6,.16,(4.4,.24,.28),wood)); SL.append(bx(nrm*-.6,.16,(4.4,.24,.28),wood)); base=_b2
# second crew and scattered workers farther off
wk=[person(walk(p),skirt=(.80,.74,.62),skirtlen=.2,seed=20+i,skin=(.28,.14,.075),sub=0) for i,p in enumerate((.5,1.6,3.6,5.))]
for e in wk: e.location=(0,-500,0)
WK=[]
for i in range(110):
    x=random.uniform(-50,130); y=random.uniform(30,200); copies(wk[i%4],(x,y,ground(x,y)),random.uniform(0,6.28))
world([(0,(.42,.30,.18)),(.5,(.86,.70,.50)),(.53,(.66,.66,.62)),(.60,(.33,.50,.68)),(.8,(.10,.25,.52)),(1,(.05,.15,.38))],.9,[((-.9,.35,.3),(1.3,.9,.5),30)])
sun((62,0,-78),7.5,(1,.78,.52),.009)
C=cam((1.5,0,1.35),(17,60,14.5),25)

fogify(1500,(.86,.66,.44),20,.9)
SB=[o.location.copy() for o in SL]
def frame(t):
    mv=d*(.62*t)
    for o,b in zip(SL,SB): o.location=b+mv+Vector((0,0,ground(base.x+mv.x,base.y+mv.y)-ground(base.x,base.y)))
    for e,v_,ph,p in MV:
        k=(ph+int(round(t*12)))%NP; src=CY[v_][k].children; q=p+mv
        for c,sc in zip(sorted(e.children,key=lambda o:o['i']),sorted(src,key=lambda o:o['i'])): c.data=sc.data
        e.location=(q.x,q.y,ground(q.x,q.y))
    C.location=(1.5-.9*t*.35,.0+.55*t,1.30+.10*t); C.rotation_euler=(Vector((17-1.1*t,60,9.8+.5*t))-C.location).to_track_quat('-Z','Y').to_euler()

from creature import *
boot(); s=scene((1280,720),24,4)
gr=rock('gr',[(.3,(.030,.026,.012)),(.7,(.085,.075,.035))],.5,.6,.95,.15); leaf=mat('leaf',(.020,.045,.018),.75,Transmission_Weight=0.); bark=rock('bark',[(.3,(.04,.024,.014)),(.7,(.10,.065,.04))],3,.6,.9,.05)
def gfn(x,y):
    riv=np.exp(-((x-6-14*np.sin(y*.030+.4))/(9+y*.03))**2); return .8*fbm(x*.06,y*.06)+.12*fbm(x*.6,y*.6,4)-.35-1.6*riv+np.clip((y-170)/300,0,1)**1.3*70*fbm(x*.006,y*.006,5)
terrain('g',-260,260,-4,520,800,gfn,gr)
wat=mat('wat',(.015,.02,.018),.03,IOR=1.33); t=wat.node_tree; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=1.1,Detail=5.); t.links.new(tc.outputs['Object'],n.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.07,Distance=.12); t.links.new(n.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
mesh('w',[(-300,-10,-.45),(300,-10,-.45),(300,600,-.45),(-300,600,-.45)],[(0,1,2,3)],wat)
T=[tree(h,leaf,bark,i) for i,h in enumerate((24,19,28))]
for q in T: q.location=(0,-900,0)
def dup(o,loc,rz,sc=1.):
    k=o.copy(); link(k); k.location=loc; k.rotation_euler[2]=rz; k.scale=(sc,)*3
    for c in o.children: d=c.copy(); link(d); d.parent=k
    return k
random.seed(6)
for i in range(330):
    x=random.uniform(-230,230); y=random.uniform(55,420); rx=6+14*math.sin(y*.030+.4)
    if abs(x-rx)<17+y*.06+(30 if y<95 else 0): continue
    dup(T[i%3],(x,y,float(gfn(np.array([[x]]),np.array([[y]]))[0,0])-.3),random.uniform(0,6),random.uniform(.7,1.25))
for x,y,k in((-17,24,0),(-23,33,2),(27,38,1),(33,30,0)): dup(T[k],(x,y,-.6),k*2.,1.)
HM=hide('edm',(.17,.115,.06),(.42,.33,.20)); NG=26
E=[edmonto(i,HM) for i in range(3)]; WG=[edmonto(0,HM,.07,gait=2*math.pi*k/NG,tail=.35*math.sin(2*math.pi*k/NG)) for k in range(NG)]; GR=[edmonto(1,HM,.05,up=u*u*(3-2*u),tail=.25*math.sin(u*5)) for u in np.linspace(0,1,17)]
for q in E+WG+GR: q.location=(0,-900,0)
WL=[]
for x,y,rz,k,sc in((-3.5,19,.35,1,1.),(8.5,27,2.8,0,1.),(-9.5,36,.15,2,1.),(1.5,46,.6,0,.95),(16,55,2.9,1,1.),(-4,66,.2,0,.55),(6,78,3.0,2,1.),(-17,58,.4,0,1.),(24,84,2.7,0,1.),(-9,96,.1,1,1.)):
    o=dup(E[k] if k else WG[0],(x,y,float(gfn(np.array([[x]]),np.array([[y]]))[0,0])-.05),rz,sc)
    if (x,y)==(-3.5,19): HERO=o; o.data=GR[0].data
    elif k==0: WL.append((o,x,y,rz,sc,random.randrange(NG)))
# ferns in the foreground
fv=[];ff=[]
for i in range(150):
    bx,by=random.uniform(-9,9),random.uniform(1.6,9); 
    if abs(bx)<2.2 and by<6: continue
    bz=float(gfn(np.array([[bx]]),np.array([[by]]))[0,0])
    if bz<-.42: continue
    for k in range(11):
        a=random.uniform(0,6.28); l=random.uniform(.5,1.); 
        for j in range(12):
            u=j/12; c=np.array((bx+math.cos(a)*l*u,by+math.sin(a)*l*u,bz+l*(1.0*u-.85*u*u))); w=l*.16*math.sin(math.pi*min(1,u*.9+.1)); sd=np.array((-math.sin(a),math.cos(a),0)); q=np.array((math.cos(a),math.sin(a),.1))*l*.03
            for s_ in(-1,1): b=len(fv); fv+=[c-q,c+q,c+sd*s_*w+q*1.5-np.array((0,0,w*.35))]; ff.append((b,b+1,b+2))
mesh('fern',fv,ff,mat('fern',(.035,.075,.02),1.,Specular_IOR_Level=.05),False)
world([(0,(.10,.07,.04)),(.5,(.95,.60,.30)),(.53,(.62,.50,.38)),(.62,(.26,.34,.40)),(1,(.05,.11,.20))],.75,[((.10,1,.085),(5.,2.7,1.),420),((.10,1,.085),(1.3,.75,.33),22)])
sun((84.5,0,174.3),5.5,(1,.66,.36),.012)
C=cam((0,0,1.75),(1.4,30,3.4),30)

fogify(120,(.93,.60,.31),9,.96)
_w=[n for n in wat.node_tree.nodes if n.type=='TEX_NOISE'][0]; _w.noise_dimensions='4D'
def frame(t):
    _w.inputs['W'].default_value=t*.9
    for o,x,y,rz,sc,ph in WL:
        k=(ph+int(round(t*12)))%NG; o.data=WG[k].data; x2=x+math.cos(rz)*1.15*t*sc; y2=y+math.sin(rz)*1.15*t*sc; o.location=(x2,y2,float(gfn(np.array([[x2]]),np.array([[y2]]))[0,0])-.05)
    u=min(1,max(0,(t-2.6)/1.25)); HERO.data=GR[int(round(u*16))].data
    C.location=(-.35+.22*t,.25*t,1.62+.06*t); C.rotation_euler=(Vector((1.0+.12*t,30,3.5))-C.location).to_track_quat('-Z','Y').to_euler()

from people import *
def loft(pts,rad,n=20,cl=True):
    """pts (k,3) centres, rad (k,2) half-widths (side, vertical); smooth-resampled tube"""
    P=np.array(pts,float); R=np.array(rad,float); 
    if R.ndim==1: R=np.stack([R,R],1)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=max(24,len(P)*7); u=np.linspace(0,d[-1],m)
    def sp(y):
        k=np.gradient(y,d); i=np.clip(np.searchsorted(d,u,side='right')-1,0,len(d)-2); h=d[i+1]-d[i]; t=(u-d[i])/h; return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h*k[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h*k[i+1]
    Q=np.stack([sp(P[:,j]) for j in range(3)],1); W=np.maximum(np.stack([sp(R[:,j]) for j in range(2)],1),.004); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    V=[];F=[]
    for i in range(m):
        s_=np.cross(T[i],(0,0,1)) if abs(T[i][2])<.93 else np.cross(T[i],(1,0,0))*-1; s_=np.array(s_); s_/=np.linalg.norm(s_); 
        if abs(s_[1])>.3 and s_[1]<0: s_=-s_
        w=np.cross(s_,T[i]); 
        for k in range(n): a=2*math.pi*k/n; V.append(Q[i]+s_*math.cos(a)*W[i,0]+w*math.sin(a)*W[i,1])
    for i in range(m-1):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    F.append(tuple(range(n))[::-1]); F.append(tuple((m-1)*n+k for k in range(n))); return V,F
def fuse(parts,name,mt,voxel=.05,smooth=6,disp=None):
    V=[];F=[]
    for v,f in parts: o=len(V); V+=v; F+=[tuple(q+o for q in g) for g in f]
    ob=mesh(name,V,F,mt); r=ob.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True; q=ob.modifiers.new('s','SMOOTH'); q.iterations=smooth; q.factor=.6
    bpy.context.view_layer.update(); nm=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data=nm; nm.shade_smooth(); return ob
def hide(name,a,b,stripe=True,sc=1.):
    m=mat(name,rough=.62); t=m.node_tree; L=t.links.new; bs=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',Scale=1.1*sc,Detail=8.); L(tc.outputs['Object'],n.inputs[0]); sp=N(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); mr=N(t,'ShaderNodeMapRange'); L(sp.outputs['Z'],mr.inputs['Value']); mr.inputs['From Min'].default_value=1.; mr.inputs['From Max'].default_value=3.2; ad=N(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(n.outputs['Fac'],ad.inputs[0]); ad.inputs[1].default_value=.9; L(mr.outputs[0],ad.inputs[2]); r=ramp(t,ad.outputs[0],[(.35,b),(.95,a),(1.25,[q*.45 for q in a])]); L(r.outputs[0],bs.inputs['Base Color'])
    v=N(t,'ShaderNodeTexVoronoi',Scale=17.*sc); L(tc.outputs['Object'],v.inputs['Vector']); w=N(t,'ShaderNodeTexNoise',Scale=3.*sc,Detail=6.,Distortion=1.); L(tc.outputs['Object'],w.inputs[0]); a2=N(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(w.outputs['Fac'],a2.inputs[0]); a2.inputs[1].default_value=2.2; L(v.outputs['Distance'],a2.inputs[2]); bp=N(t,'ShaderNodeBump',Strength=.6,Distance=.05); L(a2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal']); return m
def edmonto(pose=0,mt=None,vox=.055,gait=None,up=None,tail=0.):
    """Edmontosaurus, about 11 m long, walking on all fours; faces +X"""
    h=[(3.55,0,2.55),(3.2,0,2.35)][0]; hd={0:(3.9,2.75),1:(3.7,.62),2:(3.6,3.55)}[pose]; hx,hz=hd; nk={0:(2.95,2.62),1:(3.05,1.45),2:(2.75,3.0)}[pose]
    if up is not None: L_=lambda a,b:a+(b-a)*up; hx,hz=L_(3.7,3.55),L_(.62,3.75); nk=(L_(3.05,2.75),L_(1.45,3.05)); hd=(hx,hz)
    P=[loft([(-6.6,tail,1.95),(-5.2,.12+tail*.5,2.02),(-3.4,.1+tail*.15,2.25),(-1.7,0,2.45),(-.4,0,2.50),(.9,0,2.25),(1.9,0,2.05),(2.45,0,2.12 if pose!=1 else 1.85),(nk[0],0,nk[1]),(hx-.12,0,hz)],[(.03,.05),(.13,.30),(.28,.55),(.62,.88),(.84,1.08),(.88,1.05),(.62,.82),(.36,.52),(.21,.34),(.17,.25)])]
    dz={0:-.10,1:-.62,2:-.02}[pose]; ex={0:1.,1:.62,2:1.}[pose]
    if up is not None: dz=L_(-.62,-.03); ex=L_(.62,1.)
    P.append(loft([(hx-.3,0,hz+.04),(hx+.05,0,hz+.08),(hx+.42*ex,0,hz+.02+dz*.5),(hx+.72*ex,0,hz-.08+dz),(hx+.95*ex,0,hz-.14+dz*1.35)],[(.17,.22),(.20,.25),(.15,.17),(.17,.10),(.19,.05)]))
    ph=[.35,-.45,-.35,.4] if pose!=1 else [.1,-.25,.15,-.1]; lf=[0]*4
    if gait is not None: ph=[.42*math.sin(gait+q) for q in(0,math.pi,math.pi*1.5,math.pi*.5)]; lf=[max(0,math.cos(gait+q))*.34 for q in(0,math.pi,math.pi*1.5,math.pi*.5)]
    for s,f,l_ in((1,ph[0],lf[0]),(-1,ph[1],lf[1])):
        y=.62*s; P.append(loft([(-.55,y*.7,2.35),(-.30+f*.45+l_*.5,y,1.55+l_*.25),(-.75+f*.9,y,.80+l_*.8),(-.62+f*1.35,y,.20+l_),(-.25+f*1.35,y,.10+l_*.7)],[(.40,.62),(.27,.40),(.17,.22),(.17,.17),(.24,.10)]))
    for s,f,l_ in((1,ph[2],lf[2]),(-1,ph[3],lf[3])):
        y=.50*s; P.append(loft([(1.75,y*.7,1.95),(1.50+f*.3,y,1.30+l_*.3),(1.80+f*.7,y,.60+l_*.7),(1.80+f*.95,y,.12+l_),(1.98+f*.95,y,.06+l_*.8)],[(.22,.36),(.13,.19),(.085,.11),(.08,.08),(.11,.05)]))
    return fuse(P,'edm',mt or hide('edm',(.17,.115,.06),(.42,.33,.20)),vox)
def trex(mt=None,vox=.06,mouth=.35):
    """Tyrannosaurus, about 12 m long, faces +X"""
    P=[loft([(-6.8,0,3.0),(-5.2,.15,2.95),(-3.4,.1,2.95),(-1.6,0,3.0),(-.2,0,2.95),(1.3,0,2.75),(2.5,0,3.0),(3.2,0,3.55),(3.75,0,3.95)],[(.04,.05),(.18,.24),(.36,.48),(.62,.80),(.80,1.05),(.82,1.10),(.60,.78),(.46,.56),(.42,.48)])]
    P.append(loft([(3.55,0,4.02),(4.05,0,4.12),(4.6,0,4.02),(5.15,0,3.92),(5.42,0,3.84)],[(.42,.40),(.47,.42),(.30,.32),(.24,.24),(.15,.13)])); m=mouth
    P.append(loft([(3.75,0,3.70),(4.3,0,3.58-m*.35),(4.85,0,3.52-m*.75),(5.2,0,3.55-m*.95)],[(.38,.24),(.32,.17),(.21,.12),(.12,.07)]))
    for s,f in((1,.55),(-1,-.6)):
        y=.62*s; P.append(loft([(-.1,y*.7,2.75),(.35+f*.6,y,1.85),(-.35+f*1.0,y,.95),(-.05+f*1.45,y,.22),(.35+f*1.45,y,.10),(.75+f*1.45,y*1.05,.06)],[(.44,.74),(.34,.46),(.18,.22),(.16,.17),(.26,.10),(.12,.05)]))
    for s in(1,-1): P.append(loft([(2.15,.5*s,2.35),(2.35,.62*s,2.02),(2.62,.6*s,2.08)],[(.10,.12),(.06,.07),(.03,.03)]))
    o=fuse(P,'trex',mt or hide('trex',(.10,.065,.04),(.30,.21,.13)),vox)
    tm=mat('tooth',(.75,.66,.48),.3)
    for s in(1,-1):
        for k in range(11):
            u=k/10; x=4.12+u*1.12; w=.40-.24*u; L_=.12+.09*math.sin(u*9+1)**2; z=3.80+.02*u; bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.032,depth=L_*1.5,location=(x,s*w,z-L_*.5),rotation=(math.pi,0,0)); q=bpy.context.object; q.data.materials.append(tm); q.parent=o
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(4.12,s*.42,4.30)); q=bpy.context.object; q.data.materials.append(mat('eye',(.9,.45,.05),.05,Emission_Color=(1,.4,.05,1),Emission_Strength=.15)); q.parent=o
    return o
def tree(h=22,mt=None,mb=None,seed=0):
    """conifer: trunk + drooping branch sprays"""
    r=random.Random(seed); V=[];F=[]; 
    tv,tf=loft([(0,0,-.5),(.1,0,h*.5),(0,0,h)],[h*.017,h*.010,.02],8); t=mesh('trunk',tv,tf,mb)
    z=h*.16
    while z<h*.985:
        k=1-z/h; L=h*.19*k**.75+.25
        for i in range(r.randint(7,10)):
            a=r.uniform(0,6.283); l=L*r.uniform(.7,1.12); dr=np.array((math.cos(a),math.sin(a),0)); sd=np.array((-dr[1],dr[0],0)); n=9
            for j in range(n):
                u=(j+.7)/n; c=np.array((0,0,z))+dr*l*u+np.array((0,0,-.42*l*u*u+.10*l*u)); wd=l*.30*(1-u*.75)
                for s in(-1,1): b=len(V); e=c+sd*s*wd+dr*wd*.55+np.array((0,0,-.18*wd+r.uniform(-.05,.05)*l)); q=dr*l*.075; V+=[c-q,c+q,e]; F.append((b,b+1,b+2))
        z+=max(.22,h*.022)*(.6+.8*k)
    lv=mesh('leaves',V,F,mt,False); lv.parent=t; return t

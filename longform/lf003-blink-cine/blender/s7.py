from kit import *
import s4, bpy, math, random
def go(mode):
    """the space scenes in motion: the blast grows, worlds collide, the Moon drifts, the frozen Earth turns"""
    keep={}; olds=s4.cam
    def cc(*a,**k): keep['c']=(a,k); return olds(*a,**k)
    s4.cam=cc; s4.space(mode); s4.cam=olds; sc=bpy.context.scene; bpy.context.view_layer.update(); C=sc.camera; C0=C.location.copy(); aim=Vector(keep['c'][0][1]); O=list(bpy.data.objects); eo=lambda x:1-(1-min(1,max(0,x)))**2.2
    def push(t,k): C.location=C0+(aim-C0)*(k*t); C.rotation_euler=(aim-C.location).to_track_quat('-Z','Y').to_euler()
    if mode=='impact':
        la,lo=math.radians(21.3),math.radians(-89.5); X=Vector((math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la))); T1=X.cross(Vector((0,0,1))).normalized(); T2=X.cross(T1).normalized(); J=[o for o in O if o.name.split('.')[0]=='j']; RG=[o for o in O if o.type=='CURVE']; fl=min((o for o in O if o.type=='MESH' and o.name.startswith('Sphere')),key=lambda o:(o.location-X*10.02).length); r=random.Random(3); jt=[(o,r.uniform(.75,1.25)) for o in J]; P=X*10.03; [setattr(o,'visible_shadow',False) for o in J+RG+[fl]]; print('parts',len(J),len(RG))
        def fr(t):
            u=eo(t/3.4)
            for o,k in jt: s=(.22+.95*u)*k; o.scale=(s,)*3; o.location=P*(1-s)
            for i,o in enumerate(RG):
                w=(.55+1.05*i+1.25*u*1.6)/10
                for q,p in enumerate(o.data.splines[0].points): a=2*math.pi*q/96; v=(X*math.cos(w)+(T1*math.cos(a)+T2*math.sin(a))*math.sin(w))*10.09; p.co=(*v,1)
            fl.scale=(1.25-.35*u,)*3; push(t,.022)
    elif mode=='crash':
        D=Vector((.72,-.42,.55)).normalized(); c=D*9.3; A=min((o for o in O if o.type=='MESH'),key=lambda o:o.location.length); B=min((o for o in O if o.type=='MESH' and o is not A and max(o.dimensions)>8),key=lambda o:(o.location-D*13.6).length); S=[(o,o.location.copy()) for o in O if o.type=='MESH' and o not in(A,B)]; print('parts',len(S))
        def fr(t):
            u=eo(t/3.6); B.location=D*(14.3-1.15*t/3.); B.rotation_euler=(0,0,.05*t); A.rotation_euler=(0,0,.03*t)
            for o,l in S:
                q=l-c; near=q.length<5.; o.location=c+q*((.86+.16*u) if near else (.42+.68*u))
            push(t,.018)
    elif mode=='moon':
        E=[o for o in O if o.type=='MESH' and max(o.dimensions)>5]; M=[o for o in O if o.type=='MESH' and 1.2<max(o.dimensions)<2.5][0]; L0=M.location.copy(); R=[(o,o.rotation_euler.copy()) for o in E]
        def fr(t):
            for o,e in R: o.rotation_euler=(e[0],e[1],e[2]+.05*t)
            M.location=L0+Vector((-1.7+.56*t,0,(-1.7+.56*t)*.118)); M.rotation_euler[2]=1.7+.03*t
    else:
        E=[o for o in O if o.type=='MESH' and max(o.dimensions)>10]; R=[(o,o.rotation_euler.copy()) for o in E]
        def fr(t):
            for i,(o,e) in enumerate(R): o.rotation_euler=(e[0],e[1],e[2]+(.040+.012*i)*t)
            push(t,.01)
    return fr

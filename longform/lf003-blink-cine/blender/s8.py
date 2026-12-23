import sys; sys.path.insert(0,'/tmp/b')
def london():
    import a_london as A
    return A.frame
def viking():
    import a_viking as A
    return A.frame
def river():
    """tight on the water: the river slows, stops, and runs backward"""
    src=open('/tmp/b/a_dino.py').read(); src=src[:src.index('fogify(')].replace("NG=26","NG=1").replace("0,1,17","0,1,2"); g={}; exec("from creature import *",g); exec(src.replace("from creature import *",""),g)
    import bpy, math, random, numpy as np
    from mathutils import Vector
    R=random.Random(12); box,mat,mesh,loft=g['box'],g['mat'],g['mesh'],g['loft']; from s4 import sph; gfn=g['gfn']; br=g['bark']; foam=mat('foam',(.62,.52,.40),.8); lf=mat('dl',(.10,.075,.03),.8)
    rx=lambda y:6+14*math.sin(y*.030+.4); D=[]
    for i in range(420):
        k=i%7; y0=2+38*R.random()**1.5; off=R.uniform(-1,1)*(4.2+y0*.03)
        if k==0: L_=R.uniform(.6,2.2); v,f=loft([(0,-L_/2,0),(R.uniform(-.10,.10),0,.05),(0,L_/2,.02)],[.035,.055,.02],10); o=mesh('br',v,f,br)
        elif k<7: s_=R.uniform(.06,.15); o=mesh('lf',[(-s_*.35,-s_,0),(s_*.35,-s_,.01),(s_*.5,s_*.2,.02),(0,s_*1.3,.0),(-s_*.5,s_*.2,.01)],[(0,1,2,3,4)],lf,False)
        else: o=sph(R.uniform(.03,.075),(0,0,0),foam,(1.3,4.5,.22))
        D.append((o,y0,off,R.uniform(0,6.28),R.uniform(.8,1.2)))
    w=g['wat'].node_tree; nz=[n for n in w.nodes if n.type=='TEX_NOISE'][0]; nz.noise_dimensions='4D'; bp=[n for n in w.nodes if n.type=='BUMP'][0]; bp.inputs['Strength'].default_value=.16; mp=w.nodes.new('ShaderNodeMapping'); tc=[n for n in w.nodes if n.type=='TEX_COORD'][0]; w.links.new(tc.outputs['Object'],mp.inputs[0]); w.links.new(mp.outputs[0],nz.inputs['Vector']); mp.inputs['Scale'].default_value=(1.5,.55,1.)
    for o in bpy.data.objects:
        if o.data is not None and any(o.data==e.data for e in g['E']+g['WG']+g['GR']) and o.location.y>0 and o.location.y<30: o.location=(o.location.x-40,-200,0)
    g['fogify'](120,(.93,.60,.31),9,.96); C=g['cam']((rx(0)-3.6,-1.2,1.35),(rx(11)-.8,11,-.9),30)
    def travel(t):    # metres along the river: it carries on, stops at 1.0 s, comes back faster and faster
        return -2.6*t+1.3*t*t if t<1. else -1.3+2.0*(t-1.)**2
    def fr(t):
        s=travel(t); mp.inputs['Location'].default_value=(0,-s*.55,0); nz.inputs['W'].default_value=t*.5; k=min(1,max(0,(t-1.)/1.6))
        for o,y0,off,ph,sp in D: y=2+((y0-2+s*sp)%39); o.location=(rx(y)+off,y,-.43+.018*math.sin(t*3+ph)+.03*k*math.sin(t*6+ph)); o.rotation_euler=(.06*math.sin(t*2+ph),.05*math.sin(t*2.4+ph),-math.atan(.42*math.cos(y*.030+.4))+.5*math.sin(ph)+.08*s*(1 if ph>3 else -1))
        C.location=(rx(0)-3.6,-1.2+.10*t,1.35-.03*t)
    return fr

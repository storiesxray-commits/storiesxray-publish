from kit import *
import bpy, math, random, importlib
def drift(src,amp='.05',rotd='9',*a):
    """microscopic scenes: every body floats, turns and breathes on its own; the loop closes after 3 s"""
    m,f=src.split('.'); getattr(importlib.import_module(m),f)(*a); bpy.context.view_layer.update(); amp=float(amp); rd=math.radians(float(rotd)); r=random.Random(4); cam_=bpy.context.scene.camera; L=[]
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and not o.parent and o.location.y>-40 and max(o.dimensions)<60 and o.data.name not in('fogbox',) and 'fog' not in o.name.lower() and max(o.dimensions)>1e-4: L.append((o,o.location.copy(),o.rotation_euler.copy(),[r.uniform(0,6.28) for _ in range(6)],[r.choice((1,1,2)) for _ in range(3)]))
    print('drift',len(L)); 
    # bodies that touch move together: neighbours share the phase
    for i,(o,l,e,p,k) in enumerate(L):
        for (o2,l2,_,p2,k2) in L[:i]:
            if (l-l2).length<.55*(max(o.dimensions)+max(o2.dimensions))*.5: p[:]=p2; k[:]=k2; break
    C0=cam_.location.copy()
    def fr(t):
        w=2*math.pi*t/3.
        for o,l,e,p,k in L: s=min(1.,max(o.dimensions)*3) if False else 1.; o.location=l+Vector((amp*math.sin(k[0]*w+p[0]),amp*.6*math.sin(k[1]*w+p[1]),amp*math.sin(k[2]*w+p[2])))
    return fr

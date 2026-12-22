import sys; sys.path.insert(0,'/tmp/b')
from hum import *
boot(); h=human(gender=0.0,age=0.5,weight=0.45,muscle=0.5,proportions=0.7,caucasian=0.6,african=0.2,asian=0.2)
print(h.name,len(h.data.vertices),h.dimensions[:],[g.name for g in h.vertex_groups][:200])
dg=bpy.context.evaluated_depsgraph_get(); m=h.evaluated_get(dg).to_mesh(); v=np.array([q.co[:] for q in m.vertices]); 
def grp(n):
    i=h.vertex_groups[n].index; return np.array([k for k,q in enumerate(h.data.vertices) if any(g.group==i and g.weight>.5 for g in q.groups)])
for g in h.vertex_groups:
    if 'eye' in g.name.lower() or 'lash' in g.name.lower(): i=grp(g.name); print(g.name,len(i), v[i].min(0).round(3) if len(i) else '', v[i].max(0).round(3) if len(i) else '')

import sys,importlib; sys.path.insert(0,'/tmp/b'); mod,fn=sys.argv[1].split('.'); ts=[float(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]; m=importlib.import_module(mod); import bpy,cv2,numpy as np,OpenEXR
f=getattr(m,fn)(*sys.argv[4:]); s=bpy.context.scene; s.render.resolution_x=640; s.render.resolution_y=360; s.cycles.samples=6; s.cycles.adaptive_threshold=.2; im=s.render.image_settings; im.file_format='OPEN_EXR'; im.color_depth='16'
f(0); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and o.matrix_world.translation.y<-90: o.hide_render=True
import time,film; o=[]
for t in ts: a=time.time(); f(t); s.render.filepath='/tmp/b/_q.exr'; bpy.ops.render.render(write_still=True); c=film.exr('/tmp/b/_q.exr'); import post; o.append(post.finish(post.bloom(c),exp=float(__import__('os').environ.get('EX','1')))); print('Q',t,round(time.time()-a,1),flush=True)
while len(o)%3:o.append(o[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)])[...,::-1],[1,90])

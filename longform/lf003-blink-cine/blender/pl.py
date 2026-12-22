import sys,importlib,time,os
sys.path.insert(0,'/tmp/b'); mod,fn=sys.argv[1].split('.'); args=[]; res=int(sys.argv[2]) if len(sys.argv)>2 else 1600; spp=int(sys.argv[3]) if len(sys.argv)>3 else 28; name=sys.argv[4] if len(sys.argv)>4 else fn; args=sys.argv[5:]
m=importlib.import_module(mod); import bpy
f=getattr(m,fn)(*args); s=bpy.context.scene; s.render.resolution_x=res; s.render.resolution_y=res*9//16; s.cycles.samples=spp; s.cycles.adaptive_threshold=.05
if callable(f): f(.8)
os.makedirs('/tmp/b/P',exist_ok=True); from kit import out; t=time.time(); out('/tmp/b/P/'+name); print('PL',name,round(time.time()-t,1),s.camera.data.lens,flush=True)

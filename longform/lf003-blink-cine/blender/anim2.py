import sys,importlib,os,time
sys.path.insert(0,'/tmp/b'); mod,fn=sys.argv[1].split('.'); T1=float(sys.argv[2]); res=int(sys.argv[3]); spp=int(sys.argv[4]); name=sys.argv[5] if len(sys.argv)>5 else fn; os.environ['UH']='.5' if name.endswith('_h') else '0'; m=importlib.import_module(mod); import bpy
f=getattr(m,fn)(*sys.argv[6:]); s=bpy.context.scene; s.render.resolution_x=res; s.render.resolution_y=res*9//16; s.cycles.samples=spp; s.cycles.adaptive_threshold=.10; s.render.use_persistent_data=True; d=f'/tmp/b/f/{name}'; os.makedirs(d,exist_ok=True); im=s.render.image_settings; im.file_format='OPEN_EXR'; im.color_depth='16'; im.exr_codec='DWAA'
T0=0
f(0); bpy.context.view_layer.update(); h_=[o for o in bpy.data.objects if o.type in('MESH','CURVE') and o.matrix_world.translation.y<-90]
for o in h_: o.hide_render=True; o.hide_viewport=True
print('hidden',len(h_),flush=True)
HALF=name.endswith('_h')
for i in range(round(T1*12)+(0 if HALF else 1)):
    p=f'{d}/{i:04d}.exr'
    if os.path.exists(p): continue
    t=time.time(); f((i+.5*HALF)/12); s.render.filepath=p[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'.tmp.exr',p); print('F',name,i,round(time.time()-t,1),flush=True)
print('DONE',name,flush=True)

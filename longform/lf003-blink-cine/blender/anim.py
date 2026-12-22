import sys,importlib,os,time
sys.path.insert(0,'/tmp/b'); name=sys.argv[1]; T0,T1,fps=float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); res=int(sys.argv[5]); spp=int(sys.argv[6]); part=int(sys.argv[7]) if len(sys.argv)>7 else 0; parts=int(sys.argv[8]) if len(sys.argv)>8 else 1
m=importlib.import_module('a_'+name); import bpy
s=bpy.context.scene; s.render.resolution_x=res; s.render.resolution_y=res*9//16; s.cycles.samples=spp; s.cycles.adaptive_threshold=.08
os.makedirs(f'/tmp/b/f/{name}',exist_ok=True); s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='DWAA'
n=round((T1-T0)*fps)
for i in range(n):
    p=f'/tmp/b/f/{name}/{i:04d}.exr'
    if i%parts!=part or os.path.exists(p): continue
    t=time.time(); m.frame(T0+i/fps); s.render.filepath=p[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'.tmp.exr',p); print('F',i,round(time.time()-t,1),flush=True)
print('DONE',name,flush=True)

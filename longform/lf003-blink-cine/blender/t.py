import bpy,time
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=24; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4
s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.filepath='/tmp/b/a.png'
m=bpy.data.materials.new('m'); m.use_nodes=True; bpy.data.objects['Cube'].data.materials.append(m)
t=time.time(); bpy.ops.render.render(write_still=True); print('CYC',time.time()-t)
print([a for a in dir(bpy.ops.mesh) if 'ocean' in a or 'landscape' in a], bpy.app.version_string)

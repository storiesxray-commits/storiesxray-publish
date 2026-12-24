"""Bakes real cloth (Blender's solver) once and keeps the vertices: engine/blender/assets/{bed,pillow}.npz
  python3 engine/blender/cloth_bake.py bed|pillow
bed    - a sheet gathered from its edges over a mattress, with a phone-shaped weight pressing the middle flat: true folds
pillow - an inflated, slightly collapsed pillowcase"""
import bpy, sys, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import xrb
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"); os.makedirs(OUT, exist_ok=True); what = sys.argv[1]; xrb.reset(); sc = bpy.context.scene
def collide(o, fr=20): o.modifiers.new("c", "COLLISION"); o.collision.cloth_friction = fr; o.collision.thickness_outer = .012
if what == "bed":
    N = 230; S = 8.4; NF = 95
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=N, y_subdivisions=N, size=S, location=(0, 0, .10)); o = bpy.context.object; co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); rg = np.random.RandomState(4)
    for k in range(26): a = rg.uniform(0, 6.28); q = rg.uniform(.8, 4.5); co[:, 2] += .012 * np.sin(q * (co[:, 0] * np.cos(a) + co[:, 1] * np.sin(a)) + rg.uniform(0, 6))
    co[:, 2] += rg.uniform(-.004, .004, len(co)); o.data.vertices.foreach_set("co", co.ravel())
    edge = np.maximum(abs(co[:, 0]), abs(co[:, 1])) > S / 2 - .03; vg = o.vertex_groups.new(name="pin"); vg.add([int(i) for i in np.where(edge)[0]], 1, "REPLACE")
    o.shape_key_add(name="b"); k = o.shape_key_add(name="in"); c2 = co.copy(); c2[:, 0] *= .885; c2[:, 1] *= .93; c2[:, 0] += .30 * np.sin(co[:, 1] * 1.3) * (abs(co[:, 0]) / 4.2); c2[:, 1] += .16 * np.sin(co[:, 0] * 1.7 + 1)
    k.data.foreach_set("co", c2.ravel().astype(np.float32))
    for f, v in ((1, 0), (62, 1)): k.value = v; k.keyframe_insert("value", frame=f)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); collide(bpy.context.object)
    w = xrb.box("weight", (0, 0, .5), (.80, 1.60, .10), None, .05); w.rotation_euler = (0, 0, -.12); collide(w)
    for f, z in ((1, .7), (22, .085), (95, .085)): w.location.z = z; w.keyframe_insert("location", frame=f)
    m = o.modifiers.new("cl", "CLOTH"); s = m.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .22; s.air_damping = 2.0; s.vertex_group_mass = "pin"; s.use_sewing_springs = False
    m.collision_settings.distance_min = .012; m.collision_settings.collision_quality = 3; m.collision_settings.use_self_collision = False
else:
    NF = 60; bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (2.6, 1.7, .16); bpy.ops.object.transform_apply(scale=True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=60); bpy.ops.object.mode_set(mode="OBJECT")
    m = o.modifiers.new("cl", "CLOTH"); s = m.settings; s.quality = 8; s.mass = .2; s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 8; s.bending_stiffness = .12; s.use_pressure = True; s.uniform_pressure_force = 3.2; s.shrink_min = -.06; o.location.z = .6
    bpy.ops.mesh.primitive_plane_add(size=30); collide(bpy.context.object)
m.point_cache.frame_start = 1; m.point_cache.frame_end = NF; t = time.time()
for f in range(1, NF + 1):
    sc.frame_set(f)
    if f % 20 == 0: print(f, round(time.time() - t), flush=True)
e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) + np.array(o.location, np.float32)
F = np.array([list(p.vertices) for p in me.polygons], np.int32); np.savez_compressed(f"{OUT}/{what}.npz", v=v.astype(np.float16) if 0 else v, f=F); print("saved", v.min(0), v.max(0))

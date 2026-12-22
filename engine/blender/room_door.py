"""Blender pilot (owner 22/12/2026: "calidad cine"): xr059 doorway plate, rendered with Cycles on CPU.
Usage: python3 engine/blender/room_door.py <state night|lit> <layer full|fg|bg> <out.png> [samples] [scale]
  full = whole frame; fg = only the blanket/feet foreground on a transparent film; bg = everything except the foreground.
Camera: lying in bed, looking past her feet at the open bedroom door; the coat + hat on a hook in the hallway reads as a person.
"""
import bpy, bmesh, math, sys, time
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
STATE = args[0] if args else "night"; LAYER = args[1] if len(args) > 1 else "full"; OUT = args[2] if len(args) > 2 else "/tmp/claude-0/plate.png"
SAMPLES = int(args[3]) if len(args) > 3 else 48; SCALE = float(args[4]) if len(args) > 4 else 1.25
LIT = STATE == "lit"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------- materials ----------------
def nodes(m):
    m.use_nodes = True; nt = m.node_tree; return nt, nt.nodes["Principled BSDF"]
def mat(name, col, rough=0.6, metal=0.0, emit=None, es=0.0, bump=0.0, bscale=40.0, coat=0.0, sheen=0.0):
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def wood_planks(name, c1, c2):
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 7.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.4; br.inputs["Mortar Size"].default_value = 0.004; br.offset = 0.37
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1); br.inputs["Mortar"].default_value = (0.02, 0.012, 0.008, 1)
    gr = nt.nodes.new("ShaderNodeTexWave"); gr.inputs["Scale"].default_value = 6; gr.inputs["Distortion"].default_value = 9; gr.inputs["Detail"].default_value = 6
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"]); nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs["A"]); nt.links.new(gr.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.38; b.inputs["Coat Weight"].default_value = 0.25
    return m
def fabric(name, col, scale=180.0):
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.92; b.inputs["Sheen Weight"].default_value = 0.6
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

WALL = mat("wall", (0.36, 0.38, 0.42), 0.85, bump=0.06, bscale=60); TRIM = mat("trim", (0.78, 0.76, 0.72), 0.45, coat=0.2)
FLOOR = wood_planks("floor", (0.30, 0.17, 0.09), (0.22, 0.12, 0.06)); HALLFLOOR = wood_planks("hallfloor", (0.34, 0.2, 0.1), (0.27, 0.15, 0.08))
DOOR = mat("door", (0.42, 0.27, 0.16), 0.5, coat=0.3); BRASS = mat("brass", (0.8, 0.6, 0.3), 0.25, metal=1.0)
HALLWALL = mat("hallwall", (0.62, 0.55, 0.45), 0.85, bump=0.05, bscale=50); RUNNER = fabric("runner", (0.35, 0.08, 0.07), 260)
COAT = fabric("coat", (0.025, 0.03, 0.05), 220); HAT = mat("hat", (0.22, 0.13, 0.07), 0.7, bump=0.1, bscale=300)
BLANKET = fabric("blanket", (0.10, 0.14, 0.30), 140); SHEET = fabric("sheet", (0.72, 0.74, 0.78), 300)
DRESSER = wood_planks("dresser", (0.2, 0.11, 0.06), (0.17, 0.09, 0.05)); FRAME = mat("frame", (0.1, 0.07, 0.05), 0.4)
ART = mat("art", (0.25, 0.32, 0.28), 0.7); LAMPSH = mat("lampshade", (0.85, 0.78, 0.62), 0.8, emit=(1.0, 0.78, 0.5) if LIT else None, es=6.0 if LIT else 0.0)
FIX = mat("fixture", (1, 0.95, 0.85), 0.3, emit=(1.0, 0.86, 0.62), es=12.0)

def box(name, loc, size, m, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = [s / 2 for s in size]
    bpy.ops.object.transform_apply(scale=True)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    o.data.materials.append(m); return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

# ---------------- bedroom (y < 0 is toward the door; camera near y=+3.2) ----------------
DW, DH, DX = 0.92, 2.08, 0.0          # door opening width/height, centre x
box("floor", (0, 0, -0.05), (7, 9, 0.1), FLOOR, 0)
box("ceil", (0, 0, 2.75), (7, 9, 0.1), WALL, 0)
box("wallL", (-2.6, 0, 1.35), (0.1, 9, 2.8), WALL, 0); box("wallR", (2.6, 0, 1.35), (0.1, 9, 2.8), WALL, 0)
FY = -1.2                              # front wall (with the door) plane
box("wallF_l", (-(2.6 + DW / 2) / 2, FY, 1.35), (2.6 - DW / 2, 0.12, 2.8), WALL, 0)
box("wallF_r", ((2.6 + DW / 2) / 2, FY, 1.35), (2.6 - DW / 2, 0.12, 2.8), WALL, 0)
box("wallF_t", (0, FY, DH + (2.8 - DH) / 2), (DW, 0.12, 2.8 - DH), WALL, 0)
for x in (-2.55, 2.55): box("base", (x, 0, 0.06), (0.03, 9, 0.12), TRIM, 0.004)
box("baseF_l", (-1.5, FY + 0.07, 0.06), (2.2, 0.03, 0.12), TRIM, 0.004); box("baseF_r", (1.5, FY + 0.07, 0.06), (2.2, 0.03, 0.12), TRIM, 0.004)
# door casing
cw = 0.08
box("case_l", (DX - DW / 2 - cw / 2, FY + 0.07, DH / 2), (cw, 0.03, DH), TRIM, 0.006); box("case_r", (DX + DW / 2 + cw / 2, FY + 0.07, DH / 2), (cw, 0.03, DH), TRIM, 0.006)
box("case_t", (DX, FY + 0.07, DH + cw / 2), (DW + 2 * cw, 0.03, cw), TRIM, 0.006)
box("jamb_l", (DX - DW / 2 + 0.01, FY, DH / 2), (0.02, 0.14, DH), TRIM, 0); box("jamb_r", (DX + DW / 2 - 0.01, FY, DH / 2), (0.02, 0.14, DH), TRIM, 0)
# door leaf: hinged on the right, swung into the room
leaf = box("leaf", (0, 0, 0), (DW - 0.03, 0.045, DH - 0.02), DOOR, 0.006)
for (px, pz, pw, ph) in ((-0.2, 0.55, 0.3, 0.75), (0.2, 0.55, 0.3, 0.75), (-0.2, 1.5, 0.3, 0.85), (0.2, 1.5, 0.3, 0.85)):
    p = box("panel", (px, 0.03, pz - DH / 2), (pw, 0.02, ph), DOOR, 0.012); p.parent = leaf
kn = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(-0.36, 0.06, 0.95 - DH / 2)); knob = bpy.context.object; knob.data.materials.append(BRASS); smooth(knob); knob.parent = leaf
leaf.location = (DX + DW / 2 - 0.02, FY + 0.06, DH / 2); leaf.rotation_euler = (0, 0, math.radians(-72))
bpy.context.view_layer.update()
# pivot fix: the leaf rotates about its own centre; move it so its hinge edge sits at the right jamb
hinge = Vector((DX - DW / 2 + 0.02, FY + 0.06, DH / 2)); half = (DW - 0.03) / 2
a = math.radians(180 - 72); leaf.rotation_euler = (0, 0, a); leaf.location = hinge + Vector((half * math.cos(a), half * math.sin(a), 0))
# dresser + picture on the left wall area of the front wall
dr = box("dresser", (-1.55, FY + 0.35, 0.45), (1.1, 0.55, 0.9), DRESSER, 0.01)
for i in range(3): box("drawer", (-1.55, FY + 0.63, 0.18 + i * 0.28), (1.0, 0.02, 0.24), DRESSER, 0.008); box("pull", (-1.55, FY + 0.65, 0.2 + i * 0.28), (0.18, 0.02, 0.025), BRASS, 0.004)
box("pframe", (-1.55, FY + 0.075, 1.55), (0.7, 0.03, 0.55), FRAME, 0.008); box("part", (-1.55, FY + 0.09, 1.55), (0.6, 0.01, 0.45), ART, 0)
# bedside lamp (left, near the camera) - only lit in the "lit" state
box("nightstand", (-1.05, 2.55, 0.28), (0.45, 0.42, 0.56), DRESSER, 0.01)
bpy.ops.mesh.primitive_cone_add(radius1=0.17, radius2=0.11, depth=0.22, location=(-1.05, 2.55, 0.86)); sh = bpy.context.object; sh.data.materials.append(LAMPSH)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.22, location=(-1.05, 2.55, 0.68)); bpy.context.object.data.materials.append(BRASS)

# ---------------- hallway beyond the door ----------------
HY = -3.0
box("hfloor", (0, -2.13, -0.04), (4, 1.74, 0.1), HALLFLOOR, 0); box("hceil", (0, -2.13, 2.45), (4, 1.74, 0.1), HALLWALL, 0)
box("hwallB", (0, HY - 0.05, 1.2), (4, 0.1, 2.5), HALLWALL, 0); box("hwallL", (-1.3, -2.13, 1.2), (0.1, 1.74, 2.5), HALLWALL, 0); box("hwallR", (1.3, -2.13, 1.2), (0.1, 1.74, 2.5), HALLWALL, 0)
box("hbase", (0, HY + 0.01, 0.06), (4, 0.03, 0.12), TRIM, 0.004)
box("runner", (0, -2.15, 0.005), (0.8, 1.6, 0.01), RUNNER, 0.003)
bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.05, location=(0, -2.15, 2.38)); fx = bpy.context.object; fx.data.materials.append(FIX)
# the coat on a coat stand in the hallway, hat on top: shaped like a standing person, backlit by a wall sconce
CY = -2.35
bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.78, location=(0, CY - 0.08, 0.89)); bpy.context.object.data.materials.append(FRAME)
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.03, location=(0, CY - 0.08, 0.015)); bpy.context.object.data.materials.append(FRAME)
bm = bmesh.new(); prof = [(0.07, 1.64), (0.17, 1.6), (0.215, 1.52), (0.215, 1.3), (0.22, 1.0), (0.24, 0.7), (0.26, 0.45), (0.27, 0.3)]
rings = []
for (r, z) in prof:
    ring = [bm.verts.new((r * math.cos(t) * 1.0, r * math.sin(t) * 0.45 + CY, z)) for t in [i * 2 * math.pi / 32 for i in range(32)]]; rings.append(ring)
for a_, b_ in zip(rings, rings[1:]):
    for i in range(32): bm.faces.new((a_[i], a_[(i + 1) % 32], b_[(i + 1) % 32], b_[i]))
me = bpy.data.meshes.new("coat"); bm.to_mesh(me); coat = bpy.data.objects.new("coat", me); sc.collection.objects.link(coat); coat.data.materials.append(COAT)
sd = coat.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 2; sol = coat.modifiers.new("t", "SOLIDIFY"); sol.thickness = 0.015; smooth(coat)
dis = coat.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("folds", "WOOD"); tx.wood_type = "BANDNOISE"; tx.noise_scale = 0.08; tx.turbulence = 6; dis.texture = tx; dis.strength = 0.008
for side in (-1, 1):   # sleeves hanging
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.72, location=(side * 0.215, CY, 1.12), rotation=(0, math.radians(side * 3), 0)); s = bpy.context.object; s.data.materials.append(COAT)
    s.modifiers.new("s", "SUBSURF").levels = 2; smooth(s)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, CY - 0.02, 1.66)); hood = bpy.context.object; hood.scale = (1, 0.8, 0.85); hood.data.materials.append(COAT); smooth(hood)
bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.012, location=(0, CY + 0.03, 1.8)); brim = bpy.context.object; brim.data.materials.append(HAT); brim.modifiers.new("b", "BEVEL").width = 0.004
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.125, location=(0, CY + 0.03, 1.82)); crown = bpy.context.object; crown.scale = (1, 1, 0.75); crown.data.materials.append(HAT); smooth(crown)

# ---------------- foreground: the foot of the bed, her feet under the duvet ----------------
fg_objs = []
box_bed = box("bedfoot", (0, 3.05, 0.25), (1.7, 0.5, 0.5), SHEET, 0.04); fg_objs.append(box_bed)
for x in (-0.18, 0.2):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(x, 3.0, 0.56)); f = bpy.context.object; f.scale = (0.9, 1.4, 0.8); f.hide_render = True; fg_objs.append(f)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=60, size=1, location=(0, 3.15, 0.53)); du = bpy.context.object; du.scale = (2.0, 1.1, 1); bpy.ops.object.transform_apply(scale=True)
bmd = bmesh.new(); bmd.from_mesh(du.data)
for v in bmd.verts:  # drape over the feet + fall over the bed edge (hand-shaped, no simulation)
    x, y = v.co.x, v.co.y - 3.15; h = 0.0
    for fx_ in (-0.18, 0.2): h += 0.13 * math.exp(-((x - fx_) ** 2 / 0.018 + (y + 0.15) ** 2 / 0.05))
    edge = max(0.0, abs(x) - 0.82); v.co.z += h - 0.9 * edge - 0.03 * math.sin(x * 9 + y * 4) * math.exp(-edge * 6)
bmd.to_mesh(du.data); du.data.materials.append(BLANKET); s2 = du.modifiers.new("s", "SUBSURF"); s2.levels = s2.render_levels = 1; du.modifiers.new("t", "SOLIDIFY").thickness = 0.025; smooth(du); fg_objs.append(du)
if LAYER == "fg":
    for o in sc.objects:
        if o.type == "MESH" and o not in fg_objs: o.visible_camera = False
if LAYER == "bg":
    for o in fg_objs: o.visible_camera = False; o.visible_shadow = False

# ---------------- light ----------------
def area(loc, rot, energy, col, size, shape="SQUARE", sy=None):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot); L = bpy.context.object; L.data.energy = energy; L.data.color = col; L.data.shape = shape; L.data.size = size
    if sy: L.data.size_y = sy
    return L
# hallway: a wall sconce behind the coat lights the back wall (silhouette) + a dim ceiling light
area((0, -2.82, 1.5), (math.radians(-90), 0, 0), 55 if not LIT else 40, (1.0, 0.74, 0.45), 0.9, "RECTANGLE", 1.2)
area((0, -1.7, 2.33), (0, 0, 0), 22 if not LIT else 40, (1.0, 0.76, 0.48), 0.3, "DISK")
bpy.ops.object.light_add(type="POINT", location=(0, -2.4, 1.9)); p = bpy.context.object; p.data.energy = 8; p.data.color = (1, 0.75, 0.48); p.data.shadow_soft_size = 0.2
# moonlight through a window on the right wall: big cold area + a mullion gobo
area((3.6, 1.0, 2.0), (0, math.radians(90), math.radians(10)), 190 if not LIT else 120, (0.55, 0.68, 1.0), 1.2, "RECTANGLE", 1.4)
gob = box("gobo", (2.62, 1.0, 1.45), (0.02, 1.6, 1.8), mat("gobo", (0, 0, 0), 1.0), 0)
for (gy, gz, gw, gh) in ((0.62, 1.86, 0.62, 0.7), (1.38, 1.86, 0.62, 0.7), (0.62, 1.06, 0.62, 0.7), (1.38, 1.06, 0.62, 0.7)):
    cut = box("hole", (2.62, gy, gz), (0.1, gw, gh), WALL, 0); bo = gob.modifiers.new("h", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"; cut.hide_render = True; cut.hide_viewport = True
box("winwall_hole", (0, 0, -5), (0.01, 0.01, 0.01), WALL, 0)
wr = [o for o in sc.objects if o.name.startswith("wallR")][0]; hole = box("winhole", (2.6, 1.0, 1.45), (0.3, 1.6, 1.8), WALL, 0); hole.hide_render = True; hole.hide_viewport = True
bo = wr.modifiers.new("w", "BOOLEAN"); bo.object = hole; bo.operation = "DIFFERENCE"
if LIT:   # bedside lamp on: warm key from behind-left, the room wakes up
    bpy.ops.object.light_add(type="POINT", location=(-1.05, 2.55, 0.9)); lp = bpy.context.object; lp.data.energy = 160; lp.data.color = (1.0, 0.72, 0.42); lp.data.shadow_soft_size = 0.12
    area((0.0, 2.6, 2.6), (0, 0, 0), 60, (1.0, 0.8, 0.6), 2.0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.009, 1)
# atmosphere: thin volumetric haze so the doorway light and the moonbeam read as shafts
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.3, 1.25)); vol = bpy.context.object; vol.scale = (5.0, 6.8, 2.4)
vm = bpy.data.materials.new("haze"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.012 if not LIT else 0.004; vs.inputs["Anisotropy"].default_value = 0.35
nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); vol.data.materials.append(vm)
if LAYER == "fg": vol.visible_camera = False

# ---------------- camera ----------------
bpy.ops.object.camera_add(location=(0.08, 3.65, 0.86)); cam = bpy.context.object; sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0.0, HY, 1.12)
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam.data.lens = 30; cam.data.sensor_width = 36
cam.data.dof.use_dof = True; cam.data.dof.focus_object = coat; cam.data.dof.aperture_fstop = 2.2
sc.render.resolution_x, sc.render.resolution_y = int(1080 * SCALE), int(1920 * SCALE); sc.render.resolution_percentage = 100
sc.render.film_transparent = LAYER == "fg"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if LAYER == "fg" else "RGB"; sc.render.filepath = OUT
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.4 if not LIT else -0.2
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 4.0; sc.cycles.use_adaptive_sampling = True
t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER_SECONDS", STATE, LAYER, SAMPLES, round(time.time() - t, 1))

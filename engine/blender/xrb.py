"""xrb: Stories X-Ray Blender toolkit (owner 22/12/2026: "calidad cine… principalmente Blender, tomate el tiempo que sea").
Import from a shot script run with plain python3 (bpy is a pip wheel, see tools/setup.sh):
    import sys; sys.path.insert(0, "engine/blender"); import xrb
    xrb.reset(); M = xrb.mats(); ...; xrb.render(out, samples=40, scale=1.25)
Everything is procedural (no downloaded assets): materials, rooms, props, lights, haze, characters.
See engine/blender/README.md for the production pipeline (plates + animated regions + HyperFrames finish).
"""
import bpy, bmesh, math, os, time
from mathutils import Vector, Euler, Matrix

# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.009, 1)
    return sc

def world(col=(0.004, 0.005, 0.009), strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

# ------------------------------------------------------------------ materials
def _p(m):
    m.use_nodes = True; nt = m.node_tree; return nt, nt.nodes["Principled BSDF"]

def mat(name, col, rough=0.6, metal=0.0, emit=None, es=0.0, bump=0.0, bscale=40.0, coat=0.0, sheen=0.0, sss=0.0, alpha=1.0, trans=0.0, spec=None):
    m = bpy.data.materials.new(name); nt, b = _p(m)
    if spec is not None: b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2); b.inputs["Subsurface Scale"].default_value = 0.02
    if trans: b.inputs["Transmission Weight"].default_value = trans
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def fabric(name, col, scale=180.0, bump=0.12, sheen=0.6):
    m = mat(name, col, 0.92, sheen=sheen); nt, b = _p(m)
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def wood(name, c1, c2, plank=7.0, scale=1.4, rough=0.38, coat=0.25):
    m = bpy.data.materials.new(name); nt, b = _p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, plank, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.004; br.offset = 0.37
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1); br.inputs["Mortar"].default_value = (0.02, 0.012, 0.008, 1)
    gr = nt.nodes.new("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = 3; gr.inputs["Detail"].default_value = 10; gr.inputs["Distortion"].default_value = 4
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs["A"]); nt.links.new(gr.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.2; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    return m

def wood_grain(name, c1, c2, scale=6.0, rough=0.25, coat=0.6, rings=True):
    """Real wood grain (rings + fibre noise), for furniture and turned pieces (no plank pattern)."""
    m = bpy.data.materials.new(name); nt, b = _p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale * 0.15, scale)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS" if rings else "BANDS"; wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 2.5; wv.inputs["Detail"].default_value = 6; wv.inputs["Detail Scale"].default_value = 2
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05; nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    return m

def haze_mat(density=0.012, aniso=0.35, col=(1, 1, 1)):
    vm = bpy.data.materials.new("haze"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = density; vs.inputs["Anisotropy"].default_value = aniso; vs.inputs["Color"].default_value = (*col, 1)
    nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); return vm

def xray_mat(name="xray", col=(0.525, 0.91, 0.86), es=3.0):
    """Stories X-Ray Mint glass-like emission for X-ray layers (bones, nerves, outlines)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = es
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m

# ------------------------------------------------------------------ geometry helpers
def box(name, loc, size, m, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = [s / 2 for s in size]
    bpy.ops.object.transform_apply(scale=True)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    if m: o.data.materials.append(m)
    return o

def sphere(name, loc, r, m, scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = name; o.scale = scale
    smooth(o); o.data.materials.append(m) if m else None; return o

def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts); o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def subsurf(o, lv=2):
    md = o.modifiers.new("ss", "SUBSURF"); md.levels = md.render_levels = lv; smooth(o); return md

def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc; return e

def parent(children, p):
    for c in children: c.parent = p; c.matrix_parent_inverse = p.matrix_world.inverted()

def boolean_cut(target, cutter):
    md = target.modifiers.new("cut", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; cutter.hide_render = True; cutter.hide_viewport = True

def drape(name, size, loc, m, height_fn, res=(90, 60), thick=0.025):
    """A cloth sheet (duvet, tablecloth) shaped by height_fn(x, y) in local metres: no simulation, fully deterministic."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res[0], y_subdivisions=res[1], size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: v.co.z += height_fn(v.co.x, v.co.y)
    bm.to_mesh(o.data); o.data.materials.append(m); subsurf(o, 1); o.modifiers.new("t", "SOLIDIFY").thickness = thick; return o

# ------------------------------------------------------------------ light
def area(loc, rot, energy, col, size, shape="SQUARE", sy=None, name="area"):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot); L = bpy.context.object; L.name = name
    L.data.energy = energy; L.data.color = col; L.data.shape = shape; L.data.size = size
    if sy: L.data.size_y = sy
    return L

def point(loc, energy, col, soft=0.1, name="point"):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object; L.name = name; L.data.energy = energy; L.data.color = col; L.data.shadow_soft_size = soft; return L

def spot(loc, rot, energy, col, angle=40, blend=0.4, soft=0.1, name="spot"):
    bpy.ops.object.light_add(type="SPOT", location=loc, rotation=rot); L = bpy.context.object; L.name = name; L.data.energy = energy; L.data.color = col
    L.data.spot_size = math.radians(angle); L.data.spot_blend = blend; L.data.shadow_soft_size = soft; return L

def haze(center, size, density=0.012, aniso=0.35):
    if os.environ.get("XRB_NOHAZE"): return None   # animation: volumes cost 2-3x per frame; add atmosphere in the comp instead
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); v = bpy.context.object; v.name = "haze"; v.scale = size; v.data.materials.append(haze_mat(density, aniso)); return v

# ------------------------------------------------------------------ camera + render
def camera(loc, target, lens=30, fstop=2.2, focus=None):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; sc = bpy.context.scene; sc.camera = cam
    t = target if isinstance(target, bpy.types.Object) else empty("cam_target", target)
    tc = cam.constraints.new("TRACK_TO"); tc.target = t; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    cam.data.lens = lens; cam.data.sensor_width = 36
    if fstop: cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_object = focus if focus else t
    return cam

def only(objs_visible):
    """Layer render: only these objects are seen by the camera (others still cast light/shadow)."""
    keep = set(objs_visible)
    for o in bpy.context.scene.objects:
        if o.type in ("MESH", "FONT", "META", "CURVE") and o not in keep: o.visible_camera = False

def hide(objs, shadow=True):
    for o in objs: o.visible_camera = False; o.visible_shadow = not shadow and o.visible_shadow

def render(out, samples=40, scale=1.25, transparent=False, exposure=0.0, look="AgX - Medium High Contrast", region=None, vol_step=4.0, bounces=6, denoise=True):
    """region = (x0, y0, x1, y1) in 0..1 of the frame (border render for animated crops; output keeps full frame size)."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = int(round(1080 * scale)), int(round(1920 * scale)); sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"; sc.render.filepath = out
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = look; sc.view_settings.exposure = exposure
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = denoise; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = bounces; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = vol_step; sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_light_tree = os.environ.get('XRB_LIGHTTREE', '0') == '1'   # xr062: many small emitters -> plain sampling is ~2x faster, same image after OIDN
    for k_ in ('denoising_prefilter:FAST', 'denoising_quality:' + os.environ.get('XRB_DNQ', 'HIGH')): setattr(sc.cycles, *k_.split(':'))
    if region:
        sc.render.use_border = True; sc.render.use_crop_to_border = False
        sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = region[0], 1 - region[3], region[2], 1 - region[1]
    t = time.time(); bpy.ops.render.render(write_still=True); dt = round(time.time() - t, 1); print("RENDER_SECONDS", out, samples, dt); return dt

def render_frames(out_pattern, frames, setup_frame, **kw):
    """Animated layer: setup_frame(i) moves things for frame i, then renders. out_pattern like '.../eyes_%04d.png'."""
    tot = 0
    for i in frames: setup_frame(i); tot += render(out_pattern % i, **kw)
    return tot

# ------------------------------------------------------------------ stylized 3D character (procedural, no assets)
SKIN_TONES = {"light": (0.86, 0.62, 0.48), "tan": (0.72, 0.48, 0.33), "brown": (0.45, 0.28, 0.18), "dark": (0.25, 0.15, 0.10)}

class Character:
    """Feature-film stylized person built from code: skin-modifier body (one mesh, joints re-posed per frame),
    sculpted head with real eyeballs (iris, pupil, cornea), eyelids, brows, nose, ears, mouth, hair shell.
    Units: metres, ~1.25 m tall (big-head stylisation). Local space: standing at origin, facing -Y, up +Z.
    Controls: pose(joints dict of angles), gaze(dx, dy), lids(0 open..1 shut), mouth(open, smile), brows(v), place(loc, rot)."""
    J = ["pelvis", "spine", "chest", "neck", "head", "shL", "elL", "wrL", "haL", "shR", "elR", "wrR", "haR", "hipL", "knL", "anL", "toL", "hipR", "knR", "anR", "toR"]

    def __init__(self, name, skin="light", hair=(0.3, 0.1, 0.05), hair_style="long", shirt=(0.25, 0.3, 0.5), pants=(0.15, 0.18, 0.3), iris=(0.2, 0.4, 0.28), female=True):
        self.name = name; self.female = female
        self.M = dict(skin=mat(name + "_skin", SKIN_TONES.get(skin, skin) if isinstance(skin, str) else skin, 0.45, sss=0.25),
                      shirt=fabric(name + "_shirt", shirt, 220), pants=fabric(name + "_pants", pants, 220),
                      hair=mat(name + "_hair", hair, 0.35, sheen=0.4, bump=0.4, bscale=900), white=mat(name + "_sclera", (0.92, 0.9, 0.88), 0.25, sss=0.1),
                      iris=self._iris_mat(iris), pupil=mat(name + "_pupil", (0.01, 0.01, 0.01), 0.2), cornea=mat(name + "_cornea", (1, 1, 1), 0.02, trans=1.0),
                      lip=mat(name + "_lip", (0.55, 0.22, 0.2), 0.4, sss=0.2), mouth=mat(name + "_mouthin", (0.12, 0.03, 0.03), 0.6), brow=mat(name + "_brow", tuple(c * 0.7 for c in hair), 0.6))
        self.root = empty(name + "_root")
        self.p = self._rest()
        self._build_body(); self._build_head(hair_style)

    def _iris_mat(self, col):
        m = bpy.data.materials.new(self.name + "_iris"); nt, b = _p(m)
        gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60, 60, 60)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*[c * 0.35 for c in col], 1); ramp.color_ramp.elements[1].color = (*[min(1, c * 1.6) for c in col], 1)
        nt.links.new(gr.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.3
        return m

    def _rest(self):
        f = 0.94 if self.female else 1.0
        return {"pelvis": Vector((0, 0, 0.55)), "spine": Vector((0, 0, 0.66)), "chest": Vector((0, 0, 0.78)), "neck": Vector((0, 0, 0.9)), "head": Vector((0, 0, 0.98)),
                "shL": Vector((0.15 * f, 0, 0.86)), "elL": Vector((0.2 * f, 0, 0.68)), "wrL": Vector((0.22 * f, -0.02, 0.52)), "haL": Vector((0.225 * f, -0.03, 0.46)),
                "shR": Vector((-0.15 * f, 0, 0.86)), "elR": Vector((-0.2 * f, 0, 0.68)), "wrR": Vector((-0.22 * f, -0.02, 0.52)), "haR": Vector((-0.225 * f, -0.03, 0.46)),
                "hipL": Vector((0.075, 0, 0.53)), "knL": Vector((0.08, -0.01, 0.29)), "anL": Vector((0.08, 0.01, 0.05)), "toL": Vector((0.08, -0.08, 0.02)),
                "hipR": Vector((-0.075, 0, 0.53)), "knR": Vector((-0.08, -0.01, 0.29)), "anR": Vector((-0.08, 0.01, 0.05)), "toR": Vector((-0.08, -0.08, 0.02))}

    def _build_body(self):
        R = {"pelvis": 0.105, "spine": 0.1, "chest": 0.118, "neck": 0.045, "head": 0.04, "shL": 0.05, "elL": 0.036, "wrL": 0.028, "haL": 0.032, "shR": 0.05, "elR": 0.036, "wrR": 0.028, "haR": 0.032,
             "hipL": 0.07, "knL": 0.05, "anL": 0.034, "toL": 0.03, "hipR": 0.07, "knR": 0.05, "anR": 0.034, "toR": 0.03}
        E = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck"), ("neck", "head"), ("chest", "shL"), ("shL", "elL"), ("elL", "wrL"), ("wrL", "haL"),
             ("chest", "shR"), ("shR", "elR"), ("elR", "wrR"), ("wrR", "haR"), ("pelvis", "hipL"), ("hipL", "knL"), ("knL", "anL"), ("anL", "toL"),
             ("pelvis", "hipR"), ("hipR", "knR"), ("knR", "anR"), ("anR", "toR")]
        me = bpy.data.meshes.new(self.name + "_body"); me.from_pydata([tuple(self.p[j]) for j in self.J], [(self.J.index(a), self.J.index(b)) for a, b in E], [])
        ob = bpy.data.objects.new(self.name + "_body", me); bpy.context.scene.collection.objects.link(ob); ob.parent = self.root
        sk = ob.modifiers.new("skin", "SKIN"); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
        for i, j in enumerate(self.J):
            r = R[j]; sv = me.skin_vertices[0].data[i]; sv.radius = (r, r * (0.8 if j in ("pelvis", "spine", "chest") else 1.0))
        me.skin_vertices[0].data[0].use_root = True
        subsurf(ob, 2)
        # clothes by height: shirt above the waist (and the arms to the wrist), trousers below, skin at hands/neck
        ob.data.materials.append(self.M["shirt"]); ob.data.materials.append(self.M["pants"]); ob.data.materials.append(self.M["skin"])
        self.body = ob
        # fingers: small skin-mod hands parented per side (4 fingers + thumb), re-posed with the wrist
        self.hands = {s: self._hand(s) for s in "LR"}

    def _hand(self, s):
        sg = 1 if s == "L" else -1; pts = [(0, 0, 0)]; edges = []; rad = [0.024]
        for k, dx in enumerate((-0.016, -0.005, 0.006, 0.016)):
            b = len(pts); L = (0.05, 0.056, 0.052, 0.042)[k]
            pts += [(dx * sg, -0.004, -0.028), (dx * sg, -0.008, -0.028 - L * 0.55), (dx * sg, -0.01, -0.028 - L)]; edges += [(0, b), (b, b + 1), (b + 1, b + 2)]; rad += [0.008, 0.0068, 0.0058]
        b = len(pts); pts += [(0.02 * sg, -0.012, -0.012), (0.034 * sg, -0.024, -0.03), (0.04 * sg, -0.03, -0.045)]; edges += [(0, b), (b, b + 1), (b + 1, b + 2)]; rad += [0.01, 0.008, 0.0066]
        me = bpy.data.meshes.new(f"{self.name}_hand{s}"); me.from_pydata(pts, edges, []); ob = bpy.data.objects.new(f"{self.name}_hand{s}", me); bpy.context.scene.collection.objects.link(ob)
        sk = ob.modifiers.new("skin", "SKIN"); sk.use_smooth_shade = True
        for i, r in enumerate(rad): me.skin_vertices[0].data[i].radius = (r, r * 0.8)
        me.skin_vertices[0].data[0].use_root = True; subsurf(ob, 2); ob.data.materials.append(self.M["skin"]); ob.parent = self.root
        return ob

    def _build_head(self, style):
        h = empty(self.name + "_head"); h.parent = self.root; self.head = h; hp = self.p["head"] + Vector((0, 0, 0.12)); self.head_rest = hp
        M = self.M; parts = []
        sk = sphere(self.name + "_skull", (0, 0, 0), 0.15, M["skin"], seg=64); sk.scale = (0.93, 0.98, 1.06)
        bm = bmesh.new(); bm.from_mesh(sk.data)
        for v in bm.verts:   # jaw narrows, cheeks round, chin forward
            if v.co.z < 0: k = min(1, -v.co.z / 0.15); v.co.x *= 1 - 0.3 * k * k; v.co.y -= 0.02 * k * (1 if v.co.y < 0 else 0)
        bm.to_mesh(sk.data); parts.append(sk)
        nose = sphere(self.name + "_nose", (0, -0.148, -0.015), 0.022, M["skin"], (0.85, 1.1, 1.0)); parts.append(nose)
        for s in (-1, 1):
            ear = sphere(self.name + "_ear", (s * 0.138, 0.005, -0.005), 0.032, M["skin"], (0.45, 0.75, 1.1)); parts.append(ear)
        self.eyes = []
        for s in (-1, 1):
            c = Vector((s * 0.052, -0.118, 0.022)); pv = empty(f"{self.name}_eyepivot{s}", c); pv.parent = h
            eb = sphere(self.name + "_eyeball", c, 0.032, M["white"], seg=48); ir = sphere(self.name + "_iris", c + Vector((0, -0.027, 0)), 0.0155, M["iris"], (1, 0.35, 1), 32)
            pu = sphere(self.name + "_pupil", c + Vector((0, -0.0315, 0)), 0.0072, M["pupil"], (1, 0.3, 1), 24)
            co = sphere(self.name + "_cornea", c + Vector((0, -0.006, 0)), 0.0305, M["cornea"], seg=32)
            for o in (eb, ir, pu, co): o.parent = pv; o.matrix_parent_inverse = pv.matrix_world.inverted()
            # eyelids: skin-coloured hemispheres slightly larger than the eyeball, rotated to close
            up = sphere(self.name + "_lidU", c, 0.0345, M["skin"], seg=48); bmu = bmesh.new(); bmu.from_mesh(up.data)
            bmesh.ops.delete(bmu, geom=[v for v in bmu.verts if v.co.z < -0.002], context="VERTS"); bmu.to_mesh(up.data); up.modifiers.new("t", "SOLIDIFY").thickness = 0.002
            lo = sphere(self.name + "_lidL", c, 0.0342, M["skin"], seg=48); bml = bmesh.new(); bml.from_mesh(lo.data)
            bmesh.ops.delete(bml, geom=[v for v in bml.verts if v.co.z > 0.002], context="VERTS"); bml.to_mesh(lo.data)
            lp_u = empty(f"{self.name}_lidUp{s}", c); lp_l = empty(f"{self.name}_lidLp{s}", c); lp_u.parent = h; lp_l.parent = h
            up.parent = lp_u; up.matrix_parent_inverse = lp_u.matrix_world.inverted(); lo.parent = lp_l; lo.matrix_parent_inverse = lp_l.matrix_world.inverted()
            brow = cyl(self.name + "_brow", c + Vector((0, -0.012, 0.05)), 0.006, 0.05, M["brow"], rot=(0, math.radians(90), math.radians(s * 6))); brow.parent = h
            self.eyes.append(dict(pivot=pv, lidU=lp_u, lidL=lp_l, brow=brow, brow_rest=brow.location.copy(), s=s))
        # mouth: lips (torus segments) + a dark inner disc that scales open
        mg = empty(self.name + "_mouth", (0, -0.13, -0.075)); mg.parent = h; self.mouth_g = mg
        inner = sphere(self.name + "_mouthin", (0, -0.128, -0.075), 0.022, M["mouth"], (1.0, 0.25, 0.25)); inner.parent = mg
        bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0055, location=(0, -0.132, -0.075), rotation=(math.radians(90), 0, 0)); lip = bpy.context.object
        lip.scale = (1, 0.35, 1); lip.data.materials.append(M["lip"]); smooth(lip); lip.parent = mg
        self.lip = lip; self.inner = inner
        # hair: a shell over the skull + style pieces
        hs = sphere(self.name + "_hair", (0, 0.012, 0.02), 0.158, M["hair"], seg=64); hs.scale = (0.98, 1.02, 1.04)
        bmh = bmesh.new(); bmh.from_mesh(hs.data)
        bmesh.ops.delete(bmh, geom=[v for v in bmh.verts if (v.co.y < -0.06 and v.co.z < 0.07) or (v.co.z < -0.06 and v.co.y < 0.06)], context="VERTS"); bmh.to_mesh(hs.data)
        hs.modifiers.new("t", "SOLIDIFY").thickness = 0.012; parts.append(hs)
        if style == "long":
            for s in (-1, 1):
                lock = sphere(self.name + "_lock", (s * 0.12, 0.03, -0.1), 0.06, M["hair"], (0.55, 0.7, 1.9)); parts.append(lock)
            back = sphere(self.name + "_back", (0, 0.1, -0.08), 0.12, M["hair"], (1.15, 0.55, 1.5)); parts.append(back)
        elif style == "bun":
            parts.append(sphere(self.name + "_bun", (0, 0.1, 0.13), 0.06, M["hair"]))
        for o in parts: o.parent = h
        h.location = hp
        self.place((0, 0, 0), (0, 0, 0)); self.apply()

    # ---------------- controls
    def pose(self, **joints):
        """Override joint positions (local, metres) e.g. pose(wrR=(…), haR=(…)). Missing joints keep their current value."""
        for k, v in joints.items(): self.p[k] = Vector(v)

    def lying(self):
        """Lying on the back, arms resting along the body (local frame still standing; rotate the root to lay her down)."""
        f = 0.94 if self.female else 1.0
        self.pose(elL=(0.2 * f, 0.02, 0.69), wrL=(0.21 * f, 0.03, 0.53), haL=(0.212 * f, 0.03, 0.47), elR=(-0.2 * f, 0.02, 0.69), wrR=(-0.21 * f, 0.03, 0.53), haR=(-0.212 * f, 0.03, 0.47))

    def place(self, loc, rot):
        self.root.location = loc; self.root.rotation_euler = rot

    def gaze(self, dx=0.0, dy=0.0):
        """dx: + looks to her left, dy: + looks up (degrees-ish units, ±25)."""
        for e in self.eyes: e["pivot"].rotation_euler = (math.radians(dy), 0, math.radians(dx))

    def lids(self, v=0.0, lower=0.0, wide=0.0):
        """v 0 open .. 1 shut; wide >0 opens past normal (fear)."""
        for e in self.eyes:
            e["lidU"].rotation_euler = (math.radians(-35 - 40 * wide + 115 * v), 0, 0); e["lidL"].rotation_euler = (math.radians(25 + 10 * wide - 30 * lower - 15 * v), 0, 0)

    def brows(self, v=0.0, angry=0.0):
        for e in self.eyes:
            b = e["brow"]; b.location = e["brow_rest"] + Vector((0, 0, 0.012 * v)); b.rotation_euler = (0, math.radians(90), math.radians(e["s"] * (6 + 14 * angry - 8 * v)))

    def mouth(self, open_=0.0, smile=0.0):
        self.inner.scale = (1.0 + 0.2 * smile, 0.25, 0.15 + 1.1 * open_); self.lip.scale = (1.0 + 0.25 * smile, 0.35, 0.6 + 1.2 * open_)
        self.mouth_g.rotation_euler = (0, 0, 0)

    def head_turn(self, yaw=0.0, pitch=0.0, roll=0.0):
        self.head.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))

    def apply(self):
        me = self.body.data
        for i, j in enumerate(self.J): me.vertices[i].co = self.p[j]
        me.update()
        for s in "LR":
            w, hpt = self.p["wr" + s], self.p["ha" + s]; d = (hpt - w).normalized()
            self.hands[s].location = w + d * 0.01
            self.hands[s].rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        self.head.location = self.p["neck"] + Vector((0, 0, 0.2))
        # material zones by vertex height after re-pose: shirt torso/arms, trousers legs, skin neck
        for poly in me.polygons: pass

def tube(name, pts, r, m, res=12):
    """Smooth cable/wire: a poly-bezier through pts with a round bevel (no segmented cylinders)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = res
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o

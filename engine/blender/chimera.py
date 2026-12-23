"""xr061 'A piece of you never left your mom' (fetal microchimerism). Blender-first, real animation (engine/blender/anim.py).

Sets (all procedural, no people: the story is told with objects and cells, README "Personajes"):
  kitchen  - a kitchen table at night: a knitted baby bootie next to the grown son's sneaker, a mug, a framed photo;
             the same table later holds his 27th birthday cake (number candles 2 and 7).
  vessel   - inside a blood vessel: red cells drift with the flow, one Mint cell (the son's) travels with them.
  placenta - the placenta's villi (fetal side) hanging in the mother's blood: Mint cells slip out into her blood
             (and, reversed, warm cells of the mother slip in: "it works both ways").
  lab      - a blood tube in a rack under a lamp (the 1996 sample taken 27 years after the birth).
  brain    - a brain specimen on a steel tray under a surgical light; Mint points light up inside it (Chan 2012).

Every shot: python3 engine/blender/anim.py chimera:<shot> out/anim/<id> 30 <secs> 0.6 8   (XRB_NOHAZE=1)
Units: kitchen/lab/brain in metres; vessel/placenta in a magnified 'cell world' (1 unit ~ 0.1 mm).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb

MINT = (0.525, 0.91, 0.86)

SHUT = float(os.environ.get("XRB_SHUTTER", "0.5"))

def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)

def eo(u, a=0.3):
    """Ease that is already moving at u=0 (frame 0 in motion / shots that enter on a cut), settles at u=1."""
    u = max(0.0, min(1.0, u)); e0 = ease(a); return (ease(a + (1 - a) * u) - e0) / (1 - e0)

def lerp(a, b, u): return Vector(a).lerp(Vector(b), u)

def key_cam(cam, tgt, n, path):
    """path(u) -> (cam_loc, target_loc); keyed on every frame 1..n+1 (motion blur needs n+1)."""
    for f in range(1, n + 2):
        u = (f - 1) / max(1, n - 1); c, t = path(min(1.0, u))
        cam.location = c; cam.keyframe_insert("location", frame=f); tgt.location = t; tgt.keyframe_insert("location", frame=f)

def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)

def emit_mat(name, col, es, base=(0.02, 0.02, 0.02)):
    return xrb.mat(name, base, 0.4, emit=col, es=es)

def plane(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); return o

def knit(name, col):
    """Chunky knit: two wave textures crossed into a V stitch bump + sheen."""
    m = xrb.mat(name, col, 0.95, sheen=0.9); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); w1 = nt.nodes.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 260; w1.bands_direction = "DIAGONAL"
    w2 = nt.nodes.new("ShaderNodeTexWave"); w2.inputs["Scale"].default_value = 60; w2.bands_direction = "Z"
    nt.links.new(tc.outputs["Object"], w1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], w2.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; nt.links.new(w1.outputs["Fac"], mx.inputs[0]); nt.links.new(w2.outputs["Fac"], mx.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

# ------------------------------------------------------------------ kitchen
def _last(name, m, L, half_w, top, cut, seg=72):
    """Shoe 'last': a sphere reshaped by a footprint half-width and a top profile along the length (toe at -y)."""
    up = xrb.sphere(name, (0, 0, 0), 1.0, m, seg=seg); bm = bmesh.new(); bm.from_mesh(up.data)
    for v in bm.verts:
        x, y, z = v.co; u = (y + 1) / 2          # 0 toe .. 1 heel
        v.co = Vector((x * half_w(u) * L, y * 0.5 * L, (z * top(u) * L if z > 0 else z * 0.01 * L) + 0.012 * L))
    if cut: bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context="VERTS")
    bm.to_mesh(up.data); bm.free(); return up

def sneaker(loc, rz, L=0.29):
    root = xrb.empty("sneaker", loc)
    hw = lambda u: 0.15 + 0.05 * math.sin(math.pi * min(1.0, u * 1.35)) * (1 - 0.25 * u)
    tp = lambda u: 0.15 + 0.17 * min(1.0, max(0.0, (u - 0.15) / 0.5)) ** 1.2
    leather = xrb.mat("sneaker", (0.86, 0.86, 0.84), 0.42, bump=0.08, bscale=900, coat=0.15)
    up = _last("sneaker_upper", leather, L, hw, tp, lambda c: c.y > 0.07 * L and c.z > 0.27 * L)
    up.modifiers.new("t", "SOLIDIFY").thickness = 0.004; xrb.subsurf(up, 1); up.location.z = 0.03 * L
    sole_m = xrb.mat("midsole", (0.93, 0.92, 0.88), 0.62, bump=0.05, bscale=300)
    so = _last("sneaker_sole", sole_m, L * 1.04, lambda u: hw(u) * 1.07, lambda u: 0.055, None, 48)
    bm = bmesh.new(); bm.from_mesh(so.data)
    for v in bm.verts: v.co.z = min(v.co.z, 0.045 * L) if v.co.z > 0.02 * L else v.co.z
    bm.to_mesh(so.data); bm.free(); xrb.subsurf(so, 1)
    gum = _last("sneaker_gum", xrb.mat("gum", (0.35, 0.22, 0.12), 0.7), L * 1.045, lambda u: hw(u) * 1.08, lambda u: 0.012, None, 48); gum.location.z = -0.004 * L
    tab = xrb.box("heeltab", (0, 0.47 * L, 0.24 * L), (0.05 * L, 0.03 * L, 0.12 * L), xrb.mat("tabnavy", (0.05, 0.08, 0.16), 0.5), 0.004)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1 * L, minor_radius=0.022 * L, location=(0, 0.27 * L, 0.33 * L)); col = bpy.context.object; col.name = "collar"
    col.scale = (0.95, 1.7, 1); col.rotation_euler = (math.radians(-12), 0, 0); col.data.materials.append(xrb.mat("collarpad", (0.82, 0.82, 0.8), 0.7, sheen=0.5)); xrb.smooth(col)
    lace = xrb.mat("lace", (0.97, 0.97, 0.96), 0.8, sheen=0.4); parts = [up, so, gum, tab, col]
    for k in range(5):
        y = (-0.06 + 0.055 * k) * L; u = (y / L) + 0.5; h = (tp(u) + 0.012 + 0.03) * L + 0.004; w = hw(u) * L * 0.55
        parts.append(xrb.tube("lace", [Vector((-w, y, h - 0.012 * L)), Vector((0, y + 0.012 * L, h + 0.004)), Vector((w, y, h - 0.012 * L))], 0.0028, lace))
    for o in parts: o.parent = root
    root.rotation_euler = (0, 0, rz); return root

def baby_bottle(loc, rz=0.0, h=0.16):
    """His baby bottle: clear body with milk, printed measuring marks, a Mint screw collar and a silicone nipple (lathe profiles)."""
    root = xrb.empty("bottle", loc)
    def lathe(name, prof, m, seg=64):
        vs, fs = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for (r, z) in prof: vs.append((r * math.cos(a), r * math.sin(a), z))
        k = len(prof)
        for i in range(seg):
            j = (i + 1) % seg
            for q in range(k - 1): fs.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(m); xrb.smooth(o); xrb.subsurf(o, 1); o.parent = root; return o
    R = 0.031
    plastic = xrb.mat("bottleplastic", (0.97, 0.98, 1.0), 0.04, trans=1.0, spec=0.6)
    body = [(0.0, 0.002), (R * 0.85, 0.0), (R, 0.006), (R * 1.02, h * 0.3), (R * 0.93, h * 0.5), (R * 1.0, h * 0.68), (R * 0.97, h * 0.78), (R * 0.8, h * 0.82), (R * 0.8, h * 0.84)]
    b = lathe("bottle_body", body, plastic); b.modifiers.new("t", "SOLIDIFY").thickness = 0.0016
    milk = xrb.mat("milk", (0.97, 0.96, 0.92), 0.3, sss=0.35, coat=0.3)
    mk = [(0.0, 0.003), (R * 0.82, 0.0025), (R * 0.95, 0.008), (R * 0.97, h * 0.3), (R * 0.89, h * 0.45), (0.0, h * 0.45)]
    lathe("bottle_milk", mk, milk)
    ink = xrb.mat("marks", (0.3, 0.55, 0.6), 0.5)
    for k in range(5):   # measuring marks on the near side
        z = h * (0.12 + 0.1 * k); a0 = math.radians(-110)
        bx = xrb.box("mark", (R * 1.03 * math.cos(a0), R * 1.03 * math.sin(a0), z), (0.012 if k % 2 == 0 else 0.007, 0.0006, 0.0012), ink, 0, rot=(0, 0, a0 + math.pi / 2)); bx.parent = root
    col = xrb.mat("collar", (0.42, 0.80, 0.74), 0.35, coat=0.6)
    lathe("bottle_collar", [(R * 0.78, h * 0.80), (R * 1.05, h * 0.81), (R * 1.08, h * 0.86), (R * 1.08, h * 0.90), (R * 0.95, h * 0.91), (R * 0.55, h * 0.915)], col)
    nip = xrb.mat("silicone", (0.85, 0.62, 0.38), 0.3, sss=0.8, trans=0.3, coat=0.4)
    lathe("bottle_nipple", [(R * 0.6, h * 0.905), (R * 0.5, h * 0.93), (R * 0.28, h * 0.97), (R * 0.22, h * 1.02), (R * 0.24, h * 1.06), (R * 0.15, h * 1.085), (0.0, h * 1.09)], nip)
    root.rotation_euler = (0, 0, rz); return root

def kitchen(cake=False, mood="night"):
    random.seed(11); xrb.world((0.004, 0.005, 0.01), 1.0)
    top_z = 0.75
    tw = xrb.wood_grain("table", (0.20, 0.10, 0.045), (0.27, 0.14, 0.065), 2.5, 0.34, 0.3, rings=False)
    xrb.box("tabletop", (0, 0.2, top_z - 0.02), (2.2, 1.3, 0.04), tw, 0.006)
    # back wall with a window (night city blue, out of focus), a shelf with jars
    wall = xrb.mat("wall", (0.36, 0.30, 0.25), 0.85, bump=0.03, bscale=30)
    plane("wall", (0, 1.7, 1.2), (5, 2.4), wall, rot=(math.radians(90), 0, 0))
    win = emit_mat("window", (0.10, 0.18, 0.36), 1.6, (0.0, 0.0, 0.0)); plane("window", (0.35, 1.68, 1.35), (0.9, 0.8), win, rot=(math.radians(90), 0, 0))
    frm = xrb.mat("winframe", (0.08, 0.07, 0.06), 0.6)
    for x in (-0.1, 0.35, 0.8): xrb.box("mullion", (x, 1.66, 1.35), (0.03, 0.03, 0.82), frm, 0.003)
    for z in (0.95, 1.35, 1.75): xrb.box("transom", (0.35, 1.66, z), (0.93, 0.03, 0.03), frm, 0.003)
    for k in range(14):   # far city lights through the window (bokeh)
        xrb.sphere("citylight", (random.uniform(-0.05, 0.75), 1.69, random.uniform(1.0, 1.7)), 0.008, emit_mat("cl", random.choice([(1, 0.75, 0.4), (1, 0.9, 0.7), (0.6, 0.75, 1)]), 25))
    shelf = xrb.box("shelf", (-0.85, 1.6, 1.45), (1.0, 0.2, 0.03), frm, 0.004)
    glass = xrb.mat("jar", (0.9, 0.95, 0.92), 0.05, trans=1.0)
    for k, x in enumerate((-1.22, -1.0, -0.74, -0.52)):
        xrb.cyl("jar", (x, 1.6, 1.52), 0.045, 0.11 + 0.03 * (k % 2), glass, verts=32)
    # a pendant lamp above the table (warm pool of light) + cool window fill
    xrb.spot((0.05, 0.15, 1.75), (0, 0, 0), 260 if not cake else 60, (1.0, 0.78, 0.52), 70, 0.8, 0.25, name="pendant")
    xrb.area((-0.8, 1.4, 1.4), (math.radians(-70), 0, math.radians(180)), 18 if not cake else 7, (0.45, 0.6, 1.0), 1.0, name="winfill")
    xrb.area((1.4, -1.2, 1.2), (math.radians(60), 0, math.radians(50)), 6, (1.0, 0.85, 0.7), 1.5, name="kick")
    shade = xrb.mat("shade", (0.05, 0.05, 0.05), 0.4, metal=0.6)
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.04, depth=0.2, location=(0.05, 0.15, 1.85)); sh = bpy.context.object; sh.name = "lampshade"; sh.data.materials.append(shade)
    # the two shoes: his first bootie and his sneaker today
    P = {}
    if not cake:
        P["bottle"] = baby_bottle((-0.12, 0.05, top_z), 0.3)
        P["sneaker"] = sneaker((0.16, 0.24, top_z), math.radians(-78))
    # mug and a framed photo behind (the photo is a warm out-of-focus print: no faces)
    cer = xrb.mat("mug", (0.12, 0.22, 0.30), 0.25, coat=0.6)
    mug = xrb.cyl("mug", (0.50, 0.42, top_z + 0.05), 0.042, 0.10, cer, verts=48); xrb.subsurf(mug, 1)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.007, location=(0.545, 0.42, top_z + 0.055), rotation=(math.radians(90), 0, 0)); hd = bpy.context.object; hd.data.materials.append(cer)
    xrb.cyl("tea", (0.50, 0.42, top_z + 0.092), 0.038, 0.004, xrb.mat("teaq", (0.18, 0.07, 0.02), 0.05, coat=1.0))
    fr = xrb.box("photoframe", (-0.42, 0.62, top_z + 0.11), (0.18, 0.015, 0.23), xrb.mat("pframe", (0.25, 0.16, 0.08), 0.4, coat=0.5), 0.004, rot=(math.radians(-10), 0, math.radians(14)))
    pm = bpy.data.materials.new("print"); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (0.35, 0.42, 0.55, 1); r.color_ramp.elements[1].color = (1.0, 0.78, 0.55, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], g.inputs["Vector"]); nt.links.new(g.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.15
    ph = xrb.box("photo", (-0.42, 0.611, top_z + 0.11), (0.15, 0.004, 0.19), pm, 0, rot=(math.radians(-10), 0, math.radians(14)))
    if cake:
        P.update(cake_set(top_z))
    return P, top_z

def number_candle(ch, loc, h=0.07):
    wax = xrb.mat("wax" + ch, (0.55, 0.85, 0.80), 0.35, sss=0.4)
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, 0)); t = bpy.context.object; t.data.body = ch; t.data.align_x = "CENTER"
    t.data.size = h; t.data.extrude = 0.008; t.data.bevel_depth = 0.002; t.data.materials.append(wax); t.name = "candle" + ch
    wick = xrb.cyl("wick", (loc[0], loc[1], loc[2] + h * 0.74), 0.0012, 0.012, xrb.mat("wickm", (0.02, 0.02, 0.02), 0.8))
    fl = xrb.sphere("flame" + ch, (loc[0], loc[1], loc[2] + h * 0.74 + 0.016), 0.007, emit_mat("flm", (1.0, 0.55, 0.18), 18), scale=(0.7, 0.7, 1.9))
    lt = xrb.point((loc[0], loc[1], loc[2] + h * 0.74 + 0.03), 2.5, (1.0, 0.6, 0.3), 0.01, name="candlelight")
    return fl, lt

def cake_set(top_z):
    plate = xrb.cyl("plate", (0.0, 0.0, top_z + 0.006), 0.17, 0.012, xrb.mat("plate", (0.9, 0.9, 0.88), 0.15, coat=0.8), verts=64)
    fro = xrb.mat("frosting", (0.96, 0.90, 0.84), 0.5, sss=0.15, bump=0.15, bscale=40)
    sponge = xrb.cyl("cake", (0.0, 0.0, top_z + 0.066), 0.12, 0.11, fro, verts=96)
    bv = sponge.modifiers.new("b", "BEVEL"); bv.width = 0.012; bv.segments = 5; xrb.smooth(sponge)
    for k in range(24):   # piped frosting beads round the top edge
        a = 2 * math.pi * k / 24
        xrb.sphere("bead", (0.108 * math.cos(a), 0.108 * math.sin(a), top_z + 0.121), 0.009, fro, seg=16)
    berry = xrb.mat("berry", (0.45, 0.03, 0.06), 0.25, coat=0.8)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3; xrb.sphere("berry", (0.075 * math.cos(a), 0.075 * math.sin(a), top_z + 0.128), 0.011, berry, seg=20)
    f2, l2 = number_candle("2", (-0.03, 0.0, top_z + 0.121)); f7, l7 = number_candle("7", (0.03, 0.0, top_z + 0.121))
    return {"cake": sponge, "flame2": f2, "flame7": f7, "cl2": l2, "cl7": l7}

def flicker(objs, lights, n, seed=5, fps=30):
    random.seed(seed)
    for f in range(1, n + 2):
        tt = (f - 1) * 30.0 / fps + 1
        for k, o in enumerate(objs):
            s = 1.0 + 0.10 * math.sin(tt * 0.9 + k * 2.1) + 0.05 * math.sin(tt * 2.3 + k)
            key_obj(o, f, scale=(0.7, 0.7, 1.9 * s))
        for k, L in enumerate(lights):
            L.data.energy = 2.5 * (1 + 0.12 * math.sin(tt * 0.9 + k * 2.1)); L.data.keyframe_insert("energy", frame=f)

def anim_k1(fps, n):
    """Opening (0-4 s): low dolly along the table from the knitted bootie to the son's sneaker; focus pulls bootie -> sneaker."""
    P, z = kitchen()
    focus = xrb.empty("focus_pt", (-0.16, 0.10, z + 0.03))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((-0.55, -0.55, z + 0.12), tgt, lens=55, fstop=2.0, focus=focus)
    for f in range(1, n + 2):
        u = ease((f - 1) / max(1, n - 1))
        focus.location = lerp((-0.16, 0.10, z + 0.03), (0.12, 0.24, z + 0.05), ease(min(1, max(0, (u - 0.2) / 0.6)))); focus.keyframe_insert("location", frame=f)
    key_cam(cam, tgt, n, lambda u: (lerp((-0.44, -0.34, z + 0.15), (-0.26, -0.50, z + 0.19), eo(u)), lerp((-0.10, 0.08, z + 0.05), (0.0, 0.14, z + 0.06), eo(u))))
    return dict(exposure=-0.3, shutter=SHUT)

def anim_k6(fps, n):
    """'Twenty-seven YEARS?!' (19.3-21.1 s): his 27th birthday cake on the same table, candles 2 and 7 burning; slow push-in."""
    P, z = kitchen(cake=True)
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0, -0.7, z + 0.2), tgt, lens=50, fstop=2.2, focus=P["flame2"])
    flicker([P["flame2"], P["flame7"]], [P["cl2"], P["cl7"]], n, fps=fps)
    key_cam(cam, tgt, n, lambda u: (lerp((0.10, -0.78, z + 0.20), (0.04, -0.56, z + 0.17), eo(u)), lerp((0.0, 0.0, z + 0.16), (0.0, 0.0, z + 0.17), eo(u))))
    return dict(exposure=-0.2, shutter=SHUT)

def anim_k11(fps, n):
    """Echo (37-40.8 s): back on the table, the camera rises and pulls back to hold the bootie and the sneaker together."""
    P, z = kitchen()
    focus = xrb.empty("focus_pt", (0.0, 0.18, z + 0.04))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.3, -0.4, z + 0.12), tgt, lens=50, fstop=2.4, focus=focus)
    key_cam(cam, tgt, n, lambda u: (lerp((-0.02, -0.66, z + 0.15), (-0.12, -0.86, z + 0.29), ease(u)), lerp((0.01, 0.14, z + 0.06), (0.01, 0.14, z + 0.05), ease(u))))
    return dict(exposure=-0.3, shutter=SHUT)

# ------------------------------------------------------------------ cells
def rbc_mesh():
    """Biconcave red blood cell (one shared mesh, instanced)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=20); o = bpy.context.object; o.name = "rbc_src"
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        r = min(1.0, math.hypot(v.co.x, v.co.y)); s = 1 if v.co.z >= 0 else -1
        th = 0.08 + 0.52 * r * r - 0.30 * r ** 4 if r < 0.98 else 0.1
        v.co.z = s * max(0.05, th) * 0.7
    bm.to_mesh(o.data); bm.free(); xrb.smooth(o)
    m = xrb.mat("rbc", (0.62, 0.05, 0.04), 0.38, coat=0.35, sheen=0.3); o.data.materials.append(m)
    me = o.data; bpy.data.objects.remove(o)   # keep only the shared mesh (no stray source object at the origin)
    return me

def rbc(me, name, loc, r):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.scale = (r, r, r)
    o.rotation_euler = (random.uniform(0, 6.28), random.uniform(0, 6.28), 0); return o

def cell(name, loc, r, col=MINT, es=4.0, light=0.6):
    """A glowing nucleated cell: soft translucent membrane + brighter nucleus (+ a tiny light so it lights the blood around it)."""
    root = xrb.empty(name, loc)
    # membrane tone: the tuned Mint recipe for the son's cells, a uniform darkening for any other colour (the mother's amber
    # cells came out green when the Mint recipe was applied to them: DEFECTS.jsonl 2026-12-23 cell_colour)
    deep = (col[0] * 0.25, col[1] * 0.75, col[2] * 0.68) if tuple(col) == MINT else tuple(c * 0.72 for c in col)
    import colorsys
    assert abs(colorsys.rgb_to_hsv(*deep)[0] - colorsys.rgb_to_hsv(*col)[0]) < 0.06, f"cell {name}: membrane hue drifted from {col}"
    mem = xrb.sphere(name + "_mem", (0, 0, 0), r, xrb.mat(name + "_m", deep, 0.25, emit=deep, es=es * 0.06, trans=0.45, coat=0.6, bump=0.6, bscale=18), seg=64)
    tx = bpy.data.textures.get("cellshape") or bpy.data.textures.new("cellshape", "CLOUDS")
    tx.noise_scale = 0.6; dm = mem.modifiers.new("shape", "DISPLACE"); dm.texture = tx; dm.strength = r * 0.18; dm.texture_coords = "LOCAL"
    nuc = xrb.sphere(name + "_nuc", (r * 0.2, -r * 0.35, r * 0.1), r * 0.42, emit_mat(name + "_n", col, es * 0.5, deep), seg=32)
    mem.parent = root; nuc.parent = root
    if light:
        L = xrb.point((0, 0, 0), light, col, r, name=name + "_glow"); L.parent = root
    return root

def vessel_wall(path_pts, radius, name="vessel"):
    m = xrb.mat("wall", (0.42, 0.06, 0.06), 0.62, bump=0.25, bscale=6, spec=0.25, sheen=0.4)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]   # darker veins in the wall
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 2.2
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (0.15, 0.01, 0.02, 1)
    rp.color_ramp.elements[1].position = 0.06; rp.color_ramp.elements[1].color = (0.50, 0.09, 0.08, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    t = xrb.tube(name, [Vector(p) for p in path_pts], radius, m, res=24); t.data.bevel_resolution = 12
    return t

def vessel_set(seed=2, n_rbc=90, length=14.0, R=1.0, avoid=(0.0, 0.0, 0.35)):
    random.seed(seed); xrb.world((0.0, 0.0, 0.0))
    pts = [(0, -6, 0), (0.0, length * 0.45, 0.0), (0.05, length + 4, 0.0)]
    vessel_wall(pts, R)
    me = rbc_mesh(); cells = []
    for k in range(n_rbc):
        a = random.uniform(0, 6.28); rr = R * 0.82 * math.sqrt(random.random())
        if math.hypot(rr * math.cos(a) - avoid[0], rr * math.sin(a) - avoid[1]) < avoid[2]: continue
        cells.append(rbc(me, "rbc", (rr * math.cos(a), random.uniform(-1.5, length - 1), rr * math.sin(a)), random.uniform(0.11, 0.14)))
    return cells

def drift(cells, n, fps, speed, axis=1, tumble=0.6, seed=4):
    """Blood flow: each cell moves with the flow (faster in the middle: laminar), tumbling slowly."""
    random.seed(seed)
    for o in cells:
        p0 = o.location.copy(); r0 = Vector(o.rotation_euler); rad = math.hypot(p0.x, p0.z)
        v = speed * (1.0 - 0.6 * min(1, rad)) * random.uniform(0.85, 1.15); w = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * tumble
        for f in range(1, n + 2):
            t = (f - 1) / fps; p = p0.copy(); p[axis] += v * t
            key_obj(o, f, loc=p, rot=tuple(r0 + w * t))

def vessel_lights(cam):
    L = xrb.point((0, 0, 0), 25, (1.0, 0.72, 0.6), 0.6, name="headlamp"); L.parent = cam; L.location = (0.25, 0.3, 0.2)
    return L

def anim_k2(fps, n):
    """'My son is still INSIDE me?!' (4.1-7.9 s): we travel down her blood vessel with the flow; ahead, one Mint cell rides along."""
    cells = vessel_set(2, 110, avoid=(-0.18, 0.12, 0.3)); drift(cells, n, fps, 0.55)
    you = cell("youcell", (0.12, 2.0, -0.05), 0.16); y0 = Vector(you.location)
    for f in range(1, n + 2):
        t = (f - 1) / fps; key_obj(you, f, loc=y0 + Vector((0.05 * math.sin(t * 1.3), 0.62 * t, 0.04 * math.sin(t * 0.9))), rot=(0.2 * t, 0.5 * t, 0))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0, -1, 0), tgt, lens=24, fstop=2.8, focus=you); vessel_lights(cam)
    T = n / fps
    key_cam(cam, tgt, n, lambda u: (Vector((-0.18, -0.6 + 0.62 * u * T + 1.0 * ease(u), 0.12)), y0 + Vector((0, 0.62 * u * T, 0))))
    return dict(exposure=0.5, bounces=4)

def anim_k4(fps, n):
    """'And then they left. Right?' / 'Some stay.' (11.5-15.0 s): Mint cells wash away downstream; one slows and holds on to the wall."""
    cells = vessel_set(6, 80, avoid=(0.1, 0.0, 0.4)); drift(cells, n, fps, 0.8)
    random.seed(9); T = n / fps; movers = []
    for k in range(5):
        c = cell(f"leaver{k}", (random.uniform(-0.4, 0.4), 1.2 + k * 0.45, random.uniform(-0.4, 0.4)), 0.13, es=3.0, light=0.3); movers.append((c, Vector(c.location), random.uniform(1.0, 1.4)))
    stay = cell("staycell", (0.55, 1.6, -0.62), 0.15, es=5.0, light=0.7); s0 = Vector(stay.location); wall = Vector((0.66, 3.3, -0.72))
    for f in range(1, n + 2):
        t = (f - 1) / fps
        for c, p0, v in movers: key_obj(c, f, loc=p0 + Vector((0, v * t * (0.4 + 0.6 * ease(t / T)) * 1.6, 0)))
        u = ease(min(1, t / (T * 0.72))); key_obj(stay, f, loc=s0.lerp(wall, u), rot=(0.3 * t * (1 - u), 0.4 * t * (1 - u), 0))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0, -0.5, 0), tgt, lens=28, fstop=3.2, focus=stay); vessel_lights(cam)
    key_cam(cam, tgt, n, lambda u: (Vector((0.0 + 0.2 * ease(u), 0.0 + 1.6 * ease(u), 0.1 - 0.15 * ease(u))), Vector((0.2, 3.0, -0.2)).lerp(wall + Vector((-0.15, 0, 0.12)), ease(u))))
    return dict(exposure=0.5, bounces=4)

# ------------------------------------------------------------------ placenta
def villus_tree(p0, d, depth, rng, m, length, r, out):
    """Branching chorionic villus (fetal side of the placenta): a stem that splits again and again into fine,
    knobbly terminal villi, all hanging into the mother's blood."""
    p0 = Vector(p0); d = d.normalized(); pts = [p0]
    for k in range(1, 5):
        d = (d + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(-0.15, 0.1)))).normalized(); pts.append(pts[-1] + d * length / 4)
    xrb.tube("villus", pts, r, m, res=8); out.append((pts[-1], r))
    xrb.sphere("villtip", tuple(pts[-1]), r * 1.25, m, seg=16)
    if depth > 0:
        for k in range(3):
            q = pts[rng.randint(1, 3)]; nd = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1.2, -0.2)))
            villus_tree(q, nd, depth - 1, rng, m, length * 0.55, r * 0.6, out)
    else:
        for k in range(4):   # terminal knobs (the villus 'buds' where mother and baby exchange)
            q = pts[rng.randint(1, 4)]; xrb.sphere("bud", tuple(q + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 0))).normalized() * r * 1.6), r * 0.9, m, seg=12)
    return out

def placenta_set(seed=3):
    rng = random.Random(seed); xrb.world((0.0, 0.0, 0.0))
    vm = xrb.mat("villus", (0.70, 0.30, 0.30), 0.45, sss=0.8, coat=0.4)
    nt = vm.node_tree; b = nt.nodes["Principled BSDF"]   # fine fetal capillaries showing through the villus skin
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 9
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.35, 0.03, 0.06, 1); rp.color_ramp.elements[1].position = 0.08; rp.color_ramp.elements[1].color = (0.78, 0.38, 0.36, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    tips = []
    for k in range(11):
        x = -4 + k * 0.8 + rng.uniform(-0.3, 0.3); y = rng.uniform(0.8, 5.0)
        villus_tree((x, y, 2.5), Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), -1)), 2, rng, vm, 2.4, 0.13, tips)
    roof = xrb.mat("plate", (0.30, 0.06, 0.06), 0.6, sss=0.5, bump=0.4, bscale=3)
    xrb.box("chorion", (0, 3, 2.7), (14, 10, 0.5), roof, 0.1)
    me = rbc_mesh(); cells = []
    for k in range(90):
        cells.append(rbc(me, "rbc", (rng.uniform(-4, 4), rng.uniform(0.3, 5.5), rng.uniform(-1.8, 2.0)), rng.uniform(0.10, 0.13)))
    xrb.point((1.0, 6.5, 0.8), 260, (1.0, 0.55, 0.45), 1.5, name="backlight")    # behind the villi: they glow translucent
    xrb.point((-1.0, -2.0, 1.5), 160, (1.0, 0.8, 0.7), 1.5, name="key"); xrb.point((2.5, 1.0, 2.0), 90, (1.0, 0.6, 0.55), 1.0, name="side")
    return cells, tips

def anim_k3(fps, n):
    """'A few of his cells. They crossed over in pregnancy.' (7.9-11.5 s): Mint cells slip out of the villi into the mother's blood."""
    cells, tips = placenta_set(3); drift(cells, n, fps, 0.18, axis=0, tumble=0.4)
    rng = random.Random(8); T = n / fps; chosen = sorted(tips, key=lambda p: (p[0].y, abs(p[0].x)))[:6]; crossers = []
    for k, (p, r) in enumerate(chosen):
        c = cell(f"cross{k}", tuple(p), 0.12, es=3.5, light=0.35); crossers.append((c, p, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.9, -0.5), rng.uniform(-0.7, -0.3))), k * 0.35))
    for f in range(1, n + 2):
        t = (f - 1) / fps
        for c, p, d, delay in crossers:
            u = ease(max(0, min(1, (t - delay) / (T * 0.8)))); key_obj(c, f, loc=p + d * (u * 1.6), scale=(1 + 0 * u,) * 3)
    lead, lp, ld, ldel = crossers[0]
    def lead_at(u):
        t = u * T; w = ease(max(0, min(1, (t - ldel) / (T * 0.8)))); return lp + ld * (w * 1.6)
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0, -3, 0), tgt, lens=32, fstop=2.8, focus=lead)
    key_cam(cam, tgt, n, lambda u: (Vector((-1.1 + 1.2 * ease(u), -3.2 + 0.7 * ease(u), -0.2 + 0.35 * ease(u))) + Vector((lp.x * 0.6, 0, lp.z - 0.3)) * 0 , lead_at(u) + Vector((0, 0, 0.15))))
    return dict(exposure=-0.2)

def anim_k10(fps, n):
    """'And it works both ways.' (35.5-37.0 s): the same villi, now warm cells of the mother slip IN toward the baby's side."""
    cells, tips = placenta_set(3); drift(cells, n, fps, -0.18, axis=0, tumble=0.4)
    rng = random.Random(12); T = n / fps; chosen = sorted(tips, key=lambda p: (p[0].y, -p[0].x))[:5]; movers = []
    for k, (p, r) in enumerate(chosen):
        start = p + Vector((rng.uniform(-0.3, 0.3), -1.1, -0.6)); c = cell(f"momcell{k}", tuple(start), 0.12, col=(1.0, 0.52, 0.16), es=2.4, light=0.35)
        movers.append((c, start, p))
    for f in range(1, n + 2):
        t = (f - 1) / fps
        for c, a, b in movers: key_obj(c, f, loc=a.lerp(b, ease(min(1, t / (T * 1.05))) * 0.9))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0, -3, 0), tgt, lens=35, fstop=2.8, focus=movers[0][0])
    key_cam(cam, tgt, n, lambda u: (Vector((1.2 - 0.6 * ease(u), -3.0 + 0.3 * ease(u), -0.6 + 0.2 * ease(u))), Vector((chosen[0][0].x, chosen[0][0].y - 0.5, chosen[0][0].z - 0.2))))
    return dict(exposure=-0.2)

# ------------------------------------------------------------------ lab tube
def lab_bench(cold=True):
    xrb.world((0.003, 0.005, 0.008))
    steel = xrb.mat("steel", (0.55, 0.57, 0.6), 0.28, metal=1.0, bump=0.02, bscale=200)
    xrb.box("bench", (0, 0.3, 0.88), (2.4, 1.2, 0.04), xrb.mat("benchtop", (0.025, 0.03, 0.035), 0.75), 0.005)
    wall = xrb.mat("labwall", (0.18, 0.22, 0.25), 0.7); plane("labwall", (0, 1.4, 1.5), (5, 2.5), wall, rot=(math.radians(90), 0, 0))
    for k in range(6):   # out-of-focus lab glassware + instrument LEDs on the back shelf
        xrb.cyl("flask", (-0.9 + k * 0.33, 1.15, 0.98 + 0.02 * (k % 3)), 0.04 + 0.01 * (k % 2), 0.18 + 0.04 * (k % 3), xrb.mat("lg", (0.9, 0.95, 1.0), 0.03, trans=1.0), verts=32)
        xrb.sphere("led", (-0.85 + k * 0.33, 1.3, 1.25), 0.006, emit_mat("ledm", random.choice([(0.3, 1, 0.6), (1, 0.4, 0.2), MINT]), 30))
    return steel

def anim_k5(fps, n):
    """'One mom still had them 27 years later.' (15.0-19.3 s): a single blood sample in a rack; the camera glides in to the tube."""
    random.seed(21); steel = lab_bench(); z = 0.90
    glass = xrb.mat("tubeglass", (0.95, 0.97, 1.0), 0.02, trans=1.0)
    blood = xrb.mat("blood", (0.25, 0.005, 0.01), 0.08, sss=0.3, coat=1.0)
    cap = xrb.mat("cap", (0.35, 0.22, 0.6), 0.45)
    # rack: two rails + legs
    for yy in (-0.02, 0.06):
        xrb.box("rail", (0.0, yy, z + 0.09), (0.5, 0.02, 0.008), steel, 0.002)
    for xx in (-0.24, 0.24):
        xrb.box("leg", (xx, 0.02, z + 0.045), (0.01, 0.1, 0.09), steel, 0.002)
    hero = None
    for k, x in enumerate((-0.18, -0.09, 0.0, 0.09, 0.18)):
        full = k == 2
        t = xrb.cyl("tube", (x, 0.02, z + 0.07), 0.008, 0.11, glass, verts=32)
        if full:
            hero = xrb.cyl("bloodcol", (x, 0.02, z + 0.055), 0.0072, 0.075, blood, verts=32)
            xrb.cyl("tubecap", (x, 0.02, z + 0.13), 0.0095, 0.018, cap, verts=32)
            lab = xrb.cyl("label", (x, 0.02, z + 0.085), 0.0083, 0.04, xrb.mat("paper", (0.92, 0.9, 0.85), 0.8), verts=32)
            lab.scale = (1, 1, 1)
        else:
            xrb.cyl("tubecap", (x, 0.02, z + 0.13), 0.0095, 0.018, xrb.mat("capo", (0.6, 0.6, 0.62), 0.5), verts=32)
    xrb.spot((0.35, -0.35, z + 0.6), (math.radians(42), 0, math.radians(40)), 90, (1.0, 0.86, 0.7), 35, 0.6, 0.05, name="lamp")
    xrb.area((-0.6, 0.6, z + 0.5), (math.radians(70), 0, math.radians(-130)), 7, (0.5, 0.7, 1.0), 0.8, name="fill")
    xrb.area((0, 0.35, z + 0.25), (math.radians(-60), 0, 0), 2.5, (0.7, 0.85, 1.0), 0.4, name="rim")
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.3, -0.5, z + 0.2), tgt, lens=60, fstop=2.8, focus=hero)
    key_cam(cam, tgt, n, lambda u: (lerp((0.22, -0.62, z + 0.16), (0.05, -0.28, z + 0.10), ease(u)), lerp((0.0, 0.02, z + 0.08), (0.0, 0.02, z + 0.075), ease(u))))
    return dict(exposure=-0.3, shutter=SHUT)

# ------------------------------------------------------------------ brain
def brain(loc=(0, 0, 0), scale=1.0):
    """Anatomical brain specimen: two hemispheres with folded cortex (displaced marble ridges), cerebellum, brainstem."""
    root = xrb.empty("brain", loc)
    tex = bpy.data.textures.new("gyri", "MARBLE"); tex.marble_type = "SHARPER"; tex.noise_basis = "BLENDER_ORIGINAL"; tex.noise_scale = 0.011; tex.turbulence = 5; tex.noise_depth = 2
    tm = bpy.data.textures.new("gyri2", "STUCCI"); tm.noise_scale = 0.012; tm.turbulence = 6
    cortex = xrb.mat("cortex", (0.72, 0.52, 0.48), 0.45, sss=0.6, coat=0.35)
    nt = cortex.node_tree; b = nt.nodes["Principled BSDF"]
    # gyri: thick meandering bands (distorted wave) as bump, darker and less translucent in the grooves
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, 9, 9)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.2; wv.inputs["Distortion"].default_value = 7; wv.inputs["Detail"].default_value = 2; wv.inputs["Detail Scale"].default_value = 1.2
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = 0.15; gr.inputs["From Max"].default_value = 0.55
    nt.links.new(wv.outputs["Fac"], gr.inputs["Value"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(gr.outputs["Result"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.50, 0.28, 0.26, 1); rp.color_ramp.elements[1].position = 0.28; rp.color_ramp.elements[1].color = (0.80, 0.62, 0.57, 1)
    nt.links.new(gr.outputs["Result"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    hemis = []
    for s in (-1, 1):
        h = xrb.sphere(f"hemi{s}", (0, 0, 0), 0.5, cortex, seg=128)
        bm = bmesh.new(); bm.from_mesh(h.data)
        for v in bm.verts:
            x, y, z = v.co
            xn = s * 0.004 + (x * 0.135 if x * s > 0 else x * 0.008)
            zn = (z * 0.19 if z > 0 else z * 0.11) - 0.025 * max(0.0, -z * 2) * max(0.0, -y * 2)
            yn = y * 0.34 * (1 - 0.08 * max(0.0, z * 2))
            v.co = Vector((xn, yn, zn))
        bm.to_mesh(h.data); bm.free()
        ss = h.modifiers.new("ss0", "SUBSURF"); ss.levels = ss.render_levels = 2
        d = h.modifiers.new("gyri", "DISPLACE"); d.texture = tex; d.strength = 0.007; d.mid_level = 0.5; d.texture_coords = "LOCAL"
        xrb.smooth(h); h.parent = root; hemis.append(h)
    cb = xrb.sphere("cerebellum", (0, 0.07, -0.05), 0.045, cortex, scale=(1.5, 0.8, 0.7), seg=64)
    d = cb.modifiers.new("folia", "DISPLACE"); d.texture = tm; d.strength = 0.003; cb.parent = root
    st = xrb.cyl("stem", (0, 0.04, -0.08), 0.014, 0.06, cortex, rot=(math.radians(25), 0, 0)); xrb.subsurf(st, 1); st.parent = root
    root.scale = (scale,) * 3
    return root, hemis

def brain_points(root, n=46, seed=5):
    """Mint points on the cortex surface (male DNA found in many regions, Chan et al. 2012): placed on real vertices."""
    rng = random.Random(seed); m = emit_mat("dna", (0.30, 0.95, 0.80), 1.4, (0.1, 0.6, 0.5)); pts = []
    hemis = [o for o in root.children if o.name.startswith("hemi")]
    for k in range(n):
        h = rng.choice(hemis); vs = h.data.vertices
        while True:
            v = vs[rng.randrange(len(vs))]
            if v.normal.z > -0.2 and abs(v.co.x) > 0.02 and v.normal.dot(Vector((0.55, -0.6, 0.45))) > 0.15: break
        p = xrb.sphere("dnapt", tuple(v.co + v.normal * 0.007), 0.0034, m, seg=16); p.parent = root; pts.append(p)
    return pts

def brain_lab():
    xrb.world((0.002, 0.003, 0.005))
    xrb.box("table", (0, 0, 0.86), (1.6, 1.0, 0.04), xrb.mat("labtable", (0.05, 0.055, 0.06), 0.4, coat=0.3), 0.005)
    tray = xrb.box("tray", (0, 0, 0.885), (0.42, 0.32, 0.012), xrb.mat("tray", (0.6, 0.62, 0.65), 0.22, metal=1.0, bump=0.02, bscale=300), 0.01)
    wall = xrb.mat("labwall2", (0.10, 0.13, 0.16), 0.7); plane("labwall", (0, 1.1, 1.4), (4, 2), wall, rot=(math.radians(90), 0, 0))
    random.seed(31)
    for k in range(5):
        xrb.cyl("jar", (-0.6 + k * 0.3, 0.8, 0.98), 0.06, 0.2, xrb.mat("jarg", (0.85, 0.95, 0.9), 0.04, trans=1.0), verts=32)
        xrb.sphere("led", (-0.55 + k * 0.3, 1.05, 1.3), 0.006, emit_mat("ledm", random.choice([(0.3, 1, 0.6), (1, 0.4, 0.2), MINT]), 30))
    xrb.spot((0.0, -0.1, 1.7), (math.radians(4), 0, 0), 160, (0.92, 0.96, 1.0), 30, 0.5, 0.15, name="surgical")
    xrb.area((-0.7, -0.5, 1.2), (math.radians(55), 0, math.radians(-50)), 15, (0.6, 0.75, 1.0), 1.0, name="fill")
    xrb.area((0.6, 0.7, 1.1), (math.radians(-60), 0, math.radians(150)), 25, (0.5, 0.9, 0.85), 0.8, name="rim")
    root, hemis = brain((0, 0, 0.955), 1.0)
    return root

def pop_points(pts, n, fps, t0, t1, seed=3):
    rng = random.Random(seed); order = list(pts); rng.shuffle(order)
    for k, p in enumerate(order):
        ts = t0 + (t1 - t0) * k / max(1, len(order) - 1)
        for f in range(1, n + 2):
            t = (f - 1) / fps; u = ease((t - ts) / 0.35); s = max(0.001, u * (1 + 0.25 * math.sin(min(1, (t - ts) / 0.35) * math.pi)))
            key_obj(p, f, scale=(s, s, s))

def anim_k7(fps, n):
    """'The science of you. Then scientists looked inside women's brains.' (23.4-28.5 s): the specimen on the tray; slow dolly in."""
    root = brain_lab(); focus = xrb.empty("focus_pt", (0, 0, 0.97))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.6, -0.9, 1.3), tgt, lens=45, fstop=2.8, focus=focus)
    key_cam(cam, tgt, n, lambda u: (lerp((0.62, -0.95, 1.30), (0.30, -0.52, 1.12), ease(u)), lerp((0, 0.02, 0.96), (0, 0.0, 0.97), ease(u))))
    return dict(exposure=-0.3)

def anim_k8(fps, n):
    """'My BRAIN?!' (28.5-31.0 s): push in on the cortex while Mint points light up one after another."""
    root = brain_lab(); pts = brain_points(root); pop_points(pts, n, fps, 0.25, n / fps - 0.3)
    focus = xrb.empty("focus_pt", (0.03, -0.03, 1.0))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.3, -0.5, 1.12), tgt, lens=50, fstop=3.2, focus=focus)
    key_cam(cam, tgt, n, lambda u: (lerp((0.30, -0.52, 1.12), (0.16, -0.30, 1.06), ease(u)), lerp((0, 0.0, 0.97), (0.02, -0.02, 0.985), ease(u))))
    return dict(exposure=-0.3)

def anim_k9(fps, n):
    """'Male DNA, likely from sons, in 63 percent.' (31.0-35.5 s): a slow orbit around the brain, all points glowing."""
    root = brain_lab(); pts = brain_points(root)
    focus = xrb.empty("focus_pt", (0, 0, 0.98))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.3, -0.5, 1.1), tgt, lens=42, fstop=4.0, focus=focus)
    def path(u):
        a = math.radians(-60 + 55 * ease(u)); r = 0.44 - 0.04 * ease(u)
        return Vector((r * math.cos(a), r * math.sin(a), 1.16 - 0.04 * ease(u))), Vector((0, 0, 0.975))
    key_cam(cam, tgt, n, path)
    return dict(exposure=-0.3)

def anim_k789(fps, n):
    """One continuous take in the brain lab (23.4-35.75 s, CINE_PROTOCOL: no cuts inside one place):
    dolly in to the specimen ('Then scientists looked inside women's brains'), keep closing in while the Mint points light up
    one after another ('My BRAIN?!'), then a slow orbit around the glowing brain ('...in 63 percent')."""
    root = brain_lab(); pts = brain_points(root); T = n / fps
    pop_points(pts, n, fps, 5.35, 7.5)
    focus = xrb.empty("focus_pt", (0, 0, 0.97))
    tgt = xrb.empty("cam_t", (0, 0, 0)); cam = xrb.camera((0.62, -0.95, 1.3), tgt, lens=45, fstop=3.2, focus=focus)
    r0, a0, z0 = math.hypot(0.62, 0.95), math.atan2(-0.95, 0.62), 1.30
    def path(u):
        k = ease(min(1.0, u / 0.62)); r = r0 + (0.47 - r0) * k; z = z0 + (1.07 - z0) * k + 0.03 * ease(max(0.0, (u - 0.62) / 0.38))
        a = a0 + math.radians(52) * ease(u)
        f = Vector((0, 0.02, 0.96)).lerp(Vector((0.0, -0.005, 0.978)), k)
        return Vector((r * math.cos(a), r * math.sin(a), z)), f
    key_cam(cam, tgt, n, path)
    for f in range(1, n + 2):
        u = (f - 1) / max(1, n - 1); focus.location = path(min(1.0, u))[1] + Vector((0.0, -0.03 * ease(min(1.0, u / 0.62)), 0.01)); focus.keyframe_insert("location", frame=f)
    return dict(exposure=-0.3, shutter=SHUT)

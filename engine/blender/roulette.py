"""xr060 (Blender-first, owner 22/12/2026): roulette scenes, all procedural.
python3 engine/blender/roulette.py <shot> <out.png> [samples] [scale] [layer]
shots: top (top-down modern wheel; layers: bowl | rotor | ball), hero (3/4 spinning wheel, motion blur), zero (macro green zero),
       mc_wide / mc_coins / mc_top (Monte Carlo 1800s), shoe / shoe_x (X-ray) / shoe_tap0 / shoe_tap1, ear0 / ear1 (earpiece wire),
       ldn (London 2004 table), dome (security camera over the table)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import xrb

ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}

def revolve(name, prof, m, seg=128, a0=0.0, a1=2 * math.pi, closed=True):
    """Lathe: prof = [(r, z), ...] revolved around Z."""
    bm = bmesh.new(); rings = []; n = seg if closed else seg + 1
    for k in range(n):
        a = a0 + (a1 - a0) * k / seg; rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for (r, z) in prof])
    for k in range(seg):
        A, B = rings[k], rings[(k + 1) % len(rings)] if closed else rings[k + 1]
        for i in range(len(prof) - 1): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    xrb.smooth(o); o.data.materials.append(m); return o

def wheel(style="modern", loc=(0, 0, 0), spin=0.0):
    """Returns dict(bowl=[objs], rotor=empty, rotor_objs=[...], ball=obj). Diameter ~0.84 m."""
    old = style == "old"
    M = dict(
        wood=xrb.wood_grain("w_wood", (0.12, 0.04, 0.015) if not old else (0.2, 0.09, 0.03), (0.22, 0.09, 0.035) if not old else (0.32, 0.16, 0.06), 5, 0.22, 0.9),
        track=xrb.mat("w_track", (0.08, 0.05, 0.03) if not old else (0.18, 0.1, 0.05), 0.15, coat=1.0),
        chrome=xrb.mat("w_chrome", (0.9, 0.9, 0.92) if not old else (0.85, 0.62, 0.3), 0.08, metal=1.0),
        red=xrb.mat("w_red", (0.42, 0.006, 0.008) if not old else (0.36, 0.03, 0.015), 0.55, spec=0.2), black=xrb.mat("w_black", (0.004, 0.004, 0.005), 0.55, spec=0.15),
        green=xrb.mat("w_green", (0.0, 0.22, 0.05), 0.55, spec=0.2), white=xrb.mat("w_white", (0.9, 0.88, 0.82), 0.3),
        cone=xrb.wood_grain("w_cone", (0.2, 0.08, 0.028), (0.27, 0.11, 0.04), 26, 0.25, 0.7),
        ball=xrb.mat("w_ball", (0.95, 0.95, 0.93), 0.08, coat=1.0))
    bowl = []
    bowl.append(revolve("bowl", [(0.30, 0.02), (0.34, 0.05), (0.40, 0.085), (0.415, 0.095), (0.43, 0.1), (0.45, 0.09), (0.46, 0.0), (0.30, 0.0)], M["track"]))
    bowl.append(revolve("rim", [(0.415, 0.095), (0.418, 0.115), (0.44, 0.12), (0.465, 0.105), (0.47, 0.0), (0.46, 0.0)], M["wood"]))
    for k in range(8):   # diamonds (deflectors) on the track
        a = k * math.pi / 4 + math.pi / 8; d = xrb.box("diamond", (0.37 * math.cos(a), 0.37 * math.sin(a), 0.072), (0.026, 0.012, 0.01), M["chrome"], 0.003, rot=(0, math.radians(-25), a)); bowl.append(d)
    rot = xrb.empty("rotor", (0, 0, 0)); ro = []
    ro.append(revolve("cone", [(0.0, 0.12), (0.03, 0.118), (0.17, 0.06), (0.2, 0.05), (0.205, 0.045)], M["cone"]))
    n = 37; ri, ro_ = 0.205, 0.275; rn0, rn1 = 0.275, 0.3
    for i, num in enumerate(ORDER):
        a0 = -2 * math.pi * i / n - math.pi / n; a1 = a0 + 2 * math.pi / n
        col = M["green"] if num == 0 else (M["red"] if num in RED else M["black"])
        ro.append(revolve(f"pocket{num}", [(ri, 0.03), (ro_, 0.03)], col, seg=4, a0=a0, a1=a1, closed=False))              # pocket floor
        ro.append(revolve(f"band{num}", [(rn0, 0.045), (rn1, 0.04)], col, seg=6, a0=a0, a1=a1, closed=False))           # number band
        bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.object; t.data.body = str(num); t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
        t.data.size = 0.016; t.data.extrude = 0.0008; t.data.materials.append(M["white"])
        am = (a0 + a1) / 2; rr = (rn0 + rn1) / 2; t.location = (rr * math.cos(am), rr * math.sin(am), 0.0445); t.rotation_euler = (math.radians(-11), 0, am - math.pi / 2); t.rotation_mode = "ZXY"
        t.rotation_euler = (0, 0, 0); t.rotation_euler.z = am + math.pi / 2; ro.append(t)
        # separators (frets) between pockets
        s = xrb.box("fret", (0, 0, 0), (ro_ - ri + 0.004, 0.004, 0.022), M["chrome"], 0.0015); s.location = ((ri + ro_) / 2 * math.cos(a0), (ri + ro_) / 2 * math.sin(a0), 0.041); s.rotation_euler = (0, 0, a0); ro.append(s)
    ro.append(revolve("pocketwall", [(ro_, 0.03), (ro_ + 0.002, 0.046), (rn0, 0.046)], M["chrome"]))
    ro.append(revolve("innerwall", [(ri - 0.002, 0.05), (ri, 0.03)], M["chrome"]))
    # turret: spindle + four arms with knobs
    ro.append(xrb.cyl("spindle", (0, 0, 0.16), 0.016, 0.09, M["chrome"]))
    ro.append(xrb.sphere("cap", (0, 0, 0.21), 0.022, M["chrome"]))
    for k in range(4):
        a = k * math.pi / 2; arm = xrb.cyl("arm", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.165), 0.006, 0.1, M["chrome"], rot=(0, math.radians(90), a)); ro.append(arm)
        ro.append(xrb.sphere("knob", (0.1 * math.cos(a), 0.1 * math.sin(a), 0.165), 0.012, M["chrome"]))
    for o in ro: o.parent = rot
    rot.rotation_euler = (0, 0, spin)
    ball = xrb.sphere("ball", (0.38, 0, 0.075), 0.0095, M["ball"], seg=32)
    root = xrb.empty("wheelroot", loc);
    for o in bowl + [rot, ball]: o.parent = root
    return dict(bowl=bowl, rotor=rot, rotor_objs=ro, ball=ball, root=root, M=M)

def felt_table(z=0.0, size=(2.4, 1.6), old=False):
    felt = xrb.mat("felt", (0.008, 0.07, 0.03) if not old else (0.02, 0.09, 0.04), 0.95, sheen=0.5, bump=0.15, bscale=600)
    t = xrb.box("felt", (0, 0, z - 0.02), (size[0], size[1], 0.04), felt, 0.01)
    rail = xrb.wood_grain("rail", (0.08, 0.03, 0.012), (0.16, 0.06, 0.025), 4, 0.25, 0.8, rings=False)
    for (lx, ly, sx, sy) in ((0, size[1] / 2 + 0.06, size[0] + 0.24, 0.12), (0, -size[1] / 2 - 0.06, size[0] + 0.24, 0.12), (size[0] / 2 + 0.06, 0, 0.12, size[1]), (-size[0] / 2 - 0.06, 0, 0.12, size[1])):
        xrb.box("rail", (lx, ly, z + 0.01), (sx, sy, 0.08), rail, 0.03)
    return t

def chip(loc, col, stack=1, r=0.02, edge=(0.95, 0.95, 0.95)):
    mc = xrb.mat(f"chip{col}", col, 0.35, coat=0.4); me_ = xrb.mat("chipedge", edge, 0.4); objs = []
    for k in range(stack):
        c = xrb.cyl("chip", (loc[0] + random.uniform(-0.001, 0.001), loc[1] + random.uniform(-0.001, 0.001), loc[2] + 0.0018 + k * 0.0036), r, 0.0034, mc, verts=40)
        c.modifiers.new("b", "BEVEL").width = 0.0008
        for j in range(8):
            a = j * math.pi / 4; e = xrb.box("chipstripe", (loc[0] + r * 0.98 * math.cos(a), loc[1] + r * 0.98 * math.sin(a), c.location.z), (0.002, 0.007, 0.0036), me_, 0, rot=(0, 0, a)); objs.append(e)
        objs.append(c)
    return objs

def coins(loc, n, r=0.012, col=(0.85, 0.62, 0.25)):
    m = xrb.mat("gold", col, 0.22, metal=1.0, bump=0.05, bscale=900); objs = []
    for k in range(n): objs.append(xrb.cyl("coin", (loc[0] + random.uniform(-0.0012, 0.0012), loc[1] + random.uniform(-0.0012, 0.0012), loc[2] + 0.0011 + k * 0.0022), r, 0.002, m, verts=40))
    return objs

# ------------------------------------------------------------------ shots
def shot_top(layer, spin=0.0):
    """Top-down modern table, orthographic: rotor + ball are separate layers so HyperFrames can spin them in 2D."""
    W = wheel("modern", spin=spin); felt_table(0.0)
    for o in W["bowl"]: o.location.z += 0.0
    random.seed(4)
    for (x, y, c, n) in ((0.62, 0.32, (0.6, 0.05, 0.05), 6), (0.7, -0.22, (0.05, 0.12, 0.5), 4), (-0.6, 0.45, (0.05, 0.05, 0.05), 8), (-0.66, -0.4, (0.5, 0.35, 0.05), 5)): chip((x, y, 0.0), c, n, 0.026)
    xrb.spot((0.25, -0.35, 2.2), (math.radians(8), 0, math.radians(30)), 900, (1.0, 0.84, 0.66), 32, 0.7, 0.25); xrb.area((1.6, -1.2, 1.6), (math.radians(50), 0, math.radians(55)), 25, (0.6, 0.72, 1.0), 1.5)
    bpy.ops.object.camera_add(location=(0, 0, 3.0)); cam = bpy.context.object; cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.95; bpy.context.scene.camera = cam
    if layer == "rotor": xrb.only(W["rotor_objs"])
    elif layer == "ball": xrb.only([W["ball"]])
    elif layer == "bowl":
        for o in W["rotor_objs"] + [W["ball"]]: o.visible_camera = False
    return dict(transparent=layer in ("rotor", "ball"), exposure=-0.6)

def shot_hero():
    """3/4 low angle on a spinning wheel: real rotational motion blur in one still."""
    sc = bpy.context.scene; W = wheel("modern"); felt_table(0.0)
    random.seed(7); chip((0.55, -0.35, 0), (0.6, 0.05, 0.05), 7, 0.026); chip((0.62, -0.28, 0), (0.05, 0.05, 0.05), 4, 0.026)
    W["rotor"].rotation_euler = (0, 0, 0); W["rotor"].keyframe_insert("rotation_euler", frame=1); W["rotor"].rotation_euler = (0, 0, 0.9); W["rotor"].keyframe_insert("rotation_euler", frame=2)
    W["ball"].location = (0.38 * math.cos(2.2), 0.38 * math.sin(2.2), 0.075); W["ball"].keyframe_insert("location", frame=1)
    W["ball"].location = (0.38 * math.cos(1.6), 0.38 * math.sin(1.6), 0.075); W["ball"].keyframe_insert("location", frame=2)
    sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    xrb.spot((0.2, -0.2, 1.6), (math.radians(6), 0, 0), 700, (1.0, 0.82, 0.6), 38, 0.7, 0.2); xrb.area((-1.4, 1.2, 0.8), (math.radians(70), 0, math.radians(-130)), 40, (0.5, 0.65, 1.0), 1.0)
    xrb.world((0.003, 0.003, 0.006))
    for k in range(9):   # out-of-focus casino lights far behind
        xrb.sphere("bokeh", (random.uniform(-3, 3), random.uniform(3.5, 6), random.uniform(0.6, 2.2)), 0.06, xrb.mat("bk", (0, 0, 0), emit=random.choice([(1, 0.6, 0.3), (1, 0.2, 0.15), (0.4, 0.6, 1)]), es=40))
    xrb.haze((0, 1.5, 1.0), (6, 7, 2.4), 0.02)
    xrb.camera((0.42, -0.62, 0.58), (0.02, 0.06, 0.06), lens=38, fstop=2.4, focus=W["ball"])
    return dict(exposure=-0.5)

def shot_zero():
    W = wheel("modern", spin=math.radians(-90 + 360 / 37 * 0)); felt_table(0.0)
    a = math.pi / 2 + 0.0; W["rotor"].rotation_euler = (0, 0, -math.pi / 2 + math.pi / 2)
    # ball resting in the zero pocket (pocket 0 is at angle 0 of the rotor)
    W["ball"].location = (0.24, 0.0, 0.041)
    xrb.spot((0.1, -0.2, 1.0), (math.radians(12), 0, 0), 500, (1.0, 0.85, 0.65), 35, 0.5, 0.05); xrb.area((-1, 1, 0.6), (math.radians(70), 0, math.radians(-130)), 60, (0.5, 0.65, 1.0), 1.0)
    xrb.camera((0.36, -0.2, 0.17), (0.24, 0.0, 0.04), lens=70, fstop=1.6, focus=W["ball"])
    return dict(exposure=0.2)

def _mc_room():
    """Monte Carlo salon, 1800s: gas light, dark panelled walls, a brass wheel on the table."""
    xrb.world((0.01, 0.006, 0.003))
    wall = xrb.wood("panel", (0.16, 0.07, 0.03), (0.12, 0.05, 0.02), plank=0.6, scale=1.2, rough=0.4, coat=0.3)
    xrb.box("floor", (0, 0, -0.85), (12, 12, 0.1), xrb.wood("parquet", (0.25, 0.12, 0.05), (0.2, 0.09, 0.04), plank=4, scale=3))
    xrb.box("back", (0, 3.2, 1.0), (12, 0.1, 4.5), wall, 0)
    for k in range(5): xrb.box("pilaster", (-4 + k * 2, 3.1, 1.0), (0.25, 0.12, 4.5), xrb.mat("gilt", (0.7, 0.5, 0.2), 0.3, metal=0.8), 0.02)
    for k in range(3):   # gas chandeliers (emissive bulbs + warm point lights)
        cx = -2.2 + k * 2.2
        for j in range(6):
            a = j * math.pi / 3; xrb.sphere("flame", (cx + 0.35 * math.cos(a), 1.6 + 0.35 * math.sin(a), 2.3), 0.05, xrb.mat("fl", (1, 0.8, 0.5), emit=(1, 0.7, 0.35), es=25))
        xrb.point((cx, 1.6, 2.2), 90, (1.0, 0.62, 0.3), 0.3)
    xrb.haze((0, 1, 1), (12, 8, 4), 0.018, 0.4)

def shot_mc(kind):
    random.seed(11); _mc_room(); W = wheel("old"); felt_table(0.0, old=True)
    xrb.spot((0.1, -0.1, 1.5), (math.radians(4), 0, 0), 420, (1.0, 0.72, 0.42), 40, 0.7, 0.2)
    paper = xrb.mat("paper", (0.85, 0.78, 0.6), 0.8, bump=0.1, bscale=300)
    led = xrb.box("ledger", (0.62, -0.46, 0.006), (0.32, 0.42, 0.012), paper, 0.004, rot=(0, 0, math.radians(-12)))
    ink = xrb.mat("ink", (0.05, 0.04, 0.03), 0.6)
    for r in range(14):   # handwritten tallies
        bpy.ops.object.text_add(location=(0.5 + 0.005 * r, -0.32 - r * 0.026, 0.0125), rotation=(0, 0, math.radians(-12))); t = bpy.context.object
        t.data.body = "  ".join(str(random.choice(ORDER)) for _ in range(6)); t.data.size = 0.016; t.data.materials.append(ink)
    if kind == "coins":
        for (x, y, n) in ((0.5, 0.3, 14), (0.56, 0.36, 10), (0.44, 0.38, 18), (0.62, 0.26, 7), (0.38, 0.28, 12)): coins((x, y, 0.0), n, 0.018)
        notes = xrb.mat("note", (0.82, 0.76, 0.62), 0.7, bump=0.2, bscale=200)
        for k in range(6): xrb.box("note", (0.7 + random.uniform(-0.05, 0.05), 0.42 + random.uniform(-0.04, 0.04), 0.002 + k * 0.0012), (0.18, 0.11, 0.001), notes, 0, rot=(0, 0, random.uniform(-0.4, 0.4)))
        xrb.camera((0.95, -0.15, 0.35), (0.52, 0.32, 0.02), lens=55, fstop=1.8)
    elif kind == "top":
        bpy.ops.object.camera_add(location=(0, 0, 3.0)); cam = bpy.context.object; cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.95; bpy.context.scene.camera = cam
    else:
        xrb.camera((0.95, -1.05, 0.62), (0.1, 0.0, 0.05), lens=36, fstop=2.2, focus=W["rotor"])
    return dict(exposure=-0.4)

def _shoe(m_upper, m_sole, loc=(0, 0, 0), rot=0.0, tap=0.0):
    """Men's oxford: an ellipsoid 'last' reshaped (low toe, rising instep, heel collar) with the ankle opening cut out,
    a sole, a heel and laces sitting on the instep. tap = toe lift (deg, pivot at the heel)."""
    root = xrb.empty("shoe", loc); root.rotation_euler = (0, 0, rot)
    piv = xrb.empty("shoe_pivot", (0, 0.11, 0)); piv.parent = root
    up = xrb.sphere("upper", (0, 0, 0), 1.0, m_upper, seg=64)
    bm = bmesh.new(); bm.from_mesh(up.data)
    def top(y):   # height of the upper along its length (y: toe -0.145 .. heel +0.145)
        u = (y + 0.145) / 0.29; return 0.032 + 0.07 * max(0.0, min(1.0, (u - 0.2) / 0.55)) ** 1.4
    def half_w(y):
        u = (y + 0.145) / 0.29; return 0.036 + 0.014 * math.sin(math.pi * min(1.0, u * 1.25)) - 0.006 * u
    for v in bm.verts:
        x, y, z = v.co; Y = y * 0.145
        v.co = Vector((x * half_w(Y), Y, (z * top(Y) if z > 0 else z * 0.012) + 0.012))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.035 and v.co.z > 0.088], context="VERTS")
    bm.to_mesh(up.data); up.modifiers.new("t", "SOLIDIFY").thickness = 0.003; xrb.subsurf(up, 1)
    lining = xrb.sphere("lining", (0, 0.075, 0.07), 0.03, xrb.mat("inside", (0.03, 0.02, 0.015), 0.8), (0.9, 1.4, 0.6))
    so = xrb.box("sole", (0, 0, 0.004), (0.096, 0.295, 0.012), m_sole, 0.006); hl = xrb.box("heel", (0, 0.105, -0.006), (0.076, 0.07, 0.02), m_sole, 0.006)
    lace = xrb.mat("lace", (0.05, 0.04, 0.03), 0.7); parts = [up, lining, so, hl]
    for k in range(4):
        Y = -0.035 + k * 0.018; parts.append(xrb.box("lace", (0, Y, top(Y) + 0.0128), (0.03, 0.004, 0.0025), lace, 0.001, rot=(math.radians(-24), 0, 0)))
    for o in parts: o.parent = piv; o.location -= Vector((0, 0.11, 0))
    piv.rotation_euler = (math.radians(-tap), 0, 0)
    return root, parts, piv

def casino_carpet(size=8.0):
    """Classic casino carpet: deep red ground, gold and teal ornament (voronoi + wave), soft pile."""
    m = bpy.data.materials.new("casino_carpet"); nt, b = xrb._p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, 9, 9)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.0
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 3.0
    r1 = nt.nodes.new("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position = 0.03; r1.color_ramp.elements[0].color = (0.55, 0.36, 0.08, 1); r1.color_ramp.elements[1].position = 0.06; r1.color_ramp.elements[1].color = (0.06, 0.004, 0.008, 1)
    r2 = nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = 0.45; r2.color_ramp.elements[0].color = (0, 0, 0, 1); r2.color_ramp.elements[1].position = 0.55; r2.color_ramp.elements[1].color = (1, 1, 1, 1)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (0.01, 0.07, 0.07, 1)
    for a_, b_ in ((tc.outputs["Object"], mp.inputs["Vector"]), (mp.outputs["Vector"], vo.inputs["Vector"]), (mp.outputs["Vector"], wv.inputs["Vector"]), (vo.outputs["Distance"], r1.inputs["Fac"]),
                   (wv.outputs["Fac"], r2.inputs["Fac"]), (r2.outputs["Color"], mx.inputs["Factor"]), (r1.outputs["Color"], mx.inputs[6]), (mx.outputs[2], b.inputs["Base Color"])): nt.links.new(a_, b_)
    b.inputs["Roughness"].default_value = 0.95; b.inputs["Sheen Weight"].default_value = 0.5
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return xrb.box("carpet", (0, 0, -0.01), (size, size, 0.02), m, 0)

def shot_shoe(kind):
    """Under the casino table: the gambler's shoe on the carpet, a pedestal leg, a chair leg, a dropped chip."""
    random.seed(3)
    xray = kind == "shoe_x"
    casino_carpet()
    wood = xrb.wood_grain("tablewood", (0.07, 0.025, 0.01), (0.14, 0.05, 0.02), 5, 0.3, 0.7, rings=False)
    xrb.box("tableside", (0.0, 0.95, 0.38), (2.6, 0.08, 0.76), wood, 0.02)            # the table's apron/base behind
    xrb.box("tablekick", (0.0, 0.9, 0.04), (2.6, 0.06, 0.08), xrb.mat("brass", (0.8, 0.58, 0.25), 0.25, metal=1.0), 0.01)
    xrb.cyl("chairleg", (0.34, 0.42, 0.25), 0.014, 0.5, xrb.mat("chairchrome", (0.85, 0.85, 0.88), 0.12, metal=1.0))
    xrb.cyl("chairfoot", (0.34, 0.42, 0.006), 0.022, 0.012, xrb.mat("rubber", (0.02, 0.02, 0.02), 0.7))
    chip((-0.2, -0.12, 0.0), (0.6, 0.05, 0.05), 1, 0.02)
    leather = xrb.mat("leather", (0.12, 0.05, 0.02), 0.3, coat=0.6, bump=0.05, bscale=400); sole = xrb.mat("sole", (0.03, 0.02, 0.015), 0.6)
    root, parts, piv = _shoe(leather if not xray else xrb.xray_mat("shoex", es=1.2), sole if not xray else xrb.xray_mat("solex", es=0.6))
    # trouser hem resting on the heel (a person sits here, unseen)
    tr = xrb.cyl("trouser", (0.0, 0.06, 0.21), 0.05, 0.3, xrb.mat("trouser", (0.012, 0.013, 0.02), 0.8, sheen=0.6, bump=0.25, bscale=300) if not xray else xrb.xray_mat("trx", es=0.25), verts=64)
    tr.scale = (1.05, 0.95, 1.0); bm_ = bmesh.new(); bm_.from_mesh(tr.data)
    for v in bm_.verts:   # wider break at the hem, soft vertical folds
        u = (0.15 - v.co.z) / 0.3; a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.18 * u * u + 0.03 * math.sin(a_ * 5 + v.co.z * 20)
        v.co.x *= k; v.co.y *= k
    bm_.to_mesh(tr.data); xrb.smooth(tr)
    if xray:   # the hidden computer and the toe switch, joined by one wire
        dev = xrb.mat("dev", (0.1, 0.12, 0.1), 0.4, emit=(0.53, 0.91, 0.86), es=0.6)
        b = xrb.box("computer", (0, 0.07, 0.03), (0.05, 0.08, 0.018), dev, 0.003); b.parent = piv; b.location -= Vector((0, 0.11, 0))
        s = xrb.cyl("switch", (0.012, -0.1, 0.022), 0.008, 0.008, xrb.mat("sw", (1, 0.3, 0.2), emit=(1, 0.3, 0.2), es=4)); s.parent = piv; s.location -= Vector((0, 0.11, 0))
        w = xrb.tube("wire", [Vector((0.012, -0.2, 0.026)), Vector((0.008, -0.13, 0.03)), Vector((0.0, -0.07, 0.032))], 0.0013, xrb.mat("wire", (0.9, 0.5, 0.2), 0.3, emit=(1.0, 0.7, 0.3), es=2))
        xrb.world((0.0, 0.006, 0.01))
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.split(".")[0] in ("carpet", "tableside", "tablekick", "chairleg", "chairfoot", "chip", "chipstripe"):
                o.data.materials.clear(); o.data.materials.append(xrb.mat("dimx", (0.01, 0.025, 0.028), 0.8))
    xrb.spot((0.3, -0.5, 0.7), (math.radians(35), 0, math.radians(30)), 120, (1.0, 0.8, 0.6), 30, 0.6, 0.1); xrb.area((-0.8, 0.6, 0.5), (math.radians(70), 0, math.radians(-120)), 25, (0.5, 0.65, 1.0), 0.8)
    xrb.box("tabletop_shadow", (0.0, 0.3, 0.78), (3, 2.0, 0.04), xrb.mat("under", (0.02, 0.01, 0.005), 0.8), 0)   # the table overhead
    xrb.camera((0.42, -0.38, 0.22), (0.0, 0.0, 0.04), lens=50, fstop=2.0)
    return dict(exposure=0.0)

def shot_ear(kind):
    """The earpiece on the green felt beside the chips; ear1: the wire snapped, copper strands frayed."""
    random.seed(5); felt_table(0.0)
    for (x, y, c, n) in ((-0.06, 0.16, (0.6, 0.05, 0.05), 9), (0.04, 0.2, (0.05, 0.05, 0.05), 6), (0.12, 0.14, (0.05, 0.12, 0.5), 11)): chip((x, y, 0.0), c, n, 0.02)
    plastic = xrb.mat("bakelite", (0.75, 0.68, 0.55), 0.25, coat=0.6)
    xrb.sphere("earbud", (0.0, 0.0, 0.009), 0.009, plastic, (1.0, 1.2, 0.8)); xrb.cyl("stem", (0.0, 0.016, 0.008), 0.004, 0.014, plastic, rot=(math.radians(90), 0, 0))
    wm = xrb.mat("cu", (0.85, 0.45, 0.2), 0.25, metal=1.0); ins = xrb.mat("ins", (0.05, 0.05, 0.055), 0.45, coat=0.3)
    pts = [Vector((0.0, 0.023, 0.0016))] + [Vector((0.014 * math.sin(k * 0.6), 0.023 + 0.02 * k, 0.0016)) for k in range(1, 12)]
    if kind == "ear1":
        a, b = pts[:4], pts[4:]
        a[-1] = a[-1] + Vector((0.002, -0.004, 0)); b[0] = b[0] + Vector((-0.003, 0.004, 0))
        xrb.tube("cableA", a, 0.0014, ins); xrb.tube("cableB", b, 0.0014, ins)
        for q, sg in ((a[-1], 1), (b[0], -1)):
            for f in range(6):
                d = Vector((random.uniform(-0.002, 0.002), sg * random.uniform(0.003, 0.006), 0.0))
                xrb.tube("strand", [q, q + d * 0.5 + Vector((0, 0, 0.0004)), q + d], 0.00028, wm, res=6)
    else:
        xrb.tube("cable", pts, 0.0014, ins)
    xrb.spot((0.05, -0.1, 0.5), (math.radians(12), 0, math.radians(20)), 90, (1.0, 0.85, 0.7), 30, 0.6, 0.02)
    xrb.area((-0.4, 0.5, 0.3), (math.radians(70), 0, math.radians(-140)), 6, (0.5, 0.65, 1.0), 0.4)
    xrb.camera((0.075, -0.075, 0.11), (0.0, 0.055, 0.004), lens=55, fstop=2.2)
    return dict(exposure=-0.8)

def shot_v61():
    """Las Vegas, 1961: a 3/4 view from the dealer's side, smoky warm light, ashtray and cards; the rotor spinning."""
    sc = bpy.context.scene; random.seed(61); W = wheel("modern"); felt_table(0.0)
    W["rotor"].rotation_euler = (0, 0, 0); W["rotor"].keyframe_insert("rotation_euler", frame=1); W["rotor"].rotation_euler = (0, 0, -0.7); W["rotor"].keyframe_insert("rotation_euler", frame=2)
    W["ball"].location = (0.38 * math.cos(-1.0), 0.38 * math.sin(-1.0), 0.075); W["ball"].keyframe_insert("location", frame=1)
    W["ball"].location = (0.38 * math.cos(-0.55), 0.38 * math.sin(-0.55), 0.075); W["ball"].keyframe_insert("location", frame=2)
    sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    glass = xrb.mat("ashglass", (0.8, 0.85, 0.8), 0.05, trans=1.0)
    xrb.cyl("ashtray", (-0.62, -0.3, 0.012), 0.06, 0.024, glass); xrb.cyl("cig", (-0.6, -0.27, 0.03), 0.004, 0.07, xrb.mat("cig", (0.9, 0.88, 0.82), 0.6), rot=(0, math.radians(80), 0.4))
    xrb.sphere("ember", (-0.567, -0.255, 0.032), 0.0045, xrb.mat("ember", (0, 0, 0), emit=(1, 0.35, 0.1), es=30))
    for (x, y, c, n) in ((-0.55, 0.32, (0.6, 0.05, 0.05), 10), (-0.62, 0.38, (0.85, 0.82, 0.75), 7), (0.6, 0.4, (0.05, 0.05, 0.05), 12)): chip((x, y, 0.0), c, n, 0.026)
    xrb.spot((-0.1, 0.1, 1.5), (math.radians(4), 0, 0), 650, (1.0, 0.74, 0.45), 42, 0.7, 0.2); xrb.area((1.4, 1.4, 0.9), (math.radians(70), 0, math.radians(135)), 30, (0.45, 0.6, 1.0), 1.0)
    xrb.world((0.004, 0.003, 0.002)); xrb.haze((0, 0, 1.0), (5, 5, 2.4), 0.035, 0.5)
    for k in range(6): xrb.sphere("lamp", (random.uniform(-3, 3), random.uniform(-4.5, -3), random.uniform(1.4, 2.4)), 0.05, xrb.mat("lamp", (0, 0, 0), emit=(1, 0.65, 0.35), es=30))
    xrb.camera((-0.55, 0.62, 0.5), (0.02, -0.04, 0.05), lens=34, fstop=2.6, focus=W["ball"])
    return dict(exposure=-0.4)

def shot_laser():
    """London, 2004: from behind a player's phone propped among the chips, its camera aimed at the spinning wheel."""
    sc = bpy.context.scene; random.seed(4); W = wheel("modern"); felt_table(0.0)
    W["rotor"].rotation_euler = (0, 0, 0); W["rotor"].keyframe_insert("rotation_euler", frame=1); W["rotor"].rotation_euler = (0, 0, 0.6); W["rotor"].keyframe_insert("rotation_euler", frame=2)
    sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    W["ball"].location = (0.38 * math.cos(2.0), 0.38 * math.sin(2.0), 0.075)
    for (x, y, c, n) in ((0.5, -0.56, (0.05, 0.05, 0.05), 16), (0.64, -0.52, (0.6, 0.05, 0.05), 13), (0.6, -0.7, (0.05, 0.12, 0.5), 9)): chip((x, y, 0.0), c, n, 0.026)
    rz = math.radians(41.6)
    ph = xrb.box("phone", (0, 0, 0), (0.064, 0.008, 0.128), xrb.mat("phone", (0.02, 0.02, 0.025), 0.2, coat=1.0), 0.005)
    scr = xrb.box("screen", (0, 0, 0), (0.058, 0.001, 0.12), xrb.mat("scr", (0, 0, 0), emit=(0.25, 0.5, 0.9), es=1.0), 0); scr.parent = ph; scr.location = (0, -0.0045, 0)
    for k in range(3):
        u = xrb.box("ui", (0, 0, 0), (0.044, 0.0012, 0.006), xrb.mat("uimint", (0, 0, 0), emit=(0.53, 0.91, 0.86), es=3), 0); u.parent = ph; u.location = (0, -0.0055, 0.03 - k * 0.014)
    lens = xrb.cyl("phonelens", (0, 0, 0), 0.006, 0.003, xrb.mat("lensglass", (0, 0, 0), 0.05, coat=1.0), rot=(math.radians(90), 0, 0)); lens.parent = ph; lens.location = (0.018, 0.0045, 0.045)
    ph.location = (0.7, -0.68, 0.075); ph.rotation_euler = (math.radians(-18), 0, rz)
    xrb.spot((0, 0, 1.5), (0, 0, 0), 800, (1.0, 0.85, 0.7), 55, 0.6, 0.2); xrb.area((1.4, -1.2, 0.8), (math.radians(65), 0, math.radians(50)), 20, (0.5, 0.65, 1.0), 1.0)
    xrb.world((0.002, 0.002, 0.005)); xrb.haze((0, 1, 1), (8, 8, 3), 0.02)
    for k in range(8): xrb.sphere("lamp", (random.uniform(-3, 2), random.uniform(3.5, 6), random.uniform(1.0, 2.2)), 0.05, xrb.mat("lamp", (0, 0, 0), emit=(1, 0.65, 0.35), es=25))
    xrb.camera((0.9, -1.02, 0.36), (0.12, -0.08, 0.04), lens=32, fstop=4.0, focus=W["ball"])
    return dict(exposure=-0.2)

def shot_dome2():
    """The casino's answer: from the table, looking up past the wheel rim to the black camera domes in the ceiling."""
    random.seed(8); W = wheel("modern"); felt_table(0.0)
    xrb.box("ceiling", (0, 0.5, 2.6), (8, 8, 0.04), xrb.mat("ceil", (0.2, 0.17, 0.14), 0.6, bump=0.05, bscale=60), 0)
    for k in range(9): xrb.box("coffer", (-2 + k * 0.5, 1.5, 2.56), (0.04, 6, 0.06), xrb.mat("gilt", (0.6, 0.42, 0.18), 0.3, metal=0.8), 0.005)
    xrb.box("backwall", (0, 4.2, 1.3), (8, 0.1, 2.6), xrb.wood("panel", (0.16, 0.07, 0.03), (0.12, 0.05, 0.02), plank=0.6, scale=1.2, rough=0.4, coat=0.3), 0)
    xrb.area((0, 0.4, 0.9), (math.radians(180), 0, 0), 120, (1.0, 0.8, 0.6), 1.6)   # light bouncing up off the lit table
    for (x, y) in ((0.0, 0.9), (-1.4, 2.4), (1.5, 2.8)):
        xrb.sphere("dome", (x, y, 2.55), 0.15, xrb.mat("domeglass", (0.01, 0.01, 0.012), 0.04, coat=1.0), (1, 1, 0.65))
        xrb.cyl("domebase", (x, y, 2.575), 0.17, 0.03, xrb.mat("dmb", (0.75, 0.75, 0.78), 0.3))
    xrb.sphere("led", (0.05, 0.82, 2.47), 0.006, xrb.mat("led", (0, 0, 0), emit=(1, 0.1, 0.1), es=40))
    for (x, y) in ((-0.8, 0.2), (0.8, 0.4), (-0.6, 1.8), (0.9, 1.9), (0.0, 3.2), (-1.8, 3.4), (1.9, 3.6)):   # recessed downlights + their beams in the haze
        xrb.cyl("downlight", (x, y, 2.585), 0.05, 0.01, xrb.mat("dl", (0, 0, 0), emit=(1, 0.85, 0.65), es=25))
        xrb.spot((x, y, 2.55), (0, 0, 0), 160, (1.0, 0.82, 0.6), 26, 0.4, 0.04)
    xrb.haze((0, 1.2, 1.3), (6, 6, 2.6), 0.03, 0.4)
    xrb.camera((0.3, -0.78, 0.34), (0.0, 0.9, 1.3), lens=19, fstop=4.0)
    return dict(exposure=-0.3)

def shot_ldn(kind="ldn"):
    random.seed(21); W = wheel("modern"); felt_table(0.0)
    xrb.world((0.002, 0.002, 0.005))
    for (x, y, c, n) in ((0.6, -0.35, (0.6, 0.05, 0.05), 12), (0.66, -0.28, (0.05, 0.05, 0.05), 9), (0.54, -0.25, (0.05, 0.12, 0.5), 15), (0.7, -0.42, (0.5, 0.35, 0.05), 6), (0.48, -0.38, (0.6, 0.05, 0.05), 10)): chip((x, y, 0), c, n, 0.026)
    ph = xrb.box("phone", (0.82, -0.12, 0.006), (0.06, 0.12, 0.01), xrb.mat("phone", (0.02, 0.02, 0.025), 0.2, coat=1.0), 0.004, rot=(0, 0, 0.3))
    xrb.box("screen", (0.82, -0.12, 0.0115), (0.05, 0.1, 0.001), xrb.mat("scr", (0, 0, 0), emit=(0.3, 0.6, 1.0), es=3), 0, rot=(0, 0, 0.3))
    xrb.spot((0, 0, 1.5), (0, 0, 0), 800, (1.0, 0.85, 0.7), 55, 0.6, 0.2)
    for k in range(14):
        xrb.sphere("bokeh", (random.uniform(-4, 4), random.uniform(3, 7), random.uniform(0.4, 2.6)), 0.07, xrb.mat("bk", (0, 0, 0), emit=random.choice([(1, 0.3, 0.6), (0.3, 0.5, 1), (1, 0.7, 0.3)]), es=35))
    if kind == "dome":
        dm = xrb.sphere("dome", (0.0, 0.2, 1.35), 0.16, xrb.mat("domeglass", (0.02, 0.02, 0.03), 0.05, coat=1.0), (1, 1, 0.6))
        xrb.cyl("domebase", (0.0, 0.2, 1.42), 0.18, 0.03, xrb.mat("dmb", (0.8, 0.8, 0.82), 0.3))
        xrb.box("ceiling", (0, 0, 1.45), (6, 6, 0.02), xrb.mat("ceil", (0.05, 0.05, 0.06), 0.8), 0)
        xrb.sphere("led", (0.05, 0.08, 1.3), 0.006, xrb.mat("led", (0, 0, 0), emit=(1, 0.1, 0.1), es=30))
        xrb.area((0.6, -0.4, 1.0), (math.radians(-60), 0, math.radians(40)), 60, (0.6, 0.75, 1.0), 0.6); xrb.area((-0.5, 0.5, 1.1), (math.radians(-70), 0, math.radians(-140)), 40, (1.0, 0.6, 0.4), 0.5)
        xrb.camera((0.5, -0.9, 0.35), (0.05, 0.1, 0.9), lens=32, fstop=2.8)
    else:
        xrb.camera((1.05, -0.75, 0.38), (0.55, -0.2, 0.02), lens=45, fstop=1.8)
    xrb.haze((0, 1, 1), (8, 8, 3), 0.02)
    return dict(exposure=0.0)

# ------------------------------------------------------------------ real animated shots (engine/blender/anim.py)
def anim_hero(fps, n):
    """The opening, for real: the rotor spins, the ball races the other way, loses speed, drops off the track,
    rattles over the frets and settles; the camera glides low around the wheel with the focus on the ball."""
    random.seed(7); W = wheel("modern"); felt_table(0.0)
    chip((0.55, -0.35, 0), (0.6, 0.05, 0.05), 7, 0.026); chip((0.62, -0.28, 0), (0.05, 0.05, 0.05), 4, 0.026)
    xrb.spot((0.2, -0.2, 1.6), (math.radians(6), 0, 0), 700, (1.0, 0.82, 0.6), 38, 0.7, 0.2); xrb.area((-1.4, 1.2, 0.8), (math.radians(70), 0, math.radians(-130)), 40, (0.5, 0.65, 1.0), 1.0)
    xrb.world((0.003, 0.003, 0.006))
    for k in range(9):
        xrb.sphere("bokeh", (random.uniform(-3, 3), random.uniform(3.5, 6), random.uniform(0.6, 2.2)), 0.06, xrb.mat("bk", (0, 0, 0), emit=random.choice([(1, 0.6, 0.3), (1, 0.2, 0.15), (0.4, 0.6, 1)]), es=40))
    xrb.haze((0, 1.5, 1.0), (6, 7, 2.4), 0.02)
    tgt = xrb.empty("cam_follow", (0, 0, 0.06))
    cam = xrb.camera((0.42, -0.62, 0.58), tgt, lens=30, fstop=3.2, focus=W["ball"])
    T = n / fps; aim = None
    for f in range(1, n + 2):
        t = (f - 1) / fps; u = t / T
        W["rotor"].rotation_euler = (0, 0, 2.2 * t); W["rotor"].keyframe_insert("rotation_euler", frame=f)
        # ball: fast on the track, slowing (angle), then spiralling in and settling in a pocket that moves with the rotor
        drop = min(1.0, max(0.0, (u - 0.55) / 0.35)); dd = drop * drop * (3 - 2 * drop)
        ang = -(9.0 * t - 1.6 * t * t) * (1 - dd) + (2.2 * t + 0.35) * dd
        r = 0.38 - (0.38 - 0.24) * dd; z = 0.075 - (0.075 - 0.041) * dd + 0.012 * abs(math.sin(t * 26)) * (dd * (1 - dd) * 4)
        W["ball"].location = (r * math.cos(ang), r * math.sin(ang), z); W["ball"].keyframe_insert("location", frame=f)
        # the camera's aim follows the ball like an operator would: halfway between the ball and the turret, smoothed (no snaps)
        goal = Vector((0.2 * r * math.cos(ang), 0.2 * r * math.sin(ang), 0.04))
        aim = goal if aim is None else aim.lerp(goal, 0.12)
        tgt.location = aim; tgt.keyframe_insert("location", frame=f)
        # camera: a slow low glide around the wheel (motivated: we follow the ball), easing in and out
        e = u * u * (3 - 2 * u); ca = math.radians(-60 + 30 * e); cr = 1.12 - 0.14 * e
        cam.location = (cr * math.cos(ca), cr * math.sin(ca), 0.86 - 0.14 * e); cam.keyframe_insert("location", frame=f)
    return dict(exposure=-0.5)

if __name__ == "__main__":
    a = sys.argv[1:]; SHOT, OUT = a[0], a[1]; S = int(a[2]) if len(a) > 2 else 32; SC = float(a[3]) if len(a) > 3 else 1.0; LAY = a[4] if len(a) > 4 else "full"
    xrb.reset(); random.seed(1)
    if SHOT == "top": kw = shot_top(LAY)
    elif SHOT == "top_mc": kw = shot_mc("top")
    elif SHOT == "hero": kw = shot_hero()
    elif SHOT == "zero": kw = shot_zero()
    elif SHOT.startswith("mc_"): kw = shot_mc(SHOT[3:])
    elif SHOT.startswith("shoe"): kw = shot_shoe(SHOT)
    elif SHOT.startswith("ear"): kw = shot_ear(SHOT)
    elif SHOT in ("ldn", "dome"): kw = shot_ldn(SHOT)
    elif SHOT == "v61": kw = shot_v61()
    elif SHOT == "laser": kw = shot_laser()
    elif SHOT == "dome2": kw = shot_dome2()
    else: sys.exit("unknown shot " + SHOT)
    xrb.render(OUT, samples=S, scale=SC, **kw)
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; sc.frame_set(1)
    for o in bpy.data.objects:   # screen positions (1080x1920 px) of the things the X-ray layer has to touch
        if o.name.split(".")[0] in ("ball", "phonelens", "wheelroot", "dome", "led", "switch", "computer"):
            v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation); print(f"PX {o.name} {v.x * 1080:.0f} {(1 - v.y) * 1920:.0f}")

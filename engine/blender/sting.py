"""Stories X-Ray brand sting, rendered in Blender (owner 22/12/2026: "una mini partecita donde haya una animación súper
increíble con Blender sobre X-Ray y el canal").

The channel X (two silver capsules) flies in and crashes together, a mint scan line sweeps from the right edge to the centre
and x-rays the right half (glass shell, glowing edges, a data core, the red dot and the mint ring of the avatar), the avatar
ring opens behind it, and the wordmark is scanned in: "STORIES" (Space Grotesk, wide tracking, mint rules) + "X-RAY"
(Anton). Then the camera pushes through the X. No flashes (CERO DESTELLOS): the impact is a ring that expands and fades.

Variants (rotate them so it never looks stamped): A = bars from the upper-left / lower-right, B = from top / bottom with
a spin, C = from the sides with an orbiting camera. Output: an opaque 1080x1920 mp4 at 30 fps in engine/blender/sting/.

  python3 engine/blender/sting.py A  [scale=0.75] [samples=14] [first-last]     # frames -> out/sting/A/####.png
  add --half for the f+0.5 frames (60 fps), then encode (README "Placa de marca 3D").
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FPS, N = 30, 112   # v2 (owner 22/12: "más waw y que se vea y lea mejor"): 3.7 s, the full lockup holds ~2 s
MINT, MINT2, RED = (0.36, 0.9, 0.93), (0.62, 0.96, 0.93), (1.0, 0.13, 0.13)
XC = 2.2          # height of the X centre (z); the wordmark sits below it (lockup centred on the frame)
L, R = 5.2, 0.62  # capsule length and radius (logo units / 100)

def key(o, path, f, v, interp="BEZIER"):
    setattr(o, path, v) if not isinstance(path, tuple) else None
    o.keyframe_insert(path, frame=f)
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    if kp.co.x == f: kp.interpolation = interp
        except AttributeError: pass

def sockey(sock, f, v):
    sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

def split_mat(name, scan, solid, xray):
    """Mix two shaders by world X against an animated scan position: x > scan -> xray (soft 0.03 edge)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"]); nt.links.new(sep.outputs["X"], sub.inputs[0])
    val = nt.nodes.new("ShaderNodeValue"); val.label = "scan"; val.outputs[0].default_value = scan
    nt.links.new(val.outputs[0], sub.inputs[1]); nt.links.new(sub.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.03
    mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    a = solid(nt); b = xray(nt); nt.links.new(a, mix.inputs[1]); nt.links.new(b, mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
    # glowing seam exactly on the scan line
    seam = nt.nodes.new("ShaderNodeEmission"); seam.inputs["Color"].default_value = (*MINT2, 1); seam.inputs["Strength"].default_value = 12
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sub.outputs[0], ab.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.025; nt.links.new(ab.outputs[0], lt.inputs[0])
    add = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lt.outputs[0], add.inputs["Fac"]); nt.links.new(mix.outputs[0], add.inputs[1]); nt.links.new(seam.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m, val.outputs[0]

def silver(nt):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.93, 0.93, 0.9, 1)
    b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.17
    try: b.inputs["Anisotropic"].default_value = 0.4
    except KeyError: pass
    return b.outputs[0]

def xray_glass(nt):
    """Dark teal glass shell: transparent in the middle, mint glow at grazing angles."""
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.55, 0.8, 0.85, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*MINT, 1); em.inputs["Strength"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ramp.outputs["Color"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]

def text_solid(nt):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.92, 0.93, 0.92, 1); b.inputs["Roughness"].default_value = 0.3
    b.inputs["Metallic"].default_value = 0.6; b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = 1.1
    return b.outputs[0]

def text_mint(nt):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.12, 0.72, 0.64, 1); b.inputs["Roughness"].default_value = 0.2
    b.inputs["Metallic"].default_value = 0.55; b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Emission Color"].default_value = (0.25, 0.85, 0.76, 1); b.inputs["Emission Strength"].default_value = 0.55
    return b.outputs[0]

def hidden(nt):
    return nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0]

def capsule(name, m):
    parts = [xrb.cyl(name + "_body", (0, 0, 0), R, L - 2 * R, m, rot=(0, math.radians(90), 0), verts=64)]
    for s in (-1, 1): parts.append(xrb.sphere(name + "_cap", (s * (L / 2 - R), 0, 0), R, m, seg=48))
    for p in parts: xrb.smooth(p)
    return parts

def build(variant="A"):
    xrb.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
    xrb.world((0.003, 0.006, 0.008))
    # --- the X
    m_bar, scan = split_mat("bar", 9.0, silver, xray_glass)
    root = xrb.empty("xroot", (0, 0, XC))
    root.scale = (0.7, 0.7, 0.7)   # the capsules sit inside the avatar ring, as in the logo
    bars = []
    for k, ang in enumerate((-45, 45)):
        piv = xrb.empty(f"bar{k}", (0, 0, 0)); piv.parent = root
        for p in capsule(f"cap{k}", m_bar): p.parent = piv
        core = xrb.cyl(f"core{k}", (0.9, 0, 0), 0.035, 1.8, xrb.mat("core", (0, 0, 0), emit=MINT2, es=7), rot=(0, math.radians(90), 0)); core.parent = piv
        inner = xrb.cyl(f"rail{k}", (0.9, 0, 0), 0.4, 1.8, xrb.mat("rail", (0, 0, 0), emit=MINT, es=0.8, alpha=0.15), rot=(0, math.radians(90), 0)); inner.parent = piv
        if k == 0:
            dot = xrb.sphere("reddot", (1.96, 0, 0), 0.24, xrb.mat("red", (0.5, 0.0, 0.0), 0.3, emit=(1.0, 0.03, 0.02), es=0.0)); dot.parent = piv
        else:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.04, location=(1.96, 0, 0), rotation=(math.radians(90), 0, 0)); ring = bpy.context.object
            ring.data.materials.append(xrb.mat("ring", (0, 0, 0), emit=MINT2, es=6)); ring.parent = piv
        # a data pulse running along the core once the half is x-rayed
        pulse = xrb.sphere(f"pulse{k}", (0.0, 0, 0), 0.07, xrb.mat("pulse", (0, 0, 0), emit=(1, 1, 1), es=25)); pulse.parent = piv
        bars.append((piv, ang, pulse))
    # avatar ring behind + impact shockwave (expands and fades, never a flash)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.35, minor_radius=0.03, location=(0, 0.6, XC), rotation=(math.radians(90), 0, 0)); halo = bpy.context.object
    m_halo = xrb.mat("halo", (0, 0, 0), emit=MINT, es=0.0); halo.data.materials.append(m_halo)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, location=(0, 0.3, XC), rotation=(math.radians(90), 0, 0)); shock = bpy.context.object
    m_shock = xrb.mat("shock", (0, 0, 0), emit=MINT2, es=0.0); shock.data.materials.append(m_shock)
    # scan line
    scanbar = xrb.box("scanline", (9, -0.2, XC), (0.035, 0.035, 9.5), xrb.mat("scanl", (0, 0, 0), emit=MINT2, es=9), 0)
    # --- wordmark
    m_txt, scan2 = split_mat("txt", -6.0, text_solid, hidden)    # x > scan2 -> hidden: the scan reveals it left to right
    # (split_mat puts the second shader on the x > scan side; swap so left of the line is revealed)
    m_txt2, scan3 = split_mat("txt2", -6.0, text_mint, hidden)
    def word(body, font, size, z, track, ext, m=None):
        bpy.ops.object.text_add(location=(0, 0, z), rotation=(math.radians(90), 0, 0)); t = bpy.context.object
        t.data.body = body; t.data.font = bpy.data.fonts.load(font); t.data.size = size; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
        t.data.space_character = track; t.data.extrude = ext; t.data.bevel_depth = ext * 0.25; t.data.materials.append(m or m_txt); return t
    st = word("STORIES", f"{ROOT}/assets/fonts/SpaceGrotesk-700.ttf", 0.78, -0.55, 1.5, 0.04)
    xr = word("X-RAY", f"{ROOT}/assets/fonts/Anton-Regular.ttf", 3.0, -2.5, 1.05, 0.14, m_txt2)
    rules = [xrb.box("rule", (s * 2.72, 0, -0.55), (0.55, 0.02, 0.04), xrb.mat("rulem", (0, 0, 0), emit=MINT, es=5), 0) for s in (-1, 1)]
    # --- lights: softbox strips that the silver reflects, a cool rim from behind
    xrb.area((0, -6, 7), (math.radians(-40), 0, 0), 900, (1.0, 0.97, 0.93), 9, "RECTANGLE", 1.2)
    xrb.area((-7, -4, 2), (math.radians(90), 0, math.radians(-60)), 500, (0.85, 0.9, 1.0), 6, "RECTANGLE", 0.8)
    xrb.area((7, -3, 0), (math.radians(90), 0, math.radians(60)), 300, (1.0, 0.9, 0.8), 6, "RECTANGLE", 0.8)
    xrb.area((0, 5, XC), (math.radians(-90), 0, 0), 250, MINT, 5)
    xrb.area((0, 3, -2.0), (math.radians(-100), 0, 0), 220, (0.8, 0.95, 1.0), 6, "RECTANGLE", 1.0)   # rim on the wordmark
    sweep = xrb.area((-9, -5, 0.8), (math.radians(90), 0, 0), 2600, (1.0, 0.98, 0.95), 1.2, "RECTANGLE", 9.0)   # light sweep over the chrome + wordmark
    sweep.visible_camera = False
    # big soft studio panels the silver can reflect (not seen by the camera)
    for (loc, rot, sz, e) in (((0, -24, 4), (math.radians(90), 0, 0), (30, 14), 3.0), ((0, -4, 14), (0, 0, 0), (26, 10), 1.0), ((-14, -6, 2), (math.radians(90), 0, math.radians(-70)), (10, 12), 0.6)):
        pl = xrb.box("panel", loc, (sz[0], 0.05, sz[1]), xrb.mat("panel", (0, 0, 0), emit=(0.9, 0.94, 1.0), es=e), 0, rot=rot); pl.visible_camera = False
    # --- camera
    bpy.ops.object.camera_add(location=(0, -15.5, 0.4)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 35
    cam.rotation_euler = (math.radians(90), 0, 0); cam.data.dof.use_dof = False

    # ----------------------------------------------------------------- animation
    IMP, SC0, SC1, DOT, T0, T1, HOLD = 13, 17, 33, 31, 34, 50, N
    ent = {"A": ((-5.5, 5.5), (5.5, -5.5)), "B": ((0, 7), (0, -7)), "C": ((-6.5, 0.5), (6.5, -0.5))}[variant]
    for (piv, ang, pulse), (ex, ez) in zip(bars, ent):
        spin = {"A": 160, "B": 300, "C": 200}[variant] * (1 if ang < 0 else -1)
        piv.location = (ex, -1.5, ez); piv.rotation_euler = (0, math.radians(ang + spin), 0); piv.keyframe_insert("location", frame=1); piv.keyframe_insert("rotation_euler", frame=1)
        piv.location = (0, 0, 0); piv.rotation_euler = (0, math.radians(ang), 0); piv.keyframe_insert("location", frame=IMP); piv.keyframe_insert("rotation_euler", frame=IMP)
        rec = 0.12 if ang < 0 else -0.12   # the crash: a short recoil, then they lock
        piv.location = (0, 0.18, 0); piv.rotation_euler = (0, math.radians(ang + rec * 25), 0); piv.keyframe_insert("location", frame=IMP + 2); piv.keyframe_insert("rotation_euler", frame=IMP + 2)
        piv.location = (0, 0, 0); piv.rotation_euler = (0, math.radians(ang), 0); piv.keyframe_insert("location", frame=IMP + 6); piv.keyframe_insert("rotation_euler", frame=IMP + 6)
        # data pulse: centre -> end, twice
        for f, x in ((T0 - 6, 0.0), (T0 + 4, 1.75), (T0 + 5, 0.0), (T0 + 15, 1.75)):
            pulse.location = (x, 0, 0); pulse.keyframe_insert("location", frame=f)
        pulse.scale = (0, 0, 0); pulse.keyframe_insert("scale", frame=T0 - 7); pulse.scale = (1, 1, 1); pulse.keyframe_insert("scale", frame=T0 - 6)
    # scan: right edge -> centre (x-rays the right half); the scan line rides it and fades out at the centre
    sockey(scan, SC0, 3.4); sockey(scan, SC1, 0.0)
    scanbar.location.x = 3.4; scanbar.scale = (1, 1, 0); scanbar.keyframe_insert("location", frame=SC0); scanbar.keyframe_insert("scale", frame=SC0 - 1)
    scanbar.scale = (1, 1, 1); scanbar.keyframe_insert("scale", frame=SC0 + 2); scanbar.location.x = 0.0; scanbar.keyframe_insert("location", frame=SC1)
    scanbar.keyframe_insert("scale", frame=SC1 - 1); scanbar.scale = (1, 1, 0); scanbar.keyframe_insert("scale", frame=SC1 + 3)
    # red dot pops and pulses
    es = bpy.data.materials["red"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((DOT - 1, 0), (DOT + 1, 16), (DOT + 4, 7), (DOT + 12, 12), (DOT + 20, 7), (DOT + 28, 12)): sockey(es, f, v)
    # halo opens on the impact; the shockwave expands and fades
    hs = m_halo.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((IMP, 0), (IMP + 14, 1.2), (HOLD, 1.0)): sockey(hs, f, v)
    halo.scale = (0.7, 0.7, 0.7); halo.keyframe_insert("scale", frame=IMP); halo.scale = (1, 1, 1); halo.keyframe_insert("scale", frame=IMP + 10)
    ss = m_shock.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((IMP, 0), (IMP + 8, 0)): sockey(ss, f, v)   # no impact ring: even soft, it read as a flash (frame_audit exposure_jump)   # a soft ring, never a flash (CERO DESTELLOS; frame_audit exposure_jump)
    shock.scale = (0.3, 0.3, 0.3); shock.keyframe_insert("scale", frame=IMP); shock.scale = (4.6, 4.6, 4.6); shock.keyframe_insert("scale", frame=IMP + 8); shock.scale = (0, 0, 0); shock.keyframe_insert("scale", frame=IMP + 9)
    # wordmark scanned in left -> right (STORIES first, X-RAY follows), rising slightly
    sockey(scan2, T0, -4.2); sockey(scan2, T1, 4.2); sockey(scan3, T0 + 3, -4.2); sockey(scan3, T1 + 3, 4.2)
    for o, d in ((st, 0), (xr, 3)):
        z = o.location.z; o.location.z = z - 0.35; o.keyframe_insert("location", frame=T0 + d); o.location.z = z; o.keyframe_insert("location", frame=T1 + d)
    for r_, s in zip(rules, (-1, 1)):
        r_.scale = (0, 1, 1); r_.keyframe_insert("scale", frame=T0 + 4); r_.scale = (1, 1, 1); r_.keyframe_insert("scale", frame=T0 + 12)
    # light sweep: a bright strip glides across the finished lockup (chrome and letters catch it one after another)
    sweep.location.x = -9; sweep.keyframe_insert("location", frame=T1 + 2); sweep.location.x = 9; sweep.keyframe_insert("location", frame=T1 + 34)
    # camera: a short shake on the crash, then one slow continuous push-in while the lockup holds (readable, no exit move)
    orbit = {"A": 0.6, "B": 0.0, "C": 1.4}[variant]
    for f, (x, y, z) in ((1, (orbit, -13.2, 1.05)), (IMP, (orbit * 0.7, -12.8, 1.0)), (IMP + 1, (orbit * 0.7 + 0.06, -12.8, 0.96)), (IMP + 2, (orbit * 0.7 - 0.04, -12.8, 1.03)),
                         (IMP + 4, (orbit * 0.65, -12.75, 1.0)), (HOLD, (-orbit * 0.25, -11.7, 0.95))):
        cam.location = (x, y, z); cam.keyframe_insert("location", frame=f)
    cam.rotation_euler = (math.radians(90), 0, math.radians(-orbit * 2.0)); cam.keyframe_insert("rotation_euler", frame=1)
    cam.rotation_euler = (math.radians(90), 0, math.radians(orbit * 1.0)); cam.keyframe_insert("rotation_euler", frame=HOLD)
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    return sc

if __name__ == "__main__":
    a = sys.argv[1:]; V = a[0] if a else "A"; SC = float(a[1]) if len(a) > 1 else 0.75; S = int(a[2]) if len(a) > 2 else 14
    fr = a[3] if len(a) > 3 else f"1-{N}"; f0, f1 = map(int, fr.split("-"))
    sc = build(V); out = f"{ROOT}/out/sting/{V}"; os.makedirs(out, exist_ok=True)
    half = "--half" in a   # the in-between frames (f + 0.5) for a true 60 fps clip
    for f in range(f0, f1 + 1):
        p = f"{out}/{f:04d}{'_5' if half else ''}.png"
        if os.path.exists(p) and "--force" not in a: continue
        sc.frame_set(f, subframe=0.5 if half else 0.0); xrb.render(p, samples=S, scale=SC, exposure=-0.3, bounces=8, look="AgX - Punchy")

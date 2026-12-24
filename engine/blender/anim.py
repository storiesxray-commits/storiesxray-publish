"""Real Blender animation for Shorts (owner 22/12/2026: "mejores animaciones y movimientos, se sienten como imágenes cortadas").

Instead of a still plate pushed around in 2.5D, every shot becomes a real animated clip: the camera actually moves through the
3D set (parallax, focus pulls, motion blur) and the objects move (wheel spinning, ball bouncing, cables swinging).

  python3 engine/blender/anim.py <module>:<shot> <out_dir> [fps=30] [seconds=3] [scale=0.75] [samples=12] [first-last]
  -> <out_dir>/####.png, then encode:  ffmpeg -framerate 30 -i <out_dir>/%04d.png -vf scale=1080:1920:flags=lanczos,format=yuv420p -c:v libx264 -crf 12 <clip>.mp4

A shot function receives (fps, n_frames), builds the scene and keyframes everything over frames 1..n, and returns render kwargs.
Rendering resumes: frames already on disk are skipped (several runs can finish one clip).
"""
import bpy, importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb

if __name__ == "__main__":
    a = sys.argv[1:]; mod, shot = a[0].split(":"); out = a[1]
    fps = int(a[2]) if len(a) > 2 else 30; secs = float(a[3]) if len(a) > 3 else 3.0
    SC = float(a[4]) if len(a) > 4 else 0.75; S = int(a[5]) if len(a) > 5 else 12
    n = int(round(fps * secs)); f0, f1 = map(int, a[6].split("-")) if len(a) > 6 else (1, n)
    xrb.reset(); M = importlib.import_module(mod)
    sc = bpy.context.scene; sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, n
    kw = getattr(M, shot)(fps, n) or {}
    for o in sc.objects:
        if o.type == 'LIGHT': o.visible_camera = False   # a lamp panel must never show up in frame (xr062 preflight)
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = kw.pop("shutter", 0.5)
    sc.render.use_persistent_data = os.environ.get('XRB_PERSIST', '1') == '1'   # static meshes stay in the BVH between frames
    os.makedirs(out, exist_ok=True)
    ui = getattr(M, "UI", [])                       # sharp text pass: base frames without it + a full-resolution RGBA layer (no denoiser)
    PASS = os.environ.get("XRB_PASS", "")
    if ui and PASS == "base":
        for o in ui: o.hide_render = True
    elif PASS == "ui":
        for o in sc.objects:
            if o.type == "LIGHT": o.hide_render = True
            elif o.type in ("MESH", "CURVE", "FONT") and o not in ui:
                o.is_holdout = True
                if not o.name.startswith(getattr(M, "UI_OCCLUDERS", ("",))): o.hide_render = True      # only what can cover the text stays
        sc.cycles.adaptive_threshold = .04; sc.cycles.adaptive_min_samples = 4
        for m in bpy.data.materials:                      # plain emitters: same look, a third of the time
            nt = m.node_tree if m.use_nodes else None; b = nt and nt.nodes.get("Principled BSDF"); mo = nt and nt.nodes.get("Material Output")
            if not b or not mo or (nt.animation_data and nt.animation_data.action): continue
            e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = b.inputs["Emission Color"].default_value; e.inputs[1].default_value = b.inputs["Emission Strength"].default_value
            nt.links.new(e.outputs[0], mo.inputs["Surface"]); m.cycles.emission_sampling = "NONE"
        xrb.world((0, 0, 0), 0); kw.update(transparent=True, bounces=0)
    FR = [int(x) for x in os.environ["XRB_FRAMES"].split(",")] if os.environ.get("XRB_FRAMES") else range(f0, f1 + 1)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    for f in FR:
        p = f"{out}/{f:04d}.png"
        if os.path.exists(p): continue
        sc.frame_set(f, subframe=float(os.environ.get('XRB_SUB', 0)))      # XRB_SUB=.5: true in-betweens for 60 fps (written to their own folder)
        if PASS == "ui":                                  # only the part of the frame that holds text
            from bpy_extras.object_utils import world_to_camera_view as w2c
            from mathutils import Vector
            Q = [w2c(sc, sc.camera, o.matrix_world @ Vector(c)) for o in ui for c in o.bound_box]; X = [q.x for q in Q if q.z > 0]; Y = [1 - q.y for q in Q if q.z > 0]; cl = lambda v: min(1.0, max(0.0, v))
            kw["region"] = (cl(min(X) - .05), cl(min(Y) - .03), max(.02, cl(max(X) + .05)), max(.02, cl(max(Y) + .03)))
            if kw["region"][0] >= kw["region"][2] or kw["region"][1] >= kw["region"][3]: kw["region"] = (0, 0, .02, .02)
        xrb.render(p, samples=S, scale=SC, denoise=PASS != 'ui', **kw)

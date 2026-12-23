"""Screen positions (1080x1920 px) of the points the X-ray Mint layer has to touch, measured from the real Blender cameras.
python3 videos/xr061-piece-of-you/px.py  -> videos/xr061-piece-of-you/hyperframes/px.js (window.XR061_PX)"""
import sys, os, json, importlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, f"{ROOT}/engine/blender")
import bpy, xrb
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
# [key, shot, seconds, frame, object, local offset]
P = [["k1_sneaker", "anim_k1", 4.3, 100, "gradcap", (0.0, 0.0, 0.07)],
     ["k11_sneaker", "anim_k11", 3.9, 73, "gradcap", (0.0, 0.0, 0.07)], ["k5_tube", "anim_k5", 4.5, 51, "bloodcol", (0, 0, 0)],
     ["k2_you", "anim_k2", 4.15, 60, "youcell", (0, 0, 0)], ["k4_stay", "anim_k4", 3.85, 95, "staycell", (0, 0, 0)], ["k789_dna", "anim_k789", 12.9, 252, "dnapt*", (0, 0, 0)]]
out = {}
for key, shot, secs, f, obj, off in P:
    xrb.reset(); M = importlib.import_module("chimera"); sc = bpy.context.scene; n = int(round(30 * secs)); sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, n
    getattr(M, shot)(30, n); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.frame_set(f)
    if obj.endswith("*"):   # the brain point closest to the middle of the frame (the one the ring locks on)
        best = None
        for o in sc.objects:
            if o.name.startswith(obj[:-1]):
                v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation); d = (v.x - 0.5) ** 2 + (v.y - 0.45) ** 2
                if v.z > 0 and (best is None or d < best[0]): best = (d, v)
        v = best[1]
    else:
        o = sc.objects[obj]; v = world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(off))
    out[key] = [round(v.x * 1080), round((1 - v.y) * 1920)]
    print(key, out[key])
open(f"{ROOT}/videos/xr061-piece-of-you/hyperframes/px.js", "w").write("window.XR061_PX=" + json.dumps(out) + ";\n")

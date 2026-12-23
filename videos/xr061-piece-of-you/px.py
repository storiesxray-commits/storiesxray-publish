"""Per-frame screen tracks (1080x1920 px) of everything the X-ray Mint layer touches, measured from the real Blender cameras
(review FAIL 23/12: a ring placed from one frame drifted 40 px off a moving cell). Every lock-on ring, glow and halo follows its
object frame by frame.  python3 videos/xr061-piece-of-you/px.py  -> videos/xr061-piece-of-you/hyperframes/px.js
window.XR061_TRACK = {key: {"shot": id, "fps": 30, "xy": [[x, y], ...]}}  (index = clip frame - 1)"""
import sys, os, json, importlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, f"{ROOT}/engine/blender")
import bpy, xrb
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
# key, shot function, clip seconds, object (or prefix* = the matching object nearest the frame centre at frame `pick`), offset, pick
T = [["k1_cap", "anim_k1", 4.3, "gradcap", (0.0, 0.0, 0.05), None], ["k11_cap", "anim_k11", 3.9, "gradcap", (0.0, 0.0, 0.05), None],
     ["k2_you", "anim_k2", 4.15, "youcell", (0, 0, 0), None, 0.16], ["k4_stay", "anim_k4", 3.85, "staycell", (0, 0, 0), None, 0.15],
     ["k5_tube", "anim_k5", 4.5, "bloodcol", (0, 0, 0), None], ["k6_f2", "anim_k6", 3.9, "flame2", (0, 0, 0.008), None],
     ["k6_f7", "anim_k6", 3.9, "flame7", (0, 0, 0.008), None], ["k789_dna", "anim_k789", 12.9, "dnapt*", (0, 0, 0), 245]]
out, cache = {}, {}
for key, shot, secs, obj, off, pick, *rad in T:
    n = int(round(30 * secs))
    if cache.get("shot") != shot:
        xrb.reset(); M = importlib.import_module("chimera"); sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, n
        getattr(M, shot)(30, n); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; cache = {"shot": shot}
    sc = bpy.context.scene
    if obj.endswith("*"):
        sc.frame_set(pick); best = None
        for o in sc.objects:
            if o.name.startswith(obj[:-1]):
                v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation); d = (v.x - 0.5) ** 2 + (v.y - 0.5) ** 2
                if v.z > 0 and 0.15 < v.x < 0.85 and (best is None or d < best[0]): best = (d, o)
        ob = best[1]
    else: ob = sc.objects[obj]
    xy, rr = [], []
    for f in range(1, n + 1):
        sc.frame_set(f); c = ob.matrix_world @ Vector(off); v = world_to_camera_view(sc, sc.camera, c); xy.append([round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)])
        if rad:   # apparent radius on screen: project a point one radius to the camera's right
            right = sc.camera.matrix_world.to_quaternion() @ Vector((1, 0, 0)); v2 = world_to_camera_view(sc, sc.camera, c + right * rad[0]); rr.append(round(abs(v2.x - v.x) * 1080, 1))
    out[key] = {"shot": shot[5:], "fps": 30, "xy": xy, **({"r": rr} if rr else {})}; print(key, xy[0], xy[len(xy) // 2], xy[-1], rr[:1], rr[-1:] if rr else "")
open(f"{ROOT}/videos/xr061-piece-of-you/hyperframes/px.js", "w").write("window.XR061_TRACK=" + json.dumps(out, separators=(",", ":")) + ";\n")

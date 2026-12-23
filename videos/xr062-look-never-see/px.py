"""Per-frame screen tracks (1080x1920) for the Mint marks, measured from the real Blender cameras -> hyperframes/px.js"""
import sys, os, json, importlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path.insert(0, f"{ROOT}/engine/blender"); os.environ["XRB_NOHAZE"] = "1"
import bpy, xrb
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
T = [("hero_lamp", "crossing", "anim_hero", 3.4, "moto", (.565, 0, .90)), ("k1_moto", "crossing", "anim_k1", 5.35, "moto", (0, 0, .85)), ("echo_moto", "crossing", "anim_echo", 8.45, "moto", (0, 0, .85)), ("eye2_pupil", "look", "anim_eyes_did", 3.4, "piv", None)]
out = {}
for key, mod, shot, secs, obj, off in T:
    n = int(round(30 * secs)); xrb.reset(); sc = bpy.context.scene; sc.render.fps = 30; getattr(importlib.import_module(mod), shot)(30, n); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; xy = []
    for f in range(1, n + 1):
        sc.frame_set(f); o = sc.objects[obj]; p = o.matrix_world @ Vector(off if off else (0, -sc["R"], 0)); v = world_to_camera_view(sc, sc.camera, p); xy.append([round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)])
    out[key] = xy; print(key, xy[0], xy[n // 2], xy[-1])
open(f"{ROOT}/videos/xr062-look-never-see/hyperframes/px.js", "w").write("window.PX=" + json.dumps(out, separators=(",", ":")) + ";\n")

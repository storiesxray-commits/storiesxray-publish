"""Blender scene + animation auditor (owner 22/12/2026, protocolo maestro §5, §6, §27): inspects the REAL scene of an
animated shot frame by frame through the dependency graph, not just the code or the first/last keys.

  python3 tools/blend_audit.py <module>:<shot> [--fps 30] [--secs 3] [--focus ball,phone] [--json out.json]

Checks (exit 2 when a gate fails):
  camera_jerk        acceleration spikes of the camera path (> 4x the median, beyond a floor): a visible bump
  camera_reversal    the camera changes direction by > 35 deg between frames while moving: a hitch
  camera_spin        angular speed of the view direction spikes (> 4x median): a whip pan nobody asked for
  camera_inside      the camera sits inside an object's bounding box, or a surface is closer than 3 cm in front
  focus_out          a protagonist (--focus) leaves the safe frame (x 0.06-0.94, y 0.08-0.92) or goes behind the camera
  linear_keys        transform F-curves with LINEAR interpolation (robotic motion) -> warning
  static_shot        the camera AND every focus object stand still for the whole shot -> warning (it is a still, not animation)
"""
import sys, os, json, math, importlib, argparse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, f"{ROOT}/engine/blender")
import bpy, xrb
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def audit(spec, fps=30, secs=3.0, focus=()):
    mod, shot = spec.split(":"); xrb.reset(); M = importlib.import_module(mod)
    sc = bpy.context.scene; n = int(round(fps * secs)); sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, n
    getattr(M, shot)(fps, n); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    cam = sc.camera; fails, warns = [], []
    meshes = [o for o in sc.objects if o.type == "MESH" and o.visible_camera and o.name.split(".")[0] not in ("haze", "panel")]
    P, F, FO = [], [], {k: [] for k in focus}; SKIN = []
    for f in range(1, n + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world; loc = mw.translation.copy(); fwd = (mw.to_quaternion() @ Vector((0, 0, -1))).normalized()
        P.append(loc); F.append(fwd)
        hit, hloc, *_ = sc.ray_cast(dg, loc, fwd, distance=0.03)
        if hit: fails.append(f"camera_inside: a surface is < 3 cm in front of the camera at frame {f}")
        for o in meshes:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
            if all(lo[i] < loc[i] < hi[i] for i in range(3)) and (hi - lo).length > 0.05 and o.name.split(".")[0] not in ("felt", "carpet", "vessel", "limbus", "iris"):
                if o.name.split(".")[0] == "skin":   # a face is concave: its box says nothing. Measure the real surface (same 3 cm rule)
                    ev = o.evaluated_get(dg); inv = ev.matrix_world.inverted(); ok, cp, nn, _ = ev.closest_point_on_mesh(inv @ loc); dist = ((ev.matrix_world @ cp) - loc).length
                    SKIN.append(dist)
                    if ok and dist > .03 and (inv @ loc - cp).dot(nn) > 0: continue
                fails.append(f"camera_inside: camera inside the bounding box of '{o.name}' at frame {f}"); break
        for k in focus:
            ob = sc.objects.get(k)
            if not ob: fails.append(f"focus_missing: no object '{k}'"); continue
            v = world_to_camera_view(sc, cam, ob.matrix_world.translation); FO[k].append(ob.matrix_world.translation.copy())
            if v.z <= 0 or not (0.06 <= v.x <= 0.94 and 0.08 <= v.y <= 0.92): fails.append(f"focus_out: '{k}' outside the safe frame at frame {f} (x {v.x:.2f}, y {1 - v.y:.2f})")
    # camera path smoothness
    V = [P[i + 1] - P[i] for i in range(n - 1)]; A = [(V[i + 1] - V[i]).length for i in range(len(V) - 1)]
    sp = [v.length for v in V]; med = sorted(A)[len(A) // 2] if A else 0; floor = 0.0008
    for i, a in enumerate(A):
        if a > max(4 * med, floor): fails.append(f"camera_jerk: acceleration spike {a * fps * fps:.2f} m/s2 at frame {i + 2}")
    for i in range(len(V) - 1):
        if sp[i] > 0.002 and sp[i + 1] > 0.002 and V[i].angle(V[i + 1]) > math.radians(35): fails.append(f"camera_reversal: path turns {math.degrees(V[i].angle(V[i + 1])):.0f} deg at frame {i + 2}")
    W = [F[i].angle(F[i + 1]) for i in range(n - 1)]; wm = sorted(W)[len(W) // 2] if W else 0
    for i, w in enumerate(W):
        if w > max(4 * wm, math.radians(0.6)): fails.append(f"camera_spin: view turns {math.degrees(w) * fps:.0f} deg/s at frame {i + 1}")
    moving = max(sp or [0]) > 1e-4 or any(max(((p[i + 1] - p[i]).length for i in range(len(p) - 1)), default=0) > 1e-4 for p in FO.values())
    if not moving: warns.append("static_shot: nothing moves (camera and protagonists still): this is a still, not an animation")
    lin = 0
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                if fc.data_path in ("location", "rotation_euler", "rotation_quaternion", "scale"): lin += sum(k.interpolation == "LINEAR" for k in fc.keyframe_points)
    if lin: warns.append(f"linear_keys: {lin} LINEAR transform keys (robotic motion unless intended)")
    # collapse repeated messages per kind
    def squash(lst):
        out = {}
        for m in lst: out.setdefault(m.split(":")[0], []).append(m)
        return [v[0] + (f"  (+{len(v) - 1} more)" if len(v) > 1 else "") for v in out.values()]
    return dict(shot=spec, frames=n, fps=fps, fails=squash(fails), warnings=squash(warns),
                camera_speed_max_mps=round(max(sp or [0]) * fps, 3), camera_accel_median=round(med * fps * fps, 4), **({"skin_min_distance_m": round(min(SKIN), 4)} if SKIN else {}))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--secs", type=float, default=3.0)
    ap.add_argument("--focus", default=""); ap.add_argument("--json")
    a = ap.parse_args(); r = audit(a.spec, a.fps, a.secs, [x for x in a.focus.split(",") if x])
    print(json.dumps(r, indent=1))
    if a.json: json.dump(r, open(a.json, "w"), indent=1)
    sys.exit(2 if r["fails"] else 0)

"""Body motion + physics auditor (owner 24/12/2026: "hiper animados... buenos movimientos de cuerpo... la física perfecta").
blend_audit.py watches the CAMERA. This one ignores the camera and measures what the ACTORS do, on the evaluated geometry
(armatures, shape keys, simulations included), frame by frame. Gate from xr065 through shotplan.py.

  python3 tools/motion_audit.py <module>:<shot> [--fps 30] [--secs 3] [--motion '<json>'] [--json out.json]

motion (field of every animated shot in shotplan.json):
  {"actors": ["hero", "cup"],         objects that act (exact name, or prefix*); at least one
   "action": "what the body does and why",
   "physics": "gravity, weight, contacts, follow-through that must be seen",
   "unit_m": 1.0,                     metres per Blender unit in this scene (a 10 cm unit = 0.1)
   "fall": [{"obj": "cup", "f0": 12, "f1": 24}],          free flight: must accelerate at 9.81 m/s2
   "contact": [["cup", "table"]],                         pairs that must never pass through each other
   "feet": [{"obj": "foot_L", "f0": 5, "f1": 14}],        planted foot: must not slide
   "impacts": [19, 38]}               frames where something really hits (the only place a sudden change of speed is right)
Fails: actors_still (> 0.7 s with no actor moving on screen), actors_little (moving < 70 % of the shot), rigid_body (an actor
marked "body" only slides as a block), teleport, wrong_gravity, interpenetration, foot_slide.
Fluidity (owner 24/12: "se tiene que sentir fluido"): not_fluid = an actor changes speed or direction abruptly outside a declared
impact; stutter = it freezes for one frame in the middle of a movement.
Bodies go in "bodies": [...] (people, animals, hands): they must deform or articulate, not slide as one rigid piece.
What it cannot judge (weight, intention, acting) stays with the independent animation reviewer.
"""
import sys, os, json, importlib, argparse
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, f"{ROOT}/engine/blender")
STILL_PX, MAX_STILL, MIN_SHARE = 0.6, 0.7, 0.70   # px per 1/30 s at 1080 wide; seconds; share of the shot
G = 9.81

def _names(sc, pat):
    return [o for o in sc.objects if (o.name.startswith(pat[:-1]) if pat.endswith("*") else o.name == pat)]

def _verts(o, dg, cap=400):
    ev = o.evaluated_get(dg)
    try: me = ev.to_mesh()
    except RuntimeError: me = None
    M = np.array(ev.matrix_world)
    if me is None or not len(me.vertices):
        if me is not None: ev.to_mesh_clear()
        return M[:3, 3][None].copy()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); ev.to_mesh_clear()
    v = v.reshape(-1, 3); v = v[::max(1, len(v) // cap)]
    return v @ M[:3, :3].T + M[:3, 3]

def _rigid_residual(a, b):
    """largest leftover after the best rigid fit a -> b, relative to size: ~0 = moved as a block"""
    ca, cb = a.mean(0), b.mean(0); U, _, Vt = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    return float(np.linalg.norm((a - ca) @ R.T + cb - b, axis=1).max() / max(np.ptp(a, axis=0).max(), 1e-6))

def _bvh(o, dg):
    from mathutils.bvhtree import BVHTree
    ev = o.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear(); return t

def audit(spec, motion, fps=30, secs=3.0):
    import bpy, xrb
    mod, shot = spec.split(":"); xrb.reset(); M = importlib.import_module(mod); sc = bpy.context.scene
    n = int(round(fps * secs)); sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, n; getattr(M, shot)(fps, n)
    fails, warns = [], []; u = float(motion.get("unit_m", 1.0)); groups = {}
    for k in dict.fromkeys(list(motion.get("actors") or []) + list(motion.get("bodies") or [])):
        ob = _names(sc, k)
        if ob: groups[k] = ob
        else: fails.append(f"actor_missing: no object '{k}'")
    if not groups: return dict(shot=spec, frames=n, fails=fails or ["actors_missing: the shot declares no actor"], warnings=[])
    T = {k: [] for k in groups}; CAM = []; extra = {}
    for x in (motion.get("fall") or []) + (motion.get("feet") or []): extra.setdefault(x["obj"], [])
    pen = {}
    for f in range(1, n + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera
        CAM.append((np.array(c.matrix_world.inverted()), c.data.lens / c.data.sensor_width * 1920, c.data.type))  # AUTO fit: 1920 px tall
        for k, obs in groups.items(): T[k].append([None if o.hide_render else _verts(o, dg) for o in obs])
        for k in extra:
            o = sc.objects.get(k); extra[k].append(None if o is None else _verts(o, dg))
        for a, b in motion.get("contact") or []:
            oa, ob = sc.objects.get(a), sc.objects.get(b)
            if not oa or not ob: pen[(a, b)] = "missing"; continue
            if (_bvh(oa, dg).overlap(_bvh(ob, dg))): pen.setdefault((a, b), []).append(f)
    def px(W, i):
        V, foc, typ = CAM[i]; L = W @ V[:3, :3].T + V[:3, 3]; z = np.maximum(-L[:, 2], 1e-4)
        P = L[:, :2] / z[:, None] * foc; P[:, 0] += 540; P[:, 1] = 960 - P[:, 1]
        ok = (L[:, 2] < 0) & (P[:, 0] > 0) & (P[:, 0] < 1080) & (P[:, 1] > 0) & (P[:, 1] < 1920); return P, ok
    speed = np.zeros(n - 1); rep = {}
    for k, fr in T.items():
        s = np.zeros(n - 1); jump = []; rigid = 0.0; acc = np.zeros(n - 1)
        for i in range(n - 1):
            for a, b in zip(fr[i], fr[i + 1]):
                if a is None or b is None or a.shape != b.shape: continue
                pa, ok = px(a, i); pb, _ = px(b, i)          # same camera for both: camera motion never counts
                if ok.any(): s[i] = max(s[i], float(np.percentile(np.linalg.norm(pb - pa, axis=1)[ok], 90)) * fps / 30)
        for i in range(1, n - 2):                              # one-frame jump, slow before and after
            if s[i] > 60 and s[i] > 6 * max(s[i - 1], s[i + 1], 1): jump.append(i + 1)
        for i in range(n - 2):                                 # acceleration of every vertex, same camera for the 3 frames
            for a, b, c in zip(fr[i], fr[i + 1], fr[i + 2]):
                if any(x is None for x in (a, b, c)) or not (a.shape == b.shape == c.shape): continue
                pa, ok = px(a, i); pb, _ = px(b, i); pc, _ = px(c, i)
                if ok.any(): acc[i + 1] = max(acc[i + 1], float(np.percentile(np.linalg.norm(pc - 2 * pb + pa, axis=1)[ok], 90)) * (fps / 30) ** 2)
        hits = [int(h) for h in motion.get("impacts") or []]; near = lambda f: any(abs(f - h) <= 2 for h in hits)
        lim = max(5 * float(np.median(acc[1:])) if n > 3 else 0, 8.0)
        bad = [i + 1 for i in range(1, n - 1) if acc[i] > lim and not near(i + 1)]
        if bad: fails.append(f"not_fluid: '{k}' jerks at frame {bad[0]} ({acc[bad[0] - 1]:.0f} px/frame2, {len(bad)} frames in total); ease it, or declare the real impact")
        def onward(i):                                         # same direction before and after: a freeze, not a smooth turn-around
            d = 0.0
            for a, b, c, e in zip(fr[i - 1], fr[i], fr[i + 1], fr[i + 2]):
                if any(x is None for x in (a, b, c, e)) or not (a.shape == b.shape == c.shape == e.shape): continue
                d += float(((b - a) * (e - c)).sum())
            return d > 0
        st = [i + 1 for i in range(1, n - 2) if onward(i) and s[i - 1] > 2 and s[i + 1] > 2 and s[i] < .1 * min(s[i - 1], s[i + 1]) and not near(i + 1)]
        if st: fails.append(f"stutter: '{k}' freezes for one frame while moving at frame {st[0]} ({len(st)} times)")
        if jump: fails.append(f"teleport: '{k}' jumps {s[jump[0] - 1]:.0f} px in one frame at frame {jump[0]}")
        if k in (motion.get("bodies") or []):
            step = max(1, fps // 5)
            for i in range(0, n - step, step):
                A, B = fr[i], fr[i + step]
                if any(x is None for x in A + B) or any(x.shape != y.shape for x, y in zip(A, B)): continue
                a, b = np.vstack(A), np.vstack(B)
                if len(a) > 3: rigid = max(rigid, _rigid_residual(a, b))
            if rigid < 0.02: fails.append(f"rigid_body: '{k}' never bends or articulates (max deformation {rigid * 100:.1f} % of its size)")
        speed = np.maximum(speed, s); rep[k] = dict(px_mean=round(float(s.mean()), 2), px_max=round(float(s.max()), 1), **({"deform": round(rigid, 3)} if k in (motion.get("bodies") or []) else {}))
    still = speed < STILL_PX; run = best = at = 0
    for i, q in enumerate(still):
        run = run + 1 if q else 0
        if run > best: best, at = run, i - run + 2
    share = float(1 - still.mean()) if len(still) else 0.0
    if best / fps > MAX_STILL: fails.append(f"actors_still: no actor moves for {best / fps:.2f} s from frame {at} (max {MAX_STILL} s); a moving camera does not count")
    if share < MIN_SHARE: fails.append(f"actors_little: actors move only {share * 100:.0f} % of the shot (min {MIN_SHARE * 100:.0f} %)")
    for x in motion.get("fall") or []:
        Z = extra[x["obj"]]; a, b = max(1, x["f0"]), min(n, x["f1"])
        if any(z is None for z in Z) or b - a < 4: fails.append(f"wrong_gravity: '{x['obj']}' missing or fewer than 5 airborne frames"); continue
        z = np.array([Z[i - 1][:, 2].mean() for i in range(a, b + 1)]) * u; t = np.arange(len(z)) / fps
        p = np.polyfit(t, z, 2); g = -2 * p[0]; err = float(np.abs(np.polyval(p, t) - z).max()) / max(np.ptp(z), 1e-6)
        sm = float(x.get("slowmo", 1.0)); want = G / sm ** 2   # declared slow motion: sm times slower
        if abs(g - want) > .12 * want or err > .04: fails.append(f"wrong_gravity: '{x['obj']}' falls at {g:.2f} m/s2 (needs {want:.2f}), parabola error {err * 100:.0f} %")
    for x in motion.get("feet") or []:
        Z = extra[x["obj"]]; a, b = max(1, x["f0"]), min(n, x["f1"])
        if any(z is None for z in Z): fails.append(f"foot_slide: no object '{x['obj']}'"); continue
        S = []
        for i in range(a - 1, b):                              # the sole: lowest vertices of the first planted frame
            if i == a - 1: idx = Z[i][:, 2] <= np.percentile(Z[i][:, 2], 10)
            S.append(Z[i][idx].mean(0))
        d = float(np.linalg.norm(np.array(S) - S[0], axis=1).max() * u)
        if d > .015: fails.append(f"foot_slide: '{x['obj']}' slides {d * 100:.1f} cm while planted (max 1.5 cm)")
    for (a, b), fr in pen.items():
        fails.append(f"interpenetration: missing object in contact pair {a}/{b}" if fr == "missing" else f"interpenetration: '{a}' passes through '{b}' in {len(fr)} frames (first {fr[0]})")
    return dict(shot=spec, frames=n, fps=fps, fails=fails, warnings=warns, moving_share=round(share, 3), longest_still_s=round(best / fps, 2), actors=rep)

def declared(s):
    """errors in the motion sheet of one shot (no Blender needed)"""
    m = s.get("motion") or {}; i = s.get("id"); e = []
    if not m.get("actors") and not m.get("bodies"): e.append(f"{i}:motion.actors_missing")
    for k in ("action", "physics"):
        if len(str(m.get(k) or "").strip()) < 15: e.append(f"{i}:motion.{k}_missing")
    return e

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--secs", type=float, default=3.0)
    ap.add_argument("--motion", default="{}"); ap.add_argument("--json")
    a = ap.parse_args(); r = audit(a.spec, json.loads(a.motion), a.fps, a.secs); print(json.dumps(r, indent=1))
    if a.json: json.dump(r, open(a.json, "w"), indent=1)
    sys.exit(2 if r["fails"] else 0)

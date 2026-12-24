"""xr062 'Look right at it, never see it' (inattentional blindness). Blender-first, real animation (anim.py).

Sets (all procedural):
  crossing - a wet city crossing at blue hour, seen from the driver's seat (signal, buildings, traffic, the motorcycle).
  hero     - the same crossing from the kerb, low: the motorcycle comes by.
  lot      - 100 toy cars on a dark table facing a toy motorcycle / taxi: 65 (then 31) pairs of headlights go dark (Pammer 2018).
  filter   - a toy road running through a Mint gate toward a brain: what is expected goes through, the motorcycle drops.
Every shot: python3 engine/blender/anim.py crossing:<shot> out/anim/<id> 30 <secs> 0.6 8
"""
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb
from xrb import mat, tube, empty, smooth, subsurf

MINT = (0.24, 0.80, 0.70)
_C = {}
def M(k, *a, **kw):
    """material cache (names are unique per scene)"""
    m = bpy.data.materials.get(k)
    return m if m else mat(k, *a, **kw)

def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)

def ss(a, b, x): return ease((x - a) / (b - a))

def lerp(a, b, u): return Vector(a).lerp(Vector(b), u)

def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o

def mesh(name, V, F, mats=(), mi=None, sm=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    if sm: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update(); return link(bpy.data.objects.new(name, me))

def _bm(name, fn, loc, rot, m, sm=True):
    bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    if sm: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot; return o

def sphere(name, loc, r, m, scale=(1, 1, 1), seg=48):
    o = _bm(name, lambda b: bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=r), loc, (0, 0, 0), m); o.scale = scale; return o

def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=48):
    o = _bm(name, lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth), loc, rot, m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def box(name, loc, size, m, bevel=0.01, rot=(0, 0, 0)):
    o = _bm(name, lambda b: bmesh.ops.create_cube(b, size=1.0, matrix=Matrix.Diagonal((*size, 1))), loc, rot, m, False)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = min(bevel, min(size) * .45); md.segments = 3; md.limit_method = "ANGLE"
    return o

def torus(name, loc, R, r, m, rot=(0, 0, 0), seg=48, ms=14):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(ms): b = 2 * math.pi * j / ms; V.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
        for j in range(ms): F.append((i*ms+j, ((i+1) % seg)*ms+j, ((i+1) % seg)*ms+(j+1) % ms, i*ms+(j+1) % ms))
    o = mesh(name, V, F, [m], sm=True); o.location = loc; o.rotation_euler = rot; return o

def rod(name, a, b, r, m, verts=16):
    a, b = Vector(a), Vector(b); d = b - a; o = cyl(name, (a + b) / 2, r, d.length, m, verts=verts); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); smooth(o); return o

def join(objs, name):
    """join (applying modifiers, curves -> mesh) into one mesh: cheap to instance and to move"""
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); mats, V, F, MI, SM = [], [], [], [], []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world; b = len(V); V += [mw @ v.co for v in me.vertices]
        idx = []
        for m in me.materials:
            m = bpy.data.materials[m.name]          # evaluated copies die with the depsgraph: keep the original
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        flip = mw.determinant() < 0
        for p in me.polygons:
            f = [b + i for i in p.vertices]; F.append(f[::-1] if flip else f); MI.append(idx[p.material_index] if idx else 0); SM.append(p.use_smooth)
        ev.to_mesh_clear()
    del dg, ev, me; bpy.context.view_layer.objects.active = None
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    o = mesh(name, V, F, mats, MI); o.data.polygons.foreach_set("use_smooth", SM); return o

def inst(o, name, loc, rz=0.0, s=1.0):
    q = bpy.data.objects.new(name, o.data); link(q)
    for w in [c for c in o.children if c.name.startswith("whl")]: k = link(bpy.data.objects.new("whl", w.data)); k.parent = q; k.location = w.location; k["r"] = w["r"]; q.location = loc; q.rotation_euler = (0, 0, rz); q.scale = (s, s, s); return q

def wheel(parts, name, r, places, body):
    """join parts modelled around the origin into one wheel and hang copies of it on the body"""
    w = join(parts, name); 
    for i, p in enumerate(places): k = w if i == 0 else link(bpy.data.objects.new(name, w.data)); k.parent = body; k.location = p; k["r"] = r

def roll(o, f, dist):
    """rolling without slipping: angle = distance / radius"""
    for w in o.children:
        if w.name.startswith("whl"): w.rotation_euler = (0, dist / w["r"], 0); w.keyframe_insert("rotation_euler", frame=f)

def loft(name, pts, rad, m, n=20, sub=6, wr=0.0, wf=(9, 26)):
    """smooth tapered tube through pts with per-point (side, up) radii"""
    P = np.array(pts, float); R = np.array([(r, r) if np.isscalar(r) else r for r in rad], float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = (len(P) - 1) * sub + 1; u = np.linspace(0, d[-1], k)
    def sp(y):
        g = np.gradient(y, d); i = np.clip(np.searchsorted(d, u, side="right") - 1, 0, len(d) - 2); h = d[i + 1] - d[i]; t = (u - d[i]) / h
        return (2*t**3-3*t**2+1)*y[i] + (t**3-2*t**2+t)*h*g[i] + (-2*t**3+3*t**2)*y[i+1] + (t**3-t**2)*h*g[i+1]
    Q = np.stack([sp(P[:, j]) for j in range(3)], 1); W = np.maximum(np.stack([sp(R[:, j]) for j in range(2)], 1), .002); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    V, F = [], []; prev = np.array((0, 1.0, 0))
    for i in range(k):
        s = prev - T[i] * (prev @ T[i]); s /= np.linalg.norm(s); prev = s; w = np.cross(s, T[i])
        for j in range(n):
            a = 2 * math.pi * j / n; g = 1.0
            if wr:
                q_ = Vector((math.cos(a) * 1.3 + Q[0][1] * 7, math.sin(a) * 1.3, u[i] * wf[1] + 1.2 * math.sin(a * 2 + u[i] * 14))); g = 1 + (wr * (1 - abs(noise.noise(q_)) * 3.2) + .4 * wr * noise.noise(q_ * 2.3)) * min(1, i / 4, (k - 1 - i) / 4)
            V.append(Q[i] + s * math.cos(a) * W[i, 0] * g + w * math.sin(a) * W[i, 1] * g)
    for i in range(k - 1):
        for j in range(n): F.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j))
    F.append(tuple(range(n))[::-1]); F.append(tuple((k-1)*n+j for j in range(n)))
    return mesh(name, V, F, [m], sm=True)

def folds(m, scale=11, depth=.012, stretch=(1, 1, .45), fine=None):
    """cloth/leather creases: a distorted low-frequency relief under the material's own fine grain"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; lk = b.inputs["Normal"].links; first = lk[0].from_node if lk else None
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_type = "RIDGED_MULTIFRACTAL"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 2.5; n.inputs["Distortion"].default_value = 1.1
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .75; bp.inputs["Distance"].default_value = depth; nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], bp.inputs["Height"])
    if first: nt.links.new(bp.outputs[0], first.inputs["Normal"])
    else: nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m

def _labyrinth(N=112, lam=9.0, seed=4):
    """3D labyrinth (Turing-like) by iterated band-pass: cut by a surface it gives cortex-like gyri with no seams or poles"""
    f = "/tmp/xr_labyrinth_%d_%g_%d.npy" % (N, lam, seed)
    if os.path.exists(f): return np.load(f)
    k = np.fft.fftfreq(N); KX, KY, KZ = np.meshgrid(k, k, np.fft.rfftfreq(N), indexing="ij"); q = np.sqrt(KX**2 + KY**2 + KZ**2); H = np.exp(-((q - 1 / lam) / (.22 / lam)) ** 2)
    a = np.random.default_rng(seed).standard_normal((N,) * 3)
    for _ in range(14): a = np.fft.irfftn(np.fft.rfftn(a) * H, s=a.shape); a = np.tanh(1.6 * a / a.std())
    np.save(f, a.astype(np.float32)); return a

def cortex_brain(loc, scale, rot=(0, 0, 0)):
    """brain for wide shots: two hemispheres with broad gyri and narrow dark sulci (real displaced geometry), smooth cerebellum"""
    from scipy.ndimage import map_coordinates
    L = _labyrinth(); root = empty("brain", (0, 0, 0)); m = mat("cortexw", (.70, .50, .46), .38, sss=.25, coat=.45); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "gy"; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (.16, .055, .05, 1); rp.color_ramp.elements[1].position = .8; rp.color_ramp.elements[1].color = (.74, .53, .48, 1); nt.links.new(at.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    def shell(name, fn, depth, nu=420, nv=260, field=None):
        a = np.linspace(0, 2 * np.pi, nu, endpoint=False); e = np.linspace(-np.pi / 2 + .004, np.pi / 2 - .004, nv); A_, E_ = np.meshgrid(a, e, indexing="ij")
        P = fn(np.cos(A_) * np.cos(E_), np.sin(E_), np.sin(A_) * np.cos(E_)); g = field(P)            # poles along the front-back axis
        n = np.cross(np.roll(P, -1, 0) - np.roll(P, 1, 0), np.gradient(P, axis=1)); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; c = P.mean((0, 1)); n *= np.sign(((P - c) * n).sum(2, keepdims=True))
        V = (P - n * (depth * (1 - g))[..., None]).reshape(-1, 3); i, j = np.meshgrid(np.arange(nu), np.arange(nv - 1), indexing="ij"); i2 = (i + 1) % nu; F = np.stack([i * nv + j, i2 * nv + j, i2 * nv + j + 1, i * nv + j + 1], 2).reshape(-1, 4)
        o = mesh(name, V, F.tolist() + [tuple(k * nv for k in range(nu)), tuple(k * nv + nv - 1 for k in range(nu))], [m], sm=True); at_ = o.data.attributes.new("gy", "FLOAT", "POINT"); at_.data.foreach_set("value", g.reshape(-1).astype(np.float32)); o.parent = root; return o
    sst = lambda a, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b_ - a), 0, 1))
    def gy(P): c = (P / .40 + .5) * (L.shape[0] - 1); return sst(.05, .80, np.abs(map_coordinates(L, [c[..., k].ravel() for k in range(3)], order=1, mode="wrap").reshape(P.shape[:2])))
    for s in (-1, 1):
        def hem(x, y, z, s=s):
            lat = np.maximum(x * s, 0); X_ = s * (.004 + lat * .068 + .010 * np.exp(-((y + .1) / .5) ** 2) * np.maximum(-z, 0) * lat); Z = np.where(z > 0, z * .084, z * .046) - .012 * lat * np.maximum(-z, 0)
            return np.stack([X_, y * .17 * (1 - .06 * np.maximum(z, 0)), Z], 2)
        shell(f"hemi{s}", hem, .0062, field=gy)
    shell("cerebellum", lambda x, y, z: np.stack([x * .052, .108 + y * .036, -.048 + z * .027], 2), .0022, 240, 120, field=lambda P: .35 + .65 * np.abs(np.sin(P[..., 2] * 520 + 6 * np.abs(P[..., 0]) ** 1.0)) ** .5)
    st = loft("stem", [(0, .055, -.04), (0, .062, -.075), (0, .072, -.10)], [.016, .014, .011], m, 24, 6); st.parent = root
    root.scale = (scale,) * 3; root.location = loc; root.rotation_euler = rot; return root

# ------------------------------------------------------------------ motorcycle + rider (faces +X, wheels on z = 0, metres)
def motorcycle(name="moto", paint=(0.45, 0.03, 0.02), rider=True, lights=True):
    P = []; A = P.append
    rub = M("rubber", (0.012, 0.012, 0.013), 0.75, bump=0.2, bscale=60); chrome = M("chrome", (0.75, 0.76, 0.78), 0.12, metal=1.0)
    steel = M("steel", (0.32, 0.33, 0.35), 0.32, metal=1.0); blk = M("blackpaint", (0.012, 0.012, 0.014), 0.28, coat=0.5); eng = M("engine", (0.12, 0.12, 0.13), 0.42, metal=0.9)
    col = M(name + "_paint", paint, 0.22, coat=1.0); seatm = M("seat", (0.02, 0.016, 0.014), 0.55, bump=0.15, bscale=300)
    WB = 1.42; R = 0.315; fx, rx = 0.74, -0.68
    WH = []
    for x, w in ((fx, 0.055), (rx, 0.075)):
        Q = [torus("tyre", (0, 0, 0), R - w, w, rub, rot=(math.pi / 2, 0, 0), seg=64), torus("rim", (0, 0, 0), R - w * 1.75, 0.016, chrome, rot=(math.pi / 2, 0, 0), seg=64), cyl("hub", (0, 0, 0), 0.045, 0.15, steel, rot=(math.pi / 2, 0, 0))]
        for k in range(20):
            a = 2 * math.pi * k / 20; sy = 0.05 if k % 2 else -0.05
            Q.append(rod("spoke", (0.035 * math.cos(a), sy, 0.035 * math.sin(a)), ((R - w * 1.8) * math.cos(a + .16), sy * 0.15, (R - w * 1.8) * math.sin(a + .16)), 0.0032, chrome, 6))
        Q.append(cyl("disc", (0, 0.075, 0), 0.135, 0.006, steel, rot=(math.pi / 2, 0, 0), verts=64))
        for k in range(5): a = 2 * math.pi * k / 5; Q.append(cyl("hole", (0.10 * math.cos(a), 0.079, 0.10 * math.sin(a)), 0.018, 0.004, blk, rot=(math.pi / 2, 0, 0), verts=16))
        for k in range(36): a = 2 * math.pi * k / 36; Q.append(box("tread", (R * math.cos(a), 0, R * math.sin(a)), (0.008, w * 1.2, 0.022), blk, 0, rot=(0, -a, 0)))
        WH.append((Q, x))
    # fork, bars, headlight
    top = (0.40, 0.98)
    for s in (-1, 1):
        A(rod("fork_l", (fx, s * 0.085, R), (fx - 0.17, s * 0.085, R + 0.33), 0.030, steel)); A(rod("fork_u", (fx - 0.16, s * 0.085, R + 0.31), (top[0], s * 0.085, top[1]), 0.021, chrome))
        A(tube("bar", [(top[0] - 0.01, 0, 1.02), (top[0] - 0.01, s * 0.16, 1.05), (top[0] - 0.06, s * 0.30, 1.10), (top[0] - 0.16, s * 0.42, 1.08)], 0.011, chrome))
        A(rod("grip", (top[0] - 0.09, s * 0.335, 1.098), (top[0] - 0.17, s * 0.43, 1.078), 0.018, rub))
        A(rod("mirstem", (top[0] - 0.06, s * 0.30, 1.10), (top[0] - 0.02, s * 0.40, 1.27), 0.006, chrome)); mm = sphere("mirror", (top[0] - 0.02, s * 0.42, 1.29), 0.062, blk, (0.35, 1.15, 0.72)); A(mm)
        A(sphere("ind", (top[0] + 0.10, s * 0.17, 0.90), 0.028, M("amberoff", (0.7, 0.25, 0.02), 0.3, emit=(1, 0.35, 0.03), es=1.2)))
    for z in (0.90, 1.0): A(box("yoke", (top[0] + (0.98 - z) * 0.5, 0, z), (0.07, 0.23, 0.03), steel, 0.008))
    A(sphere("lampshell", (top[0] + 0.10, 0, 0.90), 0.105, blk, (0.95, 1, 1))); A(torus("lampring", (top[0] + 0.155, 0, 0.90), 0.092, 0.011, chrome, rot=(0, math.pi / 2, 0)))
    lens = sphere("lens", (top[0] + 0.165, 0, 0.90), 0.086, M("moto_lens", (1, 0.95, 0.85), 0.2, emit=(1.0, 0.90, 0.72), es=60 if lights else 1.5), (.50, 1, 1)); A(lens)
    A(cyl("gauge", (top[0] - 0.01, 0, 1.075), 0.05, 0.05, blk, rot=(0, math.radians(-25), 0)))
    # fenders
    for x, w, a0, a1, r in ((fx, 0.075, 20, 150, R + 0.035), (rx, 0.095, 15, 140, R + 0.05)):
        V, F = [], []; n = 24
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            for j in range(9):
                b = math.radians(-78 + 156 * j / 8); rr = r - 0.05 + 0.05 * math.cos(b); V.append((x + rr * math.cos(a), w * math.sin(b), R + rr * math.sin(a)))
        for i in range(n):
            for j in range(8): F.append((i*9+j, i*9+j+1, (i+1)*9+j+1, (i+1)*9+j))
        f = mesh("fender", V, F, [col], sm=True); f.modifiers.new("t", "SOLIDIFY").thickness = 0.004; A(f)
    # tank, seat, tail
    A(loft("tank", [(0.36, 0, 0.90), (0.27, 0, 0.915), (0.10, 0, 0.90), (-0.06, 0, 0.855), (-0.14, 0, 0.83)], [(0.05, 0.05), (0.135, 0.105), (0.155, 0.115), (0.10, 0.075), (0.05, 0.035)], col, 32, 8))
    A(cyl("cap", (0.17, 0, 1.018), 0.035, 0.02, chrome))
    A(loft("saddle", [(-0.10, 0, 0.835), (-0.22, 0, 0.815), (-0.40, 0, 0.815), (-0.60, 0, 0.855), (-0.74, 0, 0.88)], [(0.07, 0.03), (0.125, 0.045), (0.145, 0.05), (0.125, 0.05), (0.06, 0.025)], seatm, 28, 8))
    A(cyl("taill", (-0.86, 0, 0.79), 0.045, 0.03, M("moto_tail", (0.5, 0.01, 0.01), 0.3, emit=(1, 0.02, 0.01), es=14), rot=(0, math.pi / 2, 0))); A(rod("tailarm", (-0.66, 0, 0.84), (-0.85, 0, 0.79), 0.022, steel)); A(cyl("tailcup", (-0.838, 0, 0.79), 0.052, 0.035, chrome, rot=(0, math.pi / 2, 0)))
    for s in (-1, 1): A(rod("tailstay", (-0.845, s * .03, 0.775), (-0.80, s * .055, 0.655), 0.009, steel))
    # frame + engine
    for s in (-1, 1):
        A(tube("frame", [(0.36, 0, 0.88), (0.30, s * 0.05, 0.60), (0.22, s * 0.11, 0.27), (-0.18, s * 0.11, 0.25), (-0.32, s * 0.11, 0.45), (-0.30, s * 0.09, 0.78)], 0.017, blk))
        A(rod("swing", (-0.25, s * 0.10, 0.36), (rx, s * 0.10, R), 0.022, blk)); A(rod("shock", (-0.45, s * 0.12, 0.76), (rx + 0.04, s * 0.12, R + 0.05), 0.026, chrome))
        A(rod("peg", (-0.02, s * 0.12, 0.31), (-0.02, s * 0.29, 0.31), 0.014, rub))
    A(box("crank", (0.02, 0, 0.36), (0.42, 0.23, 0.21), eng, 0.05)); A(cyl("cover", (0.08, 0.125, 0.36), 0.085, 0.05, steel, rot=(math.pi / 2, 0, 0))); A(cyl("cover2", (-0.10, -0.125, 0.36), 0.075, 0.05, steel, rot=(math.pi / 2, 0, 0)))
    for a, x0 in ((24, 0.13), (-24, -0.09)):
        dx, dz = math.sin(math.radians(a)), math.cos(math.radians(a))
        for k in range(8): A(cyl("fin", (x0 + dx * (0.04 + k * 0.027), 0, 0.46 + dz * (0.03 + k * 0.027)), 0.082 - 0.002 * k, 0.012, eng, rot=(0, math.radians(a), 0), verts=32))
        A(cyl("head", (x0 + dx * 0.27, 0, 0.46 + dz * 0.26), 0.07, 0.05, chrome, rot=(0, math.radians(a), 0)))
    A(tube("exh1", [(0.24, -0.06, 0.62), (0.36, -0.12, 0.50), (0.26, -0.17, 0.26), (-0.15, -0.18, 0.22), (-0.40, -0.18, 0.24)], 0.024, chrome)); A(rod("muffler", (-0.36, -0.18, 0.238), (-0.92, -0.18, 0.30), 0.045, chrome, 32))
    if rider: P += ride(name)
    o = join(P, name)
    for Q, x in WH: wheel(Q, "whl_m", R, [(x, 0, R)], o)
    return o

def ride(name):
    """rider: helmet with visor, leather jacket, jeans, gloves, boots, lofted limbs in riding pose"""
    P = []; A = P.append; jac = M("jacket", (0.060, 0.036, 0.026), 0.56, bump=0.25, bscale=140); jean = M("jeans", (0.035, 0.055, 0.11), 0.9, bump=0.3, bscale=40, sheen=0.3)
    
    if "folds" not in jac: folds(jac, 16, .010, (1, 1, .6)); jac["folds"] = 1; folds(jean, 18, .008, (1, 1, .6))
    glo = M("glove", (0.02, 0.018, 0.017), 0.5, bump=0.3, bscale=90); boot = M("boot", (0.03, 0.02, 0.014), 0.4, bump=0.2, bscale=60, coat=0.2); hel = M(name + "_helmet", (0.80, 0.78, 0.74), 0.18, coat=1.0); vis = M("visor", (0.01, 0.012, 0.016), 0.05, coat=1.0)
    A(loft("torso", [(-0.30, 0, 0.86), (-0.31, 0, 0.98), (-0.27, 0, 1.13), (-0.20, 0, 1.29), (-0.145, 0, 1.40), (-0.105, 0, 1.46)], [(0.150, 0.118), (0.165, 0.122), (0.182, 0.128), (0.200, 0.130), (0.172, 0.105), (0.078, 0.07)], jac, 72, 22, .045, (9, 17)))
    A(torus("collar", (-0.095, 0, 1.475), 0.07, 0.024, jac, rot=(0, math.radians(18), 0)))
    zp = M("zip", (.55, .55, .56), .3, metal=1.0); A(tube("zip", [(-.172, 0, .93), (-.170, 0, 1.0), (-.136, 0, 1.13), (-.064, 0, 1.29), (-.034, 0, 1.40), (-.032, 0, 1.45)], .0045, zp))
    A(loft("hem", [(-.302, 0, .865), (-.304, 0, .885), (-.309, 0, .93), (-.309, 0, .945)], [(.158, .123), (.170, .134), (.174, .137), (.168, .130)], jac, 32, 5))
    for s in (-1, 1):
        A(loft("cuff", [(.205, s * .371, 1.097), (.215, s * .372, 1.0965), (.240, s * .3745, 1.095), (.250, s * .3755, 1.0945)], [.036, .045, .045, .036], jac, 20, 4)); A(loft("epaul", [(-.150, s * .085, 1.452), (-.150, s * .14, 1.437), (-.145, s * .195, 1.405)], [(.012, .008), (.022, .010), (.018, .008)], jac, 12, 5))
        A(loft("arm", [(-0.17, s * 0.15, 1.36), (-0.12, s * 0.225, 1.33), (0.0, s * 0.31, 1.18), (0.05, s * 0.345, 1.12), (0.16, s * 0.365, 1.10), (0.245, s * 0.375, 1.095)], [(0.066, 0.072), (0.072, 0.074), (0.062, 0.062), (0.060, 0.060), (0.050, 0.051), (0.038, 0.040)], jac, 44, 18, .085, (9, 30)))
        A(sphere("hand", (0.275, s * 0.375, 1.092), 0.05, glo, (0.95, 1.05, 0.8))); 
        for k in range(4): A(loft("fing", [(0.29, s * (0.345 + k * 0.02), 1.115), (0.315, s * (0.345 + k * 0.02), 1.10), (0.312, s * (0.345 + k * 0.02), 1.07), (0.288, s * (0.345 + k * 0.02), 1.06)], [0.011, 0.012, 0.011, 0.009], glo, 10, 4))
        A(loft("leg", [(-0.31, s * 0.08, 0.90), (-0.20, s * 0.15, 0.885), (0.0, s * 0.215, 0.83), (0.10, s * 0.225, 0.785), (0.085, s * 0.22, 0.70), (0.02, s * 0.215, 0.55), (-0.035, s * 0.21, 0.42)], [(0.10, 0.10), (0.095, 0.10), (0.080, 0.084), (0.072, 0.074), (0.066, 0.068), (0.064, 0.066), (0.060, 0.063)], jean, 44, 16, .075, (9, 24)))
        A(loft("bootl", [(-0.028, s * 0.21, 0.47), (-0.04, s * 0.21, 0.40), (-0.045, s * 0.21, 0.355)], [0.062, 0.058, 0.055], boot, 18, 5)); A(loft("boot", [(-0.115, s * 0.21, 0.365), (-0.06, s * 0.21, 0.375), (0.04, s * 0.212, 0.36), (0.13, s * 0.215, 0.35), (0.165, s * 0.215, 0.345)], [(0.03, 0.025), (0.046, 0.045), (0.048, 0.04), (0.046, 0.032), (0.02, 0.015)], boot, 18, 6))
    H = Vector((-0.045, 0, 1.600))
    def shell(az, el, r=.142):
        """full-face helmet surface: rounder at the back, chin bar pushed forward below the eye port"""
        fw = max(0.0, math.cos(az)); k = 1 + .20 * fw ** 1.5 * math.exp(-((math.degrees(el) + 38) / 20) ** 2) + .05 * fw * math.exp(-((math.degrees(el) - 5) / 30) ** 2) + .07 * max(0, -math.cos(az)) * math.cos(el)
        return H + Vector((r * k * math.cos(az) * math.cos(el), .93 * r * (1 + .03 * fw) * math.sin(az) * math.cos(el), r * 1.05 * math.sin(el)))
    def patch(nm, a0, a1, e0, e1, r, m, na=48, ne=24):
        V, F = [], []
        for i in range(na + 1):
            for j in range(ne + 1): V.append(shell(math.radians(a0 + (a1 - a0) * i / na), math.radians(e0 + (e1 - e0) * j / ne), r))
        for i in range(na):
            for j in range(ne): F.append((i*(ne+1)+j, (i+1)*(ne+1)+j, (i+1)*(ne+1)+j+1, i*(ne+1)+j+1))
        return mesh(nm, V, F, [m], sm=True)
    A(patch("helmet", -180, 180, -62, 90, .142, hel, 72, 40)); stripe = M(name + "_stripe", (.45, .03, .02), .2, coat=1.0)
    A(patch("stripe", -7, 7, 34, 89, .1428, stripe, 6, 20)); A(patch("stripe", 173, 187, -40, 89, .1428, stripe, 6, 30)); A(patch("port", -80, 80, -17, 29, .1428, M("rubber", (0.012, 0.012, 0.013), .75), 40, 12)); A(patch("visor", -75, 75, -14, 26, .1448, vis, 40, 14))
    for sd in (-1, 1): A(cyl("pivot", H + Vector((.012, sd * .137, .008)), .022, .012, M("rubber", (0.012, 0.012, 0.013), .75), rot=(math.pi / 2, 0, 0)))
    A(patch("vent", -14, 14, -47, -40, .1435, M("rubber", (0.012, 0.012, 0.013), .75), 12, 4)); A(torus("roll", H + Vector((0, 0, -.128)), .078, .02, M("rubber", (0.012, 0.012, 0.013), .75)))
    A(loft("neck", [(-.10, 0, 1.43), (-.075, 0, 1.49), (-.05, 0, 1.53)], [(.075, .07), (.066, .062), (.06, .06)], jac, 20, 5))
    return P

# ------------------------------------------------------------------ car (faces +X, 4.4 m)
def car(name, col=(0.08, 0.10, 0.14), taxi=False, lights=60, tail=10, toy=False, eyes=1.0):
    P = []; A = P.append; paint = M(name + "_paint", col, 0.2, metal=0.0 if toy or taxi else 0.35, coat=1.0); gl = M("carglass", (0.008, 0.010, 0.013), 0.04, coat=1.0)
    rub = M("rubber", (0.012, 0.012, 0.013), 0.75, bump=0.2, bscale=60); rimm = M("rimm", (0.55, 0.56, 0.58), 0.25, metal=1.0); blk = M("trim", (0.012, 0.012, 0.014), 0.45); chrome = M("chrome", (0.75, 0.76, 0.78), 0.12, metal=1.0)
    # lower body: rounded sections along x.  station: x, half width, bottom z, belt z
    S = [(-2.20, 0.62, 0.44, 0.74), (-2.16, 0.76, 0.34, 0.88), (-2.02, 0.85, 0.27, 0.955), (-1.55, 0.895, 0.22, 0.985), (-0.8, 0.905, 0.20, 0.965), (0.0, 0.905, 0.20, 0.945), (0.75, 0.90, 0.20, 0.925), (1.25, 0.89, 0.21, 0.86), (1.75, 0.86, 0.23, 0.775), (2.05, 0.80, 0.28, 0.69), (2.18, 0.70, 0.36, 0.61), (2.22, 0.56, 0.42, 0.55)]
    xs = np.array([s[0] for s in S]); X = np.concatenate([np.linspace(-2.2, -2.0, 7)[:-1], np.linspace(-2.0, 2.0, 33), np.linspace(2.0, 2.22, 8)[1:]]); n = 36; V, F = [], []
    from numpy import interp
    for x in X:
        w, zb, zt = (interp(x, xs, [s[j] for s in S]) for j in (1, 2, 3)); cz, hz = (zb + zt) / 2, (zt - zb) / 2
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); e = 0.42; y = w * math.copysign(abs(c) ** e, c); z = cz + hz * math.copysign(abs(s) ** e, s)
            y *= 1 - 0.05 * max(0, (z - cz) / hz) ** 2 + 0.012 * math.exp(-((z - (cz + hz * .35)) / .05) ** 2); V.append((x, y, z))
    for i in range(len(X) - 1):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    F.append(tuple(range(n))); F.append(tuple((len(X)-1)*n+k for k in range(n))[::-1]); b = mesh("body", V, F, [paint], sm=True); A(b)
    # greenhouse: glass block with a painted roof, painted pillars
    G = [(-1.72, 0.70, 0.97, 0.985), (-1.45, 0.70, 0.97, 1.12), (-1.02, 0.665, 0.96, 1.36), (-0.75, 0.655, 0.955, 1.425), (-0.25, 0.65, 0.95, 1.45), (0.18, 0.645, 0.945, 1.425), (0.52, 0.65, 0.94, 1.30), (0.90, 0.67, 0.925, 1.08), (1.22, 0.69, 0.88, 0.90)]
    V, F, MI = [], [], []; m = 11
    for x, wt, zb, zt in G:
        wb = 0.80; V += [(x, -wb, zb - 0.03), (x, -(wb * .45 + wt * .55), zb + (zt - zb) * .55), (x, -wt * .985, zb + (zt - zb) * .88), (x, -wt * .90, zb + (zt - zb) * .985), (x, -wt * .5, zt + .004), (x, 0, zt + .008), (x, wt * .5, zt + .004), (x, wt * .90, zb + (zt - zb) * .985), (x, wt * .985, zb + (zt - zb) * .88), (x, (wb * .45 + wt * .55), zb + (zt - zb) * .55), (x, wb, zb - 0.03)]
    for i in range(len(G) - 1):
        for j in range(m - 1):
            F.append((i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1)); roof = 2 <= i <= 4 and 2 <= j <= 7; MI.append(0 if roof else 1)
    g = mesh("cabin", V, F, [paint, gl], MI, sm=True); A(g)
    for s in (-1, 1):
        A(tube("apillar", [(1.12, s * 0.735, 0.935), (0.55, s * 0.665, 1.285), (0.18, s * 0.625, 1.415)], 0.026, paint)); A(tube("cpillar", [(-1.55, s * 0.735, 1.0), (-1.05, s * 0.655, 1.34), (-0.75, s * 0.63, 1.41)], 0.05, paint)); A(tube("rail", [(0.18, s * 0.625, 1.415), (-0.25, s * 0.63, 1.437), (-0.75, s * 0.63, 1.41)], 0.026, paint)); A(rod("bpillar", (-0.28, s * 0.795, 0.95), (-0.30, s * 0.635, 1.42), 0.03, blk))
        for x in (1.36, -1.33):
            A(cyl("arch", (x, s * 0.80, 0.335), 0.385, 0.225, blk, rot=(math.pi / 2, 0, 0), verts=48)); pass
        A(sphere("wing", (0.78, s * 0.98, 1.0), 0.10, paint, (0.6, 1.0, 0.72))); 
        for x in (0.62, -0.27, -1.10): A(box("seam", (x, s * 0.898, 0.62), (0.008, 0.02, 0.60), blk, 0))
        for x in (0.0, -0.86): A(box("handle", (x - 0.12, s * 0.915, 0.80), (0.17, 0.02, 0.026), chrome, 0.006))
        hl = sphere("headl", (2.06, s * 0.60, 0.655), 0.115 * eyes, M(name + "_head", (1, 0.96, 0.9), 0.15, emit=(1.0, 0.92, 0.78), es=lights), (0.55, 1.25, 0.55)); A(hl)
        A(box("taill", (-2.13, s * 0.62, 0.80), (0.10, 0.30, 0.11), M(name + "_tail", (0.5, 0.01, 0.01), 0.3, emit=(1, 0.02, 0.01), es=tail), 0.02)); A(box("fog", (2.13, s * 0.55, 0.40), (0.08, 0.20, 0.07), blk, 0.02))
    A(box("grille", (2.185, 0, 0.55), (0.06, 0.72, 0.13), blk, 0.02)); A(box("lowgr", (2.17, 0, 0.36), (0.08, 0.80, 0.10), blk, 0.02)); A(box("plate", (-2.21, 0, 0.62), (0.02, 0.32, 0.15), M("plate", (0.7, 0.7, 0.68), 0.5), 0.004)); A(box("sill", (0.0, 0, 0.215), (2.2, 1.78, 0.06), blk, 0.02))
    if taxi:
        A(box("sign", (-0.25, 0, 1.52), (0.16, 0.52, 0.13), M("taxisign", (1, 0.9, 0.6), 0.4, emit=(1, 0.82, 0.45), es=5), 0.03))
        for s in (-1, 1):
            for k in range(22): A(box("chk", (1.05 - k * 0.1, s * 0.911, 0.70 + 0.028 * (k % 2)), (0.1, 0.016, 0.028), blk, 0))
    o = join(P, name); Q = [cyl("tyre", (0, 0, 0), 0.325, 0.21, rub, rot=(math.pi / 2, 0, 0), verts=48), cyl("rim", (0, 0, 0), 0.215, 0.222, rimm, rot=(math.pi / 2, 0, 0), verts=40), cyl("rimin", (0, 0, 0), 0.17, 0.226, blk, rot=(math.pi / 2, 0, 0), verts=40)]
    for k in range(5): a = 2 * math.pi * k / 5; Q += [rod("sp", (0, sy * 0.113, 0), (0.19 * math.cos(a), sy * 0.113, 0.19 * math.sin(a)), 0.022, rimm, 8) for sy in (-1, 1)]
    wheel(Q, "whl_c", .325, [(x, sy * .83, .325) for x in (1.36, -1.33) for sy in (-1, 1)], o); return o

# ------------------------------------------------------------------ the crossing
def asphalt():
    m = mat("asphalt", (0.018, 0.019, 0.022), 0.3, spec=0.6); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.35; n1.inputs["Detail"].default_value = 5; n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 55; n2.inputs["Detail"].default_value = 3
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.42; r.inputs["From Max"].default_value = 0.62; r.inputs["To Min"].default_value = 0.07; r.inputs["To Max"].default_value = 0.34
    nt.links.new(tc.outputs["Object"], n1.inputs[0]); nt.links.new(tc.outputs["Object"], n2.inputs[0]); nt.links.new(n1.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(n2.outputs["Fac"], mu.inputs[0]); nt.links.new(r.outputs[0], mu.inputs[1]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(mu.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m

def shop_mat(name, tint, es, off):
    m = mat(name, (.05, .05, .05), .25, emit=tint, es=es, coat=.6); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (off, off * .7, 0)
    ge = nt.nodes.new("ShaderNodeSeparateXYZ"); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ge.inputs[0]); nt.links.new(ge.outputs[0], ad.inputs[0]); nt.links.new(ge.outputs[1], ad.inputs[1]); nt.links.new(ad.outputs[0], cb.inputs[0]); nt.links.new(ge.outputs[2], cb.inputs[1])
    # goods on shelves, softly lit from above, as seen through glass at night: smooth cells of different height + shelf shadows
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "SMOOTH_F1"; vo.inputs["Scale"].default_value = 2.3; vo.inputs["Smoothness"].default_value = .35; vo.inputs["Randomness"].default_value = .9; nt.links.new(cb.outputs[0], vo.inputs["Vector"]); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .55; no.inputs["Detail"].default_value = 1; nt.links.new(cb.outputs[0], no.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .55; nt.links.new(vo.outputs["Color"], hs.inputs["Color"]); lo = nt.nodes.new("ShaderNodeMapRange"); lo.inputs["From Min"].default_value = .8; lo.inputs["From Max"].default_value = 2.5; lo.inputs["To Min"].default_value = .9; lo.inputs["To Max"].default_value = .08; nt.links.new(ge.outputs[2], lo.inputs[0])
    br = nt.nodes.new("ShaderNodeMix"); br.data_type = "RGBA"; br.inputs["B"].default_value = (.5, .5, .5, 1); br.inputs["A"].default_value = (1, .95, .88, 1); nt.links.new(lo.outputs[0], br.inputs["Factor"]); nt.links.new(hs.outputs[0], br.inputs["B"])
    gr = nt.nodes.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = .4; gr.inputs["From Max"].default_value = 3.0; gr.inputs["To Min"].default_value = .22; gr.inputs["To Max"].default_value = 1.0; nt.links.new(ge.outputs[2], gr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; mx.inputs["A"].default_value = (*tint, 1); nt.links.new(br.outputs["Result"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], b.inputs["Emission Color"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = es; nt.links.new(gr.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"]); return m

def neon(txt, loc, rz, size, col, es=9, vertical=False):
    cu = bpy.data.curves.new("neon", "FONT"); cu.body = "\n".join(txt) if vertical else txt; cu.size = size; cu.extrude = .015; cu.bevel_depth = .012; cu.align_x = "CENTER"; cu.space_line = .8
    o = link(bpy.data.objects.new("neon_" + txt, cu)); cu.materials.append(mat("neon_" + txt, col, .4, emit=col, es=es)); o.location = loc; o.rotation_euler = (math.pi / 2, 0, rz); return o

def building(x, y, w, d, h, face, seed, col, shop=True):
    """box with real window quads (frames recessed) on the street faces; face = list of ('x'|'y', sign)"""
    rg = random.Random(seed); wall = mat("wall%d" % seed, col, 0.8, bump=0.25, bscale=9); box("bld%d" % seed, (x, y, h / 2), (w, d, h), wall, 0.05)
    stone = mat("stone%d" % seed, tuple(min(1, c * 1.7 + .02) for c in col), .75, bump=.2, bscale=20); T = [box("corn", (x, y, h + .1), (w + .7, d + .7, .5), stone, .06), box("corn2", (x, y, h - .5), (w + .3, d + .3, .16), stone, .03), box("band", (x, y, 3.85), (w + .36, d + .36, .42), stone, .04)]
    z = 7.45
    while z + 2 < h: T.append(box("sill", (x, y, z), (w + .16, d + .16, .10), stone, 0)); z += 3.1
    join(T, "trim%d" % seed)
    mats = [M("win_dark", (0.015, 0.02, 0.03), 0.08, coat=1), M("win_warm", (0.3, 0.2, 0.1), 0.4, emit=(1.0, 0.60, 0.26), es=2.6), M("win_warm2", (0.3, 0.2, 0.1), 0.4, emit=(1.0, 0.72, 0.42), es=1.3), M("win_cool", (0.2, 0.25, 0.3), 0.4, emit=(0.55, 0.75, 1.0), es=1.0), M("frame", (0.05, 0.048, 0.045), 0.6)]
    V, F, MI = [], [], []
    def quad(ax, sg, u0, u1, z0, z1, off, mi):
        b = len(V); p = (x + sg * (w / 2 + off)) if ax == "x" else (y + sg * (d / 2 + off))
        for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1)): V.append((p, u, z) if ax == "x" else (u, p, z))
        F.append((b, b + 1, b + 2, b + 3)); MI.append(mi)
    for ax, sg in face:
        L, c = (d, y) if ax == "x" else (w, x); n = max(2, int(L / 2.6)); st = L / n
        for i in range(n):
            u = c - L / 2 + (i + .5) * st; fl = 0
            z = 4.6
            while z + 2.2 < h:
                k = rg.random(); mi = 1 if k < .20 else 2 if k < .36 else 3 if k < .42 else 0
                quad(ax, sg, u - .62, u + .62, z - .08, z + 1.72, .012, 4); quad(ax, sg, u - .54, u - .03, z, z + 1.64, .02, mi); quad(ax, sg, u + .03, u + .54, z, z + 1.64, .02, mi); z += 3.1; fl += 1
        if shop:
            n2 = max(1, int(L / 5)); s2 = L / n2
            for i in range(n2):
                u = c - L / 2 + (i + .5) * s2; tint = rg.choice([(1.0, .70, .40), (1.0, .82, .60), (.65, .85, 1.0), (1.0, .55, .35)]); sm_ = shop_mat(f"shop{seed}_{ax}{sg}{i}", tint, rg.uniform(.7, 1.25), rg.random() * 50); mats.append(sm_)
                quad(ax, sg, u - s2 * .43, u + s2 * .43, .45, 3.2, .012, 4)
                for k in range(3): a = u - s2 * .41 + k * s2 * .275; quad(ax, sg, a, a + s2 * .26, .6, 3.05, .03, len(mats) - 1)
                aw = mat(f"awn{seed}_{ax}{sg}{i}", rg.choice([(.25, .03, .03), (.03, .10, .07), (.03, .05, .12), (.22, .13, .03)]), .8)
                q = box("awning", ((x + sg * (w / 2 + .55)), u, 3.35) if ax == "x" else (u, y + sg * (d / 2 + .55), 3.35), ((1.1, s2 * .9, .07) if ax == "x" else (s2 * .9, 1.1, .07)), aw, .01, rot=((0, sg * math.radians(20), 0) if ax == "x" else (-sg * math.radians(20), 0, 0)))
    mesh("wins%d" % seed, V, F, mats, MI)

def lamp(x, y, sx, sy, e=260):
    dk = M("pole", (0.02, 0.025, 0.024), 0.45, metal=0.6); rod("lpole", (x, y, 0), (x, y, 6.4), 0.07, dk); tube("larm", [(x, y, 6.3), (x + sx * .4, y + sy * .4, 6.75), (x + sx * 1.6, y + sy * 1.6, 6.85)], 0.04, dk)
    box("lhead", (x + sx * 1.8, y + sy * 1.8, 6.84), (.62, .30, .10), dk, .03); box("lbulb", (x + sx * 1.8, y + sy * 1.8, 6.775), (.46, .2, .03), M("sodium", (1, .7, .4), .4, emit=(1.0, .62, .28), es=45), .01)
    L = xrb.spot((x + sx * 1.8, y + sy * 1.8, 6.7), (0, 0, 0), e, (1.0, .62, .30), 125, .7, .2)

def signal(loc, rz=0.0, name="sig", sc=1.0):
    """three-lens signal head facing -Y; returns its 3 emissive materials (red, amber, green)"""
    hs = M("sigbox", (0.02, 0.02, 0.018), .5); P = []; x, y, z = 0, 0, 0; ms = []
    P.append(box("sighead", (0, 0, 0), (.42, .26, 1.18), hs, .04)); P.append(box("sigback", (0, .10, 0), (.66, .03, 1.44), hs, .03))
    root = empty(name + "_root", (0, 0, 0))
    for k, (c, zz) in enumerate((((1, .008, .004), .37), ((1, .45, .03), 0), ((.01, 1, .32), -.37))):
        m = mat(f"{name}_l{k}", tuple(.006 * q for q in c), .3, emit=c, es=.004); ms.append(m); l = sphere(f"{name}_lens{k}", (0, -.125, zz), .15, m, (1, .32, 1)); P.append(l)
        V, F = [], []; n = 20
        for i in range(n + 1):
            a = math.radians(-25 + 230 * i / n); V += [(.175 * math.cos(a), -.12, zz + .175 * math.sin(a)), (.175 * math.cos(a), -.36, zz + .175 * math.sin(a) - .015)]
        for i in range(n): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
        v = mesh("visorL", V, F, [hs], sm=True); v.modifiers.new("t", "SOLIDIFY").thickness = .008; P.append(v)
    for o in P: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (sc,) * 3; return ms

def key_es(m, keys):
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in keys: s.default_value = v; s.keyframe_insert("default_value", frame=f)

def crossing_set(parked=True, far=True):
    """ego road along +Y (x -5..5), cross street along X (y 9..21). Metres."""
    xrb.world((0.030, 0.055, 0.115), 0.9); wt = bpy.context.scene.world.node_tree; tc = wt.nodes.new("ShaderNodeTexCoord"); sx_ = wt.nodes.new("ShaderNodeSeparateXYZ"); rp = wt.nodes.new("ShaderNodeValToRGB"); wt.links.new(tc.outputs["Generated"], sx_.inputs[0]); wt.links.new(sx_.outputs[2], rp.inputs[0]); wt.links.new(rp.outputs[0], wt.nodes["Background"].inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.13, .085, .085, 1); e[1].position = .75; e[1].color = (.010, .020, .055, 1); q = e.new(.14); q.color = (.075, .075, .115, 1); q = e.new(.34); q.color = (.026, .048, .105, 1)
    a = asphalt(); g = box("ground", (0, 40, -.05), (220, 240, .1), a, 0)
    ln = M("roadpaint", (.62, .62, .58), .55, bump=.3, bscale=30); yl = M("roadyellow", (.34, .19, .02), .55, bump=.3, bscale=30)
    P = []
    for y0 in (6.0, 21.6):
        for k in range(10): P.append(box("zebra", (-4.6 + k * 1.02, y0 + 1.2, .004), (.52, 2.4, .008), ln, 0))
    P.append(box("stop", (2.4, 5.0, .004), (4.8, .45, .008), ln, 0))
    for x0 in (-7.2, 7.2):
        for k in range(11): P.append(box("zebra", (x0, 9.7 + k * 1.02, .004), (2.4, .52, .008), ln, 0))
    for k in range(30):
        for s in (-.12, .12): P.append(box("yl", (s, 27 + k * 6, .004), (.11, 6.0, .008), yl, 0)); P.append(box("yl", (s, -20 + k * .8, .004), (.11, .8, .008), yl, 0)) if k < 30 and -20 + k * .8 < 4 else None
    for sx in (-1, 1):
        for k in range(8):
            for s in (-.12, .12): P.append(box("yl2", (sx * (11 + k * 6), 15 + s, .004), (6, .11, .008), yl, 0))
    join(P, "paint")
    sw = mat("sidewalk", (.16, .155, .15), .5, bump=.3, bscale=14); 
    for sx in (-1, 1):
        for y0, y1 in ((-30, 8.6), (21.4, 160)): box("walk", (sx * 30.2, (y0 + y1) / 2, .07), (50, y1 - y0, .16), sw, .04)
    cols = [(.16, .085, .06), (.13, .12, .11), (.19, .15, .11), (.09, .09, .10), (.17, .10, .07), (.12, .13, .14)]
    k = 0
    for sx in (-1, 1):
        y = 25.5
        for w, h in ((15, 17), (12, 24), (17, 15), (14, 29), (20, 19), (20, 33)):
            building(sx * 17.6, y + w / 2, 16, w, h, [("x", -sx)] + ([("y", -1)] if y < 26 else []), k, cols[k % 6]); y += w + .4; k += 1
    for sx in (-1, 1): building(sx * 40, 34, 26, 17, 21, [("y", -1)], 20 + (sx > 0), cols[(k + sx) % 6])
    for sx in (-1, 1):
        for q, (w, h) in enumerate(((22, 26), (24, 17), (30, 31))): building(sx * (66 + q * 26), 34, w, 17, h, [("y", -1)], 40 + q * 2 + (sx > 0), cols[(q + 2) % 6])
        building(sx * 190, 15, 10, 60, 40, [("x", -sx)], 50 + (sx > 0), (.10, .11, .13), shop=False)
        for q in range(3): lamp(sx * (28 + q * 17), 22.6, 0, -1, 160)
    if far: building(0, 185, 60, 10, 46, [("y", -1)], 30, (.10, .11, .13), shop=False)
    for sx, y in ((-1, 24.2), (1, 24.2), (-1, 46), (1, 40), (-1, 70), (1, 64), (1, 92), (-1, 98)): lamp(sx * 6.4, y, -sx * 1.0, 0)
    lamp(6.4, 6.6, -1, 0, 200); lamp(-15, 22.6, 0, -1, 220); lamp(16, 22.6, 0, -1, 220)
    # signal on a mast arm over the far side
    dk = M("pole", (0.02, 0.025, 0.024), 0.45, metal=0.6); rod("mast", (6.0, 22.4, 0), (6.0, 22.4, 6.2), .11, dk); tube("arm", [(6.0, 22.4, 5.9), (3.0, 22.4, 6.15), (-.6, 22.4, 6.25)], .06, dk)
    sig = signal((0.45 + 1.9, 22.2, 5.25), sc=1.75); signal((5.75, 22.15, 3.1), name="sig2")
    neon("HOTEL", (-9.2, 25.2, 14.2), 0, 1.5, (1.0, .10, .16), 8, True); neon("BAR", (9.0, 25.2, 6.2), 0, 1.1, (.10, .75, 1.0), 8); neon("OPEN 24H", (-13.4, 25.2, 4.35), 0, .8, (1.0, .45, .10), 7); neon("CAFE", (13.5, 25.2, 4.35), 0, .8, (1.0, .75, .30), 6)
    glow = xrb.point((0.45 + 1.9, 18.8, 2.6), 0, (1, .05, .02), .5, "sigglow")
    xrb.area((0, 24, 9), (math.radians(-52), 0, 0), 420, (1.0, .68, .40), 7, name="crossrim")   # street glow that rims whoever crosses
    if parked:
        c1 = car("pk_a", (.05, .07, .11), lights=.6, tail=.5); c1.location = (4.0, 33, 0); c1.rotation_euler = (0, 0, math.pi / 2)
        c2 = car("pk_b", (.20, .20, .21), lights=.6, tail=.5); c2.location = (4.0, 39.5, 0); c2.rotation_euler = (0, 0, math.pi / 2)
        inst(c1, "pk_c", (-4.0, 35, 0), -math.pi / 2); inst(c2, "pk_d", (-4.0, 42, 0), -math.pi / 2); inst(c1, "pk_e", (4.0, 47, 0), math.pi / 2); inst(c2, "pk_f", (-4.0, 52, 0), -math.pi / 2)
        # traffic waiting far down the road: tail/head light pairs
        q = car("wait", (.10, .02, .02), lights=30, tail=10); q.location = (-1.9, 62, 0); q.rotation_euler = (0, 0, -math.pi / 2); inst(q, "wait2", (-1.9, 84, 0), -math.pi / 2); inst(q, "wait3", (1.9, 75, 0), math.pi / 2)
    return sig, glow

def cockpit(cx=-0.0):
    """what the driver sees of the car: dash, wheel rim, pillars, mirror, wiper, drops on the glass. Camera at (cx, 0, 1.22)."""
    before = set(bpy.data.objects); dash = M("dash", (.012, .012, .013), .62, bump=.25, bscale=420); trim = M("dashtrim", (.03, .03, .033), .35)
    loft("dashtop", [(-1.0, .62, .86), (-.45, .60, .90), (cx, .56, .945), (cx + .5, .60, .90), (1.2, .64, .87)], [(.20, .07), (.21, .09), (.20, .105), (.21, .08), (.20, .07)], dash, 28, 8)
    box("dashlow", (0.1, .72, .74), (2.6, .5, .22), dash, .06)
    w = torus("wheel", (cx, .40, .925), .185, .018, M("wheelm", (.018, .017, .017), .42, bump=.2, bscale=500, coat=.15), rot=(math.radians(66), 0, 0), seg=96, ms=20); rod("spokeL", (cx - .16, .405, .915), (cx - .04, .42, .91), .013, trim); rod("spokeR", (cx + .16, .405, .915), (cx + .04, .42, .91), .013, trim); sphere("boss", (cx, .425, .905), .06, trim, (1.1, .5, .8))
    glow = mat("cluster", (.02, .03, .04), .4, emit=(.35, .75, 1.0), es=1.4); 
    for s in (-1, 1): torus("dial", (cx + s * .075, .515, .945), .036, .0022, glow, rot=(math.radians(72), 0, 0))
    pil = M("pillar", (.028, .027, .027), .8, sheen=.3); loft("Apillar", [(cx - .74, .92, .90), (cx - .60, .62, 1.28), (cx - .50, .36, 1.56)], [(.055, .045)] * 3, pil, 18, 8)
    box("header", (cx + .2, .30, 1.86), (2.0, .34, .07), pil, .03); 
    rub = M("rubber", (0.012, 0.012, 0.013), 0.75, bump=0.2, bscale=60)
    for a, b, h in (((-.62, .93, .905), (-.02, .905, .955), (-.36, .955, .86)), ((.04, .925, .905), (.62, .90, .955), (.32, .955, .86))): rod("blade", a, b, .0055, rub); mid = (Vector(a) + Vector(b)) / 2; tube("warm", [h, (Vector(h) + mid) / 2 + Vector((0, -.01, .012)), mid + Vector((0, 0, .007))], .0055, trim)
    hood = M("hoodp", (.012, .016, .024), .16, coat=1.0); hd = loft("hood", [(0, 1.02, .845), (0, 1.35, .865), (0, 1.75, .84), (0, 2.05, .74)], [(.035, .80), (.04, .79), (.05, .74), (.03, .62)], hood, 48, 8)
    cr = bpy.data.objects.get("crossrim")          # the street-glow panel must not show up as a white rectangle on the bonnet
    if cr: cl_ = bpy.data.collections.new("no_rim"); cl_.objects.link(hd); cl_.collection_objects[0].light_linking.link_state = "EXCLUDE"; cr.light_linking.receiver_collection = cl_
    # mirror on its stalk + the padded top edge of the windscreen: this is a car, seen from the driver's seat
    box("mirrorb", (.075, .42, 1.632), (.190, .032, .060), dash, .016, rot=(math.radians(-14), 0, math.radians(8))); mg = box("mirrorg", (.072, .4025, 1.628), (.174, .003, .045), M("mirg", (.55, .60, .66), .03, metal=1.0), .002, rot=(math.radians(-14), 0, math.radians(8))); rod("stalk", (.08, .44, 1.65), (.08, .47, 1.74), .008, trim)
    loft("lip", [(-.7, .47, 1.735), (0, .50, 1.752), (.7, .47, 1.735)], [(.05, .032)] * 3, pil_ := M("pillar", (.028, .027, .027), .8, sheen=.3), 20, 8)
    a1 = xrb.area((cx, .15, 1.50), (math.radians(28), 0, 0), 1.6, (.45, .65, 1.0), .5, name="fill_in"); a1.visible_camera = False; xrb.point((cx, .50, .905), .35, (.35, .75, 1.0), .03, "dialglow"); xrb.point((cx + .45, .42, .80), .12, (1.0, .55, .25), .05, "console")
    for o in set(bpy.data.objects) - before:
        if not o.parent: o.location.x += EX
    return w

def kf(o, f, **k):
    for a, v in k.items(): setattr(o, a, v); o.keyframe_insert(a, frame=f)

def hand(t, s=1.0):
    """tiny breathing drift of a seated person, smooth"""
    return Vector((.006 * math.sin(t * 1.1 + .4), 0, .004 * math.sin(t * 1.7))) * s

def lightbeam(parent, loc, e, name="beam", col=(1.0, .9, .72), ang=42):
    L = xrb.spot((0, 0, 0), (math.radians(90 - 5), 0, math.radians(-90)), e, col, ang, 1.0, .05, name); L.parent = parent; L.location = loc; return L

def drive(o, n, fps, x0, v, t0, y, sx=1, z=0.0, keep=None):
    """constant speed crossing: position is linear in time by physics (linear keys on purpose)"""
    for f in range(0, n + 2):
        t = (f - 1) / fps; kf(o, f, location=(x0 + sx * v * (t - t0), y, z + .004 * math.sin(t * 23)), rotation_euler=(math.radians(.7) * math.sin(t * 2.1), 0, math.pi if sx < 0 else 0)); roll(o, f, v * (t - t0))

EX = 1.9                                     # the driver sits in the right-hand lane
def anim_k1(fps, n):
    """0.0-5.3 POV: red light; two cars and, in plain sight, a motorcycle cross; green; nobody there."""
    return _pov(fps, n, green=3.82, moto_t0=.55, cars=((1.55, 8.2, .0, -1), (2.95, 7.6, 2.2, -1)))

def _pov(fps, n, green, moto_t0, cars=(), moto_v=6.0, push=.045, echo=False):
    LR, LG = 1.5, 1.1; sig, glow = crossing_set(); cockpit()
    R, A_, G = sig; f = lambda t: 1 + t * fps
    key_es(R, [(1, LR), (f(green), LR), (f(green) + 2, .004)]); key_es(G, [(1, .004), (f(green), .004), (f(green) + 2, LG)]); key_es(A_, [(1, .004)])
    for k, seq in enumerate(([(1, LR), (f(green), LR), (f(green) + 2, .004)], [(1, .004)], [(1, .004), (f(green), .004), (f(green) + 2, LG)])): key_es(bpy.data.materials[f"sig2_l{k}"], seq)
    for t, e, c in ((0, 60, (1, .04, .02)), (green, 60, (1, .04, .02)), (green + .07, 60, (.05, 1, .45))): glow.data.energy = e; glow.data.keyframe_insert("energy", frame=f(t)); glow.data.color = c; glow.data.keyframe_insert("color", frame=f(t))
    mo = motorcycle(); lightbeam(mo, (.62, 0, .90), 900); drive(mo, n, fps, -6.3 + EX, moto_v, moto_t0, 13.4); mo.rotation_euler = (0, 0, 0)
    cs = [car("x_a", (.35, .36, .38), lights=70, tail=14), car("x_b", (.02, .06, .16), lights=70, tail=14)]
    for c, (tt, v, t0, sx) in zip(cs, cars): c.rotation_euler = (0, 0, math.pi); drive(c, n, fps, 8.2 + EX, v, t0, 17.6, sx=-1); lightbeam(c, (2.4, .55, .68), 500); lightbeam(c, (2.4, -.55, .68), 500)
    for s_ in (-1, 1): xrb.spot((EX + s_ * .62, 2.3, .66), (math.radians(88.5), 0, 0), 520 if echo else 230, (1.0, .93, .82), 62, .8, .06, "lowbeam")   # the driver's own headlights: the motorcycle is lit, not hidden
    tgt = empty("aim", (0.10 + EX, 16, 2.75)); cam = xrb.camera((EX, -.10, 1.30), tgt, lens=28, fstop=None); cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = 17; cam.data.dof.aperture_fstop = 9.0; cam.data.clip_start = .02
    for q in range(0, n + 2):
        t = (q - 1) / fps; u = t / ((n - 1) / fps); kf(cam, q, location=Vector((EX, -.10 + push * u, 1.30)) + hand(t)); x_ = -6.3 + moto_v * (t - moto_t0); g = ss(moto_t0 - 2.3, moto_t0 - .2, t) * (1 - ss(moto_t0 + 1.7, moto_t0 + 3.4, t)) if echo else 0
        kf(tgt, q, location=(0.10 + EX + .10 * math.sin(t * .8) + .16 * g * max(-4, min(4, x_)), 16, 2.75 - .10 * ease(u) - .55 * g))
    return dict(exposure=0.40, bounces=3)

def anim_hero(fps, n):
    """11.05-14.4: low by the kerb: the motorcycle comes toward us and passes, headlight on; the camera pans with it."""
    crossing_set(); mo = motorcycle(); lightbeam(mo, (.62, 0, .90), 700)
    x0, x1 = -16.0, .2
    for f in range(0, n + 2):
        u = (f - 1) / (n - 1); x = x0 + (x1 - x0) * u; kf(mo, f, location=(x, 13.4, .006 * math.sin(f * .55)), rotation_euler=(math.radians(1.1) * math.sin(f * .07), math.radians(.35) * math.sin(f * .31), 0)); roll(mo, f, x - x0)
    xrb.area((4.5, 8.5, 4.5), (math.radians(55), 0, math.radians(35)), 160, (.45, .65, 1.0), 3, name="moon"); xrb.area((-6, 20, 5), (math.radians(-60), 0, math.radians(-20)), 260, (1.0, .62, .32), 3, name="warmrim")
    tgt = empty("aim", (0, 0, 0)); cam = xrb.camera((5.0, 10.0, .62), tgt, lens=42, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, 0, 0)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .9
    for f in range(0, n + 2):
        u = (f - 1) / (n - 1); x = x0 + (x1 - x0) * u; kf(tgt, f, location=(x + .15, 13.4, 1.02 + .25 * (1 - u))); kf(fo, f, location=(x + .3, 13.2, 1.0)); kf(cam, f, location=(5.0 + .6 * u, 10.0 - .4 * u, .62 + .12 * u))
    return dict(exposure=0.45, bounces=4)

# ------------------------------------------------------------------ the study: 100 pairs of headlights
def _toy_heads(m, base):
    """per-instance headlight switch: emission = object colour red channel (keyable on each instance)"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = base
    nt.links.new(oi.outputs["Color"], sp.inputs[0]); nt.links.new(sp.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])

def _toy_paint(m, cols):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo"); r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    for i, c in enumerate(cols):
        e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(i / len(cols)); e.position = i / len(cols); e.color = (*c, 1)
    nt.links.new(oi.outputs["Random"], r.inputs[0])
    # a car that 'did not see it' goes dark as a whole: paint and its faint self-glow follow the same switch as the headlights
    sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .012; nt.links.new(sp.outputs[0], mr.inputs[0])
    mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs["Scale"]); nt.links.new(mx.outputs[0], b.inputs["Base Color"]); nt.links.new(mx.outputs[0], b.inputs["Emission Color"]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .55; nt.links.new(sp.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])

T7 = 17.70                                   # clip start on the film clock (seconds)
def anim_lot(fps, n):
    """17.7-29.0: one hundred little cars look at one motorcycle. 65 go dark. A taxi on the same spot: 31. Then both, side by side."""
    xrb.world((.0012, .002, .004), 1); fl = mat("floor", (.012, .014, .019), .16, spec=.6, bump=.04, bscale=3); box("floor", (0, 30, -.05), (900, 900, .1), fl, 0)
    c0 = car("toy", (.2, .2, .2), lights=1, tail=.6, toy=True, eyes=1.9); _toy_heads(bpy.data.materials["toy_head"], 30)
    _toy_paint(bpy.data.materials["toy_paint"], [(.62, .60, .55), (.58, .58, .56)])
    cs = []; rg = random.Random(62)
    for r in range(10):
        for c in range(10): q = inst(c0, f"toy{r}_{c}", ((c - 4.5) * 2.36, 11.5 + r * 4.9, 0), -math.pi / 2); cs.append((r, c, q))
    c0.location = (0, -400, 0); order = cs[:]; rg.shuffle(order); off65 = {q.name for *_, q in order[:65]}; order2 = cs[:]; rg.shuffle(order2); off31 = {q.name for *_, q in order2[:31]}; assert len(cs) == 100 and len(off65) == 65 and len(off31) == 31
    F = lambda T: 1 + (T - T7) * fps
    for r, c, q in cs:
        d1 = 19.65 + rg.random() * .85; back = 21.95 + .3 * rg.random(); d2 = 23.30 + rg.random() * .75
        K = [(1, 1)]; 
        if q.name in off65: K += [(F(d1), 1), (F(d1) + 5, .0), (F(back), .0), (F(back) + 6, 1)]
        if q.name in off31: K += [(F(d2), 1), (F(d2) + 5, 0)]
        for f, v in K: q.color = (v, v, v, 1); q.keyframe_insert("color", frame=f)
    # one spot, one light: the motorcycle, then a taxi rolls onto the very same spot, then both side by side
    disc = cyl("disc", (0, 0, .10), 5.2, .20, mat("discm", (.05, .055, .065), .3, metal=.5), verts=128); ring = torus("ringl", (0, 0, .20), 5.12, .03, M("mint", MINT, .4, emit=MINT, es=5), seg=128, ms=8)
    mo = motorcycle("tmoto", paint=(.75, .42, .02)); bpy.data.materials['jacket'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .30, .10, 1); mo.scale = (1.72,) * 3; tx = car("taxi", (.75, .42, .02), taxi=True, lights=30, tail=4, toy=True); tx.scale = (.88,) * 3; lightbeam(mo, (.62, 0, .9), 500); lightbeam(tx, (2.4, 0, .7), 700)
    H0 = math.radians(180)                        # both face left, a little toward the camera
    for f in range(0, n + 2):
        T = T7 + (f - 1) / fps
        go = (max(0, T - 21.45)) ** 2 * 11 if T < 23.6 else 40; bk = 1 - ss(24.75, 26.2, T); d = Vector((math.cos(H0), math.sin(H0), 0))
        p = d * go if T < 24 else -d * (2.15 + 20 * bk) + Vector((0, 0, 0)); kf(mo, f, location=(p.x, p.y, .20), rotation_euler=(math.radians(.6) * math.sin(T * 2), 0, H0)); roll(mo, f, (go if T < 24 else -20 * bk) / 1.72)
        en = 1 - ss(21.55, 22.85, T); q_ = -d * 26 * en + d * 2.6 * ss(24.6, 25.8, T); kf(tx, f, location=(q_.x, q_.y, .20), rotation_euler=(0, 0, H0)); roll(tx, f, (26 * (1 - en) + 2.6 * ss(24.6, 25.8, T)) / .88)
    xrb.spot((0, -3.2, 13), (math.radians(13), 0, 0), 5200, (1.0, .90, .78), 52, .4, .4, "key"); xrb.area((-9, -8, 7), (math.radians(55), 0, math.radians(-48)), 420, (.5, .68, 1.0), 4, name="cool"); xrb.area((0, 78, 26), (math.radians(-60), 0, 0), 4200, (.42, .62, 1.0), 34, name="back"); xrb.area((0, 34, 30), (0, 0, 0), 900, (.50, .66, 1.0), 40, name="sky")
    tgt = empty("aim", (0, 0, 0)); cam = xrb.camera((0, 0, 0), tgt, lens=30, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, 0, 0)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .45
    A_, B_, C_ = ((-3.0, -9.2, 5.2), (0, 4.5, 1.0), (0, 2, 1.0)), ((.4, -19.0, 28.6), (0, 21.5, 0), (0, 19, .5)), ((0, -15.4, 4.0), (0, .4, 1.6), (0, 0, 1.4))
    for f in range(0, n + 2):
        T = T7 + (f - 1) / fps; u, w = ease((T - 17.2) / 4.4), ease((T - 23.9) / 5.1)
        for o, i in ((cam, 0), (tgt, 1), (fo, 2)): kf(o, f, location=Vector(A_[i]).lerp(Vector(B_[i]), u).lerp(Vector(C_[i]), w))
    return dict(exposure=0.35, bounces=4)

def path(cam, tgt, fo, K, T0, fps, n):
    """camera through key poses with C1 monotone splines (no stops between poses, no overshoot)"""
    ts = np.array([k[0] for k in K]); 
    def spl(Y):
        Y = np.array(Y, float); m = np.zeros_like(Y); h = np.diff(ts); d = np.diff(Y, axis=0) / h[:, None]
        for i in range(1, len(ts) - 1):
            for j in range(3): m[i, j] = 0 if d[i-1, j] * d[i, j] <= 0 else 2 * d[i-1, j] * d[i, j] / (d[i-1, j] + d[i, j])
        m[0] = d[0] * .45; m[-1] = d[-1] * .6
        def f(t):
            i = int(np.clip(np.searchsorted(ts, t, side="right") - 1, 0, len(h) - 1)); u = (t - ts[i]) / h[i]
            return (2*u**3-3*u**2+1)*Y[i] + (u**3-2*u**2+u)*h[i]*m[i] + (-2*u**3+3*u**2)*Y[i+1] + (u**3-u**2)*h[i]*m[i+1]
        return f
    a, b, c = (spl([k[i] for k in K]) for i in (1, 2, 3))
    for f in range(0, n + 2): t = T0 + (f - 1) / fps; kf(cam, f, location=Vector(a(t))); kf(tgt, f, location=Vector(b(t))); kf(fo, f, location=Vector(c(t)))

# ------------------------------------------------------------------ the filter
T11 = 32.95
def _props():
    cone_o = mat("coneo", (.75, .16, .02), .5); wh = mat("conew", (.75, .75, .72), .5); red = mat("hyd", (.45, .03, .02), .35, coat=.6); st = M("steel", (0.32, 0.33, 0.35), .32, metal=1.0); gr = mat("mailb", (.03, .08, .25), .35, coat=.6)
    def con(name, r1, r2, z0, z1, m): o = _bm(name, lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=40, radius1=r1, radius2=r2, depth=z1 - z0), (0, 0, (z0 + z1) / 2), (0, 0, 0), m); return o
    cone = join([box("cb", (0, 0, .05), (.9, .9, .10), cone_o, .03), con("c1", .34, .24, .1, .55, cone_o), con("c2", .24, .165, .55, .9, wh), con("c3", .165, .07, .9, 1.35, cone_o)], "cone")
    hyd = join([cyl("h0", (0, 0, .06), .34, .12, red), cyl("h1", (0, 0, .55), .24, 1.0, red), sphere("h2", (0, 0, 1.05), .27, red, (1, 1, .8)), cyl("h3", (0, 0, 1.30), .07, .12, st, verts=6), cyl("h4", (0, 0, .80), .10, .74, red, rot=(0, math.pi / 2, 0)), cyl("h5", (0, 0, .80), .115, .60, st, rot=(0, math.pi / 2, 0), verts=8), cyl("h6", (0, -.22, .72), .14, .20, st, rot=(math.pi / 2, 0, 0))], "hydrant")
    mail = join([box("m1", (0, 0, .75), (.75, .65, .95), gr, .04), cyl("m2", (0, 0, 1.22), .325, .75, gr, rot=(0, math.pi / 2, 0))] + [box("ml", (sx * .28, sy * .24, .14), (.09, .09, .3), gr, .01) for sx in (-1, 1) for sy in (-1, 1)] + [box("slot", (0, -.33, 1.12), (.5, .02, .05), st, .005)], "mailbox")
    return cone, hyd, mail

def anim_filter(fps, n):
    """32.95-39.35: everything the eye sends rolls toward the brain. Cars go through the Mint gate; what is not expected drops."""
    xrb.world((.004, .008, .016), 1); rd = mat("belt", (.022, .024, .028), .32, bump=.12, bscale=40, spec=.5); ed = M("mint", MINT, .4, emit=MINT, es=5)
    V = 5.2; GY = 15.0; HY0, HY1 = 8.4, 12.6; HW = 1.15           # belt speed, gate, trapdoor (centre lane)
    box("beltA", (0, (HY0 - 40) / 2, -.2), (10.6, HY0 + 40, .4), rd, .03); box("beltB", (0, (HY1 + 86) / 2, -.2), (10.6, 86 - HY1, .4), rd, .03)
    for s in (-1, 1): box("beltS", (s * (5.3 + HW) / 2, (HY0 + HY1) / 2, -.2), (5.3 - HW, HY1 - HY0, .4), rd, 0); box("edge", (s * 5.32, 2, .02), (.05, 84, .05), M("edgel", MINT, .4, emit=MINT, es=2.2), 0)
    ln = M("roadpaint", (.62, .62, .58), .55, bump=.3, bscale=30); dash = []
    for s in (-1, 1):
        for k in range(40): dash.append(box("dl", (s * 1.75, -94 + k * 3.4, .006), (.14, 1.7, .012), ln, 0))
    da = join(dash, "dashes")
    for f in range(0, n + 2): kf(da, f, location=(0, V * (f - 1) / fps, 0))
    # trapdoor leaves (hinged at the sides)
    leaves = []
    for s in (-1, 1): h = empty(f"hinge{s}", (s * HW, 0, 0)); lf = box("leaf", (-s * HW / 2, (HY0 + HY1) / 2, -.10), (HW - .02, HY1 - HY0 - .04, .16), rd, .01); lf.parent = h; e = box("leafedge", (-s * (HW - .03), (HY0 + HY1) / 2, -.0), (.03, HY1 - HY0 - .1, .02), ed, 0); e.parent = h; leaves.append((s, h))
    # gate
    fr = mat("gatem", (.05, .055, .065), .28, metal=.7); 
    for s in (-1, 1): box("post", (s * 5.7, GY, 2.6), (.55, .9, 5.4), fr, .08); box("tubeV", (s * 5.38, GY, 2.5), (.06, .10, 4.9), ed, .02)
    box("beam", (0, GY, 5.45), (12, .9, .6), fr, .08); box("tubeH", (0, GY, 5.10), (10.7, .10, .06), ed, .02); 
    for s in (-1, 1): xrb.area((s * 2.6, GY, 5.0), (0, 0, 0), 330, MINT, 1.2, "RECTANGLE", 4.8, "scanl").rotation_euler = (0, 0, math.pi / 2)
    # the brain at the end of the road
    root = cortex_brain((0, 53.5, 4.4), 108, (math.radians(-8), 0, math.radians(24))); bpy.context.view_layer.update()
    for o in root.children:                      # the road runs INTO the brain: open the cortex where the tunnel enters
        if o.type != "MESH": continue
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; dead = [f for f in bm.faces if math.hypot((c := mw @ f.calc_center_median()).x, c.z - .2) < 5.75]; bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(o.data); bm.free()
    mouth = torus("mouth", (0, 35.6, .2), 5.6, .10, ed, rot=(math.pi / 2, 0, 0), seg=128); tun = mat("tunnel", (.03, .05, .05), .45); hole = _bm("tunnelw", lambda b: bmesh.ops.create_cone(b, cap_ends=False, segments=96, radius1=5.55, radius2=5.55, depth=50), (0, 60.7, .2), (math.pi / 2, 0, 0), tun)
    for k in range(6): torus("tring", (0, 41 + k * 5.5, .2), 5.45, .05, ed, rot=(math.pi / 2, 0, 0), seg=96)
    xrb.point((0, 66, 2.5), 2600, (.55, 1.0, .88), 2.5, "tunlight")
    xrb.area((-14, 22, 20), (math.radians(55), 0, math.radians(-26)), 9500, (1.0, .82, .70), 5, name="brainkey"); xrb.area((12, 54, 13), (math.radians(-70), 0, math.radians(148)), 7000, MINT, 6, name="brainrim"); inner = xrb.point((0, 33.0, 3.2), 200, MINT, 1.0, "braing")
    # the iris: the road comes out of an eye
    im = mat("irisx", (.02, .10, .10), .45, coat=.4); nt = im.node_tree; bb = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx_.inputs[0]); at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sx_.outputs[1], at.inputs[0]); nt.links.new(sx_.outputs[0], at.inputs[1])
    ln_ = nt.nodes.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], ln_.inputs[0]); cb = nt.nodes.new("ShaderNodeCombineXYZ"); m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 30; nt.links.new(at.outputs[0], m1.inputs[0]); m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = .16; nt.links.new(ln_.outputs["Value"], m2.inputs[0]); nt.links.new(m1.outputs[0], cb.inputs[0]); nt.links.new(m2.outputs[0], cb.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 8; nz.inputs["Distortion"].default_value = .4; nt.links.new(cb.outputs[0], nz.inputs[0]); rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .36; rp.color_ramp.elements[0].color = (.004, .03, .04, 1); rp.color_ramp.elements[1].position = .68; rp.color_ramp.elements[1].color = (.55, .95, .80, 1); e_ = rp.color_ramp.elements.new(.5); e_.color = (.03, .30, .30, 1); nt.links.new(nz.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], bb.inputs["Base Color"]); nt.links.new(rp.outputs[0], bb.inputs["Emission Color"]); bb.inputs["Emission Strength"].default_value = .55
    Vv, Ff = [], []; N_ = 192; K_ = 14
    for i in range(N_):
        for j in range(K_ + 1): r_ = 5.9 + (12.5 - 5.9) * j / K_; a_ = 2 * math.pi * i / N_; Vv.append((r_ * math.cos(a_), r_ * math.sin(a_), -.9 * math.sin(math.pi * j / K_) + .05 * math.sin(a_ * 60)))
    for i in range(N_):
        for j in range(K_): i2 = (i + 1) % N_; Ff.append((i*(K_+1)+j, i2*(K_+1)+j, i2*(K_+1)+j+1, i*(K_+1)+j+1))
    iris = mesh("iris", Vv, Ff, [im], sm=True); iris.rotation_euler = (math.pi / 2, 0, 0); iris.location = (0, -12, 1.6); scl = torus("limbus", (0, -12, 1.6), 13.2, .9, mat("limb", (.01, .02, .022), .5), rot=(math.pi / 2, 0, 0), seg=128)
    # traffic: side lanes = expected cars; centre lane = everything else
    A = [car("f_a", (.05, .10, .22), lights=22, tail=12), car("f_b", (.30, .04, .03), lights=22, tail=12), car("f_c", (.34, .35, .37), lights=22, tail=12), car("f_d", (.75, .42, .02), taxi=True, lights=22, tail=12, toy=True)]; cone, hyd, mail = _props(); mo = motorcycle(rider=False); lightbeam(mo, (.62, 0, .9), 260)
    rg = random.Random(3); mv = []
    for s in (-1, 1):
        for k in range(13): mv.append((inst(A[(k * (2 if s > 0 else 3) + (s > 0)) % 4], f"flow{s}_{k}", (0, 0, 0), math.pi / 2), s * 3.5, 39.8 - k * 6.4 - (1.6 if s > 0 else 0)))
    for a in A: a.location = (0, -500, 0)
    kfr = lambda T: 1 + (T - T11) * fps
    for f in range(0, n + 2):
        t = (f - 1) / fps
        for o, x, y0 in mv: y = y0 + V * t; kf(o, f, location=(x, min(y, 84), 0 if y < 82 else -80)); roll(o, f, V * t)
        inner.data.energy = 160 + 900 * sum(math.exp(-((y0 + V * t - 35.5) / 1.6) ** 2) for _, _, y0 in mv); inner.data.keyframe_insert("energy", frame=f)
    # what drops, and when it reaches the middle of the doors (film clock)
    mail.location = (0, -500, 0); D = [(cone, 37.88, .0), (hyd, 38.32, 1.0), (mo, 38.78, 0)]; yc = (HY0 + HY1) / 2; opens = [d[1] for d in D]
    for i, (o, Td, ph) in enumerate(D):
        rz = math.pi / 2 if o is mo else 0
        for f in range(0, n + 2):
            T = T11 + (f - 1) / fps; dt = T - Td; y = yc + V * min(dt, 0) + (V * .55 * max(dt, 0) if dt > 0 else 0); fall = max(0, dt - .02); z = -.5 * 9.8 * fall ** 2
            if o is mo: roll(o, f, V * (T - T11))
            y = min(y, HY1 - (1.0 if o is mo else .5)); kf(o, f, location=((-.5 if o is cone else .5 if o is hyd else 0), y, max(z, -40)), rotation_euler=((-.9 if o is mo else -1.6) * fall * (1 + ph), .5 * ph * fall, rz) if o is not mo else (0, 1.0 * fall, rz))
    for f in range(0, n + 2):
        T = T11 + (f - 1) / fps; op = max(ss(q - .16, q + .04, T) * (1 - ss(q + (.48 if q < 38 else 2), q + (.72 if q < 38 else 3), T)) for q in opens)
        for s, h in leaves: kf(h, f, rotation_euler=(0, -s * math.radians(88) * op, 0))
    xrb.area((0, -8, 12), (math.radians(28), 0, 0), 1500, (.62, .74, 1.0), 6, name="front"); xrb.point((0, yc, -3), 90, (1.0, .35, .10), .8, "pit")
    tgt = empty("aim", (0, 0, 0)); cam = xrb.camera((0, 0, 0), tgt, lens=28, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, 0, 0)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .5
    A_, B_, C_ = ((.2, -37.5, 3.4), (0, 4, 3.0), (0, -12, 1)), ((1.3, -6.4, 6.4), (0, 13.6, 2.9), (0, 10.5, 0)), ((.7, -2.2, 7.3), (0, 14, 4.2), (0, 10.5, 0))
    for f in range(0, n + 2):
        T = T11 + (f - 1) / fps; u, w = ease((T - 31.6) / 6.0), ease((T - 34.8) / 6.6)
        for o, i in ((cam, 0), (tgt, 1), (fo, 2)): kf(o, f, location=Vector(A_[i]).lerp(Vector(B_[i]), u).lerp(Vector(C_[i]), w))
    return dict(exposure=0.35, bounces=4)

def anim_fall(fps, n):
    """39.3-44.75: under the road: the motorcycle falls away, headlight still on, while the square of light above it closes."""
    xrb.world((.002, .004, .008), 1); wm = mat("shaft", (.030, .034, .042), .38, bump=.2, bscale=1.2, spec=.5); ed = M("mint", MINT, .4, emit=MINT, es=5)
    W = 4.2
    for s in (-1, 1): box("shx", (s * (W + .3), 0, -25), (.6, 2 * W + 1.2, 70), wm, 0); box("shy", (0, s * (W + .3), -25), (2 * W, .6, 70), wm, 0)
    for k in range(9): z = 7 - k * 7.5; [box("ringx", (s * (W - .03), 0, z), (.06, 2 * W, .05), ed, 0) for s in (-1, 1)]; [box("ringy", (0, s * (W - .03), z), (2 * W, .06, .05), ed, 0) for s in (-1, 1)]
    mo = motorcycle(rider=False); lightbeam(mo, (.62, 0, .9), 900); hs = []
    br = cortex_brain((1.2, 2.5, 27), 34, (math.radians(62), math.radians(8), math.radians(15))); xrb.area((-9, -6, 20), (math.radians(125), 0, math.radians(-50)), 2600, (1, .84, .72), 6, name="bk"); xrb.area((10, 9, 22), (math.radians(110), 0, math.radians(130)), 2200, MINT, 6, name="bm")
    cv = car("over", (.30, .04, .03), lights=22, tail=12); cv.rotation_euler = (0, 0, math.pi / 2)
    for f in range(0, n + 2): t = (f - 1) / fps; kf(cv, f, location=(-2.2, -9 + 9.0 * t, 11.1)); roll(cv, f, 9.0 * t)
    xrb.area((0, 0, 10.5), (0, 0, 0), 640, (.70, .85, 1.0), 6, name="skyl")
    for s in (-1, 1): h = empty(f"dh{s}", (s * W, 0, 10.8)); b = box("door", (-s * W / 2, 0, 0), (W, 2 * W, .2), wm, .02); b.parent = h; hs.append((s, h))
    p = empty("mp", (0, 0, 0)); mo.parent = p; mo.location = (0, 0, -.55)
    tot = (n - 1) / fps
    for f in range(0, n + 2):
        t = (f - 1) / fps; z = 5.2 - 1.55 * t - .42 * t * t; kf(p, f, location=(.25 * math.sin(t * .7), 0, z), rotation_euler=(.35 + .30 * t, -.55 + .22 * t, .6 + .42 * t))
        c = ss(1.6, 4.6, t)
        for s, h in hs: kf(h, f, rotation_euler=(0, -s * math.radians(84) * (1 - c), 0))
    xrb.area((3, -3, -8), (math.radians(150), 0, math.radians(40)), 420, (1.0, .50, .22), 2.5, name="under"); 
    kl = xrb.area((3, -2.6, 0), (math.radians(118), 0, math.radians(49)), 170, (1.0, .86, .72), 1.6, name="fallkey"); kr = xrb.area((-3.2, 2.4, 0), (math.radians(60), 0, math.radians(-127)), 120, MINT, 1.2, name="fallrim")
    tgt = empty("aim", (0, 0, 0)); cam = xrb.camera((0, 0, 0), tgt, lens=26, fstop=None); cam.data.dof.use_dof = True; cam.data.dof.focus_object = p; cam.data.dof.aperture_fstop = .8
    for f in range(0, n + 2):
        t = (f - 1) / fps; z = 5.2 - 1.55 * t - .42 * t * t; kf(cam, f, location=(1.9 - .25 * t, -2.3 + .22 * t, z - 5.6 + .35 * t)); kf(tgt, f, location=(0, 0, z + .3)); kf(kl, f, location=(3.0, -2.6, z - 1.6)); kf(kr, f, location=(-3.2, 2.4, z + 1.2))
    return dict(exposure=0.25, bounces=4)

def anim_echo(fps, n):
    """44.7-53.1: the same crossing, the same red light; this time the eye is looking FOR it. The motorcycle rides by, then green."""
    return _pov(fps, n, green=30, moto_t0=5.3, cars=((.9, 7.4, .1, -1), (3.0, 7.0, 2.1, -1)), moto_v=4.6, push=.05, echo=True)

# ------------------------------------------------------------------ X-ray pass: the same shot, only the motorcycle, as Mint light on black
def _xray(shot, fps, n):
    kw = shot(fps, n); sc = bpy.context.scene; m = xrb.xray_mat("xr_over", (.30, 1.0, .86), 2.2); xrb.world((0, 0, 0), 0)
    for o in sc.objects:
        if o.type in ("MESH", "FONT", "CURVE", "LIGHT") and o.name != "moto" and not (o.parent and o.parent.name == "moto"): o.hide_render = True
    for q in [bpy.data.objects["moto"]] + [c for c in bpy.data.objects["moto"].children if c.type == "MESH"]:
        for i in range(len(q.data.materials)): q.data.materials[i] = m
    sc.camera.data.dof.use_dof = False; sc.cycles.transparent_max_bounces = 24; return dict(exposure=0.0, bounces=2)

def anim_k1x(fps, n): return _xray(anim_k1, fps, n)
def anim_echox(fps, n): return _xray(anim_echo, fps, n)

def anim_refl(fps, n):
    """what the cornea of eye2 reflects: the same junction, closer, so the motorcycle can be recognised inside a pupil"""
    sg_, _g = crossing_set(); key_es(sg_[0], [(1, 1.5)]); mo = motorcycle(paint=(.75, .06, .03)); L = lightbeam(mo, (.62, 0, .9), 900); bpy.data.materials["moto_lens"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 160
    bpy.data.materials["jacket"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.10, .062, .045, 1)
    tot = (n - 1) / fps
    for f in range(0, n + 2): t = (f - 1) / fps; x = -2.3 + 4.4 * t / tot; kf(mo, f, location=(x + EX, 13.4, 0)); roll(mo, f, x)
    xrb.area((EX, 9.5, 5), (math.radians(40), 0, 0), 520, (1.0, .86, .70), 3, name="bikekey"); xrb.area((EX, 17, 5), (math.radians(-40), 0, 0), 500, (.55, .75, 1.0), 4, name="bikerim")
    xrb.camera((EX, 7.2, 1.25), (EX, 13.4, 1.0), lens=30, fstop=2.0); return dict(exposure=0.5, bounces=3)

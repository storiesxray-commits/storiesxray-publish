"""THE DINER KIT (xr075): food and props path-traced with Mitsuba 3 from our own procedural meshes, denoised with OIDN.
Orthographic camera, pitch 13 deg: every layer is an RGBA sprite that stacks at any height without parallax errors.
python3 food.py <name|all> [w] [spp]  ->  sprites/<name>.png + sprites.json (origin px, px per unit)"""
import sys, os, json, numpy as np, mitsuba as mi
mi.set_variant("scalar_rgb"); T = mi.ScalarTransform4f
OUT = os.environ.get("DINER_OUT", "/home/claude/spr"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
_P = np.concatenate([rng.permutation(256)]*3); _V = rng.random(256)*2-1
def noise(p):
    i = np.floor(p).astype(int); f = p-i; u = f*f*f*(f*(f*6-15)+10); i &= 255; r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _V[_P[_P[_P[i[..., 0]+dx]+i[..., 1]+dy]+i[..., 2]+dz] & 255]
                r = r+h*(u[..., 0] if dx else 1-u[..., 0])*(u[..., 1] if dy else 1-u[..., 1])*(u[..., 2] if dz else 1-u[..., 2])
    return r
def fbm(p, o=5, g=.5): return sum(g**k*noise(p*2.03**k+17.3*k) for k in range(o))
def lerp(a, b, k): k = np.clip(k, 0, 1)[..., None]; return np.asarray(a)*(1-k)+np.asarray(b)*k
def ss(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def lin(h): c = np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255; return c**2.2
def grid_faces(n, m, wrap_u=False, wrap_v=False, off=0):
    a = np.arange(n if wrap_u else n-1); b = np.arange(m if wrap_v else m-1); A, B = np.meshgrid(a, b, indexing="ij"); A1, B1 = (A+1) % n, (B+1) % m
    q = lambda i, j: (i*m+j).ravel(); return np.concatenate([np.stack([q(A, B), q(A1, B), q(A1, B1)], 1), np.stack([q(A, B), q(A1, B1), q(A, B1)], 1)])+off
def mesh(name, V, F, C):
    V = V.reshape(-1, 3).astype(np.float32); C = np.clip(C.reshape(-1, 3), 0, 1).astype(np.float32); F = F.astype(np.uint32)
    e = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], e) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12
    p = f"/tmp/{name}.ply"
    with open(p, "wb") as f:
        f.write((f"ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\n"+"".join(f"property float {k}\n" for k in ("x", "y", "z", "nx", "ny", "nz", "r", "g", "b"))+f"element face {len(F)}\nproperty list uchar uint vertex_indices\nend_header\n").encode())
        f.write(np.hstack([V, N, C]).astype("<f4").tobytes()); q = np.empty(len(F), dtype=[("n", "u1"), ("i", "<u4", 3)]); q["n"] = 3; q["i"] = F; f.write(q.tobytes())
    return p
def shape(name, V, F, C, rough=.45, spec=.5, coat=0., coat_g=.8, sheen=0., thin=None, two=True, **k):
    col = {"type": "mesh_attribute", "name": "vertex_color"}
    if thin is not None: b = {"type": "principledthin", "base_color": col, "roughness": rough, "diff_trans": thin, "eta": 1.4}
    else: b = {"type": "principled", "base_color": col, "roughness": rough, "specular": spec, "clearcoat": coat, "clearcoat_gloss": coat_g, "sheen": sheen, "flatness": .25, **k}
    if two and thin is None: b = {"type": "twosided", "b": b}
    return {"type": "ply", "filename": mesh(name, V, F, C), "bsdf": b}
def revolve(prof, n=900):   # prof (m,2): r, y
    th = np.linspace(0, 2*np.pi, n, endpoint=False); r, y = prof[:, 0], prof[:, 1]
    return np.stack([r[None]*np.cos(th)[:, None], np.repeat(y[None], n, 0), r[None]*np.sin(th)[:, None]], -1), th
def prof_round(R, h, e, m=260, p=2.6):   # superellipse section from bottom centre to top centre
    a = np.linspace(-np.pi/2, np.pi/2, m); c, s = np.cos(a), np.sin(a); x = np.abs(c)**(2/p); y = np.sign(s)*np.abs(s)**(2/p)
    return np.stack([np.maximum(1e-4, R-e+e*x)*np.where(x < 1e-3, 0, 1)*1.0, y*h/2], 1)
def disc(R, h, e, n=900, m=260, p=2.6):
    P = prof_round(R, h, e, m, p); k = 60; r0 = np.linspace(0, P[0, 0] if P[0, 0] > .01 else R-e, k)[:-1]; b = np.stack([r0, np.full(k-1, -h/2)], 1); P[0, 0] = P[-1, 0] = R-e
    P = np.concatenate([b, P, np.stack([r0[::-1], np.full(k-1, h/2)], 1)]); V, th = revolve(P, n); return V, grid_faces(n, len(P), wrap_u=True)
def normals(V):
    a = np.roll(V, -1, 0)-np.roll(V, 1, 0); b = np.gradient(V, axis=1); N = np.cross(b, a); return N/(np.linalg.norm(N, axis=-1, keepdims=True)+1e-9)

def bun_top(seed=0, seeds=True):
    m = 420; a = np.linspace(0, np.pi/2, m); r = 1.08*np.cos(a)**.82; y = .70*np.sin(a)**1.05
    low = np.linspace(-np.pi/2, 0, 90)[:-1]; P = np.concatenate([np.stack([np.linspace(0, .98, 60)[:-1], np.full(59, -.10)], 1), np.stack([.98+.10*np.cos(low), .0+.10*np.sin(low)], 1), np.stack([r, y], 1)])
    V, th = revolve(P, 1100); q = V+seed*3.1; N = normals(V); up = N[..., 1]
    if up[:, -40:].mean() < 0: N = -N; up = -up
    V = V+N*(.030*fbm(q*1.3, 3)+.0035*fbm(q*14, 4))[..., None]
    hy = V[..., 1]/.7; C = lerp(lin("#e9b768"), lin("#b9641c"), ss(-.05, .55, hy+.16*fbm(q*2.2, 4))); C = lerp(C, lin("#8d4310"), ss(.5, 1.15, hy+.22*fbm(q*3.1+9, 4))*.75); C = lerp(C, lin("#f3d7a0"), ss(.02, -.09, V[..., 1])*.8); C = C*(1+.10*fbm(q*18, 3))[..., None]
    S = [shape("bt", V, grid_faces(1100, len(P), True), C, rough=.42, spec=.45, coat=.55, coat_g=.72)]
    if seeds:
        rr = np.random.default_rng(3+seed); pts = []; tries = 0
        while len(pts) < 165 and tries < 9000:
            tries += 1; i, j = rr.integers(1100), rr.integers(60+89+45, len(P)-3); p = V[i, j]
            if rr.random() > (P[j, 0]/1.08+.05) or any(np.linalg.norm(p-x[0]) < .085 for x in pts): continue
            pts.append((p, N[i, j]))
        A = np.linspace(0, np.pi, 18); B = np.linspace(0, 2*np.pi, 22, endpoint=False); AA, BB = np.meshgrid(A, B, indexing="ij"); vs, fs, cs = [], [], []
        for k, (p, n) in enumerate(pts):
            t = np.cross(n, rr.standard_normal(3)); t /= np.linalg.norm(t); b = np.cross(n, t); z = np.cos(AA); w = np.sin(AA)*(1-.32*z); s = .85+.3*rr.random()
            v = p+n*.012+(t*(.050*z)[..., None]+b*(.030*w*np.cos(BB))[..., None]+n*(.017*w*np.sin(BB))[..., None])*s
            fs.append(grid_faces(18, 22, False, True, off=k*18*22)); vs.append(v.reshape(-1, 3)); cs.append(np.tile(lerp(lin("#f7e8c4"), lin("#e8c88c"), np.array(rr.random()))*1.0, (18*22, 1)))
        S.append(shape("seeds", np.concatenate(vs), np.concatenate(fs), np.concatenate(cs), rough=.35, spec=.5, coat=.3))
    return S
def bun_bottom(seed=0):
    V, F = disc(1.06, .34, .17, p=2.2); q = V+5; N = normals(V); V = V+(np.sign(V[..., 1:2])*[0, 1, 0]*.012*fbm(q*9, 4)[..., None])+V*[1, 0, 1]*(.018*fbm(q*1.4, 3)+.003*fbm(q*15, 3))[..., None]
    C = lerp(lin("#c57a2c"), lin("#edc27c"), ss(-.12, .12, V[..., 1]+.03*fbm(q*3, 3))); C = lerp(C, lin("#f6e2b8"), ss(.13, .165, V[..., 1])); return [shape("bb", V, F, C*(1+.1*fbm(q*17, 3))[..., None], rough=.55, spec=.35, coat=.25, coat_g=.5)]
def patty(seed=0):
    V, F = disc(1.08, .30, .15, n=1500, m=340, p=2.3); q = V+11.7*(seed+1); N = normals(V); rad = V*[1, 0, 1]; rad = rad/(np.linalg.norm(rad, axis=-1, keepdims=True)+1e-6); w = ss(.55, .95, np.linalg.norm(V[..., [0, 2]], axis=-1))
    cr = fbm(q*3.4, 5)*.075+np.abs(fbm(q*7.5+3, 4))*-.07+fbm(q*19, 3)*.018; V = V+rad*(cr*w+.05*fbm(q*.9, 2)*w)[..., None]+np.sign(V[..., 1:2])*[0, 1, 0]*(.03*fbm(q*6, 4))[..., None]*(1-.5*w)[..., None]
    k = ss(-.09, .05, cr); C = lerp(lin("#2c130a"), lin("#74391b"), k); C = lerp(C, lin("#9c5a2e"), ss(.03, .10, cr)*.6); C = lerp(C, lin("#1d0c06"), ss(.15, .7, fbm(q*2.1+40, 4))*.7)
    return [shape("pt", V, F, C, rough=.36, spec=.6, coat=.55, coat_g=.86)]
def cheese(seed=0, hue="#f7a30e"):
    n = 520; s = np.linspace(-1, 1, n); X, Z = np.meshgrid(s, s, indexing="ij"); rc = .93
    x, z = X*rc, Z*rc; a = np.radians(38+seed*31); x, z = x*np.cos(a)-z*np.sin(a), x*np.sin(a)+z*np.cos(a); r = np.hypot(x, z); q = np.stack([x, 0*x, z], -1)*2.1+seed*7
    d = np.maximum(0, r-.98); y = -.95*d**1.12-.05*ss(.8, 1.05, r)*(1+fbm(q, 3))+.012*fbm(q*2, 3); pull = 1-.30*ss(1.0, 1.32, r)*(r-1.0); x, z = x*pull, z*pull
    th = .030*(1-ss(.97, 1., np.maximum(np.abs(X), np.abs(Z)))**2); top = np.stack([x, y+th, z], -1); bot = np.stack([x, y-th, z], -1); F1 = grid_faces(n, n); F2 = grid_faces(n, n, off=n*n)[:, ::-1]
    e = np.concatenate([np.arange(n), n*np.arange(1, n)+n-1, n*(n-1)+np.arange(n-2, -1, -1), n*np.arange(n-2, 0, -1)]); e2 = np.roll(e, -1); S = np.concatenate([np.stack([e, e2, e2+n*n], 1), np.stack([e, e2+n*n, e+n*n], 1)])
    V = np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)]); C = np.tile(lin(hue), (len(V), 1))*(1+.05*fbm(V*3, 3))[:, None]; return [shape("ch", V, np.concatenate([F1, F2, S]), C, rough=.30, spec=.5, coat=.35, coat_g=.8)]
def lettuce(seed=0):
    n, m = 2200, 220; th = np.linspace(0, 2*np.pi, n, endpoint=False); u = np.linspace(.05, 1, m); TH, U = np.meshgrid(th, u, indexing="ij"); cx = np.stack([np.cos(TH), np.sin(TH), 0*TH], -1)
    R = 1.24*(1+.07*noise(cx*1.7+seed*9)+.05*noise(cx*4+seed)); r = U*R; w = U**5
    f1 = np.sin(17*TH+2.6*noise(cx*2.1+seed*5)*2)*.105; f2 = np.sin(41*TH+5*noise(cx*3+3+seed))*.05; y = (f1+f2)*w-.16*ss(.80, 1.05, U)*(.6+.8*noise(cx*1.3+seed*2))+.03*noise(np.stack([r*np.cos(TH), 0*r, r*np.sin(TH)], -1)*5)
    r = r+.05*np.cos(17*TH+2.6*noise(cx*2.1+seed*5)*2)*w; V = np.stack([r*np.cos(TH), y, r*np.sin(TH)], -1); q = V*4; vein = np.abs(np.sin(TH*23+3*noise(q)))**14
    V[..., 1] += .012*vein*(1-U*.5)+.008*fbm(V*11, 3); C = lerp(lin("#d7e58a"), lin("#5f9e22"), ss(.62, .97, U+.08*fbm(q, 3))); C = lerp(C, lin("#3d7a14"), ss(.92, 1.0, U)*.7); C = lerp(C, lin("#e4eeb0"), vein*.4)
    return [shape("lt", V, grid_faces(n, m, True), C, rough=.32, thin=.85)]
def tomato(seed=0):
    V, F = disc(.99, .155, .06, p=2.6); q = V+3+seed; V = V*(1+[1, 0, 1]*(.03*fbm(q*1.1, 2)+.002*fbm(q*20, 2))[..., None]); r = np.hypot(V[..., 0], V[..., 2]); th = np.arctan2(V[..., 2], V[..., 0]); C = lerp(lin("#e2452c"), lin("#c3180f"), ss(.90, .97, r)); C = lerp(C, lin("#f0805a"), ss(.2, .8, np.cos(5*th))*ss(.2, .4, r)*ss(.86, .7, r)*.6)
    return [shape("tm", V, F, C, rough=.16, spec=.6, coat=.6, coat_g=.95)]
def strip(L, W, seed, amp=.10, z0=0., yaw=0., n=900, m=90, thick=.030, curl=.5):
    s = np.linspace(-1, 1, n); t = np.linspace(-1, 1, m); S, Q = np.meshgrid(s, t, indexing="ij"); p = np.stack([S*2.2+seed*5, Q*.4, 0*S+seed], -1)
    w = W*(1+.14*noise(np.stack([s*3+seed, 0*s, 0*s], -1)))[:, None]; x = S*L; z = Q*w+.07*np.sin(S*3+seed); y = amp*np.sin(S*9.5+seed*2+.9*noise(p*1.5))*(.6+.4*np.cos(Q*1.4+S*4))+.035*noise(p*4)-curl*.25*np.maximum(0, np.abs(x)-.98)**1.3
    st = Q*2.4+.55*noise(np.stack([S*2.4+seed, Q*.8, 0*S], -1))+.15*fbm(np.stack([S*9, Q*3, 0*S+seed], -1), 3); fat = ss(.10, .42, np.sin(st*2.35+seed)); C = lerp(lin("#7d1c10"), lin("#e8b183"), fat); C = lerp(C, lin("#4b0f08"), ss(.1, .7, fbm(p*3+7, 4))*(1-fat)*.8); C = lerp(C, lin("#b5622e"), ss(.86, 1, np.abs(Q))*.5)
    y = y+.018*fat+.006*fbm(np.stack([S*30, Q*6, 0*S], -1), 3); a = np.radians(yaw); X = x*np.cos(a)-(z+z0)*np.sin(a); Z = x*np.sin(a)+(z+z0)*np.cos(a); th = thick*(1-np.abs(Q)**8*.7)
    A = np.stack([X, y+th, Z], -1); B = np.stack([X, y-th, Z], -1); F1 = grid_faces(n, m); F2 = grid_faces(n, m, off=n*m)[:, ::-1]; e = np.concatenate([np.arange(m), m*np.arange(1, n)+m-1, m*(n-1)+np.arange(m-2, -1, -1), m*np.arange(n-2, 0, -1)]); e2 = np.roll(e, -1)
    return np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]), np.concatenate([F1, F2, np.stack([e, e2, e2+n*m], 1), np.stack([e, e2+n*m, e+n*m], 1)]), np.concatenate([C.reshape(-1, 3)]*2)
def bacon(seed=0): return [shape(f"bc{k}", *strip(1.36, .25, seed*3+k+1.3, z0=(-.55, 0, .55)[k], yaw=(9, -6, 4)[k]*(1 if seed % 2 == 0 else -1)), rough=.26, spec=.6, coat=.5, coat_g=.92) for k in range(3)]
def bacon1(seed=0): return [shape("b1", *strip(1.25, .27, 2.7+seed, amp=.13, curl=0), rough=.26, spec=.6, coat=.5, coat_g=.92)]
def torus(R, r, n=900, m=80, sq=1.): a = np.linspace(0, 2*np.pi, n, endpoint=False); b = np.linspace(0, 2*np.pi, m, endpoint=False); A, B = np.meshgrid(a, b, indexing="ij"); return A, B
def onion(seed=0):
    S = []
    for k, (R, x, z) in enumerate(((.86, .02, .0), (.62, -.25, .28), (.5, .38, .30))):
        A, B = torus(R, .05); rr = R*(1+.05*np.sin(2*A+k)); V = np.stack([(rr+.055*np.cos(B))*np.cos(A)+x, .055*np.sin(B)*1.1+.03*k+.02*np.sin(3*A+k), (rr+.055*np.cos(B))*np.sin(A)+z], -1); C = lerp(lin("#f4ecf2"), lin("#9b3f86"), ss(.3, .95, np.cos(B))); S.append(shape(f"on{k}", V, grid_faces(900, 80, True, True), C, rough=.2, coat=.5))
    return S
def pickles(seed=0):
    S = []
    for k, (x, z) in enumerate(((-.62, .45), (.12, .62), (.72, .30), (-.15, -.3))):
        V, F = disc(.36, .08, .035, n=500, m=120); th = np.arctan2(V[..., 2], V[..., 0]); V = V*(1+[1, 0, 1]*(.03*np.sin(22*th))[..., None]); r = np.hypot(V[..., 0], V[..., 2]); C = lerp(lin("#b9c25a"), lin("#4d6a18"), ss(.29, .34, r)); S.append(shape(f"pk{k}", V+[x, .015*k, z], F, C, rough=.18, coat=.6, coat_g=.95))
    return S
def pepper(seed=0):   # one green ring
    A, B = torus(1, .1); R = .80*(1+.13*np.cos(3*A+.5)+.03*np.cos(6*A)); V = np.stack([(R+.085*np.cos(B))*np.cos(A), .20*np.sin(B), (R+.085*np.cos(B))*np.sin(A)], -1); C = lerp(lin("#a5cf5a"), lin("#2f8f1f"), ss(-.2, .6, np.cos(B))); S = [shape("pp", V, grid_faces(900, 80, True, True), C, rough=.14, coat=.8, coat_g=.96)]
    for k in range(3):   # the inner walls and a few seeds: it has to read as a pepper
        t = np.linspace(0, 1, 60); a0 = (k*2*np.pi/3)+.9; P = np.stack([t*.72*np.cos(a0), .02+0*t, t*.72*np.sin(a0)], 1); V2, F2 = tube(P, .045); S.append(solid(f"pw{k}", (V2*[1, 1.6, 1]).reshape(-1, 3), F2, "#c4dc86", rough=.3, coat=.4))
    vs, fs, off = [], [], 0; R_ = np.random.default_rng(2)
    for k in range(16): Vd, Fd = disc(.045, .03, .013, n=40, m=20); q = R_.uniform(0, 6.28); d = R_.uniform(.05, .24); vs.append((Vd+[d*np.cos(q), .07, d*np.sin(q)]).reshape(-1, 3)); fs.append(Fd+off); off += len(vs[-1])
    S.append(solid("sd", np.concatenate(vs), np.concatenate(fs), "#f5ecc4", rough=.4)); return S
def fries(seed=0):
    r = np.random.default_rng(5); vs, fs, cs = [], [], []; n = 0
    for k in range(46):
        L = .55+.55*r.random(); w = .062; x = r.uniform(-.55, .55); z = r.uniform(-.22, .22); s = np.linspace(0, 1, 40); a = np.linspace(0, 2*np.pi, 28, endpoint=False); SS, AA = np.meshgrid(s, a, indexing="ij"); c, si = np.cos(AA), np.sin(AA); q = 1/(np.abs(c)**6+np.abs(si)**6)**(1/6); cap = (1-(np.abs(SS*2-1))**24*.6)
        X = w*q*c*cap; Z = w*q*si*cap; Y = SS*(L+.9); b = r.uniform(-.05, .05); X = X+b*(SS**2)+x*.8+SS*x*.55; Z = Z+z+SS*z*.3; V = np.stack([X, Y-.35+r.uniform(-.1, .12), Z], -1); C = lerp(lin("#f3c44d"), lin("#c97a1c"), ss(.93, 1, SS)*.8+.35*ss(-.2, .6, fbm(V*6+k, 3))); vs.append(V.reshape(-1, 3)); cs.append(C.reshape(-1, 3)); fs.append(grid_faces(40, 28, False, True, off=n)); n += 40*28
    S = [shape("fr", np.concatenate(vs), np.concatenate(fs), np.concatenate(cs), rough=.42, spec=.4, coat=.15)]
    for nm, zz, sg in (("back", -.30, -1), ("front", .30, 1)):   # paper sleeve, plain mint stripe
        u = np.linspace(-1, 1, 260); v = np.linspace(0, 1, 260); U, Vv = np.meshgrid(u, v, indexing="ij"); top = .74+(.42*(1-U**2) if sg < 0 else -.20*(1-U**2)); w = .56+.16*Vv; V = np.stack([U*w, -.55+Vv*(top+.40), zz*(1-.75*U**4)*(1+.25*Vv)+sg*.05*(1-U**2)], -1); st = ss(.02, 0, np.abs(((U*4+.5) % 1)-.5)-.22); C = lerp(lin("#f4efe6"), lin("#d8412c"), st); S.append(shape(nm, V, grid_faces(260, 260), C, rough=.6, spec=.3))
    return S
def pizza(seed=0):
    n, m = 2200, 620; th = np.linspace(0, 2*np.pi, n, endpoint=False); u = np.linspace(.001, 1, m)**.85; TH, U = np.meshgrid(th, u, indexing="ij"); cx = np.stack([np.cos(TH), np.sin(TH), 0*TH+seed*3.7], -1); r = 1.5*U*(1+.018*noise(cx*2.2)); x, z = r*np.cos(TH), r*np.sin(TH); q = np.stack([x, 0*x+seed*5.3, z], -1)
    rim = np.clip((U-.80)/.20, 0, 1); cr = np.sin(np.pi*np.clip(rim*1.02, 0, 1))**.75; puff = 1+.22*noise(cx*3.1+2)+.16*np.maximum(0, noise(cx*7+9)); mel = ss(-.30, .22, fbm(q*2.3+3, 4)); edge = ss(.86, .80, U)
    bub = np.maximum(0, fbm(q*5.2+11, 3)-.18)*edge; y = .185*cr*puff+.045*mel*edge+.10*bub+.007*fbm(q*22, 3)*edge+.006*fbm(q*9, 3)-.05*ss(.97, 1, U)
    C = lerp(lin("#b5200c"), lin("#f7e3ae"), mel); C = lerp(C, lin("#e8a94c"), ss(.02, .35, fbm(q*4.1+7, 4))*mel*.75); C = lerp(C, lin("#a4541c"), ss(.05, .22, bub)*.75); crust = lerp(lin("#edc27a"), lin("#c37a2e"), ss(.25, 1.0, cr*puff*.8+.25*fbm(cx*6, 4))); crust = lerp(crust, lin("#5e2c10"), ss(.30, .62, noise(cx*7+9)+.35*fbm(cx*13, 3))*ss(.4, .9, cr)*.8); crust = lerp(crust, lin("#f4dcae"), ss(.35, .0, cr)*ss(.5, 1, rim)*.7); C = lerp(C, crust, ss(.80, .845, U)); C = C*(1+.10*fbm(q*17, 3))[..., None]
    bas = []; S = [shape("pz", np.stack([x, y, z], -1), grid_faces(n, m, True), C, rough=.34, spec=.5, coat=.35, coat_g=.8)]; R_ = np.random.default_rng(31+seed)
    for k in range(6):   # basil leaves
        a, b = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 40), indexing="ij"); w = .34*(1-np.abs(a)**1.9); an = R_.uniform(0, 6.28); rr = R_.uniform(.25, 1.0); lx = a*.20; lz = b*w*.36; ly = .10+.05*np.abs(b)**1.5-.05*a*a+.012*np.sin(9*a); X = lx*np.cos(an)-lz*np.sin(an)+rr*np.cos(k*1.05+seed); Z = lx*np.sin(an)+lz*np.cos(an)+rr*np.sin(k*1.05+seed)
        S.append(shape(f"bs{k}", np.stack([X, ly, Z], -1), grid_faces(60, 40), lerp(lin("#2f7d1e"), lin("#77b340"), np.exp(-np.abs(b)*14)), rough=.3, thin=.5))
    return S
def board(seed=0):
    V, F = disc(1.72, .09, .03); q = V*[1.2, 1, 14]+2; g = fbm(q, 4); C = lerp(lin("#8a5a30"), lin("#5a3417"), ss(-.4, .5, g)); return [shape("bd", V, F, C, rough=.5, coat=.2)]
def rbox(w, h, d, r, n=60):   # rounded box mesh, centred
    vs, fs, off = [], [], 0; g = np.linspace(-1, 1, n)
    for ax in range(3):
        for sg in (-1, 1):
            A, B = np.meshgrid(g, g, indexing="ij"); p = np.zeros((n, n, 3)); p[..., ax] = sg; p[..., (ax+1) % 3] = A; p[..., (ax+2) % 3] = B; H = np.array([w, h, d])/2
            q = np.sign(p)*(1-(1-np.abs(p))**1.8)*H; inn = np.clip(q, -(H-r), H-r); v = q-inn; l = np.linalg.norm(v, axis=-1, keepdims=True); v = inn+v/np.maximum(l, 1e-6)*np.minimum(r, r*np.ones_like(l))*(l > 1e-6); F = grid_faces(n, n, off=off); fs.append(F if sg > 0 else F[:, ::-1]); vs.append(v.reshape(-1, 3)); off += n*n
    return np.concatenate(vs), np.concatenate(fs)
def solid(name, V, F, c, **k): return shape(name, V, F, np.tile(np.asarray(lin(c) if isinstance(c, str) else c), (len(V), 1)), **k)
def rotx(V, a, o=(0, 0, 0)): a = np.radians(a); o = np.array(o); v = V-o; return np.stack([v[..., 0], v[..., 1]*np.cos(a)-v[..., 2]*np.sin(a), v[..., 1]*np.sin(a)+v[..., 2]*np.cos(a)], -1)+o
def rotz(V, a): a = np.radians(a); return np.stack([V[..., 0]*np.cos(a)-V[..., 1]*np.sin(a), V[..., 0]*np.sin(a)+V[..., 1]*np.cos(a), V[..., 2]], -1)
def kiosk(seed=0):   # screen faces the camera exactly (tilt = pitch): a plain rectangle in the picture
    S = []; V, F = rbox(2.10, 3.30, .20, .10); S.append(solid("k1", rotx(V+[0, .55, 0], -13), F, "#e9e6df", rough=.35, coat=.4))
    V, F = rbox(1.90, 3.06, .03, .012); S.append(solid("k2", rotx(V+[0, .57, .105], -13), F, "#0a1213", rough=.12, spec=.5, coat=.6, coat_g=.97))
    V, F = rbox(.52, 1.0, .30, .06); S.append(solid("k3", V+[0, -1.50, -.12], F, "#cfcac0", rough=.35)); V, F = rbox(1.35, .10, .95, .045); S.append(solid("k4", V+[0, -1.92, 0], F, "#d9d5cc", rough=.3, coat=.4)); return S
def marble(q):
    w = q+.55*np.stack([fbm(q*1.1, 4), fbm(q*1.1+7, 4), fbm(q*1.1+13, 4)], -1); v = np.abs(fbm(w*1.3, 5)); C = lerp(lin("#e6c9ba"), lin("#d2a492"), ss(-.4, .5, fbm(w*.8+3, 4))); C = lerp(C, lin("#8c5548"), ss(.055, .0, v)*.55); return lerp(C, lin("#f5e6dc"), ss(.05, .0, np.abs(fbm(w*2.2+20, 4)))*.6)
def counter(seed=0):
    n, m = 1500, 420; x = np.linspace(-3.2, 3.2, n); a = np.linspace(0, 1, m); X, A = np.meshgrid(x, a, indexing="ij"); z = np.where(A < .8, -1.6+A/.8*3.1, 1.5+.07*np.sin(np.minimum(1, (A-.8)/.12)*np.pi/2)); y = np.where(A < .8, 0, -.07*(1-np.cos(np.minimum(1, np.maximum(0, (A-.8)/.12))*np.pi/2))-np.maximum(0, (A-.92)/.08)*.16)
    V = np.stack([X, y, z], -1); S = [shape("ct", V, grid_faces(n, m), marble(V*[1, 1, 1]+4), rough=.16, spec=.5, coat=.5, coat_g=.94)]
    vs, fs, cs = [], [], []; off = 0; r = np.random.default_rng(3); tw, th = .50, .25
    for j in range(13):
        for i in range(-8, 8):
            V, F = rbox(tw-.022, th-.022, .06, .02, 14); t = r.normal(0, 1.1, 2); V = V+[0, 0, 0]; V[:, 2] += np.radians(t[0])*V[:, 0]+np.radians(t[1])*V[:, 1]; V = V+[(i+.5*(j % 2))*tw, -.24-th*(j+.5), 1.47]; vs.append(V); fs.append(F+off); off += len(V); cs.append(np.tile(lerp(lin("#0f3f40"), lin("#1d5c58"), np.array(r.random())), (len(V), 1)))
    S.append(shape("tiles", np.concatenate(vs), np.concatenate(fs), np.concatenate(cs), rough=.12, spec=.6, coat=.8, coat_g=.96)); V, F = rbox(9, 4, .04, .01); S.append(solid("gr", V+[0, -2.24, 1.44], F, "#c9c4b8", rough=.8)); return S
def top(seed=0):   # marble seen from above, for receipts and pizzas
    n, m = 1100, 1900; x = np.linspace(-2.2, 2.2, n); z = np.linspace(-3.9, 3.9, m); X, Z = np.meshgrid(x, z, indexing="ij"); V = np.stack([X, 0*X, Z], -1); return [shape("tp", V, grid_faces(n, m)[:, ::-1], marble(V+11)*.55, rough=.2, spec=.4, coat=.3, coat_g=.9)]
def tube(P, r, m=36):
    P = np.asarray(P, float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); U = np.array([0, 1, 0.]); N = np.cross(T_, U+1e-3); N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T_, N); a = np.linspace(0, 2*np.pi, m, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (len(P),))
    return (P[:, None]+(N[:, None]*np.cos(a)[None, :, None]+B[:, None]*np.sin(a)[None, :, None])*r[:, None, None]), grid_faces(len(P), m, False, True)
def handset(seed=0):   # retro desk-phone receiver: flat box handle, two big cups with their holes facing us, loose spring cord
    s = np.linspace(-1, 1, 420); x = 1.10*s; y = .34*(1-np.abs(s)**2.6)+.02; m = 72; a = np.linspace(0, 2*np.pi, m, endpoint=False); pw = lambda v: np.sign(v)*np.abs(v)**.42
    ty = np.gradient(y, x); n = np.stack([-ty, np.ones_like(ty)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); hw, hd = .125, .27
    V = np.stack([x[:, None]+n[:, :1]*pw(np.cos(a))[None]*hw, y[:, None]+n[:, 1:]*pw(np.cos(a))[None]*hw, np.repeat((pw(np.sin(a))*hd)[None], len(s), 0)], -1); F = grid_faces(len(s), m, False, True); S = []; col = "#e0930c"; M = lambda V: rotz(V, 20)
    S.append(solid("h1", M(V).reshape(-1, 3), F, col, rough=.28, coat=.7, coat_g=.95))
    for k, sg in enumerate((-1, 1)):
        P = lambda V: M(rotx(V, -58)+[sg*1.14, -.10, .10])
        V, F = disc(.50, .40, .10, n=500, m=160); S.append(solid(f"h2{k}", P(V).reshape(-1, 3), F, col, rough=.28, coat=.7, coat_g=.95))
        V, F = disc(.385, .06, .025, n=400, m=80); S.append(solid(f"h3{k}", P(V+[0, -.205, 0]).reshape(-1, 3), F, "#f0e2c0", rough=.35))
        for q, (rr, nn) in enumerate(((0, 1), (.13, 6), (.265, 12))):
            for u in range(nn): V, F = disc(.036, .05, .01, n=60, m=20); b = 2*np.pi*u/nn; S.append(solid(f"o{k}{q}{u}", P(V+[rr*np.cos(b), -.222, rr*np.sin(b)]).reshape(-1, 3), F, "#120d08", rough=.6))
    t = np.linspace(0, 1, 5200); cx = -1.30-2.6*t; cy = -.62-1.15*t-.25*np.sin(np.pi*t); w = 2*np.pi*30*t; V, F = tube(np.stack([cx+.05*np.sin(w), cy+.17*np.cos(w), .17*np.sin(w)], 1), .036, 14); S.append(solid("cord", V.reshape(-1, 3), F, "#c07a08", rough=.3, coat=.5)); return S
def phone(seed=0):
    V, F = rbox(1.02, .10, 2.06, .048); V2, F2 = rbox(.95, .012, 1.98, .006); return [solid("p1", V, F, "#22262a", rough=.25, coat=.6), solid("p2", V2+[0, .05, 0], F2, "#071011", rough=.1, coat=.7)]
ALL = dict(kiosk=(kiosk, {}), counter=(counter, {}), top=(top, {}), handset=(handset, {}), phone=(phone, {}), bun_top=(bun_top, {}), bun_bottom=(bun_bottom, {}), patty=(patty, {}), patty2=(patty, dict(seed=1)), cheese=(cheese, {}), cheese2=(cheese, dict(seed=1)), lettuce=(lettuce, {}), tomato=(tomato, {}), bacon=(bacon, {}), bacon2=(bacon, dict(seed=1)), onion=(onion, {}), pickles=(pickles, {}), bacon1=(bacon1, {}), pepper=(pepper, {}), fries=(fries, {}), pizza=(pizza, {}), pizza2=(pizza, dict(seed=1)), board=(board, {}))
VIEW = dict(kiosk=(1.45, 1.5, .12), counter=(2.35, .92, -1.05), top=(2.0, 16/9, 0), handset=(2.3, 1.35, -.9), phone=(1.2, 1.7, 0), fries=(1.5, .95, .28))
PITCH = dict(pizza2=38, top=89.9, phone=62, handset=22, pizza=38, board=38, bacon1=38, pepper=50)
def light(): return {
    "key": {"type": "rectangle", "to_world": T().look_at(origin=[-4.5, 6.5, 5.5], target=[0, .2, 0], up=[0, 1, 0]) @ T().scale([2.6, 2.6, 1]), "e": {"type": "area", "radiance": {"type": "rgb", "value": [10.5, 9.3, 7.6]}}},
    "rim": {"type": "rectangle", "to_world": T().look_at(origin=[5.5, 4.2, -4.8], target=[0, .2, 0], up=[0, 1, 0]) @ T().scale([1.3, 2.4, 1]), "e": {"type": "area", "radiance": {"type": "rgb", "value": [13, 13.5, 14.5]}}},
    "fill": {"type": "rectangle", "to_world": T().look_at(origin=[6, 1.6, 6], target=[0, .2, 0], up=[0, 1, 0]) @ T().scale([2, 2, 1]), "e": {"type": "area", "radiance": {"type": "rgb", "value": [1.5, 1.7, 1.9]}}},
    "env": {"type": "constant", "radiance": {"type": "rgb", "value": [.34, .35, .37]}}}
def tone(x): x = np.maximum(0, x)*1.0; a = x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return np.clip(a, 0, 1)**(1/2.2)
def denoise(img, alb, nrm):
    import oidn
    d = oidn.NewDevice(); oidn.CommitDevice(d); f = oidn.NewFilter(d, "RT"); r = np.zeros_like(img); 
    for k, a in (("color", img), ("albedo", alb), ("normal", nrm), ("output", r)): oidn.SetSharedFilterImage(f, k, a, oidn.FORMAT_FLOAT3, a.shape[1], a.shape[0])
    import ctypes, glob; L = ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+"/lib.linux.x64/libOpenImageDenoise.so.*")[0]); L.oidnSetFilter1b.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]; L.oidnSetFilter1b(f, b"hdr", True)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); return r
def render(name, shapes, w, h, half, cy=0., pitch=13, spp=64):
    p = np.radians(pitch); t = np.array([0, cy, 0]); o = t+20*np.array([0, np.sin(p), np.cos(p)])
    sc = {"type": "scene", "integrator": {"type": "aov", "aovs": "alb:albedo,nn:sh_normal", "i": {"type": "path", "max_depth": 7, "hide_emitters": True}}, **light(), **{f"s{i}": s for i, s in enumerate(shapes)},
          "cam": {"type": "orthographic", "near_clip": .1, "far_clip": 60, "to_world": T().look_at(origin=o.tolist(), target=t.tolist(), up=[0, 1, 0]) @ T().scale([half, half, 1]), "film": {"type": "hdrfilm", "width": w, "height": h, "pixel_format": "rgba", "rfilter": {"type": "gaussian"}}, "sampler": {"type": "independent", "sample_count": spp}}}
    a = np.array(mi.render(mi.load_dict(sc))); return a
if __name__ == "__main__":
    import cv2, time
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1200; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 64; J = f"{OUT}/sprites.json"; meta = json.load(open(J)) if os.path.exists(J) else {}
    for nm in (ALL if sys.argv[1] == "all" else sys.argv[1].split(",")):
        t0 = time.time(); fn, kw = ALL[nm]; half = 1.8 if nm in ("pizza", "pizza2", "board") else 1.5; H = int(W*(.9 if nm in ("pizza", "pizza2", "board", "pepper", "fries") else .72)); cy = {"fries": .15, "bun_top": .2}.get(nm, 0)
        half, asp, cy = VIEW.get(nm, (half, H/W, cy)); H = int(W*asp); a = render(nm, fn(**kw), W, H, half, cy, PITCH.get(nm, 13), spp); rgb, al, alb, nr = a[..., :3], a[..., 3], a[..., 4:7], a[..., 7:10]
        try: rgb = denoise(np.ascontiguousarray(rgb, np.float32), np.ascontiguousarray(alb, np.float32), np.ascontiguousarray(nr, np.float32))
        except Exception as e: print("no denoise", e)
        un = rgb/np.maximum(al, 1e-3)[..., None]; im = np.dstack([tone(un)[..., ::-1], np.clip(al, 0, 1)]); cv2.imwrite(f"{OUT}/{nm}.png", (im*255+.5).astype(np.uint8))
        np.save(f"{OUT}/{nm}_n.npy", nr.astype(np.float16)); meta[nm] = dict(w=W, h=H, px=W/(2*half), oy=H/2+cy*np.cos(np.radians(PITCH.get(nm, 13)))*W/(2*half)); json.dump(meta, open(J, "w"), indent=1); print(nm, round(time.time()-t0, 1), a.shape, flush=True)

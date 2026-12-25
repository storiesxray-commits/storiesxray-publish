"""Wax that remembers a key (xr067). prints() makes the height map from real presses, frame() renders it."""
import ctypes, os, subprocess, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); SO = "/tmp/wax.so"
if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(f"{D}/wax.c"):
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", "-o", SO, f"{D}/wax.c", "-lm"], check=True)
L = ctypes.CDLL(SO); F = ctypes.c_float; P = lambda a: a.ctypes.data_as(ctypes.POINTER(F)); f32 = lambda a: np.ascontiguousarray(np.array(a, np.float32))
EX, EY = 8.0, 12.0; W, H = 1200, 1800; PX = W / (2 * EX)
LIGHT, LRAD, LCOL = f32([7.5, 9.5, 5.2]), 1.5, f32([1.0, .73, .44]); WAXC = f32([.86, .47, .17])
_u = None
def under():
    global _u
    if _u is None: _u = np.zeros((H, W), np.float32); L.key_under(P(_u), W, H, F(EX), F(EY))
    return _u
def base(seed=1):
    r = np.random.default_rng(seed); h = np.zeros((H, W), np.float32)
    for s, a in ((90, .10), (30, .028), (9, .006)): n = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), s); h += a * n / n.std()
    return h
def press(h, dx=0, dy=0, rot=0, depth=.42, crumble=0, seed=0):
    """one real press: wax under the key goes down to the key's underside, what is pushed out rises at the rim; pressing again smears what was there"""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, 1); M[0, 2] += dx * PX; M[1, 2] += dy * PX
    u = cv2.warpAffine(under(), M, (W, H), flags=cv2.INTER_LINEAR); axis = .0 + .40 - depth; t = np.where(u > 0, axis - u, 9).astype(np.float32); t[u <= .001] = 9
    cut = np.maximum(h - t, 0) * (u > .001); new = h - cut
    rim = cv2.GaussianBlur(cut, (0, 0), 9) * .55 + cv2.GaussianBlur(cut, (0, 0), 22) * .5; new += np.where(cut > 0, 0, rim)
    if crumble:
        near = cv2.GaussianBlur((cut > .01).astype(np.float32), (0, 0), 10); m = np.clip(near * 1.6, 0, 1) * crumble; new = new * (1 - m) + cv2.GaussianBlur(new, (0, 0), 5) * m
    return new.astype(np.float32)
def frame(h, w=540, ht=960, cam=(0, -11, 17), tgt=(0, -.3, 0), fov=.80, ap=.10, foc=None, spp=8, key=None, light=1., gloss=1., ns=16, seed=1, lp=None):
    """key = (x, y, z, rot_deg, tilt_deg) of the key's axis or None"""
    lp = LIGHT if lp is None else f32(lp); K = f32(key[:3] if key else (0, 0, 50)); a, b = np.radians(key[3:]) if key else (0, 0)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); R = f32((Rz @ Rx).ravel())
    h = np.ascontiguousarray(h, np.float32); I = np.zeros((H, W, 3), np.float32); lc = f32(LCOL * light)
    L.irr(P(h), W, H, F(EX), F(EY), P(lp), F(LRAD), P(lc), int(key is not None), P(K), P(R), ns, P(I))
    for c, (n, wd) in enumerate(((5, 16), (3, 8), (2, 4))): I[..., c] = .52 * cv2.GaussianBlur(I[..., c], (0, 0), n * .5) + .48 * cv2.GaussianBlur(I[..., c], (0, 0), wd)
    I = np.ascontiguousarray(I); o = np.zeros((ht, w, 3), np.float32); cam, tgt = f32(cam), f32(tgt); foc = foc or float(np.linalg.norm(cam - tgt))
    L.render(P(o), w, ht, P(cam), P(tgt), F(fov), F(ap), F(foc), spp, P(I), P(WAXC), F(gloss), seed); return o
def grade(o, ex=1.0, vig=.55):
    h, w = o.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 * 1.3 + (y / h - .5) ** 2) * 2; o = o * ex * (1 - vig * np.clip(r, 0, 1) ** 1.2)[..., None]
    b = cv2.GaussianBlur(np.maximum(o - .9, 0), (0, 0), w / 60); o = o + b * .5; o = (o * (2.51 * o + .03)) / (o * (2.43 * o + .59) + .14)
    return (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]

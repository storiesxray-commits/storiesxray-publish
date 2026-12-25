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
    s = np.clip(cv2.GaussianBlur((cut > .003).astype(np.float32), (0, 0), 3) * 4, 0, 1); new = new * (1 - s) + cv2.GaussianBlur(new, (0, 0), 1.7) * s      # the wall of a print is never a staircase
    if crumble:
        near = cv2.GaussianBlur((cut > .01).astype(np.float32), (0, 0), 10); m = np.clip(near * 1.6, 0, 1) * crumble; new = new * (1 - m) + cv2.GaussianBlur(new, (0, 0), 5) * m
    return new.astype(np.float32)
def frame(h, w=540, ht=960, cam=(0, -11, 17), tgt=(0, -.3, 0), fov=.80, ap=.10, foc=None, spp=8, key=None, light=1., gloss=1., ns=16, seed=1, lp=None, q=1.):
    """key = (x, y, z, rot_deg, tilt_deg[, roll_deg]) of the key's axis or None"""
    lp = LIGHT if lp is None else f32(lp); K = f32(key[:3] if key else (0, 0, 50)); a, b, g = np.radians((tuple(key[3:]) + (0,))[:3]) if key else (0, 0, 0)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Ry = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]]); R = f32((Rz @ Rx @ Ry).ravel())
    h = np.ascontiguousarray(h, np.float32); hs = h if q == 1 else np.ascontiguousarray(cv2.resize(h, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)); hH, hW = hs.shape; I = np.zeros((hH, hW, 3), np.float32); lc = f32(LCOL * light)
    L.irr(P(hs), hW, hH, F(EX), F(EY), P(lp), F(LRAD), P(lc), int(key is not None), P(K), P(R), ns, P(I))
    for c, (n, wd) in enumerate(((5, 16), (3, 8), (2, 4))): I[..., c] = .52 * cv2.GaussianBlur(I[..., c], (0, 0), n * .5 * q) + .48 * cv2.GaussianBlur(I[..., c], (0, 0), wd * q)
    if q != 1: I = cv2.resize(I, (W, H), interpolation=cv2.INTER_CUBIC); L.setmap(P(h), W, H)
    I = np.ascontiguousarray(I); o = np.zeros((ht, w, 3), np.float32); cam, tgt = f32(cam), f32(tgt); foc = foc or float(np.linalg.norm(cam - tgt))
    L.render(P(o), w, ht, P(cam), P(tgt), F(fov), F(ap), F(foc), spp, P(I), P(WAXC), F(gloss), seed); return o
def grade(o, ex=1.0, vig=.55):
    h, w = o.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 * 1.3 + (y / h - .5) ** 2) * 2; o = o * ex * (1 - vig * np.clip(r, 0, 1) ** 1.2)[..., None]
    b = cv2.GaussianBlur(np.maximum(o - .9, 0), (0, 0), w / 60); o = o + b * .5; o = (o * (2.51 * o + .03)) / (o * (2.43 * o + .59) + .14)
    return (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]
def keyhole(rgb, w=540, ht=960, face=(880, 470), px=.9, key=None, cam=(0, .1, 8.6), tgt=(0, -.35, 0), fov=.98, ap=.05, foc=8.6, spp=8, gain=1.25, seed=1, ky=.15, alpha=False):
    """rgb = one frame of the take (uint8). face = the point of the take in the centre of the round part. px = output pixels (at 1080 wide) per take pixel. key = (turn_rad, z of the tip) or None"""
    v = (rgb.astype(np.float32) / 255) ** 2.2 * gain * np.float32([1.05, 1.0, .90]); v = np.ascontiguousarray(v); b1 = np.ascontiguousarray(cv2.GaussianBlur(v, (0, 0), 14)); b2 = b1
    dist = cam[2] + 5.5; upp = 2 * np.tan(fov / 2) * dist / 1920; vs = upp and 1 / (upp * px)      # take pixels per world unit at the picture plane
    s = dist / cam[2]; cx, cy = cam[0] + (0 - cam[0]) * s, cam[1] + (1.05 - cam[1]) * s; h, W0 = v.shape[:2]; o = np.zeros((ht, w, 3), np.float32)
    y0, y1, x0, x1 = (int(max(k, 0)) for k in (face[1] - 330, face[1] + 420, face[0] - 330, face[0] + 330)); avg = f32(v[y0:y1, x0:x1].mean((0, 1)) * 1.5 + .05)
    if alpha: A = np.zeros((ht, w), np.float32); L.setalpha(P(A))
    L.hole(P(o), w, ht, P(v), P(b1), P(b2), W0, h, F(vs), F(face[0] - cx * vs), F(face[1] + cy * vs), P(avg), P(f32(cam)), P(f32(tgt)), F(fov), F(ap), F(foc), spp, int(key is not None), F(key[0] if key else 0), F(key[1] if key else 0), F(ky), seed)
    if alpha: L.setalpha(None)
    return (o, A) if alpha else o

def tunnel(w, ht, cz, hand=(.62, -1.6, -1.9), sig=(0, 0, 0), sigz=-31., lamps=(), voice=0., roll=0., fov=1.12, spp=6, seed=1):
    """hand = position from the camera; lamps: 1 red .. -1 mint (0 = off), two per rib"""
    o = np.zeros((ht, w, 3), np.float32); L.tunnel(P(o), w, ht, F(cz), F(roll), F(hand[0]), F(hand[1]), F(hand[2]), F(sigz), P(f32(sig)), P(f32(list(lamps) or [0])), len(lamps), F(voice), F(fov), spp, seed); return o

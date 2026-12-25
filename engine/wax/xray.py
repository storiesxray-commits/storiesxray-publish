"""The channel's mint X-ray for the lock and the wax (xr067). Everything is drawn in the world of the scene and projected with its camera, so it moves with the metal, never like a sticker."""
import numpy as np, cv2, wax as x
MINT = np.float32([.20, .86, .70]); HOT = np.float32([.75, 1.0, .95]); R0 = 110; HX, Y0, Y1 = 5.0, -6.5, 6.5; TW, TH = int(2 * HX * R0), int((Y1 - Y0) * R0); SH = 4
def homog(cam, tgt, fov, w, ht, z):
    """world plane at height z -> pixels of the frame"""
    C, T = np.array(cam, float), np.array(tgt, float); F = T - C; F /= np.linalg.norm(F); R = np.cross(F, [0, 1, .0001]); R /= np.linalg.norm(R); U = np.cross(R, F); k = np.tan(fov / 2)
    M = np.stack([R, -U, F]); K = np.array([[ht / 2 / k, 0, w / 2], [0, ht / 2 / k, ht / 2], [0, 0, 1]]); P = K @ M; o = P @ (np.array([0, 0, z]) - C); return np.stack([P[:, 0], P[:, 1], o], 1)
def _p(q): q = np.asarray(q, float); return np.int32(np.round(np.stack([(q[:, 0] + HX) * R0, (Y1 - q[:, 1]) * R0], 1) * (1 << SH)))
def _part(D, outer, dens, holes=(), edge=.35, r=.30, smooth=False):
    """a solid piece as film sees it: thin at its rounded border, dense in the middle; r = how round (world units)"""
    if smooth:      # closed curve through the points
        q = np.asarray(outer, float); n = len(q); t = np.linspace(0, n, n * 14, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        outer = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    p = np.asarray(outer); x0, y0 = (max(int(v), 0) for v in ((p[:, 0].min() + HX) * R0 - 8, (Y1 - p[:, 1].max()) * R0 - 8)); x1, y1 = int((p[:, 0].max() + HX) * R0 + 8), int((Y1 - p[:, 1].min()) * R0 + 8)
    m = np.zeros((TH, TW), np.uint8); cv2.fillPoly(m, [_p(outer)], 255, cv2.LINE_AA, SH)
    for h in holes: cv2.fillPoly(m, [_p(h)], 0, cv2.LINE_AA, SH)
    m = np.ascontiguousarray(m[y0:y1, x0:x1]); k = np.clip(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / (r * R0), 0, 1); k = cv2.GaussianBlur(np.sqrt(1 - (1 - k) ** 2), (0, 0), 1.6)
    rim = np.exp(-((k - .22) / .16) ** 2) * edge; D[y0:y1, x0:x1] += (dens * (.30 + .70 * k) + rim * dens ** .5 * .55) * (m / 255.)
def rect(x0, y0, x1, y1, r=.12, n=6):
    o = []
    for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): o += [(cx + r * np.cos(np.radians(a + 90 * i / n)), cy + r * np.sin(np.radians(a + 90 * i / n))) for i in range(n + 1)]
    return np.array(o)
def disc(cx, cy, r, n=48): a = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)
def rot(q, c, a): s, k = np.sin(a), np.cos(a); q = np.asarray(q) - c; return np.stack([q[:, 0] * k - q[:, 1] * s, q[:, 0] * s + q[:, 1] * k], 1) + c
_st = None
def lock(throw, lift):
    """density of the inside of the lock. throw 0..1 = how far the bolt is out, lift 0..1 = the levers raised by the key"""
    global _st
    if _st is None:
        _st = np.zeros((TH, TW), np.float32); c = rect(-2.75, -5.6, 2.35, 5.35, .35); _part(_st, c, .55, [rect(-2.62, -5.47, 2.22, 5.22, .28)], .3, r=.07); _part(_st, rect(-2.62, -5.47, 2.22, 5.22, .28), .035, edge=0, r=2.4)
        for px, py in ((-2.3, 4.9), (1.9, 4.9), (-2.3, -5.1), (1.9, -5.1)): _part(_st, disc(px, py, .24), .75, [disc(px, py, .09)], r=.12)
        a = np.radians(np.linspace(-215, -100, 40)); 
        for r in (1.98, 2.2): _part(_st, np.concatenate([np.stack([r * np.cos(a), 1.05 + r * np.sin(a)], 1), np.stack([(r + .09) * np.cos(a[::-1]), 1.05 + (r + .09) * np.sin(a[::-1])], 1)]), .45, r=.05)
        _part(_st, rect(2.62, 1.2, 4.95, 6.3, .1), .22, [rect(2.80, 3.12, 4.7, 4.52, .08)], r=.5)      # the strike in the door frame
    D = _st.copy(); e = 1.35 * throw; b = [(-2.4 + e, 3.2), (-.62 + e, 3.2), (-.45 + e, 3.62), (.25 + e, 3.62), (.42 + e, 3.2), (2.28 + e, 3.2), (2.42 + e, 3.32), (2.42 + e, 4.28), (2.28 + e, 4.4), (-2.4 + e, 4.4)]
    _part(D, b, .74, [rect(-2.17 + e, 3.86, -.60 + e, 4.12, .12)], r=.62, edge=.55); _part(D, disc(-.74, 3.99, .12), 1.5, r=.12)
    for i in range(3):
        an = np.radians(-3 - 2.6 * i + (15 + 2 * i) * lift); lv = np.array([(-2.35, 2.72), (-1.9, 2.62), (-.9, 2.72), (.1, 2.74), (1.1, 2.78), (1.75, 2.95), (1.72, 3.18), (1.0, 3.12), (-.9, 3.12), (-1.8, 3.12), (-2.35, 3.02)]) + (0, .10 * i); _part(D, rot(lv, (-2.12, 2.87), an), .42, r=.16, smooth=True)
    _part(D, disc(-2.12, 2.87, .17), 1.4, r=.17)
    u = np.linspace(0, 1, 160); top, bot = 5.05, 4.5; q = np.stack([-1.6 + 2.6 * u, bot + (top - bot) * (.5 + .5 * np.sin(u * 2 * np.pi * 9)) * (1 - .35 * lift)], 1); 
    for th, am in ((13, .28), (8, .35), (3, .45)):       # round wire: denser in its middle
        m = np.zeros((130, 380), np.uint8); q2 = np.int32(np.round((np.stack([(q[:, 0] + HX) * R0 - 340, (Y1 - q[:, 1]) * R0 - 130], 1)) * (1 << SH))); cv2.polylines(m, [q2], False, 255, th, cv2.LINE_AA, SH); D[130:260, 340:720] += m * (am / 255)
    return D
def hole2(X, Y):
    a = np.hypot(X, Y - 1.05) - 1.62; w = .60 + np.clip(.35 - Y, 0, 4) * .16; b = np.maximum((np.abs(X) - w) * .985, np.maximum(-(Y + 2.42), Y - 1.05)); return np.minimum(a, b)
_mask = None
def _add(o, col, a, dark): o *= (1 - dark)[..., None]; o += col * a[..., None]; return o
def on_lock(o, cam, tgt, p, throw, lift=0., blur=0., fov=.98):
    """p = 0 (line above the frame) .. 1 (line rests under the captions, 1590 px); everything above it is seen through. blur = how worn the memory of it is (world units)"""
    global _mask
    if p <= 0: return o
    ht, w = o.shape[:2]; u = np.tan(fov / 2) * cam[2]; top, bot = tgt[1] + u * 1.03, tgt[1] - u * (1590 - 960) / 960; line = top + (bot - top) * p; Hm = homog(cam, tgt, fov, w, ht, 0.); A = np.array([[1 / R0, 0, -HX], [0, -1 / R0, Y1], [0, 0, 1]])
    if _mask is None: X, Y = np.meshgrid(np.arange(TW) / R0 - HX, Y1 - np.arange(TH) / R0); _mask = np.clip((hole2(X, Y) - .40) / .10, 0, 1).astype(np.float32)
    Y = (Y1 - np.arange(TH) / R0)[:, None].astype(np.float32); rev = np.clip((Y - line) / .05, 0, 1) * _mask; D = lock(throw, lift)
    if blur > 0: q = max(int(blur * R0 / 6), 1); D = cv2.resize(cv2.GaussianBlur(cv2.resize(D, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA), (0, 0), blur * R0 / q), (TW, TH), interpolation=cv2.INTER_CUBIC).clip(0)
    D = D * rev
    L = np.exp(-((Y - line) / .030) ** 2) * (_mask * .9 + .1) + .10 * np.exp(-((Y - line) / .16) ** 2) * _mask
    img = cv2.warpPerspective(np.dstack([D, rev, np.broadcast_to(L, D.shape)]).astype(np.float32), Hm @ A, (w, ht), flags=cv2.INTER_AREA if w > 900 else cv2.INTER_LINEAR)
    d = 1 - np.exp(-1.15 * img[..., 0]); o *= (1 - .86 * img[..., 1])[..., None]; o += (MINT * (d ** 1.25)[..., None] * .62 + HOT * (d ** 4)[..., None] * .75); o += HOT * (img[..., 2] * 1.5)[..., None] * np.float32([.45, 1, .9]); return o
_dist = None
def dist():
    """signed distance (world units) to the outline of the key's print"""
    global _dist
    if _dist is None:
        m = (cv2.GaussianBlur((x.under() > .02).astype(np.float32), (0, 0), 1.5) > .5).astype(np.uint8); _dist = (cv2.distanceTransform(1 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)) / x.PX
    return _dist
def on_wax(o, cam, tgt, prints, line=None, grow=0., alpha=1., wd=.028, fov=.80, low=None):
    """prints = [(dx, dy, rot, strength)]: the outline of each press. line = height of the scan (above it is lit); grow = the outline opens like a voice"""
    if alpha <= 0: return o
    ht, w = o.shape[:2]; Hm = homog(cam, tgt, fov, w, ht, .06); tot = np.zeros((x.H, x.W), np.float32); Y = (np.arange(x.H, dtype=np.float32) / (x.H - 1) * 2 - 1)[:, None] * x.EY
    for dx, dy, r, s in prints:
        d = dist()
        if dx or dy or r: M = cv2.getRotationMatrix2D((x.W / 2, x.H / 2), r, 1); M[0, 2] += dx * x.PX; M[1, 2] += dy * x.PX; d = cv2.warpAffine(d, M, (x.W, x.H), borderValue=9.)
        g = d - grow; tot = np.maximum(tot, s * (np.exp(-(g / wd) ** 2) + .22 * np.exp(-(g / (wd * 5)) ** 2)))
    if line is not None: tot = tot * np.clip((Y - line) / .1, 0, 1); tot = np.maximum(tot, np.exp(-((Y - line) / .035) ** 2) + .25 * np.exp(-((Y - line) / .25) ** 2))
    A = np.array([[2 * x.EX / (x.W - 1), 0, -x.EX], [0, 2 * x.EY / (x.H - 1), -x.EY], [0, 0, 1]]); a = np.clip(cv2.warpPerspective(tot, Hm @ A, (w, ht), flags=cv2.INTER_LINEAR), 0, 1.2) * alpha
    if low: a = a * np.clip((low + .05 - np.arange(ht) / ht) / .06, 0, 1)[:, None]      # clear of the captions
    return _add(o, np.float32([.16, 1.05, .84]), a, np.clip(a * 1.1, 0, .92))

def ring(o, cam, tgt, grow, alpha, fov=.98):
    """the voice opens from the edge of the keyhole over the brass"""
    ht, w = o.shape[:2]; X, Y = np.meshgrid(np.arange(TW) / R0 - HX, Y1 - np.arange(TH) / R0); g = hole2(X, Y) - grow; m = (np.exp(-(g / .045) ** 2) + .25 * np.exp(-(g / .22) ** 2)).astype(np.float32)
    a = np.clip(cv2.warpPerspective(m, homog(cam, tgt, fov, w, ht, 0.) @ np.array([[1 / R0, 0, -HX], [0, -1 / R0, Y1], [0, 0, 1]]), (w, ht), flags=cv2.INTER_LINEAR), 0, 1.2) * alpha
    return _add(o, np.float32([.16, 1.05, .84]), a, np.clip(a, 0, .9))
def tally(o, cam, tgt, marks, mint=0., y0=3.36, y1=3.92, fov=.98):
    """marks scratched in the brass above the keyhole, five and five: marks[i] = 0..1 how much of it is there; the first one can glow mint"""
    if not any(m > 0 for m in marks): return o
    ht, w = o.shape[:2]; r = R0 * 2; D = np.zeros((int(1.2 * r), int(5.2 * r)), np.uint8); G = np.zeros_like(D); oy = y1 + .3; R_ = np.random.default_rng(4)
    for i, m in enumerate(marks):
        g, k = divmod(i, 5); x0 = -2.02 + 1.07 * g; j = R_.normal(0, .018, 4)
        a, b = ((x0 + .17 * k + j[0], y1 + j[1]), (x0 + .17 * k + .02 + j[2], y0 + j[3])) if k < 4 else ((x0 - .12, y0 + .10 + j[1]), (x0 + .66, y1 - .10 + j[3]))
        if m <= 0: continue
        e = (a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m); q = [tuple(int(v * 16) for v in ((p[0] + 2.6) * r, (oy - p[1]) * r)) for p in (a, e)]; cv2.line(D, q[0], q[1], 255, 9, cv2.LINE_AA, 4)
        if i == 0 and mint: cv2.line(G, q[0], q[1], 255, 9, cv2.LINE_AA, 4)
    M = homog(cam, tgt, fov, w, ht, 0.) @ np.array([[1 / r, 0, -2.6], [0, -1 / r, oy], [0, 0, 1]]); f = lambda im, dx=0, dy=0, s=0: cv2.warpPerspective(cv2.GaussianBlur(np.roll(im, (dy, dx), (0, 1)), (0, 0), s) if s else np.roll(im, (dy, dx), (0, 1)), M, (w, ht), flags=cv2.INTER_AREA).astype(np.float32) / 255
    d, hi = f(D), np.clip(f(D, 5, 6, 1.5) - f(D), 0, 1); o *= (1 - .80 * d)[..., None]; o += np.float32([.95, .66, .34]) * (hi * .55)[..., None] + np.float32([.42, .28, .13]) * (f(D, -2, -2, 2.) * d * .5)[..., None]
    if mint: g_ = f(G) + .5 * f(G, 0, 0, 16.); o += np.float32([.30, 1.25, 1.0]) * (g_ * mint)[..., None]
    return o

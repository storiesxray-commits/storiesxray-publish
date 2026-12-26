"""What is laid over the door: the mint X-ray of its lock and the see-through photographs (the memories). Everything lives in the world of the door and is projected with its camera."""
import os, sys, numpy as np, cv2
sys.path.insert(0, f"{os.path.dirname(os.path.abspath(__file__))}/../wax"); import xray as X
from xray import _part, rect, disc, homog, R0, HX, Y1, TW, TH, MINT, HOT, _p, SH
A0 = np.array([[1 / R0, 0, -HX], [0, -1 / R0, Y1], [0, 0, 1]]); _s = None
def inside(throw, ka):
    """density of the lock as film sees it: case, hub, levers, spring, and one big bolt that crosses the gap into the frame"""
    global _s
    if _s is None:
        _s = np.zeros((TH, TW), np.float32); c = rect(-1.05, -2.55, 1.86, 2.2, .2); _part(_s, c, .5, [rect(-.93, -2.43, 1.74, 2.08, .14)], .3, r=.07); _part(_s, rect(-.93, -2.43, 1.74, 2.08, .14), .05, edge=0, r=1.6); _part(_s, rect(1.86, -2.95, 2.0, 2.25, .04), .7, r=.08)
        for a, b in ((-.72, 1.84), (1.5, 1.84), (-.72, -2.2), (1.5, -2.2)): _part(_s, disc(a, b, .17), .8, [disc(a, b, .06)], r=.1)
        _part(_s, disc(0, .92, .46), .7, [rect(-.13, .79, .13, 1.05, .02)], r=.25); _part(_s, rect(.4, .72, 1.95, 1.12, .06), .55, r=.2)      # handle hub and latch
        _part(_s, rect(2.16, -1.72, 3.55, -.18, .08), .55, [rect(2.16, -1.50, 3.36, -.40, .05)], r=.1); _part(_s, rect(2.16, .55, 2.75, 1.3, .06), .45, [rect(2.16, .68, 2.62, 1.17, .04)], r=.1)
        u = np.linspace(0, 1, 160); q = np.stack([-.62 + 1.6 * u, -1.98 + .20 * np.sin(u * 2 * np.pi * 8)], 1); m = np.zeros((TH, TW), np.uint8); cv2.polylines(m, [_p(q)], False, 255, 8, cv2.LINE_AA, SH); _s += cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) * (.75 / 255)
    D = _s.copy(); e = 1.28 * throw; _part(D, [(-.55 + e, -1.36), (-.12 + e, -1.36), (0 + e, -1.16), (.34 + e, -1.16), (.46 + e, -1.36), (1.88 + e, -1.36), (1.95 + e, -1.29), (1.95 + e, -.61), (1.88 + e, -.54), (-.55 + e, -.54)], 1.25, r=.40, edge=.5)
    c, s = np.cos(ka), np.sin(ka); b = np.array([(-.10, .05), (-.10, -.72), (.10, -.72), (.10, .05)]); _part(D, np.stack([b[:, 0] * c - b[:, 1] * s, b[:, 0] * s + b[:, 1] * c - .95], 1), .9, r=.12); return D
def xray(o, cam, tgt, p, throw, ka=0., fov=.62, rest=1600, doubt=None, bare=None):
    """p 0..1: the mint line comes down from the top to rest (px at 1920); above it the door is seen through. doubt 0..1: the bolt in and the bolt out at the same time, more of one or of the other"""
    if p <= 0: return o
    ht, w = o.shape[:2]; H = homog(cam, tgt, fov, w, ht, -.15); T = np.hypot(*(np.array(cam[:2]) - tgt[:2])) ; y0 = max(proj(np.array([(-1.8, 2.31, .16)]), cam, tgt, fov, w, ht)[0, 1] * 1920 / ht, -30.); yy = y0 + (rest - y0) * min(p, 1); y = np.arange(ht, dtype=np.float32) * 1920 / ht; top = proj(np.array([(-1.8, 2.31, .16)]), cam, tgt, fov, w, ht)[0, 1]; rev = (np.clip((yy - y) / 6, 0, 1) * np.clip((np.arange(ht) - top) / 3, 0, 1))[:, None]
    yy = max(yy, 0) if yy > 0 else yy; I = inside(throw, ka) if doubt is None else inside(0., ka) * (1 - doubt) + inside(1., ka) * doubt; fl = cv2.INTER_AREA if w > 900 else cv2.INTER_LINEAR; W_ = lambda q, z: cv2.warpPerspective(q, homog(cam, tgt, fov, w, ht, z) @ A0, (w, ht), flags=fl); F = W_(I, -.10); E = _edges(I)
    sd_ = sum(W_(E, z) for z in (-.17, -.24, -.31, -.38, -.45)) * .24; d = F * .74 + sd_ * np.exp(-1.6 * F) + W_(I, -.52) * .16 * np.exp(-1.2 * F)      # parts have a front, sides that turn with the lens, and a back
    d = (1 - np.exp(-1.15 * d)) * rev
    if bare is not None: o = o * (1 - rev)[..., None] + bare * rev[..., None]      # what is in front of the lock (a key) is only seen as its inside
    o *= (1 - .84 * rev)[..., None]; o += MINT * (d ** 1.2)[..., None] * .72 + HOT * (d ** 4)[..., None] * .70 + np.float32([.004, .020, .017]) * rev[..., None]
    if p < 1.001: l = (np.exp(-((y - yy) / 5) ** 2) * 1.6 + .12 * np.exp(-((y - yy) / 26) ** 2))[:, None, None]; o += HOT * np.float32([.45, 1, .9]) * l * min(p * 14, 1)
    return o
def _edges(I): b = cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); g = np.hypot(cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3)); return cv2.resize(np.clip(g * .55, 0, 1.2), (I.shape[1], I.shape[0]))
def ring(o, cam, tgt, c, grow, a, fov=.62):
    ht, w = o.shape[:2]; X_, Y_ = np.meshgrid(np.arange(TW // 2) / R0 * 2 - HX, Y1 - np.arange(TH // 2) / R0 * 2); g = np.hypot(X_ - c[0], Y_ - c[1]) - grow; m = (np.exp(-(g / .05) ** 2) + .22 * np.exp(-(g / .25) ** 2)).astype(np.float32); S2 = np.array([[2 / R0, 0, -HX], [0, -2 / R0, Y1], [0, 0, 1]])
    k = np.clip(cv2.warpPerspective(m, homog(cam, tgt, fov, w, ht, .1) @ S2, (w, ht)), 0, 1.2) * a; o *= (1 - np.clip(k, 0, .85))[..., None]; o += np.float32([.16, 1.05, .84]) * k[..., None]; return o
def quad(c, sz, rot=0., yaw=0., pitch=0.):
    """corners of a photo: centre (x, y, z), half sizes, turns in degrees"""
    a, b, g = np.radians([rot, yaw, pitch]); q = np.array([(-sz[0], sz[1], 0), (sz[0], sz[1], 0), (sz[0], -sz[1], 0), (-sz[0], -sz[1], 0)], float)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Rx = np.array([[1, 0, 0], [0, np.cos(g), -np.sin(g)], [0, np.sin(g), np.cos(g)]]); return (Rz @ Ry @ Rx @ q.T).T + c
def proj(q, cam, tgt, fov, w, ht):
    C, T = np.array(cam, float), np.array(tgt, float); F = T - C; F /= np.linalg.norm(F); R = np.cross(F, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, F); d = q - C; z = np.maximum(d @ F, .3); k = np.tan(fov / 2); return np.float32(np.stack([w / 2 + (d @ R) / z * ht / 2 / k, ht / 2 - (d @ U) / z * ht / 2 / k], 1))
_b = {}
def border(w, h, m, r):
    """(picture window, body of the film, its bright cut edge) of a w x h photo with a margin of m px"""
    k = (w, h, m, r)
    if k not in _b:
        def rr(x0, y0, x1, y1, r, v=255):
            a = np.zeros((h, w), np.uint8); p = lambda x, y: (int(x), int(y)); cv2.rectangle(a, p(x0 + r, y0), p(x1 - r, y1), v, -1); cv2.rectangle(a, p(x0, y0 + r), p(x1, y1 - r), v, -1)
            for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(a, p(cx, cy), int(r), v, -1, cv2.LINE_AA)
            return a.astype(np.float32) / 255
        body = rr(1, 1, w - 2, h - 2, r); win = rr(m, m, w - m, h - m, max(r - m // 2, 3)); e = max(w // 260, 2); inn = rr(1 + e, 1 + e, w - 2 - e, h - 2 - e, r - e); _b[k] = (win, body, np.clip(body - inn, 0, 1))
    return _b[k]
def stack(o, films, cam, tgt, fov=.62, dim=.985):
    """films = [dict(img = linear picture, q = quad, a = 0..1 presence, gl = moving light on its surface)], back to front. Light goes through all of them, so every picture weighs the same: a pile of almost equal photos is a blur"""
    if not films: return o
    ht, w = o.shape[:2]; lo = np.log(np.maximum(o, .004)); S = lo.copy(); N = np.ones((ht, w), np.float32); add = np.zeros((ht, w), np.float32); B = np.zeros((ht, w), np.float32)
    for f in films:
        im = f["img"]; h0, w0 = im.shape[:2]; m = int(w0 * .045); win, body, edge = border(w0, h0, m, int(w0 * .05)); scr = proj(f["q"], cam, tgt, fov, w, ht)
        if scr[:, 1].max() < -40 or scr[:, 1].min() > ht + 40 or scr[:, 0].max() < -40 or scr[:, 0].min() > w + 40: continue
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w0, 0), (w0, h0), (0, h0)]), scr); fl = cv2.INTER_AREA if w0 > np.ptp(scr[:, 0]) * 1.3 else cv2.INTER_LINEAR; a = f.get("a", 1.); W_ = lambda q: cv2.warpPerspective(q, M, (w, ht), flags=fl)
        bd = W_(body) * a; wn = W_(win) * a; I = W_(np.log(np.maximum(im, .004)) * win[..., None]); S += I * a * f.get("wt", 1.); N += wn * f.get("wt", 1.); ed = W_(edge) * a
        sh = cv2.GaussianBlur(cv2.warpPerspective(cv2.resize(body, (w0 // 4, h0 // 4)), np.diag([.25, .25, 1]) @ M @ np.diag([4, 4, 1.]), (w // 4, ht // 4)), (0, 0), max(w / 270, 1)); sh = cv2.resize(np.roll(sh, (int(ht * .0035), int(w * .006)), (0, 1)), (w, ht)); B = 1 - (1 - B) * (1 - .30 * a * sh * (1 - bd))
        x, y = np.meshgrid(np.linspace(0, 1, w0 // 4), np.linspace(0, 1, h0 // 4)); g = f.get("gl", -1.); st = (.030 + .22 * np.exp(-(((x * .8 + y * .55) - g) / .085) ** 2) + .07 * np.exp(-(((x * .8 + y * .55) - g - .22) / .035) ** 2)).astype(np.float32) * cv2.resize(body, (w0 // 4, h0 // 4)); gg = cv2.warpPerspective(st, M @ np.diag([4, 4, 1.]), (w, ht)); add = np.maximum(add, gg * a) + ed * .30 + (bd - wn).clip(0) * .19
    k = N[..., None]; r = np.exp(S / k); r = r * (dim ** (N - 1))[..., None]; r *= (1 - B)[..., None]; return r + add[..., None] * np.float32([.93, 1., .98])

_h = None
def hand(o, cam, tgt, dx, a, fov=.62):
    """the shadow of a hand that points at the keyhole falls on the door. dx = how far from pointing it still is"""
    global _h
    if a <= 0: return o
    r = 60; ox, oy, W0, H0 = -9., 2., 12, 9
    if _h is None:
        m = np.zeros((H0 * r, W0 * r), np.uint8); p = lambda x, y: (int((x - ox) * r * 16), int((oy - y) * r * 16)); L = lambda a, b, t: cv2.line(m, p(*a), p(*b), 255, max(int(t * r), 1), cv2.LINE_AA, 4)
        for i in range(24): u = i / 23; L((-9.4 + 6.2 * u, -4.55 + 2.85 * u), (-9.4 + 6.2 * min(u + .05, 1), -4.55 + 2.85 * min(u + .05, 1)), 1.75 - .55 * u)
        L((-3.25, -1.74), (-2.75, -1.55), .82); cv2.ellipse(m, p(-2.32, -1.40), (int(.66 * r * 16), int(.50 * r * 16)), -14, 0, 360, 255, -1, cv2.LINE_AA, 4)
        L((-2.0, -1.20), (-1.42, -1.08), .33); L((-1.42, -1.08), (-.92, -1.005), .285); L((-.92, -1.005), (-.50, -.965), .235); L((-2.5, -1.08), (-2.05, -.74), .30); L((-2.05, -.74), (-1.70, -.70), .235)
        for x, y, q in ((-1.72, -1.42, .21), (-1.76, -1.66, .205), (-1.92, -1.86, .18)): cv2.circle(m, p(x, y), int(q * r * 16), 255, -1, cv2.LINE_AA, 4)
        _h = m
    ht, w = o.shape[:2]; m = cv2.GaussianBlur(_h, (0, 0), 3.2 + 7 * min(abs(dx) / 3, 1)); k = cv2.warpPerspective(m, homog(cam, tgt, fov, w, ht, .02) @ np.array([[1 / r, 0, ox + dx], [0, -1 / r, oy + dx * .45], [0, 0, 1]]), (w, ht)).astype(np.float32) / 255
    return o * (1 - np.float32([.70, .73, .76]) * (k * a)[..., None])

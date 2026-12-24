"""Puts OUR screen on a real green-screen phone (REALISMO.md). Works on a real take, keeps the fingers in front and the glass reflections.
  see videos/xr063-left-on-read/hyperframes/make_plates.py for a full example
Steps per frame: green key -> the 4 corners of the screen, followed even while a hand hides part of them -> our UI warped in -> spill removed."""
import cv2, numpy as np
from scipy.optimize import least_squares

def green(f):
    """soft key 0..1 of the green screen (float32)"""
    b, g, r = [c.astype(np.float32) for c in cv2.split(f)]
    return np.clip((g - np.maximum(r, b) - 28) / 60, 0, 1)

def order(q):
    """top-left, top-right, bottom-right, bottom-left of an upright phone"""
    q = np.array(q, np.float32); y = q[np.argsort(q[:, 1])]; t, b = y[:2], y[2:]
    return np.float32([t[np.argmin(t[:, 0])], t[np.argmax(t[:, 0])], b[np.argmax(b[:, 0])], b[np.argmin(b[:, 0])]])

def corners(k):
    """quad of a fully visible screen: lines fitted to the 4 sides (rounded corners do not pull them)"""
    m = (k > .5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0].astype(np.float32)
    r = order(cv2.boxPoints(cv2.minAreaRect(c))); L = []
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]; d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); s = (c - a) @ d; h = np.abs((c - a) @ n); W = np.linalg.norm(b - a)
        p = c[(s > .15 * W) & (s < .85 * W) & (h < .09 * W + 14)]; vx, vy, x0, y0 = cv2.fitLine(p, cv2.DIST_HUBER, 0, .01, .01).ravel(); L.append((np.array([x0, y0]), np.array([vx, vy])))
    out = []
    for i in range(4):
        (p, u), (q, v) = L[i - 1], L[i]; t = np.linalg.solve(np.array([u, -v]).T, q - p); out.append(p + u * t[0])
    return np.float32(out)

def follow(k, prev, ref):
    """quad on a frame where hands may hide part of the screen: moves/turns/scales the reference quad onto the visible straight borders"""
    m = (k > .5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs or cv2.contourArea(max(cs, key=cv2.contourArea)) < 4000: return prev, 0.0
    c = max(cs, key=cv2.contourArea)[:, 0].astype(np.float32)[::4]; cen = ref.mean(0)
    def quad(v): a, s = v[2], np.exp(v[3]); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) * s; return (ref - cen) @ R.T + cen + v[:2] * 100
    def dist(q):
        D = []
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; d = b - a; l = np.linalg.norm(d); d = d / l; n = np.array([-d[1], d[0]]); s = np.clip((c - a) @ d, 0, l); D.append(np.linalg.norm(c - (a + s[:, None] * d), axis=1))
        return np.min(D, 0)
    H, _ = cv2.estimateAffinePartial2D(ref, prev); v0 = [0, 0, 0, 0]
    if H is not None: s = np.hypot(H[0, 0], H[1, 0]); v0 = [*((prev.mean(0) - cen) / 100), np.arctan2(H[1, 0], H[0, 0]), np.log(s)]
    r = least_squares(lambda v: dist(quad(v)), v0, loss="cauchy", f_scale=2.0); q = np.float32(quad(r.x)); return q, float((dist(q) < 4).mean())

def smooth(Q, s=1.2):
    Q = np.array(Q); n = len(Q); r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); P = np.pad(Q, ((r, r), (0, 0), (0, 0)), "edge")
    return np.stack([(P[i:i + 2 * r + 1] * k[:, None, None]).sum(0) for i in range(n)]).astype(np.float32)

def put(f, q, ui, k=None, glow=.35, gain=1.0):
    """f: BGR frame (already graded), q: quad, ui: BGR screen image, k: green key of the ORIGINAL frame"""
    h, w = f.shape[:2]; uh, uw = ui.shape[:2]; c = q.mean(0); q = c + (q - c) * 1.012
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [uw, 0], [uw, uh], [0, uh]]), np.float32(q)); s = cv2.warpPerspective(ui, H, (w, h), flags=cv2.INTER_AREA).astype(np.float32) * gain
    a = cv2.GaussianBlur(k, (0, 0), 1.1)[..., None]; out = f.astype(np.float32) * (1 - a) + s * a
    if glow:                                                       # the lit screen spills softly on what is around it
        g = cv2.resize(s * a, (w // 8, h // 8), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(g, (0, 0), 26); out += cv2.resize(g, (w, h)) * glow
    return np.clip(out, 0, 255).astype(np.uint8)

def despill(f):
    b, g, r = cv2.split(f); return cv2.merge([b, np.minimum(g, cv2.addWeighted(cv2.max(r, b), .85, cv2.min(r, b), .15, 4)), r])

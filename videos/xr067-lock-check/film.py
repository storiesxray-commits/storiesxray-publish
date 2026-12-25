"""xr067 film: one function of time. python3 film.py <takes folder> <out folder> <width> <fps> <spp> [t0 t1 | still t t t]
First cut: 432 px. Final: the same file at 1080, 60 fps."""
import sys, os, json, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{D}/../../engine/wax"); sys.path.insert(0, f"{D}/../../engine/flesh"); import wax as x, xray as xr
from smooth import flows, between
FT, OUT, W, FPS, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); H = W * 16 // 9; NS, IQ = (6, .34) if W < 700 else (10, .6); os.makedirs(OUT, exist_ok=True)
_t = f"{D}/../../out/xr067-lock-check/timing.json"; TM = json.load(open(_t if os.path.exists(_t) else f"{D}/timing.json")); S = TM["sentences"]; TOT = TM["total"]
def wd(i, k): return S[i]["words"][k]["s"]
def e(a, b, t): u = np.clip((t - a) / (b - a), 0, 1); return float(u * u * u * (u * (6 * u - 15) + 10))
def mixv(a, b, k): return tuple(np.array(a) * (1 - k) + np.array(b) * k)
_c = {}
def _raw(name, n):
    c = _c.setdefault(name, [cv2.VideoCapture(f"{FT}/{name}.mp4"), -9, {}]); n = min(max(n, 0), int(c[0].get(7)) - 2)
    if n not in c[2]:
        if n != c[1] + 1: c[0].set(1, n)
        ok, f = c[0].read(); c[1] = n; c[2] = {k: q for k, q in c[2].items() if abs(k - n) < 2}
        if not ok: raise SystemExit(f"{name}: frame {n} cannot be read")
        c[2][n] = f
    return n, c[2][n]
_f = {}
def take(name, t):
    """the take at any instant: true in-between pictures by optical flow, never a repeated frame"""
    t = float(t); _raw(name, 0) if name not in _c else 0; p = t * _c[name][0].get(5); n = int(p); u = p - n; n, a = _raw(name, n)
    if u < .04: return a[..., ::-1]
    _, b = _raw(name, n + 1); k = (name, n)
    if k not in _f: _f.clear(); _f[k] = flows(a, b)
    return between(a, b, u, _f[k])[..., ::-1]
def curve(img, gam, foot=None):
    """contrast of a take; foot = (y0, y1): the picture falls into the dark between those rows"""
    o = cv2.LUT(np.ascontiguousarray(img), np.uint8([255 * (i / 255) ** gam for i in range(256)]))
    if foot: k = np.clip(1 - (np.arange(o.shape[0]) - foot[0]) / (foot[1] - foot[0]), .10, 1)[:, None, None]; o = (o * k).astype(np.uint8)
    return o
HER, OUTW, FIRE = "woman-leaving-the-house-5furkonqu1", "woman-leaving-house-with-suitcase-t1lrgumuga", "lighting-up-the-stove-aifxrclsfa"
def turn(t, a, d=.5): return e(a, a + d, t)
def lin(a, b, t): u = np.clip((t - a) / (b - a), 0, 1); return .65 * u + .35 * e(a, b, t)      # a camera that is never still
def sweep(t, a, b, d=.7): return e(a, a + d, t) * (1 - e(b - d, b, t))
def sd(t): return int(t * 24) % 89 + 1      # living grain, 24 times a second
def kh(t, img, face, key=None, push=0, px=.9, gain=1.25, ty=-.92, ray=None, marks=None, mint=0, voice=None, dive=0):
    """the lock. push = how much closer than 8.6 the lens is; dive 0..1 = the lens goes through the hole. ray = (how far down the mint line is 0..1, bolt, levers, blur)"""
    d = 8.6 - push; q = dive * dive * (3 - 2 * dive); D = np.exp(np.log(d) * (1 - q) + np.log(.30) * q); m = 1 - (1 - q) ** 2
    cam = (.10 * np.sin(t * .9) + .05 * np.sin(t * 1.7 + 1), .16 + .06 * np.sin(t * .7 + 2), d); tgt = (cam[0] * .3, ty + .5 * push / 2.4, 0); cam = (cam[0] * (1 - m), cam[1] * (1 - m) + 1.05 * m, D); tgt = (tgt[0] * (1 - m), tgt[1] * (1 - m) + 1.05 * m, 0)
    ky = .15 - 6.5 * np.clip((-2.4 - key[1]) / 6, 0, 1) ** 1.2 if key else 0
    o, A = x.keyhole(img, W, H, face=face, key=key, px=px * 14.1 / (d + 5.5), gain=gain, spp=SPP, cam=cam, tgt=tgt, foc=D, ky=ky, seed=sd(t), alpha=True)
    if ray: o = xr.on_lock(o, cam, tgt, *ray)
    if marks: o = xr.tally(o, cam, tgt, marks, mint)
    if voice and 0 < voice < 1: o = xr.ring(o, cam, tgt, .06 + 4.2 * voice, min(voice * 9, 1) * (1 - voice) ** 1.3)
    return o, 1.15, .35, A
# ---- the wax and its history: every press is real
B = x.base(); Q = np.random.default_rng(3); P1 = wd(4, 12) - .05; p0 = wd(5, 0) + .12; PR = [p0, p0 + .64, p0 + 1.16, p0 + 1.74]; OFF = [(0, 0, 0)] + [(*Q.normal(0, .17, 2), Q.normal(0, 2.4)) for _ in PR]; HIST = [B]
soft = lambda h: cv2.GaussianBlur(h, (0, 0), 2.6)      # no staircase in the wall of a print
for i, (dx, dy, r) in enumerate(OFF): h = x.press(HIST[-1], dx, dy, r, .42 + .01 * i, crumble=.75 if i else 0); HIST.append(soft(h) if i < 1 else cv2.GaussianBlur(h, (0, 0), 2.6 + 1.2 * i))
WORN = cv2.GaussianBlur(HIST[-1], (0, 0), 7); F0 = HIST[0]; DEEP = soft(x.press(B, 0, 0, 0, .52)); FAINT = cv2.GaussianBlur(x.press(B, .1, .1, -3, .17), (0, 0), 6)
def pressing(t, times, hist, off, top=3.1, dep=.42):
    """key height and wax at time t: falls with weight, rests, lifts tacky and leaves the picture together with its shadow"""
    for i, a in enumerate(times):
        end = i in (0, len(times) - 1); up = 1.0 if i == len(times) - 1 else .62 if end else .20; hi = top if end or (i == 1 and t < a) else 1.7; dn = 2.6 if i == 0 else .42 if i == 1 else .24
        if t < a + (up + .06):
            k = e(a - dn, a, t) if t < a else 1 - e(a + .08, a + up + .06, t); z = hi + (.40 - dep - hi) * k; dx, dy, r = off[i]
            if t < a and z < .4 + .12: h = x.press(hist[i], dx, dy, r, max(.40 - z, .001))
            else: h = hist[i] if t < a else hist[i + 1]
            far = 4.2 if i == 0 and t < a else 17. if i == len(times) - 1 and t >= a else 9.5 if i == 0 or (i == 1 and t < a) else .9
            if t < a and i: X0, Y0, R0 = off[i - 1]; X, Y, R = X0 + (dx - X0) * k, Y0 + (dy - Y0) * k, R0 + (r - R0) * k
            else: X, Y, R = dx, dy, r
            return h, (X, Y + far * (1 - k), z, -R, 7 * (1 - k))
    return hist[len(times)], None
def wx(t, h, key, cam, tgt=(0, -.3, 0), light=1., lp=None, ex=1.0, ray=None): o = x.frame(h, W, H, cam=cam, tgt=tgt, key=key, spp=SPP, ns=NS, q=IQ, light=light, lp=lp, seed=sd(t)); return (xr.on_wax(o, cam, tgt, **ray) if ray else o), ex, .5, None
def tunnel(t, a, b):
    """the keyway is a railway tunnel. The driver points, says it, the signal answers; then 20 red lamps = the mistakes, 17 go out"""
    pt, say = wd(11, 3), wd(11, 8); up = e(pt - .55, pt + .12, t) * (1 - e(wd(11, 17) + .1, wd(11, 19), t)); on = e(pt + .15, pt + .55, t); v = (t - say) / 1.5
    d0 = wd(11, 23); ord_ = np.random.default_rng(8).permutation(20); L = []
    for k in range(20): r = int(np.where(ord_ == k)[0][0]); base = e(wd(11, 19) + .03 * k, wd(11, 21) + .03 * k, t); L.append(base if r >= 17 else base * (1 - 2 * e(d0 + .10 * r, d0 + .10 * r + .30, t)))
    cz = 1.2 - 5.2 * (t - a) / (b - a) - 1.6 * e(a, a + 1.6, t); jog = .02 * np.sin(t * 5.1)
    return x.tunnel(W, H, cz, hand=(.46 - .10 * up + .015 * np.sin(t * 2), -2.75 + 2.0 * up + jog, -1.95 - .35 * up), sig=tuple(np.float32([1.3, .12, .06]) * (1 - on) + np.float32([.35, 1.25, 1.0]) * on), lamps=L, sigz=-17.5, voice=v if 0 < v < 1 else 0, spp=SPP, seed=sd(t)), 1.25, .35, None
st = lambda i, d: S[i]["words"][0]["s"] - d
CUT = [0, st(4, .25), st(6, .2), wd(6, 12) - .2, st(7, .2), wd(7, 6) - .15, st(8, .15), st(10, .25), st(11, .15), st(12, .2), st(13, .15), st(14, .3), TOT]
NAME = "s01 s02 s03 s04 s05 s05b s06 s07 s08 s09 s10 s11".split()
IN, BACK = .62, .60; WAY = {1: "in", 3: "in", 4: "back", 6: "in", 7: "back", 8: "in", 10: "in"}      # cut index -> the lens goes in through the keyhole, or comes back out of it
R2, R3 = wd(1, 3) - .42, wd(2, 1) + .30; PT = wd(13, 1) + .05; BL = wd(6, 20); STK = wd(9, 6) - .10; ONCE = wd(10, 9)
def back(t): return sweep(t, R2 - .25, CUT[1] + 2, .9)
def look(t):   # the same bolt, three times: less clear each time
    if t < 2.2: return .001 + sweep(t, -.32, 2.15, .8), e(.45, .72, t), e(.30, .6, t) * (1 - e(.66, .9, t)), 0
    if t < R3 - .02: return sweep(t, R2, R2 + 1.75, .6), 1, 0, .045
    return sweep(t, R3, wd(3, 2) + .25, .6), 1, 0, .045 + .22 * e(wd(2, 4), wd(2, 5) + .5, t) + .05 * np.sin(t * 3) * e(wd(3, 0), wd(3, 1), t)
def visit(t, t0, t1): return (1.45 * turn(t, t0 + .75, .55) * (1 - turn(t, t1 - 1.05, .4)), -9 + 9.7 * e(t0, t0 + .8, t) - 9.7 * e(t1 - .7, t1, t)) if t0 <= t <= t1 else None
def s01(t, a, b, dive=0):
    k = visit(t, -.42, 2.75) or visit(t, wd(2, 1) - .55, S[2]["words"][-1]["e"] + .75)
    return kh(t, take(HER, 6.2 + t * .62), (925 - 45 * e(0, 4.5, t), 487 - 12 * e(0, 3, t)), k, push=-2.1 * (1 - e(.9, 2.6, t)) - 2.0 * back(t), ty=-.92 + .95 * (1 - e(.9, 2.6, t)) + .9 * back(t), ray=look(t), dive=dive)
def s02(t, a, b, dive=0):
    h, k = pressing(t, [P1] + PR, HIST, OFF); s0 = wd(4, 14) + .10
    return wx(t, h, k, mixv((.4, -11.9, 18.0), (.2, -12.1, 16.2), lin(a, b, t)), (.35, -1.85 - .3 * e(P1, b, t), 0), ray=dict(prints=[(0, 0, 0, 1)], line=7 - 14.5 * e(s0, s0 + .85, t), alpha=1 - e(s0 + .9, s0 + 1.4, t), low=.70) if s0 < t < s0 + 1.45 else None)
def s03(t, a, b, dive=0):   # it catches fire on "tested"; then every look is a mark
    c0, c1 = wd(6, 6) - .05, wd(6, 11) + .15; n = 20 * lin(c0, c1, t); return kh(t, curve(take(FIRE, 3.25 + (t - wd(6, 1)) * .9), 1.0, (660, 800)), (895, 520), None, px=.72, gain=1.5, push=-1.0 + .2 * lin(a, b, t), ty=-.27, marks=[float(np.clip(n - i, 0, 1)) for i in range(20)], dive=dive)
def s04(t, a, b, dive=0):
    k = lin(a, b, t); r = wd(6, 15); return wx(t, WORN, None, mixv((.9, -11.4, 13.2), (-.2, -10.0, 7.6), k), mixv((.55, -1.3, 0), (.95, -3.2, 0), k), light=1 - .30 * e(wd(6, 24), b, t), lp=(7.5 - 3 * k, 9.5, 5.2 - 1.5 * k),
        ray=dict(prints=[(0, 0, 0, .95 * e(r, r + .4, t))] + [(*q, .75 * e(BL + .20 * i, BL + .20 * i + .25, t)) for i, q in enumerate(OFF[1:])], alpha=1, wd=.024, low=.70) if t > r else None)
def s05(t, a, b, dive=0):   # her hand goes back to the lock, and the X-ray of it wears away
    u = np.clip((t - a) / (b - a), 0, 1); g = wd(7, 2) - .1; return kh(t, curve(take(HER, 2.1 - 1.9 * u ** .8), .86), (1560 - 20 * u, 930 - 240 * u), None, px=.86, push=-1.9 + .3 * u, ty=-.02, gain=1.6, ray=(e(g - .25, g + .35, t) * (1 - e(b - .5, b, t)), 1, 0, .06 + .75 * e(wd(7, 3), wd(7, 5) + .5, t) ** 1.5), dive=dive)
def s05b(t, a, b, dive=0): u = (t - a) / (b - a); k = e(a + 1.2, b, t); return kh(t, take(HER, 12.7 + 3.35 * np.clip(u, 0, 1.2)), (850 - 40 * k, 505 + 45 * k), None, push=-1.6 + 1.9 * lin(a, b, t), ty=-.10 - .82 * lin(a, b, t), dive=dive)
def s06(t, a, b, dive=0):   # the key turns like a machine and never touches; then one careless touch that does not hold
    out = e(wd(8, 14) + .1, wd(8, 15) + .35, t); cam, tgt = mixv((.3, -11.2, 14.6), (-.5, -12.6, 17.2), lin(a, b, t)), (.25, -2.15, .4); h, ray = F0, None; tr = 360 * e(wd(8, 7) - .1, wd(8, 12) + .2, t)
    key = (.1, .3 + 16 * out, 2.2 + .22 * np.sin(t * 2.1) + 1.5 * out, 0, 5, tr) if out < 1 else None
    n0 = wd(8, 15) - .05
    if n0 < t < n0 + 1.05: ray = dict(prints=[], line=7 - 15 * e(n0, n0 + .8, t), alpha=1 - e(n0 + .75, n0 + 1.05, t), low=.70)
    if t > STK - .75:
        k = e(STK - .75, STK, t) * (1 - e(STK + .12, STK + .85, t)); far = 9.5 if t < STK else 17; z = 3.1 + (.40 - .17 - 3.1) * k; key = (.1, .1 + far * (1 - k), z, 3, 7 * (1 - k), 0) if t < STK + .86 else None
        m = e(STK - .04, STK + .02, t) * (1 - e(STK + .30, STK + 1.15, t)); h = F0 + (FAINT - F0) * m
    return wx(t, h, key, cam, tgt, ray=ray)
def s07(t, a, b, dive=0):   # twenty marks go, one stays
    w0 = wd(10, 6); gone = e(w0, ONCE + .25, t); m = [float(1 - np.clip(gone * 19 - (19 - i), 0, 1)) for i in range(20)]; return kh(t, take(OUTW, 8.2 + (t - a) * 1.0), (930, 500), None, px=.95, gain=1.35, push=-1.0 + .5 * lin(a, b, t), ty=-.27, marks=m, mint=e(ONCE, ONCE + .3, t), dive=dive)
def s08(t, a, b, dive=0): return tunnel(t, a, b)
def s09(t, a, b, dive=0):   # her arm goes to the lock on "point"; the voice opens from the hole on "say it"
    return kh(t, take(OUTW, 14.75 + 1.45 * e(a, wd(12, 5), t) + .16 * (t - a)), (745, 640), None, px=.98, gain=1.45, push=-.6 + .9 * lin(a, b, t), voice=(t - wd(12, 7)) / 1.3, dive=dive)
def s10(t, a, b, dive=0):
    if t < PT: k = e(a - .5, PT, t); z = 3.4 + (.40 - .52 - 3.4) * k; h = x.press(B, 0, 0, 0, max(.40 - z, .001)) if z < .5 else B; key = (0, 0, z, 0, 9 * (1 - k)); h = soft(h) if z < .5 else h
    else: h = DEEP; L = e(wd(13, 4) + .1, wd(13, 7) + .15, t); key = (0, 17 * L, -.12 + 3.4 * L, 0, 10 * L) if L < 1 else None
    sy = (t - wd(13, 2)) / 1.0; return wx(t, h, key, mixv((-.4, -12.8, 17.6), (.5, -11.6, 14.8), lin(a, b, t)), (.3, -1.95, 0), light=1.05, ray=dict(prints=[(0, 0, 0, 1)], grow=.10 + 3.2 * sy, alpha=min(sy * 7, 1) * (1 - sy) ** 1.3, wd=.05, low=.70) if 0 < sy < 1 else None)
def s11(t, a, b, dive=0):   # the bolt shoots, the door closes behind her, the hall is empty and she did not look back
    u = np.clip((t - a) / (b - a), 0, 1); q = 1 - (1 - np.clip(u * 1.1, 0, 1)) ** 3; return kh(t, take(OUTW, 17.3 + 4.1 * u ** .9), (735, 600), None, px=.95, gain=1.4, push=-1.2 - 1.6 * q, ty=-.55 + .65 * q, ray=(1 - e(b - .95, b - .15, t), e(a + .10, a + .27, t), 0, 0), dive=dive)
SHOT = [s01, s02, s03, s04, s05, s05b, s06, s07, s08, s09, s10, s11]
def over(P, I, k, v):
    """the next world seen through the hole of this one"""
    a = (P[3] * k)[..., None]; return P[0] * P[1] * (1 - a) + I[0] * I[1] * a, 1., P[2] * (1 - v) + I[2] * v
def frame(t):
    n = max(i for i, c in enumerate(CUT[:-1]) if t >= c - 1e-6); g = lambda i, **q: SHOT[i](t, CUT[i], CUT[i + 1], **q); w = WAY.get(n + 1); c = CUT[n + 1]
    if w == "in" and t > c - IN: u = (t - c + IN) / IN; return over(g(n, dive=u), g(n + 1), e(0, .62, u), u)
    if w == "back" and t > c - BACK: u = (c - t) / BACK; return over(g(n + 1, dive=u), g(n), 1, 1 - u)
    if WAY.get(n) == "back" and t < CUT[n] + .34: return over(g(n), g(n - 1), 1 - e(CUT[n], CUT[n] + .34, t), 0)
    return g(n)[:3]
if __name__ == "__main__":
    if sys.argv[6:7] == ["still"]: T = [float(q) for q in sys.argv[7:]]
    elif sys.argv[6:7] == ["part"]: n, of = int(sys.argv[7]), int(sys.argv[8]); T = [i / FPS for i in range(int(np.ceil((TOT + .12) * FPS)))][n::of]; O = os.environ.get("ONLY", ""); T = [t for t in T if any(float(p.split(":")[0]) <= t < float(p.split(":")[1]) for p in O.split(","))] if O else T   # interleaved: every part costs the same
    else: a, b = (float(q) for q in (sys.argv[6:8] or (0, TOT))); T = [i / FPS for i in range(int(np.ceil(a * FPS)), int(np.ceil(b * FPS)))]
    for t in T:
        f = f"{OUT}/{int(round(t * FPS)):05d}.jpg"
        if not os.path.exists(f): o, ex, v = frame(t); cv2.imwrite(f, x.grade(o, ex, v), [1, 94 if W < 700 else 98])

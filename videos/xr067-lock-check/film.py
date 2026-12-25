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
    _raw(name, 0) if name not in _c else 0; p = t * _c[name][0].get(5); n = int(p); u = p - n; n, a = _raw(name, n)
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
def kh(t, img, face, key=None, push=0, px=.9, gain=1.25, ty=-.92, ray=None):
    """push = how much closer than 8.6 the lens is; the world outside keeps its size, so it moves with real depth. ray = (how far down the mint line is 0..1, bolt, levers, blur)"""
    d = 8.6 - push; cam = (.10 * np.sin(t * .9) + .05 * np.sin(t * 1.7 + 1), .16 + .06 * np.sin(t * .7 + 2), d); tgt = (cam[0] * .3, ty + .5 * push / 2.4, 0)
    o = x.keyhole(img, W, H, face=face, key=key, px=px * 14.1 / (d + 5.5), gain=gain, spp=SPP, cam=cam, tgt=tgt, foc=d)
    return (xr.on_lock(o, cam, tgt, *ray) if ray else o), 1.15, .35
# ---- the wax and its history: every press is real
B = x.base(); Q = np.random.default_rng(3); P1 = wd(4, 11) - .05; PR = [wd(5, 0) + .12, wd(5, 0) + .76, wd(5, 0) + 1.28, wd(5, 0) + 1.86]; OFF = [(0, 0, 0)] + [(*Q.normal(0, .17, 2), Q.normal(0, 2.4)) for _ in PR]; HIST = [B]
for i, (dx, dy, r) in enumerate(OFF): HIST.append(x.press(HIST[-1], dx, dy, r, .42 + .01 * i, crumble=.75 if i else 0) if i < 1 else cv2.GaussianBlur(x.press(HIST[-1], dx, dy, r, .42 + .01 * i, crumble=.75), (0, 0), 2.2 + 1.2 * i))
WORN = cv2.GaussianBlur(HIST[-1], (0, 0), 7)
def pressing(t, times, hist, off, top=3.1, dep=.42):
    """key height and wax at time t: falls with weight, rests, lifts tacky"""
    for i, a in enumerate(times):
        dn = 2.1 if i == 0 and len(times) > 1 else .42   # the first time the key comes down slowly, never waiting
        last = i in (0, len(times) - 1); up = .5 if last else .20; hi = top if last or (i == 1 and t < a) else 1.7      # again and again: short, quick lifts
        if i > 1: dn = .24
        if t < a and i > 1: hi = 1.7
        if t < a + (up + .06):
            k = e(a - dn, a, t) if t < a else 1 - e(a + .08, a + up + .06, t); z = hi + (.40 - dep - hi) * k; dx, dy, r = off[i]
            if t < a and i > 1: px_, py_, pr_ = off[i - 1]; Kx, Ky, Kr = px_ + (dx - px_) * k, py_ + (dy - py_) * k, pr_ + (r - pr_) * k
            else: Kx, Ky, Kr = dx, dy, r
            if t < a and z < .4 + .12: h = x.press(hist[i], dx, dy, r, max(.40 - z, .001))
            else: h = hist[i] if t < a else hist[i + 1]
            far = (4.2 if t < a else 9.5) if i == 0 else 9.5 if (i == 1 and t < a) or (last and t >= a) else .9
            return h, (Kx, Ky + far * (1 - k), z, -Kr, 7 * (1 - k))
    return hist[len(times)], None
def sweep(t, a, b, d=.7): return e(a, a + d, t) * (1 - e(b - d, b, t))
R2, R3, R4 = wd(1, 3) - .42, wd(2, 1) + .30, wd(7, 1) + .35      # she looks again and again at the same bolt, and it is less clear each time
def back(t): return sweep(t, R2 - .25, R3 + 2.05, .9) + sweep(t, R4 - .25, R4 + 2.2, .9)      # the lens steps back to see the whole lock
def look(t):
    if t < 2.2: return .001 + sweep(t, -.32, 2.15, .8), e(.45, .72, t), e(.30, .6, t) * (1 - e(.66, .9, t)), 0
    if t < R3 - .02: return sweep(t, R2, R2 + 1.75, .6), 1, 0, .045
    return sweep(t, R3, R3 + 1.75, .6), 1, 0, .045 + .22 * e(wd(2, 4), wd(2, 5) + .5, t)
def wx(h, key, cam, tgt=(0, -.3, 0), light=1., lp=None, ex=1.0, ray=None): o = x.frame(h, W, H, cam=cam, tgt=tgt, key=key, spp=SPP, ns=NS, q=IQ, light=light, lp=lp); return (xr.on_wax(o, cam, tgt, **ray) if ray else o), ex, .5
def tunnel(t, a, b):
    """the keyway is a railway tunnel. The driver points, says it, the signal answers; then 20 red lamps = the mistakes, 17 go out"""
    pt, say = wd(11, 3), wd(11, 8); up = e(pt - .55, pt + .12, t) * (1 - e(wd(11, 17) + .1, wd(11, 19), t)); on = e(pt + .15, pt + .55, t); v = (t - say) / 1.5
    d0 = wd(11, 23); ord_ = np.random.default_rng(8).permutation(20); L = []
    for k in range(20): r = int(np.where(ord_ == k)[0][0]); base = e(wd(11, 19) + .03 * k, wd(11, 21) + .03 * k, t); L.append(base if r >= 17 else base * (1 - 2 * e(d0 + .10 * r, d0 + .10 * r + .30, t)))
    cz = 1.2 - 5.2 * (t - a) / (b - a) - 1.6 * e(a, a + 1.6, t); jog = .02 * np.sin(t * 5.1)
    return x.tunnel(W, H, cz, hand=(.46 - .10 * up + .015 * np.sin(t * 2), -2.6 + 2.0 * up + jog, -1.95 - .35 * up), sig=tuple(np.float32([1.3, .12, .06]) * (1 - on) + np.float32([.35, 1.25, 1.0]) * on), lamps=L, sigz=-17.5, voice=v if 0 < v < 1 else 0, spp=SPP), 1.25, .35
CUT = [0, S[4]["words"][0]["s"] - .25, S[6]["words"][0]["s"] - .2, wd(6, 12) - .2, S[7]["words"][0]["s"] - .2, S[8]["words"][0]["s"] - .15, S[9]["words"][0]["s"] - .2, S[11]["words"][0]["s"] - .15, S[12]["words"][0]["s"] - .2, S[13]["words"][0]["s"] - .15, S[14]["words"][0]["s"] - .3, TOT]
F0 = HIST[0]; DEEP = x.press(B, 0, 0, 0, .52); PT = wd(13, 1) + .05; BL = wd(6, 18)
def frame(t):
    n = max(i for i, c in enumerate(CUT[:-1]) if t >= c - 1e-6); a, b = CUT[n], CUT[n + 1]; u = (t - a) / (b - a)
    if n == 0:   # one long look: the key comes, turns, leaves; she doubts; the key comes back
        def visit(t0, t1): return (1.45 * turn(t, t0 + .75, .55) * (1 - turn(t, t1 - .95, .4)), -7.2 + 7.9 * e(t0, t0 + .8, t) - 7.9 * e(t1 - .6, t1, t)) if t0 <= t <= t1 else None
        k = visit(-.42, 2.7) or visit(wd(2, 1) - .55, S[2]["words"][-1]["e"] + .55); return kh(t, take(HER, 6.2 + t * .70), (925 - 45 * e(0, 4.5, t), 462 - 12 * e(0, 3, t)), k, push=-2.1 * (1 - e(.9, 2.6, t)) - 2.0 * back(t) + 1.5 * e(S[3]["words"][0]["s"] - .3, b, t), ty=-.92 + .95 * (1 - e(.9, 2.6, t)) + .9 * back(t),
            ray=look(t))
    if n == 1:
        h, k = pressing(t, [P1] + PR, HIST, OFF); c = mixv((.4, -11.9, 18.0), (.2, -12.1, 16.4), e(a, b, t)); s0 = wd(4, 14) + .10; return wx(h, k, c, (.35, -1.75 - .3 * e(P1, b, t), 0), ray=dict(prints=[(0, 0, 0, 1)], line=7 - 14.5 * e(s0, s0 + .75, t), alpha=1 - e(s0 + .75, s0 + 1.15, t)) if s0 < t < s0 + 1.2 else None)
    if n == 2: return kh(t, curve(take(FIRE, 3.25 + (t - wd(6, 5))), 1.0, (660, 800)), (895, 520), None, px=.70, gain=1.5, push=.9 * u)
    if n == 3: k = e(a, b, t); return wx(WORN, None, mixv((2.2, -10.5, 10.5), (-.4, -9.2, 6.4), k), mixv((.5, -.4, 0), (1.0, -3.3, 0), k), light=1 - .35 * e(wd(6, -3) if False else S[6]["words"][-4]["s"], b, t), lp=(7.5 - 3 * k, 9.5, 5.2 - 1.5 * k),
            ray=dict(prints=[(*q, .75 * e(BL + .22 * i, BL + .22 * i + .25, t)) for i, q in enumerate(OFF)], alpha=1 - .0 * k, wd=.022) if t > BL else None)
    if n == 4: return kh(t, take(HER, 12.7 + (t - a) * .60), (850 - 40 * e(a + 1.5, b, t), 480 + 60 * e(a + 1.5, b, t)), None, push=.9 * u - 2.0 * back(t), ty=-.92 + .9 * back(t), ray=(sweep(t, R4, R4 + 1.9, .65), 1, 0, .30 + .5 * e(R4 + .5, R4 + 1.5, t)))
    if n == 5: k = e(a, b, t); s = e(wd(8, 7), wd(8, 7) + 1.1, t); return wx(F0, (.2, .4, 2.5 + .25 * np.sin(t * 2.1), -8 + 70 * s - 70 * e(wd(8, 9), b, t), 5), mixv((.2, -10, 13), (-.6, -12.8, 16), k), (0, -1.3, .6 * (1 - k)))
    if n == 6: return kh(t, take(OUTW, 9.2 + (t - a) * 1.0), (1000, 520), None, push=2.1 * e(a, b, t), px=.95, gain=1.35)
    if n == 7: return tunnel(t, a, b)
    if n == 8: return kh(t, take(HER, 6.4 + (t - a)), (880, 455), None, push=1.2 * u)
    if n == 9:
        if t < PT: k = e(a - .3, PT, t); z = 3.4 + (.40 - .52 - 3.4) * k; h = x.press(B, 0, 0, 0, max(.40 - z, .001)) if z < .5 else B; key = (0, 0, z, 0, 9 * (1 - k))
        else: h = DEEP; L = e(wd(13, 4) + .1, wd(13, 6) + .4, t); key = (0, 9.5 * L, -.12 + 3.4 * L, 0, 10 * L) if L < .98 else None
        sy = (t - wd(13, 2)) / .95; return wx(h, key, mixv((-.4, -12.6, 17.4), (.5, -11.6, 14.6), e(a, b, t)), (.3, -1.8, 0), light=1.05, ray=dict(prints=[(0, 0, 0, 1)], grow=.12 + 3.2 * sy, alpha=(1 - sy) ** 1.3, wd=.05) if 0 < sy < 1 else None)
    q = 1 - (1 - np.clip(u * 1.15, 0, 1)) ** 3; return kh(t, curve(take(HER, 16.15 + (t - a) * 1.35), 2.0), (900, 660), None, push=-.9 - 2.9 * q, gain=1.0, ty=-.92 + 1.0 * q, ray=(1 - e(b - .95, b - .15, t), e(a + .02, a + .19, t), 0, 0))
if __name__ == "__main__":
    if sys.argv[6:7] == ["still"]: T = [float(q) for q in sys.argv[7:]]
    elif sys.argv[6:7] == ["part"]: n, of = int(sys.argv[7]), int(sys.argv[8]); T = [i / FPS for i in range(int(np.ceil((TOT + .12) * FPS)))][n::of]; O = os.environ.get("ONLY", ""); T = [t for t in T if any(float(p.split(":")[0]) <= t < float(p.split(":")[1]) for p in O.split(","))] if O else T   # interleaved: every part costs the same
    else: a, b = (float(q) for q in (sys.argv[6:8] or (0, TOT))); T = [i / FPS for i in range(int(np.ceil(a * FPS)), int(np.ceil(b * FPS)))]
    for t in T:
        f = f"{OUT}/{int(round(t * FPS)):05d}.jpg"
        if not os.path.exists(f): o, ex, v = frame(t); cv2.imwrite(f, x.grade(o, ex, v), [1, 94 if W < 700 else 98])

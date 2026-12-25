"""xr067 V4 "Look again": one door, one lock, one woman. A memory is a see-through photo of the lock; every check drops another one on top.
python3 film.py <takes folder> <out folder> <width> <fps> <spp> [t0 t1 | still t t t | part n of]"""
import sys, os, json, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__))
for q in ("door", "flesh"): sys.path.insert(0, f"{D}/../../engine/{q}")
import door as dr, layers as ly
from smooth import flows, between
FT, OUT, W, FPS, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); H = W * 16 // 9; os.makedirs(OUT, exist_ok=True)
_t = f"{D}/../../out/xr067-lock-check/timing.json"; TM = json.load(open(_t if os.path.exists(_t) else f"{D}/timing.json")); S = TM["sentences"]; TOT = TM["total"]
def wd(i, k): return S[i]["words"][k]["s"]
def we(i, k): return S[i]["words"][k]["e"]
def e(a, b, t): u = np.clip((t - a) / (b - a), 0, 1); return float(u * u * u * (u * (6 * u - 15) + 10))
def sweep(t, a, b, d=.7): return e(a, a + d, t) * (1 - e(b - d, b, t))
def sd(t): return int(t * 24) % 89 + 1
_c = {}; _f = {}
def _raw(name, n):
    c = _c.setdefault(name, [cv2.VideoCapture(f"{FT}/{name}.mp4"), -9, {}]); n = min(max(n, 0), int(c[0].get(7)) - 2)
    if n not in c[2]:
        if n != c[1] + 1: c[0].set(1, n)
        ok, f = c[0].read(); c[1] = n; c[2] = {k: q for k, q in c[2].items() if abs(k - n) < 2}
        if not ok: raise SystemExit(f"{name}: frame {n} cannot be read")
        c[2][n] = f
    return n, c[2][n]
def take(name, t):
    t = float(t); _raw(name, 0) if name not in _c else 0; p = t * _c[name][0].get(5); n = int(p); u = p - n; n, a = _raw(name, n)
    if u < .04: return a[..., ::-1]
    _, b = _raw(name, n + 1); k = (name, n)
    if k not in _f: _f.clear(); _f[k] = flows(a, b)
    return between(a, b, u, _f[k])[..., ::-1]
HER, OUTW, FIRE = "woman-leaving-the-house-5furkonqu1", "woman-leaving-house-with-suitcase-t1lrgumuga", "lighting-up-the-stove-aifxrclsfa"
lin = lambda im, g=1.: (im.astype(np.float32) / 255) ** 2.2 * g
# ---- when things happen
LK = [wd(2, 5) + .10, wd(2, 13) + .02, wd(2, 15) + .10] + list(wd(3, 1) + np.cumsum([0, .36, .32, .28, .25, .22, .20, .18, .17, .16, .16]))      # the instant each photo lands
ST0 = wd(4, 0) - .55; STN = [wd(4, 7) + .1 + .13 * i for i in range(11)]; STOFF = wd(4, 5); FALL = wd(5, 0) - .75; PULL = wd(5, 0) + .25; TRUE = wd(5, 8) - .35
G = wd(7, 4) + .30; SAY = wd(7, 14); HB = SAY - .60; I0 = wd(9, 3) - .30; CUT = [0, G, HB, I0, TOT]; NAME = "s01 s07 s08 s10".split()
Q = np.random.default_rng(11); OFFS = [(0, 0, 0)] + [(Q.normal(0, .17 + .012 * i), Q.normal(0, .15 + .010 * i), Q.normal(0, 2.3 + .12 * i)) for i in range(20)]
# ---- the photos: each one is a real look at the lock, from a slightly different place, in a slightly different light
PW, PH = 1.95, 2.72; _p = {}
def photo(i):
    if i not in _p:
        r = np.random.default_rng(100 + i); w = 760 if W > 700 else 380; dx, dy = r.normal(0, .5, 2) if i else (0, 0); _p[i] = dr.frame(w, int(w * PH / PW), (-.6 + dx, .5 + dy, 17), (.10, -.05, 0), key=None, fov=2 * np.arctan(PH / 17), spp=max(SPP, 8), ap=.0, shadow=(r.normal(0, 1.5), .35 * r.random() if i else 0), seed=i + 1) * (1.12 + .1 * r.normal())
    return _p[i]
def stove(t, n=1): im = take(FIRE, t); return lin(im[150:990, 330:1390], 1.35)
def drop(t, land, dy=11., fall=.46):
    """a photo falls, stops with weight and swings a little: (offset y, extra turn, light on its surface)"""
    u = (t - land) / fall + 1
    if u < 0: return None
    if u < 1: return dy * (1 - u * u), 5 * (1 - u), u * 1.6 - .3
    s = t - land; return -.10 * np.exp(-s * 9) * np.sin(s * 24) * 1.6, 2.2 * np.exp(-s * 5) * np.sin(s * 13), 1.3 + s * .9
CAM = [(0, (-2.6, 1.5, 15.0), (-.55, .98, 0)), (wd(1, 0) - .3, (-2.3, 1.8, 14.2), (-.68, 1.35, 0)), (wd(1, 2) + .35, (-1.9, 4.0, 11.6), (-1.35, 3.85, 0)), (wd(1, 5) - .05, (-1.8, 3.9, 11.4), (-1.3, 3.75, 0)), (wd(1, 5) + .75, (-2.5, .3, 11.8), (.50, -.82, 0)), (wd(1, 8) + .45, (-2.1, .1, 11.4), (.55, -.92, 0)),
 (wd(1, 11) + .2, (-1.7, 3.8, 11.4), (-1.3, 3.8, 0)), (we(1, 15) + .45, (-1.3, 4.1, 9.8), (-1.4, 4.05, 0)), (wd(2, 2) + .1, (-1.6, -.2, 12.4), (.16, -.72, 0)), (wd(3, 0), (-1.2, -.4, 11.9), (.12, -.82, 0)), (ST0 - .1, (-.9, -.5, 11.5), (.10, -.86, 0)), (ST0 + 1.0, (-.7, -.3, 12.6), (.05, -.62, 0)),
 (FALL, (-.4, -.4, 12.0), (.05, -.66, 0)), (PULL + 1.0, (-1.5, -.4, 13.8), (-.35, -.92, 0)), (we(5, 15) + .2, (-1.2, -.5, 13.2), (-.30, -.92, 0)), (wd(6, 0) + .3, (-1.9, .1, 12.8), (.2, -.55, 0)), (wd(7, 0) - .1, (-2.4, .2, 11.8), (.40, -.9, 0)), (G, (-2.2, .0, 11.0), (.45, -1.0, 0)), (G + .02, (-2.0, -.1, 12.4), (.35, -.80, 0)), (SAY, (-1.7, -.3, 11.7), (.30, -.86, 0)), (we(8, 6), (-1.3, -.4, 12.2), (.12, -.82, 0)), (I0, (-.9, -.5, 11.0), (.10, -.86, 0)), (TOT + 1, (-.9, -.5, 10.8), (.10, -.86, 0))]
_T = np.array([c[0] for c in CAM]); _V = np.array([np.r_[c[1], c[2]] for c in CAM], float); _M = np.zeros_like(_V)
for i in range(1, len(CAM) - 1):      # monotone cubic: no jumps, no overshoot
    a, b = (_V[i] - _V[i - 1]) / (_T[i] - _T[i - 1]), (_V[i + 1] - _V[i]) / (_T[i + 1] - _T[i]); _M[i] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
def camera(t):
    i = int(np.clip(np.searchsorted(_T, t) - 1, 0, len(_T) - 2)); h = _T[i + 1] - _T[i]; u = np.clip((t - _T[i]) / h, 0, 1)
    if h < .05: q = _V[i + 1]
    else: q = (2 * u ** 3 - 3 * u ** 2 + 1) * _V[i] + (u ** 3 - 2 * u ** 2 + u) * h * _M[i] + (-2 * u ** 3 + 3 * u ** 2) * _V[i + 1] + (u ** 3 - u ** 2) * h * _M[i + 1]
    w = np.array([.05 * np.sin(t * .9), .035 * np.sin(t * 1.3 + 1), 0]); return tuple(q[:3] + w), tuple(q[3:] + w * .35)
def door_shot(t):
    cam, tgt = camera(t); a = wd(7, 0); lock1, lock2 = wd(0, 5) - .10, SAY + .05
    # the key: turns on "lock", leaves; comes back for the last, deliberate one
    if t < 2.6: key = (1.5 * e(lock1 - .30, lock1 + .06, t) * (1 - e(1.75, 2.0, t)), 6.5 * e(2.02, 2.6, t) ** 1.4); lever = 0
    elif t > a - .5: key = (1.5 * e(SAY - .22, SAY + .05, t), 6.5 * (1 - e(a - .45, a + .25, t))); lever = 0
    else: key, lever = None, 0
    throw = e(lock1 - .12, lock1 + .06, t) if t < a - .3 else e(lock2 - .12, lock2 + .05, t)
    shx = np.interp(t, [wd(1, 5) - .4, wd(1, 5) + .6, wd(1, 8) - .2, wd(1, 8) + .8], [-9, 0, .3, 9]); shk = .72 * sweep(t, wd(1, 5) - .4, wd(1, 8) + .9, .5)
    for q in LK[:3]:
        k = sweep(t, q - .95, q + .25, .4); shk = max(shk, .55 * k); shx = shx if k <= 0 else -.4 + .8 * (t - q)
    pane = take(HER, 6.2 + .62 * t) if t < wd(2, 4) + 1 else take(HER, 10.2 + .3 * (t % 6))
    o = dr.frame(W, H, cam, tgt, pane, at=(925, 207), scale=1.22, key=key, lever=lever, shadow=(shx, shk), spp=SPP, seed=sd(t))
    ka = key[0] if key else (1.5 if t < a else 0); fl = []
    # X-ray: on frame 0; on "check again"; when the photos are pulled aside; on the last "locked"
    p = .30 + .70 * e(-.35, .55, t) if t < 1.6 else 1 - e(1.6, 2.25, t) if t < 2.4 else max(sweep(t, wd(1, 7) + .05, wd(1, 11) + .15, .55), sweep(t, TRUE, wd(6, 0) + .35, .6), sweep(t, SAY - .75, we(7, 14) + .75, .5))
    # the photos of the lock
    side = e(PULL, PULL + .95, t); gone = e(wd(6, 0) - .15, wd(6, 0) + .75, t); behind = e(ST0 - .1, ST0 + .5, t) * (1 - e(FALL, FALL + .5, t))
    if t < wd(6, 0) + 1:
        for i, q in enumerate(LK):
            m = drop(t, q)
            if m is None: continue
            dx, dy, r = OFFS[i]; lag = .045 * (len(LK) - i); s = e(PULL + lag, PULL + lag + .85, t); fan = .10 * i * s
            x = .10 + dx - (4.05 - fan) * s - 7 * gone; fl.append(dict(img=photo(i), q=ly.quad((x, -.05 + dy + m[0], 1.45 + .03 * i), (PW, PH), r + m[1] + (1.5 * np.sin(i) + 3) * s, 16 * s), gl=m[2] if t < q + 1.2 else -1 + 2.6 * s, a=1.))
        if p > 0 and side > .3: o = ly.xray(o, cam, tgt, p, throw, ka); p = 0
        o = ly.stack(o, fl, cam, tgt)
    if p > 0: o = ly.xray(o, cam, tgt, p, throw, ka)
    # the stove of the experiment: one living photo, then many
    if ST0 - .5 < t < FALL + 1:
        o = o * (1 - .62 * behind); g = [dict(k=0, q=ST0 + .1)] + [dict(k=i + 1, q=q) for i, q in enumerate(STN)]; fs = []; dn = lambda i: 13 * max(t - FALL - .03 * i, 0) ** 2 * 1.6
        sag = e(wd(4, 15), wd(4, 18), t)
        for z in g:
            m = drop(t, z["q"], 12.)
            if m is None: continue
            i = z["k"]; dx, dy, r = OFFS[(i * 3) % 20] if i else (0, 0, 0); im = stove(6.0 - 1.35 * np.clip((t - STOFF + .55) / .62, 0, 1) * 2.1 if t < STOFF + .07 else 1.6 + .25 * np.sin(t * 1.7) * .4 + .3) if i == 0 else SP(i)
            fs.append(dict(img=im, q=ly.quad((.05 + dx * 1.1, .55 + dy * 1.1 + m[0] - dn(i), 2.1 + .03 * i), (2.62, 2.08), r * .9 + m[1] + sag * (2.2 * np.sin(i * 2.1)), 0, -10 * sag), gl=m[2] if t < z["q"] + 1 else -1, wt=1.6 if i == 0 else 1.))
        o = ly.stack(o, fs, cam, tgt, dim=1 - .015 - .035 * sag)
        if len(fs) > 3: o = right(o, cam, tgt, e(wd(4, 10), wd(4, 13), t) * (1 - e(wd(4, 14), wd(4, 16), t)))
    # the voice, and the one clear photo
    v = (t - SAY - .02) / 1.1
    if 0 < v < 1: o = ly.ring(o, cam, tgt, (0, -.95), .35 + 5.5 * v, min(v * 8, 1) * (1 - v) ** 1.4)
    if t > SAY:
        m = drop(t, wd(8, 0) - .15)
        if m: o = ly.stack(o, [dict(img=CLEAR(), q=ly.quad((.10, -.05 + m[0], 1.6), (PW, PH), m[1], 0), gl=m[2] if t < wd(8, 0) + 1 else -1 + 1.0 * (t - wd(9, 0) + .6), wt=60.)], cam, tgt, dim=1.)
    return o, 1.12, .42
def SP(i): return _p.setdefault(("s", i), stove(1.0 + .11 * i) * (1 + .08 * np.sin(i * 2.3)))
def CLEAR():
    if "c" not in _p: w = 1000 if W > 700 else 420; _p["c"] = dr.frame(w, int(w * PH / PW), (-.6, .5, 17), (.10, -.05, 0), key=(1.5, 0), fov=2 * np.arctan(PH / 17), spp=max(SPP, 14), ap=0., seed=5) * 1.15
    return _p["c"]
def right(o, cam, tgt, a):      # "still remembered it right": the mint line fits the dead burner
    if a <= .01: return o
    n = 64; u = np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * a, n); w0, h0 = 1060, 840; q = np.stack([(535 + 330 * np.cos(u)) / w0 * 2 - 1, 1 - (418 + 118 * np.sin(u)) / h0 * 2], 1) * (2.62, 2.08); P3 = np.c_[q[:, 0] + .05, q[:, 1] + .55, np.full(n, 2.4)]; s = ly.proj(P3, cam, tgt, .62, W, H)
    m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.int32(np.round(s * 16))], False, 255, max(W // 170, 2), cv2.LINE_AA, 4); g = cv2.GaussianBlur(m, (0, 0), W / 70).astype(np.float32) / 255 * 1.6; m = m.astype(np.float32) / 255; k = np.clip(m + g * .5, 0, 1.2); return o * (1 - .8 * m)[..., None] + np.float32([.18, 1.0, .82]) * k[..., None]
def real(t, name, at, cx, cy, sc=1.42, gain=1.0):
    """her own hallway, big: the take at 1.4 its size, falling into the dark where the words go"""
    im = lin(take(name, at), gain); s = sc * W / 1080; M = np.float32([[s, 0, W * .5 - cx * s], [0, s, H * .395 - cy * s]]); o = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).clip(0); y = np.arange(H) / H; yb = .395 + (1080 - cy) * sc / 1920; o *= (1 - np.clip((y - yb + .16) / .15, 0, 1) ** 1.5)[:, None, None]
    n = np.random.default_rng(sd(t)).normal(0, .010, (H, W, 1)).astype(np.float32); return (o * np.float32([1.05, 1., .93]) + n * np.sqrt(o + .01)).clip(0)
def frame(t):
    if G <= t < HB:      # her arm goes to the lock
        u = (t - G) / (HB - G); o = real(t, OUTW, 14.7 + 1.5 * e(G - .1, wd(7, 8) + .15, t) + .13 * (t - G), 735 + 45 * u, 610 + 30 * u, 1.42 + .10 * u, 1.35); k = e(wd(7, 8) - .1, wd(7, 8) + .4, t); s = (1.42 + .10 * u) * W / 1080; c = (int(W * .5 + (825 - 735 - 45 * u) * s), int(H * .395 + (838 - 610 - 30 * u) * s)); m = np.zeros((H, W), np.uint8)
        for r, a in ((.045 + .03 * (1 - k), k), (.045 + .16 * ((t * .9) % 1), k * (1 - (t * .9) % 1))): q = np.zeros_like(m); cv2.circle(q, c, int(r * W * 1.3), int(255 * a), max(W // 230, 1), cv2.LINE_AA); m = np.maximum(m, q)
        m = m.astype(np.float32) / 255; o = o * (1 - .7 * m)[..., None] + np.float32([.18, 1., .82]) * (m + .5 * cv2.GaussianBlur(m, (0, 0), W / 90))[..., None]; return o, 1.15, .4
    if t >= I0: u = (t - I0) / (TOT - I0); return real(t, OUTW, 17.4 + 4.5 * u ** .92, 760 - 30 * u, 600, 1.42 + .06 * u, 1.35), 1.15, .4
    return door_shot(t)
if __name__ == "__main__":
    if sys.argv[6:7] == ["still"]: T = [float(q) for q in sys.argv[7:]]
    elif sys.argv[6:7] == ["part"]: n, of = int(sys.argv[7]), int(sys.argv[8]); T = [i / FPS for i in range(int(np.ceil((TOT + .12) * FPS)))][n::of]; O = os.environ.get("ONLY", ""); T = [t for t in T if any(float(p.split(":")[0]) <= t < float(p.split(":")[1]) for p in O.split(","))] if O else T
    else: a, b = (float(q) for q in (sys.argv[6:8] or (0, TOT))); T = [i / FPS for i in range(int(np.ceil(a * FPS)), int(np.ceil(b * FPS)))]
    for t in T:
        f = f"{OUT}/{int(round(t * FPS)):05d}.jpg"
        if not os.path.exists(f): o, ex, v = frame(t); cv2.imwrite(f, dr.grade(o, ex, v), [1, 94 if W < 700 else 98])

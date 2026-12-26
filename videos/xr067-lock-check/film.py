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
LIFT = np.uint8(255 * (.13 + .87 * (np.arange(256) / 255) ** .55))
lin = lambda im, g=1.: (im.astype(np.float32) / 255) ** 2.2 * g
# ---- when things happen
LK = [wd(2, 5) + .10, wd(2, 13) + .02, wd(2, 15) + .10] + list(wd(3, 1) + np.cumsum([0, .36, .32, .28, .25, .22, .20, .18, .17, .16, .16]))      # the instant each photo lands
ST0 = wd(4, 0) - .36; STN = [wd(4, 7) + .02 + .17 * i for i in range(8)]; STOFF = wd(4, 5); FALL = wd(5, 0) - .75; PULL = wd(5, 0) + .25; TRUE = wd(5, 8) - .35
SAY = wd(7, 14); PNT = wd(7, 5) + .10; BYE = we(9, 2) + .06; I0 = BYE + .05; CUT = [0, TOT]; NAME = ["s01"]      # one shot, no cut
Q = np.random.default_rng(11); OFFS = [(.10, -.12, -3.6)] + [(Q.normal(0, .17 + .012 * i), Q.normal(0, .15 + .010 * i), Q.normal(0, 2.3 + .12 * i)) for i in range(20)]
# ---- the photos: each one is a real look at the lock, from a slightly different place, in a slightly different light
PW, PH = 1.95, 2.72; _p = {}
def photo(i):
    if i not in _p:
        r = np.random.default_rng(100 + i); w = 760 if W > 700 else 380; dx, dy = r.normal(0, .5, 2) if i else (0, 0); _p[i] = dr.frame(w, int(w * PH / PW), (-.6 + dx, .5 + dy, 17), (.10, -.05, 0), key=None, fov=2 * np.arctan(PH / 17), spp=max(SPP, 8), ap=.0, shadow=(r.normal(0, 1.5), .35 * r.random() if i else 0), seed=i + 1) * (1.12 + .1 * r.normal())
    return _p[i]
def stove(t): im = take(FIRE, t); return lin(im[0:1080, 432:1262], 1.35)
def drop(t, land, dy=11., fall=.46):
    """a photo falls, stops with weight and swings a little: (offset y, extra turn, light on its surface)"""
    u = (t - land) / fall + 1
    if u < 0: return None
    if u < 1: return dy * (1 - u * u), 5 * (1 - u), u * 1.6 - .3
    s = t - land; return -.10 * np.exp(-s * 9) * np.sin(s * 24) * 1.6, 2.2 * np.exp(-s * 5) * np.sin(s * 13), 1.3 + s * .9
CAM = [(0, (-2.4, 1.0, 19.4), (-.02, .10, 0)), (2.0, (-2.3, 1.05, 18.0), (-.08, .12, 0)), (wd(1, 2) + .35, (-1.9, 3.7, 11.4), (-1.35, 3.40, 0)), (wd(1, 5) - .05, (-1.8, 3.6, 11.2), (-1.3, 3.30, 0)), (wd(1, 5) + .75, (-2.5, .0, 11.8), (.50, -1.16, 0)), (wd(1, 8) + .55, (-2.1, -.3, 11.4), (.52, -1.36, 0)),
 (wd(1, 11) + .3, (-1.7, 3.5, 11.2), (-1.3, 3.40, 0)), (we(1, 15) + .45, (-1.3, 3.8, 9.4), (-1.42, 3.60, 0)), (wd(2, 2) + .1, (-1.6, -.5, 12.2), (.16, -1.20, 0)), (wd(3, 0), (-1.2, -.7, 11.8), (.12, -1.16, 0)), (ST0 - .2, (-.9, -.8, 11.5), (.10, -1.12, 0)), (ST0 + 1.1, (-.8, -.6, 13.6), (.08, -.95, 0)),
 (FALL, (-.5, -.6, 12.8), (.08, -1.0, 0)), (PULL + 1.0, (-1.2, -.5, 15.4), (.42, -.98, 0)), (we(5, 15) + .2, (-.6, -.7, 13.0), (.70, -1.10, 0)), (wd(6, 0) + .3, (-2.0, .1, 13.0), (.25, -.90, 0)), (wd(7, 0) - .5, (-2.7, 1.1, 13.4), (.60, -1.0, 0)), (PNT, (-2.9, 1.2, 12.6), (-.50, -.95, 0)), (SAY - .5, (-2.5, .9, 13.0), (.20, -.98, 0)), (SAY + .3, (-2.1, .7, 13.2), (.72, -.98, 0)), (we(8, 6), (-1.7, .4, 12.4), (.14, -1.05, 0)), (BYE, (-1.6, .4, 11.8), (.10, -1.08, 0)), (BYE + 1.35, (-1.9, 1.5, 17.6), (-.55, .40, 0)), (TOT + 1, (-1.8, 1.7, 16.8), (-.58, .50, 0))]
_T = np.array([c[0] for c in CAM]); _V = np.array([np.r_[c[1], c[2]] for c in CAM], float); _M = np.zeros_like(_V)
for i in range(1, len(CAM) - 1):      # monotone cubic: no jumps, no overshoot
    a, b = (_V[i] - _V[i - 1]) / (_T[i] - _T[i - 1]), (_V[i + 1] - _V[i]) / (_T[i + 1] - _T[i]); _M[i] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
def camera(t):
    i = int(np.clip(np.searchsorted(_T, t) - 1, 0, len(_T) - 2)); h = _T[i + 1] - _T[i]; u = np.clip((t - _T[i]) / h, 0, 1)
    if h < .05: q = _V[i + 1]
    else: q = (2 * u ** 3 - 3 * u ** 2 + 1) * _V[i] + (u ** 3 - 2 * u ** 2 + u) * h * _M[i] + (-2 * u ** 3 + 3 * u ** 2) * _V[i + 1] + (u ** 3 - u ** 2) * h * _M[i + 1]
    w = np.array([.05 * np.sin(t * .9), .035 * np.sin(t * 1.3 + 1), 0]); return tuple(q[:3] + w), tuple(q[3:] + w * .35)
def door_shot(t):
    cam, tgt = camera(t); a = wd(7, 0)
    LKT = wd(7, 3) + .02; kin, kout = LKT - .98, LKT + .42      # the key comes, turns on "lock it", and leaves with her hand
    if kin < t < kout + .62: a1, b1 = 1 - e(kin, LKT - .28, t), e(kout, kout + .6, t); f = max(a1, b1); key = (1.5 * e(LKT - .22, LKT + .05, t) * (1 - e(LKT + .16, LKT + .40, t)), 4.6 * f, 3.6 * max(f - .35, 0) ** 1.3, -9.5 * max(f - .35, 0) ** 1.3)
    else: key = None
    throw = 1. if t < wd(6, 4) else e(LKT - .10, LKT + .06, t)
    shx = np.interp(t, [wd(1, 5) - .4, wd(1, 5) + .6, wd(1, 8) - .2, wd(1, 8) + .8], [-9, 0, .3, 9]); shk = .72 * sweep(t, wd(1, 5) - .4, wd(1, 8) + .9, .5)
    for q in LK[:3]:
        k = sweep(t, q - .95, q + .25, .4); shk = max(shk, .55 * k); shx = shx if k <= 0 else -.4 + .8 * (t - q)
    if t > BYE - .1: pane, at, sc = cv2.GaussianBlur(cv2.LUT(np.ascontiguousarray(take(OUTW, 2.4 + 1.5 * (t - I0))), LIFT), (0, 0), 1.6), (850, 150), .74      # she walks away
    else: pane, at, sc = take(HER, her(t)), (838, 190), 1.38
    fog = e(wd(1, 13), we(1, 15) + .2, t) * (1 - e(BYE - 1.5, BYE - 1., t))      # "less sure": even she goes out of focus
    if fog > .01: pane = cv2.GaussianBlur(np.ascontiguousarray(pane), (0, 0), .1 + 15 * fog)
    out = e(wd(2, 1), wd(2, 2), t) if t < BYE - .2 else 0      # nobody at the glass while we look at the photos: only the light of the street
    if out > 0: pane = cv2.addWeighted(np.ascontiguousarray(pane), 1 - out, street(np.ascontiguousarray(pane)), out, 0)
    o = dr.frame(W, H, cam, tgt, pane, at=at, scale=sc, key=key, shadow=(shx, shk), spp=SPP, seed=sd(t)); ka = key[0] if key else 0; fl = []
    # X-ray. Twice the bolt slams out, in, out, in, never settling: is it locked? We only see one clear bolt when the photos are pulled aside, and on the last "Locked."
    tease = max(.86 + .14 * e(-.2, .35, t) if t < 2.1 else 1 - e(2.1, 2.8, t) if t < 2.9 else 0, sweep(t, wd(1, 7) + .02, wd(1, 11) + .30, .55))
    if tease > 0: o = ly.xray(o, cam, tgt, tease, flip(t), ka)
    p = max(sweep(t, TRUE, wd(6, 0) + .35, .6), sweep(t, LKT - .75, LKT + .85, .5), sweep(t, SAY - .55, we(7, 14) + .75, .5))
    # the photos of the lock
    side = e(PULL, PULL + .95, t); gone = e(wd(6, 0) - .15, wd(6, 0) + .75, t); behind = e(ST0 - .1, ST0 + .5, t) * (1 - e(FALL, FALL + .5, t))
    if t < wd(6, 0) + 1:
        for i, q in enumerate(LK):
            m = drop(t, q)
            if m is None: continue
            dx, dy, r = OFFS[i]; lag = .045 * (len(LK) - i); s = e(PULL + lag, PULL + lag + .85, t); fan = .085 * i * s
            x = .10 + dx - (3.62 - fan) * s - 7 * gone; fl.append(dict(img=photo(i), q=ly.quad((x, -.05 + dy + m[0], 1.45 + .03 * i), (PW, PH), r + m[1] + (1.5 * np.sin(i) + 3) * s, 16 * s), gl=m[2] if t < q + 1.2 else -1 + 2.6 * s, a=1., wt=1 + 9 * (1 - e(q + .55, q + 1.5, t)) if i == 0 else 1.))
        if p > 0 and side > .3: o = ly.xray(o, cam, tgt, p, throw, ka); p = 0
        o = ly.stack(o, fl, cam, tgt)
    if p > 0: o = ly.xray(o, cam, tgt, p, throw, ka)
    # the stove of the experiment: one living photo, then many
    if ST0 - .5 < t < FALL + 1.8:
        o = o * (1 - .62 * behind); g = [dict(k=0, q=ST0 + .1)] + [dict(k=i + 1, q=q) for i, q in enumerate(STN)]; fs = []; dn = lambda i: 15 * max(t - FALL - .05 * i, 0) ** 2
        sag = e(wd(4, 15), wd(4, 18), t); lit = 1 - e(FALL, FALL + .8, t)
        for z in g:
            m = drop(t, z["q"], 12., .62 if z["k"] == 0 else .46)
            if m is None: continue
            i = z["k"]; dx, dy, r = OFFS[(i * 3) % 20] if i else (.0, .0, 2.6); im = flame(1 - e(STOFF - .30, STOFF + .06, t), t) if i == 0 else SP(i)
            fs.append(dict(img=im, q=ly.quad((.08 + dx * 1.1, -.05 + dy * 1.1 + m[0] - dn(i), 2.0 + .03 * i), (1.98, 2.58), r * .9 + m[1] + sag * (2.2 * np.sin(i * 2.1)), 0, -10 * sag), gl=m[2] if t < z["q"] + 1 else -1, wt=14.))
        ok = e(wd(4, 10) - .1, wd(4, 11) + .35, t) * (1 - e(FALL + .5, FALL + 1.2, t)); dbt = e(wd(4, 15), wd(4, 18) + .25, t)      # one of them comes through sharp: the flame IS off. Then a ghost of the flame flickers in it, like the bolt at the start: the memory is right and nobody trusts it
        if ok > .01: S1 = flame(min(dbt * 1.6, 1) * (.5 + .5 * np.sin((t - wd(4, 15)) * 10 - 1.6)), t); S1 = cv2.GaussianBlur(S1, (0, 0), .1 + 4 * dbt) if dbt > .01 else S1; fs.append(dict(img=S1, q=ly.quad((.08, -.05 - dn(8), 2.45), (1.98, 2.58), 0, 0, -6 * sag), gl=-1, a=1., wt=14 * 14 * ok ** 2))
        o = ly.stack(o, fs, cam, tgt, dim=1.) * (1 - .30 * sag * lit)
        if len(fs) > 3: fl_ = 1 - e(wd(4, 15), wd(4, 18), t) * (.6 + .4 * np.sin(t * 19)); o = right(o, cam, tgt, e(wd(4, 11), wd(4, 13) + .1, t), fl_ * (1 - e(wd(4, 18), wd(4, 18) + .3, t)))
    # a hand points: its shadow on the door
    if PNT - .9 < t < SAY + 1.4: o = ly.hand(o, cam, tgt, -5.5 * (1 - e(PNT - .75, PNT + .25, t)) + .10 * np.sin((t - PNT) * 3) * e(PNT, PNT + .5, t) - 6.5 * e(SAY + .35, SAY + 1.3, t), 1.)
    # the voice, and the one clear photo
    v = (t - SAY - .02) / 1.1; bye = e(BYE, BYE + .9, t)
    if 0 < v < 1: o = ly.ring(o, cam, tgt, (0, -.95), .35 + 5.5 * v, min(v * 8, 1) * (1 - v) ** 1.4)
    if t > SAY:
        m = drop(t, wd(8, 0) - .15)
        if m: o = ly.stack(o, [dict(img=CLEAR(), q=ly.quad((.10 + 0 * bye, -.05 + m[0] - 9.5 * bye ** 1.5, 1.6), (PW, PH), m[1] - 6 * bye, 0), gl=m[2] if t < wd(8, 0) + 1 else -1 + 1.0 * (t - wd(9, 0) + .6), wt=60.)], cam, tgt, dim=1.)
    return o, 1.12, .42
def flame(u, t):      # u = how much of the flame is there
    a = stove(1.6)
    if u <= .003: return a
    if W and "lit" not in _p: _p["lit"] = [stove(9.0 + q / 24) for q in range(48)]
    q = int(t * 24) % 94; b = _p["lit"][q if q < 48 else 94 - q]; return a * (1 - float(u)) + b * float(u) * (1 + .8 * np.exp(-((np.arange(len(b)) / len(b) - .53) / .10) ** 2))[:, None, None].astype(np.float32)
def SP(i): return _p.setdefault(("s", i), stove(1.0 + .11 * i) * (1 + .08 * np.sin(i * 2.3)))
def CLEAR():
    if "c" not in _p: w = 1000 if W > 700 else 420; _p["c"] = dr.frame(w, int(w * PH / PW), (-2.5, 1.95, 16.6), (.10, -.05, 0), key=None, fov=2 * np.arctan(PH / 17), spp=max(SPP, 14), ap=0., seed=5) * 1.15
    return _p["c"]
def right(o, cam, tgt, a, al=1.):      # "still remembered it right": the mint line fits the dead burner
    if a <= .01 or al <= .01: return o
    n = 64; u = np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * a, n); w0, h0 = 830, 1080; q = np.stack([(405 + 290 * np.cos(u)) / w0 * 2 - 1, 1 - (566 + 108 * np.sin(u)) / h0 * 2], 1) * (1.98 * .91, 2.58 * .91); P3 = np.c_[q[:, 0] + .08, q[:, 1] - .05, np.full(n, 2.45)]; s = ly.proj(P3, cam, tgt, .62, W, H)
    m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.int32(np.round(s * 16))], False, 255, max(W // 170, 2), cv2.LINE_AA, 4); g = cv2.GaussianBlur(m, (0, 0), W / 70).astype(np.float32) / 255 * 1.6; m = m.astype(np.float32) / 255; k = np.clip(m + g * .5, 0, 1.2) * al; m = m * al; return o * (1 - .8 * m)[..., None] + np.float32([.18, 1.0, .82]) * k[..., None]
FLIP = [.42, .86, wd(0, 5) + .02, wd(0, 7) + .02, 2.02] + [wd(1, 7) + .30 + .27 * i for i in range(5)]
def flip(t): u = sum(e(q - .05, q + .05, t) * (-1 if i % 2 == 0 else 1) for i, q in enumerate(FLIP)); return 1 + u      # out, in, out, in: her memory gives a different answer each time
def her(t):      # she looks down at the lock; then her eyes leave it while she tries to remember
    return 12.05 + 1.30 * e(.1, 1.75, t) - 2.0 * e(2.2, 6.6, t) if t < wd(1, 6) + .35 else 6.2 + .62 * min(t, 12.)
def street(p):      # the street behind the glass, out of focus, when she is not at the window
    if "st" not in _p: a = np.ascontiguousarray(take(HER, 11.)).copy(); a = cv2.resize(a[470:930, 430:600], (p.shape[1], p.shape[0])); _p["st"] = cv2.addWeighted(cv2.GaussianBlur(a, (0, 0), 60), .74, a, 0, 0)
    return _p["st"]
def frame(t): return door_shot(t)
if __name__ == "__main__":
    if sys.argv[6:7] == ["still"]: T = [float(q) for q in sys.argv[7:]]
    elif sys.argv[6:7] == ["part"]: n, of = int(sys.argv[7]), int(sys.argv[8]); T = [i / FPS for i in range(int(np.ceil((TOT + .12) * FPS)))][n::of]; O = os.environ.get("ONLY", ""); T = [t for t in T if any(float(p.split(":")[0]) <= t < float(p.split(":")[1]) for p in O.split(","))] if O else T
    else: a, b = (float(q) for q in (sys.argv[6:8] or (0, TOT))); T = [i / FPS for i in range(int(np.ceil(a * FPS)), int(np.ceil(b * FPS)))]
    for t in T:
        f = f"{OUT}/{int(round(t * FPS)):05d}.jpg"
        if not os.path.exists(f): o, ex, v = frame(t); cv2.imwrite(f, dr.grade(o, ex, v), [1, 94 if W < 700 else 98])

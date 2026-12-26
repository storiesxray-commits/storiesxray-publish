"""xr067 V4 "Look again": one door, one lock, one woman. A memory is a see-through photo of the lock; every check drops another one on top.
python3 film.py <takes folder> <out folder> <width> <fps> <spp> [t0 t1 | still t t t | part n of]"""
import sys, os, json, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__))
for q in ("door", "flesh"): sys.path.insert(0, f"{D}/../../engine/{q}")
import door as dr, layers as ly, knob as kb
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
LK = [wd(2, 5) + .10, wd(2, 13) + .02, wd(2, 14) + .55, wd(2, 16) + .30] + list(wd(3, 1) + np.cumsum([0, .36, .32, .28, .25, .22, .20, .18, .17, .16, .16]))      # the instant each photo lands
ST0 = wd(4, 0) - .36; STN = [wd(4, 7) + .02 + .17 * i for i in range(8)]; STOFF = wd(4, 5); FALL = wd(5, 0) - .75; PULL = wd(5, 0) + .25; TRUE = wd(5, 8) - .35
SAY = wd(7, 14); PNT = wd(7, 5) + .10; BYE = we(9, 2) + .06; I0 = BYE + .05; CUT = [0, TOT]; NAME = ["s01"]      # one shot, no cut
Q = np.random.default_rng(11); OFFS = [(.10, -.12, -3.6)] + [(Q.normal(0, .17 + .012 * i), Q.normal(0, .15 + .010 * i), Q.normal(0, 2.3 + .12 * i)) for i in range(20)]
# ---- the photos: each one is a real look at the lock, from a slightly different place, in a slightly different light
PW, PH = 1.95, 2.72; _p = {}
def photo(i):
    if i not in _p:
        r = np.random.default_rng(100 + i); w = 760 if W > 700 else 380; dx, dy = r.normal(0, .5, 2) if i else (0, 0); _p[i] = dr.frame(w, int(w * PH / PW), (-.6 + dx, .5 + dy, 17), (.10, -.05, 0), key=None, fov=2 * np.arctan(PH / 17), spp=max(SPP, 8), ap=.0, shadow=(r.normal(0, 1.5), .35 * r.random() if i else 0), seed=i + 1) * (1.12 + .1 * r.normal())
    return _p[i]
def stove(t, on=0.):      # the photo of the experiment: the real burner, and under it the knob you look at to know
    a = np.zeros((1080, 830, 3), np.float32); a[:480] = lin(take(FIRE, t)[290:770, 432:1262], 1.35); a[480:] = kb.panel(830, 600, round(float(on) * 40) / 40)[0] * 1.5
    y = np.arange(1080)[:, None, None]; return (a * (1 - .75 * np.exp(-((y - 478) / 9.) ** 2)) + .22 * np.exp(-((y - 492) / 3.) ** 2)).astype(np.float32)      # the edge of the hob: a dark gap, a thin lit rim
def drop(t, land, dy=11., fall=.46):
    """a photo falls, stops with weight and swings a little: (offset y, extra turn, light on its surface)"""
    u = (t - land) / fall + 1
    if u < 0: return None
    if u < 1: return dy * (1 - u * u), 5 * (1 - u), u * 1.6 - .3
    s = t - land; return -.10 * np.exp(-s * 9) * np.sin(s * 24) * 1.6, 2.2 * np.exp(-s * 5) * np.sin(s * 13), 1.3 + s * .9
CAM = [(0, (-2.4, 1.1, 19.0), (-.02, .22, 0)), (2.0, (-2.3, 1.15, 17.9), (-.06, .24, 0)), (wd(1, 2) + .35, (-1.9, 3.7, 11.4), (-1.35, 3.40, 0)), (wd(1, 5) - .05, (-1.8, 3.6, 11.2), (-1.3, 3.30, 0)), (wd(1, 5) + .75, (-2.5, .0, 11.8), (.50, -1.16, 0)), (wd(1, 8) + .55, (-2.1, -.3, 11.4), (.52, -1.36, 0)),
 (wd(1, 11) + .3, (-1.7, 3.5, 11.2), (-1.3, 3.40, 0)), (we(1, 15) + .45, (-1.3, 3.8, 9.4), (-1.42, 3.60, 0)), (wd(2, 2) + .1, (-1.6, -.5, 12.2), (.16, -1.20, 0)), (wd(3, 0), (-1.2, -.7, 11.8), (.12, -1.16, 0)), (ST0 - .2, (-.9, -.8, 11.5), (.10, -1.12, 0)), (ST0 + 1.1, (-.8, -.6, 13.6), (.08, -.95, 0)),
 (FALL, (-.5, -.6, 12.8), (.08, -1.0, 0)), (PULL + 1.0, (-1.2, -.5, 15.4), (.42, -.98, 0)), (we(5, 15) + .2, (-.6, -.7, 13.0), (.70, -1.10, 0)), (wd(6, 0) + .3, (-2.0, .1, 13.0), (.25, -.90, 0)), (wd(7, 0) - .5, (-2.7, 1.1, 13.4), (.60, -1.0, 0)), (PNT, (-2.9, 1.2, 12.6), (-.50, -.95, 0)), (SAY - .5, (-2.5, .9, 13.0), (.20, -.98, 0)), (SAY + .3, (-2.1, .7, 13.2), (.72, -.98, 0)), (wd(8, 5) - .1, (-1.9, .6, 13.0), (.16, -1.02, 0)), (we(8, 6) + .35, (-1.3, .1, 10.6), (.12, -1.06, 0)), (BYE, (-1.3, .1, 10.9), (.10, -1.08, 0)), (BYE + 1.35, (-1.9, 1.5, 17.6), (-.55, .40, 0)), (TOT + 1, (-1.8, 1.7, 16.8), (-.58, .50, 0))]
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
    for q in LK[:4]:
        k = sweep(t, q - .95, q + .25, .4); shk = max(shk, .55 * k); shx = shx if k <= 0 else -.4 + .8 * (t - q)
    if t > BYE - .1: pane, at, sc = cv2.GaussianBlur(cv2.LUT(np.ascontiguousarray(take(OUTW, 1.1 + 2.3 * max(t - I0, 0))), LIFT), (0, 0), 1.6), (850, 150), .74      # she walks away
    else: pane, at, sc = take(HER, her(t)), (815, 190), 1.38
    fog = e(wd(1, 13), we(1, 15) + .2, t) * (1 - e(BYE - 1.5, BYE - 1., t))      # "less sure": even she goes out of focus
    if fog > .01: pane = cv2.GaussianBlur(np.ascontiguousarray(pane), (0, 0), .1 + 15 * fog)
    out = e(11.62, 12.0, t) if t < BYE - .2 else 0      # nobody at the glass while we look at the photos: only the light of the street
    if out > 0: pane = cv2.addWeighted(np.ascontiguousarray(pane), 1 - out, street(np.ascontiguousarray(pane)), out, 0)
    o = dr.frame(W, H, cam, tgt, pane, at=at, scale=sc, key=key, shadow=(shx, shk), spp=SPP, seed=sd(t)); ka = key[0] if key else 0; fl = []
    # X-ray. Twice the bolt slams out, in, out, in, never settling: is it locked? We only see one clear bolt when the photos are pulled aside, and on the last "Locked."
    tease = max(.86 + .14 * e(-.2, .35, t) if t < 2.1 else 1 - e(2.1, 2.8, t) if t < 2.9 else 0, sweep(t, wd(1, 7) + .02, wd(1, 11) + .30, .55))
    if tease > 0: o = ly.xray(o, cam, tgt, tease, flip(t), ka)
    p = max(sweep(t, TRUE, wd(6, 0) + .35, .6), sweep(t, LKT - .52, LKT + .85, .42), sweep(t, SAY - .55, we(7, 14) + .75, .5))
    # the photos of the lock
    side = e(PULL, PULL + .95, t); back = e(wd(5, 12), wd(5, 12) + .55, t); gone = e(wd(6, 0) - .15, wd(6, 0) + .75, t); behind = e(ST0 - .1, ST0 + .5, t) * (1 - e(FALL, FALL + .5, t))
    if t < wd(6, 0) + 1:
        for i, q in enumerate(LK):
            m = drop(t, q)
            if m is None: continue
            dx, dy, r = OFFS[i]; lag = .045 * (len(LK) - i); s = e(PULL + lag, PULL + lag + .85, t); fan = .085 * i * s
            x = .10 + dx - (3.62 - fan) * s + (.72 + .05 * i) * back - 7 * gone; fl.append(dict(img=photo(i), q=ly.quad((x, -.05 + dy + m[0], 1.45 + .03 * i), (PW, PH), r + m[1] + (1.5 * np.sin(i) + 3) * s, 16 * s), gl=m[2] if t < q + 1.2 else -1 + 2.6 * s, a=1., wt=1 + 9 * (1 - e(q + .55, q + 1.5, t)) if i == 0 else 1.))
        if p > 0 and side > .3: o = ly.xray(o, cam, tgt, p, throw, ka); p = 0
        o = ly.stack(o, fl, cam, tgt)
    if p > 0: o = ly.xray(o, cam, tgt, p, throw, ka, bare=dr.frame(W, H, cam, tgt, pane, at=at, scale=sc, key=None, shadow=(shx, shk), spp=SPP, seed=sd(t)) if key else None)
    # the stove of the experiment: one living photo, then many
    if ST0 - .5 < t < FALL + 1.8:
        o = o * (1 - .62 * behind); g = [dict(k=0, q=ST0 + .1)] + [dict(k=i + 1, q=q) for i, q in enumerate(STN)]; fs = []; dn = lambda i: 15 * max(t - FALL - .05 * i, 0) ** 2
        sag = e(wd(4, 15), wd(4, 18), t); lit = 1 - e(FALL, FALL + .8, t)
        for z in g:
            m = drop(t, z["q"], 12., .62 if z["k"] == 0 else .46)
            if m is None: continue
            i = z["k"]; dx, dy, r = OFFS[(i * 3) % 20] if i else (.0, .0, 2.6); im = flame(1 - e(STOFF - .22, STOFF + .10, t), t, 1 - e(STOFF - .50, STOFF + .06, t)) if i == 0 else SP(i)
            fs.append(dict(img=im, q=ly.quad((.08 + dx * 1.1, -.05 + dy * 1.1 + m[0] - dn(i), 2.0 + .03 * i), (1.98, 2.58), r * .9 + m[1] + sag * (2.2 * np.sin(i * 2.1)), 0, -10 * sag), gl=m[2] if t < z["q"] + 1 else -1, wt=14.))
        ok = e(wd(4, 10) - .1, wd(4, 11) + .35, t) * (1 - e(FALL + .5, FALL + 1.2, t)); dbt = e(wd(4, 15), wd(4, 18) + .25, t)      # one of them comes through sharp: the flame IS off. A mint tick. Then the tick turns into a question mark: the memory is right and nobody trusts it
        if ok > .01: S1 = stove(1.6); S1 = cv2.GaussianBlur(S1, (0, 0), .1 + 7 * dbt) if dbt > .01 else S1; fs.append(dict(img=S1, q=ly.quad((.08, -.05 - dn(8), 2.45), (1.98, 2.58), slip(t), 0, -6 * sag), gl=-1, a=1., wt=14 * 14 * ok ** 2))
        o = ly.stack(o, fs, cam, tgt, dim=1.) * (1 - .30 * sag * lit)
        o = right(o, cam, tgt, e(wd(4, 11), wd(4, 13) + .05, t), e(wd(4, 13) - .12, wd(4, 13) + .22, t), e(wd(4, 16) - .05, wd(4, 18) + .05, t), 1 - e(FALL - .12, FALL + .10, t), slip(t))
    # a hand points: its shadow on the door
    if PNT - .7 < t < SAY + 1.4: o = ly.hand(o, cam, tgt, -6.2 * (1 - e(PNT - .55, PNT + .25, t)) + .10 * np.sin((t - PNT) * 3) * e(PNT, PNT + .5, t) - 6.5 * e(SAY + .35, SAY + 1.3, t), 1.)
    # the voice, and the one clear photo
    v = (t - SAY - .02) / 1.1; bye = e(BYE, BYE + .9, t)
    if 0 < v < 1: o = ly.ring(o, cam, tgt, (0, -.95), .35 + 5.5 * v, min(v * 8, 1) * (1 - v) ** 1.4)
    if t > SAY:
        m = drop(t, wd(8, 6) + .10)
        if m: o = ly.stack(o, [dict(img=CLEAR(), q=ly.quad((.10 + 0 * bye, -.05 + m[0] - 9.5 * bye ** 1.5, 1.6), (PW, PH), m[1] - 6 * bye, 0), gl=m[2] if t < wd(8, 6) + 1 else -1 + 1.0 * (t - wd(9, 0) + .6), wt=60.)], cam, tgt, dim=1.)
    return o, 1.12, .42
def flame(u, t, on=0.):      # u = how much of the flame is there
    a = stove(1.6, on)
    if u <= .003: return a
    if W and "lit" not in _p: _p["lit"] = [lin(take(FIRE, 9.0 + q / 24)[290:770, 432:1262], 1.35) for q in range(48)]
    q = int(t * 24) % 94; b = _p["lit"][q if q < 48 else 94 - q]; a[:474] = a[:474] * (1 - float(u)) + b[:474] * float(u); return a
def SP(i): return _p.setdefault(("s", i), stove(1.0 + .11 * i) * (1 + .08 * np.sin(i * 2.3)))
def CLEAR():
    if "c" not in _p: w = 1000 if W > 700 else 420; _p["c"] = dr.frame(w, int(w * PH / PW), (-2.5, 1.95, 16.6), (.10, -.05, 0), key=None, fov=2 * np.arctan(PH / 17), spp=max(SPP, 14), ap=0., seed=5) * 1.15
    return _p["c"]
def slip(t): a = wd(4, 16) + .02; u = max(t - a, 0); return -5.5 * (1 - np.exp(-u * 7) * np.cos(u * 11))      # "just trusted": the photo that held loses its grip
def right(o, cam, tgt, ring, tick, doubt, al, rot=0.):      # "remembered it right": a mint line around the knob and a tick. "Trusted it less": the tick lets go and becomes a question mark
    if al <= .01 or ring <= .01: return o
    a = np.radians(rot); ROT = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); c0 = np.array([.08, -.05, 0]); SH = c0 - c0 @ ROT
    P = lambda q: ly.proj(np.c_[(np.array(q)[:, 0] / 415 - 1) * 1.98 * .91 + .08, (1 - np.array(q)[:, 1] / 540) * 2.58 * .91 - .05, np.full(len(q), 2.45)] @ ROT + SH, cam, tgt, .62, W, H)
    m = np.zeros((H, W), np.uint8); draw = lambda q, v, w: cv2.polylines(m, [np.int32(np.round(P(q) * 16))], False, int(255 * v), max(int(W / w), 2), cv2.LINE_AA, 4) if len(q) > 1 and v > .02 else None
    u = np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * ring, 80); draw(np.c_[415 + 161 * np.cos(u), 822 + 161 * np.sin(u)], 1, 150)
    c = np.array([682., 672.]); T = np.array([(-52, 4), (-16, 42), (56, -46)], float); L = np.linspace(0, 1, 40); tk = np.c_[np.interp(L, [0, .34, 1], T[:, 0]), np.interp(L, [0, .34, 1], T[:, 1])]
    a = np.radians(np.linspace(-165, 62, 30)); qm = np.r_[np.c_[34 * np.cos(a), -32 + 32 * np.sin(a)], [(6, 10), (0, 20), (0, 34)]]; qm = np.c_[np.interp(L, np.linspace(0, 1, len(qm)), qm[:, 0]), np.interp(L, np.linspace(0, 1, len(qm)), qm[:, 1])]
    w = float(doubt); sh = tk * (1 - w) + qm * w; draw((c + 1.25 * sh)[:max(int(40 * tick), 1)], 1, 82); w > .55 and draw([c + (0, 76), c + (0, 77.5)], (w - .55) / .45, 70)
    g = cv2.GaussianBlur(m, (0, 0), W / 70).astype(np.float32) / 255 * 1.6; m = m.astype(np.float32) / 255; k = np.clip(m + g * .5, 0, 1.2) * al; m = m * al; return o * (1 - .8 * m)[..., None] + np.float32([.18, 1.0, .82]) * k[..., None]
def flip(t):      # the bolt is out... in... out... and on "lock" it stops half way: her memory cannot say. On "check again" it gives another answer each time
    if t < 3: return 1 - e(.38, .54, t) + e(1.12, 1.28, t) - (.52 + .05 * np.sin((t - 1.6) * 21) * np.exp(-max(t - 1.8, 0) * 5)) * e(wd(0, 5) + .02, wd(0, 5) + .20, t)
    return 1 + sum(e(q - .06, q + .06, t) * (-1 if i % 2 == 0 else 1) for i, q in enumerate(wd(1, 7) + .30 + .32 * i for i in range(4)))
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

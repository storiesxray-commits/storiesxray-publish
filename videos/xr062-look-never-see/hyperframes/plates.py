"""xr062 'The Wiper': every plate of the new format (real licensed footage + our work). /opt/fv/bin/python plates.py <raw clip dir> <out dir> [shots...]
Raw clips (Mixkit Stock Video Free License, never committed): see ../footage.json. All shots are pure functions of time."""
import sys, os, cv2, numpy as np, subprocess, math, json
RAW, OUT = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3:]; W, H = 1080, 1920; MINT = np.float32([219, 232, 134]) / 255; os.makedirs(OUT, exist_ok=True)
SR = 60; C = {}      # clips are brought to true 60 fps first (motion-compensated, interp.sh): no 3:2 stutter
def clip(i, crop=None, size=None):
    k = (i, crop, size)
    if k not in C:
        cap = cv2.VideoCapture(f"{RAW}/{i}.mp4"); L = []
        while 1:
            ok, f = cap.read()
            if not ok: break
            if crop: f = f[crop[1]:crop[1] + crop[3], crop[0]:crop[0] + crop[2]]
            if size: f = cv2.resize(f, size, interpolation=cv2.INTER_AREA)
            L.append(f)
        C[k] = (L, cap.get(5))
    return C[k]
CAP = {}
def at(i, t, crop=None, size=None):
    """one frame; long or 4K clips are read from disk (sequential reads are fast), never held in memory"""
    if (i, crop, size) in C or i == "34562": L, r = clip(i, crop, size); return L[int(np.clip(round(t * r), 0, len(L) - 1))]
    if i not in CAP: cap = cv2.VideoCapture(f"{RAW}/{i}.mp4"); CAP[i] = [cap, -1, None, cap.get(5), int(cap.get(7))]
    c = CAP[i]; k = int(np.clip(round(t * c[3]), 0, c[4] - 2))
    if k != c[1]:
        if not (c[1] < k <= c[1] + 12): c[0].set(1, k); c[1] = k - 1
        while c[1] < k:
            ok, f = c[0].read(); c[1] += 1
            if ok: c[2] = f
    f = c[2]
    if crop: f = f[crop[1]:crop[1] + crop[3], crop[0]:crop[0] + crop[2]]
    return cv2.resize(f, size, interpolation=cv2.INTER_AREA) if size else f
def slow(i, t):
    """in-between of a long-exposure clip (its frames are already streaked, a blend is exactly what the shutter would give)"""
    r = 24000 / 1001; a = math.floor(t * r); u = t * r - a; A = at(i, a / r).astype(np.float32); return (A * (1 - u) + at(i, (a + 1) / r).astype(np.float32) * u) / 255
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def ss(a, b, x): return ease((x - a) / (b - a))
def view(f, cx, cy, z, out=(W, H), rot=0.0):
    """virtual camera on a plate: centre (cx, cy) in plate pixels, zoom z (1 = plate height fills the frame height)"""
    s = z * out[1] / f.shape[0]; M = cv2.getRotationMatrix2D((cx, cy), rot, s); M[:, 2] += np.array([out[0] / 2, out[1] / 2]) - np.array([cx, cy]); return cv2.warpAffine(f, M, out, flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def grade(f, ex=1.0, con=1.08, sat=.95, sh=(1.10, 1.0, .92), hi=(.98, 1.0, 1.03)):
    """one night look for every plate: cool shadows, warm lights"""
    x = f.astype(np.float32) / 255 if f.dtype == np.uint8 else f; x = np.clip((x * ex - .5) * con + .5, 0, 1.2); l = (x @ np.float32([.11, .59, .30]))[..., None]; x = l + (x - l) * sat; return x * (np.float32(sh) * (1 - l) + np.float32(hi) * l)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .34 * np.clip((((xx - 540) / 760) ** 2 + ((yy - 940) / 1240) ** 2) - .25, 0, 1.2))[..., None]
class Out:
    def __init__(s, name, fps): s.name = name; s.fps = fps; s.p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE); s.rng = np.random.default_rng(7)
    def w(s, x, vig=True, grain=.006):
        if x.dtype == np.uint8: x = x.astype(np.float32) / 255
        if vig: x = x * VIG
        if grain: g = cv2.resize(s.rng.standard_normal((H // 2, W // 2), dtype=np.float32), (W, H)); x = x + g[..., None] * grain
        s.p.stdin.write((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    def done(s): s.p.stdin.close(); s.p.wait(); print("ok", s.name, flush=True)
def glow(x, cx, cy, r, col, k): d = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / r ** 2) ** .62)[..., None]; return 1 - (1 - np.clip(x, 0, 1)) * (1 - d * np.float32(col) * k)
def sway(t, a=1.0): return a * (2.6 * math.sin(t * 1.13 + .4) + 1.2 * math.sin(t * 2.31)), a * (2.0 * math.sin(t * .93 + 1.7) + 1.0 * math.sin(t * 2.7 + .6))
# ---------------------------------------------------------------- the motorcycle: tracked, cut out, removed
def track():
    p = f"{OUT}/track.json"
    if os.path.exists(p): return {int(k): v for k, v in json.load(open(p)).items()}
    L, r = clip("34562"); i0 = int(3.4 * r); T = {i0: (232, 295, 112, 212)}
    for d in (1, -1):
        tr = cv2.TrackerCSRT_create(); tr.init(L[i0], T[i0]); i = i0 + d
        while 0 <= i < len(L):
            ok, b = tr.update(L[i])
            if not ok or b[0] < -40 or b[1] < -60 or b[2] < 20: break
            T[i] = tuple(float(v) for v in b); i += d
    json.dump(T, open(p, "w")); return T
NB = {}
def nobike(i):
    """the same frame without the motorcycle: road of the same lane and the same rows, cloned in the gradient domain (no seams)"""
    L, _ = clip("34562"); T = track(); f = L[i]
    if i not in T: return f.copy()
    if i in NB: return NB[i]
    x, y, w, h = T[i]; pad = 260; F_ = cv2.copyMakeBorder(f, pad, pad, pad, pad, cv2.BORDER_REFLECT); cx, cy = x + w / 2 + pad, y + h / 2 + pad; sh = int(w * 1.22); m = np.zeros(F_.shape[:2], np.uint8)
    poly = np.float32([(-.42, -.66), (.42, -.66), (.80, -.30), (.80, .30), (.66, .66), (-.58, .66), (-.70, .30), (-.70, -.30)]) * [w, h] + [cx, cy]; cv2.fillPoly(m, [np.int32(poly)], 255); X0, X1, Y0, Y1 = int(cx - w), int(cx + w), int(cy - h * .8), int(cy + h * 1.0); src = np.zeros_like(F_); src[Y0:Y1, X0:X1] = F_[Y0:Y1, X0 + sh:X1 + sh]; yb, xb = np.where(m > 0); c = (int((xb.min() + xb.max()) / 2), int((yb.min() + yb.max()) / 2)); o = cv2.seamlessClone(src, F_, m, c, cv2.NORMAL_CLONE); NB[i] = o[pad:-pad, pad:-pad].copy(); return NB[i]
def signal():
    A, B = (cv2.resize(at("2013", q), (3840, 2160), interpolation=cv2.INTER_CUBIC) for q in (12.0, .5)); red = A[400:740, 1130:1380]; grn = B[380:760, 1110:1400]
    # capsule of the red one: x 67..189, y 58..264 ; green one is the same object a little lower/left, scaled to match
    r = red[52:270, 60:196]; g = cv2.resize(grn, None, fx=1, fy=1); g = g[int(380 * 140 / 680) - 4:int(380 * 513 / 680) + 5, int(290 * 118 / 500) - 3:int(290 * 327 / 500) + 4]; g = cv2.resize(g, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_CUBIC)
    h, w = r.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); hw = (w - 13) / 2; cy = np.clip(Y, hw + 5, h - hw - 6); d = np.hypot(X - w / 2 + .5, Y - cy); a = np.clip(hw + .5 - d, 0, 1); return r, g, a
SIG = None
def put_signal(x, cx, cy, wpx, u, t):
    """the real traffic light of clip 2013, hanging in the foreground from an arm that enters on the right; u = 0 red, 1 green"""
    global SIG
    if SIG is None: SIG = signal()
    r, g, a = SIG; k = wpx / r.shape[1]; sz = (int(round(r.shape[1] * k)), int(round(r.shape[0] * k))); im = cv2.addWeighted(r, 1 - u, g, u, 0); M = np.float32([[k, 0, cx - sz[0] / 2], [0, k, cy - sz[1] / 2]])
    I = np.clip(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255, 0, 1); I = np.where(I.max(2, keepdims=True) > .86, I, I ** 1.55 * .92); A = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]; A = cv2.GaussianBlur(A, (0, 0), 1.1)[..., None]
    ay = cy + 8 + (xx - cx) * .02; v = (yy - ay) / 15; arm = (np.clip(1.15 - np.abs(v), 0, .15) / .15) * (xx > cx); sh = np.clip(.055 + .10 * np.exp(-((v + .45) / .25) ** 2), 0, 1); x = x * (1 - arm[..., None]) + (sh * arm)[..., None] * np.float32([1.0, .95, .9]); x = x * (1 - A) + I * 1.04 * A
    ly = cy + sz[1] * ((-.265) * (1 - u) + (.215) * u); col = np.float32([.10, .10, 1.0]) * (1 - u) + np.float32([.62, .95, .10]) * u; x = glow(x, cx - sz[0] * .055, ly, wpx * .95, col, .55); return x
BXT = lambda t: None
def p1(t, bike=True):
    L, r = clip("34562"); i = int(np.clip(round(t * r), 0, len(L) - 1)); return L[i] if bike else nobike(i)
def bikexy(t):
    T = track(); _, r = clip("34562"); q = t * r; i = int(math.floor(q)); K = sorted(T); i = min(max(i, K[0]), K[-1] - 1); u = min(1, max(0, q - i)); a, b = np.array(T[i]), np.array(T[i + 1]); b_ = a + (b - a) * u; return b_[0] + b_[2] / 2, b_[1] + b_[3] / 2, b_[2]
def crossing(ts, tq, u, bike=True, push=0.0, cx=506):
    """the test: traffic seen past our red light. ts = source second, tq = film second (sway), u = green"""
    sx, sy = sway(tq); f = grade(p1(ts, bike), 1.16, 1.06, 1.0); z = 1.10 + push; x = view(f, cx + sx * .5, 1920 / z / 2 + 6 + sy * .5, z); return put_signal(x, 772 + sx * 2.1, 505 + sy * 2.0, 236 + 200 * push, u, tq)
S = {}
def shot(f): S[f.__name__] = f; return f
@shot
def s01():
    """0.00-2.46 'Keep your eyes on the red light.': the motorcycle comes down the lane on the left, lamp on, in plain sight"""
    o = Out("s01", SR); n = int(round(2.52 * SR))
    for i in range(n): t = i / SR; o.w(crossing(1.0 + t, t, 0, push=.016 * t))
    o.done()
@shot
def s02():
    """2.46-5.30 'Okay... it's green. All clear!': same take, closer to the light"""
    o = Out("s02", SR); n = int(round(2.90 * SR))
    for i in range(n): t = 2.46 + i / SR; o.w(crossing(1.0 + t, t, ss(3.80, 3.88, t), push=.36 + .03 * (t - 2.46), cx=640))
    o.done()
@shot
def s04a():
    """5.30-6.60 'Clear? Did you...' from the driver's seat, rolling"""
    o = Out("s04a", SR); n = int(round(1.36 * SR))
    for i in range(n): t = i / SR; o.w(view(grade(slow("42039", .92 + t * .45), 1.12), 2010 + 20 * t, 1000, 1.10 + .05 * t))
    o.done()
@shot
def s04b():
    """6.60-8.15 the same street goes on, no motorcycle to be seen"""
    o = Out("s04b", SR); n = int(round(1.58 * SR))
    for i in range(n): t = i / SR; o.w(crossing(6.3 + t, 6.6 + t, 1, push=.16 + .04 * t))
    o.done()
@shot
def s05():
    """8.15-9.42 'WHAT motorcycle?!': a real one roars past the lens"""
    o = Out("s05", SR); n = int(round(1.30 * SR))
    for i in range(n): t = i / SR; o.w(view(grade(at("2013", 12.92 + t), 1.12, 1.08, 1.02), 1136 + 5 * t, 976, 1.02 + .03 * t))
    o.done()
def rew_ts(t): u = min(1, t / 1.24); return 6.2 + (2.9 - 6.2) * (1 - (1 - u) ** 2.4)
@shot
def s06():
    """9.42-10.66 'Rewind': the opening take backwards, slowing down until the motorcycle is there"""
    o = Out("s06", 60)
    for i in range(75): t = i / 60; ts = rew_ts(t); g = ss(3.80, 3.88, ts - .9); f = crossing(ts, 9.42 + t, g, push=.03); o.w(f)
    o.done()
def bikemask(ts):
    """soft cut-out of the motorcycle and rider on the frozen frame"""
    f = p1(ts); x, y, w = bikexy(ts); m = np.full(f.shape[:2], cv2.GC_BGD, np.uint8); X0, X1, Y0, Y1 = int(x - w * .66), int(x + w * .66), int(y - w * 1.10), int(y + w * 1.12); m[Y0:Y1, X0:X1] = cv2.GC_PR_BGD
    cv2.ellipse(m, (int(x), int(y - w * .10)), (int(w * .44), int(w * .85)), 0, 0, 360, cv2.GC_PR_FGD, -1); cv2.ellipse(m, (int(x), int(y)), (int(w * .15), int(w * .70)), 0, 0, 360, cv2.GC_FGD, -1)
    b = cv2.createCLAHE(3.0, (8, 8)); lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB); lab[..., 0] = b.apply(lab[..., 0]); g = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR); cv2.grabCut(g, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    k = ((m == 1) | (m == 3)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(k); k = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8); k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); return cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.2)
def xray(f):
    """the channel's X-ray look of a plate: dark, Mint structure"""
    g = cv2.cvtColor((np.clip(f, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; b = cv2.GaussianBlur(g, (0, 0), 1.6); e = np.hypot(cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3)); e = np.clip(e * 1.5, 0, 1) ** .8
    return (np.clip(e * .62 + cv2.GaussianBlur(e, (0, 0), 7) * .35 + g * .10, 0, 1))[..., None] * MINT + np.float32([.045, .036, .022])
@shot
def s07():
    """10.66-11.62 'Right there.': the world stops, the Mint line crosses and only what your brain skipped stays real"""
    o = Out("s07", 60); ts = 2.9; f0 = grade(p1(ts), 1.16, 1.06, 1.0); m0 = bikemask(ts); bx, by, bw = bikexy(ts)
    for i in range(60):
        t = i / 60; e = ease(t / .95) ; z = 1.13 + .85 * e; cx, cy = 506 + (bx + 60 - 506) * e, 1920 / 1.13 / 2 + 6 + (by + 210 - 856) * e; cy = max(cy, 960 / z + 2); cx = min(max(cx, 540 / z + 2), 1080 - 540 / z)
        x = view(f0, cx, cy, z); m = view(m0, cx, cy, z)[..., None]; sx, sy = sway(9.42 + 1.24); base = put_signal(x, 772 + sx * 2.1 + 640 * e, 505 + sy * 2 - 260 * e, 242 * (1 + .9 * e), 0, 0) if e < .8 else x
        X = xray(x); ln = W * 1.04 * (1 - ease((t - .06) / .50)); k = 1 / (1 + np.exp(-(xx - ln) / 5))[..., None]; hal = np.clip(cv2.GaussianBlur(m[..., 0], (0, 0), 16) * 1.5 - m[..., 0], 0, 1)[..., None]
        ghost = X * (1 - m) + np.clip(x * 1.35 + .03, 0, 1) * m + hal * MINT * .50; y = base * (1 - k) + ghost * k; y = y + np.exp(-((xx - ln) / 3.0) ** 2)[..., None] * MINT * (0 < ln < W * 1.02) + np.exp(-(np.abs(xx - ln) / 38))[..., None] * MINT * .22 * (0 < ln < W * 1.02); o.w(y)
    o.done()
@shot
def s08():
    """11.62-12.75 'Headlight on.'"""
    o = Out("s08", SR); n = int(round(1.16 * SR))
    for i in range(n): t = i / SR; x = view(grade(at("39928", 4.0 + t), .98, 1.12, .92), 556, 900 - 30 * t, 1.10 + .10 * t); o.w(x)
    o.done()
@shot
def s09():
    """12.75-14.42 'I looked RIGHT at it!': it was coming straight at him"""
    o = Out("s09", SR); n = int(round(1.70 * SR))
    for i in range(n): t = i / SR; x = view(grade(at("39930", 1.2 + t), .66, 1.10, .80, (1.16, 1.0, .86), (1.02, 1.0, 1.0)), 545, 900, 1.04 + .22 * ease(t / 1.7)); o.w(x)
    o.done()
def vessels(seed=5):
    r = np.random.default_rng(seed); im = np.zeros((H, W), np.float32); disc = np.array([800., 900.])
    def br(p, a, w, L):
        q = p.copy(); pts = [q.copy()]
        for k in range(int(L)): a += r.normal(0, .10); q = q + 13 * np.array([math.cos(a), math.sin(a)]); pts.append(q.copy())
        cv2.polylines(im, [np.int32(np.array(pts) * 8)], False, min(1.0, .35 + w * .07), max(1, int(round(w))), cv2.LINE_AA, 3)
        if w > 1.4:
            for f in (.35, .62, 1.0):
                j = int(f * (len(pts) - 1)); br(pts[j], a + r.choice([-1, 1]) * r.uniform(.35, .8), w * .62, L * .62)
    for a in (-2.2, -1.75, -1.2, -.4, .5, 1.25, 1.8, 2.25, 2.9): br(disc, a, 10, 50)
    return im, disc
@shot
def s10():
    """14.42-15.72 'Your eyes did.': the back of the eye; the street lands there upside down, motorcycle included"""
    o = Out("s10", 60); v, d = vessels(); v = cv2.GaussianBlur(v, (0, 0), 1.6); vb = cv2.GaussianBlur(v, (0, 0), 7); rng = np.random.default_rng(1); n = sum(cv2.resize(rng.standard_normal((H // k, W // k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for k, a in ((6, .015), (40, .03), (160, .05)))
    R = np.hypot((xx - 540) / 1000, (yy - 960) / 1250); tis = np.stack([.10 + 0 * R, .20 + 0 * R, .62 + 0 * R], 2) * (np.clip(1.12 - R ** 1.6, .05, 1) * (1 + n * 2.2))[..., None]; dd = np.exp(-(((xx - d[0]) / 95) ** 2 + ((yy - d[1]) / 112) ** 2) ** 2)[..., None]; tis = tis * (1 - .55 * dd) + dd * np.float32([.30, .58, .86]) * .75
    tis = tis * (1 - (.62 * v + .22 * vb)[..., None]) ; tis[..., 2] += .10 * v; rr = np.hypot((xx - 470) / 440, (yy - 930) / 640); mask = (1 - np.clip((rr - .55) / .5, 0, 1)) ** 1.4; mx = 470 + (xx - 470) * (1 + .22 * rr ** 2); my = 930 + (yy - 930) * (1 + .22 * rr ** 2)
    for i in range(80):
        t = i / 60; f = view(grade(at("39930", 2.95 + t), .80, 1.2, 1.0), 545, 960, .86); f = f[::-1, ::-1].copy(); f = cv2.remap(f, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR); a = (mask * ss(-.05, .30, t))[..., None]; x = tis * (1 - .72 * a) + f * a * (1 - .5 * (.62 * v + .22 * vb)[..., None]) * np.float32([.92, .98, 1.10]) * 1.18
        o.w(view(np.clip(x, 0, 1.3), 540 - 14 * t, 960, 1.06 + .07 * t, rot=1.6 * t))
    o.done()
def wiper(ang, piv=(560, 2480), L=2350, w=30):
    """alpha + shaded picture of a real-looking black wiper blade at angle ang (radians from vertical); and the signed side"""
    dx, dy = math.sin(ang), -math.cos(ang); X, Y = xx - piv[0], yy - piv[1]; s = X * dx + Y * dy; d = X * -dy + Y * dx; al = np.clip((w - np.abs(d)) / 1.6, 0, 1) * np.clip((L - s) / 3, 0, 1); q = d / w; sh = .030 + .10 * np.exp(-((q + .55) / .10) ** 2) + .05 * np.exp(-((q - .30) / .06) ** 2); clamp = (np.abs(((s + 90) % 520) - 260) < 26) * (np.abs(q) < .8); sh = sh + clamp * .045
    return al[..., None], (sh[..., None] * np.float32([1.05, 1.0, .95])), d
@shot
def s11():
    """15.72-17.65 'Your brain never told you.': the black blade crosses the glass and behind it the motorcycle is gone"""
    o = Out("s11", 60); L, r = clip("34562")
    for i in range(118):
        t = i / 60; ts = 2.35 + t * .80; bx, by, bw = bikexy(ts); z = 1.75; cx = min(max(bx + 90, 540 / z + 1), 1080 - 540 / z); cy = max(by + 170, 960 / z + 1); x = view(grade(p1(ts), 1.18, 1.06), cx, cy, z)
        a = -.62 + 1.24 * ease((t - .42) / .95); al, sh, d = wiper(a); 
        if t > .40: y = view(grade(nobike(int(round(ts * r))), 1.18, 1.06), cx, cy, z); k = np.clip(-d / 3 + .5, 0, 1)[..., None]; x = x * (1 - k) + y * k; film = np.exp(-np.clip(-d - 30, 0, 9e9) / 60)[..., None] * (d < -28)[..., None]; x = x * (1 + .16 * film); x = x * (1 - .5 * np.exp(-(np.abs(d) / 60) ** 2))[...] if False else x
        x = x * (1 - al) + sh * al; o.w(x)
    o.done()
@shot
def s16():
    """25.07-26.40 'Because it's smaller!'"""
    o = Out("s16", SR); n = int(round(1.36 * SR))
    for i in range(n): t = i / SR; ts = 2.75 + t; bx, by, bw = bikexy(ts); z = 1.55 + .10 * t; o.w(view(grade(p1(ts), 1.18, 1.06), min(max(bx + 60, 540 / z + 1), 1080 - 540 / z), max(by + 330, 960 / z + 1), z))
    o.done()
@shot
def s18():
    """28.72-32.05 under the brand clip: the street far out of focus"""
    o = Out("s18", 60)
    for i in range(202):
        t = i / 60; f = cv2.resize(at("34562", 4.6 + t * .95), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; f = np.clip((f - .32) * 2.4, 0, 1) + f * .35; k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)).astype(np.float32); f = cv2.filter2D(f, -1, k / k.sum() * 2.1); o.w(cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC) * .55)
    o.done()
@shot
def s19():
    """32.05-33.40 rain on glass"""
    o = Out("s19", 60); n = 84
    for i in range(n): t = i / 60; o.w(view(grade(at("2846", 6 + t), .62, 1.25, 1.05), 700 + 8 * t, 560, 1.12 + .05 * t))
    o.done()
@shot
def s24():
    """42.15-44.65 'If you don't expect it, it can.': the test again; the motorcycle fades out of the picture while the traffic goes on"""
    o = Out("s24", SR); n = int(round(2.54 * SR)); L, r = clip("34562")
    for i in range(n):
        t = i / SR; ts = 1.75 + t * .88; a = 1 - ss(.95, 1.95, t); A = p1(ts); f = A if a > .999 else cv2.addWeighted(A, a, nobike(int(round(ts * r))), 1 - a, 0); z = 1.34; o.w(view(grade(f, 1.16, 1.06), 430 - 26 * t, 1920 / z / 2 + 4, z))
    o.done()
@shot
def s25():
    """44.65-47.68 'So at every crossing...'"""
    o = Out("s25a", SR); n = int(round(1.56 * SR))
    for i in range(n): t = i / SR; o.w(view(grade(at("2013", 9.75 + t), 1.12), 1062 + 297 * t, 1107, 1.16))
    o.done(); o = Out("s25b", SR); n = int(round(1.58 * SR))
    for i in range(n): t = i / SR; o.w(view(grade(at("2013", 14.55 + t), 1.10), 2895, 976, 1.0 + .03 * t))
    o.done()
@shot
def s27():
    """47.68-49.10 'don't just look.'"""
    o = Out("s27", SR); n = int(round(1.46 * SR))
    for i in range(n): t = i / SR; o.w(view(grade(slow("42039", 14.05 + t * .45), 1.12), 2010, 930, 1.12 + .10 * t))
    o.done()
@shot
def s28():
    """49.10-51.25 'Look FOR the': now the view goes and finds it"""
    o = Out("s28", SR); n = int(round(2.20 * SR)); tr = []
    for i in range(n):
        t = i / SR; ts = 1.75 + t; bx, by, bw = bikexy(ts); e = ease((t - .25) / 1.25); z = 1.12 + .75 * e; cx = 600 + (bx + 30 - 600) * e; cy = 960 / 1.12 + 4 + (by + 130 - 860) * e; cx = min(max(cx, 540 / z + 1), 1080 - 540 / z); cy = max(cy, 960 / z + 1); o.w(view(grade(p1(ts), 1.18, 1.06), cx, cy, z)); tr.append([round(540 + (bx - cx) * z, 1), round(960 + (by - cy) * z, 1), round(bw * z, 1)])
    o.done(); json.dump(tr, open(f"{OUT}/s28.json", "w"))
@shot
def s29():
    """51.25-53.20 'motorcycle.': there it is"""
    o = Out("s29", SR); n = int(round(1.98 * SR))
    for i in range(n): t = i / SR; e = ease(t / 1.15); x = view(grade(at("39930", 5.6 + t), .70, 1.10, .84, (1.16, 1.0, .86), (1.02, 1.0, 1.0)), 560 - 12 * e, 1000 - 60 * e, 1.95 - .91 * e); o.w(x)
    o.done()
# ---------------------------------------------------------------- the study: photographs (Pammer 2018 showed people photos of driving scenes)
PW, PH = 480, 600
def photos():
    """the same photo twice: with the motorcycle, and with a taxi on the same spot, matched size (5.6 vs 5.06 deg wide, both 7 deg tall)"""
    r = clip("34562")[1]; ts = 2.9; i = int(round(ts * r)); bx, by, bw = bikexy(ts); _, _, _, bh = track()[i]; A = p1(ts).copy(); B = nobike(i).copy(); car = clip("34562")[0][int(1.6 * r)]
    po = np.float32([(193,257),(210,252),(340,252),(360,258),(374,300),(388,344),(408,340),(424,352),(416,362),(394,366),(403,420),(402,500),(384,520),(345,513),(185,519),(182,535),(142,532),(136,480),(138,400),(150,362),(126,356),(122,342),(140,336),(158,345),(176,300)]) * 1.05 + [200, 300]; cx, cy = po.min(0).astype(int) - 6; cw, ch = (po.max(0) - po.min(0)).astype(int) + 12; src = car[cy:cy + ch, cx:cx + cw]; a = np.zeros((ch, cw), np.float32); cv2.fillPoly(a, [np.int32(po - [cx, cy])], 1.0, cv2.LINE_AA); a = cv2.GaussianBlur(a, (0, 0), 1.5)
    x = src.astype(np.float32) / 255; l = x.max(2); body = np.clip((l - .13) / .10, 0, 1); lamp = np.zeros_like(a)
    for lx, ly, lr in ((168, 420, 27), (363, 420, 24), (163, 483, 13), (362, 485, 13)): cv2.circle(lamp, (int(lx * 1.05 + 200 - cx), int(ly * 1.05 + 300 - cy)), int(lr * 1.05), 1.0, -1)
    lamp = cv2.GaussianBlur(lamp, (0, 0), 3); X_, Y_ = int(238 * 1.05 + 200 - cx), int(470 * 1.05 + 300 - cy); x[Y_:Y_ + 26, X_:X_ + 48] *= .35; body = (cv2.GaussianBlur(body, (0, 0), .8) * (1 - lamp))[..., None]; yel = np.clip(l * 1.5 + .05, 0, 1)[..., None] * np.float32([.05, .62, 1.0]); x = x * (1 - body) + yel * body
    k = bh * .90 / ch; w2, h2 = int(round(cw * k)), int(round(ch * k)); x = cv2.resize(x, (w2, h2), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w2, h2), interpolation=cv2.INTER_AREA)[..., None]; X0, Y0 = int(bx - w2 / 2), int(by - h2 / 2 + 6)
    D = B.astype(np.float32) / 255; sh = np.zeros(D.shape[:2], np.float32); cv2.ellipse(sh, (int(bx), int(by + h2 * .44)), (int(w2 * .50), int(h2 * .11)), 0, 0, 360, 1, -1); D *= (1 - .65 * cv2.GaussianBlur(sh, (0, 0), 7))[..., None]; D[Y0:Y0 + h2, X0:X0 + w2] = D[Y0:Y0 + h2, X0:X0 + w2] * (1 - a) + x * a
    sw, shh = int(w2 * .27), int(h2 * .10); sx, sy = int(bx - sw / 2), int(Y0 - shh * .35); from PIL import Image, ImageDraw, ImageFont; im = Image.new("RGB", (sw * 6, shh * 6), (255, 214, 120)); dr = ImageDraw.Draw(im); dr.text((sw * 3, shh * 3), "TAXI", font=ImageFont.truetype("/home/claude/storiesxray-publish/assets/fonts/SpaceGrotesk-700.ttf", int(shh * 4.6)), fill=(20, 14, 6), anchor="mm"); t_ = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255; D[sy:sy + shh, sx:sx + sw] = cv2.resize(t_, (sw, shh), interpolation=cv2.INTER_AREA)
    D = glow(np.pad(D, ((0, 0), (0, 0), (0, 0))), bx, sy + shh / 2, w2 * .30, [.35, .75, 1.0], .35); hw = bw * 1.42; hh = hw * PH / PW; ox = max(hw + 1, bx + 8); out = []
    for q in (A.astype(np.float32) / 255, D): M = np.float32([[PW / (2 * hw), 0, PW / 2 - ox * PW / (2 * hw)], [0, PH / (2 * hh), PH / 2 - (by + 18) * PH / (2 * hh)]]); out.append(np.clip(grade(cv2.warpAffine(q, M, (PW, PH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 1.5, 1.06, 1.05), 0, 1))
    return out
def tile(ph):
    """a paper print: white border, soft edge shadow, slightly glossy; premultiplied BGRA with room for its shadow"""
    m = 70; bd = 26; h, w = PH + 2 * bd, PW + 2 * bd; T = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32); pap = np.full((h, w, 3), .80, np.float32) * np.float32([.96, .99, 1.0]); pap[bd:-bd, bd:-bd] = ph; gl = np.exp(-((np.mgrid[0:h, 0:w][1] * .8 + np.mgrid[0:h, 0:w][0] * .5 - 330) / 90) ** 2)[..., None]; pap = pap + .035 * gl
    s_ = np.zeros(T.shape[:2], np.float32); s_[m + 16:m + 16 + h, m + 6:m + 6 + w] = .75; s_ = cv2.GaussianBlur(s_, (0, 0), 16); T[..., 3] = s_; T[m:m + h, m:m + w, :3] = pap; T[m:m + h, m:m + w, 3] = 1; return T
def wall(o, t0, t1, fps=60):
    """17.65-25.07 one take: the picture becomes a print, the print becomes a hundred, 65 lamps go out, the taxi takes the spot, 31 go out"""
    A, B = photos(); TA, TB = tile(A), tile(B); pyr = {}; 
    for n_, T in (("a", TA), ("b", TB)): pyr[n_] = [T] + [cv2.resize(T, None, fx=.5 ** k, fy=.5 ** k, interpolation=cv2.INTER_AREA) for k in (1, 2, 3)]
    h, w = TA.shape[:2]; cwid, chei = (w - 140) * 1.13, (h - 140) * 1.115; rg = np.random.default_rng(62); jit = rg.normal(0, 1, (10, 10, 3)); FO = (6, 4)   # the print we fly into, still lit
    order = [(r, c) for r in range(9, -1, -1) for c in range(10)]; ph = lambda n: {q: k for k, q in enumerate(order[:n])}; D65, D31 = ph(65), ph(31); assert len(D65) == 65 and len(D31) == 31
    F1 = (2, 5)                                          # lit after the 65 (rows 0-3 stay lit, half of row 3)
    def P(r, c): return np.array([(c - 4.5) * cwid, (r - 4.5) * chei])
    f = 1500.0; zfull = f * (PW * 1.02) / W; zwall = f * (cwid * 10.4) / W; K = [(17.65, *P(2, 5), zfull * .985, 0, 0), (17.85, *P(2, 5), zfull * 1.01, .0, .0), (19.80, 0, 40, zwall * 1.02, -.10, .16), (20.95, 40, 60, zwall * .97, -.05, .10), (22.25, *P(2, 5), zfull * 2.5, .05, .02), (22.95, *P(2, 5), zfull * 2.3, .02, -.02), (24.30, 0, 60, zwall * 1.0, .10, .14), (25.15, -20, 40, zwall * .95, .05, .10)]
    ts = np.array([k[0] for k in K]); Y = np.array([k[1:] for k in K], float); Y[:, 2] = np.log(Y[:, 2]); hh = np.diff(ts); d = np.diff(Y, axis=0) / hh[:, None]; mm = np.zeros_like(Y)
    for i in range(1, len(K) - 1): q = d[i - 1] * d[i]; mm[i] = np.where(q > 0, 2 * q / (d[i - 1] + d[i] + 1e-12), 0)
    def cam(t): i = int(np.clip(np.searchsorted(ts, t, side="right") - 1, 0, len(K) - 2)); u = (t - ts[i]) / hh[i]; v = (2*u**3-3*u**2+1)*Y[i] + (u**3-2*u**2+u)*hh[i]*mm[i] + (-2*u**3+3*u**2)*Y[i+1] + (u**3-u**2)*hh[i]*mm[i+1]; v = v.copy(); v[2] = math.exp(v[2]); return v
    def draw(t):
        cx, cy, cz, ax, ay = cam(t); X = np.empty((H, W, 3), np.float32); lx = 540 - (cx * f / cz) * .25; X[:] = (.052 * np.exp(-(((xx - lx) / 900) ** 2 + ((yy - 700) / 1100) ** 2)))[..., None] * np.float32([1.15, 1.0, .88]) + .004
        ca, sa, cb, sb = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay)
        def proj(p): x, y, z = p[0] - cx, p[1] - cy, p[2]; x, z = x * cb + z * sb, -x * sb + z * cb; y, z = y * ca - z * sa, y * sa + z * ca; q = f / (cz - z); return x * q + 540, y * q + 960
        for r in range(10):
            for c in range(10):
                o_ = P(r, c); e = D65.get((r, c)); k1 = 0 if e is None else ss(19.45 + e * .0195, 19.62 + e * .0195, t) * (1 - ss(21.5, 21.9, t)); e = D31.get((r, c)); k2 = 0 if e is None else ss(23.72 + e * .020, 23.90 + e * .020, t); dk = max(k1, k2); z_ = -160 * dk + 10 * jit[r, c, 2]; an = (.012 * jit[r, c, 0] + .010 * math.sin(t * 1.6 + jit[r, c, 1] * 3)) * (1 - .0); hw, hh_ = w / 2, h / 2; C4 = []
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): x, y = sx * hw, sy * hh_ + 260; x, y = x * math.cos(an) - y * math.sin(an), x * math.sin(an) + y * math.cos(an); C4.append(proj((o_[0] + x, o_[1] + y - 260, z_)))
                C4 = np.float32(C4); x0, y0 = np.floor(C4.min(0)).astype(int); x1, y1 = np.ceil(C4.max(0)).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
                if x1 - x0 < 2 or y1 - y0 < 2: continue
                sw = np.linalg.norm(C4[1] - C4[0]); lv = int(np.clip(math.floor(math.log2(max(1, w / sw)) + .15), 0, 3)); b_ = ss(21.98 + .012 * abs(c - 5) * 4 + .02 * abs(r - 2), 22.36 + .012 * abs(c - 5) * 4 + .02 * abs(r - 2), t); q4 = lambda T: np.float32([[0, 0], [T.shape[1], 0], [T.shape[1], T.shape[0]], [0, T.shape[0]]])
                def smp(n_): T = pyr[n_][lv]; M = cv2.getPerspectiveTransform(q4(T), C4 - np.float32([x0, y0])); return cv2.warpPerspective(T, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_CUBIC if lv == 0 and sw > w else cv2.INTER_LINEAR)
                I = smp("a") if b_ <= 0 else smp("b") if b_ >= 1 else smp("a") * (1 - b_) + smp("b") * b_; al = np.clip(I[..., 3:], 0, 1); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; li = .92 * (1 - .40 * min(1, math.hypot((mx - 540) / 900, (my - 760) / 1300))); R_ = X[y0:y1, x0:x1]; g = np.clip(I[..., :3], 0, 1.2) * li; X[y0:y1, x0:x1] = R_ * (1 - al) + g * ((1 - dk) + dk * .075) * 1.0
        return X
    for i in range(int(round((t1 - t0) * fps))):          # 180-degree shutter: more sub-frames the faster the camera goes
        t = t0 + i / fps; a_, b_ = cam(t), cam(t + .5 / fps); v = abs(math.log(b_[2] / a_[2])) * 900 + math.hypot(b_[0] - a_[0], b_[1] - a_[1]) * f / a_[2]; n_ = 1 if v < 1.5 else 4 if v < 9 else 7; o.w(sum(draw(t + .5 / fps * k / n_) for k in range(n_)) / n_)
@shot
def s12():
    o = Out("s12", 60); wall(o, 17.65, 25.09); o.done()
@shot
def s17():
    """26.40-28.72 'Nope. Both stood out the same.': the two photographs, projected one over the other, land on the same place at the same size"""
    A, B = photos(); o = Out("s17", 60); hA, wA = A.shape[:2]
    for i in range(141):
        t = i / 60; T = 26.40 + t; e = ease((T - 26.62) / 1.35); d = 1 - e; X = np.full((H, W, 3), .006, np.float32); k = 1.62 + .05 * t; cy = 900
        for im, sx, sy, rt in ((A, -1, -.55, -5), (B, 1, .55, 4)):
            M = cv2.getRotationMatrix2D((wA / 2, hA / 2), rt * d, k); M[:, 2] += np.array([540 + sx * 300 * d - wA / 2, cy + sy * 420 * d - hA / 2]); m = cv2.warpAffine(np.ones((hA, wA), np.float32), M, (W, H), flags=cv2.INTER_LINEAR); m = np.minimum(m, 1)[..., None]; J = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC); lvl = .62 + .38 * d; X = 1 - (1 - np.clip(X, 0, 1)) * (1 - np.clip(J, 0, 1) * lvl * m); ed = np.clip(cv2.GaussianBlur(m[..., 0], (0, 0), 1.2) * (1 - cv2.erode(m[..., 0], np.ones((5, 5)))) * 2, 0, 1)[..., None]; X = X + ed * .16
        beam = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 900) / 900) ** 2))[..., None] * np.float32([.030, .024, .018]); o.w(X + beam)
    o.done()
# ---------------------------------------------------------------- the mind: every drop on the glass is a lens with a tiny upside-down street
LM = {}
def lens(n):
    if n not in LM:
        v, u = np.mgrid[0:n, 0:n].astype(np.float32); u = (u + .5) / n * 2 - 1; v = (v + .5) / n * 2 - 1; r = np.hypot(u, v); k = .60 + .38 * r ** 3; LM[n] = (u, v, r, -u * k, -v * k)
    return LM[n]
SCN = {"car": ("34562", (0, 0, 1080, 1080)), "bike": ("39930", (140, 260, 820, 1000)), "bikew": ("39930", (0, 330, 1080, 1330)), "cyc": ("2013", (576, 810, 1094, 1094)), "taxi": ("4331", (300, 0, 900, 720)), "zeb": ("4343", (1300, 300, 1400, 1400)), "drv": ("42039", (1500, 700, 1100, 900)), "red": ("2013", (882, 297, 504, 504))}
CF = {}
T0 = {"cyc": 11.6, "red": 7.0, "drv": 1.0, "taxi": 5.75, "zeb": 2.0}; TN = {"taxi": 34, "zeb": 90, "cyc": 66}; EX = {"bike": .95, "bikew": .95, "zeb": .50, "taxi": 1.6}
def scene(k, t):
    """a few seconds of a clip, small, kept in memory (24 fps, loops back and forth)"""
    if k not in CF:
        i, cr = SCN[k]; CF[k] = [(np.clip(grade(at(i, T0.get(k, .2) + j / 24, cr, (420, 420)), EX.get(k, 1.5), 1.15, 1.15), 0, 1) * 255).astype(np.uint8) for j in range(TN.get(k, 132))]
    n = len(CF[k]) - 1; j = int(t * 24) % (2 * n); return CF[k][2 * n - j if j > n else j]
def drop(X, x, y, r, k, t, ph=0.0, lit=1.0, st=1.0, alpha=1.0, res=None):
    """one real-looking drop: irregular outline, inverted refracted scene, dark rim, crescent of light, small hot highlight"""
    R_ = int(r * 1.25 * max(1, st)) + 2; n = 2 * R_; x0, y0 = int(round(x)) - R_, int(round(y)) - R_; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    if a1 - a0 < 2 or b1 - b0 < 2 or r < 1.5: return
    v, u = np.mgrid[b0 - y0:b1 - y0, a0 - x0:a1 - x0].astype(np.float32); u = (u + .5 - R_) / r; v = (v + .5 - R_) / r; v = v / st; an = np.arctan2(v, u); top = np.clip(-v, 0, 1); u = u * (1 + .22 * top * (st - .8)); q = np.hypot(u, v) * (1 + .055 * np.sin(2 * an + ph) + .035 * np.sin(3 * an + 2.1 * ph)); al = np.clip((1 - q) * r / 1.5, 0, 1) * alpha
    z = np.sqrt(np.clip(1 - q * q, 0, 1)); m = .62 + .36 * q ** 3; S = scene(k, t); g = S.shape[0]; J = cv2.remap(S, ((-u * m) * .5 + .5) * g, ((-v * m) * .5 + .5) * g, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255 * lit
    J = J * (1 - .82 * np.clip(q, 0, 1) ** 7)[..., None]; cr = np.exp(-((q - .86) / .07) ** 2) * np.clip(v * .9 + .1, 0, 1); hi = np.exp(-(((u + .36) / .13) ** 2 + ((v + .50) / .075) ** 2)); J = J + cr[..., None] * np.float32([.42, .40, .36]) * (.35 + .5 * lit) + hi[..., None] * .85 * min(1, .35 + lit) * min(1, .35 + r / 70)
    B = X[b0:b1, a0:a1]; sd = np.exp(-(np.clip(q - 1, 0, 9) / .10)) * .45 * alpha; B *= (1 - sd * (q > 1))[..., None]; X[b0:b1, a0:a1] = B * (1 - al[..., None]) + J * al[..., None]
def glass(t, dim=1.0):
    f = cv2.resize(at("34562", .4 + (t % 6)), (180, 320), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; f = np.clip((f - .25) * 1.7, 0, 1) + f * .25; k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)).astype(np.float32); f = cv2.filter2D(f, -1, k / k.sum()); return cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC) * .50 * dim + np.float32([.020, .016, .012])
def field(seed=11, n=430):
    r = np.random.default_rng(seed); L = []; ks = ["car", "zeb", "cyc", "taxi", "drv", "red"]
    while len(L) < n:
        rad = float(np.clip(r.pareto(1.9) * 16 + 13, 13, 92)); x, y = r.uniform(-20, W + 20), r.uniform(-30, H + 30)
        if all((x - q[0]) ** 2 + (y - q[1]) ** 2 > (rad + q[2]) ** 2 * .92 for q in L): L.append((x, y, rad, ks[int(r.integers(6))], r.uniform(0, 6.28), r.uniform(0, 1), r.uniform(0, 1)))
        elif r.uniform() < .0005: break
    return L
KEEP = [(300, 560, 150, "car", .4), (770, 760, 176, "car", 2.9), (330, 1010, 128, "red", 2.9), (800, 1090, 128, "drv", 4.1)]; LOST = (560, 905, 92, "bike", 2.2)
def drops(o, t0, t1, fps=60):
    """33.40-39.75: too much of everything / the black blade passes and only what you expect stays lit / the rest lets go"""
    F = [d for d in field() if all((d[0] - q[0]) ** 2 + (d[1] - q[1]) ** 2 > (d[2] + q[2] * 1.12) ** 2 for q in KEEP + [LOST])]; rg = np.random.default_rng(3)
    for i in range(int(round((t1 - t0) * fps))):
        t = t0 + i / fps; s = t - 33.4; X = glass(s, 1 - .45 * ss(35.6, 36.4, t)); a = -.66 + 1.32 * ease((t - 35.55) / 1.05); al, sh, d = wiper(a, (540, 2560), 2440, 38); piv = np.array([540, 2560]); dirv = np.array([math.sin(a), -math.cos(a)])
        side = lambda x, y: -((x - piv[0]) * -dirv[1] + (y - piv[1]) * dirv[0]); done = lambda x, y: 0 if t < 35.55 else float(np.clip(side(x, y) / 60 + .3, 0, 1)); zz = 1 + .035 * s
        for x, y, r, k, ph, bn, q in F:
            tb = 33.32 + 1.75 * bn ** .75; g = min(1, max(0, (t - tb) / .22))
            if g <= 0: continue
            g = 1 + (1 - math.exp(-6 * g)) * 0 - (1 - g) ** 3; w_ = done(x, y); tf = 38.15 + .9 * q; fl = max(0, t - tf); yy_ = y + 90 * fl + 520 * fl * fl; st = 1 + .5 * min(1, fl * 2.2); drop(X, 540 + (x - 540) * zz, 960 + (yy_ - 960) * zz, r * g * zz * (1 - .10 * w_), k, (s * .9 + ph * .7) % 5.0 + .3, ph, 1.0 - .80 * w_, st)
        for j, (x, y, r, k, ph) in enumerate(KEEP): g = 1 - (1 - min(1, max(0, (t - 33.5 - .28 * j) / .30))) ** 3; w_ = done(x, y); br = 1 + .20 * ease((t - 36.2 - .16 * j) / .5) * w_; drop(X, 540 + (x - 540) * zz, 960 + (y - 960) * zz, r * g * br * zz, k, (.4 + s * .75 + j * .5) % 6, ph, 1.0 + .45 * w_ * ease((t - 36.1 - .16 * j) / .5), 1.06)
        x, y, r, k, ph = LOST; g = 1 - (1 - min(1, max(0, (t - 34.3) / .3))) ** 3; fl = max(0, t - 38.55); w_ = done(x, y); drop(X, 540 + (x - 540) * zz, 960 + (y + 60 * fl + 420 * fl * fl - 960) * zz, r * g * zz, k, 1 + s * .8, ph, 1.05 - .28 * w_ * (1 - ss(37.6, 38.1, t)), 1.06 + .35 * min(1, fl * 2))
        if 35.5 < t < 36.75: X = X * (1 - al) + sh * al
        o.w(X)
@shot
def s20():
    o = Out("s20", 60); drops(o, 33.40, 39.77); o.done()
@shot
def s23():
    """39.75-42.15 'It DELETES a motorcycle?!': one drop, the motorcycle still riding inside it; it trembles and lets go"""
    o = Out("s23", 60); rg = np.random.default_rng(8); N_ = [(rg.uniform(0, W), rg.uniform(0, H), rg.uniform(8, 46), rg.uniform(0, 6)) for _ in range(46)]; N_ = [q for q in N_ if math.hypot(q[0] - 540, (q[1] - 900) * .8) > 520]
    for i in range(145):
        t = i / 60; X = glass(2 + t * .6, .8); fl = max(0, t - 1.93); tr = (1 - .6 * min(1, fl * 9)) * (.4 + .6 * ss(.9, 1.9, t)); y = 900 + 5 * math.sin(t * 13) * tr + 16 * t + 2600 * fl * fl; st = 1.10 + .045 * t + .03 * math.sin(t * 13 + 1) * tr + 1.1 * fl
        for x_, y_, r_, p_ in N_: drop(X, x_, y_, r_, "car", (1 + t * .5 + p_) % 5, p_, .35, 1.05)
        X = cv2.GaussianBlur(X, (0, 0), 5); drop(X, 540 + 3 * math.sin(t * 9), y, 372 + 10 * ease(t / 1.6), "bikew", 3.0 + t, 1.1, 1.12, st); o.w(X)
    o.done()
if __name__ == "__main__":
    for k, f in list(S.items()):
        if not ONLY or k in ONLY: f()

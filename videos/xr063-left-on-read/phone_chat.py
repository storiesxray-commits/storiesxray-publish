"""s01-s02: Mixkit 100080 (hands put a green-screen phone on a desk) -> upright 9:16 night desk with OUR chat on the screen.
/opt/fv/bin/python phone_comp.py <100080.mp4> <out.mp4> <font700> <font500>"""
import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUTD, F7, F5, WHICH = sys.argv[1:6]; ST = [float(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None; W, H, FPS = 1080, 1920, 30; T0, DUR = 1.50, 3.4
# film clock of every phone-on-the-desk shot: (t0, t1, hands?, zoom from/to, look-at from/to in output pixels)
SH = dict(p01=(0, 1.30, 1, 1.0, 1.04, (556, 1075), (556, 1075)), p02=(1.30, 2.80, 0, 1.21, 1.30, (500, 900), (505, 890)), p18=(63.50, 64.90, 0, 1.85, 2.15, (610, 850), (630, 835)), p17=(61.47, 63.52, 0, 1.21, 1.31, (490, 900), (485, 890)), p05=(10.0, 11.42, 0, 1.21, 1.32, (470, 810), (478, 800)),
  p06=(13.40, 14.90, 0, 1.21, 1.30, (500, 1010), (490, 1050)), p16=(51.20, 53.60, 0, 1.24, 1.36, (490, 1060), (480, 1080)), h1=(53.58, 56.02, 0, 1.0, 1.05, (470, 1080), (470, 1080)), h2=(53.58, 56.02, 0, 1.0, 1.05, (470, 1080), (470, 1080)), p20=(61.62, 63.27, 0, 1.28, 1.40, (480, 1040), (470, 1060)))
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "0", "-i", SRC, "-an", "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); FR = []
while True:
    b = pr.stdout.read(3840 * 2160 * 3)
    if len(b) < 3840 * 2160 * 3: break
    FR.append(cv2.rotate(np.frombuffer(b, np.uint8).reshape(2160, 3840, 3), cv2.ROTATE_90_CLOCKWISE))
def key(f):
    g = f.astype(np.int16); d = g[..., 1] - np.maximum(g[..., 0], g[..., 2]); return np.clip((d - 26) / 60., 0, 1).astype(np.float32)
def quad(f, last=None):
    m = (key(f) > .5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cs = [c for c in cs if cv2.contourArea(c) > 9000]
    return (cv2.minAreaRect(np.vstack(cs)), sum(cv2.contourArea(c) for c in cs)) if cs else (last, 0)
def sides(f, r):
    """true corners: straight lines through the middle of each side (the glass has round corners and the lens has perspective)"""
    B = cv2.boxPoints(r); m = (key(f) > .5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); P = np.vstack([c for c in cs if cv2.contourArea(c) > 9000])[:, 0].astype(np.float32); Ls = []
    for i in range(4):
        a, b = B[i], B[(i + 1) % 4]; l = np.linalg.norm(b - a); u = (b - a) / l; v = np.array([-u[1], u[0]]); s = (P - a) @ u / l; d = np.abs((P - a) @ v); oth = min(np.linalg.norm(B[(i + 2) % 4] - b), l)
        k = (s > .28) & (s < .72) & (d < np.linalg.norm(B[(i + 2) % 4] - b) * .40)
        if k.sum() < 12: Ls.append((a, u)); continue
        vx, vy, x, y = cv2.fitLine(P[k], cv2.DIST_HUBER, 0, .01, .01)[:, 0]; Ls.append((np.array([x, y]), np.array([vx, vy])))
    X_ = lambda p, q: p[0] + p[1] * np.linalg.solve(np.stack([p[1], -q[1]], 1), q[0] - p[0])[0]
    return np.array([X_(Ls[i - 1], Ls[i]) for i in range(4)], np.float32)
(ctr, sz, ang), A = quad(FR[-8]); w0, h0 = min(sz), max(sz); box = cv2.boxPoints((ctr, sz, ang)); e = [box[(i + 1) % 4] - box[i] for i in range(4)]; L = max(e, key=np.linalg.norm); a0 = np.degrees(np.arctan2(L[1], L[0])); a0 = a0 if a0 > 0 else a0 + 180
print("rest phone", ctr, w0, h0, "angle", a0, "frames", len(FR))
S = W * .72 / w0; rot = a0 - 90 + 180
M = cv2.getRotationMatrix2D(ctr, rot, S); M[0, 2] += W * .375 - ctr[0]; M[1, 2] += H * .615 - ctr[1]
f7 = lambda s: ImageFont.truetype(F7, s); f5 = lambda s: ImageFont.truetype(F5, s)
MINT = (112, 208, 195); GREY = (56, 65, 80)
def cl(x): return max(0., min(1., x))
def ez(a, b, t): u = cl((t - a) / (b - a)); return u * u * (3 - 2 * u)
def blend(c, k, bg=(9, 12, 18)): return tuple(int(bg[i] + (c[i] - bg[i]) * k) for i in range(3))
def state(t):                                      # what the conversation shows at film time t: seen, typing, hi (word being reread)
    if NM in ("p17", "p18"): return dict(seen=1, typing=0, hi=-1)
    if t < 3: return dict(seen=ez(.30, .48, t), typing=ez(1.12, 1.28, t) * (1 - ez(2.02, 2.16, t)), hi=-1)
    if NM == "p06": return dict(seen=1, typing=1 - ez(14.02, 14.12, t), hi=-1, reply=("No.", ez(14.12, 14.30, t), 0))
    if NM == "p16": return dict(seen=1, typing=(1 - ez(51.62, 51.72, t)) + ez(52.62, 52.72, t) * (1 - ez(52.96, 53.06, t)), hi=-1, reply=("All good!", ez(51.70, 51.86, t) * (1 - ez(52.52, 52.64, t)), 1) if t < 52.7 else ("It's over.", ez(53.04, 53.20, t), 1))
    if NM in ("h1", "h2"): return dict(seen=0, typing=0, hi=-1, reply=("All good!" if NM == "h1" else "It's over.", 1, 1))
    if NM == "p20": return dict(seen=1, typing=ez(61.62, 61.74, t) * (1 - ez(62.80, 62.98, t)), hi=-1)
    return dict(seen=1, typing=0, hi=0 if t < 10.38 else 1 if t < 10.72 else 2)
def chat(t):
    st = state(t); s = 2; w, h = 640 * s, int(640 * s * h0 / w0); im = Image.new("RGB", (w, h), (9, 12, 18)); d = ImageDraw.Draw(im); u = s
    d.ellipse((36 * u, 70 * u, 112 * u, 146 * u), fill=(150, 112, 74)); d.text((74 * u, 108 * u), "J", font=f7(44 * u), fill=(255, 246, 232), anchor="mm"); d.text((134 * u, 108 * u), "Jamie", font=f7(44 * u), fill=(236, 241, 248), anchor="lm"); d.line((0, 176 * u, w, 176 * u), fill=(34, 40, 50), width=2 * u)
    y = 270 * u; d.rounded_rectangle((60 * u, y, 612 * u, y + 290 * u), 60 * u, fill=MINT); d.polygon([(612 * u, y + 200 * u), (630 * u, y + 290 * u), (540 * u, y + 290 * u)], fill=MINT)
    ink = (6, 33, 31); f = f7(112 * u); dim = blend(ink, .38, MINT); hi = st["hi"]; x = 98 * u
    d.text((x, y + 24 * u), "Are", font=f, fill=ink if hi in (-1, 0) else dim); d.text((x + d.textlength("Are ", font=f), y + 24 * u), "we", font=f, fill=ink if hi in (-1, 1) else dim); d.text((x, y + 138 * u), "okay?", font=f, fill=ink if hi in (-1, 2) else dim)
    k = st["seen"]
    if k > 0: d.text((612 * u, y + (302 + 14 * (1 - k)) * u), "Seen", font=f7(64 * u), fill=blend((255, 255, 255), k), anchor="ra")
    k = st["typing"]
    if k > 0:
        yy = y + 420 * u; d.rounded_rectangle((34 * u, yy, 254 * u, yy + 122 * u), 58 * u, fill=blend(GREY, k)); d.pieslice((22 * u, yy + 80 * u, 82 * u, yy + 122 * u), 90, 180, fill=blend(GREY, k))
        for i in range(3): b = .5 + .5 * np.sin((t * 1.5 - i * .17) * 2 * np.pi); r = (13 + 3 * b) * u; cx = (88 + 56 * i) * u; cy = yy + (62 - 9 * b) * u; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=blend((150 + int(90 * b),) * 3, k, blend(GREY, k)))
    if st.get("reply") and st["reply"][1] > 0:
        tx, k, maybe = st["reply"]; f = f7((112 if len(tx) < 5 else 88) * u); yy = y + (420 + 16 * (1 - k)) * u; wd = d.textlength(tx, font=f) + 84 * u; bx = (34 * u, yy, 34 * u + wd, yy + 158 * u); c = blend(GREY, k)
        if maybe:
            d.rounded_rectangle(bx, 60 * u, fill=blend(GREY, .55 * k)); dash = Image.new("L", im.size, 0); dd = ImageDraw.Draw(dash); dd.rounded_rectangle(bx, 60 * u, outline=255, width=6 * u); aa = np.array(dash); yg, xg = np.mgrid[0:aa.shape[0], 0:aa.shape[1]]; aa[((xg + yg) // (17 * u)) % 2 == 0] = 0; im.paste(blend((190, 202, 220), k), (0, 0), Image.fromarray(aa)); d = ImageDraw.Draw(im)
        else: d.rounded_rectangle(bx, 60 * u, fill=c); d.pieslice((20 * u, yy + 112 * u, 84 * u, yy + 158 * u), 90, 180, fill=c)
        d.text((76 * u, yy + 79 * u), tx, font=f, fill=blend((250, 252, 255), k, blend(GREY, k)), anchor="lm")
    d.rounded_rectangle((34 * u, h - 150 * u, 606 * u, h - 62 * u), 44 * u, outline=(60, 70, 86), width=3 * u); d.text((70 * u, h - 128 * u), "Message", font=f5(36 * u), fill=(104, 116, 134)); return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
NM = ''; C = chat(0); ch, cw = C.shape[:2]; n = int(DUR * FPS)
Q = []; sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
rest = sides(FR[-8], (ctr, sz, ang))
def order(B, ref): return min((np.roll(np.array(o), k, 0) for o in (B, B[::-1]) for k in range(4)), key=lambda q: np.linalg.norm(q - ref))
up = cv2.transform(rest[None], M)[0]; i0 = min(range(4), key=lambda i: up[i].sum()); rest = np.roll(rest, -i0, 0); up = cv2.transform(rest[None], M)[0]
if up[1][0] < up[2][0] - 50 and up[1][1] > up[0][1] + 200: rest = np.array([rest[0], rest[3], rest[2], rest[1]])
X = np.arange(W)[None]; Y = np.arange(H)[:, None]; last = rest; B_ = []
for k in range(n):                                              # corners per frame (area drop = a hand covers it -> keep the resting place once it is down)
    f = FR[min(len(FR) - 1, int(round((T0 * FPS) + k)))]; r, a = quad(f); full = a > .90 * A
    B_.append(order(sides(f, r), last).astype(np.float32) if full else None); last = B_[-1] if full else last
land = 8      # the phone touches the wood 0.27 s in (checked frame by frame) and does not move again
for i in range(4, land): B_[i] = None
print("lands at", land / FPS, "missing", [i for i, b in enumerate(B_[:land]) if b is None])
for i in range(n):
    if i >= land: B_[i] = rest.astype(np.float32)
kn = [i for i in range(n) if B_[i] is not None]
for i in range(n):
    if B_[i] is None: lo = max([j for j in kn if j < i] or [kn[0]]); hi = min([j for j in kn if j > i] or [kn[-1]]); t = (i - lo) / max(1, hi - lo); B_[i] = B_[lo] * (1 - t) + B_[hi] * t
warm = np.exp(-(((X - W * .10) / 620.) ** 2 + ((Y - H * .30) / 900.) ** 2)).astype(np.float32)
OUTF = 60
for nm in WHICH.split(","):
  NM = nm
  t0, t1, hands, z0, z1, c0, c1 = SH[nm]; T = ST or [t0 + i / OUTF for i in range(int((t1 - t0) * OUTF) + 2)]; w = None if ST else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(OUTF), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", f"{OUTD}/{nm}.mp4"], stdin=subprocess.PIPE); base = None
  for tf in T:
    t = tf - t0; e = t if hands else 3.3; kk = min(n - 1, int(round(e * FPS))); src = min(len(FR) - 1, int(round(T0 * FPS + e * FPS)))
    fa = FR[src]; f = fa; 
    if hands and e * FPS % 1 > .01 and src + 1 < len(FR): fl = None
    if base is None or hands:
        q = cv2.transform(B_[kk][None], M)[0].astype(np.float32); im = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255; K = cv2.GaussianBlur(cv2.warpAffine(key(f), M, (W, H), flags=cv2.INTER_LINEAR), (0, 0), 1.1)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); ty = ((hsv[..., 1] > .42) & (((hsv[..., 0] > 150) & (hsv[..., 0] < 265)) | ((hsv[..., 0] > 38) & (hsv[..., 0] < 70)) | ((hsv[..., 0] < 8) & (hsv[..., 1] > .7))) & (K < .02)).astype(np.float32); ty = cv2.GaussianBlur(cv2.dilate(ty, np.ones((7, 7))), (0, 0), 3)[..., None]; im = im * (1 - ty) + np.clip(cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 2)[..., None] * np.array([.50, .74, 1.0], np.float32) * 1.1, 0, .9) * ty
        im[..., 1] -= np.maximum(0, im[..., 1] - np.maximum(im[..., 0], im[..., 2])) * .95; lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]; bg = np.power(np.clip(im * .62 + lum * .38, 0, 1), 1.45) * np.array([.66, .66, .72]) * (.34 + 1.15 * warm[..., None] * np.array([.62, .86, 1.12]))
        gl = np.zeros((H, W), np.float32); cv2.fillConvexPoly(gl, q.astype(np.int32), 1.0); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(gl, (W // 8, H // 8)), (0, 0), 13), (W, H)); bg += np.power(im, 1.2) * gl[..., None] * np.array([.66, .62, .44]) * .60
        P = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]), q); glass = np.array([.030, .026, .024]) + .05 * warm[..., None] * np.array([.6, .85, 1.1]); base = 1
    s = cv2.warpPerspective(chat(tf), P, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255 * 1.04 + glass
    o = bg * (1 - K[..., None]) + s * K[..., None]; u = (tf - t0) / (t1 - t0); z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u; A = np.float32([[z, 0, W / 2 - z * cx + (0 if z > 1.2 else z * cx - W / 2 - (z - 1) * cx)], [0, z, H * .46 - z * cy + (0 if z > 1.2 else z * cy - H * .46 - (z - 1) * cy)]])
    o = (np.clip(cv2.warpAffine(np.clip(o, 0, 1), A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 0, 1) * 255).astype(np.uint8)
    if ST: cv2.imwrite(f"{OUTD}/{nm}_{tf}.jpg", o)
    else: w.stdin.write(o.tobytes())
  if w: w.stdin.close(); w.wait()
  print("ok", nm)

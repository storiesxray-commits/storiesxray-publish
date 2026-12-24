"""s01-s02: Mixkit 100080 (hands put a green-screen phone on a desk) -> upright 9:16 night desk with OUR chat on the screen.
/opt/fv/bin/python phone_comp.py <100080.mp4> <out.mp4> <font700> <font500>"""
import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT, F7, F5 = sys.argv[1:5]; W, H, FPS = 1080, 1920, 30; T0, DUR, OFF = 1.50, 3.0, 2.19      # source start, length, moment (film) the screen sleeps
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
def chat():
    s = 2; w, h = 640 * s, int(640 * s * h0 / w0); im = Image.new("RGB", (w, h), (9, 12, 18)); d = ImageDraw.Draw(im); u = s
    d.ellipse((36 * u, 70 * u, 112 * u, 146 * u), fill=(70, 80, 96)); d.ellipse((60 * u, 84 * u, 88 * u, 112 * u), fill=(150, 160, 176)); d.pieslice((46 * u, 112 * u, 102 * u, 168 * u), 180, 360, fill=(150, 160, 176)); d.ellipse((36 * u, 70 * u, 112 * u, 146 * u), outline=(9, 12, 18), width=1)
    d.rounded_rectangle((134 * u, 92 * u, 300 * u, 112 * u), 10 * u, fill=(58, 66, 80)); d.line((0, 176 * u, w, 176 * u), fill=(34, 40, 50), width=2 * u)
    y = 330 * u; d.rounded_rectangle((34 * u, y, 606 * u, y + 300 * u), 62 * u, fill=(48, 56, 70)); d.text((74 * u, y + 34 * u), "Are we", font=f7(118 * u), fill=(250, 252, 255)); d.text((74 * u, y + 146 * u), "okay?", font=f7(118 * u), fill=(250, 252, 255)); d.text((44 * u, y + 322 * u), "now", font=f5(34 * u), fill=(120, 132, 150))
    d.rounded_rectangle((34 * u, h - 150 * u, 606 * u, h - 62 * u), 44 * u, outline=(60, 70, 86), width=3 * u); d.text((70 * u, h - 128 * u), "Message", font=f5(36 * u), fill=(104, 116, 134)); return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
C = chat(); ch, cw = C.shape[:2]; n = int(DUR * FPS); w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "11", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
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
for k in range(n):
    t = k / FPS; f = FR[min(len(FR) - 1, int(round((T0 * FPS) + k)) + (18 if t >= 1.30 else 0))]; q = cv2.transform(B_[k][None], M)[0].astype(np.float32)
    im = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA if S < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255; K = cv2.GaussianBlur(cv2.warpAffine(key(f), M, (W, H), flags=cv2.INTER_LINEAR), (0, 0), 1.1)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); ty = ((hsv[..., 1] > .42) & (((hsv[..., 0] > 150) & (hsv[..., 0] < 265)) | ((hsv[..., 0] > 38) & (hsv[..., 0] < 70)) | ((hsv[..., 0] < 8) & (hsv[..., 1] > .7))) & (K < .02)).astype(np.float32); ty = cv2.GaussianBlur(cv2.dilate(ty, np.ones((7, 7))), (0, 0), 3)[..., None]; im = im * (1 - ty) + np.clip(cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 2)[..., None] * np.array([.50, .74, 1.0], np.float32) * 1.1, 0, .9) * ty      # coloured desk toys -> wood brown
    spill = np.maximum(0, im[..., 1] - np.maximum(im[..., 0], im[..., 2])); im[..., 1] -= spill * .95
    on = 1 - sm(OFF, OFF + .42, t); P = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]), q); s = cv2.warpPerspective(C, P, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
    lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]; bg = (im * .62 + lum * .38); bg = np.power(np.clip(bg, 0, 1), 1.55) * np.array([.60, .60, .66]) * (.20 + 1.05 * warm[..., None] * np.array([.62, .86, 1.12]))      # the desk at night, one warm lamp on the left
    sh = 1 - .62 * np.exp(-((X - (W * 1.25 - (t - 1.55) * 1500 + Y * .22)) / 330.) ** 2) if t > 1.5 else 1.0; bg = bg * (sh[..., None] if t > 1.5 else 1)      # the reader walks away: the lamp loses them
    gl = np.zeros((H, W), np.float32); cv2.fillConvexPoly(gl, q.astype(np.int32), 1.0); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(gl, (W // 8, H // 8)), (0, 0), 13), (W, H)); bg += np.power(im, 1.2) * gl[..., None] * np.array([.62, .50, .40]) * .42 * on      # the screen lights the wood and the fingers
    glass = np.array([.036, .031, .029]) + .085 * (sh[..., None] if t > 1.5 else 1) * warm[..., None] * np.array([.6, .85, 1.1]) + .035 * np.exp(-((X * .8 + Y * .35 - 760) / 90.) ** 2)[..., None]; s = s * (1.02 * on) + glass
    o = bg * (1 - K[..., None]) + s * K[..., None]; z = 1 + .035 * sm(0, 3, t)
    if t >= 1.30: z *= 1.17                                         # s02: closer
    o = cv2.warpAffine(np.clip(o, 0, 1), cv2.getRotationMatrix2D((W * .515, H * .56), 0, z), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); w.stdin.write((np.clip(o, 0, 1) * 255).astype(np.uint8).tobytes())
w.stdin.close(); w.wait(); print("ok")

"""xr067 storyboard: 10 frames, real takes + our wax world + two sketches (tunnel). python3 videos/xr067-lock-check/storyboard.py <folder with the Coverr takes>"""
import sys, os, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{D}/../../engine/wax"); import wax as x
from PIL import Image, ImageDraw, ImageFont
TAKE = f"{sys.argv[1]}/woman-leaving-the-house-5furkonqu1.mp4"; W, H = 540, 960; r = np.random.default_rng(5)
def take(t):
    c = cv2.VideoCapture(TAKE); c.set(0, t * 1000); return cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2RGB).astype(np.float32) / 255
def hole(cx=270, cy=400, s=1.0):
    y, X = np.mgrid[0:H, 0:W].astype(np.float32); X = (X - cx) / s; y = (y - cy) / s
    a = np.hypot(X, y) - 178; w = 62 + np.clip(y - 90, 0, 400) * .22; b = np.maximum(np.abs(X) - w, np.maximum(-y, y - 395)); return np.minimum(a, b) * s
def keyhole(t, fx, fy=470, sc=.86, key=None, bolt=0, warm=1.):
    """inside the lock: brass around, her outside. fx, fy = the point of the take that sits in the centre of the hole"""
    f = take(t); M = np.float32([[sc, 0, 270 - fx * sc], [0, sc, 400 - fy * sc]]); v = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE) ** 2.2 * 1.15 * np.float32([1.04, 1, .92])
    d = hole(); n = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=5, sigmaY=5); n /= n.std()
    gy, gx = np.gradient(cv2.GaussianBlur(d, (0, 0), 3)); wall = np.exp(-np.clip(d, 0, None) / 15) * (.45 + .45 * np.clip(-gy * .9 + gx * .3 + .4, 0, 1)) + .045 * np.exp(-np.clip(d, 0, None) / 150)
    step = np.exp(-((d - 46) / 4) ** 2) * .16; br = (wall + step)[..., None] * np.float32([1.0, .58, .22]) * (1 + .05 * n[..., None]) * warm + np.float32([.010, .008, .007])
    m = np.clip(.5 - d / 2.4, 0, 1)[..., None]; o = v * m + br * (1 - m)
    if key is not None:
        k, a = key; o = o * (1 - a[..., None]) + k * a[..., None]
    if bolt: b = np.zeros((H, W), np.float32); b[:, :int(W * bolt)] = 1; b = cv2.GaussianBlur(b, (0, 0), 1.2)[..., None]; g = np.linspace(.03, .30, W)[None, :, None] * np.float32([.9, .8, .66]) * (1 + .08 * n[..., None]); o = o * (1 - b) + g * b
    return x.grade(cv2.GaussianBlur(o, (0, 0), .6), 1.15, .35)[..., ::-1]
def key_in():
    """the real key of the wax world, bit first, rising into the hole against the light"""
    u = x.under(); a = cv2.GaussianBlur((u > 0).astype(np.float32), (0, 0), 1.2); gy, gx = np.gradient(cv2.GaussianBlur(u, (0, 0), 3)); lit = np.clip(.10 - gx * 9 - gy * 7, 0, 1) + .35 * np.clip(gx * 9, 0, 1)
    c = np.dstack([lit, a]); q = cv2.getRotationMatrix2D((x.W / 2, 619), -14, 1.15); q[0, 2] += 232 - x.W / 2; q[1, 2] += 700 - 619; c = cv2.warpAffine(c, q, (W, H), flags=cv2.INTER_AREA); c = cv2.GaussianBlur(c, (0, 0), 1.0)
    return (c[..., :1] * np.float32([1.0, .55, .20]) * .50 + np.float32([.020, .014, .009])).astype(np.float32), np.clip(c[..., 1], 0, 1)
def worn(h, n, soft):
    q = np.random.default_rng(3)
    for i in range(n): h = x.press(h, *q.normal(0, .15, 2), q.normal(0, 1.8), .40, crumble=.6)
    if soft: h = cv2.GaussianBlur(h, (0, 0), soft)
    return h.astype(np.float32)
N = [0]
def wx(h, **k):   # the wax frames are slow: kept in out/ between runs
    N[0] += 1; f = f"{D}/../../out/xr067-lock-check/look/wx{N[0]}.png"
    if not os.path.exists(f): cv2.imwrite(f, x.grade(x.frame(h, W, H, spp=10, ns=20, **k)))
    return cv2.imread(f)[..., ::-1]
def tunnel():
    o = np.zeros((H, W, 3), np.float32) + np.float32([.008, .010, .012]); n = 13
    for i in range(n):
        s = 1.75 * .74 ** i; d = hole(270, 400 + 40 * (1 - .74 ** i), s); g = .05 + .75 * (i / n) ** 2.2; ring = np.exp(-(d / (9 * s + 1)) ** 2) * g; o += ring[..., None] * (np.float32([1, .62, .28]) * (1 - i / n) + np.float32([.35, 1, .82]) * i / n) * .55
    for sx in (-1, 1): cv2.line(o, (270 + sx * 230, 959), (270 + sx * 9, 470), (.42, .30, .17), 5, cv2.LINE_AA)
    g = np.zeros((H, W), np.float32); cv2.circle(g, (270, 432), 15, 1, -1, cv2.LINE_AA); o += (g * 3)[..., None] * np.float32([.55, 1, .85]) + (cv2.GaussianBlur(g, (0, 0), 28) * 9)[..., None] * np.float32([.2, .75, .6]); cv2.ellipse(o, (270, 640), (150, 44), 0, 0, 360, (.30, .85, .72), 2, cv2.LINE_AA); cv2.ellipse(o, (270, 760), (215, 66), 0, 0, 360, (.18, .5, .43), 2, cv2.LINE_AA)
    return x.grade(o, 1.2, .3)[..., ::-1]
def ringed(im):
    o = im.astype(np.float32) / 255; g = np.zeros((H, W), np.float32)
    for k, a in ((150, .5), (235, 1), (262, .6)): cv2.ellipse(g, (280, 590), (k, int(k * .72)), 0, 0, 360, a, 3, cv2.LINE_AA)
    g = np.clip(g + cv2.GaussianBlur(g, (0, 0), 9) * 1.3, 0, 1)[..., None]; return (np.clip(o * (1 - g * .75) + g * np.float32([.52, .91, .86]) * .85, 0, 1) * 255).astype(np.uint8)
b = x.base(); one = x.press(b); w4 = worn(b, 9, 5); w7 = worn(b, 16, 13); C = dict(cam=(0, -11, 17), tgt=(0, -.3, 0))
deep = x.press(b, depth=.56)
F = [(keyhole(9, 925, 470, key=key_in()), "Did you lock the door?", "Estamos adentro de la cerradura. Ella nos mira y la llave se nos viene encima."),
 (keyhole(13.4, 850, 460), "Yes. I think. Hold on.", "Contesta que sí y enseguida duda. Vuelve a mirar."),
 (wx(one, key=(.35, .6, 3.0, 4, 9), **C), "A memory is like a key pressed in wax.", "Una sola vez: se leen todos los dientes."),
 (wx(w4, key=(-.25, .9, 2.6, -5, 7), **C), "Check again and again, and it gets blurry.", "Cada vez que vuelve, aprieta en el mismo lugar."),
 (wx(w7, light=.8, **C), "Mostly right. But you stop trusting it.", "Se nota que hubo una llave. Ya no se sabe cuál."),
 (keyhole(15.1, 880, 500), "Then why can't I remember the first time?", "La puerta se cierra: el momento exacto que nadie recuerda."),
 (wx(b, key=(.3, .3, 4.2, -14, 12), **C), "Your hands did it on autopilot.", "La llave giró, pero nunca tocó la cera. No quedó marca."),
 (tunnel(), "Train drivers point, and say it out loud.", "El ojo de la llave se vuelve túnel. (Boceto) Acá va la placa del canal, justo antes."),
 (ringed(wx(deep, light=1.1, **C)), "Look. Point. Say it. One deep print.", "Una vez, a propósito: la marca más nítida del video."),
 (keyhole(17.2, 800, 600, bolt=.24), "Locked.", "Su sombra se va sin mirar atrás. Y vuelve a empezar.")]
f1 = ImageFont.truetype(f"{D}/../../assets/fonts/SpaceGrotesk-Bold.ttf", 27) if os.path.exists(f"{D}/../../assets/fonts/SpaceGrotesk-Bold.ttf") else ImageFont.truetype("DejaVuSans-Bold.ttf", 24); f2 = ImageFont.truetype("DejaVuSans.ttf", 19)
def wrap(d, s, f, w):
    L = [""]
    for k in s.split(): L[-1:] = [f"{L[-1]} {k}".strip()] if d.textlength(f"{L[-1]} {k}", font=f) <= w else [L[-1], k]
    return L
S = Image.new("RGB", (5 * 560 + 20, 2 * 1160 + 20), (14, 15, 17)); d = ImageDraw.Draw(S)
for i, (im, a, c) in enumerate(F):
    X, Y = 20 + i % 5 * 560, 20 + i // 5 * 1160; S.paste(Image.fromarray(np.ascontiguousarray(im)), (X, Y)); y = Y + 972
    for l in wrap(d, f"{i+1}. {a}", f1, 530): d.text((X, y), l, font=f1, fill=(255, 255, 255)); y += 34
    for l in wrap(d, c, f2, 530): d.text((X, y + 4), l, font=f2, fill=(134, 232, 219)); y += 25
S.save(f"{D}/storyboard.jpg", quality=90)

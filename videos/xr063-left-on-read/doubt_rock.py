"""graph shot, entirely ours (25/12 re-edit): a closed rock is opened by the line; doubt is highest exactly half way, and stress follows it. python3 doubt_rock.py <dr0.jpg> <dr1.jpg> <out.mp4> [stills]"""
import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W, H, T0, T1 = 1080, 1920, 54.587, 57.92; ST = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
A, B = (cv2.imread(p) for p in sys.argv[1:3]); FN = ImageFont.truetype("assets/fonts/SpaceGrotesk-700.ttf", 74)
sm = lambda a, b, t: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((t - a) / (b - a), 0, 1)); MINT = np.array([219, 232, 134], np.float32)
scan = lambda t: -.04 + .54 * sm(55.35, 56.45, t) + .56 * sm(56.70, 57.50, t) + .003 * np.sin(t * 6)
def doubt(t): p = np.clip(scan(t), 0, 1); return .08 + .82 * 4 * p * (1 - p)          # none when it is closed for sure or open for sure, all of it at half
stress = lambda t: doubt(t - .09) * .90 + .03 + .022 * np.sin(t * 13) + .013 * np.sin(t * 23 + 1)
X = lambda t: 120 + 840 * (t - T0) / (T1 - T0); Y = lambda v: 800 - 400 * v
yy = np.arange(H, dtype=np.float32)[:, None, None]; top = 1 - .45 * np.clip((980 - yy) / 380, 0, 1); lut = None
def lab():
    L = []
    for x, tx, col in ((120, "doubt", (134, 232, 219)), (440, "stress", (255, 255, 255))):
        im = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((x, 66, x + 28, 94), fill=col + (255,)); d.text((x + 46, 80), tx, font=FN, fill=col + (255,), anchor="lm"); L.append(np.array(im))
    a = np.maximum(L[0], L[1]).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255
LC, LA = lab()
def curve(o, f, t, col, w):
    ts = np.append(np.arange(T0, t, .008), t); p = np.stack([X(ts), [Y(f(q)) for q in ts]], 1); m = np.zeros((560, W), np.uint8); q = np.int32((p - [0, 340]) * 16); cv2.polylines(m, [q], False, 255, w, cv2.LINE_AA, 4); cv2.circle(m, tuple(int(v) for v in q[-1]), 17 * 16, 255, -1, cv2.LINE_AA, 4)
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, 140), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, 560)); r = o[340:900]; r += g[..., None] / 255 * col * .45; k = m[..., None] / 255.; r *= 1 - k; r += col * k
w = None if ST else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "11", "-pix_fmt", "yuv420p", sys.argv[3]], stdin=subprocess.PIPE)
for n in (range(int((T1 - T0) * 60) + 2) if not ST else [round((s - T0) * 60) for s in ST]):
    t = T0 + n / 60; u = n / 60 / (T1 - T0); z = 1.0 + .075 * u; M = np.float32([[z, 0, 540 * (1 - z)], [0, z, 1180 * (1 - z)]]); a, b = (cv2.warpAffine(i, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for i in (A, B))
    s = scan(t) * W; lx = np.arange(W, dtype=np.float32) - s; k = np.clip(.5 - lx, 0, 1)[None, :, None]; o = b * k + a * (1 - k)
    g = np.where(lx < 0, np.exp(lx * .024) * .13, np.exp(-lx * .055) * .10) + np.clip(1.4 - np.abs(lx) / 2.2, 0, 1) * .95; o = (o + g[None, :, None] * 255 * MINT / 232) * top
    curve(o, doubt, t, MINT, 12); curve(o, stress, t, np.array([255, 255, 255], np.float32), 9); al = LA * sm(54.70, 55.05, t); r = o[232:392]; r *= 1 - al; r += LC * al
    o = np.clip(o, 0, 255).astype(np.uint8)
    if ST: cv2.imwrite(f"{sys.argv[3]}_{t:.2f}.jpg", o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()

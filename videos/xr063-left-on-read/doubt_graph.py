"""s18: doubt and stress drawn together over the volunteer, on the words 'rose' and 'fell'. python doubt_graph.py face_clip out.mp4 font [stills]"""
import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W, H, T0, D = 1080, 1920, 53.25, 3.42; ST = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None; c = cv2.VideoCapture(sys.argv[1]); fps = c.get(5); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
sm = lambda a, b, t: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((t - a) / (b - a), 0, 1)); fn = ImageFont.truetype(sys.argv[3], 74); S = 2
doubt = lambda t: .10 + .80 * sm(54.35, 55.25, t) * (1 - sm(55.38, 56.0, t)) + .72 * sm(56.05, 56.75, t) + .02 * np.sin(t * 5); stress = lambda t: doubt(t - .10) * .90 + .02 + .025 * np.sin(t * 13) + .015 * np.sin(t * 23 + 1)
X = lambda t: 110 + 800 * (t - 53.3) / 3.3; Yp = lambda v: 1080 - 520 * v
def curve(img, fnc, t, col, w):
    ts = np.arange(53.3, max(53.32, t), .008); p = np.stack([X(ts), Yp(fnc(ts))], 1); m = np.zeros((H, W), np.float32); cv2.polylines(m, [np.int32(p * 16)], False, 1.0, w, cv2.LINE_AA, 4); hd = p[-1]; cv2.circle(m, tuple(np.int32(hd * 16)), 17 * 16, 1.0, -1, cv2.LINE_AA, 4); m = np.clip(m, 0, 1); g = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4)), (0, 0), 7), (W, H)); img = img + g[..., None] * np.array(col) * .55; return img * (1 - m[..., None]) + np.array(col) * m[..., None], hd
w = None if ST else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
for n in range(int(D * 60) + 2):
    t = T0 + n / 60
    if ST and not any(abs(t - s) < 1 / 120 for s in ST): continue
    f = F[min(len(F) - 1, int(n / 60 * fps))].astype(np.float32) / 255; f = cv2.warpAffine(f, cv2.getRotationMatrix2D((540, 700), 0, 1.10 + .02 * n / 60), (W, H)); sml = cv2.resize(f, (W // 6, H // 6), interpolation=cv2.INTER_AREA); bg = cv2.resize(cv2.GaussianBlur(sml, (0, 0), 1.6), (W, H)) * .42 * np.array([1.05, .98, .85])
    for k in range(5): y = int(Yp(k / 4)); bg[y - 1:y + 1, 110:990] += .05
    o, a = curve(bg, doubt, t, (.86, .91, .53), 12); o, b = curve(o, stress, t, (1., 1., 1.), 10); im = Image.fromarray((np.clip(o, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im); k = sm(53.5, 53.9, t)
    if k > 0:
        for tx, col, y, x in (("doubt", (134, 232, 219), 395, 110), ("stress", (255, 255, 255), 395, 420)): L = Image.new("L", (W, H), 0); ImageDraw.Draw(L).text((x + 44, y), tx, font=fn, fill=int(255 * k), anchor="lm"); ImageDraw.Draw(L).ellipse((x, y - 14, x + 28, y + 14), fill=int(255 * k)); im.paste(col, (0, 0), L)
    o = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    if ST: cv2.imwrite(f"{sys.argv[2]}_{t:.2f}.jpg", o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()

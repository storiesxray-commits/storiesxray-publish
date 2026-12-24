"""s16: the two options one above the other, named: almost certain (the snake is there) and 50-50 (the line stops halfway). two_rocks.py <o64 dir> out.mp4 font [stills]"""
import cv2, numpy as np, glob, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
A = sorted(glob.glob(sys.argv[1] + "/s11k/*.jpg"))[50:94]; B = sorted(glob.glob(sys.argv[1] + "/s15/*.jpg"))[52:82]; ST = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None; D = 2.85; f = ImageFont.truetype(sys.argv[3], 84)
sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
def at(L, u):
    x = u * (len(L) - 1); i = int(x); k = x - i; a = cv2.imread(L[i]).astype(np.float32); return a if k < .01 or i + 1 >= len(L) else a * (1 - k) + cv2.imread(L[i + 1]).astype(np.float32) * k
def panel(im, y0): im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC); return im[y0:y0 + 960]
w = None if ST else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
for n in range(int(D * 60)):
    t = n / 60
    if ST and not any(abs(t - s) < 1 / 120 for s in ST): continue
    u = t / D; o = np.vstack([panel(at(A, u), 420), panel(at(B, u), 415)]); hot = 1 - sm(.55, .95, t) + sm(1.25, 1.65, t) * 0; k1 = 1 - .45 * sm(1.15, 1.55, t); k0 = .55 + .45 * sm(1.15, 1.55, t); o[:960] *= k1; o[960:] *= k0                                  # the eye goes to one, then to the other
    o[:190] *= np.linspace(.35, 1, 190)[:, None, None]; o[960:1150] *= np.linspace(.35, 1, 190)[:, None, None]; o[957:963] = (236, 247, 191); im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(im)
    for tx, y, k in (("almost certain", 210, k1), ("50-50", 1062, k0)): d.text((540, y + 3), tx, font=f, fill=(8, 12, 20), anchor="mm", stroke_width=5, stroke_fill=(8, 12, 20)); d.text((540, y), tx, font=f, fill=tuple(int(c * (.45 + .55 * k)) for c in ((255, 255, 255) if y < 960 else (134, 232, 219))), anchor="mm")
    o = np.array(im)[..., ::-1]
    if ST: cv2.imwrite(f"{sys.argv[2]}_{t:.2f}.jpg", o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()

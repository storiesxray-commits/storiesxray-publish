"""Composite the Blender pilot plates into a short clip (2.5D parallax camera + the lamp switching on).
python3 engine/blender/comp_pilot.py out/zz-blender-pilot  -> out/zz-blender-pilot/pilot.mp4 (+ compare.jpg)"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image
D = sys.argv[1]; FPS = 60; W, H = 1080, 1920
night = Image.open(f"{D}/night_bg.png").convert("RGB"); lit = Image.open(f"{D}/lit_bg.png").convert("RGB")
fg = Image.open(f"{D}/night_fg.png").convert("RGBA")
PW, PH = night.size                     # 1350 x 2400 (1.25x of the frame)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def view(img, s, cx, cy):
    """crop a W x H window from the plate scaled by s (s=1 -> the plate shown at 0.8x, i.e. full frame), centred on (cx, cy) in plate px"""
    k = s * W / PW; w, h = W / k, H / k
    x0 = min(max(cx - w / 2, 0), PW - w); y0 = min(max(cy - h / 2, 0), PH - h)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
T = 6.4; N = int(T * FPS)
grain = np.random.default_rng(3)
os.makedirs(f"{D}/frames", exist_ok=True)
COAT = (PW * 0.5, PH * 0.5)             # the coat sits at the centre of the plate
for i in range(N):
    t = i / FPS
    # camera: slow push toward the coat (0-3.0 s), the lamp comes on (3.0-3.6 s), slow pull back (3.6-6.4 s)
    push = ease(t / 3.0); back = ease((t - 3.6) / 2.8)
    s = 1.0 + 0.16 * push - 0.12 * back; cy = PH * (0.52 - 0.03 * push + 0.02 * back)
    a = view(night, s, COAT[0], cy)
    k = ease((t - 3.0) / 0.6)
    if k > 0: a = Image.blend(a, view(lit, s, COAT[0], cy), k)
    # foreground (blanket + feet) is nearer: it moves more and grows faster -> parallax
    sf = 1.0 + 0.32 * push - 0.24 * back; f = view(fg, sf, PW * 0.5, PH * (0.5 + 0.04 * push - 0.03 * back))
    if k > 0:   # the duvet warms up with the lamp
        r, g, b, al = f.split(); warm = Image.merge("RGB", (r.point(lambda v: min(255, int(v * (1 + 0.35 * k)))), g.point(lambda v: int(v * (1 + 0.12 * k))), b.point(lambda v: int(v * (1 - 0.1 * k))))); f = Image.merge("RGBA", (*warm.split(), al))
    a.paste(f, (0, 0), f)
    arr = np.asarray(a).astype(np.float32)
    arr += grain.normal(0, 3.2, arr.shape[:2])[..., None]            # fine film grain
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.38 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1)
    arr *= v[..., None]
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f"{D}/frames/f{i:04d}.jpg", quality=95)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{D}/frames/f%04d.jpg", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", f"{D}/pilot.mp4"], check=True)
print("ok", N, "frames")

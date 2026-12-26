"""The front panel of a gas stove with one knob that says OFF: what somebody looks at when they check a stove.
Shaded from a height map (steel, black knob, painted white mark), linear light, so it can sit under real footage in the same photo.
panel(w, h, ang) -> linear RGB float32; ang 0 = OFF (mark up), 1 = on (a quarter turn to the left)"""
import os, numpy as np, cv2
from functools import lru_cache
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
def _text(w, h, C, R):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'knob_ink.png')      # drawn once, so the render machines need neither the font nor Pillow
    if (w, h) == (830, 600) and os.path.exists(f): return cv2.imread(f, 0).astype(np.float32) / 255
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (w * 2, h * 2), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, int(R * .82)); g = ImageFont.truetype(FONT, int(R * .36)); cx, cy = C[0] * 2, C[1] * 2
    d.text((cx, cy - R * 2.66 - R * .22), "OFF", font=f, fill=255, anchor="mm")
    for k in range(15):      # the scale: bigger dots = bigger flame
        a = np.radians(180 - k * 11.5 + 4); q = R * (.030 + .0042 * (14 - k)); x, y = cx + R * 2.66 * np.cos(a), cy + R * 2.66 * np.sin(a); d.ellipse((x - q, y - q, x + q, y + q), fill=215)
    d.text((cx - R * 3.10, cy + R * .02), "HI", font=g, fill=235, anchor="mm")
    return cv2.GaussianBlur(np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255, (0, 0), .7)
def _sm(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
@lru_cache(64)
def panel(w, h, ang):
    C = (w * .5, h * .57); R = h * .235; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (x - C[0]) / R, (y - C[1]) / R; r = np.hypot(X, Y); th = np.radians(-90 * ang); u, v = X * np.cos(th) + Y * np.sin(th), -X * np.sin(th) + Y * np.cos(th)      # v = -1 is where the mark points
    rng = np.random.default_rng(3); br = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=.6); br /= br.std(); sp = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.1); sp /= sp.std(); sm = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 46); sm /= sm.std()
    # heights: a ring in the panel, the skirt of the knob, the bar you grip
    skirt = (1 - _sm(.90, 1.0, r)) * .30 + (1 - _sm(.74, .86, r)) * .10; bw = .27 + .03 * np.cos(v * 1.4); d = np.maximum(np.abs(u) - bw, np.abs(v) - .93); bar = (1 - _sm(-.17, .02, d)) * .62; bar *= 1 - .22 * (u / .3) ** 2 * (d < .02)
    H = np.maximum(skirt, bar * (r < 1.02) + .30 * (bar > .02)) ; H = cv2.GaussianBlur(H.astype(np.float32), (0, 0), max(R / 95, .8)); gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3) / 8 * R; gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3) / 8 * R; n = np.dstack([-gx, -gy, np.ones_like(gx)]); n += np.dstack([sp, sp * 0, sp * 0]) * .012; n /= np.linalg.norm(n, axis=2, keepdims=True); k = _sm(1.015, .985, r) if False else 1 - _sm(.985, 1.015, r)
    def soft(n, d, g): d = np.array(d, float); d /= np.linalg.norm(d); hv = d + [0, 0, 1]; hv /= np.linalg.norm(hv); return np.clip(n @ hv, 0, 1) ** g
    # steel: brushed sideways, one long light from above left
    st = .070 + .030 * np.exp(-((y / h - .10) / .30) ** 2) + .115 * np.exp(-(((x + y * .35) / w - .24) / .17) ** 2) * (1 - .55 * y / h); st = st * (1 + .045 * br + .05 * sm); st *= 1 - .45 * (np.hypot((x / w - .5) * 1.5, (y / h - .5) * 1.1)) ** 2
    s1 = cv2.GaussianBlur(np.roll((r < 1.02).astype(np.float32), (int(R * .17), int(R * .13)), (0, 1)), (0, 0), R * .13); s2 = cv2.GaussianBlur((r < 1.04).astype(np.float32), (0, 0), R * .035); st *= (1 - .78 * s1) * (1 - .5 * s2)
    rim = np.exp(-((r - 1.10) / .022) ** 2) * (.35 + .65 * np.clip(-Y / 1.1 - X * .3, 0, 1)); st = st + rim * .16
    ink = _text(w, h, C, R); steel = st[..., None] * np.float32([1.0, .97, .93]); steel = steel * (1 - ink[..., None]) + ink[..., None] * np.float32([.72, .70, .66]) * (.62 + 2.2 * st[..., None])
    # knob: black plastic, a soft window on it, a painted mark
    dif = np.clip(n @ (np.array([-.45, -.62, .65])), 0, 1); kn = .012 + .020 * dif + .34 * soft(n, (-.55, -.85, .55), 26) + .10 * soft(n, (.9, -.2, .5), 34) + .030 * soft(n, (-.2, -.5, 1), 5); ao = 1 - .55 * np.exp(-np.clip(d, 0, 9) / .10) * (d > .0) * (r < 1); kn = kn * ao; kn = kn * (1 + .035 * sp)
    mk = (1 - _sm(.030, .046, np.abs(u))) * _sm(-.90, -.86, v) * (1 - _sm(-.30, -.26, v)); knob = kn[..., None] * np.float32([1, .98, .95]); knob = knob * (1 - mk[..., None]) + mk[..., None] * np.float32([.80, .78, .73]) * (.55 + .5 * dif[..., None])
    return (steel * (1 - k[..., None]) + knob * k[..., None]).astype(np.float32), C, R
if __name__ == "__main__":
    f = [cv2.cvtColor((np.clip(panel(830, 560, a)[0] * 1.2, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR) for a in (0., .45, 1.)]; cv2.imwrite("/tmp/k.jpg", cv2.hconcat(f))

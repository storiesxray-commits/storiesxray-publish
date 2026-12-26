"""The door of xr067 V4. frame() renders it in linear light; grade() is the look of the film."""
import ctypes, os, subprocess, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); SO = "/tmp/door.so"
if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(f"{D}/door.c"): subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", "-o", SO, f"{D}/door.c", "-lm"], check=True)
L = ctypes.CDLL(SO); F = ctypes.c_float; P = lambda a: a.ctypes.data_as(ctypes.POINTER(F)); f32 = lambda a: np.ascontiguousarray(np.array(a, np.float32)); FOV = .62
def frame(w, ht, cam, tgt, take=None, at=(925, 470), scale=1.1, key=None, lever=0., shadow=(0, 0), fov=FOV, ap=.03, foc=None, spp=8, seed=1, gain=1.15):
    """take = RGB uint8 picture seen through the glass; at = its pixel in the middle of the visible pane; scale = output px (at 1080) per take px at the glass. key = (turn, how far out, side, height) or None. shadow = (x, strength)"""
    d = float(np.linalg.norm(f32(cam) - f32(tgt))); v = np.zeros((4, 4, 3), np.float32) + .02 if take is None else np.ascontiguousarray((take.astype(np.float32) / 255) ** 2.2 * gain * np.float32([1.03, 1., .95])); h, W0 = v.shape[:2]
    ppu = 960 / np.tan(FOV / 2) / 14.6; vs = ppu / scale; o = np.zeros((ht, w, 3), np.float32); g = f32(v[::8, ::8].mean((0, 1)) * 1.6)
    L.render(P(o), w, ht, P(f32(cam)), P(f32(tgt)), F(fov), F(ap), F(foc or d), spp, P(v), W0, h, F(vs), F(at[0] + 1.8 * vs), F(at[1] + 6.2 * vs), P(g), int(key is not None), F(key[0] if key else 0), F(key[1] if key else 0), F(key[2] if key else 0), F(key[3] if key else 0), F(lever), F(shadow[0]), F(shadow[1]), seed); return o
def grade(o, ex=1., vig=.45):
    h, w = o.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 * 1.2 + (y / h - .5) ** 2) * 2; o = o * ex * (1 - vig * np.clip(r, 0, 1) ** 1.2)[..., None]
    b = cv2.GaussianBlur(np.maximum(o - .85, 0), (0, 0), w / 55); o = o + b * .45; o = (o * (2.51 * o + .03)) / (o * (2.43 * o + .59) + .14); o = (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]; return cv2.fastNlMeansDenoisingColored(np.ascontiguousarray(o), None, 3.2, 3.2, 5, 13) if w > 900 else o

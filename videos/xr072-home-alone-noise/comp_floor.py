"""xr072 HOUSE BONES: frames of floor.py -> finished plates. /opt/rt/bin/python comp_floor.py s10|s11|s12|all [--still i]
s10: the real-looking floor; the mint line comes down and under it the same floor in X-ray (joists, pipe, nails).
s11: X-ray close on one board over a joist: it pulls back from its nails; its edges glow a little brighter.
s12: the same move goes on; on 'creaks' a mint pulse runs along the board's edges (the board made the noise).
Out: /tmp/w72/plate/<shot>/NNNN.png (30 fps) -> encode with ffmpeg minterpolate to 60 fps into hyperframes/<shot>.mp4 (not committed)."""
import sys, os, glob, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine/rooms'))
from looks import ramp, MINT
W, H, FPS = 1080, 1920, 30
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a + 1e-9), 0), 1))
def xr_light(x, gain=1.6):
    """X-ray density -> mint light, with a soft glow so thin rims read on a phone"""
    v = np.clip((x - .55) / 2.6, 0, None) ** 1.35 * gain; g = cv2.GaussianBlur(v, (0, 0), 5) * .30 + cv2.GaussianBlur(v, (0, 0), 24) * .16
    return ramp(v * .9 + g)
def scan(img, y, a=1.):
    d = np.abs(YY - y); return img + ramp((np.exp(-(d / 2.6) ** 2) * 1.35 + np.exp(-d / 26) * .42) * a)
def grain(img, f, k=5.):
    r = np.random.default_rng(f).normal(0, k, (H // 2, W // 2)).astype('f4'); return img + cv2.resize(r, (W, H))[..., None]
def vign(img): return img * (1.12 - .5 * np.clip(np.hypot((XX - 540) / 900, (YY - 900) / 1250), 0, 1) ** 2)[..., None]
BG = np.dstack([np.full((H, W), v, 'f4') for v in (16, 11, 7)])   # BGR: near-black, a little cold
def frame(shot, i, n):
    d = f'/tmp/w72/fr/{shot}'; u = i / max(n - 1, 1); x = np.nan_to_num(np.load(f'{d}/x_{i:04d}.npy').astype('f4'), nan=0., posinf=0., neginf=0.)
    if shot == 's10':
        ph = cv2.imread(f'{d}/{i:04d}.png').astype('f4'); ph = 255 * (ph / 255) ** .72 * 1.18;    xl = BG * .6 + xr_light(x)
        y = H * (-.05 + 1.15 * ss(.18, .82, u))                        # the line comes down over ~1.6 s, starting after the cut has settled
        m = np.clip((y - YY) / 18 + .5, 0, 1)[..., None]                 # above the line: X-ray; below: the floor as it looks
        out = xl * m + ph * (1 - m); out = scan(out, y, ss(.12, .22, u) * (1 - ss(.9, 1, u)))
    else:
        k = np.load(f'{d}/k_{i:04d}.npy').astype('f4') if os.path.exists(f'{d}/k_{i:04d}.npy') else 0 * x
        pulse = 0.
        if shot == 's12':   # on 'creaks' (about 0.25 s into the plate) one pulse runs along the board, then fades
            pulse = ss(.12, .22, u) * (1 - ss(.45, .9, u))
        out = BG + xr_light(x) + xr_light(k, .9 + 2.6 * pulse) * (.35 + .65 * pulse)
    return np.clip(grain(vign(out), i), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    shots = ['s10', 's11', 's12'] if sys.argv[1] == 'all' else [sys.argv[1]]
    for s in shots:
        L = sorted(glob.glob(f'/tmp/w72/fr/{s}/x_*.npy')); n = len(L); o = f'/tmp/w72/plate/{s}'; os.makedirs(o, exist_ok=True)
        idx = [int(sys.argv[3])] if '--still' in sys.argv else range(n)
        for i in idx: cv2.imwrite(f'{o}/{i:04d}.png', frame(s, i, n))
        print(s, n)

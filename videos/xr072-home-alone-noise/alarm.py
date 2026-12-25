"""xr072 SMOKE ALARM (s31, s37, s38): a ceiling smoke detector, path traced, and the same detector in true X-ray with its sensing chamber,
light source and sensor inside; smoke particles drift in through the vents. Also a ceiling of many detectors (s37).
/opt/rt/bin/python alarm.py still <shot> <u> [w]    one frame (photo | xray) to look at
/opt/rt/bin/python alarm.py run <shot> [w]          frames -> /tmp/w72/fr/<shot>/ (photo NNNN.png, xray x_NNNN.npy, particles p_NNNN.npy), resumes"""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine/rooms'))
os.chdir('/tmp/w72'); os.makedirs('ply', exist_ok=True)
import lib
lib.P = '/tmp/w72/ph/'
from lib import *
import trimesh, PIL.Image as I
CY = 2.40                                   # ceiling height
def disc(c, r, h, b, n=96): return cyl((c[0], c[1] - h, c[2]), r, h, b, n)   # hangs down from c
def detector(S, c, inside=True, led=0.0, shell=True):
    """c = point on the ceiling. Real proportions: 11 cm across, 4 cm deep."""
    white = flat((.86, .86, .83), .45); dark = flat((.12, .12, .12), .6); pcb = flat((.10, .32, .16), .5); x, y, z = c
    if shell:
        S.add(disc((x, y, z), .056, .012, white))                                   # base plate
        for k in range(36):                                                         # vents: a ring of ribs between base and cap
            a = k / 36 * 2 * math.pi; S.add(box((x + .050 * math.cos(a) - .0028, y - .030, z + .050 * math.sin(a) - .0028), (x + .050 * math.cos(a) + .0028, y - .012, z + .050 * math.sin(a) + .0028), white))
        S.add(disc((x, y - .030, z), .053, .010, white)); S.add(disc((x, y - .040, z), .030, .003, white))   # cap and the round test button
        S.add(cyl((x + .036, y - .0418, z + .012), .0028, .0016, dark, 16, em=(10 * led + .02, .1 * led, .05 * led)))   # the little LED
    if inside:   # what the X-ray shows: board, battery, the dark optical chamber with its maze, light source and sensor at an angle
        S.add(disc((x, y - .013, z), .046, .0016, pcb))
        S.add(box((x - .040, y - .028, z - .014), (x - .014, y - .014, z + .014), dark))
        S.add(disc((x + .012, y - .016, z), .021, .012, dark))
        for k in range(10):
            a = k / 10 * 2 * math.pi; cx, cz = x + .012 + .018 * math.cos(a), z + .018 * math.sin(a)
            S.add(box((cx - .0035, y - .027, cz - .0008), (cx + .0035, y - .017, cz + .0008), dark))
        S.add(box((x + .001, y - .024, z - .003), (x + .006, y - .019, z + .003), flat((.7, .7, .7), .3)))   # light source
        S.add(box((x + .018, y - .024, z - .010), (x + .022, y - .019, z - .004), flat((.7, .7, .7), .3)))   # sensor, off the light's straight path
def room(n=1, led=lambda i: 0.0, inside=True, shell=True, ceiling=True):
    S = Scene(); P = [(0, CY, 0)] if n == 1 else [((i % 5 - 2) * 1.1, CY, (i // 5) * 1.1) for i in range(n)]
    if ceiling: S.add(box((-6, CY, -4), (6, CY + .05, 12), pbr('white_plaster_02', .7)))
    for i, c in enumerate(P): detector(S, c, inside, led(i), shell)
    ext = {'k1': {'type': 'sphere', 'center': [-1.5, .9, -1.6], 'radius': .25, 'emitter': {'type': 'area', 'radiance': {'type': 'rgb', 'value': [9, 6.5, 4]}}},
           'k2': {'type': 'sphere', 'center': [2.5, .3, 3], 'radius': .3, 'emitter': {'type': 'area', 'radiance': {'type': 'rgb', 'value': [2.0, 2.6, 4.0]}}}} if shell else {}
    return S.build(ext), P
ez = lambda u: u * u * (3 - 2 * u)
mix = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
CAM = {'s31': lambda u: (mix((.20, 2.12, -.30), (.14, 2.20, -.21), ez(u)), (0, CY - .02, 0), 34),
       's38': lambda u: ((.26 * math.cos(-1.9 + .7 * ez(u)), 2.16, .26 * math.sin(-1.9 + .7 * ez(u))), (0, CY - .022, 0), 32),
       's37': lambda u: (mix((-.6, 1.25, -2.0), (1.15, 1.75, 2.3), ez(u)), mix((-.2, CY, 1.2), (1.1, CY, 4.6), ez(u)), 58)}
SHOT = {'s31': 2.15, 's38': 3.95, 's37': 3.50}
def smoke(u, n=900, seed=3):
    """smoke particles rising from below and curling in through the vents of the detector at the origin (metres)"""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); ph = r.uniform(0, 1, n); s = (u * 1.1 + ph) % 1
    rad = .02 + .10 * (1 - s) ** 1.5 + .01 * np.sin(a * 3 + u * 6); h = CY - .05 - .45 * (1 - s) ** 1.2
    inn = s > .82; rad = np.where(inn, .050 * (1 - (s - .82) / .18 * .7), rad); h = np.where(inn, CY - .022, h)
    return np.stack([rad * np.cos(a + s * 2.4), h, rad * np.sin(a + s * 2.4)], 1), s
def frame(shot, u, w, h):
    cam = CAM[shot](u)
    if shot == 's37':
        on = lambda i: 0.0 if i == 17 else float((u * 2.2 + i * .37) % 1 < .5)   # all blink for the toast, except the one over the fire
        S, P = room(25, on, inside=False); X, _ = room(25, inside=True, ceiling=False, shell=True)
    else:
        trip = 1.0 if shot == 's38' else ez(min(max((u - .55) / .1, 0), 1))
        S, P = room(1, lambda i: trip, inside=False); X, _ = room(1, inside=True, ceiling=False)
    c = shoot(S, cam, w, h, 24, depth=5)
    x = xray(X, cam, w, h, spp=4, layers=24, pw=2.2, base=.010, fade=4.0)
    p, s = smoke(u); px, py, pz = proj(cam, p, w, h)
    return (tone(bloom(c), 1.1) * 255).astype(np.uint8), x, np.stack([px, py, pz, s], 1).astype('f4')
if __name__ == '__main__':
    cmd, shot = sys.argv[1], sys.argv[2]
    if cmd == 'still':
        u = float(sys.argv[3]); w = int(sys.argv[4]) if len(sys.argv) > 4 else 270; h = w * 16 // 9; t0 = time.time()
        p, x, _ = frame(shot, u, w, h); xv = np.clip(x / np.percentile(x, 99.7), 0, 1.2)
        xi = (np.dstack([xv * 134, xv * 232, xv * 219]) + np.clip(xv - .85, 0, 1)[..., None] * 200).clip(0, 255).astype(np.uint8)
        I.fromarray(np.hstack([p, xi])).save(f'/tmp/w72/still_{shot}_{u}.png'); print('saved', time.time() - t0)
    else:
        w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080; h = w * 16 // 9; N = round(SHOT[shot] * 30) + 1; d = f'/tmp/w72/fr/{shot}'; os.makedirs(d, exist_ok=True)
        for f in range(N):
            if os.path.exists(f'{d}/p_{f:04d}.npy'): continue
            p, x, pt = frame(shot, f / (N - 1), w, h); I.fromarray(p).save(f'{d}/{f:04d}.png'); np.save(f'{d}/x_{f:04d}.npy', x.astype('f2')); np.save(f'{d}/p_{f:04d}.npy', pt); print(shot, f, N, time.strftime('%H:%M:%S'), flush=True)

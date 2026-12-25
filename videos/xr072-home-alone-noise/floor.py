"""xr072 HOUSE BONES (s10-s12): the floor of Mia's hallway and what is under it (joists, copper pipe, nails), path traced + true X-ray.
/opt/rt/bin/python floor.py still <cam> <t> [w]      one picture of a camera (photo + xray side by side) to look at
/opt/rt/bin/python floor.py run <shot> [w]           all frames of a shot -> /tmp/w72/fr/<shot>/NNNN.png (photo) and x_NNNN.png (xray), resumes
Work dir /tmp/w72 (textures: engine/rooms/get.py t old_wood_floor white_plaster_02 rough_wood)."""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine/rooms'))
os.chdir('/tmp/w72'); os.makedirs('ply', exist_ok=True)
import lib
lib.P = '/tmp/w72/ph/'
from lib import *
import trimesh, PIL.Image as I

BW, GAP, BT = .136, .003, .022           # board width, gap, thickness
JY0, JY1, JD = -.222, -BT, .048          # joists: top under the boards, 20 cm deep, 4.8 cm wide
JZ = [-.6 + .40 * k for k in range(7)]   # joists every 40 cm (along x, boards run along z)
PIPE_X, PIPE_Y, PIPE_R = .17, -.125, .011
NB = 15                                    # boards across x
def bx(i): return -NB * (BW + GAP) / 2 + i * (BW + GAP)

def tube(a, b, r, bsdf, n=48):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); m = trimesh.creation.cylinder(radius=r, height=L, sections=n)
    d = (b - a) / L; M = trimesh.geometry.align_vectors([0, 0, 1], d); M[:3, 3] = (a + b) / 2; m.apply_transform(M)
    return mesh(m.vertices, m.faces, m.vertices[:, [0, 2]], bsdf)

def build(shrink=0.0, light=True, only=None):
    """shrink: metres the board KEY (index 8) has pulled back from its neighbour at the joist (the creak)"""
    S = Scene(); woods = [pbr('fine_grained_wood', .9, rough=.45, tint=t, rot=r) for t, r in (((1.35, 1.05, .75), 0), ((1.15, .88, .62), 1.5708), ((1.28, .98, .7), 3.1416))]; joist = pbr('rough_wood', 1.2); copper = flat((.95, .55, .38), r=.32, metal=1); iron = flat((.42, .42, .44), r=.4, metal=1)
    for i in range(NB):
        x0 = bx(i); dx = -shrink if i == 8 else 0.
        # boards are cut in lengths: a butt joint over joist JZ[3] on every other board
        cuts = [(-2.0, 3.2)] if i % 2 else [(-2.0, JZ[3]), (JZ[3] + .002, 3.2)]
        for z0, z1 in cuts:
            if only == 'struct' or (only == 'key' and i != 8): break
            S.add(box((x0 + dx, -BT, z0), (x0 + BW + dx, 0, z1), woods[(i * 7 + int(z0 > 0)) % 3], uvs=.9))
        for z in JZ:   # two nails per board per joist
            for k in (.25, .75):
                if only in ('boards', 'key'): continue
                xn = x0 + BW * k   # the nails stay: the shrinking board rubs against them
                S.add(tube((xn, .0004, z), (xn, -.07, z), .0016, iron, 8))
                S.add(cyl((xn, -.0002, z), .0034, .0009, iron, 16))
    if only not in ('boards', 'key'):
        for z in JZ: S.add(box((-1.4, JY0, z - JD / 2), (1.4, JY1, z + JD / 2), joist, uvs=1.1))
        S.add(tube((PIPE_X, PIPE_Y, -2.0), (PIPE_X, PIPE_Y, 3.2), PIPE_R, copper))
        for z in JZ: S.add(tube((PIPE_X, PIPE_Y - .02, z - .03), (PIPE_X, PIPE_Y - .02, z + .03), PIPE_R * 1.35, copper, 24))   # couplings where it passes the joists
        # wall at the far end + skirting, side wall
        S.add(box((-1.4, -.3, 2.6), (1.4, 2.6, 2.64), pbr('white_plaster_02', .8)), box((-1.4, 0, 2.585), (1.4, .11, 2.6), flat((.82, .8, .76), .5)))
        S.add(box((-1.2, -.3, -2.0), (-1.16, 2.6, 2.6), pbr('white_plaster_02', .8)))
        S.add(box((-1.4, -.5, -2.0), (1.4, -.48, 3.2), flat((.05, .05, .05), .9)))   # dark void under the joists
        pl = pbr('white_plaster_02', .8)   # right wall with a tall window opening: the street light falls through it as one stripe
        S.add(box((1.16, -.3, -2.0), (1.2, 2.6, .25), pl), box((1.16, -.3, .62), (1.2, 2.6, 2.6), pl), box((1.16, -.3, .25), (1.2, .55, .62), pl), box((1.16, 1.9, .25), (1.2, 2.6, .62), pl))
    ext = {}
    if light:   # cold street light through a window on the right (off picture), a little warm lamp bounce from behind the camera
        ext['street'] = {'type': 'rectangle', 'to_world': T().look_at(origin=[3.6, 2.6, .05], target=[0, .3, .75], up=[0, 1, 0]).scale([.35, .35, 1]), 'emitter': {'type': 'area', 'radiance': {'type': 'rgb', 'value': [170, 290, 620]}}}
        ext['lamp'] = {'type': 'sphere', 'center': [-.6, 1.1, -2.6], 'radius': .09, 'emitter': {'type': 'area', 'radiance': {'type': 'rgb', 'value': [150, 85, 35]}}}
    return S.build(ext)

ez = lambda u: u * u * (3 - 2 * u)
mix = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
# cameras (eye, look, vfov): A = from Mia's hallway, low over the floor, pushing down; B = close on the key board's joint; C = under the floor looking up at it
KB = bx(8) + BW / 2
CAM = {'A': lambda u: (mix((.05, .62, -1.35), (.12, .42, -.95), ez(u)), mix((.15, -.05, .25), (.16, -.10, .15), u), 50),
       'B': lambda u: (mix((KB - .30, .16, JZ[3] - .34), (KB - .24, .12, JZ[3] - .28), ez(u)), (KB, -.03, JZ[3]), 40),
       'C': lambda u: (mix((KB - .24, .12, JZ[3] - .28), (KB - .19, .085, JZ[3] - .22), ez(u)), (KB, -.03, JZ[3]), 40)}   # the same move as B, going on
SHOT = {'s10': ('A', 2.60), 's11': ('B', 1.55), 's12': ('C', 1.60)}   # 0.2 s of margin for the cut
def shrink_at(shot, u): return {'s10': 0., 's11': .0035 * ez(min(max((u - .25) / .55, 0), 1)), 's12': .0035 + .0015 * ez(min(max((u - .10) / .25, 0), 1))}[shot]

def picture(cam, w, h, shrink, spp=4, film=None, photo=True):
    if photo: S = build(shrink); F = film or Film(S, w, h, spp=spp); F.S = S; c = F(cam)
    else: F = None; c = np.zeros((h, w, 3), 'f4')
    xb = xray(build(shrink, light=False, only='boards'), cam, w, h, spp=4, layers=18, pw=2.4, base=.010, fade=.16)
    xs = xray(build(shrink, light=False, only='struct'), cam, w, h, spp=4, layers=18, pw=2.4, base=.010, fade=.16)
    xk = xray(build(shrink, light=False, only='key'), cam, w, h, spp=4, layers=6, pw=2.4, base=.010, fade=.16) if cam[2] <= 44 else None
    return (tone(bloom(c), 1.25) * 255).astype(np.uint8), (.38 * xb + xs, xk), F

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        k, t = sys.argv[2], float(sys.argv[3]); w = int(sys.argv[4]) if len(sys.argv) > 4 else 360; h = w * 16 // 9
        shot = {'A': 's10', 'B': 's11', 'C': 's12'}[k]; t0 = time.time()
        p, (x, xk), _ = picture(CAM[k](t), w, h, shrink_at(shot, t))
        xv = np.clip(x / np.percentile(x, 99.5), 0, 1.2); xi = (np.dstack([xv * 134, xv * 232, xv * 219]) + np.clip(xv - .85, 0, 1)[..., None] * 200).clip(0, 255).astype(np.uint8)
        I.fromarray(np.hstack([p, xi])).save(f'/tmp/w72/still_{k}_{t}.png'); print('saved', time.time() - t0)
    elif cmd == 'run':
        shot = sys.argv[2]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080; h = w * 16 // 9; k, L = SHOT[shot]; N = round(L * 30) + 1; d = f'/tmp/w72/fr/{shot}'; os.makedirs(d, exist_ok=True); F = None
        for f in range(N):
            if os.path.exists(f'{d}/x_{f:04d}.png'): continue
            u = f / (N - 1); p, (x, xk), F = picture(CAM[k](u), w, h, shrink_at(shot, u), film=F, photo=shot == 's10')
            np.save(f'{d}/x_{f:04d}.npy', x.astype('f2'))
            if xk is not None: np.save(f'{d}/k_{f:04d}.npy', xk.astype('f2'))
            I.fromarray(p).save(f'{d}/{f:04d}.png'); I.fromarray(np.clip(x / 3 * 255, 0, 255).astype(np.uint8)).save(f'{d}/x_{f:04d}.png'); print(shot, f, N, time.strftime('%H:%M:%S'), flush=True)

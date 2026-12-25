"""xr072 THE GUESS: the person your brain draws in the dark, as our own true X-ray of a standing figure (no face, no ghost: only density lines).
/opt/rt/bin/python guess.py [w]  -> /tmp/w72/guess.npy (float density, 1080x1920 by default), the figure standing in a doorway, seen from across a room."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine/rooms'))
os.chdir('/tmp/w72'); os.makedirs('ply', exist_ok=True)
from lib import *
import trimesh
def cap(a, b, r, n=24):
    a, b = np.array(a, float), np.array(b, float); m = trimesh.creation.capsule(height=float(np.linalg.norm(b - a)), radius=r, count=[n, n])
    M = trimesh.geometry.align_vectors([0, 0, 1], (b - a) / np.linalg.norm(b - a)); M[:3, 3] = (a + b) / 2; m.apply_transform(M); return mesh(m.vertices, m.faces, None, flat((.5, .5, .5)))
def ell(c, r):
    m = trimesh.creation.icosphere(4, 1.); m.apply_scale(r); m.apply_translation(c); return mesh(m.vertices, m.faces, None, flat((.5, .5, .5)))
def figure(S):
    """an adult standing still, arms down, weight on one leg; metres"""
    S.add(ell((0, 1.62, 0), (.095, .12, .105)))                                      # head
    S.add(cap((0, 1.47, 0), (0, 1.53, 0), .05))                                      # neck
    S.add(ell((0, 1.28, 0), (.19, .21, .11)), ell((0, 1.02, 0), (.16, .17, .10)))   # chest, belly
    S.add(ell((0, .90, 0), (.18, .11, .11)))                                         # hips
    for s in (-1, 1):
        S.add(cap((.20 * s, 1.40, 0), (.24 * s, 1.12, .01), .045), cap((.24 * s, 1.12, .01), (.25 * s, .86, .03), .038), ell((.25 * s, .78, .035), (.035, .07, .02)))
        S.add(cap((.10 * s, .86, 0), (.11 * s + .02 * (s > 0), .47, .01), .07), cap((.11 * s + .02 * (s > 0), .47, .01), (.11 * s, .08, -.01), .05), ell((.11 * s, .04, .05), (.045, .035, .11)))
def body():
    """one smooth surface: the same parts blended with a smooth minimum, then marching cubes"""
    from skimage.measure import marching_cubes
    P = []   # (a, b, r) capsules; ellipsoids approximated by short fat capsules
    P += [((0, 1.58, 0), (0, 1.66, 0), .095), ((0, 1.45, 0), (0, 1.54, 0), .055), ((0, 1.15, 0), (0, 1.36, 0), .15), ((-.09, 1.33, 0), (.09, 1.33, 0), .12), ((0, .9, 0), (0, 1.05, 0), .14)]
    for s in (-1, 1):
        P += [((.17 * s, 1.37, 0), (.23 * s, 1.12, .01), .05), ((.23 * s, 1.12, .01), (.25 * s, .86, .03), .04), ((.25 * s, .86, .03), (.25 * s, .74, .04), .033)]
        P += [((.09 * s, .88, 0), (.10 * s + .02 * (s > 0), .47, .01), .075), ((.10 * s + .02 * (s > 0), .47, .01), (.11 * s, .08, -.01), .052), ((.11 * s, .04, -.03), (.11 * s, .04, .12), .04)]
    g = np.mgrid[-.42:.42:.008, -.02:1.78:.008, -.22:.22:.008]; X = np.stack(g, -1); d = np.full(X.shape[:3], 9.)
    for a, b, r in P:
        a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1); q = np.linalg.norm(X - (a + t[..., None] * ab), axis=-1) - r
        k = .045; hh = np.clip(.5 + .5 * (q - d) / k, 0, 1); d = q * (1 - hh) + d * hh - k * hh * (1 - hh)   # smooth min
    v, f, n, _ = marching_cubes(d, 0., spacing=(.008, .008, .008)); v += np.array([-.42, -.02, -.22]); return mesh(v, f[:, ::-1], None, flat((.5, .5, .5)))
if __name__ == '__main__':
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1080; h = w * 16 // 9
    S = Scene(); S.add(body()); S.build()
    cam = ((.35, 1.25, -4.2), (0, 1.0, 0), 30)
    x = xray(S, cam, w, h, spp=6, layers=12, pw=2.0, base=.02, fade=.0)
    np.save('/tmp/w72/guess.npy', x.astype('f4')); print(x.max(), x.mean())

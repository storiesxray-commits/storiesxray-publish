"""Open hand of a real take, turned upright and cut out onto a dark table: python hand_cut.py src.mp4 out.mp4 t0 dur"""
import cv2, numpy as np, subprocess, sys, mediapipe as mp
src, out, T0, D = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); c = cv2.VideoCapture(src); fps = c.get(5); c.set(0, T0 * 1000); F = []
while len(F) < int(D * fps) + 1:
    ok, f = c.read()
    if not ok: break
    F.append(f)
hd = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=.4, min_tracking_confidence=.4); J = []
for f in F:
    r = hd.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); J.append(np.array([[p.x * f.shape[1], p.y * f.shape[0]] for p in r.multi_hand_landmarks[0].landmark], np.float32) if r.multi_hand_landmarks else None)
kn = [i for i, j in enumerate(J) if j is not None]; print("hand", len(kn), len(F)); J = np.stack([np.stack([np.interp(range(len(F)), kn, [J[k][a, b] for k in kn]) for b in range(2)], -1) for a in range(21)], 1); j = J.mean(0); v = j[12] - j[0]; ang = np.degrees(np.arctan2(v[1], v[0])) + 90 + 6; s = 900 / np.linalg.norm(v); W, H = 1080, 1920
M = cv2.getRotationMatrix2D(tuple(map(float, j[9])), ang, s); M[:, 2] += np.array([600, 800]) - j[9]; print("angle", ang, "scale", s)
w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-c:v", "libx264", "-crf", "11", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); prev = None
rng = np.random.default_rng(3); tex = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2); tex += 3 * cv2.GaussianBlur(cv2.resize(rng.normal(0, 1, (60, 540)).astype(np.float32), (W, H)), (0, 0), 3); key = np.exp(-(((X - 540) / 620) ** 2 + ((Y - 500) / 760) ** 2)); table = np.stack([.060 * key + .012, .046 * key + .010, .034 * key + .009], -1) * (1 + .05 * tex[..., None])
for i, f in enumerate(F):
    g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC); ok = cv2.warpAffine(np.full(f.shape[:2], 255, np.uint8), M, (W, H)); p = cv2.transform(J[i][None], M)[0]; sm = cv2.resize(g, (270, 480), interpolation=cv2.INTER_AREA); m = np.full((480, 270), cv2.GC_BGD, np.uint8); q = p / 4; wd = np.linalg.norm(q[5] - q[17])
    B = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12), (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20)]; ar = q[0] + (q[0] - q[9]) * 1.4
    for th, val in ((.62, cv2.GC_PR_BGD), (.42, cv2.GC_PR_FGD), (.16, cv2.GC_FGD)):
        for a, b in B: cv2.line(m, tuple(int(x) for x in q[a]), tuple(int(x) for x in q[b]), val, max(2, int(wd * th * (1.5 if a == 0 and b > 4 else 1))))
        cv2.line(m, tuple(int(x) for x in q[0]), tuple(int(x) for x in ar), val, int(wd * (.75 + th * .5)))
    cv2.fillPoly(m, [np.int32(q[[0, 1, 5, 9, 13, 17]])], cv2.GC_FGD); cv2.grabCut(sm, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); a = ((m == 1) | (m == 3)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(a); a = (lb == 1 + np.argmax(st[1:, 4])).astype(np.float32); prev = a if prev is None else .5 * a + .5 * prev
    A = np.clip((cv2.GaussianBlur(cv2.resize(prev, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 4) - .42) / .22, 0, 1) * (cv2.erode(ok, np.ones((9, 9))) / 255.); x = (g.astype(np.float32) / 255) ** 2.0; lum = x.mean(2, keepdims=True); x = (x * .6 + lum * .4) * np.array([.62, .58, .66]) * (.35 + 1.0 * key[..., None]); sh = cv2.GaussianBlur(np.roll(A, (26, 22), (0, 1)), (0, 0), 24)[..., None]
    o = table * (1 - .7 * sh) * (1 - A[..., None]) + x * A[..., None]; w.stdin.write((np.clip(o, 0, 1) ** .5 * 255).astype(np.uint8).tobytes())
w.stdin.close(); w.wait()

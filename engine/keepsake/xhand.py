"""A real hand becomes its own radiograph: bones follow the 21 tracked joints of the take, then the current runs through them.
/opt/fv/bin/python xray_hand.py <clip 1080x1920.mp4> <out.mp4> t_line t_shock [stills]   (times inside the clip)"""
import cv2, numpy as np, subprocess, sys, mediapipe as mp
src, out, TL, TS = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); ST = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 and sys.argv[5] != '-' else None
cap = cv2.VideoCapture(src); FPS = cap.get(5); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
H, W = F[0].shape[:2]; hd = mp.solutions.hands.Hands(static_image_mode=False, max_num_hands=1, model_complexity=1, min_detection_confidence=.3, min_tracking_confidence=.3); J = []
for f in F:
    r = hd.process(cv2.cvtColor(cv2.convertScaleAbs(f, alpha=1.5, beta=10), cv2.COLOR_BGR2RGB)); J.append(np.array([[p.x * W, p.y * H] for p in r.multi_hand_landmarks[0].landmark], np.float32) if r.multi_hand_landmarks else None)
import os; J = list(np.load(os.environ['LM'])[:len(F)]) if 'LM' in os.environ else J
kn = [i for i, j in enumerate(J) if j is not None]; print("tracked", len(kn), "of", len(J)); assert kn, "no hand"
J = np.stack([np.stack([np.interp(range(len(J)), kn, [J[k][a, b] for k in kn]) for b in range(2)], -1) for a in range(21)], 1)
ke = np.exp(-.5 * (np.arange(-9, 10) / 3.5) ** 2); ke /= ke.sum(); P = np.pad(J, ((9, 9), (0, 0), (0, 0)), "edge"); J = np.stack([(P[i:i + 19] * ke[:, None, None]).sum(0) for i in range(len(J))])
rng = np.random.default_rng(7); lut = np.zeros((1, 256, 3), np.uint8); x = np.linspace(0, 1, 256)[:, None]; lut[0] = np.clip(np.array([24., 17, 11]) * (1 - x) + np.array([219., 232, 134]) * x ** 1.1, 0, 255); sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def bone(den, lit, a, b, r, flare=.42, gap=.05):
    """one long bone: slim shaft, wide ends, dense walls"""
    a, b = np.array(a), np.array(b); a, b = a + (b - a) * gap, b - (b - a) * gap; L = np.linalg.norm(b - a); u = (b - a) / L; R = r * 1.7; x0, x1 = int(max(0, min(a[0], b[0]) - R)), int(min(W, max(a[0], b[0]) + R)); y0, y1 = int(max(0, min(a[1], b[1]) - R)), int(min(H, max(a[1], b[1]) + R))
    if x1 <= x0 or y1 <= y0: return
    px, py = X[y0:y1, x0:x1] - a[0], Y[y0:y1, x0:x1] - a[1]; s = (px * u[0] + py * u[1]) / L; v = px * -u[1] + py * u[0]; q = np.clip(np.abs(2 * s - 1), 0, 1); rr = r * (.62 + flare * q ** 3.2); over = np.maximum(0, np.abs(s - .5) - .5) * L; d = np.sqrt((v / rr) ** 2 + (over / (r * .55)) ** 2); k = np.clip((1 - d) * rr / 2.2, 0, 1); th = np.sqrt(np.clip(1 - d ** 2, 0, 1)); wall = np.exp(-((d - .80) / .16) ** 2); den[y0:y1, x0:x1] = np.maximum(den[y0:y1, x0:x1], k * (.34 + .30 * th + .55 * wall)); n = v / rr; lit[y0:y1, x0:x1] = np.where(k > .02, .72 + .42 * n, lit[y0:y1, x0:x1])
def blob(den, lit, c, u, a, b):
    u = np.array(u); px, py = X - c[0], Y - c[1]; s = (px * u[0] + py * u[1]) / a; v = (px * -u[1] + py * u[0]) / b; w = 1 + .07 * np.sin(3 * np.arctan2(v, s) + c[0]); d = np.sqrt(np.abs(s) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 1.2) ** .5 / w; k = np.clip((1 - d) * b / 2.2, 0, 1); m = k * (.36 + .22 * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .50 * np.exp(-((d - .86) / .10) ** 2)); den[:] = np.maximum(den, m); lit[:] = np.where(k > .02, .74 + .36 * s, lit)
def skeleton(j):
    den = np.zeros((H, W), np.float32); lit = np.ones((H, W), np.float32); wd = np.linalg.norm(j[5] - j[17]); r = wd * .135
    for k, (m, s) in enumerate([(1, .95), (5, 1.0), (9, 1.05), (13, .95), (17, .88)]):
        ids = [m, m + 1, m + 2, m + 3] if m > 1 else [2, 3, 4]
        base = j[0] + (j[m] - j[0]) * (.36 if m > 1 else .45); bone(den, lit, base, j[m] if m > 1 else j[2], r * s * 1.02)
        for q, (a, b) in enumerate(zip(ids[:-1], ids[1:])): bone(den, lit, j[a], j[b] + (j[b] - j[a]) * (.10 if q == len(ids) - 2 else 0), r * s * (.92 - .15 * q))
    ax = j[9] - j[0]; L = np.linalg.norm(ax); ax = ax / L; sd = np.array([-ax[1], ax[0]]); sg = np.sign((j[5] - j[17]) @ sd) or 1
    for a, b, q in ((.10, .24, 1.05), (.08, .06, 1.12), (.09, -.12, 1.0), (.10, -.27, .85), (.25, .27, .95), (.25, .10, .85), (.26, -.06, 1.1), (.25, -.22, 1.05)): c = j[0] + ax * L * a + sd * sg * wd * b * 1.25; e = r * q * .95; blob(den, lit, c, sd, e * 1.22, e * 1.12)
    for b, q in ((.17, 1.65), (-.24, 1.15)): c = j[0] + sd * sg * wd * b * 1.2; bone(den, lit, c + ax * L * .015, c - ax * L * 2.6, r * q, .55, 0)
    return cv2.GaussianBlur(den, (0, 0), 1.2), cv2.GaussianBlur(lit, (0, 0), 2)
def arc(img, pts, amp, w, seed):
    g = np.random.default_rng(seed); p = np.array(pts, np.float32); q = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(3, int(np.linalg.norm(b - a) / 26)); d = (b - a) / (np.linalg.norm(b - a) + 1e-6); nn = np.array([-d[1], d[0]])
        for i in range(1, n + 1): q.append(a + (b - a) * i / n + nn * g.normal() * amp * (1 if i < n else .3))
    cv2.polylines(img, [np.int32(np.array(q) * 8)], False, 1.0, w, cv2.LINE_AA, 3)
N = len(F); w = None if ST else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
HF = len(sys.argv) > 6 and sys.argv[6] == 'flip'
for i in range(N):
    t = i / FPS
    if ST and not any(abs(t - s) < .5 / FPS for s in ST): continue
    f = F[i].astype(np.float32); g = cv2.cvtColor(F[i], cv2.COLOR_BGR2GRAY); b = cv2.GaussianBlur(g, (0, 0), 1.6); gx = cv2.magnitude(cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1)); jj = J[i]; dn = (jj[0] - jj[9]) / np.linalg.norm(jj[0] - jj[9]); al = (X - jj[0][0]) * dn[0] + (Y - jj[0][1]) * dn[1]; ac = np.abs((X - jj[0][0]) * -dn[1] + (Y - jj[0][1]) * dn[0]); LL = np.linalg.norm(jj[0] - jj[9]); wrist = np.clip(1 - (al - .02 * LL) / (.16 * LL), 0, 1); hw = LL * (.36 + .05 * np.clip(al / LL, 0, 3)); arm = (np.exp(-((ac - hw) / 5.) ** 2) * 58 + (ac < hw) * 22) * (1 - wrist); v = np.clip((g * .42 + gx * .85) * wrist + arm, 0, 255).astype(np.uint8); Xr = cv2.LUT(cv2.merge([v] * 3), lut).astype(np.float32) / 255 * .62
    den, lit = skeleton(J[i]); col = den[..., None] * np.array([.80, .86, .62]) * lit[..., None]; Xr = 1 - (1 - np.clip(Xr * (1 - .6 * den[..., None]), 0, 1)) * (1 - np.clip(col, 0, 1))
    if t >= TS:
        e = t - TS; go = sm(0, .22, e); fade = .80 + .20 * np.sin(e * 41) * np.cos(e * 17); j = J[i]; img = np.zeros((H, W), np.float32); s = int(e * 20)
        for n, m in enumerate((5, 9, 13, 17)):
            path = [j[0] + (j[0] - j[9]) * 2.4, j[0], j[0] + (j[m] - j[0]) * .4, j[m], j[m + 1], j[m + 2], j[m + 3]]; kk = max(2, int(round(1 + go * 6))); arc(img, path[:kk], 9, 5, s * 13 + n)
            if (s + n) % 2: arc(img, path[:kk], 20, 2, s * 17 + n + 50)
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(img, (W // 4, H // 4)), (0, 0), 7), (W, H)) * 3.0 + cv2.GaussianBlur(img, (0, 0), 7) * 1.6; Xr = Xr + (np.clip(img, 0, 1)[..., None] * np.array([1., 1., .96]) + glow[..., None] * np.array([1., .80, .42]) * .75) * fade
    y = 1500 - 1560 * sm(TL, TL + .75, t); a = np.clip((Y - y) / 2., 0, 1)[..., None]; ln = np.exp(-((Y - y) / 2.4) ** 2)[..., None] + .16 * np.exp(-np.abs(Y - y) / 34.)[..., None]; o = f / 255 * (1 - a) + Xr * a + ln * np.array([.91, .95, .67]) * (1 if 0 < y < H else 0); o = (np.clip(o, 0, 1) * 255).astype(np.uint8); o = o[:, ::-1].copy() if HF else o
    if ST: cv2.imwrite(f"{out}_{t:.2f}.jpg", o)
    else: w.stdin.write(o.tobytes())
if w: w.stdin.close(); w.wait()
print("ok")

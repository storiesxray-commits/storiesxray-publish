"""Real footage for HyperFrames Shorts (owner 24/12/2026: "muchísimo más realismo con hyperframes", for free).
Licensed stock clips of real people become ours: one grade, and an X-ray twin whose skeleton follows the real body.

  bash tools/footage_setup.sh                                 # once: python 3.11 venv with mediapipe (models inside the wheel)
  /opt/fv/bin/python tools/footage.py <clip.mp4> <out_dir> <name> [--start 0] [--dur 4] [--focus 0.5] [--look night|warm|day|clean] [--stills 0.5,2]

Writes <name>.mp4 (graded, 1080x1920, 30 fps) and <name>_x.mp4 (its X-ray twin, frame-aligned), and <name>.json (checks).
Objects (cup, coin, microwave, plane...): add --object x,y,w,h (box in 1080x1920 pixels at the first frame). The object is cut out, followed
through the shot, and <name>_track.json gives one 2x3 matrix per frame (first-frame pixels -> this frame) so that what we draw inside it in
HyperFrames (matrix(a c b d tx ty)) stays glued to the real thing. For places or scenes without a subject use --no-xray.
In index.html stack both as <video class="clip"> and reveal the twin with clip-path along the Mint scan line.
Audio of the source is always dropped. Every clip needs its entry in videos/<id>/footage.json (see topics/REALISMO.md)."""
import argparse, json, math, os, subprocess, sys
import cv2, numpy as np
W, H, FPS = 1080, 1920, 30
MINT = (219, 232, 134)                                          # BGR of #86E8DB
LOOK = {  # gain B,G,R (shadows / highlights), saturation, contrast, exposure
 "night": ((1.16, 1.0, .86), (1.0, 1.0, 1.04), .82, 1.12, .86), "warm": ((1.02, .98, .98), (.90, 1.0, 1.10), .95, 1.08, .97),
 "day": ((1.05, 1.0, .97), (.97, 1.0, 1.03), .95, 1.06, 1.0), "clean": ((1, 1, 1), (1, 1, 1), 1.0, 1.0, 1.0)}

def reader(p, start, dur, focus):
    """decoded, cropped to 9:16 around focus, 30 fps, exact size"""
    vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{focus}:(ih-{H})/2"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", p, "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def writer(p):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                             "-g", str(FPS // 2), "-pix_fmt", "yuv420p", "-movflags", "+faststart", p], stdin=subprocess.PIPE)

def grade_lut(look):
    lo, hi, sat, con, ex = LOOK[look]; x = np.linspace(0, 1, 256); s = np.clip((x * ex - .5) * con + .5, 0, 1); lut = np.zeros((1, 256, 3), np.uint8)
    for c in range(3): lut[0, :, c] = np.clip(s * (lo[c] * (1 - x) + hi[c] * x) * 255, 0, 255)
    return lut, sat

def grade(f, lut, sat):
    g = cv2.LUT(f, lut)
    if sat != 1: g = cv2.addWeighted(g, sat, cv2.cvtColor(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 1 - sat, 0)
    return g

def smooth(P, sec=.16):
    """zero-phase gaussian over time, weighted by visibility (no jitter, no lag)"""
    P = np.array(P, float); n = len(P); s = max(.5, sec * FPS / 2); r = int(3 * s); out = P.copy()
    for i in range(n):
        a, b = max(0, i - r), min(n, i + r + 1); w = np.exp(-.5 * ((np.arange(a, b) - i) / s) ** 2)[:, None] * (P[a:b, :, 3] + 1e-3)
        for c in range(3): out[i, :, c] = (P[a:b, :, c] * w).sum(0) / w.sum(0)
        out[i, :, 3] = P[a:b, :, 3].mean(0)
    return out

def skeleton(P):
    """bones drawn from the 33 tracked landmarks, as a glowing alpha layer (uint8)"""
    import cairocffi as cairo
    S = cairo.ImageSurface(cairo.FORMAT_A8, W, H); c = cairo.Context(S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    X = P[:, :2]; vis = P[:, 3]; ok = lambda *i: min(vis[j] for j in i) > .5
    L = lambda a, b, t: a + (b - a) * t; sh, hp = (X[11] + X[12]) / 2, (X[23] + X[24]) / 2
    unit = max(np.linalg.norm(X[11] - X[12]), .45 * np.linalg.norm(sh - hp), np.linalg.norm(X[7] - X[8]) * 1.6, 40)
    def bone(a, b, w):
        d = b - a; l = np.linalg.norm(d)
        if l < 6: return
        d /= l; n = np.array([-d[1], d[0]]); k = w * 1.7
        c.move_to(*(a + n * k * .8)); c.curve_to(*(a + n * w * .6 + d * l * .18), *(a + n * w * .5 + d * l * .35), *(a + n * w * .5 + d * l * .5)); c.curve_to(*(a + n * w * .5 + d * l * .65), *(b + n * w * .6 - d * l * .18), *(b + n * k * .8))
        c.curve_to(*(b + n * k + d * k), *(b + d * k * .5), *(b)); c.curve_to(*(b + d * k * .5), *(b - n * k + d * k), *(b - n * k * .8))
        c.curve_to(*(b - n * w * .6 - d * l * .18), *(b - n * w * .5 - d * l * .35), *(a - n * w * .5 + d * l * .5)); c.curve_to(*(a - n * w * .5 + d * l * .35), *(a - n * w * .6 + d * l * .18), *(a - n * k * .8))
        c.curve_to(*(a - n * k - d * k), *(a - d * k * .5), *a); c.curve_to(*(a - d * k * .5), *(a + n * k - d * k), *(a + n * k * .8)); c.close_path()
        c.set_source_rgba(1, 1, 1, .38); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(max(2, w * .16)); c.stroke()
    for a, b, w in ((11, 13, .11), (13, 15, .085), (12, 14, .11), (14, 16, .085), (23, 25, .15), (25, 27, .12), (24, 26, .15), (26, 28, .12)):
        if ok(a, b): bone(X[a], X[b], unit * w * .5)
    for w_, ts in ((15, (17, 19, 21)), (16, (18, 20, 22)), (27, (29, 31)), (28, (30, 32))):
        for t in ts:
            if ok(w_, t): bone(L(X[w_], X[t], .12), X[t] + (X[t] - X[w_]) * .35, unit * .022)
    if ok(11, 12, 23, 24):
        ax = hp - sh; l = np.linalg.norm(ax); u = ax / l; n = (X[12] - X[11]); wide = np.linalg.norm(n); n = n / max(wide, 1); top = sh - u * unit * .34
        if ok(0, 9, 10): m_ = (X[9] + X[10]) / 2; e_ = (X[2] + X[5]) / 2; top = m_ + (m_ - e_) * .95      # neck starts under the jaw
        c.set_line_width(max(2, unit * .013))
        for i in range(20):                                       # vertebrae
            p = L(top, hp, i / 19); hw = unit * (.028 + .03 * i / 19); hh = l * .021
            q = [p + n * hw - u * hh, p + n * hw * .8 + u * hh, p - n * hw * .8 + u * hh, p - n * hw - u * hh]; c.move_to(*q[0]); [c.line_to(*z) for z in q[1:]]; c.close_path(); c.set_source_rgba(1, 1, 1, .4); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9); c.stroke()
        for i in range(9):                                        # ribs
            t = i / 8; p = sh + u * l * (.05 + .055 * i); w = wide * (.26 + .20 * math.sin(math.pi * (.18 + .66 * t)))
            for s in (1, -1):
                c.move_to(*p); c.curve_to(*(p + n * s * w * .7 - u * l * .035), *(p + n * s * w * 1.25 + u * l * .03), *(p + n * s * w + u * l * .10)); c.curve_to(*(p + n * s * w * .8 + u * l * .17), *(p + n * s * w * .4 + u * l * .15), *(p + n * s * w * .16 + u * l * .11))
                c.set_source_rgba(1, 1, 1, .8); c.set_line_width(max(3, unit * .024)); c.stroke()
        for s in (11, 12): bone(sh + u * l * .02, X[s], unit * .03)
        for s in (23, 24):                                        # pelvis
            c.move_to(*hp); c.curve_to(*(L(hp, X[s], .5) - u * l * .16), *(X[s] + (X[s] - hp) * .5 - u * l * .16), *(X[s] + (X[s] - hp) * .25)); c.curve_to(*(X[s] + u * l * .07), *(L(hp, X[s], .4) + u * l * .12), *(hp + u * l * .05)); c.close_path()
            c.set_source_rgba(1, 1, 1, .32); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(max(2, unit * .015)); c.stroke()
    if ok(0, 2, 5):                                               # skull: aligned with the eyes and the mouth
        e = (X[2] + X[5]) / 2; m = (X[9] + X[10]) / 2; dn = m - e; f = max(np.linalg.norm(dn), 6); dn = dn / f; rt = np.array([-dn[1], dn[0]]); ew = max(np.linalg.norm(X[2] - X[5]), f * .35)
        T = lambda x, y: tuple(e + rt * x * f * 1.0 + dn * y * f)
        k = min(1.0, .55 + .45 * ew / (f * .85))                  # turned heads get narrower
        c.move_to(*T(0, -1.75)); c.curve_to(*T(1.25 * k, -1.75), *T(1.42 * k, -.5), *T(1.12 * k, .25)); c.curve_to(*T(1.05 * k, .8), *T(.8 * k, 1.35), *T(.42 * k, 1.75)); c.curve_to(*T(.2, 1.9), *T(-.2, 1.9), *T(-.42 * k, 1.75))
        c.curve_to(*T(-.8 * k, 1.35), *T(-1.05 * k, .8), *T(-1.12 * k, .25)); c.curve_to(*T(-1.42 * k, -.5), *T(-1.25 * k, -1.75), *T(0, -1.75)); c.close_path(); c.set_source_rgba(1, 1, 1, .26); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(max(2, f * .055)); c.stroke()
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        for q in (X[2], X[5]): c.save(); c.translate(*q); c.rotate(math.atan2(rt[1], rt[0])); c.scale(f * .33 * k, f * .29); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(1, 1, 1, .9); c.fill()
        nz = L(e, m, .58); c.move_to(*(nz - dn * f * .2)); c.line_to(*(nz + rt * f * .14 + dn * f * .1)); c.line_to(*(nz - rt * f * .14 + dn * f * .1)); c.close_path(); c.fill()
        c.set_operator(cairo.OPERATOR_OVER); c.set_source_rgba(1, 1, 1, .85); c.set_line_width(max(1.5, f * .03)); c.move_to(*(m - rt * f * .42 * k)); c.line_to(*(m + rt * f * .42 * k)); c.stroke()
        for i in range(-3, 4): p = m + rt * f * .12 * i * k; c.move_to(*(p - dn * f * .13)); c.line_to(*(p + dn * f * .13)); c.stroke()
    S.flush(); a = np.frombuffer(S.get_data(), np.uint8).reshape(H, S.get_stride())[:, :W].copy()
    # density, not a drawing: bright cortical edge that melts into a softer marrow, no hard line
    s1, s2 = max(1.2, unit * .006), max(3.0, unit * .022)
    return cv2.add(cv2.convertScaleAbs(cv2.GaussianBlur(a, (0, 0), s1), alpha=.50), cv2.convertScaleAbs(cv2.GaussianBlur(a, (0, 0), s2), alpha=.42))

def xray(g, mask, sk, obj=False):
    """graphite world, translucent mint body made of the REAL image (folds, hair, face), glowing bones on top"""
    gray = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY); inv = cv2.GaussianBlur(255 - gray, (0, 0), 2)
    ed = cv2.convertScaleAbs(cv2.Laplacian(cv2.GaussianBlur(gray, (0, 0), 1.6), cv2.CV_16S, ksize=5), alpha=.9)
    if obj:                                                    # things: smooth translucent volume, contours without speckle
        sm = cv2.bilateralFilter(gray, 9, 38, 7); loc = cv2.createCLAHE(2.2, (6, 6)).apply(sm); gx, gy = cv2.Sobel(sm, cv2.CV_16S, 1, 0), cv2.Sobel(sm, cv2.CV_16S, 0, 1)
        ed = cv2.GaussianBlur(cv2.addWeighted(cv2.convertScaleAbs(gx), .9, cv2.convertScaleAbs(gy), .9, -14), (0, 0), 1.3); inv = cv2.GaussianBlur(255 - loc, (0, 0), 3)
    back = cv2.addWeighted(gray, .10, ed, .10, 0); body = cv2.addWeighted(inv, .42 if obj else .30, ed, 1.0 if obj else .55, 16 if obj else 6); m = cv2.GaussianBlur(mask, (0, 0), 2.5)
    rim = cv2.GaussianBlur(cv2.morphologyEx((m > 127).astype(np.uint8) * 255, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)), (0, 0), 2)
    v = cv2.add(cv2.multiply(back, 255 - m, scale=1 / 255), cv2.multiply(body, m, scale=1 / 255)); v = cv2.add(v, cv2.convertScaleAbs(rim, alpha=.55))
    q = cv2.resize(sk, (W // 4, H // 4), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(q, (0, 0), 6), (W, H)); v = cv2.add(cv2.subtract(v, cv2.convertScaleAbs(gl, alpha=.12)), cv2.add(sk, cv2.convertScaleAbs(gl, alpha=.30)))
    lut = np.zeros((1, 256, 3), np.uint8); x = np.linspace(0, 1, 256)[:, None]; ink = np.array([32., 24, 16]); mint = np.array(MINT, float)
    lut[0] = np.clip(np.where(x < .75, ink * .55 * (1 - x / .75) + mint * (x / .75) ** 1.15, mint + (np.array([255., 255, 250]) - mint) * (x - .75) / .25), 0, 255)
    return cv2.LUT(cv2.merge([v, v, v]), lut)

def follow(path, box, n):
    """cut the object on the first frame (GrabCut) and follow it with optical flow + similarity transform, drift-free against frame 0"""
    cap = cv2.VideoCapture(path); ok, f0 = cap.read(); x, y, w, h = box; sm = cv2.resize(f0, (W // 2, H // 2)); m = np.zeros((H // 2, W // 2), np.uint8)
    cv2.setRNGSeed(7); cv2.grabCut(sm, m, (x // 2, y // 2, w // 2, h // 2), np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_RECT)
    m = ((m == 1) | (m == 3)).astype(np.uint8) * 255; k = np.ones((9, 9), np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0
    if cs: cv2.drawContours(m, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    g0 = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY); p0 = cv2.goodFeaturesToTrack(g0, 400, .005, 6, mask=cv2.dilate(m, k)); fill = float((m > 0).sum()) / max(1, w * h / 4)
    M = [np.float32([[1, 0, 0], [0, 1, 0]])]; q = [1.0]; prev, pp, keep = g0, p0, np.arange(0 if p0 is None else len(p0))
    for i in range(1, n):
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY); A = None
        if pp is not None and len(pp) >= 6:
            nx, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pp, None, winSize=(31, 31), maxLevel=4); st = st[:, 0] == 1; pp, keep = nx[st], keep[st]
            if len(pp) >= 6: A, inl = cv2.estimateAffinePartial2D(p0[keep], pp, ransacReprojThreshold=2.0)
        if A is None: M.append(M[-1]); q.append(0.0)
        else: M.append(np.float32(A)); q.append(float(inl.mean()))
        prev = g
    M = np.array(M); s_ = max(1, int(.10 * FPS)); ke = np.exp(-.5 * (np.arange(-2 * s_, 2 * s_ + 1) / s_) ** 2); ke /= ke.sum(); P_ = np.pad(M, ((2 * s_, 2 * s_), (0, 0), (0, 0)), "edge")
    M = np.stack([np.stack([np.convolve(P_[:, r, c], ke, "valid") for c in range(3)], -1) for r in range(2)], 1); M[:, :, 2] *= 2
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), M.astype(np.float32), q, fill

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("out"); ap.add_argument("name"); ap.add_argument("--start", type=float, default=0); ap.add_argument("--dur", type=float, default=4)
    ap.add_argument("--focus", type=float, default=.5); ap.add_argument("--look", choices=LOOK, default="night"); ap.add_argument("--no-xray", action="store_true"); ap.add_argument("--object", help="x,y,w,h"); a = ap.parse_args(); body = not a.no_xray and not a.object; os.makedirs(a.out, exist_ok=True)
    st = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", a.clip]))["streams"][0]
    up = max(W / st["width"], H / st["height"]); lut, sat = grade_lut(a.look); w = writer(f"{a.out}/{a.name}.mp4"); F = []; warns = []
    if body: import mediapipe as mp
    P, n, last = [], 0, None; tmp = f"{a.out}/_{a.name}_mask.mkv"
    mk = None if not body else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "270x480", "-r", str(FPS), "-i", "-", "-c:v", "ffv1", tmp], stdin=subprocess.PIPE)
    pose = None if not body else mp.solutions.pose.Pose(model_complexity=1, enable_segmentation=True, smooth_segmentation=True, min_detection_confidence=.4)
    seen = 0
    for f in reader(a.clip, a.start, a.dur, a.focus):
        g = grade(f, lut, sat); w.stdin.write(g.tobytes()); n += 1
        if not body: continue
        r = pose.process(cv2.cvtColor(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
        if r.pose_landmarks: last = np.array([[q.x * W, q.y * H, 0, q.visibility] for q in r.pose_landmarks.landmark]); seen += 1; P.append(last)
        else: P.append(np.where(np.arange(4) == 3, 0, last) if last is not None else np.zeros((33, 4)))
        m = r.segmentation_mask if r.segmentation_mask is not None else np.zeros((960, 540), np.float32); mk.stdin.write((cv2.resize(m, (270, 480)).clip(0, 1) * 255).astype(np.uint8).tobytes())
    w.stdin.close(); w.wait()
    if up > 1.35: warns.append(f"soft_source: enlarged {up:.2f}x, choose a bigger clip or a tighter shot in the edit")
    if n < a.dur * FPS - 2: warns.append(f"short_source: only {n / FPS:.2f} s")
    rep = dict(source=os.path.basename(a.clip), frames=n, fps=FPS, look=a.look, upscale=round(up, 2))
    if body:
        mk.stdin.close(); mk.wait(); rep["body_tracked_share"] = round(seen / max(n, 1), 3)
        if seen < .95 * n: warns.append(f"body_lost: tracked in {seen / max(n, 1) * 100:.0f} % of the frames; do not use the X-ray twin where it is missing")
        C = np.array([p[[11, 12, 23, 24], :2].mean(0) for p in P]); j = np.linalg.norm(np.diff(C, axis=0), axis=1) if n > 1 else np.zeros(1)
        if (j > 140).any(): warns.append(f"body_jump: the skeleton jumps to another person at {(int(np.argmax(j)) + 1) / FPS:.2f} s; use a shot with one person")
        A_ = np.array(P, float)                                     # trunk points that are in the picture most of the time never blink out (ribs disappeared when an arm crossed)
        for j_ in (11, 12, 23, 24):
            if np.median(A_[:, j_, 3]) > .35 or j_ < 23: A_[:, j_, 3] = np.maximum(A_[:, j_, 3], .8)
        if min(np.median(A_[:, 23, 3]), np.median(A_[:, 24, 3])) < .5:   # hips below the frame: place them from the shoulders, so the chest is still drawn
            sh_ = (A_[:, 11, :2] + A_[:, 12, :2]) / 2; wd_ = np.linalg.norm(A_[:, 11, :2] - A_[:, 12, :2], axis=1); wd_ = np.full(n, np.percentile(wd_, 80)); n_ = (A_[:, 11, :2] - A_[:, 12, :2]) / wd_[:, None]
            for j_, sg in ((23, .30), (24, -.30)): A_[:, j_, :2] = sh_ + n_ * wd_[:, None] * sg * .9 + np.stack([np.zeros(n), wd_ * 1.45], 1); A_[:, j_, 3] = .8
        S = smooth(A_); w = writer(f"{a.out}/{a.name}_x.mp4"); cap = cv2.VideoCapture(f"{a.out}/{a.name}.mp4"); mc = cv2.VideoCapture(tmp); pm = None
        for i in range(n):
            ok, g = cap.read(); _, m = mc.read(); m = cv2.resize(m[..., 0], (W, H), interpolation=cv2.INTER_CUBIC); pm = m if pm is None else cv2.addWeighted(m, .6, pm, .4, 0); w.stdin.write(xray(g, pm, skeleton(S[i])).tobytes())
        w.stdin.close(); w.wait(); os.remove(tmp)
    if a.object:
        m0, M, q, fill = follow(f"{a.out}/{a.name}.mp4", [int(v) for v in a.object.split(",")], n); bad = sum(v < .4 for v in q)
        rep["object_followed_share"] = round(1 - bad / max(n, 1), 3); rep["box_fill"] = round(fill, 2)
        if (m0[:, :4] > 127).sum() + (m0[:, -4:] > 127).sum() + (m0[:4] > 127).sum() + (m0[-4:] > 127).sum() > 40: warns.append("object_cut: the object leaves the frame, its X-ray would end in a straight edge; choose a shot where it is whole")
        if bad: warns.append(f"object_lost: badly followed in {bad} frames; use a steadier or shorter shot")
        if not .2 < fill < .98: warns.append(f"object_cut: the cut-out fills {fill * 100:.0f} % of the box; fix the box or choose a cleaner background")
        json.dump({"fps": FPS, "m": [[round(float(v), 4) for v in A.ravel()] for A in M]}, open(f"{a.out}/{a.name}_track.json", "w"))
        cap = cv2.VideoCapture(f"{a.out}/{a.name}.mp4"); w = writer(f"{a.out}/{a.name}_x.mp4"); none = np.zeros((H, W), np.uint8)
        for i in range(n): ok, g = cap.read(); w.stdin.write(xray(g, cv2.warpAffine(m0, M[min(i, len(M) - 1)], (W, H)), none, True).tobytes())
        w.stdin.close(); w.wait()
    rep["warnings"] = warns; json.dump(rep, open(f"{a.out}/{a.name}.json", "w"), indent=1); print(json.dumps(rep))

if __name__ == "__main__": main()

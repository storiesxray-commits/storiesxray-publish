"""xr075 plates: barista (counter framing), empty room, X-ray twin input, woman with the menu. 1080x1920, true 60 fps."""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0, "/home/claude/r/engine/flesh"); from smooth import resample
R = "/home/claude/raw"; O = "/home/claude/pl"; W, H = 1080, 1920; S, X0 = 1.30, 60
def rd(p):
    c = cv2.VideoCapture(p)
    while True:
        k, f = c.read()
        if not k: return
        yield f
def wr(p, fps=60): return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-g", "30", "-pix_fmt", "yuv420p", p], stdin=subprocess.PIPE)
def lut(lo, hi, con, ex):
    x = np.linspace(0, 1, 256); s = np.clip((x*ex-.45)*con+.45, 0, 1); return np.stack([np.clip(s*(lo[c]*(1-x)+hi[c]*x)*255, 0, 255) for c in range(3)], -1).astype(np.uint8)[None]
G1 = lut((1.12, 1.03, .88), (.90, .97, 1.06), 1.16, .90)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = np.clip(1.06-.42*(((xx-430)/900)**2+((yy-420)/1150)**2), .35, 1); vig = np.dstack([vig]*3)
def fin(f): return np.clip(f.astype(np.float32)*vig, 0, 255).astype(np.uint8)
def sharp(f): return cv2.addWeighted(f, 1.45, cv2.GaussianBlur(f, (0, 0), 1.6), -.45, 0)
def place(f, border=True):
    r = f[:, X0:X0+int(np.ceil(W/S))]; r = cv2.resize(r, (W, int(1080*S)), interpolation=cv2.INTER_LANCZOS4); o = np.zeros((H, W, 3), np.uint8); o[:r.shape[0]] = r; o[r.shape[0]:] = r[-1:]; return o
F = list(rd(f"{R}/barista-uses-airpot-coffee-dispenser-4akbn4wsk5.mp4")); M = np.load(f"{O}/mask.npy")
G = [cv2.LUT(sharp(place(f)), G1) for f in F]
p = wr(f"{O}/man.mp4"); [p.stdin.write(fin(f).tobytes()) for f in resample(iter(G), 24, 60, int(210*2.5))]; p.stdin.close(); p.wait()
f = F[60]; m = cv2.dilate(cv2.resize(M[60], (1920, 1080)), np.ones((61, 61))) > 60; m[80:900, 960:1330] = True; m[830:, :1100] = True; s = cv2.resize(f, (480, 270)); e = cv2.inpaint(s, (cv2.resize(m.astype(np.uint8), (480, 270)) > 0).astype(np.uint8), 9, cv2.INPAINT_TELEA); e = cv2.resize(cv2.GaussianBlur(e, (0, 0), 7), (1920, 1080), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(f"{O}/empty.jpg", fin(cv2.LUT(place(e), G1)), [1, 95])
G2 = lut((1.08, 1.02, .90), (.92, .98, 1.05), 1.10, .96); w = [cv2.LUT(cv2.resize(f[:, 505:505+608], (W, H), interpolation=cv2.INTER_LANCZOS4), G2) for f in list(rd(f"{R}/woman-reading-a-menu-pouhljdjqq.mp4"))[:190]]
p = wr(f"{O}/woman.mp4"); [p.stdin.write(f.tobytes()) for f in resample(iter(w), 30000/1001, 60, 370)]; p.stdin.close(); p.wait()

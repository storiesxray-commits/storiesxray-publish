"""'Seen' under her message, painted on the wall of the hole shots in the wall's own perspective (same word, same corner as on her phone). python3 seen_label.py <shot> <in.mp4> <out.mp4> [still seconds]"""
import cv2, json, numpy as np, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; ID = sys.argv[1]; ST = float(sys.argv[4]) if len(sys.argv) > 4 else None
S = json.loads(subprocess.run(["node", "-e", "global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));const s=window.OURS[process.argv[2]],o=[];for(let i=0;i<=Math.ceil((s.t1-s.t0)*60)+2;i++){const q=s.f(s.t0+i/60);o.push([q.cam,q.aim,q.fov||.7])}console.log(JSON.stringify({t0:s.t0,c:o}))", f"{D}/hyperframes/ours.js", ID], capture_output=True, text=True, check=True).stdout)
FN = ImageFont.truetype(f"{D}/../../assets/fonts/SpaceGrotesk-700.ttf", 150); TW, TH, X0, X1, Y0, Y1 = 1700, 200, -.02, 1.44, .108, .280
MIN = [(6.05, "1 min ago"), (6.42, "4 min ago"), (6.78, "11 min ago"), (7.10, "26 min ago"), (7.38, "48 min ago")]
def text(t): return "Seen" if ID != "g2" else "Seen " + [s for a, s in MIN if t >= a - .001][-1]
def alpha(t): return 1 - np.clip((t - 14.12) / .12, 0, 1) if ID == "g4" else np.clip((t - 83.35) / .35, 0, 1) if ID == "s30" else 1.
C = {}
def tex(s):
    if s not in C: im = Image.new("L", (TW, TH), 0); ImageDraw.Draw(im).text((TW - 14, TH / 2), s, font=FN, fill=255, anchor="rm"); C[s] = np.array(im)
    return C[s]
def proj(c, p):
    cam, aim, fov = np.array(c[0]), np.array(c[1]), c[2]; w = aim - cam; w /= np.linalg.norm(w); u = np.cross(w, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, w); d = np.array(p) - cam; f = 1 / np.tan(fov / 2); z = d @ w; return [W / 2 + d @ u / z * f * H / 2, H / 2 - d @ v / z * f * H / 2]
r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); w = None if ST is not None else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", sys.argv[3]], stdin=subprocess.PIPE); i = 0
while True:
    b = r.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = S["t0"] + i / 60; a = float(alpha(t)); f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if a > 0 and (ST is None or abs(t - ST) < 1 / 120):
        c = S["c"][min(i, len(S["c"]) - 1)]; q = np.float32([proj(c, p) for p in ((X0, Y1, 0), (X1, Y1, 0), (X1, Y0, 0), (X0, Y0, 0))]); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]]), q); m = cv2.warpPerspective(cv2.GaussianBlur(tex(text(t)), (0, 0), 1.6), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255 * a
        y0, y1 = int(max(0, q[:, 1].min() - 20)), int(min(H, q[:, 1].max() + 20)); g = f[y0:y1].astype(np.float32); k = m[y0:y1]; sh = cv2.GaussianBlur(k, (0, 0), 5)[..., None]; g = g * (1 - .42 * sh); g = g * (1 - k) + np.float32([242, 247, 240]) * k; f = f.copy(); f[y0:y1] = np.clip(g, 0, 255)
    if ST is not None:
        if abs(t - ST) < 1 / 120: cv2.imwrite(sys.argv[3], f); break
    else: w.stdin.write(f.tobytes())
    i += 1
if w: w.stdin.close(); w.wait()

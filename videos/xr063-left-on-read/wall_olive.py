"""s08: only the wall behind her takes the olive of the message wall (the cut at 11.42 and 13.40 carries the light); skin and captions untouched. python3 wall_olive.py <in> <out>"""
import cv2, numpy as np, subprocess, sys
W, H = 1080, 1920; r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "7", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
y = np.arange(H, dtype=np.float32)[:, None]; top = np.clip((1150 - y) / 250, 0, 1)
while True:
    b = r.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3); l = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); s = cv2.GaussianBlur(cv2.resize(l, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 4); c = np.hypot(s[..., 1] - 128, s[..., 2] - 128); m = np.clip((8.5 - c) / 3.5, 0, 1); m = cv2.resize(cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 5), (W, H)) * top * np.clip(l[..., 0] / 40, 0, 1); l[..., 1] -= 2.2 * m; l[..., 2] += 9 * m; w.stdin.write(cv2.cvtColor(np.clip(l, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).tobytes())
w.stdin.close(); w.wait()

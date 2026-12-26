"""face (17.8-19.2): the volunteer IN FRONT of the study's screen (25/12: a blind viewer did not know who he was). python3 face_comp.py <coverr take> <24/12 master> out.mp4 [still n]"""
import cv2, numpy as np, subprocess, sys
W, H, N = 1080, 1920, 86; KNOW = "know" in sys.argv; sys.argv = [a for a in sys.argv if a != "know"]; st = int(sys.argv[4]) if len(sys.argv) > 4 else None   # "know": 38.19-39.59, the certain snake fills his screen and his hands go up to his mouth (the same gesture goes on at 41.9)
rd = lambda a, f, n: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *a, "-vf", f, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
G = "eq=contrast=1.05:saturation=.72,colorbalance=rs=-.04:bs=.07:gm=-.01"
A = rd(["-ss", "3.98" if KNOW else "0.3", "-t", "1.7", "-i", sys.argv[1]], f"crop=608:1080:640:0,scale=1080:1920:flags=lanczos,hqdn3d=1.2:1:3:3,unsharp=5:5:0.5,{G},minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", N)
B = rd(["-i", sys.argv[2]], f"trim=start_frame={2293 if KNOW else 1242},setpts=PTS-STARTPTS", N); print(len(A), len(B))
sx0, sy0, sx1, sy1 = (30, 330, 1050, 1330) if KNOW else (60, 235, 1020, 900); src = np.float32([[sx0, sy0], [sx1, sy0], [sx1, sy1], [sx0, sy1]])
dst = np.float32([[-330, 250], [318, 478], [318, 1115], [-330, 1330]]); bz = np.float32([[-360, 205], [345, 446], [345, 1150], [-360, 1385]])
P = cv2.getPerspectiveTransform(src, dst); m = np.zeros((H, W), np.float32); cv2.fillConvexPoly(m, np.int32(dst * 16), 1, cv2.LINE_AA, 4); mb = np.zeros((H, W), np.float32); cv2.fillConvexPoly(mb, np.int32(bz * 16), 1, cv2.LINE_AA, 4)
m, mb = (cv2.GaussianBlur(x, (0, 0), 3.2)[..., None] for x in (m, mb)); xx = np.arange(W, dtype=np.float32)[None, :, None]; yy = np.arange(H, dtype=np.float32)[:, None, None]
sp = np.exp(-((xx - 330) / 420) ** 2 - ((yy - 800) / 700) ** 2) ; edge = np.clip((xx - 300) / 60, 0, 1); O = []      # the light of the screen falls on everything in front of it, without an edge
for i in ([st] if st is not None else range(N)):
    f = A[min(i, len(A) - 1)].astype(np.float32); f0 = f; d = 1 - .72 * np.clip((430 - xx) / 200, 0, 1); f = f * d; s = cv2.GaussianBlur(cv2.warpPerspective(B[i], P, (W, H), flags=cv2.INTER_AREA), (0, 0), 3.2).astype(np.float32) * 1.55
    key = cv2.GaussianBlur(np.clip((f0[..., 2] - 58) / 34, 0, 1), (0, 0), 1.6)[..., None] if KNOW else 0      # his hands pass in front of the screen
    f = f * (1 - mb) + np.float32([9, 8, 7]) * mb; f = f * (1 - m) + s * m; C, G = (np.float32([.34, .30, .06]), np.float32([7, 7, 2])) if KNOW else (np.float32([.05, .20, .42]), np.float32([1.5, 4, 8]))
    f = f * (1 + sp * C * edge) + sp * G * edge; f = f * (1 - key) + (f0 * .94 * (1 + sp * C) + sp * G) * key; O.append(np.clip(f, 0, 255).astype(np.uint8))
if st is not None: cv2.imwrite(sys.argv[3], O[0])
else: p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", sys.argv[3]], stdin=subprocess.PIPE); [p.stdin.write(o.tobytes()) for o in O]; p.stdin.close(); p.wait()

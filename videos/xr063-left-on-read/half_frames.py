"""Puts the natively rendered in-between frames (out/o64/<shot>_h, render_ours.js with HALF=...) over the interpolated ones of an encoded 60 fps shot. python3 half_frames.py <in.mp4> <shot_h dir> <out.mp4>"""
import cv2, glob, os, subprocess, sys, numpy as np
N = {2 * int(os.path.basename(f)[:4]) - 1: f for f in glob.glob(sys.argv[2] + "/*.jpg")}; W, H = 1080, 1920; i = 0
r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-crf", "9", "-pix_fmt", "yuv420p", sys.argv[3]], stdin=subprocess.PIPE); D = []
while True:
    b = r.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in N: n = cv2.resize(cv2.imread(N[i]), (W, H), interpolation=cv2.INTER_LANCZOS4); D.append(round(float(np.abs(n[::8, ::8].astype(int) - np.frombuffer(b, np.uint8).reshape(H, W, 3)[::8, ::8]).mean()), 1)); b = n.tobytes()
    w.stdin.write(b); i += 1
w.stdin.close(); w.wait(); print(os.path.basename(sys.argv[1]), i, "frames;", len(N), "native; difference to the interpolated:", D)

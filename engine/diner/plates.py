"""Real takes for xr075: grade, crop, matte of the barista, empty room behind him. Runs in /opt/fv."""
import cv2, numpy as np, mediapipe as mp, os
R = "/home/claude/raw"; O = "/home/claude/pl"; os.makedirs(O, exist_ok=True)
c = cv2.VideoCapture(f"{R}/barista-uses-airpot-coffee-dispenser-4akbn4wsk5.mp4"); F = []
while True:
    k, f = c.read()
    if not k: break
    F.append(f)
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); M = []
for f in F: m = seg.process(cv2.cvtColor(cv2.resize(f, (960, 540)), cv2.COLOR_BGR2RGB)).segmentation_mask; M.append(cv2.resize(m, (1920, 1080)))
M = np.array(M, np.float32); np.save(f"{O}/mask.npy", (M[:, ::2, ::2]*255).astype(np.uint8)); cv2.imwrite(f"{O}/m.jpg", np.hstack([cv2.resize(F[60], (960, 540)), cv2.cvtColor((cv2.resize(M[60], (960, 540))*255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]))

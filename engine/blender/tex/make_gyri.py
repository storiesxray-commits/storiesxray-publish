"""Gray-Scott reaction-diffusion -> labyrinth pattern used as the brain's gyri/sulci displacement (engine/blender/chimera.py).
python3 engine/blender/tex/make_gyri.py  -> engine/blender/tex/gyri.png (1024x512, wraps horizontally for the sphere's UVs)"""
import numpy as np
from PIL import Image
W, H = 512, 256
rng = np.random.default_rng(7)
U = np.ones((H, W)); V = np.zeros((H, W))
for _ in range(220):
    y, x = rng.integers(0, H), rng.integers(0, W); U[max(0, y-4):y+4, max(0, x-4):x+4] = 0.5; V[max(0, y-4):y+4, max(0, x-4):x+4] = 0.25
Du, Dv, F, k = 0.16, 0.08, 0.029, 0.057          # labyrinth / "brain coral" regime
def lap(Z):
    return np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1) - 4 * Z
for i in range(7000):
    uvv = U * V * V
    U += Du * lap(U) - uvv + F * (1 - U)
    V += Dv * lap(V) + uvv - (F + k) * V
img = (V - V.min()) / (V.max() - V.min())
Image.fromarray((img * 255).astype(np.uint8)).resize((1024, 512), Image.BICUBIC).save(__file__.replace("make_gyri.py", "gyri.png"))
print("ok", img.mean())

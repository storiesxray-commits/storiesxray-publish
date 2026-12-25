"""xr072 real takes: one actress, one old house, one night (Mixkit 'haunted mansion' series, Mia = long curly hair, striped tee).
python3 takes.py <shot>|all [--still t]   -> /tmp/w72/tk/<shot>/NNNN.jpg (1080x1920, 30 fps at real speed; 23.976 -> 30 with motion-compensated
in-between frames, never repeated frames) and hyperframes/<shot>.mp4 at 60 fps.
One grade for every take ('lamp night'): the red practicals of the set become warm amber lamp light, the blue room stays a cold night blue,
skin keeps its tone; no horror red."""
import sys, os, subprocess, json, numpy as np, cv2
W, H, FPS = 1080, 1920, 30
MX = '/tmp/w72/real/mx/'; OUT = '/tmp/w72/tk/'
V = os.path.dirname(os.path.abspath(__file__))
# shot: clip, in, out (seconds inside the clip), crop centre x (0..1 of the source width, horizontal 4K only), zoom (>=1 tighter), slow push (end zoom)
T = {
 'o307': ('44307', 0.6, 2.2, .60, 1.0, 1.04),    # opening candidate A: her eyes searching, lamp bokeh
 'o296': ('44296', 0.45, 2.1, .52, 1.0, 1.03),   # opening candidate B: the turn with the flashlight
 'o316': ('44316', 0.3, 1.9, .5, 1.0, 1.03),     # opening candidate C: very close, listening
}
def src_size(c):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', MX + c + '.mp4'], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])
def read(shot):
    c, a, b, cx, z0, z1 = T[shot]; sw, sh = src_size(c)
    # crop a 9:16 window (a little wider than needed so the slow push never upsizes), then motion-compensated 30 fps
    ch = sh / z0; cw = ch * 9 / 16
    if cw > sw: cw = sw; ch = cw * 16 / 9
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw); y0 = (sh - ch) / 2
    vf = f"crop={int(cw)}:{int(ch)}:{int(x0)}:{int(y0)},scale={W}:{H}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(a - .5, 0)), '-i', MX + c + '.mp4', '-t', str(b - a + 1.0), '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    F = np.frombuffer(p, np.uint8).reshape(-1, H, W, 3); k = int(round((a - max(a - .5, 0)) * FPS)); return F[k:k + int(round((b - a) * FPS)) + 1]
def grade(f):
    """lamp night: red practicals -> amber, blues kept, gentle lift, soft contrast"""
    x = f.astype('f4') / 255; b, g, r = x[..., 0], x[..., 1], x[..., 2]
    red = np.clip((r - np.maximum(g, b) * 1.25) / (r + 1e-3), 0, 1)        # how much this pixel is lit by the red set light
    lum = .30 * r + .59 * g + .11 * b; amber = np.dstack([lum * .50, lum * .86, lum * 1.22]) * 1.55
    x = x * (1 - red[..., None] * .85) + amber * red[..., None] * .85
    x = np.clip(x * 1.25, 0, None); x = x / (1 + .35 * x)                   # lift the dark, roll off highlights
    l = x.mean(2, keepdims=True); x = l + (x - l) * .92
    sh = np.clip(1 - l * 3, 0, 1); x = x + sh * np.array([.012, .006, 0], 'f4')   # cool, near-black shadows (BGR)
    return np.clip(x * 255, 0, 255).astype(np.uint8)
def push(f, k):
    if abs(k - 1) < 1e-4: return f
    M = np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H * .45 * (1 - k)]]); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def grain(f, i): return np.clip(f.astype('f4') + cv2.resize(np.random.default_rng(i).normal(0, 4.5, (H // 2, W // 2)).astype('f4'), (W, H))[..., None], 0, 255).astype(np.uint8)
def make(shot, still=None):
    F = read(shot); c, a, b, cx, z0, z1 = T[shot]; n = len(F); o = OUT + shot; os.makedirs(o, exist_ok=True)
    idx = [min(int(round((still - a) * FPS)), n - 1)] if still is not None else range(n)
    for i in idx:
        u = i / max(n - 1, 1); g = grain(push(grade(F[i]), z0 / z0 * (1 + (z1 - 1) * u)), i)
        cv2.imwrite(f'{o}/{i:04d}.jpg' if still is None else f'/tmp/w72/still_{shot}.jpg', g, [cv2.IMWRITE_JPEG_QUALITY, 96])
    if still is None:
        os.makedirs(f'{V}/hyperframes', exist_ok=True)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{o}/%04d.jpg', '-vf', 'minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,format=yuv420p', '-r', '60', '-an', '-c:v', 'libx264', '-crf', '14', f'{V}/hyperframes/{shot}.mp4'], check=True)
    print(shot, n)
if __name__ == '__main__':
    ids = list(T) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    for s in ids: make(s, float(sys.argv[sys.argv.index('--still') + 1]) if '--still' in sys.argv else None)

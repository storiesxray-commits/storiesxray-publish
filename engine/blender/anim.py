"""Real Blender animation for Shorts (owner 22/12/2026: "mejores animaciones y movimientos, se sienten como imágenes cortadas").

Instead of a still plate pushed around in 2.5D, every shot becomes a real animated clip: the camera actually moves through the
3D set (parallax, focus pulls, motion blur) and the objects move (wheel spinning, ball bouncing, cables swinging).

  python3 engine/blender/anim.py <module>:<shot> <out_dir> [fps=30] [seconds=3] [scale=0.75] [samples=12] [first-last]
  -> <out_dir>/####.png, then encode:  ffmpeg -framerate 30 -i <out_dir>/%04d.png -vf scale=1080:1920:flags=lanczos,format=yuv420p -c:v libx264 -crf 12 <clip>.mp4

A shot function receives (fps, n_frames), builds the scene and keyframes everything over frames 1..n, and returns render kwargs.
Rendering resumes: frames already on disk are skipped (several runs can finish one clip).
"""
import bpy, importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb

if __name__ == "__main__":
    a = sys.argv[1:]; mod, shot = a[0].split(":"); out = a[1]
    fps = int(a[2]) if len(a) > 2 else 30; secs = float(a[3]) if len(a) > 3 else 3.0
    SC = float(a[4]) if len(a) > 4 else 0.75; S = int(a[5]) if len(a) > 5 else 12
    n = int(round(fps * secs)); f0, f1 = map(int, a[6].split("-")) if len(a) > 6 else (1, n)
    xrb.reset(); M = importlib.import_module(mod)
    sc = bpy.context.scene; sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, n
    kw = getattr(M, shot)(fps, n) or {}
    for o in sc.objects:
        if o.type == 'LIGHT': o.visible_camera = False   # a lamp panel must never show up in frame (xr062 preflight)
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = kw.pop("shutter", 0.5)
    sc.render.use_persistent_data = os.environ.get('XRB_PERSIST', '1') == '1'   # static meshes stay in the BVH between frames
    os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1):
        p = f"{out}/{f:04d}.png"
        if os.path.exists(p): continue
        sc.frame_set(f); xrb.render(p, samples=S, scale=SC, **kw)

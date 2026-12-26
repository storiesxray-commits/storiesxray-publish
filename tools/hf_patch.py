"""Re-render only some seconds of a finished HyperFrames film and put them back into hf_raw.mp4 (a full render of a 2-minute Short takes 40 min).
  python3 tools/hf_patch.py <id> 102.4-106.1 [57-60 ...]    then: python3 tools/hf_build.py <id> --skip-voice --reuse-render
Same composition, same clock: --start/--end of the renderer. Whole seconds of margin are not needed, whole frames are."""
import sys, os, subprocess, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); V = sys.argv[1]; O = f"{ROOT}/out/{V}"; HF = f"{O}/hf"; FPS = 60
raw = f"{O}/hf_raw.mp4"; R = [tuple(round(float(x) * FPS) for x in a.split("-")) for a in sys.argv[2:] if not a.startswith('--')]
N = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", raw]).decode().strip().strip(","))
subprocess.run([sys.executable, f"{ROOT}/tools/hf_build.py", V, "--skip-voice", "--stills", str(round(R[0][0] / FPS + .5, 2))], check=True)   # puts the new clips, page and timing into the project
import shutil
A = f"{HF}/assets"; SH = json.load(open(f"{O}/shots.json")); cheap = f"{O}/hf_cheap"; os.makedirs(cheap, exist_ok=True)
def light(a, b):
    """clips of the shots outside a..b become tiny copies: the renderer unpacks every clip of the film, even for one second"""
    H2 = f"{O}/hf_p"; shutil.rmtree(H2, ignore_errors=True); shutil.copytree(HF, H2, copy_function=os.link)
    for s in SH:
        f = f"{H2}/assets/{s['id']}.mp4"
        if os.path.exists(f) and (s["end"] < a / FPS - .3 or s["start"] > b / FPS + .3):
            c = f"{cheap}/{s['id']}.mp4"
            if not os.path.exists(c): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-vf", "scale=54:96", "-c:v", "libx264", "-crf", "40", "-preset", "ultrafast", "-an", c], check=True)
            os.remove(f); shutil.copy(c, f)
    return H2
parts, pos = [], 0
def cut(src, f0, n, name):   # one piece at a time: a single graph with every piece kept the whole film in memory
    q = f"{O}/part_{name}.mp4"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(f0 / FPS - .004, 0):.4f}", "-i", src, "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", "-r", str(FPS), q], check=True); parts.append(q)
for a, b in sorted(R):
    p = f"{O}/patch_{a}_{b}.mp4"
    if "--reuse" not in sys.argv: subprocess.run([f"{ROOT}/node_modules/.bin/hyperframes", "render", "-o", p, "--fps", str(FPS), "--crf", "10", "--start", str(a / FPS), "--end", str(b / FPS)], cwd=light(a, b), check=True)
    if a > pos: cut(raw, pos, a - pos, f"{pos}")
    cut(p, 0, b - a, f"{a}"); pos = b
if pos < N: cut(raw, pos, N - pos, f"{pos}")
open(f"{O}/parts.txt", "w").write("".join(f"file '{q}'\n" for q in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{O}/parts.txt", "-c", "copy", raw + ".new.mp4"], check=True)
M = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", raw + ".new.mp4"]).decode().strip().strip(","))
assert M == N, (M, N); [os.remove(q) for q in parts]; os.replace(raw + ".new.mp4", raw); print("patched", R, N, "frames")

"""Films the composition frame by frame in Chrome (same page HyperFrames opens) and pipes JPEGs to ffmpeg.
  film.py stills 1.0,2.5 [w]  -> out/lf002/stills/*.jpg + sheet.jpg      film.py seg a b out.mp4   -> frames [a,b) at 30 fps"""
import sys, os, base64, subprocess, asyncio
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f"{ROOT}/out/lf002"; HF = f"{OUT}/hf"
FPS = 30
def page(p, w=2560):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--force-color-profile=srgb"])
    pg = b.new_page(viewport={"width": 640, "height": 360}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(f"file://{HF}/index.html"); 
    if errs: sys.exit("PAGE ERROR " + errs[0])
    pg.evaluate(f"() => {{ K.size({w}, {w * 9 // 16}); return window.ready; }}"); return b, pg
def grab(pg, t, q=0.93): return base64.b64decode(pg.evaluate("([t,q]) => { seek(t); return document.getElementById('c').toDataURL('image/jpeg', q).slice(23); }", [t, q]))
if __name__ == "__main__":
    m = sys.argv[1]
    with sync_playwright() as p:
        if m == "stills":
            from PIL import Image, ImageDraw; import io, shutil
            w = int(sys.argv[3]) if len(sys.argv) > 3 else 960; ts = [float(x) for x in sys.argv[2].split(",")]; b, pg = page(p, w); d = f"{OUT}/stills"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); ims = []
            for t in ts: im = Image.open(io.BytesIO(grab(pg, t))); im.save(f"{d}/{t:08.2f}.jpg", quality=92); ims.append((t, im))
            n = int(sys.argv[4]) if len(sys.argv) > 4 else 3; cw = 1920 // n; ch = cw * 9 // 16
            sh = Image.new("RGB", (cw * n, ch * -(-len(ims) // n)));
            for i, (t, im) in enumerate(ims): c = im.resize((cw, ch)); ImageDraw.Draw(c).text((8, 6), f"{t:.1f}", fill="yellow"); sh.paste(c, (i % n * cw, i // n * ch))
            sh.save(f"{d}/sheet.jpg", quality=88); b.close()
        else:
            a, z, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; b, pg = page(p); tmp = o[:-4] + ".tmp.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-g", "60", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for f in range(a, z): ff.stdin.write(grab(pg, f / FPS))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, o); b.close(); print("done", o, flush=True)

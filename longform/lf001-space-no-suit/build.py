"""LF001 long-form build: chapter voices -> one narration + global timing -> HyperFrames project -> chunked 1440p render -> final mp4.
Chapters are videos/lf001-cNN (script.json + ElevenLabs take via Make XR-07, processed by tools/voice.py).
Usage:
  python longform/lf001-space-no-suit/build.py voice            # concat voice + timing.js
  python longform/lf001-space-no-suit/build.py assemble         # out/lf001/hf project (after lf_mix.py)
  python longform/lf001-space-no-suit/build.py stills 3.0,12.5  # snapshots
  python longform/lf001-space-no-suit/build.py render [a b]     # render chunks (60 s each) a..b, skip existing
  python longform/lf001-space-no-suit/build.py final            # concat chunks + mix -> out/lf001/lf001.mp4
"""
import json, os, sys, shutil, subprocess
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{ROOT}/out/lf001"; HF = f"{OUT}/hf"; os.makedirs(OUT, exist_ok=True)
N_CH = 9; LEAD = 0.15; CH_GAP = 1.8; OUTRO = 18.0; SR = 24000; CHUNK = 60.0
TITLES = ["COLD OPEN", "SECOND ZERO", "THE BOILING", "LIGHTS OUT", "THE 90-SECOND CLOCK", "THE SUIT THAT TRIED TO KILL HIM", "DROWNING IN SPACE", "THE ONLY THREE", "THE RULE"]
HFBIN = f"{ROOT}/node_modules/.bin/hyperframes"
env = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}

def voice():
    parts = [np.zeros(int(SR * LEAD), dtype=np.float32)]; t = LEAD; chs = []
    for c in range(1, N_CH + 1):
        if c > 1: parts.append(np.zeros(int(SR * CH_GAP), dtype=np.float32)); t += CH_GAP
        a, sr = sf.read(f"{ROOT}/out/lf001-c{c:02d}/voice.wav", dtype="float32"); assert sr == SR
        if a.ndim > 1: a = a.mean(axis=1)
        tm = json.load(open(f"{ROOT}/out/lf001-c{c:02d}/timing.json"))
        sents = [dict(i=s["i"], text=s["text"], start=round(s["start"] + t, 3), end=round(s["end"] + t, 3),
                      words=[dict(w=w["w"], s=round(w["s"] + t, 3), e=round(w["e"] + t, 3)) for w in s["words"]]) for s in tm["sentences"]]
        # chapter audio = the whole take (voice.py keeps the tail); next chapter starts after its last word + 0.9 s
        last = tm["sentences"][-1]["end"]; keep = int(SR * min(len(a) / SR, last + 0.9))
        parts.append(a[:keep]); chs.append(dict(c=c, title=TITLES[c - 1], start=round(t, 3), sentences=sents)); t += keep / SR
    narr_end = t; total = round(t + OUTRO, 3)
    parts.append(np.zeros(int(SR * OUTRO), dtype=np.float32))
    audio = np.concatenate(parts); sf.write(f"{OUT}/voice.wav", audio, SR)
    tm = dict(total=total, narration_end=round(narr_end, 3), chapters=chs)
    json.dump(tm, open(f"{OUT}/timing.json", "w"), indent=1)
    open(f"{HERE}/hyperframes/timing.js", "w").write("window.LF_TIMING=" + json.dumps(tm) + ";\n")
    print("voice.wav", round(total, 2), "s; narration ends", round(narr_end, 2))
    for ch in chs: print(f"  ch{ch['c']} {ch['start']:7.2f}  {ch['title']}")

def assemble():
    if os.path.exists(HF): shutil.rmtree(HF)
    os.makedirs(f"{HF}/assets/fonts")
    shutil.copy(f"{HERE}/hyperframes/index.html", f"{HF}/index.html")
    for f in os.listdir(f"{HERE}/hyperframes"):
        if f.endswith(".js"): shutil.copy(f"{HERE}/hyperframes/{f}", f"{HF}/assets/{f}")
    shutil.copy(f"{ROOT}/engine/hyperframes/lib.js", f"{HF}/assets/lib.js"); shutil.copy(f"{ROOT}/engine/hyperframes/grain.png", f"{HF}/assets/grain.png")
    shutil.copy(f"{ROOT}/engine/hyperframes/hyperframes.json", f"{HF}/hyperframes.json")
    shutil.copy(f"{ROOT}/node_modules/gsap/dist/gsap.min.js", f"{HF}/assets/gsap.min.js")
    for fnt in ("Anton-Regular.ttf", "IBMPlexMono-Bold.woff2"): shutil.copy(f"{ROOT}/assets/fonts/{fnt}", f"{HF}/assets/fonts/{fnt}")
    tm = json.load(open(f"{OUT}/timing.json"))
    html = open(f"{HF}/index.html").read().replace("__TOTAL__", f"{tm['total']:.3f}")
    open(f"{HF}/index.html", "w").write(html)
    json.dump({"id": "lf001", "name": "lf001"}, open(f"{HF}/meta.json", "w"))
    print("assembled", HF)

def run(*cmd, cwd=ROOT): print("$", " ".join(cmd)); subprocess.run(cmd, check=True, cwd=cwd, env=env)

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "voice": voice()
    elif m == "assemble": assemble()
    elif m == "stills":
        assemble(); d = f"{OUT}/stills"; shutil.rmtree(d, ignore_errors=True)
        run(HFBIN, "snapshot", "--at", sys.argv[2], "--no-end", "-o", d, cwd=HF)
    elif m == "render":
        tm = json.load(open(f"{OUT}/timing.json")); n = int(np.ceil(tm["total"] / CHUNK))
        a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else n - 1
        os.makedirs(f"{OUT}/chunks", exist_ok=True)
        for i in range(a, min(b, n - 1) + 1):
            o = f"{OUT}/chunks/c{i:03d}.mp4"
            if os.path.exists(o): continue
            s, e = i * CHUNK, min(tm["total"], (i + 1) * CHUNK)
            run(HFBIN, "render", "-o", o + ".tmp.mp4", "--start", f"{s:.3f}", "--end", f"{e:.3f}", "--crf", "14", "--quiet", cwd=HF)
            os.replace(o + ".tmp.mp4", o); print("chunk", i, "done", flush=True)
    elif m == "final":
        tm = json.load(open(f"{OUT}/timing.json")); n = int(np.ceil(tm["total"] / CHUNK))
        with open(f"{OUT}/chunks/list.txt", "w") as f:
            for i in range(n): f.write(f"file 'c{i:03d}.mp4'\n")
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/chunks/list.txt", "-an", "-c", "copy", f"{OUT}/video_raw.mp4")
        run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/video_raw.mp4", "-i", f"{OUT}/mix.wav", "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-tune", "animation", "-maxrate", "24M", "-bufsize", "48M", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60",
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{OUT}/lf001.mp4")
        print("final", f"{OUT}/lf001.mp4")

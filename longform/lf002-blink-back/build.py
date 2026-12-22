"""LF002 build. Parts are videos/lf002-cNN (two voices, ElevenLabs through Make XR-07, sliced by tools/voice.py).
  voice      join the six parts -> out/lf002/voice.wav + timing.json + hyperframes/timing.js
  assemble   out/lf002/hf (page + scenes + fonts)
Then: mix.py (sound), film.py (picture), package.py (metadata, chapters, .srt)."""
import json, os, sys, shutil
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{ROOT}/out/lf002"; HF = f"{OUT}/hf"
SR = 24000; LEAD = 0.25; TAIL = 4.6; GAP = 2.55
def voice():
    parts = [np.zeros(int(SR * LEAD), np.float32)]; t = LEAD; chs = []
    for c in range(1, 7):
        a, sr = sf.read(f"{ROOT}/out/lf002-c{c:02d}/voice.wav", dtype="float32"); a = a.mean(axis=1) if a.ndim > 1 else a; tm = json.load(open(f"{ROOT}/out/lf002-c{c:02d}/timing.json"))
        chs.append(dict(c=c, start=round(t, 3), sentences=[dict(i=s["i"], text=s["text"], start=round(s["start"] + t, 3), end=round(s["end"] + t, 3), words=[dict(w=w["w"], s=round(w["s"] + t, 3), e=round(w["e"] + t, 3)) for w in s["words"]]) for s in tm["sentences"]]))
        keep = min(len(a), int(SR * (tm["sentences"][-1]["end"] + 0.35))); seg = a[:keep].copy(); seg[-1200:] *= np.linspace(1, 0, 1200); parts.append(seg); t += keep / SR
        g = GAP if c < 6 else TAIL; parts.append(np.zeros(int(SR * g), np.float32)); t += int(SR * g) / SR
    au = np.concatenate(parts); sf.write(f"{OUT}/voice.wav", au, SR); tm = dict(total=round(len(au) / SR, 3), chapters=chs); json.dump(tm, open(f"{OUT}/timing.json", "w")); open(f"{HERE}/hyperframes/timing.js", "w").write("window.LF_TIMING=" + json.dumps(tm) + ";\n"); print("total", tm["total"])
def assemble():
    os.makedirs(f"{HF}/assets/fonts", exist_ok=True)
    for f in os.listdir(f"{HERE}/hyperframes"):
        if f.endswith(".js"): shutil.copy(f"{HERE}/hyperframes/{f}", f"{HF}/assets/{f}")
    shutil.copy(f"{ROOT}/node_modules/gsap/dist/gsap.min.js", f"{HF}/assets/"); shutil.copy(f"{ROOT}/engine/hyperframes/hyperframes.json", HF)
    for f in ("SpaceGrotesk-700.ttf", "SpaceGrotesk-500.ttf", "Anton-Regular.ttf"): shutil.copy(f"{ROOT}/assets/fonts/{f}", f"{HF}/assets/fonts/{f}")
    json.dump({"id": "lf002", "name": "lf002"}, open(f"{HF}/meta.json", "w")); tm = json.load(open(f"{OUT}/timing.json")); open(f"{HF}/index.html", "w").write(open(f"{HERE}/hyperframes/index.html").read().replace("__TOTAL__", str(tm["total"])))
if __name__ == "__main__": {"voice": voice, "assemble": assemble}[sys.argv[1]]()

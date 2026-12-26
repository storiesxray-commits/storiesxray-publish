"""Builds a finished Short with the HyperFrames engine (owner 22/11/2026: half the videos in this engine, half in "cartoon").
videos/<id>/ holds script.json, meta.json ("render_style": "hyperframes"), sound.py and hyperframes/:
  hyperframes/index.html  the composition (HTML + SVG + GSAP; see engine/hyperframes/README.md)
  hyperframes/shots.json  [{"id": "s1", "start": 0.0}, ...]  scene cuts in seconds (for mix.py, captions and qa.py)
Steps: 1 narration (voice.py)  2 shots  3 sound mix (mix.py)  4 assemble out/<id>/hf/  5 render (npx hyperframes render)
       6 encode for YouTube (QUALITY 2.0, 14/12/2026: 60 fps, x264 slow CRF 16, peak 12 Mbps, file < 85 MB for Make's 100 MB limit, no B-frames (A/V start aligned without edit list), closed GOP of half a second, BT.709, AAC 48 kHz, faststart; a -3 dB limiter so AAC overshoot never breaks the -0.9 dBTP gate)  7 thumbnail  8 review sheet  9 publish package
Usage: python tools/hf_build.py <id> [--no-publish] [--skip-voice] [--reuse-render] [--stills 0.2,3.5,...]  (stills: only snapshots, no render)
       python tools/hf_build.py <id> clean <T>   -> out/<id>/frames/c_<T>.jpg (no subtitles/titles, for tools/thumbnail.py)
Render time: ~6-7 s of wall clock per second of video (software GL), a 30 s Short ~3.5 min."""
import argparse, json, os, re, shutil, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("vid"); ap.add_argument("mode", nargs="?", default="build"); ap.add_argument("t", nargs="?")
ap.add_argument("--no-publish", action="store_true"); ap.add_argument("--skip-voice", action="store_true"); ap.add_argument("--stills", default=""); ap.add_argument("--reuse-render", action="store_true")
ap.add_argument("--fps", type=int, default=60); ap.add_argument("--no-blur", action="store_true")
a = ap.parse_args()
VID, OUT, PY = a.vid, f"{ROOT}/out/{a.vid}", sys.executable
V = f"{ROOT}/videos/{VID}"; HF = f"{OUT}/hf"; ENG = f"{ROOT}/engine/hyperframes"
HFBIN = os.environ.get("HF_BIN") or f"{ROOT}/node_modules/.bin/hyperframes"   # HF_BIN = try a newer version without touching the shared one
env = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}
def run(*cmd, **kw): print("$", " ".join(cmd)); subprocess.run(cmd, check=True, cwd=kw.pop("cwd", ROOT), env=env, **kw)

def assemble(dst, clean=False):
    if os.path.exists(dst): shutil.rmtree(dst)
    os.makedirs(f"{dst}/assets/fonts")
    html = open(f"{V}/hyperframes/index.html", encoding="utf-8").read()
    # QUALITY 2.0 (owner 14/12/2026): real motion blur on fast movers, 180-degree shutter (film look). A composition
    # can opt out per subtree with data-motion-blur="off" or set its own attributes on #root.
    if not a.no_blur and 'id="root"' in html and "data-motion-blur=" not in html.split('id="root"', 1)[1].split(">", 1)[0]:
        html = html.replace('id="root"', 'id="root" data-motion-blur="on" data-motion-blur-shutter="180" data-motion-blur-events="on"', 1)
    st = None if clean or not os.path.exists(f"{OUT}/sting.json") else json.load(open(f"{OUT}/sting.json"))
    s3d = st and st.get("blender") and f"{ROOT}/engine/blender/sting/sting_{st['blender']}.mp4"
    C3 = f"{ROOT}/engine/sting3/sting_C.webm"                     # v3, transparent (owner 24/12/2026: readable, and OVER the real shot that is already playing); wins over A in every new build
    if st and os.path.exists(C3): s3d = C3; st["blender"] = "C"
    if s3d: html = html.replace("<head>", "<head><script>window.XR_STING=" + json.dumps({"at": st["at"], "dur": st["dur"]}) + ";</script>", 1)   # captions2: the name is not repeated over the logo
    if s3d and os.path.exists(s3d):   # Blender brand sting (owner 22/12/2026): a rendered clip, full frame, under the subtitles
        rate = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", s3d], capture_output=True, text=True).stdout) / float(st["dur"])
        vid = (f'<video id="xrsting3d" class="clip" src="assets/sting3d{os.path.splitext(s3d)[1]}" muted playsinline data-start="{st["at"]}" data-duration="{st["dur"]}" '
               f'data-playback-rate="{rate:.4f}" data-track-index="9" style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:31"></video>')
        head, tail = html.split('id="root"', 1); tag_end = tail.index(">") + 1
        if s3d == C3:   # the shot underneath stays alive: it only goes out of focus and a little darker while the name is on (eased, never a flash)
            vid = '<div id="xrstingbg" style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:30;opacity:0;background:rgba(4,12,16,.40);backdrop-filter:blur(9px)"></div>' + vid
            t0, d0 = float(st["at"]), float(st["dur"])
            js = (f'<script>(()=>{{const go=()=>{{const T=window.__timelines&&window.__timelines["main"];if(!T)return;T.fromTo("#xrstingbg",{{opacity:0}},{{opacity:1,duration:{d0*.12:.3f},ease:"sine.inOut"}},{t0:.3f});'
                  f'T.to("#xrstingbg",{{opacity:0,duration:{d0*.08:.3f},ease:"sine.inOut"}},{t0+d0*.92:.3f});}};go();}})();</script>')
            tail = tail.replace("</body>", js + "\n</body>", 1) if "</body>" in tail else tail + js
        html = head + 'id="root"' + tail[:tag_end] + vid + tail[tag_end:]
        st = None
    elif s3d: print("WARNING: Blender sting", s3d, "missing: falling back to the SVG sting")
    if st:   # brand sting (owner 18/12/2026), drawn above the scenes and below the subtitles (#subs z-index 32)
        inj = ('<style>@font-face{font-family:"XRSG";src:url("assets/fonts/SpaceGrotesk-700.ttf");font-weight:700}'
               '@font-face{font-family:"XRAN";src:url("assets/fonts/Anton-Regular.ttf")}#xrsting{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:31;pointer-events:none;visibility:hidden}</style>'
               f'<script src="assets/sting.js"></script><script>XR.sting({json.dumps(st)});</script>')
        html = html.replace("</body>", inj + "\n</body>", 1) if "</body>" in html else html + inj
    open(f"{dst}/index.html", "w", encoding="utf-8").write(html)
    for extra in os.listdir(f"{V}/hyperframes"):
        if extra not in ("index.html", "shots.json"):
            s = f"{V}/hyperframes/{extra}"
            (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, f"{dst}/assets/{extra}")
    shutil.copy(f"{ENG}/lib.js", f"{dst}/assets/lib.js"); shutil.copy(f"{ENG}/sting.js", f"{dst}/assets/sting.js"); shutil.copy(f"{ENG}/grain.png", f"{dst}/assets/grain.png")
    shutil.copy(f"{ENG}/hyperframes.json", f"{dst}/hyperframes.json")
    if s3d and os.path.exists(s3d): shutil.copy(s3d, f"{dst}/assets/sting3d{os.path.splitext(s3d)[1]}")
    shutil.copy(f"{ROOT}/node_modules/gsap/dist/gsap.min.js", f"{dst}/assets/gsap.min.js")
    shutil.copy(f"{ROOT}/assets/fonts/Anton-Regular.ttf", f"{dst}/assets/fonts/Anton-Regular.ttf")
    # Brand Bible (4/12/2026): X-01 3D character + brand typography
    shutil.copy(f"{ROOT}/engine/x01/x01.bundle.js", f"{dst}/assets/x01.bundle.js")
    for fnt in ("SpaceGrotesk-500.ttf", "SpaceGrotesk-700.ttf"): shutil.copy(f"{ROOT}/assets/fonts/{fnt}", f"{dst}/assets/fonts/{fnt}")
    # THE MIRROR series (23/11/2026): "hijacked signal" overlay + its mono fonts. Unused by regular Shorts.
    shutil.copy(f"{ENG}/mirror.js", f"{dst}/assets/mirror.js")
    for fnt in ("VT323-Regular.woff2", "IBMPlexMono-Bold.woff2"): shutil.copy(f"{ROOT}/assets/fonts/{fnt}", f"{dst}/assets/fonts/{fnt}")
    tm = json.load(open(f"{OUT}/timing.json")); shots = json.load(open(f"{OUT}/shots.json"))
    words = {s["i"]: [round(w["s"], 3) for w in s["words"]] for s in tm["sentences"]}
    with open(f"{dst}/assets/timing.js", "w") as f:
        f.write("window.TIMING_FULL=" + json.dumps(tm) + ";\nwindow.TIMING=" + json.dumps(words) + ";\nwindow.SHOTS=" + json.dumps(shots) + ";\n")
        if clean: f.write("window.XR_CLEAN=true;document.documentElement.classList.add('clean');\n")
    if os.path.exists(f"{OUT}/mix.wav"): shutil.copy(f"{OUT}/mix.wav", f"{dst}/assets/mix.wav")
    json.dump({"id": VID, "name": VID}, open(f"{dst}/meta.json", "w"))

def sting_plan():
    """Brand sting (owner 18/12/2026): the channel X, super animated, ~1.8 s right before the payoff.
    meta.json "brand_sting": false (off) | {"at": s, "dur": 1.8, "entry": 0-2, "exit": 0-1}. If a script line names the channel
    ("This is Stories X-Ray..."), the sting rides that line. Without "at" it is placed so the
    X leaves exactly as the payoff line starts (the sentence where xr3.json's macroloop closes). Never before 5.5 s
    (SYSTEM_3 §3: no logo on the first frame / intro). Entry and exit variants come from the id so it never looks stamped.
    Writes out/<id>/sting.json (mix.py adds its whoosh/impact/scan/blip) or removes it."""
    f = f"{OUT}/sting.json"
    if os.path.exists(f): os.remove(f)
    meta = json.load(open(f"{V}/meta.json")); cfg = meta.get("brand_sting", {})
    if cfg is False: return None
    cfg = dict(cfg) if isinstance(cfg, dict) else {}
    tm = json.load(open(f"{OUT}/timing.json")); D = float(cfg.get("dur", 1.8))
    # brand line (owner 18/12/2026: "this is Stories X-Ray, donde explicamos todo"): when the script says the channel
    # name, the sting rides that line (starts just before it, the X leaves as it ends, right before the payoff)
    brand = [s_ for s_ in tm["sentences"] if s_.get("words") and re.search(r"stories\W*x\W*ray", s_.get("text", ""), re.I)]
    if brand and "at" not in cfg:
        b0, b1 = brand[-1]["words"][0]["s"], brand[-1]["words"][-1]["e"]
        floor = max(8.0, 0.25 * tm["total"])                       # owner 18/12: never in the opening seconds
        if b0 < floor: sys.exit(f"brand line starts at {b0:.1f}s: too early (minimum {floor:.1f}s = max(8 s, 25 % of the video)). Move it to the middle or right before a key reveal.")
        D = float(cfg.get("dur", max(1.8, round(b1 - b0 + 0.55, 2))))
        cfg["at"] = round(b0 - 0.2, 3)
    if "at" not in cfg:
        try: x3 = json.load(open(f"{V}/xr3.json"))
        except FileNotFoundError: return None                     # videos before System 3.0: no sting unless asked
        close = next((l.get("close_s") for l in x3.get("loops", []) if l.get("type") == "macro"), None)
        if not isinstance(close, (int, float)): return None
        sents = [(s_["words"][0]["s"], s_["words"][-1]["e"]) for s_ in tm["sentences"] if s_.get("words")]
        starts = [a_ for a_, b_ in sents if a_ <= close + 0.05]
        if not starts: return None
        cfg["at"] = round(max(starts) - D + 0.12, 3)                # X exits as the payoff line begins
    h = sum(ord(c) * (i + 7) for i, c in enumerate(VID))
    cfg.setdefault("entry", h % 3); cfg.setdefault("exit", (h // 3) % 2)
    cfg.update(at=round(max(8.0, 0.25 * tm["total"], float(cfg["at"])), 3), dur=D)
    if cfg["at"] + D > tm["total"]: return None
    json.dump(cfg, open(f, "w"), indent=1); print("brand sting:", cfg); return cfg

def shots_file():
    sh = json.load(open(f"{V}/hyperframes/shots.json")); tm = json.load(open(f"{OUT}/timing.json"))
    end = round(tm["total"] + 0.12, 3)
    out = [{"id": s["id"], "start": s["start"], "end": sh[i + 1]["start"] if i + 1 < len(sh) else end} for i, s in enumerate(sh)]
    json.dump(out, open(f"{OUT}/shots.json", "w"), indent=1)

if not os.path.exists(HFBIN): sys.exit("HyperFrames is not installed: run `npm install` (package.json pins hyperframes and gsap)")
os.makedirs(OUT, exist_ok=True)
if a.mode == "clean":
    T = float(a.t); dst = f"{OUT}/hf_clean"
    if not os.path.exists(f"{dst}/index.html"): assemble(dst, clean=True)
    os.makedirs(f"{OUT}/frames", exist_ok=True)
    run(HFBIN, "snapshot", "--at", f"{T}", "--no-end", "-o", f"{OUT}/frames/_snap", cwd=dst)
    png = [p for p in os.listdir(f"{OUT}/frames/_snap") if p.endswith(".png")][0]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/frames/_snap/{png}", "-q:v", "2", f"{OUT}/frames/c_{T:06.2f}.jpg"], check=True)
    shutil.rmtree(f"{OUT}/frames/_snap"); print("clean frame", f"{OUT}/frames/c_{T:06.2f}.jpg"); sys.exit(0)

t0 = time.time()
if not a.skip_voice: run(PY, "tools/voice.py", VID)
shots_file()
sting_plan()
run(PY, "tools/mix.py", VID)
assemble(HF)
run(HFBIN, "lint", cwd=HF)
if a.stills:
    run(HFBIN, "snapshot", "--at", a.stills, "--no-end", "-o", f"{OUT}/stills", cwd=HF); print("stills in", f"{OUT}/stills"); sys.exit(0)
raw = f"{OUT}/hf_raw.mp4"
# QUALITY 2.0 (owner 14/12/2026): 60 fps, near-lossless intermediate (CRF 10) so the only real compression is the final one
if not (a.reuse_render and os.path.exists(raw)): run(HFBIN, "render", "-o", raw, "--fps", str(a.fps), "--crf", "10", cwd=HF)
final = f"{OUT}/{VID}.mp4"
if not (a.reuse_render and os.path.exists(final) and os.path.getmtime(final) > os.path.getmtime(raw)): run("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", f"{OUT}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-crf", "16", "-maxrate", "12M", "-bufsize", "24M", "-bf", "0", "-g", str(a.fps // 2), "-flags", "+cgop",
    "-x264-params", "aq-mode=3:deblock=-1,-1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(a.fps),
    "-af", "alimiter=limit=0.7:attack=1:release=60:level=false", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "-use_editlist", "0", final)
# Make Core plan: 100 MB per file (fslimit). Hard guard at 90 MB (qa.py stops above that): re-encode at the bitrate that fits (2-minute Shorts need the room to stay above 6 Mbps).
CAP = 89.5e6 if json.load(open(f"{OUT}/timing.json"))["total"] < 116 else 94e6   # over 116 s, 89.5 MB cannot hold 6 Mbps; Make and GitHub stop at 100 MB
if os.path.getsize(final) > CAP:
    d_ = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final]).decode())
    kb = int((CAP - .3e6) * 8 / d_ / 1000) - 140
    tmp = final + ".fit.mp4"   # two passes from the near-lossless render, never from the already compressed file
    enc = ["-map", "0:v", "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-b:v", f"{kb}k", "-maxrate", "12M", "-bufsize", "24M", "-bf", "0", "-g", str(a.fps // 2), "-flags", "+cgop",
           "-x264-params", "aq-mode=3:deblock=-1,-1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(a.fps), "-passlogfile", f"{OUT}/x264pass"]
    run("ffmpeg", "-y", "-loglevel", "error", "-i", raw, *enc, "-t", str(d_), "-pass", "1", "-an", "-f", "null", "/dev/null")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", final, *enc, "-map", "1:a", "-c:a", "copy", "-pass", "2", "-t", str(d_), "-movflags", "+faststart", "-use_editlist", "0", tmp)
    os.replace(tmp, final)
shutil.rmtree(f"{OUT}/hf_clean", ignore_errors=True)
[os.remove(f"{OUT}/frames/{f}") for f in (os.listdir(f"{OUT}/frames") if os.path.isdir(f"{OUT}/frames") else []) if f.startswith("c_")]   # xr073: an old clean frame gave a new film the old thumbnail
meta = json.load(open(f"{V}/meta.json"))
if meta.get("thumbnail"): run(PY, "tools/thumbnail.py", VID)
else: run("ffmpeg", "-y", "-loglevel", "error", "-ss", str(meta.get("thumb_time", 1.0)), "-i", final, "-frames:v", "1", "-q:v", "2", f"{OUT}/thumb.jpg")
run(PY, "tools/review.py", VID)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final]).decode())
print(f"\nDONE {final}  {dur:.1f}s  ({time.time() - t0:.0f}s)")
if not a.no_publish:
    P = f"{ROOT}/publish/{VID}"; os.makedirs(P, exist_ok=True)
    shutil.copy(final, f"{P}/video.mp4"); shutil.copy(f"{OUT}/thumb.jpg", f"{P}/thumb.jpg")
    pub = {k: meta[k] for k in meta if k not in ("thumb_time", "notes")}
    pub.update(id=VID, duration_s=round(dur, 2), status=meta.get("status", "needs_approval"))
    json.dump(pub, open(f"{P}/metadata.json", "w"), indent=2, ensure_ascii=False)
    print("publish package:", P, "-> qa.py, handoff.py, then commit and push")

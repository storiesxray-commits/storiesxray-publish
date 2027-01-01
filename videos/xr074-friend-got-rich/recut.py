"""xr074 v3 (1/1/2027, owner: first 5 s understood + real retention targets): 96 s -> 39 s, one idea only.
Cuts the finished 96 s film on its own shot changes, with the recorded voice moved by the same list (speed untouched), then a NEW mix.
Needs the 96 s master: git show 4d5046b:publish/xr074-friend-got-rich/video.mp4 > /home/claude/w/m/master96.mp4
Before: voice.py on script_full.json + tighten.py -> /tmp/w/voice_full.wav, timing_full.json
SEG = (from, to) in master seconds, in the new order. "Because..." now comes AFTER the experiment: the answer is not given away at 0:13."""
import json, os, subprocess, sys, numpy as np, soundfile as sf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); V = "xr074-friend-got-rich"; O = f"{ROOT}/out/{V}"; W = "/home/claude/w/m"
FPS = 60; q = lambda t: round(t * FPS) / FPS
SEG = [(0, 2.36), (8.84, 10.72), (11.56, 12.72), (18.63, 26.85), (26.98, 29.6), (29.8, 42.17), (13.11, 18.3), (91.06, 95.95)]
MELT = .0667   # dissolve into the last shot: same framing, so the two levels flow back instead of jumping
SEG = [(q(a), q(b)) for a, b in SEG]
def remap(t):
    o = 0
    for a, b in SEG:
        if a - 1e-3 <= t < b - 1e-3: return o + t - a, o + b - a
        o += b - a
    return None
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True)
    x, sr = sf.read(f"{W}/voice_full.wav"); f = int(.006 * sr); r = np.linspace(0, 1, f); P = []
    for a, b in SEG:
        n = round((b - a) * sr); p = x[int(a * sr):int(a * sr) + n].copy(); p = np.pad(p, (0, n - len(p))); p[:f] *= r; p[-f:] *= r[::-1]; P.append(p)
    y = np.concatenate(P); tail = .12; y = y[:len(y) - int(tail * sr)]; sf.write(f"{O}/voice.wav", y, sr)
    full = json.load(open(f"{W}/timing_full.json")); S = []
    for s in full["sentences"]:
        ws = [dict(w, s=round(remap(w["s"])[0], 3), e=round(remap(w["s"])[0] + w["e"] - w["s"], 3)) for w in s["words"] if remap(w["s"])]
        if ws:
            s = dict(s, words=ws, text=" ".join(w["w"] for w in ws))
            for k in ("s", "start"):
                if isinstance(s.get(k), (int, float)): s[k] = ws[0]["s"]
            for k in ("e", "end"):
                if isinstance(s.get(k), (int, float)): s[k] = ws[-1]["e"]
            S.append(s)
    S.sort(key=lambda s: s["words"][0]["s"])
    for i, s in enumerate(S): s["i"] = i + 1
    seams = []; o = 0
    for a, b in SEG[:-1]: o += b - a; seams.append(round(o, 3))
    lv = lambda t: -99 if t * sr >= len(x) - 99 else 20 * np.log10(np.sqrt(np.mean(x[max(0, int((t - .01) * sr)):int((t + .01) * sr)] ** 2)) + 1e-9)
    print("voice level at every cut BEFORE the fades (dB):", [(a, round(lv(a)), b, round(lv(b))) for a, b in SEG])
    full.update(seams=seams, sentences=S, total=round(len(y) / sr, 3)); json.dump(full, open(f"{O}/timing.json", "w"), indent=1)
    sh = json.load(open(f"{ROOT}/videos/{V}/hyperframes/shots.json")); N = []
    st = [(s["id"], s["start"], sh[k + 1]["start"] if k + 1 < len(sh) else 96.352) for k, s in enumerate(sh)]; o = 0
    for a, b in SEG:
        for i, c, d in st:
            u, w = max(a, c), min(b, d)
            if w - u > .05: N.append({"id": i if i not in [n["id"] for n in N] else i + "_b", "start": round(o + u - a, 3), "end": round(o + w - a, 3)})
        o += b - a
    N.sort(key=lambda s: s["start"]); json.dump(N, open(f"{O}/shots.json", "w"), indent=1)
    if os.path.exists(f"{O}/sting.json"): os.remove(f"{O}/sting.json")   # no logo in this cut: both blind viewers would leave there (meta brand_sting false)
    subprocess.run([sys.executable, "tools/mix.py", V], cwd=ROOT, check=True)
    k = len(SEG) - 1; off = sum(b - a for a, b in SEG[:k]); L = [(a, b + (MELT if i == k - 1 else 0)) for i, (a, b) in enumerate(SEG)]
    fc = "".join(f"[0:v]trim=start_frame={round(a*FPS)}:end_frame={round(b*FPS)},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(L)) + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1,fps=60,settb=1/60[h];[v{k}]fps=60,settb=1/60[z];[h][z]xfade=transition=fade:duration={MELT}:offset={off}[v]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{W}/master96.mp4", "-i", f"{O}/mix.wav", "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-crf", "15", "-maxrate", "13M", "-bufsize", "26M", "-bf", "0", "-g", "30", "-flags", "+cgop",
        "-x264-params", "aq-mode=3:deblock=-1,-1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", "60", "-af", "aresample=192000,alimiter=limit=0.66:attack=1:release=60:level=false,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "-use_editlist", "0", f"{O}/{V}.mp4"], check=True)
    print(full["total"], os.path.getsize(f"{O}/{V}.mp4") / 1e6, "MB"); print([(s["id"], s["start"]) for s in N])
    for s in S: print(s["i"], s["words"][0]["s"], s["words"][-1]["e"], s["text"])

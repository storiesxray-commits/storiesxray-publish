"""Shortens a FINISHED film on its own cuts, without touching the speed of the voice (owner 1/1/2027: virality first; the first 5 s understood).
  python3 tools/recut.py <id> <master.mp4>    master = the finished long film (keep it: git show <commit>:publish/<id>/video.mp4)
Needs out/<id>/voice.wav + timing.json of the LONG film (voice.py on script_full.json, and tighten.py if it has one).
videos/<id>/cut.json = {"seg": [[from, to], ...] in master seconds, in the new order, "melt": {"<index>": .3} optional dissolve INTO that segment,
                        "music": {"resolve": s, "dip": s, ...} in NEW seconds, "master": commit}
Picture, burned captions, voice and effects move together; music is composed again for the new length (mix.py). Cut only where the voice is silent and no whip pan is running."""
import json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); FPS = 60
def segs(c): return [(round(a * FPS) / FPS, round(b * FPS) / FPS) for a, b in c["seg"]]
def remap(S, t):
    """master second -> (new second, new second where its segment ends), or None when that moment is gone"""
    o = 0
    for a, b in S:
        if a - 1e-3 <= t < b - 1e-3: return o + max(0, t - a), o + b - a
        o += b - a
    return None
def main(v, master):
    import numpy as np, soundfile as sf
    O, V = f"{ROOT}/out/{v}", f"{ROOT}/videos/{v}"; C = json.load(open(f"{V}/cut.json")); S = segs(C); melt = {int(k): float(x) for k, x in (C.get("melt") or {}).items()}
    for f in ("voice.wav", "timing.json"):   # the long originals are kept aside once
        if not os.path.exists(f"{O}/full_{f}"): os.replace(f"{O}/{f}", f"{O}/full_{f}")
    x, sr = sf.read(f"{O}/full_voice.wav"); x = x if x.ndim == 1 else x.mean(1); f = int(.006 * sr); r = np.linspace(0, 1, f); P = []
    lv = lambda t: -99 if t * sr >= len(x) - 99 else float(20 * np.log10(np.sqrt(np.mean(x[max(0, int((t - .01) * sr)):int((t + .01) * sr)] ** 2)) + 1e-9))
    for i, (a, b) in enumerate(S):
        for t in (a, b):
            if lv(t) > -38: print(f"WARNING: the voice is sounding at {t:.2f} ({lv(t):.0f} dB): move that cut")
        n = round((b - a) * sr); p = x[int(a * sr):int(a * sr) + n].copy(); p = np.pad(p, (0, n - len(p))); p[:f] *= r; p[-f:] *= r[::-1]; P.append(p)
    y = np.concatenate(P); y = y[:len(y) - int(.12 * sr)]; sf.write(f"{O}/voice.wav", y, sr)
    T = json.load(open(f"{O}/full_timing.json")); N = []
    for s in T["sentences"]:
        W = [(w, remap(S, w["s"])) for w in s["words"]]; W = [dict(w, s=round(m[0], 3), e=round(min(m[0] + w["e"] - w["s"], m[1]), 3)) for w, m in W if m]
        if W:
            s = dict(s, words=W, text=" ".join(w["w"] for w in W)); s.update({k: W[0]["s"] for k in ("s", "start") if isinstance(s.get(k), (int, float))}); s.update({k: W[-1]["e"] for k in ("e", "end") if isinstance(s.get(k), (int, float))}); N.append(s)
    N.sort(key=lambda s: s["words"][0]["s"]); [s.update(i=i + 1) for i, s in enumerate(N)]; o = 0; seams = []
    for a, b in S[:-1]: o += b - a; seams.append(round(o, 3))
    T.update(sentences=N, seams=seams, total=round(len(y) / sr, 3)); json.dump(T, open(f"{O}/timing.json", "w"), indent=1)
    sh = json.load(open(f"{V}/hyperframes/shots.json")); end = S and max(b for _, b in S); L = [(s["id"], s["start"], sh[k + 1]["start"] if k + 1 < len(sh) else max(end, s["start"] + 1)) for k, s in enumerate(sh)]; Q = []; o = 0
    for a, b in S:
        for i, c, d in L:
            u, w = max(a, c), min(b, d)
            if w - u > .05: Q.append({"id": i if i not in [q["id"] for q in Q] else i + "_b", "start": round(o + u - a, 3), "end": round(o + w - a, 3)})
        o += b - a
    json.dump(Q, open(f"{O}/shots.json", "w"), indent=1)
    st = (json.load(open(f"{V}/meta.json")).get("brand_sting") or {}); m = remap(S, st["at"]) if isinstance(st, dict) and "at" in st else None
    if m: json.dump({"at": round(m[0], 3), "dur": st["dur"], "blender": "C"}, open(f"{O}/sting.json", "w"))
    elif os.path.exists(f"{O}/sting.json"): os.remove(f"{O}/sting.json")
    subprocess.run([sys.executable, "tools/mix.py", v], cwd=ROOT, check=True, stdout=open(f"{O}/mix.log", "w"))
    fc, last, off = "", None, 0
    for i, (a, b) in enumerate(S):
        x2 = melt.get(i + 1, 0); fc += f"[0:v]trim=start_frame={round(a * FPS)}:end_frame={round((b + x2) * FPS)},setpts=PTS-STARTPTS,fps=60,settb=1/60[v{i}];"
        if last is None: last = f"v{i}"
        elif i in melt: fc += f"[{last}][v{i}]xfade=transition=fade:duration={melt[i]}:offset={off:.5f},fps=60,settb=1/60[h{i}];"; last = f"h{i}"
        else: fc += f"[{last}][v{i}]concat=n=2:v=1,fps=60,settb=1/60[h{i}];"; last = f"h{i}"
        off += b - a
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", master, "-i", f"{O}/mix.wav", "-filter_complex", fc.rstrip(";"), "-map", f"[{last}]", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-crf", "15", "-maxrate", f"{min(12000, int(91.5e6 * 8 / 1000 / (len(y) / sr) - 130))}k", "-bufsize", "24M", "-bf", "0", "-g", "30", "-flags", "+cgop",
        "-x264-params", "aq-mode=3:deblock=-1,-1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", "60", "-af", "alimiter=limit=0.7:attack=1:release=60:level=false", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "-use_editlist", "0", f"{O}/{v}.mp4"], check=True)
    print(f"{T['total']} s, {os.path.getsize(f'{O}/{v}.mp4') / 1e6:.1f} MB")
    for s in N: print(s["i"], s["words"][0]["s"], s["words"][-1]["e"], s["text"])
if __name__ == "__main__": main(*sys.argv[1:3])

"""Rendered-frame auditor (owner 22/12/2026, protocolo maestro §26): inspects the real pixels of a rendered clip or video.

  python3 tools/frame_audit.py <png folder | mp4> [--cuts 3.2,7.9] [--json out.json]

Checks (exit 2 when a gate fails); a hard cut (frame diff spike) resets the per-shot checks so cuts are not false alarms:
  missing_frames   gaps in a numbered PNG sequence
  black_frame      mean luma < 2 % (not at an intended cut)
  frozen           >= 3 identical consecutive frames inside an animated clip (a stall)
  flicker          luma jumping up and down frame to frame (>= 3 alternations of > 2.5 %) inside one shot
  exposure_jump    > 12 % luma change between two frames of the same shot without a cut
  soft_frame       a frame much blurrier (Laplacian variance < 45 %) than its neighbours: a focus or denoise glitch
"""
import sys, os, re, json, glob, subprocess, argparse
import numpy as np

def load(src, w=270, h=480):
    if os.path.isdir(src):
        fs = sorted(glob.glob(f"{src}/*.png")); nums = [int(re.findall(r"(\d+)", os.path.basename(f))[0]) for f in fs if re.findall(r"(\d+)", os.path.basename(f)) and "_5" not in f]
        miss = sorted(set(range(min(nums), max(nums) + 1)) - set(nums)) if nums else []
        fs = [f for f in fs if "_5" not in f]
        from PIL import Image
        fr = np.stack([np.asarray(Image.open(f).convert("L").resize((w, h))) for f in fs]).astype(np.float32); return fr, miss, 30.0
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip() or "30")
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w), [], float(fps)      # stays 8-bit: videos of 80 s and more filled the memory as floats

def lap(x):
    return float(np.var(x[1:-1, 1:-1] * 4 - x[:-2, 1:-1] - x[2:, 1:-1] - x[1:-1, :-2] - x[1:-1, 2:]))

def audit(src, cuts=(), windows=()):
    """windows: planned transitions [(start_s, end_s)] (declared dissolves, the brand sting clip): exposure and sharpness checks skip them (a logo that fades out changes both)."""
    fr, miss, fps = load(src); n = len(fr); fails = []
    if miss: fails.append(f"missing_frames: {miss[:10]}{'…' if len(miss) > 10 else ''}")
    fr32 = lambda i: fr[i].astype(np.float32); p99 = np.array([np.percentile(f, 99) for f in fr]) / 255   # a real black frame has no bright content at all
    lum = np.array([fr32(i).mean() for i in range(n)]) / 255; d = np.array([np.abs(fr32(i + 1) - fr32(i)).mean() for i in range(n - 1)])
    loc = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))])
    cut = set(int(round(c * fps)) for c in cuts) | set(int(i + 1) for i in np.where((d > max(18.0, np.percentile(d, 99.5))) | ((d > 8) & (d > 6 * loc)))[0])
    sharp = np.array([lap(fr32(i)) for i in range(n)])
    near = lambda i: any(abs(i - c) <= 2 for c in cut)
    in_tr = lambda i: any(a * fps - 2 <= i <= b * fps + 2 for a, b in windows)
    for i in range(n):
        t = i / fps
        if lum[i] < 0.02 and p99[i] < 0.1 and not near(i): fails.append(f"black_frame at {t:.2f}s")
        if 0 < i < n - 1 and not near(i):
            nb = (sharp[i - 1] + sharp[i + 1]) / 2
            if nb > 20 and sharp[i] < 0.45 * nb and not in_tr(i): fails.append(f"soft_frame at {t:.2f}s (sharpness {sharp[i]:.0f} vs {nb:.0f})")
            if abs(lum[i] - lum[i - 1]) > 0.12 * max(lum[i - 1], 0.05) and not in_tr(i): fails.append(f"exposure_jump at {t:.2f}s")
    run = 0
    for i in range(1, n):
        run = run + 1 if d[i - 1] < 0.05 and not near(i) else 0
        if run == 2: fails.append(f"frozen: identical frames from {(i - 2) / fps:.2f}s")
    alt, last = 0, 0
    for i in range(1, n):
        if i in cut: alt, last = 0, 0; continue
        s = np.sign(lum[i] - lum[i - 1]) if abs(lum[i] - lum[i - 1]) > 0.025 * max(lum[i - 1], 0.05) else 0
        if s and last and s != last: alt += 1
        elif s == 0: alt = max(0, alt - 1)
        if s: last = s
        if alt == 3: fails.append(f"flicker around {i / fps:.2f}s"); alt = 0
    out = {}
    for m in fails: out.setdefault(m.split(" ")[0].rstrip(":"), []).append(m)
    return dict(src=src, frames=n, fps=fps, cuts=sorted(round(c / fps, 2) for c in cut), fails=[v[0] + (f"  (+{len(v) - 1} more)" if len(v) > 1 else "") for v in out.values()],
                sharpness_median=round(float(np.median(sharp)), 1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--cuts", default=""); ap.add_argument("--json")
    a = ap.parse_args(); r = audit(a.src, [float(x) for x in a.cuts.split(",") if x])
    print(json.dumps(r, indent=1))
    if a.json: json.dump(r, open(a.json, "w"), indent=1)
    sys.exit(2 if r["fails"] else 0)

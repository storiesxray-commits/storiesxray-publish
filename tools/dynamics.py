"""Dynamism meter (owner 14/12/2026: "videos más dinámicos en todo sentido, mucho mejor calidad de imagen").
Measures the finished mp4, not intentions:
  motion      mean absolute luma change between consecutive frames (0-255 scale, on a 180x320 gray proxy)
  calm spans  stretches where motion stays under CALM for longer than MAX_CALM s (the viewer sees a still picture)
  cuts        hard changes (frame diff spikes) -> average and longest time between visual events
  events/s    cuts + motion peaks: how often something new happens on screen
  quality     bitrate, fps, and blockiness proxy (8x8 edge energy) of the final encode
  python tools/dynamics.py <mp4 | id> [--json]      exit 2 when a gate fails (see GATES)"""
import sys, os, json, subprocess, glob
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 180, 320
CALM, MAX_CALM = 1.2, 1.5         # below 1.2/255 average change = looks still; never more than 1.5 s like that
# calibrated 14/12/2026 on xr040-xr052 (still 46-69 %, gaps 4-6.6 s, 4.5-5.9 events/10 s, ~4 Mbps, 30 fps): every gate is stricter than all of them
# owner 22/12/2026 ("¿por qué tan rápido? más lento y que se entienda bien"; real Blender animation instead of cut stills):
# fewer, longer shots with real motion inside them -> looser cut cadence, but the picture still never freezes
GATES = {"calm_max_s": 2.0, "calm_share_max": 0.45, "event_gap_max_s": 4.0, "events_per_10s_min": 4.0, "bitrate_min_kbps": 6000, "fps_min": 50}

def stream(path, vf, w, h):   # one frame at a time: a 2-minute Short does not fit in memory
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", vf, "-vsync", "0", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h)
        if len(b) < w * h: break
        yield np.frombuffer(b, np.uint8).reshape(h, w).astype(np.int16)
    p.wait()

def probe(path):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,bit_rate,width,height", "-show_entries", "format=duration,bit_rate", "-of", "json", path], capture_output=True, text=True).stdout)
    v = next(s for s in o["streams"] if s["codec_type"] == "video"); n, d = map(int, v["r_frame_rate"].split("/"))
    return {"fps": n / d, "w": v["width"], "h": v["height"], "dur": float(o["format"]["duration"]), "kbps": int(v.get("bit_rate") or o["format"]["bit_rate"]) // 1000}

def measure(path):
    pr = probe(path); fps = pr["fps"]; d = []; last = None
    for q in stream(path, f"scale={W}:{H},format=gray", W, H):
        if last is not None: d.append(np.abs(q - last).mean())
        last = q
    d = np.array(d) * (fps / 30.0)   # normalise motion to "per 1/30 s" (a 60 fps frame moves half as much)
    t = np.arange(1, len(d) + 1) / fps
    calm, runs, start = d < CALM, [], None
    for i, c in enumerate(calm):
        if c and start is None: start = i
        if (not c or i == len(calm) - 1) and start is not None:
            end = i if not c else i + 1; runs.append(((end - start) / fps, t[start]))
            start = None
    long_calm = [(round(l, 2), round(s, 2)) for l, s in runs if l > MAX_CALM]
    cut_thr = max(18.0, np.percentile(d, 99))
    cuts = t[d > cut_thr]
    # in a video full of camera flight the threshold (99th percentile) rises above real cuts: a cut declared in out/<id>/shots.json also counts,
    # but only if the picture really changes there (difference > 10 and at least 1.3x the frames around it)
    sf = os.path.join(os.path.dirname(os.path.abspath(path)), "shots.json")
    if os.path.exists(sf):
        extra = []
        for sh in json.load(open(sf))[1:]:
            near = np.abs(t - sh["start"]) < .06; around = (np.abs(t - sh["start"]) < .4) & ~near
            if near.any() and around.any() and d[near].max() > 10 and d[near].max() > 1.3 * np.percentile(d[around], 90): extra.append(sh["start"])
        cuts = np.unique(np.concatenate([cuts, extra]))
    k = max(1, int(fps * 0.5)); sm = np.convolve(d, np.ones(k) / k, "same")
    peaks = [t[i] for i in range(1, len(sm) - 1) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > np.median(sm) * 1.6]
    ev = sorted(set([round(x, 1) for x in list(cuts) + peaks]))
    merged = []
    for e in ev:   # events closer than 0.4 s count once, measured from the last one KEPT (comparing with the previous raw event made a busy stretch, e.g. a beating heart, look empty)
        if not merged or e - merged[-1] > 0.4: merged.append(e)
    gaps = np.diff([0.0] + merged + [pr["dur"]])
    # blockiness proxy: energy on 8-px block borders vs inside (higher = more visible compression blocks)
    dx = np.mean([np.abs(np.diff(g, axis=1)).mean(axis=0) for g in stream(path, "select='not(mod(n\\,15))',format=gray", pr["w"], pr["h"])], axis=0); block = float(dx[7::8].mean() / max(1e-6, dx.mean()))
    r = {"file": os.path.relpath(path, ROOT), **pr, "motion_mean": round(float(d.mean()), 2), "calm_share": round(float(calm.mean()), 3),
         "calm_max_s": round(max([l for l, _ in runs] or [0]), 2), "calm_spans_over_limit": long_calm, "cuts": len(cuts),
         "events": len(merged), "events_per_10s": round(len(merged) / pr["dur"] * 10, 1), "event_gap_max_s": round(float(gaps.max()), 2),
         "blockiness": round(block, 3)}
    fails = []
    if r["calm_max_s"] > GATES["calm_max_s"]: fails.append(f"still_for_{r['calm_max_s']}s_at_{max(runs)[1]:.1f}s")
    if r["calm_share"] > GATES["calm_share_max"]: fails.append(f"still_{r['calm_share']*100:.0f}%_of_video")
    if r["event_gap_max_s"] > GATES["event_gap_max_s"]: fails.append(f"{r['event_gap_max_s']}s_without_a_visual_event")
    if r["events_per_10s"] < GATES["events_per_10s_min"]: fails.append(f"only_{r['events_per_10s']}_visual_events_per_10s")
    if pr["kbps"] < GATES["bitrate_min_kbps"]: fails.append(f"bitrate_{pr['kbps']}kbps_below_{GATES['bitrate_min_kbps']}")
    if pr["fps"] < GATES["fps_min"]: fails.append(f"fps_{pr['fps']:.0f}_below_{GATES['fps_min']}")
    r["fails"] = fails
    return r

if __name__ == "__main__":
    a = sys.argv[1]
    path = a if a.endswith(".mp4") else (glob.glob(f"{ROOT}/out/{a}*/{a}*.mp4") + glob.glob(f"{ROOT}/publish/{a}*/video.mp4"))[0]
    r = measure(path)
    if "--json" in sys.argv: print(json.dumps(r))
    else:
        for k, v in r.items(): print(f"{k:22s} {v}")
    sys.exit(2 if r["fails"] else 0)

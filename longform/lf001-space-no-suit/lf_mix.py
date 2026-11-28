"""LF001 sound: narration + music by chapter (synthesized here, so it is ours to monetize) + effects on key moments.
Voice stays >= 8 dB over the bed; -14 LUFS integrated, true peak <= -1 dBTP.  -> out/lf001/mix.wav"""
import json, os, re, subprocess
import numpy as np, soundfile as sf
from scipy import signal
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{ROOT}/out/lf001"
tm = json.load(open(f"{OUT}/timing.json")); SR = 48000; TOT = tm["total"]; N = int(SR * TOT)
CH = tm["chapters"]
def S(c, s): return CH[c - 1]["sentences"][s - 1]["start"]
def W(c, s, w): ws = CH[c - 1]["sentences"][s - 1]["words"]; return ws[min(w, len(ws) - 1)]["s"]
# effect generators borrowed from tools/mix.py (same synth palette as the Shorts)
src = open(f"{ROOT}/tools/mix.py").read(); a = src.index("rng=np.random"); b = src.index("# music defaults")
ns = dict(np=np, signal=signal, SR=SR, N=N); exec(src[a:b], ns)
put, whoosh, thump, boom, heartbeat, hiss, bubble, tick, click, alarm, rumble, airin, thud, splash, trickle, beep, sweep, glass, bell = (ns[k] for k in
    "put whoosh thump boom heartbeat hiss bubble tick click alarm rumble airin thud splash trickle beep sweep glass bell".split())
rng = np.random.default_rng(11)

# ---------- effects ----------
for c in range(2, len(CH) + 1):  # chapter cards
    s = CH[c - 1]["start"]; put(whoosh(0.6), s - 1.85, 0.10); put(thump(48, 0.9), s - 1.72, 0.22)
put(heartbeat(), 0.3, 0.12); put(heartbeat(), 1.25, 0.10)
for k in range(15): put(tick(k % 2 == 0), 0.4 + k * 1.0, 0.035)                  # cold open clock
put(boom(1.4), W(1, 3, 5) + 0.25, 0.10); put(glass(), W(1, 3, 8) + 0.35, 0.08)     # myth X stamps
for k in range(5): put(thud(), S(1, 4) + 0.75 + k * 0.55, 0.12)                    # case files land
for k in range(30): put(bubble(500 + rng.random() * 900), S(1, 5) + 0.3 + k * 0.11, 0.05)
put(alarm(3.5), S(1, 11) + 0.2, 0.025)
put(alarm(2.0), W(2, 1, 12), 0.02); put(airin(3.0), W(2, 1, 12), 0.05)            # airlock opens
put(boom(1.6), S(2, 3), 0.16)                                                      # DON'T.
put(hiss(1.6), W(2, 7, 14), 0.07); put(thump(60, 0.4), W(2, 7, 14), 0.15)
put(airin(2.2), S(2, 9), 0.06); put(click(), S(2, 10) + 0.6, 0.15); put(bell(1319), W(2, 10, 2), 0.05)
for k in range(24): put(bubble(400 + rng.random() * 700), S(3, 1) + 0.2 + k * 0.18, 0.035)
put(sweep(900, 220, 3.5), S(3, 4) + 0.5, 0.02)
for k in range(40): put(bubble(600 + rng.random() * 1200), S(3, 9) + 0.2 + k * 0.12, 0.04)
put(rumble(3.0), S(3, 12) + 1.5, 0.06); put(hiss(1.2), W(3, 15, 4), 0.04)
put(whoosh(1.2), W(3, 18, 10), 0.10); put(rumble(4.0), W(3, 18, 11), 0.05)
for k in range(3): put(click(1200), S(3, 19) + 0.3 + k * 0.5, 0.12)
put(boom(1.2), S(3, 21), 0.12)
put(heartbeat(), S(4, 5) + 0.5, 0.08); put(heartbeat(), S(4, 5) + 1.4, 0.08)
for k in range(8): put(tick(k % 2 == 0), S(4, 6) + k * 0.5, 0.03)
put(sweep(500, 90, 3.0), S(4, 8), 0.035)
put(hum := ns["hum"](5.0), S(4, 11), 0.025)
put(hiss(2.6), W(4, 12, 8), 0.10); put(thump(70, 0.3), W(4, 12, 8), 0.14)
for k in range(28): put(bubble(500 + rng.random() * 900), W(4, 16, 4) + k * 0.1, 0.04)
put(airin(3.2), S(4, 17) + 0.3, 0.08)
for k in range(10): put(heartbeat(), S(5, 1) + k * 0.86, 0.06)
for k in range(5): put(heartbeat(), W(5, 6, 10) + k * 1.4 + k * k * 0.25, 0.08)
put(bell(784), W(5, 13, 8), 0.04)
for k in range(9): put(heartbeat(), S(6, 5) + k * 0.6, 0.11)                       # Leonov: hear his own heart
put(alarm(1.6), S(6, 6), 0.02)
put(hiss(2.5), W(6, 14, 3), 0.09); put(hiss(2.0), W(6, 14, 3) + 2.2, 0.06)
for k in range(30): put(bubble(300 + rng.random() * 500), S(6, 16) + 0.2 + k * 0.15, 0.04)
for k in range(12): put(bubble(800 + rng.random() * 800), S(6, 17) + k * 0.12, 0.04)
put(thud(), W(6, 19, 15), 0.12)
put(splash(0.7), S(6, 23), 0.05)
for k in range(6): put(beep(880, 0.08), S(7, 3) + 0.3 + k * 0.4, 0.02)
put(trickle(4.0), S(7, 4), 0.025); put(trickle(5.0), S(7, 8), 0.025)
put(ns["hp"](rng.standard_normal(int(SR * 3.0)), 1500) * 0.4, W(7, 9, 6), 0.05)  # radio static
put(ns["under"](6.0), S(7, 10), 0.06)
for k in range(30): put(bubble(300 + rng.random() * 400), S(7, 15) + k * 0.1, 0.035)
put(hiss(1.2), W(8, 6, 6), 0.08); put(thump(55, 0.5), W(8, 6, 6), 0.16)
put(click(900), W(8, 7, 7), 0.25); put(hiss(4.0), W(8, 7, 7) + 0.1, 0.08); put(hiss(3.0), S(8, 9), 0.07)
put(rumble(5.0), S(8, 13), 0.08); put(whoosh(1.0), W(8, 13, 9), 0.08); put(thud(), W(8, 13, 13), 0.14)
for k in range(3): put(thud(), W(8, 14, 6) + k * 0.32, 0.16)                       # knock
put(rumble(6.0) * 0.5, S(8, 15), 0.04)
put(thump(45, 1.0), W(9, 2, 2), 0.14)
put(sweep(1800, 300, 1.2), S(9, 4), 0.03)
for k, w in enumerate([2, 6, 9]): put(glass(), W(9, 5, w) + 0.15, 0.07)
for k, w in enumerate([1, 4, 8]): put(bell(1047 + 200 * k), W(9, 6, w), 0.035)
put(alarm(2.0), W(9, 8, 12), 0.02); put(airin(2.4), S(9, 9), 0.06)
for k in range(10): put(tick(k % 2 == 0), S(9, 10) + k * 0.5, 0.04)
put(heartbeat(), W(9, 12, 6) + 0.8, 0.07)
sfxL, sfxR = ns["L"] * 0.38, ns["R"] * 0.38

# ---------- music: one mood per chapter, crossfaded; near-silence in each chapter gap except the hit ----------
t = np.arange(N) / SR
def pad(freqs, det=0.25, seed=0):
    r = np.random.default_rng(seed); y = np.zeros(N)
    for f in freqs:
        for d in (-det, 0, det): y += np.sin(2 * np.pi * (f + d) * t + r.uniform(0, 6))
    return y / len(freqs) / 3
MOODS = [  # (chord Hz, pulse bpm or 0, shimmer)
    ([55, 82.41, 110, 130.81, 164.81], 0, 1),        # cold open: dark A minor
    ([49, 73.42, 98, 116.54, 146.83], 72, 0),        # second zero: G minor + pulse
    ([55, 82.41, 110, 138.59, 164.81], 0, 1),        # boiling: A major-ish wonder
    ([43.65, 65.41, 87.31, 103.83, 130.81], 60, 0),  # lights out: F minor, slow pulse
    ([46.25, 69.3, 92.5, 110, 138.59], 50, 0),       # 90-second clock
    ([51.91, 77.78, 103.83, 123.47, 155.56], 0, 1),  # Leonov: Ab, open space
    ([41.2, 61.74, 82.41, 98, 123.47], 64, 0),       # drowning: E minor, pulse
    ([36.71, 55, 73.42, 87.31, 110], 0, 0),          # the only three: low D minor
    ([55, 82.41, 110, 138.59, 164.81], 0, 1),        # the rule / end: resolve
]
mus = np.zeros(N)
bounds = [0.0] + [c["start"] - 1.8 for c in CH[1:]] + [TOT]
for i, (ch, bpm, shim) in enumerate(MOODS):
    a0, a1 = bounds[i], bounds[i + 1]
    w = np.clip((t - a0) / 1.5, 0, 1) * np.clip((a1 - t) / 1.2, 0, 1)
    if not w.any(): continue
    y = pad(ch, seed=i) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t + i))
    if shim: y += ns["lp"](pad([ch[2] * 4, ch[4] * 4], 0.6, seed=i + 20), 1800) * 0.18
    if bpm: y += np.sin(2 * np.pi * ch[0] * t) * (np.maximum(0, np.sin(np.pi * t * bpm / 60)) ** 8) * 0.45
    mus += y * w
mus = ns["lp"](mus, 2000)
for c in CH[1:]:  # dip the bed in the gaps so the chapter hit lands
    s = c["start"]; mus *= 1 - 0.85 * np.clip(1 - np.abs(t - (s - 1.0)) / 0.9, 0, 1)
end = tm["narration_end"]; mus *= np.where(t > end, 1.6, 1.0)  # end screen: music comes up
mus *= np.clip(t / 0.6, 0, 1) * np.clip((TOT - t) / 3.0, 0, 1)

v, sr = sf.read(f"{OUT}/voice.wav"); v = signal.resample_poly(v, 2, 1) if sr == 24000 else v
v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = ns["hp"](v, 70); v = v / np.abs(v).max() * 0.89
ve = ns["lp"](np.abs(v), 5); duck = 1 - 0.55 * np.clip(ve / 0.07, 0, 1)
MG = 0.05
bedL = mus * MG * duck + sfxL * duck ** 0.5; bedR = np.roll(mus, 211) * MG * duck + sfxR * duck ** 0.5
out = np.stack([v + bedL, v + bedR], 1); out = np.tanh(out * 1.05) / 1.05; pk = np.abs(out).max(); out = out / pk * 0.95
fi = int(0.02 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]
sf.write(f"{OUT}/mix_raw.wav", out, SR)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
bed = np.stack([bedL, bedR], 1) / pk * 0.95; worst = 99
for c in CH:  # voice margin per sentence span
    for s in c["sentences"]:
        a, b = int(s["start"] * SR), int(s["end"] * SR); g = db(out[a:b]) - db(bed[a:b]); worst = min(worst, g)
print("smallest voice margin over the bed:", round(worst, 1), "dB")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=none", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{OUT}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1])
g = min(-14.0 - I, -1.2 - P)
if abs(-14.0 - I) > 0.3 and g > 0.05:
    os.replace(f"{OUT}/mix.wav", f"{OUT}/mix_ln.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/mix_ln.wav", "-af", f"volume={g:.2f}dB", f"{OUT}/mix.wav"], check=True); os.remove(f"{OUT}/mix_ln.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{OUT}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("loudness", re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1], "LUFS; true peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1], "dBFS")
json.dump({"smallest_voice_margin_db": round(float(worst), 2)}, open(f"{OUT}/mix_report.json", "w"))

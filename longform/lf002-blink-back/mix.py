"""LF002 sound, all synthesized here (ours to monetize): a place for every age, a score that changes with it, effects on the cut.
Voice leads; near silence before the big reveals. -14 LUFS, true peak <= -1 dBTP -> out/lf002/mix.wav"""
import json, os, re, subprocess
import numpy as np, soundfile as sf
from scipy import signal
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f"{ROOT}/out/lf002"
tm = json.load(open(f"{OUT}/timing.json")); cut = json.load(open(f"{OUT}/cut.json")); SR = 48000; TOT = tm["total"]; N = int(SR * TOT); CH = tm["chapters"]
T = lambda c, s, o=0: CH[c-1]["sentences"][s-1]["start"] + o
E = lambda c, s, o=0: CH[c-1]["sentences"][s-1]["end"] + o
def W(c, s, w, o=0): q = CH[c-1]["sentences"][s-1]["words"]; return q[w if w < 0 else min(w, len(q)-1)]["s"] + o
src = open(f"{ROOT}/tools/mix.py").read(); ns = dict(np=np, signal=signal, SR=SR, N=N); exec(src[src.index("rng=np.random"):src.index("# music defaults")], ns)
ns["L"] = np.zeros(N, np.float32); ns["R"] = np.zeros(N, np.float32)  # keep memory low: 13 min at 48 kHz
globals().update({k: ns[k] for k in "put lp hp bp env t_ thump heartbeat whoosh hiss bubble boom rumble airin thud click bell splash under trickle sweep tick glass beep".split()}); rng = np.random.default_rng(22); A = lambda: (ns["L"], ns["R"])
shots = cut["shots"]; B = cut["blinks"]
noise = lambda d: rng.standard_normal(int(SR * d))
def slow(d, f, lo, hi, seed): r = np.random.default_rng(seed); k = max(4, int(d * f) + 3); return np.interp(np.arange(int(SR * d)) / SR * f, np.arange(k), lo + (hi - lo) * r.random(k))
def bed(t0, t1, fn, g, fi=0.5, fo=0.35, pan=0.0, width=True):
    d = t1 - t0
    for side in ((-0.8, 0.8) if width else (pan,)): y = fn(d); n = len(y); e = np.ones(n); a, b = int(fi * SR), int(fo * SR); e[:a] = np.linspace(0, 1, a); e[-b:] *= np.linspace(1, 0, b); put(y * e, t0, g, side)
wind = lambda lo=250, hi=900, s=1: (lambda d: bp(noise(d), lo, hi) * slow(d, 0.35, 0.35, 1.0, s) * 2.2)
def static(d): return hp(noise(d), 1800) * 0.7 + bp(noise(d), 300, 1500) * 0.35
def fire(d):
    y = lp(noise(d), 420) * 0.8 * slow(d, 1.2, 0.5, 1, 4)
    for _ in range(int(d * 9)): i = rng.integers(0, max(1, len(y) - 900)); y[i:i+700] += hp(rng.standard_normal(700), 1500) * np.exp(-np.arange(700) / 90) * rng.random() * 2.0
    return y
def waves(d): t = t_(d); return lp(noise(d), 1500) * (0.25 + 0.75 * np.maximum(0, np.sin(2 * np.pi * t / 7.3 + rng.random())) ** 2) * 1.4
def murmur(d):
    y = np.zeros(int(SR * d))
    for k in range(14): y += bp(noise(d), 180 + k * 40, 420 + k * 90) * np.maximum(0, slow(d, 3.2 + k * 0.23, -0.6, 1, 50 + k))
    return y * 0.7
def bugs(d): t = t_(d); return (np.sin(2 * np.pi * 4300 * t) * np.maximum(0, np.sin(2 * np.pi * 17 * t)) * slow(d, 0.5, 0, 1, 7) + np.sin(2 * np.pi * 5150 * t) * np.maximum(0, np.sin(2 * np.pi * 23 * t)) * slow(d, 0.4, 0, 1, 8)) * 0.4 + bp(noise(d), 3000, 6000) * 0.12
def water(d): return bp(noise(d), 500, 2600) * slow(d, 2, 0.5, 1, 9)
def buzz(d, f=31): t = t_(d); return lp(signal.sawtooth(2 * np.pi * np.cumsum(f * 3 * slow(d, 3, 0.92, 1.1, 5)) / SR), 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * f * t))
def bird(f=2600): t = t_(0.22); return np.sin(2 * np.pi * np.cumsum(f + 500 * np.sin(2 * np.pi * 11 * t)) / SR) * np.sin(np.pi * t / 0.22) ** 2
def growl(d=1.6): t = t_(d); return lp(signal.sawtooth(2 * np.pi * np.cumsum(52 + 9 * np.sin(2 * np.pi * 2.3 * t)) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * t)), 600) * np.sin(np.pi * t / d) ** 0.7
def moan(d=2.4, f=150): t = t_(d); return lp(signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.sin(np.pi * t / d))) / SR), 700) * np.sin(np.pi * t / d) ** 1.2
def step(f=300): return lp(noise(0.16), f * 3) * np.exp(-t_(0.16) * 30) + thump(70, 0.16) * 0.5
def scan(d=1.3): t = t_(d); return np.sin(2 * np.pi * np.cumsum(np.linspace(500, 1500, len(t))) / SR) * 0.35 * np.sin(np.pi * t / d) + bp(noise(d), 2500, 6000) * np.sin(np.pi * t / d) ** 2 * 0.4
def swell(d=1.0): t = t_(d); return bp(noise(d), 250, 2400) * (t / d) ** 3
# ---- ages: [start, end] from the cut ----
op = [b[0] + b[1] - 0.1 for b in B]; cl = [b[0] + 0.15 for b in B]
R = [(0, cl[0])] + [(op[i], cl[i+1] if i + 1 < len(cl) else E(6, 14, 0.6)) for i in range(len(op))]
span = lambda name, a=0, b=1e9: [(s[1], s[2]) for s in shots if s[0] == name and s[1] >= a and s[1] < b]
# room: static, clock; louder when we look at the TV
bed(*R[0], static, 0.035); [bed(a, b, static, 0.05, 0.05, 0.05) for a, b in span("tvclose", 0, 40)]
for k in range(int(R[0][1])): put(tick(k % 2 == 0), k + 0.35, 0.05, 0.3)
put(airin(0.5), 1.25, 0.12); put(boom(1.1), 1.55, 0.13)
for k, x in enumerate((W(1, 4, 11), W(1, 4, 14), W(1, 4, 16), T(1, 5, -.25))): put(whoosh(0.35), x - 0.25, 0.10); put(thump(58 - 4 * k, 0.7), x - 0.1, 0.30)  # the teaser cuts
put(moan(1.4, 95), W(1, 4, 16), 0.08)
# 1926
a, b = R[1]; bed(a, b, wind(200, 700, 2), 0.05); bed(a, b, murmur, 0.03)
for a1, b1 in span("s1926"):
    bed(a1, b1, lambda d: lp(signal.sawtooth(2 * np.pi * 27 * t_(d)), 420) * (0.6 + 0.4 * np.sin(2 * np.pi * 13.5 * t_(d))), 0.06, 0.3, 0.3)
    for k in range(3): put(bird(2500 + 300 * k), a1 + 0.5 + k * 0.33, 0.03, 0.5)
for a1, b1 in span("tennis"):
    bed(a1, b1, water, 0.012); x = a1 + 0.1
    while x < b1: put(thud(), x, 0.16); put(click(700, 0.05), x, 0.12); x += 1.111
for a1, b1 in span("sick"): [put(tick(k % 2 == 0), a1 + k * 0.5, 0.10) for k in range(int((b1 - a1) * 2))]
put(heartbeat(), W(1, 14, -1, 0.1), 0.35); put(boom(1.4), W(1, 14, -1, 0.15), 0.22); put(scan(1.5), T(1, 16), 0.12); bed(T(1, 16, 0.6), W(1, 16, 13), lambda d: bp(noise(d), 700, 1500) * slow(d, 6, 0, 1, 3), 0.05)
for k in range(5): put(heartbeat(), T(1, 16, 1.0) + k * 0.8, 0.22)
# London
a, b = R[2]; bed(a, b, wind(150, 600, 3), 0.13); bed(a, b, under, 0.03)
for x in (a + 1.2, a + 4.6, T(1, 25, -0.8)): put(np.concatenate([bell(196), np.zeros(9000)]) + 0, x, 0.10, -0.3); put(bell(98), x, 0.14, -0.3)
for k in range(7): put(beep(3300 + 120 * k, 0.05), W(1, 19, 4) + k * 0.13 + 0.05 * (k % 3), 0.02, 0.2)
put(boom(1.5), T(1, 20, -0.05), 0.17); put(airin(2.4), W(1, 21, 1), 0.10); bed(*[(T(1, 22), E(1, 22))][0], lambda d: bp(noise(d), 200, 700) * slow(d, 5, 0, 1, 6), 0.07)
put(scan(1.8), W(1, 23, 12), 0.13); [put(thud(), W(1, 23, 12, 1.0) + k * 0.33, 0.10) for k in range(8)]; [put(hiss(0.5), W(1, 24, 6) + k * 0.24, 0.035, (k % 3 - 1) * 0.6) for k in range(13)]
# beach
a, b = R[3]; bed(a, b, waves, 0.13); bed(a, b, wind(300, 1000, 5), 0.06)
for c in (W(2, 2, 3), W(2, 4, 0), W(2, 4, 1)): put(thump(45, 0.9), c, 0.3)
for a1, b1 in span("party"):
    x = a1
    while x < b1: put(step(250), x, 0.17, rng.random() - 0.5); put(glass() * 0.4, x + 0.1, 0.05, rng.random() - 0.5); x += 0.31
put(boom(1.6), W(2, 4, 2), 0.2); put(scan(1.2), T(2, 7, -0.3), 0.14); [put(glass(), x, 0.10) for x in (T(2, 8), W(2, 8, 11), W(2, 8, 14))]
for a1, b1 in span("monk"): bed(a1, b1, lambda d: hp(noise(d), 2500) * np.maximum(0, np.sin(2 * np.pi * 3.4 * t_(d))) ** 2, 0.05, 0.1, 0.1); bed(a1, b1, fire, 0.03)
for a1, b1 in span("bath"): bed(a1, b1, water, 0.05, 0.1, 0.1); [put(bubble(400 + 300 * rng.random()), a1 + k * 0.23, 0.06) for k in range(int((b1 - a1) / 0.23))]
# Jerusalem
a, b = R[4]; bed(a, W(2, 15, 31), murmur, 0.13); bed(W(2, 19, 13), W(2, 19, 27), murmur, 0.10); bed(a, b, wind(250, 800, 7), 0.03)
for a1, b1 in span("jeru") + span("slab"):
    x = a1
    while x < b1: put(step(420), x, 0.08, rng.random() * 1.4 - 0.7); x += 0.17 + 0.1 * rng.random()
put(scan(1.7), W(2, 15, 18), 0.13); [put(glass(), W(2, 15, 25) + 0.06 * k * (1 + rng.random()), 0.05, rng.random() * 1.6 - 0.8) for k in range(30)]; put(bell(1568), W(2, 15, 31), 0.09); put(boom(1.8), W(2, 17, 6), 0.24); put(bell(1318), W(2, 19, 8), 0.06)
for a1, b1 in span("under"): bed(a1, b1, lambda d: lp(noise(d), 260) * slow(d, 0.6, 0.3, 1, 3) * 2, 0.08); [put(step(500), a1 + k * 0.52, 0.07) for k in range(int((b1 - a1) / 0.52))]
# Giza + Arctic
a, b = R[5]; bed(a, b, wind(200, 900, 8), 0.06); put(airin(3.2), a - 0.2, 0.10)
for a1, b1 in span("giza"): [put(click(900 + 200 * rng.random(), 0.06) + 0 * 1, a1 + k * 0.37 + 0.1 * rng.random(), 0.10, rng.random() - 0.5) for k in range(int((b1 - a1) / 0.37))]; bed(a1, b1, lambda d: lp(noise(d), 500) * np.maximum(0, np.sin(2 * np.pi * 0.8 * t_(d))) ** 2, 0.10, 0.1, 0.1)
for a1, b1 in span("nile"): bed(a1, b1, water, 0.06, 0.15, 0.15)
for a1, b1 in span("arctic"): bed(a1, b1, wind(400, 1500, 9), 0.13, 0.1, 0.1)
put(moan(2.6, 120), T(3, 8, -0.2), 0.12); put(moan(2.2, 145), W(3, 8, 7), 0.07, 0.5); put(boom(1.6), T(3, 8), 0.17); [put(thud(), T(3, 6) + 4 + k * 0.9, 0.12) for k in range(5)]
# White Sands
a, b = R[6]; bed(a, b, wind(180, 650, 10), 0.10); bed(a, b, water, 0.008)
for a1, b1 in span("carry"): [put(step(200) + 0, a1 + k * 0.6, 0.17, -0.1) for k in range(int((b1 - a1) / 0.6))]
put(splash(0.6), W(3, 15, 10), 0.14); put(splash(0.4), W(3, 15, 12), 0.07); put(thump(38, 1.2), T(3, 17, 0.4), 0.3); [put(thud(), T(3, 18) + k * 0.8, 0.2) for k in range(5)]; put(growl(1.8), W(3, 18, 18), 0.13); put(growl(2.6), W(3, 18, 22), 0.15); [put(airin(0.7), W(3, 18, 31) + k * 0.9, 0.10) for k in range(3)]; put(boom(1.5), W(3, 20, 8), 0.12)
# cave
a, b = R[7]; bed(a, b, wind(150, 500, 11), 0.05); [bed(a1, b1, fire, 0.09, 0.15, 0.15) for a1, b1 in span("cave") + span("caveout")]; put(scan(1.6), T(4, 6, 0.2), 0.13)
br = cut["brand"][0]; put(whoosh(0.5), br, 0.14); put(thud(), br + 0.42, 0.34); put(thump(50, 0.8), br + 0.45, 0.28); put(scan(0.8), br + 0.75, 0.11); put(beep(1400, 0.08), br + 1.4, 0.03); put(whoosh(0.5), br + cut["brand"][1] - 0.5, 0.10)
# Hell Creek
a, b = R[8]; hit = T(4, 18); bed(a, hit, bugs, 0.045); bed(a, W(4, 19, 2, 0.4), water, 0.07); [put(bird(1500 + 900 * rng.random()), a + 0.6 + k * 0.85 + rng.random() * 0.5, 0.045, rng.random() * 1.6 - 0.8) for k in range(int((hit - a) / 0.85) - 5)]; put(moan(2.0, 95), a + 4, 0.06, 0.4)
for a1, b1 in span("strike"): bed(a1, b1, lambda d: rumble(d), 0.10, 0.1, 0.2)
put(boom(1.8), W(4, 17, 5), 0.34); bed(hit, E(4, 25), rumble, 0.17, 1.0, 0.4); bed(hit, E(4, 19), lambda d: water(d), 0.07); put(sweep(220, 45, 1.6), W(4, 19, 2), 0.07); bed(W(4, 19, 5), T(4, 24), water, 0.10)
x = T(4, 20, -0.3); e = T(4, 27)
while x < e: k = min(1, (x - T(4, 20, -0.3)) / 6); put(glass() if rng.random() < 0.55 else click(3500 + 2500 * rng.random(), 0.03), x, 0.02 + 0.035 * k * rng.random(), rng.random() * 1.8 - 0.9); x += 0.09 - 0.06 * k + 0.03 * rng.random()
bed(T(4, 23), T(4, 24), under, 0.06); put(scan(1.6), W(4, 23, 11), 0.12); bed(T(4, 24, -0.2), T(4, 25), lambda d: lp(noise(d), 900) * np.linspace(0.1, 1, int(SR * d)) ** 1.5 * 2, 0.20, 0.3, 0.5); put(boom(2.0), W(4, 24, 8), 0.26); [put(thump(40 + k, 0.5), T(4, 25, 0.3) + k * 0.2, 0.13) for k in range(10)]
bed(T(4, 27), b, lambda d: rumble(d), 0.05); [put(heartbeat(), T(4, 27, 0.4) + k * 0.47, 0.13) for k in range(int((b - T(4, 27)) / 0.47) - 1)]
# swamp
a, b = R[9]; bed(a, b, bugs, 0.06); bed(a, b, water, 0.02); bed(T(5, 2), T(5, 5, -0.2), buzz, 0.05, 0.8, 0.05); put(boom(0.9), T(5, 5, -0.05), 0.22); bed(T(5, 5), T(5, 6, 0.3), lambda d: buzz(d, 44), 0.05, 0.05, 0.1)
for a1, b1 in span("swamp", T(5, 8, -0.5), T(5, 10)): [put(click(1100 + 700 * rng.random(), 0.03), a1 + k * 0.045, 0.05, rng.random() - 0.5) for k in range(int((b1 - a1) / 0.045))]
put(thump(42, 1.0), T(5, 8), 0.3)
# snowball
a, b = R[10]; bed(a, W(5, 19, 5), wind(300, 1300, 12), 0.17, 0.8); bed(a, b, wind(90, 260, 13), 0.10); bed(W(5, 19, 5), b, lambda d: trickle(d), 0.015); [put(bubble(700 + 500 * rng.random()), W(5, 19, 5) + k * 0.8, 0.07) for k in range(12)]; put(bell(1046), W(5, 19, 13), 0.05)
# newborn Earth
a, b = R[11]; bed(a, W(5, 30, 0), rumble, 0.13); bed(a, W(5, 30, 0), fire, 0.05); [put(bubble(120 + 160 * rng.random()), a + k * 0.21, 0.13, rng.random() - 0.5) for k in range(int((T(5, 30) - a) / 0.21))]
for a1, b1 in span("impact"): put(boom(2.6), a1 + (5.6 if b1 - a1 > 4 else 3.4) * 0.36, 0.4)
put(boom(1.7), T(5, 27, -0.4), 0.14)
# first light
a, b = R[12]; t = t_(b - a); sh = sum(np.sin(2 * np.pi * f * t + i) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.07 + 0.03 * i) * t + i)) for i, f in enumerate((392, 523.25, 659.25, 783.99, 1046.5))) / 5; sh[:SR] *= np.linspace(0, 1, SR); sh[-SR // 2:] *= np.linspace(1, 0, SR // 2); put(sh, a, 0.06, -0.3); put(np.roll(sh, 7000), a, 0.06, 0.3); bed(a, W(6, 3, 24), lambda d: lp(noise(d), 700) * 1.2, 0.07); put(airin(3.6), W(6, 3, 23), 0.17); put(swell(2.0), W(6, 3, 23, -1.4), 0.12)
for nm in ("tvclose", "snowone"): [bed(a1, b1, static, 0.055, 0.04, 0.04) for a1, b1 in span(nm, 700)]
put(boom(1.4), T(6, 7, -0.25), 0.2)
# black, then home
end = E(6, 15, -0.3); bed(end, TOT - 0.9, static, 0.03, 0.8, 0.8); bed(TOT - 5.5, TOT - 0.7, static, 0.045, 1.0, 0.7); [put(tick(k % 2 == 0), end + 0.6 + k, 0.05, 0.3) for k in range(int(TOT - 2 - end))]; [put(heartbeat(), T(6, 17, 0.4) + k * 0.95, 0.20) for k in range(14)]; put(scan(1.6), T(6, 18, 0.3), 0.12)
# blinks: lids shut, a pull backwards, a new place
for i, (a0, h) in enumerate(B): put(thump(52, 0.6), a0 - 0.05, 0.36); put(airin(h + 0.4), a0, 0.10); put(sweep(900, 140, h), a0, 0.022); put(swell(h), a0 + 0.05, 0.10 + 0.006 * i); put(boom(1.2), a0 + h, 0.12 + 0.006 * i)
put(thump(45, 0.9), E(6, 14, 0.35), 0.34)
fxL, fxR = A(); fxL *= 0.55; fxR *= 0.55
# ---- score ----
n2 = lambda m: 440 * 2 ** ((m - 69) / 12)
ML = np.zeros(N, np.float32); MR = np.zeros(N, np.float32)
def pad(t0, d, notes, g, bright=900):
    n = int(SR * (d + 1.6)); t = np.arange(n) / SR; yl = np.zeros(n); yr = np.zeros(n)
    for k, m in enumerate(notes):
        f = n2(m)
        for det, side in ((-0.35, 0), (0.3, 1), (0.05, 2)):
            w = signal.sawtooth(2 * np.pi * (f + det) * t + k + det * 9) * 0.32 + np.sin(2 * np.pi * f * t + k) * 0.7
            if side != 1: yl += w
            if side != 0: yr += w
    e = np.sin(np.pi / 2 * np.clip(t / 1.6, 0, 1)) ** 2 * np.cos(np.pi / 2 * np.clip((t - d) / 1.6, 0, 1)) ** 2; i = int(t0 * SR); 
    for M, y in ((ML, yl), (MR, yr)): y = lp(y, bright) * e * g / len(notes); m2 = min(n, N - i); M[i:i+m2] += y[:m2].astype(np.float32)
def note(t0, m, g, d=2.2, kind="bell", pan=0.0):
    t = t_(d); f = n2(m)
    y = {"bell": lambda: (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2.01*f*t)*np.exp(-t*3) + 0.12*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*9)) * np.exp(-t*2.2), "pluck": lambda: lp(signal.sawtooth(2*np.pi*f*t), 1500) * np.exp(-t*6), "low": lambda: (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t)) * np.exp(-t*3.2)}[kind]() * np.minimum(1, t / 0.006); i = int(t0 * SR); m2 = min(len(y), N - i)
    if m2 > 0: ML[i:i+m2] += (y[:m2] * g * (1 - max(0, pan))).astype(np.float32); MR[i:i+m2] += (y[:m2] * g * (1 + min(0, pan))).astype(np.float32)
# (chords as midi, seconds per chord, arpeggio kind, step s, brightness, level)
S = [([[45,52,57,60,64],[41,48,57,60,65]], 6, "bell", 1.0, 800, .8), ([[48,55,60,64,67],[45,52,60,64,69],[41,53,57,60,65],[43,50,59,62,67]], 5, "pluck", .5, 1100, .75), ([[38,45,50,53,57],[34,46,50,53,58]], 7, None, 1, 500, 1.0), ([[40,47,52,55,59],[36,48,52,55,60],[38,50,54,57,62]], 5, "low", .5, 800, .85), ([[50,57,62,65,69],[46,53,58,62,65],[48,55,60,64,67]], 6, "pluck", .75, 1000, .7), ([[45,52,57,61,64],[50,57,62,66,69],[52,56,59,64,68]], 5.5, "bell", .5, 1300, .8), ([[42,49,54,57,61],[38,45,54,57,62]], 7, "bell", 1.5, 600, .8), ([[43,50,55,58,62],[39,51,55,58,63],[46,53,58,62,65]], 6, "bell", .75, 900, .85), ([[41,48,53,57,60],[43,50,55,58,62]], 6, "bell", .75, 1000, .65), ([[37,44,49,52,56],[33,45,49,52,57]], 5, "pluck", .4, 700, .7), ([[40,47,52,54,59],[40,47,52,55,59]], 9, "bell", 3.0, 500, .6), ([[36,43,48,51,55],[34,41,46,50,53]], 6, "low", .75, 600, .95), ([[48,55,60,64,71],[45,52,60,64,67],[41,53,57,64,69],[43,55,59,62,69]], 6.5, "bell", .5, 1500, .95)]
def score(t0, t1, sec, gain=1.0):
    ch, dur, arp, st, br_, lv = sec; t = t0; k = 0
    while t < t1 - 0.5:
        d = min(dur, t1 - t); c = ch[k % len(ch)]; pad(t, d, c, 0.8 * lv * gain, br_)
        if arp:
            j = 0; up = [m + 12 for m in c[1:]]; r = np.random.default_rng(k + int(t0))
            while j * st < d - 0.05:
                if arp == "low": note(t + j * st, c[0], 0.28 * lv * gain, 1.2, "low")
                elif r.random() < 0.8: note(t + j * st, up[(j * 3 + k) % len(up)], (0.15 if arp == "bell" else 0.11) * lv * gain, 2.6, arp, 0.5 * (-1) ** j)
                j += 1
        t += d; k += 1
for i, (a, b) in enumerate(R):
    if i == 8: score(a, hit - 0.6, S[8]); score(hit, T(4, 25), ([[36,43,48,51,54],[35,42,47,50,54]], 5, "low", .375, 700, 1.0)); score(T(4, 26, 0.5), b, ([[41,48,53,56,60],[37,49,53,56,61],[44,51,56,60,63]], 5, "bell", 1.0, 700, .8))
    else: score(a, b, S[i])
score(end + 0.4, TOT - 0.6, ([[48,55,60,64,71],[41,53,57,60,64],[45,52,57,60,64],[43,55,59,62,67]], 6, "bell", .75, 1000, .85))
ir = np.random.default_rng(3).standard_normal((int(SR * 2.8), 2)) * np.exp(-np.arange(int(SR * 2.8)) / SR * 2.4)[:, None]; ir[:, 0] = lp(ir[:, 0], 3800); ir[:, 1] = lp(ir[:, 1], 3800); ir /= np.sqrt((ir ** 2).sum(0))
ir = ir.astype(np.float32)
def rev(x, c, g):  # overlap-add in 12 s blocks, in place
    y = np.zeros(N, np.float32); B0 = 12 * SR
    for i in range(0, N, B0): q = signal.fftconvolve(x[i:i+B0], ir[:, c]).astype(np.float32); m = min(len(q), N - i); y[i:i+m] += q[:m]
    x += g * y
rev(ML, 0, 0.5); rev(MR, 1, 0.5); rev(fxL, 0, 0.22); rev(fxR, 1, 0.22)
# silences: the breath before a line that matters
def dip(a, b, k, fx=1.0, f0=0.35):
    i, j = max(0, int(a * SR)), min(N, int(b * SR)); t = np.arange(i, j) / SR; q = np.clip(np.minimum((t - a) / f0, (b - t) / f0), 0, 1).astype(np.float32)
    for M, g in ((ML, k), (MR, k), (fxL, fx), (fxR, fx)): M[i:j] *= 1 - (1 - g) * q
dip(W(1, 14, -4), E(1, 15), 0.25); dip(W(2, 17, 5, -0.4), W(2, 17, 6), 0.1, 0.3); dip(E(3, 16), T(3, 18), 0.15); dip(E(3, 20), T(3, 22), 0.3); dip(E(4, 14), T(4, 16), 0.2); dip(T(5, 13), T(5, 15), 0.1); dip(E(5, 20), T(5, 22), 0.35); dip(E(6, 6, -0.2), T(6, 7, 0.2), 0.05, 0.2)
dip(E(6, 14, 0.9), T(6, 15, 0.6), 0, 0)
# ---- voice, ducking, master ----
v, sr = sf.read(f"{OUT}/voice.wav", dtype="float32"); v = signal.resample_poly(v, 2, 1).astype(np.float32); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = hp(v, 75).astype(np.float32); v *= 0.9 / np.abs(v).max()
LV = [db0 for c in CH for s in c["sentences"] for db0 in [20 * np.log10(np.sqrt(np.mean(v[int(s["start"]*SR):int(s["end"]*SR)] ** 2)) + 1e-9)]]; MED = float(np.median(LV)); ups = []
for c in CH:  # whispers come out far under the read: lift them, keep them softer than speech
    for s in c["sentences"]:
        a, b = int((s["start"] - .06) * SR), int((s["end"] + .2) * SR); l = 20 * np.log10(np.sqrt(np.mean(v[a:b] ** 2)) + 1e-9); g = min(12, max(0, MED - 3.5 - l)); r = np.ones(b - a, np.float32); r[:2000] = np.linspace(0, 1, 2000); r[-5000:] = np.linspace(1, 0, 5000); v[a:b] *= 1 + (10 ** (g / 20) - 1) * r
        if g > 0.5: ups.append((c["c"], s["i"], round(g, 1)))
print("median voice", round(MED, 1), "lifted", ups); np.clip(v, -0.95, 0.95, out=v)
ve = np.clip(lp(np.abs(v), 4).astype(np.float32) / 0.05, 0, 1); MG = 0.17
ML *= MG * (1 - 0.62 * ve); MR *= MG * (1 - 0.62 * ve); fxL *= 1 - 0.5 * ve; fxR *= 1 - 0.5 * ve; bL, bR = ML, MR; bL += fxL; bR += fxR; del fxL, fxR, ve; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
# per sentence: hold the bed at least 9 dB under the voice
gain = np.ones(N, np.float32); worst = 99
for c in CH:
    for s in c["sentences"]:
        a, b = int(s["start"] * SR), int(s["end"] * SR); m = db(v[a:b]) - db((bL[a:b] + bR[a:b]) / 2 * 1.1); x, y = max(0, a - int(.3 * SR)), min(N, b + int(.12 * SR))
        if m < 12: gain[x:y] = np.minimum(gain[x:y], 10 ** ((m - 12) / 20))
gain = (lp(lp(gain - 1, 5, 1)[::-1], 5, 1)[::-1] + 1).astype(np.float32); bL *= gain; bR *= gain
for c in CH:
    for s in c["sentences"]: a, b = int(s["start"] * SR), int(s["end"] * SR); q = db(v[a:b]) - db((bL[a:b] + bR[a:b]) / 2); worst = min(worst, q); (q < 8) and print("low margin", c["c"], s["i"], round(q, 1))
sf.write(f"{OUT}/bed.wav", np.stack([bL, bR], 1), SR); bL += v; bR += v; out = np.stack([bL, bR], 1); del bL, bR, v; out *= 1.1; np.tanh(out, out=out); out /= 1.1; out[:480] *= np.linspace(0, 1, 480)[:, None]; out[-int(0.6*SR):] *= np.linspace(1, 0, int(0.6*SR))[:, None]; out *= 0.95 / max(out.max(), -out.min())
sf.write(f"{OUT}/mix_raw.wav", out, SR)
def meas(f): m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1]), float(re.findall(r"LRA:\s+([\d.]+) LU", m)[-1])
I, P, _ = meas(f"{OUT}/mix_raw.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/mix_raw.wav", "-af", f"volume={-13.8 - I:.2f}dB,alimiter=limit=0.80:attack=4:release=60:level=false", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
print("raw", I, P, "| final LUFS, peak, LRA", meas(f"{OUT}/mix.wav"), "| smallest voice margin", round(worst, 1), "dB")

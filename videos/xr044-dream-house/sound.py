# xr044 (hyperframes, X-Ray Life): the dream house. Dreamy chimes and a soft pad under the daydream, a record scratch on
# "Stop.", pops for porch / pool / garage, a rising "progress" ping, the X-ray zap + low hum while the energy battery
# drains (descending tone), a calendar flip and envelope swishes for the offers, a whisper-safe quiet bed, a balloon pop
# when the cloud becomes a blueprint, a cash-register count for the price tag, coin drops into the jar, confetti on
# "I can do five years!", a stone thud for the obstacle and rising steps up to the house.
def st(i): return tm["sentences"][i - 1]["start"]
MUSIC.update(tension_start=st(4) - 0.2, tension_len=st(7) - st(4), resolve=st(11) - 0.2, dip=st(6) - 0.2, dip_w=2.6)
def scratch(): t = t_(0.35); f = 900 - 2200 * t; return bp(rng.standard_normal(len(t)), 500, 4000) * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 1.2
def popp(): t = t_(0.09); return np.sin(2 * np.pi * (700 - 3000 * t) * t) * np.exp(-t * 60)
def coin(f=2600): t = t_(0.35); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 14)
def drain(d): t = t_(d); f = np.linspace(520, 180, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.05, 0.2) * 0.5
for c in cuts:
    if 0.1 < c < TOT - 1 and abs(c - st(4)) > 0.3 and abs(c - st(6)) > 0.3: put(whoosh(0.2), c - 0.1, 0.02, pan=rng.uniform(-.4, .4))
for k, f in enumerate([1568, 2093, 2637]): put(bell(f), 0.1 + k * 0.32, 0.009)
put(scratch(), wd(1, 5) - 0.05, 0.03)
for j in (2, 3, 4): put(popp(), wd(2, j) + 0.02, 0.04)
put(sweep(500, 1400, 1.4), st(3) + 0.3, 0.012); put(bell(2349), wd(3, 4) + 0.3, 0.012)
put(zap(0.5), st(4) - 0.3, 0.045); put(hum(st(5) - st(4)), st(4), 0.01); put(drain(1.2), wd(4, 6) - 0.1, 0.02)
put(paper(0.15), wd(5, 11) - 0.05, 0.05)
for i in range(4): put(whoosh(0.15), wd(5, 10) + i * 0.15, 0.02)
put(popp(), wd(7, 4), 0.06); put(sweep(300, 1200, 0.4), wd(7, 4), 0.014)
for i in range(8): put(tick(i % 2 == 0), wd(8, 5) + i * 0.2, 0.02)
put(bell(1760), wd(8, 9) + 0.1, 0.014)
put(bell(1318), wd(9, 3) + 0.05, 0.014)
for i in range(10): put(coin(2400 + 120 * (i % 4)), st(10) + 0.15 + i * 0.28 + 0.38, 0.016)
put(bell(2093), wd(10, 6), 0.014)
for k in range(5): put(popp(), wd(11, 2) + k * 0.07, 0.02)
put(sweep(600, 1800, 0.6), wd(11, 2) - 0.1, 0.012)
put(thud(), wd(12, 3), 0.05)
for i in range(7): put(blip(900 + 120 * i), wd(12, 9) + i * 0.1, 0.014)
put(bell(1568), TOT - 1.0, 0.008); put(bell(2093), TOT - 0.7, 0.007)

# xr033 v2 (HyperFrames, USELESS FACTS, variant D, three voices): Kevin says "Enjoy your meal!", you panic: "You too!".
# Drive-thru speaker crackle, paper bag, crickets after the cringe, a rubber stamp on "legal", engine + gravel for the
# right move, a creak/boing/whoosh for the wrong one, wind while the counter climbs, the hush of space, a cap clatter,
# one fry bonk, and Kevin's last line comes through the headset (the radio crackle under it).
MUSIC.update(tension_start=7.4, tension_len=5.0, resolve=None, dip=20.9, dip_w=1.6)
def crackle(d=0.35): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 3200) * (rng.random(len(t)) > 0.7) * env(d, 0.01, 0.1)
def cricket(): t = t_(0.22); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 32 * t) > 0) * env(0.22, 0.01, 0.06)
def boing(d=0.6): t = t_(d); return np.sin(2 * np.pi * (180 * t + 240 * np.sin(2 * np.pi * 9 * t) / (2 * np.pi * 9))) * np.exp(-t * 4.5)
def creak(d=0.35): t = t_(d); return bp(np.sign(np.sin(2 * np.pi * (60 + 140 * t) * t)) * 0.5 + 0.2 * rng.standard_normal(len(t)), 300, 2400) * env(d, 0.03, 0.1)
def wind(d): t = t_(d); return bp(rng.standard_normal(len(t)), 250, 1800) * env(d, 0.25, 0.4) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))
def engine(d): t = t_(d); return lp(np.sign(np.sin(2 * np.pi * (38 + 30 * t / d) * t)) * 0.6 + 0.3 * rng.standard_normal(len(t)), 500) * env(d, 0.1, 0.8)
for c in cuts:
    if 0.1 < c < 18.0: put(whoosh(0.22), c - 0.11, 0.03, pan=rng.uniform(-.4, .4))
put(crackle(0.3), 0.0, 0.03, pan=0.3); put(paper(0.14), 0.5, 0.04, pan=0.2)
for k in range(4): put(cricket(), 2.75 + k * 0.32, 0.012, pan=0.5)
put(thud(), wd(3, 2) + 0.03, 0.10); put(click(900, 0.05), wd(3, 2) + 0.03, 0.05)
put(engine(2.3), 5.0, 0.05)
for k in range(5): put(tick(k % 2 == 0), wd(5, 6) - 0.1 + k * 0.08, 0.015)
put(creak(0.3), wd(6, 0) - 0.4, 0.05)
put(boing(0.7), wd(6, 0) + 0.12, 0.05); put(whoosh(0.5), wd(6, 0) + 0.39, 0.06); put(thud(), wd(6, 0) + 0.39, 0.07)
put(wind(2.4), 11.02, 0.035)
for k in range(10): put(tick(k % 2 == 0), wd(7, 1) - 0.1 + k * 0.11, 0.02)
put(sweep(400, 1400, 1.2), 13.6, 0.012)
for k in range(4): put(click(1500 - k * 200, 0.03), 15.5 + k * 0.2, 0.03)
put(blip(900, 0.08), 18.25, 0.03); put(click(600, 0.04), 18.36, 0.05)
put(crackle(0.9), wd(12, 0) - 0.15, 0.03)

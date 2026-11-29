# xr033 (HyperFrames, USELESS FACTS, variant D): the right answer to "Enjoy your meal" vs. launching Kevin to escape velocity.
# Drive-thru speaker crackle, paper bag, a polite "ding" on "Thanks", crickets on the awkward "You too", a rubber stamp on
# "legal", a wooden catapult creak + boing, wind roar while the counter climbs, then the hush of space; one fry lands: bonk.
MUSIC.update(tension_start=8.2, tension_len=4.0, resolve=None, dip=16.9, dip_w=1.4)
def crackle(d=0.35): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 3200) * (rng.random(len(t)) > 0.7) * env(d, 0.01, 0.1)
def cricket(): t = t_(0.22); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 32 * t) > 0) * env(0.22, 0.01, 0.06)
def boing(d=0.6): t = t_(d); return np.sin(2 * np.pi * (180 * t + 240 * np.sin(2 * np.pi * 9 * t) / (2 * np.pi * 9))) * np.exp(-t * 4.5)
def creak(d=0.35): t = t_(d); return bp(np.sign(np.sin(2 * np.pi * (60 + 140 * t) * t)) * 0.5 + 0.2 * rng.standard_normal(len(t)), 300, 2400) * env(d, 0.03, 0.1)
def wind(d): t = t_(d); return bp(rng.standard_normal(len(t)), 250, 1800) * env(d, 0.25, 0.4) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))
for c in cuts:
    if 0.1 < c < 15.0: put(whoosh(0.24), c - 0.12, 0.035, pan=rng.uniform(-.4, .4))
put(crackle(0.4), 0.02, 0.05, pan=0.3)
put(paper(0.14), 1.0, 0.05, pan=0.2); put(paper(0.12), 1.25, 0.04, pan=0.2)
put(bell(1760), wd(2, 4) + 0.35, 0.025)
for k in range(5): put(cricket(), wd(3, 2) - 0.05 + k * 0.3, 0.012, pan=0.5)
put(thud(), wd(3, 5) + 0.05, 0.10); put(click(900, 0.05), wd(3, 5) + 0.05, 0.05)
put(creak(0.3), wd(4, 2) - 0.05, 0.05)
put(boing(0.7), 9.05, 0.06); put(whoosh(0.5), 9.28, 0.06); put(thud(), 9.28, 0.08)
put(wind(2.2), 10.08, 0.035)
for k in range(10): put(tick(k % 2 == 0), 10.32 + k * 0.11, 0.02)
put(beep(1320, 0.18), 11.42, 0.02)
put(sweep(400, 1400, 1.2), 12.4, 0.012)
put(blip(900, 0.08), 15.2, 0.03); put(click(600, 0.04), 15.32, 0.05)

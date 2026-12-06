# xr045 (cartoon, X-Ray Everyday): you walk into the kitchen and forget why. Fridge hum in the kitchen, a cartoon "huh" blip
# on the empty bubble, a VHS rewind squeal into the living room, a pop when the ketchup bubble appears, footsteps on the
# walk, a soft door-frame chime, the X-ray zap + hum for the scene cards, a clapper clack on "end of a scene", a sad deflate
# for "left behind", lab footsteps and a rising bar sweep, the fridge door thunk and a bright "ding" for KETCHUP.
def st(i): return tm["sentences"][i - 1]["start"]
MUSIC.update(tension_start=st(5) - 0.2, tension_len=st(8) - st(5), resolve=st(10) - 0.2, dip=st(5) - 0.3, dip_w=0.5)
def fhum(d): t = t_(d); return (np.sin(2 * np.pi * 60 * t) * 0.6 + np.sin(2 * np.pi * 120 * t) * 0.3) * env(d, 0.2, 0.3) * 0.4
def rewind(): t = t_(0.6); f = 300 + 2400 * t / 0.6; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.6, 0.02, 0.15) * (0.6 + 0.4 * (np.sin(2 * np.pi * 40 * t) > 0))
def popp(): t = t_(0.09); return np.sin(2 * np.pi * (700 - 3000 * t) * t) * np.exp(-t * 60)
def step(): t = t_(0.08); return lp(rng.standard_normal(len(t)), 600) * np.exp(-t * 60) * 1.5
def clack(): t = t_(0.12); return hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 70) * 2
put(fhum(st(3) - 0.1), 0.0, 0.01)
put(blip(900), 0.15, 0.012); put(blip(700), wd(2, 5) + 0.05, 0.014)
put(rewind(), st(3) - 0.05, 0.03); put(popp(), wd(3, 5) - 0.2, 0.05)
for i in range(7): put(step(), st(4) + 0.4 + i * 0.28, 0.03)
put(bell(1760), wd(4, 4), 0.012)
put(zap(0.5), st(5) + 0.02, 0.045); put(hum(st(6) - st(5)), st(5) + 0.15, 0.01); put(clack(), wd(5, 7), 0.04)
put(sweep(600, 250, 0.6), wd(6, 4), 0.012)
for i in range(8): put(step(), st(7) + 0.4 + i * 0.3, 0.022)
put(sweep(300, 1100, 0.7), wd(7, 8), 0.014)
for c in cuts:
    if 0.1 < c < TOT - 1 and abs(c - st(5)) > 0.2 and abs(c - st(3)) > 0.2: put(whoosh(0.2), c - 0.1, 0.02, pan=rng.uniform(-.4, .4))
put(thud(), st(10) - 0.2, 0.03); put(bell(2093), wd(10, 0) + 0.02, 0.016); put(bell(2637), wd(10, 0) + 0.2, 0.012)
put(fhum(TOT - st(9) - 0.3), st(9), 0.008)

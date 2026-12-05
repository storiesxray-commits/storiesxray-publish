# xr037 (HyperFrames, X-Ray Everyday): missed the bus by two seconds. Night street: diesel idle + air-brake hiss as the
# doors shut, running sneakers, the bus pulls away (engine fades into the distance), a palm slap on the glass on "door!",
# then time freezes: the X-ray optical zap (brand signature) + a rewind sweep into the replay, rising blips as the
# "replay volume" bars climb, a fast clock tick spin for "twenty minutes", a near-silent beat before "Nothing to replay"
# with the signature chime, a soft stadium murmur + bright ding for bronze, and the same bus roaring past at the end.
MUSIC.update(tension_start=wd(3, 0) - 0.2, tension_len=9.0, resolve=wd(6, 2) - 0.05, dip=wd(6, 2) - 0.32, dip_w=0.3)
def engine(d, f=48): t = t_(d); return (lp(np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + 0.6 * rng.standard_normal(len(t)), 260) * env(d, 0.05, 0.4))
def airbrake(d=0.6): t = t_(d); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 4) * env(d, 0.005, 0.2)
def step(): t = t_(0.08); return lp(rng.standard_normal(len(t)), 1100) * np.exp(-t * 50) * 1.4
def slap(): t = t_(0.25); return (bp(rng.standard_normal(len(t)), 300, 3500) * np.exp(-t * 35) * 1.6 + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 25))
def murmur(d): t = t_(d); return bp(rng.standard_normal(len(t)), 300, 1600) * env(d, 0.4, 0.5) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
for c in cuts:
    if 0.1 < c < TOT - 1 and abs(c - 5.4) > 0.2 and abs(c - 7.9) > 0.2: put(whoosh(0.22), c - 0.11, 0.022, pan=rng.uniform(-.4, .4))
put(airbrake(0.55), 0.0, 0.03, pan=0.3)
put(engine(3.0), 0.0, 0.05, pan=0.35)
for k in range(5): put(step(), 0.06 + k * 0.19, 0.035, pan=-0.3)
put(engine(1.6, 42) * np.linspace(1, 0.2, int(48000 * 1.6)), 1.62, 0.045)
put(slap(), wd(2, 3) - 0.02, 0.08); put(glass(), wd(2, 3), 0.025)
put(zap(0.55), 5.4, 0.05); put(sweep(2200, 300, 0.45), 5.45, 0.025)       # time freezes, X-ray scan (signature)
put(sweep(300, 900, 0.35), 7.9, 0.015)
for k in range(5): put(blip(700 + k * 220, 0.08), 8.05 + 0.15 + k * 0.32, 0.02)
put(sweep(400, 1500, 1.2), 9.0, 0.012)
for k in range(16): put(tick(k % 2 == 0), wd(5, 6) - 0.2 + k * 0.06, 0.012)
put(bell(1760), wd(6, 2) - 0.02, 0.018); put(zap(0.4), wd(6, 2) - 0.26, 0.02)  # reveal: signature chime
put(murmur(1.2), 16.22, 0.012)
put(bell(1318), wd(7, 2), 0.016); put(bell(1976), wd(7, 2) + 0.12, 0.01)
put(whoosh(0.5), 20.3, 0.018)

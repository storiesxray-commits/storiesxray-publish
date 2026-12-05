# xr040 (cartoon, X-Ray Everyday): the dream vacation vs the real one. Gulls and a bright sparkle on the dream beach,
# a thunder crack and rain bed when she actually arrives, a gust under "SIDEWAYS", time freezes (zap + hum, the rain
# stops), a film-projector rattle for the highlight reel with a scissor snip on the rain frame, bike bells on the road,
# a soggy low thud for "during", a warm rising sweep for "a month later", a party horn-ish bell pair on "EVER", and a
# soft chime when we fly back into the dream photo (loop).
MUSIC.update(tension_start=wd(3, 0), tension_len=12.0, resolve=wd(9, 0) - 0.2, dip=wd(3, 2) - 0.3, dip_w=0.5)
def rainbed(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1500, 7000) * env(d, 0.4, 0.4) * 0.5
def gust(): t = t_(1.0); return bp(rng.standard_normal(len(t)), 200, 1200) * np.sin(np.pi * t / 1.0) ** 2 * 1.2
def thunder(): t = t_(1.6); return lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 2.2) * 3
def rattle(d): t = t_(d); return hp(rng.standard_normal(len(t)), 2000) * (np.sin(2 * np.pi * 24 * t) > 0.3) * env(d, 0.05, 0.1) * 0.6
def snip(): t = t_(0.1); return hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 80) * 1.8
def gull(): t = t_(0.5); f = 1800 - 900 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.5, 0.03, 0.2) * (np.sin(2 * np.pi * 9 * t) > -0.5) * 0.5
for c in cuts:
    if 0.1 < c < TOT - 1: put(whoosh(0.22), c - 0.11, 0.025, pan=rng.uniform(-.4, .4))
put(gull(), 0.3, 0.012, pan=-0.4); put(gull(), 1.4, 0.01, pan=0.4); put(bell(1568), wd(1, 4), 0.014)
put(bell(2093), wd(2, 0) + 0.05, 0.012)
put(thunder(), wd(3, 3) - 0.1, 0.06); put(rainbed(wd(5, 0) - wd(3, 3) + 0.1), wd(3, 3), 0.03)
put(gust(), wd(4, 3) - 0.2, 0.045)
put(zap(0.5), wd(5, 0) + 0.05, 0.045); put(hum(wd(7, 0) - wd(5, 0) - 0.2), wd(5, 0) + 0.15, 0.012)
put(rattle(wd(7, 0) - 0.3 - wd(6, 0)), wd(6, 0), 0.02); put(snip(), wd(6, 7) - 0.05, 0.05)
put(bell(2349), wd(7, 1), 0.012); put(bell(2637), wd(7, 1) + 0.25, 0.01)
put(rainbed(wd(9, 0) - 0.2 - wd(8, 0)), wd(8, 0), 0.025); put(boom(0.4), wd(8, 2), 0.03)
put(sweep(400, 1500, 0.6), wd(9, 3) - 0.2, 0.022)
put(bell(1318), wd(10, 2) + 0.05, 0.015); put(bell(1760), wd(10, 2) + 0.2, 0.012)
put(whoosh(0.6), wd(11, 6) - 0.3, 0.04); put(bell(1760), wd(11, 6) + 0.1, 0.012); put(bell(2349), wd(11, 6) + 0.3, 0.009)

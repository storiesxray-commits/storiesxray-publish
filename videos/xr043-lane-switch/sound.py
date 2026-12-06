# xr043 (cartoon, X-Ray Everyday): you switched lanes, yours stopped. Freeway bed with engine rumble, blinker ticks on the
# lane change (and again at the very end = loop), a brake squeal on "stopped", the old lane whooshing past on "Flying",
# a horn honk + thud under "come ON", the X-ray zap and hum, three quick passing swishes with mint blips 1-2-3, one slow
# long swish for "takes forever", bar-chart ticks, a 1999 projector rattle in the classroom, chair creaks as hands go up,
# a deflated sigh tone for "for nothing", and the minivan's blinker + a soft honk when it slides back in front.
def st(i): return tm["sentences"][i - 1]["start"]
MUSIC.update(tension_start=st(4) - 0.3, tension_len=st(10) - st(4), resolve=st(10) - 0.2, dip=st(4) - 0.35, dip_w=0.5)
def road(d): t = t_(d); return lp(rng.standard_normal(len(t)), 260, 3) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t)) * env(d, 0.3, 0.4) * 2.2
def squeal(): t = t_(0.7); f = 2300 - 500 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.7, 0.03, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
def horn(d=0.45): t = t_(d); return (np.sign(np.sin(2 * np.pi * 392 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 494 * t)) * 0.5) * env(d, 0.01, 0.06) * 0.35
def rattle(d): t = t_(d); return hp(rng.standard_normal(len(t)), 2200) * (np.sin(2 * np.pi * 24 * t) > 0.3) * env(d, 0.1, 0.2) * 0.5
def creak(): t = t_(0.18); return bp(rng.standard_normal(len(t)), 600, 1800) * np.exp(-t * 18) * 0.8
put(road(st(4) - 0.1), 0.0, 0.02); put(road(TOT - st(10) - 1.3), st(10) - 0.1, 0.016)
for i in range(4): put(tick(i % 2 == 0), 0.05 + i * 0.385, 0.03)
put(squeal(), wd(1, 6) - 0.25, 0.012)
for k in range(3): put(whoosh(0.35), wd(2, 3) - 0.3 + k * 0.32, 0.03, pan=rng.uniform(-.5, .2))
put(horn(), wd(3, 2) - 0.05, 0.022); put(thud(), wd(3, 2) + 0.02, 0.04)
for c in cuts:
    if 0.1 < c < TOT - 1 and abs(c - st(4)) > 0.2 and abs(c - st(10)) > 0.2: put(whoosh(0.2), c - 0.1, 0.02, pan=rng.uniform(-.4, .4))
put(zap(0.5), st(4) + 0.02, 0.045); put(hum(st(8) - st(4) - 0.3), st(4) + 0.15, 0.01)
for j, tt in enumerate([0.35, 0.9, 1.5]): put(whoosh(0.18), st(4) + tt, 0.03, pan=-0.3); put(blip(1300 + 260 * j), st(4) + tt + 0.1, 0.02)
put(whoosh(1.9), st(5) + 0.1, 0.022, pan=0.3); put(blip(900), st(5) + 0.35, 0.02)
for j in range(3): put(tick(), wd(7, 0) + j * 0.12, 0.02); put(tick(False), wd(7, 2) + j * 0.12, 0.02)
put(sweep(300, 900, 0.5), wd(7, 4) - 0.2, 0.015); put(sweep(300, 600, 1.0), wd(7, 4) - 0.1, 0.012)
put(rattle(st(10) - st(8) - 0.2), st(8) + 0.05, 0.018)
for j in range(7): put(creak(), wd(9, 0) - 0.1 + j * 0.16, 0.02)
put(bell(1760), wd(9, 1) + 0.2, 0.012)
put(sweep(500, 220, 0.7), wd(10, 0), 0.012)
for i in range(6): put(tick(i % 2 == 0), wd(11, 1) - 1.0 + i * 0.385, 0.022)
put(horn(0.25), wd(11, 5) + 0.1, 0.012)
for i in range(3): put(tick(i % 2 == 0), TOT - 1.15 + i * 0.385, 0.009)

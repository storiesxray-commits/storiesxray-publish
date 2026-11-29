# xr034 (cartoon, USELESS FACTS chain, two voices): Gary upstairs buys a 48-pack every Saturday and never opens one.
# A store "ding" + plastic crinkle on "On sale!", a weekly thump per pack (faster and faster through the year), a low creak
# under the weight, a clock ticking at 3 AM, the whisper, then the crack, a soft-but-big avalanche of rolls, and quiet.
MUSIC.update(tension_start=12.0, tension_len=11.0, resolve=None, dip=22.6, dip_w=0.5)
def crinkle(d=0.35): t = t_(d); return hp(rng.standard_normal(len(t)), 2500) * (rng.random(len(t)) > 0.55) * env(d, 0.01, 0.15)
def creak(d=0.8): t = t_(d); return bp(np.sign(np.sin(2 * np.pi * (45 + 60 * t) * t)) * 0.5 + 0.2 * rng.standard_normal(len(t)), 200, 1800) * env(d, 0.1, 0.3)
def crack(): t = t_(0.5); return (bp(rng.standard_normal(len(t)), 800, 6000) * np.exp(-t * 18) * 2 + np.sin(2 * np.pi * (90 * t - 70 * t * t)) * np.exp(-t * 9))
def softthud(): t = t_(0.25); return lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 20) * 2
for c in cuts:
    if 0.1 < c < 22.5: put(whoosh(0.22), c - 0.11, 0.03, pan=rng.uniform(-.4, .4))
put(bell(1568), 0.05, 0.02); put(bell(2093), 0.2, 0.015); put(crinkle(0.4), 0.3, 0.05)
for k in range(5): put(softthud(), 1.0 + k * 0.9 if k < 2 else 5.9 + (k - 2) * 0.45, 0.05)
for k in range(28): put(softthud(), wd(4, 0) + 3.2 * (k / 28) ** 0.8, 0.035, pan=rng.uniform(-.3, .3))
put(creak(1.2), wd(5, 2), 0.05); put(creak(1.0), wd(8, 2) - 0.1, 0.06)
for k in range(6): put(tick(k % 2 == 0), wd(9, 0) - 0.4 + k * 0.5, 0.02)
put(crinkle(0.3), wd(9, 3) + 0.45, 0.04)
put(crack(), wd(10, 0) - 0.12, 0.16); put(boom(1.2), wd(10, 0) - 0.1, 0.09)
for k in range(30): put(softthud(), wd(10, 0) + 0.1 + k * 0.03 + rng.uniform(0, 0.05), 0.04, pan=rng.uniform(-.5, .5))
put(bell(1568), wd(12, 0) + 0.05, 0.012)

# xr067 "Inside the Lock". Everything is heard from inside the metal: her world is outside and muffled. Music: a slow clockwork of four notes, minor, opens to major when the print is made on purpose.
MUSIC.update(tension_start=10.0, tension_len=22.0, resolve=wd(14, 4), dip=wd(14, 0) - .15, dip_w=.5, gain=1.15, sfx_duck=1.0, sting_gain=.62, mute=[(56.9, 59.9)], motif=dict(start=0.0, bpm=56, minor=[220.0, 329.63, 261.63, 440.0, 329.63, 246.94, 293.66, 329.63], major=[220.0, 329.63, 277.18, 440.0, 329.63, 277.18, 369.99, 440.0], gain=.8))
def metal(fs, d=.5, k=9): t = t_(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * (k + i * 5)) / (1 + i * .5) for i, f in enumerate(fs)) * np.minimum(1, t / .0015)
def scrape(d=.7): t = t_(d); r = rng.standard_normal(len(t)); g = np.clip(np.sin(2 * np.pi * (17 + 9 * t / d) * t), 0, 1) ** 3; return (bp(r, 1800, 6200) * (.35 + g) + .5 * bp(r, 420, 900)) * np.sin(np.pi * np.minimum(1, t / d * 1.02)) ** .7
def clunk(): t = t_(.42); a = metal([146, 233, 391, 1240, 2210], .42, 13); a[:int(SR * .02)] += .5 * bp(rng.standard_normal(int(SR * .02)), 700, 5000); return a + .8 * np.sin(2 * np.pi * (92 * t - 50 * t * t)) * np.exp(-t * 16)
def pins(at, n=5, g=.018):
    for q in range(n): put(metal([1650 + 190 * q, 3300 + 300 * q], .12, 40), at + .055 * q, g, pan=-.3 + .15 * q)
def out(d): return lp(under(d), 700) * .5 + .12 * bp(rng.standard_normal(int(SR * d)), 500, 1500) * env(d, .4, .4)
def press(): t = t_(.5); return lp(rng.standard_normal(len(t)), 260, 3) * 5 * np.sin(np.pi * np.minimum(1, t / .32)) ** 1.5 * (t < .32) + .7 * np.sin(2 * np.pi * (74 * t - 40 * t * t)) * np.exp(-t * 10) * np.minimum(1, t / .05)
def tack(d=.34): t = t_(d); return bp(rng.standard_normal(len(t)), 700, 3600) * np.clip(np.sin(2 * np.pi * (30 + 90 * t / d) * t), 0, 1) ** 2 * np.exp(-t * 6)
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3000) * np.sin(np.pi * t / d) ** 2
def gas(d): t = t_(d); return bp(rng.standard_normal(len(t)), 260, 2400) * (.8 + .2 * np.sin(2 * np.pi * 11 * t)) * env(d, .02, .3)
def flame(): t = t_(.5); return lp(rng.standard_normal(len(t)), 500) * 2.5 * np.exp(-t * 9) * np.minimum(1, t / .012)
def rail(d):
    y = lp(rng.standard_normal(int(SR * d)), 170, 3) * 3 * env(d, .5, .5)
    for k in np.arange(.2, d - .4, .78):
        for q in (0, .13): h = metal([210, 340, 880], .16, 30) * .5 + thump(62, .16); i = int((k + q) * SR); y[i:i + len(h)] += h[:len(y) - i] * .6
    return y
# 1. inside the lock: key in, turn, out; she doubts; the key again
put(out(cuts[0]), 0, .016); put(scrape(.62), 0, .034); pins(.12); put(sweep(300, 900, .7), 0, .006); put(clunk(), .62, .060); put(scrape(.40), 2.12, .020); put(cloth(), 3.3, .012)
for k in (wd(2, 3) - .42, wd(3, 1) + .30, wd(8, 1) + .35): put(sweep(300, 900, .6), k, .005); put(sweep(900, 300, .6), k + 1.15, .004)
r2 = wd(3, 1) - .55; put(scrape(.7), r2, .026); pins(r2 + .3, g=.013); put(clunk(), r2 + 1.05, .050); put(scrape(.5), wd(3, 6) + .5, .016); put(sweep(60, 88, cuts[0] - wd(4, 0)), wd(4, 0), .012)
# 2. the wax: one press, then the same place four times
P = [wd(5, 11) - .05, wd(6, 0) + .12, wd(6, 0) + .76, wd(6, 0) + 1.28, wd(6, 0) + 1.86]
for i, p in enumerate(P): put(press(), p - .28, .085 - .008 * i); put(tack(), p + .10, .030 - .003 * i); put(metal([520, 830, 1310], .7, 5), p + .16, .010)
# 3. the stove through the hole, on and on
k = wd(7, 6); put(click(1500, .04), k - .1, .024); put(flame(), k, .055)
put(gas(cuts[2] - k), k, .011); put(under(cuts[3] - cuts[2]), cuts[2], .010); put(sweep(330, 110, 1.9), wd(7, 21), .010)
# 4. the door closes on the moment nobody remembers
put(out(cuts[4] - cuts[3]), cuts[3], .014); put(cloth(.5), cuts[3] + .4, .012); put(sweep(210, 260, .9) * .6 + cloth(.9)[:int(SR * .9)] * .3, cuts[4] - 2.2, .010); put(clunk(), cuts[4] - .34, .050); put(thud(), cuts[4] - .34, .030)
# 5. the key turns over the wax and never touches it: clockwork, no press
for k in np.arange(cuts[4], cuts[5], .32): put(metal([1900, 2800], .06, 70), k, .009, pan=.2 * np.sin(k * 5))
put(clunk(), wd(9, 9) + .5, .026)
# 6. her again, then the name
put(out(cuts[6] - cuts[5]), cuts[5], .014)
# 7. the tunnel
put(rail(cuts[7] - cuts[6] + .4), cuts[6] - .4, .030); put(whoosh(.7), cuts[6] - .45, .020); put(cloth(.4), wd(12, 3) - .5, .016); put(bell(1318.5), wd(12, 3) + .3, .016); put(sweep(300, 90, 1.5), wd(12, 8), .016)
for k in range(20): put(metal([420, 640], .10, 45), wd(12, 19) + .03 * k, .012, pan=(-.6 if k % 2 else .6))
for k in range(17): put(bell(880 * 2 ** (k / 24))[:int(SR * .4)] * env(.4, .001, .25), wd(12, 23) + .10 * k + .1, .0065, pan=(-.5 if k % 2 else .5))
put(out(cuts[8] - cuts[7]), cuts[7], .014)
# 8. one press on purpose
q = wd(14, 1) + .05; put(press(), q - .30, .120); put(boom(1.3), q, .020); put(sweep(500, 160, 1.0), wd(14, 2), .012); put(tack(.5), wd(14, 4) + .15, .030); put(bell(1318.5), wd(14, 3), .012)
put(out(TOT - cuts[9]), cuts[9], .004); put(scrape(.16), cuts[9] + .02, .020); put(clunk(), cuts[9] + .17, .075); put(thud(), cuts[9] + .17, .03); put(sweep(900, 300, .8), TOT - .95, .005)

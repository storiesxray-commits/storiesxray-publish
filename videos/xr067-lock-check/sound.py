# xr067 "Inside the Lock". Everything is heard from inside the metal: her world is outside and muffled. Music: a slow clockwork of four notes, minor, opens to major when the print is made on purpose.
MUSIC.update(tension_start=10.0, tension_len=22.0, resolve=wd(14, 4), dip=wd(14, 0) - .15, dip_w=.5, gain=1.15, sfx_duck=1.0, sting_gain=.62, mute=[(wd(15, 0) - .55, TOT + .5)], motif=dict(start=0.0, bpm=56, minor=[220.0, 329.63, 261.63, 440.0, 329.63, 246.94, 293.66, 329.63], major=[220.0, 329.63, 277.18, 440.0, 329.63, 277.18, 369.99, 440.0], gain=.8))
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
# cuts: 0 wax · 1 stove · 2 worn print · 3 her hand · 4 the door · 5 key over the wax · 6 the name · 7 tunnel · 8 her arm · 9 last press · 10 locked
def scan(t, d=.6, g=.005): put(sweep(300, 900, d), t, g)
def rise(t, d=.6, g=.004): put(sweep(900, 300, d), t, g)
def dive(c, back=False): put(whoosh(.7) if not back else whoosh(.7)[::-1], c - .60, .020); put(boom(.9), c - .06, .008)      # the lens goes through the hole
def mark(t, k): put(bp(rng.standard_normal(int(SR * .07)), 1500, 5200) * env(.07, .004, .05), t, .016, pan=-.5 + .05 * k)      # a nail on brass
# 1. inside the lock: key in, turn, out; she doubts; the X-ray looks again; the key again
put(out(cuts[0]), 0, .016); put(scrape(.62), 0, .034); pins(.12); scan(0, .5); put(clunk(), .60, .060); rise(1.45); put(scrape(.40), 2.12, .020); put(cloth(), 3.3, .012)
r2 = wd(3, 1) - .55; scan(wd(2, 3) - .42); rise(wd(2, 3) + .75); put(scrape(.7), r2, .026); pins(r2 + .3, g=.013); put(clunk(), r2 + 1.05, .040); scan(wd(3, 1) + .30); put(scrape(.5), wd(3, 6) + .7, .016); put(sweep(420, 170, 1.4), wd(3, 5), .008); rise(wd(4, 2) - .3); dive(cuts[0])
# 2. the wax: one press, then the same place four times
p0 = wd(6, 0) + .12; P = [wd(5, 12) - .05, p0, p0 + .64, p0 + 1.16, p0 + 1.74]
for i, p in enumerate(P): put(press(), p - .28, .085 - .008 * i); put(tack(), p + .10, .030 - .003 * i); put(metal([520, 830, 1310], .7, 5), p + .16, .010)
scan(wd(5, 14) + .1, .85, .006)
# 3. the stove catches fire on "tested"; every look is a scratch in the brass
k = wd(7, 1); put(click(1500, .04), k - .1, .024); put(flame(), k, .055); put(gas(cuts[2] - k), k, .011)
c0, c1 = wd(7, 6) - .05, wd(7, 11) + .15
for i in range(20): mark(c0 + (c1 - c0) * (i + .3) / 20, i)
dive(cuts[2]); put(under(cuts[3] - cuts[2]), cuts[2], .010); put(bell(1318.5), wd(7, 16), .008)
for i in range(4): put(bell(990 - 60 * i)[:int(SR * .5)], wd(7, 20) + .20 * i, .006, pan=-.4 + .25 * i)
put(sweep(330, 110, 1.9), wd(7, 21), .010); dive(cuts[3], True)
# 4. her hand on the lock again, then the door closes on the moment nobody remembers
put(out(cuts[5] - cuts[3]), cuts[3], .014); put(cloth(.7), cuts[3] + .3, .018); put(scrape(.35), wd(8, 2) - .1, .018); scan(wd(8, 2) - .35); put(sweep(400, 120, 1.0), wd(8, 3), .008); put(cloth(.5), cuts[4] + .3, .012)
put(sweep(210, 260, .9) * .6 + cloth(.9)[:int(SR * .9)] * .3, cuts[5] - 1.7, .010); put(thud(), cuts[5] - .55, .022); dive(cuts[5])
# 5. the key turns over the wax and never touches it: clockwork, no press; then one careless touch that does not hold
for k in np.arange(cuts[5] + .2, wd(9, 14), .32): put(metal([1900, 2800], .06, 70), k, .009, pan=.2 * np.sin(k * 5))
put(clunk(), wd(9, 9) + .25, .022); put(cloth(.5), wd(9, 14) + .2, .010); scan(wd(9, 15), .8); q = wd(10, 6) - .10; put(press(), q - .28, .030); put(tack(), q + .10, .012); put(sweep(500, 260, .7), q + .3, .005); dive(cuts[6], True)
# 6. her, then the name; twenty marks go and one stays
put(out(cuts[7] - cuts[6]), cuts[6], .014); w0 = wd(11, 6); w1 = wd(11, 9) + .25
for i in range(19): mark(w0 + (w1 - w0) * (i + .5) / 19, 19 - i)
put(bell(1318.5), w1, .012); dive(cuts[7])
# 7. the tunnel
put(rail(cuts[8] - cuts[7] + .4), cuts[7] - .4, .030); put(cloth(.4), wd(12, 3) - .5, .016); put(bell(1318.5), wd(12, 3) + .3, .016); put(sweep(300, 90, 1.5), wd(12, 8), .016)
for k in range(20): put(metal([420, 640], .10, 45), wd(12, 19) + .03 * k, .012, pan=(-.6 if k % 2 else .6))
for k in range(17): put(bell(880 * 2 ** (k / 24))[:int(SR * .4)] * env(.4, .001, .25), wd(12, 23) + .10 * k + .1, .0065, pan=(-.5 if k % 2 else .5))
# 8. her arm goes to the lock; the voice opens from the hole
put(out(cuts[9] - cuts[8]), cuts[8], .014); put(cloth(.6), cuts[8] + .3, .018); put(metal([1450, 2300], .25, 14), wd(13, 5), .010); put(sweep(300, 90, 1.3), wd(13, 7), .014); dive(cuts[9])
# 9. one press on purpose
q = wd(14, 1) + .05; put(press(), q - .30, .120); put(boom(1.3), q, .020); put(bell(1318.5), wd(14, 3), .012); put(sweep(500, 160, 1.0), wd(14, 2), .012); put(tack(.5), wd(14, 4) + .15, .030)
# 10. the bolt, the door, nobody
put(out(TOT - cuts[10]), cuts[10], .004); put(scrape(.16), cuts[10] + .10, .020); put(clunk(), cuts[10] + .25, .075); put(thud(), cuts[10] + .25, .03); put(thud(), TOT - .75, .012); rise(TOT - .95, .8)

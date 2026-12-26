# xr067 V4: a quiet hallway behind a wooden door. Every check is one photo: glass-like slide and a small knock. The pile gets muffled; when it is pulled aside the room opens. Music: slow four-note clockwork, minor, opens to major at the last "Locked."
SAY = wd(8, 14); MUSIC.update(tension_start=8.0, tension_len=20.0, resolve=SAY, dip=SAY - .5, dip_w=.5, gain=1.1, sfx_duck=1.0, sting_gain=.62, mute=[(SAY - .55, SAY + .9)], motif=dict(start=0.0, bpm=60, minor=[220.0, 329.63, 261.63, 440.0, 329.63, 246.94, 293.66, 329.63], major=[220.0, 329.63, 277.18, 440.0, 329.63, 277.18, 369.99, 440.0], gain=.8))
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
def scan(t, d=.6, g=.005): put(sweep(300, 900, d), t, g)
def rise(t, d=.6, g=.004): put(sweep(900, 300, d), t, g)
def photo(t, i=0, g=1.):      # falls through the air, lands flat, rings a little like thin acrylic
    put(whoosh(.34), t - .36, .012 * g, pan=.15 * np.sin(i * 2)); put(metal([2150 + 60 * (i % 5), 3480, 5200], .16, 34), t, .010 * g, pan=.2 * np.sin(i * 2)); put(thump(150 - 3 * i, .10), t, .026 * g)
def slide(d=.9): t = t_(d); return bp(rng.standard_normal(len(t)), 1200, 5200) * np.sin(np.pi * np.minimum(1, t / d)) ** 1.6
# the room, and her outside
put(out(wd(3, 1)), 0, .012)
# 1. the X-ray comes down and shows the bolt in and out at once: is it locked?
scan(0, .9, .008); put(metal([1650, 3300], .14, 30), .75, .012); rise(1.7, .8, .006); put(click(700, .05), .72, .012)
for q, g in [(.46, .040), (1.20, .046), (wd(1, 5) + .12, .050)] + [(wd(2, 7) + .30 + .32 * i, .028) for i in range(4)]: put(clunk(), q, g, pan=.12)      # the bolt: in, out, stuck half way
# 2. she checks, and checks again: a shadow, the lock, the X-ray
put(cloth(.6), wd(2, 5) - .3, .014); put(cloth(.5), wd(2, 8) - .1, .012); scan(wd(2, 7) + .05); put(click(1200, .05), wd(2, 9), .014); rise(wd(2, 11) - .4); put(sweep(330, 150, 1.4), wd(2, 14), .008)
# 3. every look is a photo
LK = [wd(3, 5) + .10, wd(3, 13) + .02, wd(3, 14) + .55, wd(3, 16) + .30] + list(wd(4, 1) + np.cumsum([0, .36, .32, .28, .25, .22, .20, .18, .17, .16, .16]))
for i, q in enumerate(LK): photo(q, i, 1.25 if i < 3 else 1 - .03 * i)
put(under(wd(5, 0) - wd(4, 6)), wd(4, 6), .010)
# 4. the stove
S0 = wd(5, 0) - .36; photo(S0 + .1, 3, 1.4); t0 = wd(5, 5); put(gas(t0 - S0 - .1), S0 + .1, .013); put(click(900, .06), t0 - .30, .018); put(clunk(), t0 + .02, .034); put(flame(), t0 - .05, .035)
for i in range(8): photo(wd(5, 7) + .02 + .17 * i, i + 4, .75)
put(bell(1318.5), wd(5, 13), .012); put(sweep(360, 140, 1.4), wd(5, 15), .009)
# 5. they fall, the pile is pulled aside, and there is the door
F0 = wd(6, 0) - .75; P0 = wd(6, 0) + .25; put(slide(.9), F0, .020); put(whoosh(.8), F0, .016)
put(slide(1.1), P0, .034); [put(metal([2300 + 90 * i, 3900], .10, 40), P0 + .10 + .06 * i, .006, pan=-.1 - .05 * i) for i in range(12)]; T0 = wd(6, 8) - .35; scan(T0); put(clunk(), wd(6, 8) + .02, .040); put(bell(880), wd(6, 8), .010); rise(wd(7, 0) - .2); put(slide(.7), wd(7, 0) - .15, .014)
# 6. the key goes in behind the name; a hand points
LKT = wd(8, 3) + .02; put(scrape(.5), LKT - .75, .024); pins(LKT - .55, g=.010); put(clunk(), LKT + .02, .080); put(thud(), LKT + .02, .030); put(scrape(.4), LKT + .40, .018); P1 = wd(8, 5) + .10; put(cloth(.8), P1 - .75, .020); put(metal([1450, 2300], .25, 14), P1 + .22, .014); put(sweep(200, 260, .8), P1 - .6, .006)
# 7. "Locked.": one bolt, one photo
scan(SAY - .55, .5); put(bell(880), SAY + .05, .014); put(thud(), SAY + .03, .022); put(sweep(300, 90, 1.2), SAY, .012); photo(wd(9, 6) + .10, 0, 1.6); put(bell(1318.5), wd(9, 6) + .15, .012)
# 8. the photo is hers now: it goes with her
put(slide(.7), wd(10, 3) - .25, .014); put(out(TOT - wd(10, 3) + .5), wd(10, 3) - .5, .016)
for k in range(4): put(thump(95 - 4 * k, .12), wd(10, 3) + .15 + .52 * k, .020 * .78 ** k, pan=-.1)

put(slide(.5), wd(6, 12), .020); put(slide(.4), wd(5, 16), .018)      # the pile comes back over the lock; the photo loses its grip

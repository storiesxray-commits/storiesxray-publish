# xr064 "The Street of Years": the avenue has its own quiet air; every lit window is a small warm note, so 365 days sound like a chord and ten
# days like ten notes. Music stays out of the central question and falls silent just before 'end'.
_put = put
def put(x, t, g=1.0, pan=0.0): _put(x, t, g * 1.5, pan)
MUSIC.update(tension_start=6.7, tension_len=38.0, resolve=50.3, dip=52.95, dip_w=0.4, gain=1.55, sfx_duck=1.0, sting_gain=0.6,
             motif=dict(start=0.0, bpm=60, minor=[220.0, 329.63, 440.0, 523.25, 440.0, 329.63], major=[220.0, 329.63, 440.0, 554.37, 659.25, 554.37], gain=0.22))
def night(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 420, 3) * 2.4 + bp(rng.standard_normal(len(t)), 700, 1900) * .10) * env(d, .25, .3) * (1 + .25 * np.sin(2 * np.pi * .23 * t))
def flame(d): t = t_(d); x = bp(rng.standard_normal(len(t)), 900, 4200) * .10; k = rng.integers(0, len(t), int(d * 16)); c = np.zeros(len(t)); c[k] = rng.random(len(k)); return (x + hp(np.convolve(c, np.exp(-np.arange(240) / 28.), "same"), 1200) * .9) * env(d, .05, .2)
def note(f, d=1.1): t = t_(d); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * 2.01 * f * t)) * np.exp(-t * 4.2) * np.clip(t / .008, 0, 1)
def switch(): t = t_(.05); return hp(rng.standard_normal(len(t)), 1400) * np.exp(-t * 190) * .7 + np.sin(2 * np.pi * 310 * t) * np.exp(-t * 120)
def tape(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1200, 6500) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 62 * t))) * env(d, .04, .06)
def cloth(d=.35): t = t_(d); return bp(rng.standard_normal(len(t)), 500, 3000) * np.sin(np.pi * t / d) ** 2
def ring(): t = t_(1.25); return (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * .5 * env(1.25, .02, .06)
def sea(d): t = t_(d); return bp(rng.standard_normal(len(t)), 180, 1500) * env(d, .8, .5) * (.55 + .45 * np.sin(2 * np.pi * .31 * t - 1.2))
P5 = [440.0, 523.25, 587.33, 659.25, 783.99, 880.0]
# 1. her window: flames behind the glass, the night opens as the camera leaves
put(thump(46, .6), 0, .10); put(note(440), .02, .016); put(flame(2.2), 0, .030); put(night(3.7), 0, .012); put(whoosh(1.5), 1.15, .012); put(whoosh(.9), 2.55, .016)
# 2. Jess: sofa, cloth
put(cloth(), 3.68, .012); put(night(3.0), 3.65, .003); put(cloth(.5), 5.2, .006)
# 3. the full tower: a warm chord made of windows
put(whoosh(.35), 6.6, .012); put(night(4.7), 6.7, .008)
for k in range(9): put(note(P5[k % 6] * (1 if k < 6 else 2), 1.3), 9.95 + k * .115, .007, pan=-.4 + .1 * k)
# 4. the box: tape, palm; then the lights go out floor by floor
put(tape(.75), 11.52, .010); put(thud(), 12.57, .045); put(night(1.8), 13.2, .010); put(sweep(420, 110, 1.35), 13.45, .009)
for k in range(24): put(switch(), 13.45 + 1.3 * (k / 23.) ** .85, .012, pan=.3 * np.sin(k * 2.1))
put(thump(44, .8), 14.72, .09)
# 5. the son arrives: chair, hug; the camera leaves again
put(flame(2.4), 14.9, .024); put(cloth(.4), 15.0, .018); put(cloth(.5), 15.65, .016); put(night(6.4), 14.95, .010); put(whoosh(.8), 17.0, .014)
# 6. X-ray up the tower: ten notes for ten rooms; flight over the avenue
put(zap(1.45), 17.98, .012); put(sweep(220, 660, 1.45), 17.98, .005)
for k in range(10): put(note(P5[k % 6], .8), 18.13 + k * .125, .012, pan=-.35 + .07 * k)
put(whoosh(1.9), 19.55, .020); put(airin(1.7), 19.7, .010)
# 7. three hundred lights land, floor by floor; then nothing answers from the dark floors
put(airin(2.0), 21.35, .016)
for k in range(40): put(note(P5[k % 6] * (1 if k % 2 else .5), .5), 21.55 + 1.75 * (k / 39.) ** .85, .0065, pan=.4 * np.sin(k * 1.3))
put(thump(50, .7), 23.34, .08); put(night(1.9), 23.4, .012)
# 8. the central question: room tone only
put(cloth(.4), 25.24, .008); put(night(2.7), 25.2, .003)
# 9. the table: phones wake in a wave, choices land, 35 answers
put(under(8.0), 31.25, .006)
for k in range(10): put(blip(1050 + 45 * k, .06), 31.42 + k * .19, .009, pan=.3 * (-1) ** k)
put(whoosh(1.6), 34.2, .010)
for k in range(8): put(click(1500 + 90 * k, .03), 34.8 + k * .07, .010)
for k in range(18): put(note(P5[k % 6] * .5, .35), 36.5 + k * .042, .008)
put(thump(52, .5), 37.35, .06); put(whoosh(.9), 38.15, .008)
# 10. packing again
put(cloth(.6), 39.4, .014); put(cloth(.7), 40.5, .016); put(thump(60, .3), 41.5, .025)
# 11. a few weeks left: a slow clock, the change runs through the rows
put(under(6.3), 41.9, .006); put(whoosh(.5), 41.86, .008)
for k in range(12): put(tick(k % 2 == 0), 42.0 + k * .5, .008)
for k in range(26): put(note(P5[k % 6], .5), 43.05 + 1.5 * k / 25., .009, pan=.4 * np.sin(k))
put(thump(52, .6), 44.6, .06)
# 12. scan across her head, fall into the street
put(zap(.75), 48.6, .014); put(sweep(300, 900, .7), 48.62, .006); put(whoosh(.9), 49.5, .022)
# 13. endless street, then the sea
put(airin(2.6), 50.3, .012); put(sea(5.3), 51.9, .020)
# 14. the call: outgoing ring, connected; one more window
put(cloth(.35), 53.8, .012); put(ring(), 54.1, .007); put(blip(880, .08), 55.46, .010); put(blip(1320, .08), 55.56, .009)
put(switch(), 57.08, .020); put(note(554.37, .8), 57.1, .022); put(note(880, .7), 57.16, .014); put(sea(1.1), 56.9, .012)

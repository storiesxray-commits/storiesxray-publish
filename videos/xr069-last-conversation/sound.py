# xr069 "The Ember in Her Radio": quiet flat, one old radio. The radio almost finds a tune (four notes of ours); it plays for real only once, at 83.3.
# Music: the same four notes, slow piano in minor, major for the last visit.
MUSIC.update(tension_start=28.0, tension_len=40.0, resolve=105.9, dip=81.35, dip_w=.9, gain=1.75, sfx_duck=1.0, sting_gain=.62, motif=dict(start=0.0, bpm=50, minor=[293.66, 440.0, 349.23, 587.33, 440.0, 349.23, 261.63, 329.63], major=[293.66, 440.0, 369.99, 587.33, 440.0, 369.99, 293.66, 369.99], gain=.13))
_put = put
def put(x, at, g=.01, *a, **k): return _put(x, at, g * 1.45, *a, **k)
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3200) * np.sin(np.pi * t / d) ** 2 * (.65 + .35 * np.sin(2 * np.pi * 7 * t))
def room(d, g=.35): return under(d) * g
def breath(d=1.1): t = t_(d); return bp(rng.standard_normal(len(t)), 380, 1700) * np.sin(np.pi * t / d) ** 2
def radio_hiss(d): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 4600) * (.75 + .25 * np.sin(2 * np.pi * .7 * t + 1)) * env(d, .25, .25)
def birds(d):
    y = np.zeros(int(SR * d))
    for q in range(int(d * 2.2)):
        a = rng.uniform(0, max(.05, d - .3)); f = rng.uniform(2600, 4300); e = rng.uniform(.06, .13); t = t_(e); c = np.sin(2 * np.pi * (f * t + rng.uniform(-3500, 3500) * t * t)) * np.sin(np.pi * t / e) ** 2; i = int(a * SR); y[i:i + len(c)] += c[:len(y) - i] * rng.uniform(.3, 1)
    return y
def air(d): t = t_(d); return bp(rng.standard_normal(len(t)), 160, 900) * (.65 + .35 * np.sin(2 * np.pi * .4 * t)) * env(d, .25, .3)
def rain(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1200, 6500) * (.8 + .2 * np.sin(2 * np.pi * .9 * t)) * env(d, .35, .3)
def clockt(hi): return tick(hi) * .6 + lp(rng.standard_normal(len(t_(.04))), 900) * np.exp(-t_(.04) * 90)
def fil(d): t = t_(d); return (np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t) + .18 * np.sin(2 * np.pi * 400 * t)) * env(d, .5, .5)
def lampclick(): return click(1500, .04) + .6 * click(620, .05)[:len(click(1500, .04))]
def glasst(k=1.): f = (1900 + 900 * rng.random()) * k; t = t_(.22); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.32 * t)) * np.exp(-t * 32)
def tone1(f, d=.9): t = t_(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2 * f * t) + .15 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 3.0) * np.minimum(1, t / .012)
def tune(notes, step=.42, wob=0.):   # the radio's own melody, through a small old loudspeaker
    y = np.zeros(int(SR * (step * len(notes) + 1.0)))
    for q, f in enumerate(notes):
        t = t_(.95); c = sum(np.sin(2 * np.pi * f * k * t + wob * np.sin(2 * np.pi * 4.7 * t)) / k ** 1.3 for k in (1, 2, 3, 4, 5)) * np.exp(-t * 2.4) * np.minimum(1, t / .015); i = int(q * step * SR); y[i:i + len(c)] += c[:len(y) - i]
    return bp(y, 380, 3000)
def curtain(d=.7): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 5200) * np.sin(np.pi * t / d) ** 1.5 + .35 * hp(rng.standard_normal(len(t)), 5000) * (np.sin(2 * np.pi * 13 * t) > .6) * np.sin(np.pi * t / d)
def scan(d=.9): t = t_(d); f = 420 + 800 * (t / d); return (.32 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .45 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def pencil(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1800, 6000) * np.clip(np.sin(2 * np.pi * 2.6 * t) + .3 * np.sin(2 * np.pi * 7 * t), 0, 1) * env(d, .05, .1)
def step(): return thump(95, .14) * .8 + bp(rng.standard_normal(int(SR * .14)), 300, 1400) * np.exp(-t_(.14) * 34) * .5
NOTES = [293.66, 440.0, 369.99, 587.33]
def clocks(a, b, g=.012):
    q = a; k = 0
    while q < b: put(clockt(k % 2 == 0), q, g); q += .5; k += 1
# One film: the next place is always heard about .4 s before it is seen, and every crossing of the camera has its own soft air
def pas(at, d=.62, g=.020, up=True): t = t_(d); x = bp(rng.standard_normal(len(t)), 180, 1500) * np.sin(np.pi * t / d) ** 2; put(x, at - d * .55, g); put(sweep(95, 150, d) if up else sweep(150, 95, d), at - d * .55, g * .45)
# 1. the photo; through the hole there he is; her voice said it
put(room(4.7), 0, .010); put(paper(.34), .0, .050); put(paper(.2), .07, .030); put(air(2.2), .1, .008); put(radio_hiss(2.4), .05, .0045); pas(2.45, .8, .026); put(lampclick(), 3.02, .030); put(fil(1.5), 3.05, .007); put(breath(.8), 3.75, .012)
# 2. the call; the line crosses the wall
put(room(2.7), 4.4, .009); put(cloth(.4), 4.7, .018); put(bell(1174.66)[:int(SR * .5)] * env(.5, .001, .3), 6.44, .006); pas(7.02, .64, .024); put(zap(.3), 7.16, .008, pan=-.2)
# 3. her room, five minutes: he comes back into the photo
clocks(7.1, 11.5); put(radio_hiss(4.7), 6.75, .0055); put(lampclick(), 7.62, .032); put(fil(3.0), 7.7, .010); put(tune(NOTES[:3], .40, 1.2), 8.45, .013); put(sweep(210, 90, .7), 10.25, .010); put(lampclick(), 10.42, .020); put(paper(.25), 10.5, .012)
# 4. waiting for the answer; the window
put(room(3.2), 11.2, .009); put(cloth(.5), 12.0, .014); put(air(6.6), 13.8, .009); put(airin(1.1), 15.8, .012); put(tone1(587.33, 1.2), 16.23, .010); put(breath(1.0), 18.3, .014)
# 5. her lamp becomes the first of the 124
put(radio_hiss(3.4), 20.0, .004); put(lampclick(), 20.55, .022); put(fil(3.6), 20.6, .009); pas(23.42, .8, .024)
for k in range(48): put(glasst(1 + .002 * k), 23.98 + 1.36 * (k / 47.), .0046 + .003 * rng.random(), pan=.5 * np.sin(k * 2.1))
put(fil(10.0), 23.6, .005); put(tone1(587.33, 1.5), 27.19, .016); put(tone1(880, 1.4), 27.24, .009); put(glasst(1.2), 27.2, .014)
# 6. up, and down to eight
put(sweep(90, 150, 2.4), 28.3, .007)
for k in range(40): put(click(900 - 9 * k, .03), 30.80 + 1.12 * (k / 39.), .006, pan=.5 * np.sin(k * 1.7))
put(sweep(260, 85, 1.5), 30.75, .013)
# 7. the whisper; then daylight
put(room(2.4), 33.55, .007); put(cloth(.5), 35.2, .014); put(birds(2.6), 35.6, .007, pan=.3); put(air(2.5), 35.6, .012)
# 8. everybody who was not asked
pas(38.0, .8, .022); put(fil(4.6), 37.8, .005); put(sweep(80, 140, 3.0), 39.0, .007)
for k in range(70): put(glasst(.92), 39.6 + 2.5 * (k / 69.) ** .85, .0032 + .002 * rng.random(), pan=.8 * np.sin(k * 1.9))
put(birds(4.4), 42.4, .008, pan=-.3); put(air(4.4), 42.4, .012); put(paper(.3), 44.9, .026); put(paper(.2), 45.3, .018); pas(46.6, .8, .022)
# 9. 279 lights, and the tide
for k in range(80): put(glasst(1.05), 46.72 + 2.1 * (k / 79.) ** .92, .0038 + .0025 * rng.random(), pan=.6 * np.sin(k * 1.3))
put(fil(8.0), 46.4, .005); put(tone1(440, 1.2), 48.85, .010)
for k in range(46): put(click(820 - 5 * k, .03), 51.0 + 1.12 * (k / 45.), .005, pan=-.6 + 1.2 * k / 45.)
put(sweep(240, 120, 1.3), 51.0, .010); put(tone1(369.99, 1.6), 53.57, .013); put(tone1(554.37, 1.5), 53.62, .008); pas(54.55, .8, .020)
# 10. six months at the window
put(curtain(.8), 54.5, .024); put(air(2.8), 54.1, .012); put(birds(1.5), 55.6, .007)
# 11. the shelf: one note each, five minutes, and twenty months in one band of sun
put(room(9.6), 56.8, .008); put(clockt(1), 57.6, .008)
for q, f in zip((60.37, 60.71, 60.94, 61.30, 61.52), (293.66, 369.99, 440.0, 493.88, 587.33)): put(tone1(f, 1.3), q, .014); put(lampclick(), q, .008)
put(tone1(587.33, 1.0), 63.95, .008); put(sweep(200, 110, .6), 63.6, .007)
for k in range(24): put(clockt(k % 2 == 0), 64.2 + 2.2 * (k / 23.), .009)
put(air(2.9), 64.05, .008)
# 12. how can it? the trees, the name
put(birds(10.0), 66.35, .006); put(air(10.2), 66.3, .011); put(cloth(.5), 67.6, .010); put(breath(1.0), 69.3, .010)
# 13. the old radio
put(room(5.4), 76.0, .009); put(radio_hiss(5.3), 75.95, .0055); put(cloth(.3), 76.9, .006); put(scan(1.05), 78.42, .026); put(zap(.12), 79.7, .006); put(zap(.10), 80.05, .005); put(zap(.10), 81.15, .006)
put(zap(.30), 81.70, .012, pan=.3); put(zap(.30), 82.07, .012, pan=-.3); put(sweep(180, 520, 1.0), 82.3, .010)
for k in range(5): put(tone1(196 * 1.12 ** k, .5), 82.45 + .17 * k, .008)
put(tune(NOTES + NOTES[2:3] + NOTES[1:2], .40), 83.33, .0095); put(tune(NOTES[1:3], .44), 83.86, .022); put(fil(1.4), 83.3, .008)
# 14. not erased; out of reach
put(pencil(3.2), 84.1, .020); put(air(3.8), 83.9, .008); put(tune(NOTES, .46, .4), 85.3, .009); put(tone1(440, 1.6), 87.1, .010)
put(room(3.0), 87.4, .008); pas(81.55, .5, .012); pas(90.5, .8, .018); put(fil(2.6), 87.8, .007); put(sweep(150, 260, 1.4), 87.85, .006); put(tune(NOTES[:3], .5, 2.6), 88.9, .008)
put(fil(3.9), 90.5, .005); put(zap(.5), 90.6, .006); put(zap(.5), 91.35, .006); put(click(1700, .05), 91.97, .030); put(zap(.25), 91.98, .010); put(zap(.5), 92.9, .005); put(click(1700, .05), 93.60, .020); put(zap(.25), 93.61, .008); put(airin(1.2), 92.3, .010)
# 15. what do we do; the visit
put(air(3.7), 94.0, .010); put(birds(3.4), 94.2, .006); put(breath(1.0), 95.6, .010); pas(97.55, .58, .018); pas(102.85, .64, .020)
put(air(5.3), 97.55, .012); put(birds(5.2), 97.6, .007, pan=.2); put(cloth(.5), 98.2, .014); put(cloth(.4), 99.6, .010); put(cloth(.5), 101.75, .024)
# 16. an evening with no miracle; a night with one
clocks(102.9, 108.4, .011); put(click(900, .05), 102.86, .022); put(thump(80, .3), 102.95, .026); put(step(), 103.75, .016); put(step(), 104.4, .018); put(step(), 105.0, .012); put(rain(3.3), 105.3, .008); put(lampclick(), 105.98, .026); put(fil(2.6), 106.0, .011); put(tune(NOTES[:2], .5), 106.95, .010)
# 17. he goes back
for k in range(3): put(step(), 108.75 + .62 * k, .016)
put(click(820, .05), 110.72, .022); put(thump(95, .25), 110.76, .034)
pas(108.4, .85, .024); pas(111.05, .58, .018); put(room(2.9), 108.1, .009); put(birds(2.3), 111.1, .006); put(glasst(.55), 111.5, .020); put(tone1(369.99, 1.8), 111.8, .013); put(tone1(587.33, 1.7), 111.85, .008)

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
# 1. the photo; her voice goes into the hole; he is alive in there
put(room(4.7), 0, .010); put(paper(.3), .30, .034, pan=.3); put(cloth(.5), .42, .030, pan=.4); put(sweep(120, 260, .5), .30, .016, pan=.3); put(paper(.34), .0, .050); put(paper(.2), .07, .030); put(air(2.2), .1, .008); put(radio_hiss(2.4), .05, .0045); put(sweep(110, 190, 1.5), 2.95, .010); put(tone1(587.33, 1.1), 2.78, .012, pan=-.4); put(tone1(880, 1.3), 3.26, .012, pan=.2); put(lampclick(), 3.32, .026); put(fil(1.3), 3.36, .008); put(breath(.8), 3.80, .012); pas(4.6, .55, .018)
# 2. the call; the line crosses the wall
put(room(2.7), 4.4, .009); put(cloth(.4), 4.8, .014); put(bell(1174.66)[:int(SR * .5)] * env(.5, .001, .3), 6.44, .006); pas(7.02, .64, .024); put(zap(.3), 7.16, .008, pan=-.2)
# 3. her room, five minutes: he comes back into the photo
clocks(7.1, 17.2); put(radio_hiss(10.6), 6.75, .0055); put(lampclick(), 7.62, .032); put(fil(3.0), 7.7, .010); put(tune(NOTES[:3], .40, 1.2), 8.45, .013); put(sweep(210, 90, .7), 10.25, .010); put(lampclick(), 10.42, .020); put(paper(.25), 10.5, .012)
# 4. is she getting better? the dial hopes, and sinks. a lucid episode: once more, and gone
put(fil(2.2), 12.0, .007); put(sweep(200, 95, .7), 14.35, .009); put(lampclick(), 15.72, .026); put(fil(1.6), 15.8, .010); put(tone1(587.33, 1.2), 16.23, .011); put(tone1(440, 1.2), 16.55, .008); put(sweep(190, 85, .6), 16.95, .009); put(paper(.22), 17.05, .012)
# 5. many families: the wall goes dark, frame by frame
pas(17.32, .6, .012); put(sweep(80, 130, 2.0), 17.4, .008); put(room(3.4), 17.1, .009)
for k in range(26): put(click(760 - 9 * k, .03), 18.85 + 1.15 * (k / 25.) ** .8, .0065, pan=.6 * np.sin(k * 1.9))
put(breath(1.0), 19.7, .012)
# 6. several voices light her lamp, and the lamp is the first of the 124
put(radio_hiss(3.2), 20.2, .004); [put(zap(.22), q, .0042, pan=-.6 + .12 * i) for i, q in enumerate([20.44 + .185 * n for n in range(15)])]; [put(lampclick(), 20.44 + .185 * n, .010, pan=-.5 + (n * 7 % 11) / 11.) for n in range(15)]; pas(23.42, .8, .024)
for k in range(48): put(glasst(1 + .002 * k), 23.98 + 1.36 * (k / 47.), .0050 + .003 * rng.random(), pan=.6 * np.sin(k * 2.1))
put(fil(10.0), 23.6, .005); put(tone1(587.33, 1.5), 27.19, .016); put(tone1(880, 1.4), 27.24, .009); put(glasst(1.2), 27.2, .014); put(sweep(90, 150, 2.4), 28.3, .007)
for k in range(40): put(click(900 - 9 * k, .03), 30.80 + 1.12 * (k / 39.), .006, pan=.5 * np.sin(k * 1.7))
put(sweep(260, 85, 1.5), 30.75, .013); pas(33.95, .8, .020)
# 7. she turns away and goes pale; and she comes back
put(room(4.6), 33.6, .008); put(paper(.9), 34.7, .010); put(sweep(220, 100, 1.2), 34.65, .009); put(air(2.6), 36.0, .012); put(birds(2.0), 36.15, .007, pan=-.3); put(tone1(587.33, 1.5), 36.95, .012); put(tone1(739.99, 1.5), 37.0, .007)
# 7b. seven days: a tick each
for k in range(7): put(click(1250, .04), 30.75 + .22 * k, .011); put(tone1([587.33, 554.37, 493.88, 440.0, 392.0, 369.99, 329.63][k], .5), 30.76 + .22 * k, .005)
# 8. the same 124, and then everybody else around them, lit
pas(38.0, .8, .022); put(fil(4.8), 37.7, .006); put(sweep(90, 190, 2.4), 38.25, .010); put(zap(.9), 39.2, .006); put(tone1(440, 1.0), 40.12, .010)
for k in range(40): put(glasst(1.02), 38.6 + 2.0 * (k / 39.) ** .8, .0030 + .002 * rng.random(), pan=.7 * np.sin(k * 1.9))
put(zap(.7), 42.1, .006, pan=.3)
# 9. one family after another
put(room(4.4), 42.4, .008); pas(42.8, .6, .012)
for k in range(10): put(lampclick(), 43.05 + 3.2 * k / 9., .011, pan=-.5 + k / 9.); put(tone1([293.66, 369.99, 440.0, 493.88, 587.33][k % 5], .9), 43.07 + 3.2 * k / 9., .008, pan=-.5 + k / 9.)
pas(46.6, .8, .022)
# 10. 279 lights, and the tide
for k in range(80): put(glasst(1.05), 46.72 + 2.1 * (k / 79.) ** .92, .0038 + .0025 * rng.random(), pan=.6 * np.sin(k * 1.3))
put(fil(8.0), 46.4, .005); put(tone1(440, 1.2), 48.85, .010)
for k in range(46): put(click(820 - 5 * k, .03), 51.0 + 1.12 * (k / 45.), .005, pan=-.6 + 1.2 * k / 45.)
put(sweep(240, 120, 1.3), 51.0, .010); put(tone1(369.99, 1.6), 53.57, .013); put(tone1(554.37, 1.5), 53.62, .008); pas(54.55, .7, .014)
# 10b. six months, a tick each
for k in range(6): put(click(1250, .04), 50.95 + .26 * k, .011); put(tone1([369.99, 392.0, 440.0, 493.88, 554.37, 587.33][k], .5), 50.96 + .26 * k, .005)
# 11. six sheets
put(room(3.0), 54.2, .008)
for k, q in enumerate((54.72, 54.98, 55.24, 55.50, 55.74, 55.96)): put(paper(.24), q, .026, pan=-.1); put(cloth(.3), q + .16, .014, pan=-.5)
# 12a. twenty months
for k in range(20): put(click(1100 + 20 * k, .03), 64.2 + .105 * k, .006, pan=-.5 + k / 19.)
# 12b. five names, five minutes counting down
for k, q in enumerate((60.37, 60.71, 60.94, 61.30, 61.52)): put(zap(.18), q, .003)
for k in range(7): put(click(1500, .03), 62.35 + .18 * k, .006)
# 12. the shelf: one note each, five minutes, and twenty months in one band of sun
pas(57.2, .6, .016); put(room(9.6), 56.8, .008); put(clockt(1), 57.6, .008)
for q, f in zip((60.37, 60.71, 60.94, 61.30, 61.52), (293.66, 369.99, 440.0, 493.88, 587.33)): put(tone1(f, 1.3), q, .014); put(lampclick(), q, .008)
put(tone1(587.33, 1.0), 63.95, .008); put(sweep(200, 110, .6), 63.6, .007)
for k in range(24): put(clockt(k % 2 == 0), 64.2 + 2.2 * (k / 23.), .009)
put(air(2.9), 64.05, .008)
# 13. inside her head: the line comes down, it goes out, and one road goes through to him
pas(66.75, .66, .018); put(room(10.0), 66.4, .007); put(scan(.95), 67.05, .026)
for k in range(12): put(zap(.10), 68.2 + .065 * k, .0045 * (1 - k / 14.), pan=-.2)
put(sweep(240, 85, .9), 68.2, .012); put(zap(.5), 69.05, .010, pan=-.2); put(tone1(587.33, 1.2), 69.4, .013, pan=-.2); put(tone1(880, 1.5), 69.98, .014, pan=.4); put(fil(1.0), 69.6, .009)
put(zap(.6), 74.5, .007); put(tone1(587.33, 1.2), 74.55, .009); pas(76.35, .85, .024)
# 13. the old radio
put(room(5.4), 76.0, .009); put(radio_hiss(5.3), 75.95, .0055); put(cloth(.3), 76.9, .006); put(scan(1.05), 78.42, .026); put(zap(.12), 79.7, .006); put(zap(.10), 80.05, .005); put(zap(.10), 81.15, .006)
put(zap(.30), 81.70, .012, pan=.3); put(zap(.30), 82.07, .012, pan=-.3); put(sweep(180, 520, 1.0), 82.3, .010)
for k in range(5): put(tone1(196 * 1.12 ** k, .5), 82.45 + .17 * k, .008)
put(tune(NOTES + NOTES[2:3] + NOTES[1:2], .40), 83.33, .0095); put(tune(NOTES[1:3], .44), 83.86, .022); put(fil(1.4), 83.3, .008)
# 14. the drawer: he was there all the time, behind the light
pas(84.3, .64, .016); put(cloth(.5), 84.35, .012); put(thump(110, .3), 84.6, .018); put(room(6.4), 84.0, .008); put(fil(5.8), 84.5, .006); put(paper(.3), 85.3, .012); put(tone1(440, 1.4), 86.75, .010); put(tone1(587.33, 1.8), 87.05, .013); put(sweep(190, 95, 1.4), 87.75, .009); put(tune(NOTES[:3], .5, 2.6), 88.9, .007); pas(90.5, .84, .018)
# 15. the open joint
put(fil(3.9), 90.5, .005); put(zap(.5), 90.6, .006); put(zap(.5), 91.35, .006); put(click(1700, .05), 91.97, .030); put(zap(.25), 91.98, .010); put(zap(.5), 92.9, .005); put(click(1700, .05), 93.60, .020); put(zap(.25), 93.61, .008); put(airin(1.2), 92.3, .010)
# 16. so what do we do; three small experiments in one room
put(room(3.4), 94.1, .008); put(cloth(.4), 95.0, .010); pas(97.55, .66, .022); put(zap(.3), 97.66, .008, pan=-.2)
clocks(97.6, 108.3, .010); put(click(900, .05), 98.71, .022); put(thump(80, .3), 98.80, .026)
for q in (99.35, 100.0, 100.65): put(step(), q, .017)
put(lampclick(), 101.62, .028); put(fil(1.3), 101.6, .010); put(tune(NOTES[:2], .45), 102.35, .010)
put(click(900, .05), 102.86, .022); put(thump(80, .3), 102.95, .026)
for q in (103.5, 104.1, 104.7): put(step(), q, .015)
put(click(820, .05), 105.45, .020); put(thump(85, .25), 105.5, .024); put(rain(3.0), 105.5, .007); put(lampclick(), 106.05, .026); put(fil(2.4), 106.05, .011); put(tune(NOTES[:2], .5), 106.95, .010)
# the radio catches, drops, catches
for q,g in ((12.42, .024), (106.32, .010), (101.64, .014)): put(lampclick(), q, g)
# 17. he goes back
pas(108.35, .7, .016); put(cloth(.5), 108.62, .014); put(birds(4.6), 108.7, .006)   # the photo becomes him; he opens the curtain
put(sweep(120, 240, 1.2), 108.7, .010); put(tone1(587.33, 1.2), 108.95, .010, pan=-.4); put(click(820, .05), 110.12, .020); put(thump(80, .3), 110.2, .026); put(room(3.6), 109.75, .008)
for q in (110.45, 110.95, 111.45): put(step(), q, .016)
put(cloth(.6), 111.95, .016); put(thump(70, .35), 112.35, .012)   # he sits down
put(glasst(.55), 111.5, .020); put(tone1(369.99, 1.8), 111.8, .013); put(tone1(587.33, 1.7), 111.85, .008)

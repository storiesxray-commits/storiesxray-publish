# xr066 "The Moment That Stays": skin and cloth for the hugs, dusk city behind Mia's call, glass marbles on glass for the study, one drop that nearly falls.
# Gold (joy) is one warm swell, the same everywhere; blue (sadness) is one thin high note. Music: a slow lullaby in minor that turns major on "They might just want".
MUSIC.update(tension_start=20.0, tension_len=42.0, resolve=93.0, dip=54.95, dip_w=1.25, gain=1.35, sfx_duck=1.0, sting_gain=.62, motif=dict(start=0.0, bpm=54, minor=[220.0, 329.63, 440.0, 392.0, 329.63, 261.63], major=[220.0, 329.63, 440.0, 554.37, 440.0, 329.63], gain=.13))
_put = put
def put(x, at, g=.01, *a, **k): return _put(x, at, g * 1.35, *a, **k)
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3200) * np.sin(np.pi * t / d) ** 2 * (.65 + .35 * np.sin(2 * np.pi * 7 * t))
def room(d, g=.35): return under(d) * g
def dusk(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 260, 3) * 2.2 + bp(rng.standard_normal(len(t)), 500, 1500) * .10) * env(d, .18, .2)
def garden(d): t = t_(d); return bp(rng.standard_normal(len(t)), 700, 4200) * .22 * (.6 + .4 * np.sin(2 * np.pi * .7 * t)) * env(d, .2, .25)
def wind(d): t = t_(d); return bp(rng.standard_normal(len(t)), 160, 800) * (.6 + .4 * np.sin(2 * np.pi * .37 * t + .8)) * env(d, .3, .35)
def gold(d=1.6): t = t_(d); return sum(np.sin(2 * np.pi * f * t + k) / (k + 1.2) for k, f in enumerate((220., 277.18, 329.63, 440.))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4
def bluen(d=1.2): t = t_(d); return np.sin(2 * np.pi * (1318.5 * t) + 1.6 * np.sin(2 * np.pi * 5.1 * t)) * np.sin(np.pi * t / d) ** 1.6
def scan(d=.9): t = t_(d); f = 420 + 800 * (t / d); return (.32 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .45 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def clink(): f = 2300 + 1500 * rng.random(); t = t_(.16); return (np.sin(2 * np.pi * f * t) + .55 * np.sin(2 * np.pi * f * 1.71 * t) + .25 * np.sin(2 * np.pi * f * 2.63 * t)) * np.exp(-t * 46)
def roll(d, f0=700, f1=700): t = t_(d); w = np.linspace(f0, f1, len(t)); c = np.sin(2 * np.pi * np.cumsum(w / 26) / SR); return (bp(rng.standard_normal(len(t)), 420, 1900) * (.62 + .38 * c) + .10 * np.sin(2 * np.pi * np.cumsum(w) / SR)) * env(d, .08, .10)
def crowd(d): t = t_(d); return (bp(rng.standard_normal(len(t)), 380, 1300) + .6 * bp(rng.standard_normal(len(t)), 900, 2600) * (.5 + .5 * np.sin(2 * np.pi * 9 * t))) * np.sin(np.pi * t / d) ** 1.6
def claps(d): t = t_(d); y = np.zeros(len(t)); [y.__setitem__(slice(i, i + 700), y[i:i + 700] + (rng.standard_normal(700) * np.exp(-np.arange(700) / 120.))[:len(y[i:i + 700])]) for i in rng.integers(0, len(t) - 700, int(d * 34))]; return bp(y, 700, 3600) * env(d, .15, .4)
def drip(f=900): t = t_(.35); return np.sin(2 * np.pi * (f * t + 420 * t * t)) * np.exp(-t * 15) * np.minimum(1, t / .004)
def hum2(d): t = t_(d); return (np.sin(2 * np.pi * 100 * t) + .4 * np.sin(2 * np.pi * 200 * t)) * env(d, .4, .4)
# 1. a face that sobs, close: one shaky breath; then the smile and the hug
put(room(4.1), 0, .010); put(airin(.35), .0, .016); put(airin(.28), .42, .012); put(airin(.55), 1.55, .012); put(cloth(.5), 2.27, .030); put(cloth(.6), 2.75, .020); put(cloth(.45), 3.35, .018)
# 2. Mia at dusk; the line goes through her, gold
put(dusk(5.2), 4.1, .012); put(cloth(.3), 6.5, .010); put(scan(.95), 7.68, .022); put(gold(1.5), 8.55, .016)
# 3. remember; the hug; the drop
put(garden(2.0), 9.3, .014); put(garden(1.9), 11.2, .010); put(cloth(.6), 11.9, .018); put(cloth(.4), 12.7, .012)
put(drip(520), 13.05, .035); put(gold(2.2), 13.95, .020); put(bluen(1.3), 15.35, .0045); put(drip(1300), 15.86, .012)
# 4. it looks like grief, it glows inside
put(room(3.3), 16.8, .009); put(cloth(.7), 17.0, .014); put(scan(1.1), 17.85, .014); put(gold(1.6), 18.7, .016)
# 5. joy grows and splits in two
put(dusk(3.2), 20.05, .010); put(scan(.85), 20.28, .022); put(gold(2.2), 20.95, .022); put(gold(1.0), 22.46, .012, pan=-.6); put(gold(1.0), 22.62, .012, pan=.6)
put(crowd(1.1), 23.75, .030); put(cloth(.4), 23.3, .012); put(thump(64, .3), 23.92, .05)
put(room(1.6), 24.45, .008); put(cloth(.8), 24.6, .018)
# 6. two rooms, one light; then out and in
put(whoosh(.35), 26.0, .010); put(gold(2.0), 26.7, .020); put(drip(520), 27.97, .022, pan=-.3); put(drip(470), 28.05, .022, pan=.3); put(gold(1.6), 28.05, .018); put(sweep(330, 200, .8), 29.65, .010, pan=-.5); put(drip(760), 30.42, .040, pan=-.5); put(whoosh(.6), 30.45, .022, pan=-.5); put(hum2(1.0), 30.4, .005, pan=.4)
# 7. the light table wakes
put(hum2(3.0), 31.5, .0035); put(whoosh(1.7), 31.7, .010); put(click(700, .04), 33.38, .030); put(click(620, .04), 33.78, .030); put(hum2(1.2), 33.4, .006)
# 8. the real court
put(garden(3.0), 34.6, .012); put(thump(150, .10), 34.95, .06); put(cloth(.35), 35.7, .022); put(claps(1.7), 36.3, .020)
# 9. one glass marble as a lens
put(roll(1.55, 620, 620), 37.65, .022, pan=.2); put(crowd(1.1), 38.25, .030); put(roll(1.75, 640, 260), 39.32, .020); put(clink(), 41.06, .016); put(hum2(1.6), 40.4, .004)
# 10. group one: 73 marbles arrive, listen, go
put(room(1.4), 42.0, .007); put(roll(1.5, 700, 480), 43.4, .020)
for k in range(30): put(clink(), 43.45 + 1.35 * (k / 29.) ** .7, .006 + .004 * rng.random(), pan=.5 * np.sin(k * 2.3))
put(whoosh(.55), 45.10, .020); put(roll(2.6, 560, 900), 45.18, .024); put(thump(58, .4), 45.17, .06)
for k in range(58): put(clink(), 47.2 + 2.02 * (k / 57.) ** 1.25, .008 * (1 - .35 * k / 57) + .003 * rng.random(), pan=.55 * np.sin(k * 1.9))
put(thump(54, .5), 49.2, .06)
# 11. group two: rushing past, braking, silence
put(garden(1.7), 49.8, .009); put(roll(1.55, 820, 860), 51.5, .026, pan=-.3); put(roll(1.5, 760, 800), 51.6, .022, pan=.4); put(roll(1.05, 760, 180), 52.95, .022)
# 12. Mia asks; the hill; the name
put(dusk(1.85), 55.9, .010); put(wind(2.2), 57.75, .018); put(hum2(2.8), 59.8, .004); put(roll(2.3, 300, 420), 60.3, .012)
# 13. they close round the bowed head, gently
put(roll(3.3, 420, 380), 62.7, .009)
for k in range(46): put(clink(), 64.5 + 1.8 * (k / 45.), .0032 + .0016 * rng.random(), pan=.5 * np.sin(k * 1.7))
put(gold(1.8), 65.1, .012)
# 14. keep going / wait
put(room(2.4), 67.1, .007); put(whoosh(.7), 68.65, .020, pan=-.4); put(crowd(.8), 68.8, .014)
put(hum2(3.8), 69.5, .003); put(sweep(330, 196, 1.5), 69.55, .010); put(drip(420), 71.06, .040); put(whoosh(.3), 70.92, .010); put(gold(1.9), 71.45, .020)
# 15. home
put(dusk(1.7), 73.35, .010); put(room(2.6), 75.0, .008); put(cloth(.7), 75.4, .022); put(cloth(.5), 76.2, .012)
put(room(2.3), 77.65, .008); put(cloth(.8), 77.8, .014); put(scan(1.1), 78.6, .018); put(gold(1.2), 78.75, .012); put(bluen(1.0), 79.1, .0042)
# 16. one place, two times
put(wind(4.5), 79.9, .013); put(gold(1.6), 80.35, .012); put(scan(.75), 82.2, .024); put(bluen(1.9), 82.45, .0050); put(scan(.55), 84.05, .005); put(gold(.8), 85.0, .006)
put(dusk(2.05), 85.0, .009); put(bluen(1.4), 85.6, .0035)
put(wind(5.6), 87.1, .013); put(cloth(.7), 88.2, .016); put(gold(1.6), 88.85, .014); put(bluen(1.8), 89.55, .0046)
put(room(2.5), 95.2, .008); put(gold(1.4), 96.75, .016)
# 17. the drop stays
put(drip(520), 97.86, .024); put(gold(2.8), 98.6, .020); put(airin(2.0), 99.6, .010)

# ---- second edit (25/12): every journey between the worlds is heard, small and soft
put(gold(1.0), 9.22, .020); put(airin(.6), 9.25, .012); put(whoosh(.75), 12.30, .016); put(drip(640), 12.98, .016)
put(gold(.7), 23.12, .012); put(whoosh(.45), 24.22, .013, pan=.4); put(whoosh(.85), 27.0, .016)
put(whoosh(.38), 34.55, .016); put(whoosh(.36), 37.24, .016); put(click(620, .04), 42.02, .020); put(click(560, .04), 49.82, .020)
put(whoosh(.40), 69.10, .018, pan=-.5); put(room(2.4), 92.7, .008); put(airin(.5), 93.3, .010); put(gold(1.0), 94.95, .016); put(cloth(.6), 95.2, .014); put(whoosh(.8), 96.95, .014)

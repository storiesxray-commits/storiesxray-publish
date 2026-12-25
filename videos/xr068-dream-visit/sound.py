# xr068 "The Cup Across the Table": ceramic, liquid, steam and a clock-less kitchen. A lit cup has one voice (a warm low chord, "gold"); the checker line has another (a thin scan that dies on 'sense').
# Music: a slow 5-note lullaby in minor that turns major on "it brought them comfort". No creak, no hit on "He's gone": the kitchen simply stops.
MUSIC.update(tension_start=30.0, tension_len=30.0, resolve=92.0, dip=52.3, dip_w=1.6, gain=1.30, sfx_duck=1.0, sting_gain=.52, motif=dict(start=0.0, bpm=50, minor=[196.0, 293.66, 349.23, 293.66, 233.08, 196.0], major=[196.0, 293.66, 392.0, 493.88, 392.0, 293.66], gain=.13))
_put = put
def put(x, at, g=.01, *a, **k): return _put(x, at, g * 1.35, *a, **k)
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3200) * np.sin(np.pi * t / d) ** 2 * (.65 + .35 * np.sin(2 * np.pi * 7 * t))
def kitchen(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 300, 3) * 2.0 + .10 * np.sin(2 * np.pi * 100 * t)) * env(d, .2, .3)
def street(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 500, 2) * 1.2 + bp(rng.standard_normal(len(t)), 900, 3800) * .10 * (.6 + .4 * np.sin(2 * np.pi * .5 * t))) * env(d, .15, .2)
def cer(f=1450): f = f * (1 + .06 * rng.random()); t = t_(.30); return (np.sin(2 * np.pi * f * t) + .55 * np.sin(2 * np.pi * f * 2.32 * t) + .30 * np.sin(2 * np.pi * f * 3.9 * t)) * np.exp(-t * 26) + .5 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 90)
def spoon(d=1.6): 
    y = np.zeros(int(SR * d))
    for i in np.arange(0, d - .12, .21): c = cer(2600)[:int(SR * .10)] * (.6 + .4 * rng.random()); j = int(SR * (i + .02 * rng.random())); y[j:j + len(c)] += c[:len(y) - j]
    t = t_(d); return y * .6 + bp(rng.standard_normal(len(t)), 500, 1800) * .18 * (.5 + .5 * np.sin(2 * np.pi * 4.7 * t)) * env(d, .1, .2)
def steamy(d): t = t_(d); return bp(rng.standard_normal(len(t)), 2200, 7000) * np.sin(np.pi * t / d) ** 1.3
def pour(d): t = t_(d); return (bp(rng.standard_normal(len(t)), 500, 2600) * (.6 + .4 * np.sin(2 * np.pi * 11 * t)) + .3 * np.sin(2 * np.pi * np.cumsum(np.linspace(420, 760, len(t))) / SR)) * env(d, .08, .2)
def gold(d=1.6, r=1.): t = t_(d); return sum(np.sin(2 * np.pi * f * r * t + k) / (k + 1.2) for k, f in enumerate((196., 246.94, 293.66, 392.))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4
def liq(f=520): t = t_(.42); return np.sin(2 * np.pi * (f * t + 360 * t * t)) * np.exp(-t * 11) * np.minimum(1, t / .006)
def scan(d=.9, f0=420, f1=1200): t = t_(d); f = np.linspace(f0, f1, len(t)); return (.32 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .45 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.2
# 1. the reflection; into the coffee
put(kitchen(3.6), 0, .010); put(liq(430), .02, .040); put(gold(1.7), .1, .016); put(steamy(1.4), .2, .006); put(whoosh(.7), 1.45, .016); put(liq(620), 2.18, .045); put(gold(1.2), 2.2, .014)
# 2. awake; then the kitchen
put(street(2.2), 3.55, .010); put(cloth(.5), 3.75, .012); put(kitchen(2.6), 5.65, .012); put(spoon(2.2), 5.85, .016); put(gold(1.3), 6.5, .014); put(steamy(1.2), 6.7, .007)
put(kitchen(1.9), 8.1, .010); put(cer(1500), 8.7, .012); put(street(3.5), 9.95, .012); put(cloth(.5), 11.0, .010)
# 3. cups light up, one, then many
put(kitchen(2.4), 13.4, .008); put(gold(1.4), 14.38, .018); put(cer(1700), 14.40, .010)
for k in range(9): put(gold(.9, 2 ** ((0, 3, 5, 7, 10, 12, 15, 17, 19)[k] / 12)), 14.95 + .07 * k, .005, pan=.6 * np.sin(k * 2.1))
put(street(2.6), 15.7, .011); put(cloth(.5), 16.8, .014); put(steamy(1.6), 16.2, .005); put(street(2.35), 18.3, .015); put(cloth(.4), 18.9, .010)
# 4. two cups, 268 pairs
put(cer(1450), 20.62, .022, pan=-.2); put(cer(1320), 20.74, .020, pan=.2); put(whoosh(1.7), 21.3, .015); put(airin(2.4), 21.8, .010); put(thump(58, .4), 23.75, .05)
for k in range(26): put(cer(1500 + 700 * rng.random()), 21.6 + 2.1 * (k / 25.) ** .8, .0032 + .002 * rng.random(), pan=.6 * np.sin(k * 2.3))
put(kitchen(1.8), 25.3, .008); put(sweep(330, 196, .9), 25.8, .010); put(steamy(.8), 25.75, .006)
put(whoosh(1.2), 27.1, .014); put(gold(2.8), 27.2, .024); put(thump(54, .5), 27.2, .06)
for k in range(40): put(bell(780 + 40 * (k % 9)) * .5, 27.2 + 1.05 * (k / 39.), .0022, pan=.7 * np.sin(k * 1.7))
# 5. March
put(street(2.4), 30.0, .010); put(kitchen(2.9), 32.3, .011); put(spoon(2.3), 32.5, .010); put(paper(.25), 32.35, .016); put(steamy(1.6), 32.85, .010); put(sweep(520, 300, 1.3), 32.9, .005)
# 6. the front goes quieter
put(airin(1.8), 35.15, .010); put(gold(2.2), 36.6, .020); put(scan(.5), 37.45, .020); put(sweep(300, 120, 1.0), 38.62, .018); put(thump(50, .5), 38.72, .05)
# 7. the checker walks in, tick, tick, and goes out
put(kitchen(3.6), 39.3, .010); put(scan(2.6, 380, 900), 39.35, .015, pan=.2); put(tick(), 40.0, .018, pan=.4); put(tick(), 40.72, .018, pan=.2); put(tick(), 41.35, .018); put(sweep(900, 260, .5), 41.9, .010); put(spoon(1.0), 41.9, .008)
put(gold(1.5), 43.35, .022, pan=-.2); put(gold(1.6, 1.335), 44.48, .015, pan=.2); put(gold(1.0, 1.0), 46.25, .018)
put(airin(1.6), 47.4, .010); put(kitchen(2.6), 46.9, .007); put(airin(1.0), 48.9, .009)
# 8. the page; the door. No hit.
put(paper(.3), 49.7, .014); put(steamy(1.5), 50.2, .006); put(sweep(210, 262, .8), 50.95, .008); put(sweep(262, 196, .7), 51.6, .007)
put(street(1.9), 52.05, .010); put(cloth(.4), 52.5, .010); put(lp(thud(), 500), 54.35, .030)
# 9. the brother, the cold cup
put(kitchen(2.6), 54.75, .008); put(hum(2.4), 54.8, .002); put(kitchen(2.6), 57.2, .008); put(sweep(262, 196, .9), 58.7, .009); put(cer(1200), 58.82, .008)
put(liq(400), 59.85, .022); put(click(900, .05), 63.78, .024); put(gold(1.4), 63.8, .018); put(hum(1.0), 63.8, .002)
# 10. the dark one
put(whoosh(1.9), 64.7, .014)
for k in range(12): put(gold(.6, 2 ** ((0, 5, 7, 12)[k % 4] / 12)), 64.7 + .2 * k, .005, pan=.7 * (-1) ** k)
put(sweep(300, 190, 1.0), 67.0, .010); put(kitchen(2.4), 67.9, .009); put(liq(380), 68.1, .020)
put(cloth(.7), 70.5, .020); put(airin(1.1), 71.0, .012); put(cloth(.5), 71.9, .014)
# 11. five colours; five rings
for k, r in enumerate((1.0, 1.122, 1.26, 1.498, 1.682)): put(gold(1.1, r), 73.72 + .17 * k, .013, pan=-.6 + .3 * k); put(cer(1500 + 160 * k), 73.75 + .17 * k, .007, pan=-.6 + .3 * k)
put(gold(1.4, 1.26), 74.5, .018); put(kitchen(3.4), 72.7, .007)
# 12. it could have been
put(street(2.45), 76.15, .013); put(thump(150, .08), 76.95, .04); put(cloth(.5), 77.2, .014)
put(scan(.45), 78.55, .018); put(cer(1450), 78.78, .022); put(gold(1.4), 78.8, .020); put(sweep(392, 196, 1.0), 80.2, .012); put(steamy(1.2), 80.35, .013)
put(scan(.8), 81.8, .022); put(kitchen(2.4), 80.6, .008)
# 13. morning takes them
put(airin(2.6), 82.9, .014); put(street(2.8), 82.9, .009)
for k in range(9): put(steamy(.7), 83.35 + .17 * k, .008, pan=.5 - .11 * k); put(sweep(600 - 30 * k, 330, .5), 83.35 + .17 * k, .0028, pan=.5 - .11 * k)
# 14. was it him; the line stops at the rim
put(street(2.1), 85.65, .012); put(cloth(.5), 86.1, .012); put(scan(1.15, 380, 800), 87.8, .018, pan=-.3); put(sweep(800, 300, .6), 88.9, .008); put(gold(1.7), 87.9, .012)
put(kitchen(2.6), 89.65, .008); put(gold(1.9), 91.4, .022); put(cer(1450), 91.5, .010); put(street(2.4), 92.1, .007); put(gold(2.6, 1.0), 92.5, .016)
# 15. eaten
put(kitchen(3.6), 94.4, .011); put(cloth(.4), 94.7, .014); put(cer(1250), 95.75, .026); put(steamy(1.8), 96.0, .007); put(gold(2.1), 95.9, .018)

# xr062 "The Wiper": night traffic, a real-feeling engine that IS audible in the test, tape rewind, one dry room for the study,
# rubber blade that takes things away, rain that thickens, one drop. Synced to hyperframes/plates.py.
MUSIC.update(tension_start=5.3, tension_len=33.0, resolve=49.1, dip=19.15, dip_w=0.3)
def moto(d, f0=62, f1=54, sh=1.5):
    t = t_(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .6 * np.sin(2 * ph + .4) + .35 * np.sin(3 * ph) + .25 * lp(rng.standard_normal(len(t)), 500)
    return lp(x * (1 + .35 * np.sin(ph / 2)), 900) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** sh
def street(d): return under(d) * .5 + hp(lp(rng.standard_normal(int(SR * d)), 2600), 700) * env(d, .3, .3) * .10
def rubber(d, f=520): t = t_(d); return bp(rng.standard_normal(len(t)), f, f * 2.6) * np.sin(np.pi * t / d) ** .8 * (.7 + .3 * np.sin(2 * np.pi * 34 * t)) + .25 * np.sin(2 * np.pi * (f * .5 + 40 * np.sin(np.pi * t / d)) * t) * np.sin(np.pi * t / d) ** 2
def rain(d, dens=60):
    x = np.zeros(int(SR * d)); 
    for k in range(int(dens * d)): c = click(float(rng.uniform(900, 3200)), .03) * float(rng.uniform(.2, 1)); i = int(rng.integers(0, max(1, len(x) - len(c)))); x[i:i + len(c)] += c
    return x * env(d, .25, .25)
def paper(d=.12): t = t_(d); return bp(rng.standard_normal(len(t)), 1800, 5200) * np.exp(-t * 34)
# the test
put(thump(46, .6), 0, .11); put(street(5.35), 0, .011); put(moto(2.9), .2, .020); put(whoosh(.8), .05, .006); put(whoosh(.7), 1.5, .006)
put(click(900, .04), 3.82, .035); put(blip(880, .08), 3.84, .010)
# driver's seat, the empty street, the one that roars past
put(whoosh(.3), 5.18, .010); put(street(1.4), 5.3, .010); put(street(1.6), 6.6, .011); put(whoosh(.7), 7.1, .005); put(street(1.3), 8.15, .010); put(moto(.95, 92, 60, 2.2), 8.33, .060); put(whoosh(.55), 8.5, .030)
# rewind, Mint line, lamp
put(sweep(1700, 260, 1.2), 9.42, .010); put(whoosh(.5), 9.42, .018); put(thump(50, .4), 10.68, .05); put(zap(.5), 10.72, .015); put(hum(1.1), 11.62, .004); put(click(1200, .04), 11.64, .014); put(moto(1.1, 48, 50), 11.62, .012)
put(moto(1.8, 58, 74), 12.7, .030); put(whoosh(.6), 13.6, .010)
# back of the eye
put(whoosh(.35), 14.32, .012); put(heartbeat(), 14.62, .024); put(heartbeat(), 15.45, .020); put(bell(523), 14.95, .004)
# the black blade
put(street(1.95), 15.72, .010); put(moto(1.0, 60, 58), 15.72, .016); put(rubber(1.0), 16.12, .016); put(thud(), 17.06, .03)
# the study: a dry room, one tick per print
put(paper(.2), 17.66, .02); put(whoosh(.9), 18.2, .008); put(hum(7.2), 17.9, .0025); put(thump(50, .5), 19.44, .06)
for k in range(33): put(paper(.05), 19.47 + k * .039, .008)
put(thud(), 20.78, .030); put(whoosh(.9), 21.1, .010); put(paper(.25), 22.0, .020); put(bell(659), 22.3, .003); put(whoosh(.8), 23.1, .009); put(thump(52, .45), 24.18, .05)
for k in range(16): put(paper(.05), 23.73 + k * .039, .008)
put(thud(), 24.42, .026); put(street(1.3), 25.07, .010); put(moto(1.3, 66, 60), 25.07, .012)
# two photographs land on each other
put(whoosh(1.0), 26.7, .010); put(click(1500, .04), 27.98, .022); put(bell(784), 28.0, .004)
# rain, too much of it; the blade; what is dropped
put(rain(1.4, 45), 32.05, .012); put(rain(2.2, 130), 33.4, .010); put(under(2.1), 33.4, .008); put(rubber(1.05, 460), 35.55, .018); put(thud(), 36.55, .025)
for k, f in enumerate((523, 587, 659, 784, 880)): put(bell(f), 36.25 + k * .17, .0045)
put(sweep(600, 160, 1.3), 38.35, .006); put(rain(1.2, 60), 38.4, .007)
# one drop
put(under(2.4), 39.75, .008); put(thump(44, .6), 40.06, .055); put(moto(2.2, 58, 60), 39.8, .007); put(sweep(420, 120, .5), 41.68, .010); put(blip(700, .12), 41.70, .012)
# the test again: it fades while the traffic goes on; every crossing; the search; found
put(street(2.5), 42.15, .011); put(moto(1.6, 60, 56), 42.2, .014); put(street(3.0), 44.65, .010); put(whoosh(.6), 45.0, .006); put(whoosh(.6), 46.3, .006); put(street(1.45), 47.68, .010)
put(street(2.2), 49.1, .010); put(moto(3.2, 54, 60, 1.2), 49.3, .018); put(zap(.4), 50.2, .010); put(moto(2.0, 60, 72), 51.1, .030); put(bell(392), 51.4, .006); put(bell(523), 51.55, .004)

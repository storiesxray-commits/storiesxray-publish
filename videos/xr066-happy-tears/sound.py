# xr066 V3 round 5: the balloon's tears fill the bedroom. Water is heard from the first frame, freezes with the picture, runs backwards, and is silent at the end.
MUSIC.update(tension_start=18.0, tension_len=25.0, resolve=49.65, dip=41.75, dip_w=1.8, gain=1.35, sfx_duck=1.0, sting_gain=.62, motif=dict(start=0.0, bpm=60, minor=[220.0, 329.63, 440.0, 392.0, 329.63, 261.63], major=[220.0, 329.63, 440.0, 554.37, 440.0, 329.63], gain=.13))
_put = put
def film(at): return at if at < 4.205 else None if at < 9.72 or 19.55 <= at < 28.55 else at - (5.615 if at < 19.55 else 9.151)   # cues are written in the time of the full take; the cut of 1/1/2027 moves them
def put(x, at, g=.01, *a, film_time=False, **k):
    at = at if film_time else film(at)
    return None if at is None else _put(x, at, g * 1.35, *a, **k)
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
def stop_(d=.5): t = t_(d); return np.sin(2 * np.pi * np.cumsum(260 * (1 - t / d) ** 1.6 + 30) / SR) * env(d, .005, .12)
def rew_(d=.75): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 4200) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(14 + 30 * t / d) / SR))) * env(d, .05, .1) + .25 * np.sin(2 * np.pi * np.cumsum(500 + 1700 * t / d) / SR) * env(d, .05, .1)
def paper(): return bp(rng.standard_normal(int(SR * .05)), 1500, 6500) * np.exp(-t_(.05) * 70)
put(stop_(.4), 12.9, .030); put(scan(.9), 12.98, .026); put(gold(1.0), 14.05, .014); put(bluen(1.0), 15.1, .006); put(whoosh(1.5), 14.9, .018); put(gold(2.0), 16.15, .024)   # the scan falls, the camera goes in, both lights meet
for k in range(7): put(drip(960 - 70 * (k % 5)), 17.0 + .27 * k, .013 + .004 * (k % 2), pan=.4 * np.sin(k * 2.3))
put(whoosh(1.2), 17.9, .018)
for a, n in ((37.9, 40), (46.4, 40)): [put(paper(), a + 1.6 * rng.random() + .3, .012 + .012 * rng.random(), pan=.6 * np.sin(k * 2.1)) for k in range(n)]
for a in (40.3, 48.05):                                             # the hearts run together into the sign
    [put(paper(), a + 1.05 * rng.random(), .013, pan=.6 * np.sin(k * 1.9)) for k in range(34)]; put(whoosh(.9), a + .15, .012)
put(click(640, .04), 41.46, .045); put(thump(150, .10), 41.46, .05)
for k in range(15): put(paper(), 41.8 + .12 * k, .016, pan=.5 * np.sin(k * 1.7))
put(whoosh(.9), 43.5, .020, pan=-.3); [put(paper(), 44.0 + .8 * rng.random(), .016, pan=-.4) for k in range(34)]; put(gold(1.0), 44.5, .012); put(whoosh(.6), 45.45, .014, pan=-.6)
put(stop_(.5), 49.25, .045); put(click(500, .04), 49.3, .040); put(whoosh(.8), 50.0, .014); put(stop_(.9), 50.45, .040)          # and time stops in the air
put(whoosh(.9), 52.1, .020, pan=.3); [put(paper(), 52.6 + .8 * rng.random(), .016, pan=.4) for k in range(34)]; put(gold(1.4), 53.2, .016)
put(stop_(.6), 63.38, .045); put(click(500, .04), 63.4, .030)
put(click(640, .04), 65.55, .035); put(room(2.2), 65.6, .010); put(cloth(.8), 65.7, .026); put(gold(2.0), 65.6, .020); [put(paper(), 66.2 + 1.2 * rng.random(), .012, pan=.5 * np.sin(k)) for k in range(14)]

def fall(d, g=1., a=.03, r=.15): t = t_(d); n = rng.standard_normal(len(t)); return (bp(n, 420, 2600) * .8 + lp(rng.standard_normal(len(t)), 240, 3) * 1.6 + bp(rng.standard_normal(len(t)), 2600, 7800) * .28 * (.6 + .4 * lp(rng.standard_normal(len(t)), 9) * 14)) * env(d, a, r) * g   # heavy water landing in water
def lap(d): t = t_(d); y = np.zeros(len(t)); [y.__setitem__(slice(i, i + len(q)), y[i:i + len(q)] + q[:len(y[i:i + len(q)])]) for i, q in ((int(k * SR), drip(420 + 500 * rng.random()) * (.3 + .7 * rng.random())) for k in np.arange(.05, max(.1, d - .4), .19) + .08 * rng.random())]; return y * env(d, .1, .3)
def suck(d): t = t_(d); return bp(rng.standard_normal(len(t)), 300, 2400) * np.exp((t - d) * 3.2) * env(d, .02, .03) + .22 * np.sin(2 * np.pi * np.cumsum(160 + 900 * (t / d) ** 2) / SR) * env(d, .05, .04)
put(thump(58, .5), 0, .085); put(splash(1.0), 0, .11, pan=.2); put(fall(2.6, 1., .004, .012), 0, .046, pan=.18); put(lap(2.55), .05, .010, pan=-.2)      # frame 0: the room is already flooding
put(cloth(.6), .55, .022); put(cloth(.5), 1.4, .016)
put(stop_(.5), 2.61, .040); put(click(500, .04), 2.61, .022); put(suck(.75), 3.5, .042); put(rew_(.75), 3.5, .016)                                             # frozen on 'crying?', then the water runs back up into the eyes
put(dusk(2.75), 4.25, .010); put(cloth(.3), 4.7, .012); put(cloth(.4), 6.0, .010); put(garden(2.7), 7.0, .010); put(clink(), 8.6, .010); put(clink(), 9.3, .008)
put(splash(.7), 19.55, .030); put(fall(4.6, 1., .02, .4), 19.55, .032); put(whoosh(.9), 23.7, .024); put(fall(3.4, .7, .4, .6), 24.1, .018, pan=.3); put(lap(3.8), 24.4, .010); put(whoosh(1.3), 27.0, .022); put(under(1.6), 27.1, .020)   # up to the balloon, down its water, the brand over the sea, in
put(whoosh(.4), 28.6, .012); put(paper(), 29.1, .06); put(thump(170, .08), 29.12, .05); put(whoosh(.4), 29.3, .012); put(paper(), 29.8, .06); put(thump(160, .08), 29.82, .05)
put(room(2.05), 55.4, .008); put(clink(), 56.0, .010)
put(splash(.5), 57.45, .024); put(fall(.18, 1., .004, .012), 57.45, .046); put(stop_(.6), 57.62, .042); put(click(500, .04), 57.62, .032)                       # 'pause?': the falls stop in the air
for k in range(9): put(glass() * .5, 58.2 + .52 * k, .004 + .003 * (k % 3), pan=.6 * np.sin(k * 2.1))                                                          # hanging drops
put(gold(2.6), 59.9, .016)
put(gold(1.6), 66.8, .016); put(drip(700), 67.35, .016); put(room(1.6), 66.8, .006)                                                                            # one last drop on still water
F = dict(film_time=True)                                                                                                                                        # the question: up at the laughing balloon, down its water, in
put(splash(.7), 13.94, .030, **F); put(fall(3.6, 1., .02, .4), 13.94, .032, **F); put(whoosh(.9), 16.8, .024, **F); put(fall(1.8, .7, .3, .5), 17.0, .020, pan=.3, **F); put(lap(1.8), 17.2, .010, **F); put(whoosh(1.2), 17.75, .022, **F); put(under(1.5), 18.0, .020, **F)

def squeak(d): t = t_(d); f = 620 + 90 * np.sin(2 * np.pi * 9 * t) + 380 * (t / d) ** 2; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 27 * t)) ** 2 * env(d, .2, .03) * (.3 + .7 * t / d)   # a balloon about to give
def bub(f=420): t = t_(.13); return np.sin(2 * np.pi * (f * t + 1500 * t * t)) * np.exp(-t * 26) * np.minimum(1, t / .004)
put(squeak(1.1), 5.05, .016, pan=.3, **F); put(thump(70, .4), 6.17, .070, **F); put(splash(.9), 6.17, .075, pan=.25, **F); put(fall(.86, 1., .05, .06), 6.22, .046, pan=.2, **F); put(splash(.7), 6.60, .035, pan=.3, **F)        # 'I'm just...' it trembles; 'happy!' it bursts
put(whoosh(.5), 6.85, .012, **F)
put(under(28.6), 19.3, .010, **F); put(splash(.8), 19.32, .030, **F)                                                                                             # the experiment happens under the water
for k in range(26): put(bub(330 + 420 * rng.random()), 19.4 + .9 * rng.random() ** 2, .012, pan=.7 * np.sin(k * 2.3), **F)
for k in range(34): put(bub(260 + 520 * rng.random()), 24.57 + 1.25 * rng.random() ** 1.3, .020, pan=-.25, **F)                                                # he shouts: only bubbles come out
for k in range(30): put(bub(300 + 400 * rng.random()), 26.5 + .7 * k, .004, pan=.7 * np.sin(k * 1.7), **F)
put(splash(.8), 48.25, .030, **F)
put(splash(.6), 56.42, .016, pan=.2, **F); put(fall(1.3, 1., .05, .3), 56.50, .010, pan=.18, **F); put(fall(1.45, 1., .7, .01), 57.38, .046, pan=.18, **F); put(lap(2.3), 56.6, .010, pan=-.2, **F)                     # 'Then don't let go': it runs again, into frame 0

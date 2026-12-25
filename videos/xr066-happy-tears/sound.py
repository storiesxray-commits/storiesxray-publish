# xr066 V3: one bedroom. Pause, rewind and play are heard: a soft tape stop, a rewind flutter, a click. Paper hearts for the votes.
MUSIC.update(tension_start=27.0, tension_len=25.0, resolve=58.8, dip=50.4, dip_w=1.8, gain=1.35, sfx_duck=1.0, sting_gain=.62, motif=dict(start=0.0, bpm=60, minor=[220.0, 329.63, 440.0, 392.0, 329.63, 261.63], major=[220.0, 329.63, 440.0, 554.37, 440.0, 329.63], gain=.13))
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
def stop_(d=.5): t = t_(d); return np.sin(2 * np.pi * np.cumsum(260 * (1 - t / d) ** 1.6 + 30) / SR) * env(d, .005, .12)
def rew_(d=.75): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 4200) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(14 + 30 * t / d) / SR))) * env(d, .05, .1) + .25 * np.sin(2 * np.pi * np.cumsum(500 + 1700 * t / d) / SR) * env(d, .05, .1)
def paper(): return bp(rng.standard_normal(int(SR * .05)), 1500, 6500) * np.exp(-t_(.05) * 70)
put(room(2.9), 0, .010); put(cloth(.7), .02, .030); put(cloth(.5), 1.5, .018); put(airin(.5), 2.2, .010)
put(stop_(.5), 2.9, .045); put(click(500, .04), 2.92, .030); put(rew_(.75), 3.5, .022)
put(room(2.8), 4.25, .008); put(cloth(.4), 4.6, .014); put(garden(2.7), 7.0, .010); put(clink(), 7.6, .016); put(clink(), 8.7, .014); put(thump(150, .12), 9.0, .04); put(clink(), 10.2, .012); put(cloth(.4), 10.6, .014)
put(stop_(.4), 12.9, .030); put(scan(1.1), 13.3, .020); put(gold(1.2), 14.0, .014); put(bluen(1.2), 15.0, .005); put(gold(2.0), 16.1, .020)
for k in range(3): put(drip(900 - 90 * k), 17.6 + .75 * k, .020)
put(garden(4.2), 19.6, .010); put(cloth(.4), 19.7, .016)
put(whoosh(.4), 28.6, .012); put(paper(), 29.1, .06); put(thump(170, .08), 29.12, .05); put(whoosh(.4), 29.3, .012); put(paper(), 29.8, .06); put(thump(160, .08), 29.82, .05)
for a, n in ((37.9, 40), (46.4, 40)): [put(paper(), a + 1.6 * rng.random() + .3, .012 + .012 * rng.random(), pan=.6 * np.sin(k * 2.1)) for k in range(n)]
put(click(640, .04), 41.5, .035)
for k in range(26): put(paper(), 41.5 + .034 * k, .014, pan=.5 * np.sin(k * 1.7))
put(whoosh(.9), 43.6, .018, pan=-.3); [put(paper(), 44.1 + 1.0 * rng.random(), .016, pan=-.4) for k in range(34)]; put(gold(1.0), 44.6, .010)
put(stop_(.6), 49.25, .045); put(click(500, .04), 49.3, .030)
put(whoosh(.9), 52.2, .018, pan=.3); [put(paper(), 52.7 + 1.0 * rng.random(), .016, pan=.4) for k in range(34)]; put(gold(1.4), 53.3, .014)
put(room(3.2), 55.4, .008); put(clink(), 56.0, .010); put(room(4.4), 58.8, .008); put(cloth(.7), 59.2, .018); put(gold(2.4), 59.9, .014); put(cloth(.5), 61.6, .014)
put(stop_(.6), 63.38, .045); put(click(500, .04), 63.4, .030)
put(click(640, .04), 65.55, .035); put(room(2.2), 65.6, .010); put(cloth(.8), 65.7, .026); put(gold(2.0), 65.6, .020); [put(paper(), 66.2 + 1.2 * rng.random(), .012, pan=.5 * np.sin(k)) for k in range(14)]

# xr079: one sofa in a field at sunrise. The stretch is heard (cloth, springs), every month is a stitch, a call runs along the seam, and the sofa closes with a soft thump.
MUSIC.update(tension_start=11.9, tension_len=16.0, resolve=31.2, dip=27.9, dip_w=1.0, gain=1.25, motif=dict(start=0.0, bpm=63, minor=[196.0, 293.66, 392.0, 349.23, 293.66, 233.08], major=[196.0, 246.94, 293.66, 392.0, 493.88, 392.0], gain=.14))
_OC = [0, 1.83, 3.75, 5.95, 9.15, 12.02, 14.62, 17.05, 19.80, 23.58, 25.28, 27.20, 29.05, 30.60, 32.20, 35.45, 38.80, 42.80]; _NC = [0, 1.8667, 3.75, 5.75, 8.95, 11.95, 14.15, 17.45, 20.35, 24.25, 26.05, 28.0, 29.75, 32.2, 33.65, 37.35, 40.75, 45.2]
_raw = put                                                            # the cues below were written on the first clock; the real voice runs on another (film.py)
def put(x, t0, g=1.0, pan=0.0): _raw(x, float(np.interp(t0, _OC, _NC)), g, pan)
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 350, 2800) * np.sin(np.pi * t / d) ** 2 * (.65 + .35 * np.sin(2 * np.pi * 7 * t))
def stretch(d): t = t_(d); u = t / d; f = 70 + 120 * u ** 1.3; c = np.sign(np.sin(2 * np.pi * np.cumsum(9 + 16 * u) / SR)); return (bp(rng.standard_normal(len(t)), 260, 1500) * (.5 + .5 * np.clip(c, 0, 1)) + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR + 2.2 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR))) * env(d, .006, .25)
def spring(f=150, d=.9): t = t_(d); return sum(np.sin(2 * np.pi * f * k * t * (1 + .05 * np.exp(-t * 9)) + 3 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 5)) / k for k in (1, 2.76, 5.4)) * np.exp(-t * 4.5) * np.minimum(1, t / .003)
def field(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 380, 2) * 1.4 + bp(rng.standard_normal(len(t)), 2400, 5200) * .10) * (.7 + .3 * np.sin(2 * np.pi * .31 * t)) * env(d, .05, .2)
def bird(f=3100): t = t_(.16); return np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(2 * np.pi * 11 * t)) / SR) * np.sin(np.pi * t / .16) ** 2
def stitch(): t = t_(.05); return (bp(rng.standard_normal(len(t)), 1800, 6000) + .5 * np.sin(2 * np.pi * 900 * t)) * np.exp(-t * 80)
def wood(f=190): t = t_(.22); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 26) + bp(rng.standard_normal(len(t)), 300, 1800) * np.exp(-t * 40) * .5
def call(d=.6): t = t_(d); u = t / d; return (np.sin(2 * np.pi * np.cumsum(620 + 700 * u) / SR) * .6 + .35 * np.sin(2 * np.pi * np.cumsum(1240 + 1400 * u) / SR) + .5 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * u) ** 1.3
def soft(): t = t_(.6); return np.sin(2 * np.pi * (62 * t - 34 * t * t)) * np.exp(-t * 9) + lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 22) * .9
def btn(): t = t_(.035); return bp(rng.standard_normal(len(t)), 1200, 5200) * np.exp(-t * 130)
def crowd(d): t = t_(d); return bp(rng.standard_normal(len(t)), 260, 1100) * (.6 + .4 * np.sin(2 * np.pi * 3.1 * t)) * env(d, .05, .3)
put(soft(), 0, .13); put(stretch(1.83), 0, .050, pan=.1); put(field(1.83), 0, .030); put(spring(120, 1.2), .02, .022)
for k in range(1, 10): put(stitch(), 1.83 * (1 - (1 - k / 10) ** (1 / 1.9)), .022, pan=.3)
put(under(2.0), 1.80, .010); put(cloth(.45), 1.95, .016); put(wood(150), 2.92, .050); put(cloth(.3), 2.9, .020)                 # the fist bump
put(whoosh(.8), 3.55, .030); put(field(2.3), 3.7, .030); put(stretch(1.9), 3.8, .014); put(bird(), 4.3, .006, pan=-.5); put(bird(3400), 4.55, .005, pan=-.4)
put(field(3.3), 5.9, .016)
_u = np.linspace(0, 3.2, 3201); _s = lambda a, b: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(np.clip((_u - a) / (b - a), 0, 1)); _h = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((_u - a) / (b - a), 0, 1)); _v = .55 * _u - .4 + .41 + 15.55 * (.30 * _h(.15, 3.3) + .70 * _s(.25, 3.35))
for k in range(18): put(stitch(), 5.95 + float(np.interp(k, _v, _u)), .030, pan=.5 * np.sin(k * 1.7))   # eighteen numbers go by
put(whoosh(1.7), 6.75, .012); put(soft(), 8.62, .05)
put(stretch(2.5), 9.25, .026); [put(spring(110 + 14 * k, .8), 9.3 + .32 * k, .012, pan=.6 * np.sin(k * 2)) for k in range(6)]; put(field(2.8), 9.15, .018)
put(field(5.0), 12.0, .022)
for a in (12.10, 12.55, 13.00): put(cloth(.9), a, .020, pan=-.5); put(soft(), a + .78, .060, pan=-.4); put(spring(150, .5), a + .80, .008, pan=-.4)   # mom, dad, sis
for a in (14.75, 15.0, 15.57, 16.0, 16.45): put(stretch(.42), a, .030, pan=.15); put(spring(130 - 4 * (a - 14), .5), a + .36, .012)
put(whoosh(.5), 16.85, .018); [put(call(.9), a, .020, pan=.1) for a in (17.55, 18.05, 18.55)]; put(field(2.7), 17.0, .012); put(spring(96, 1.6), 17.9, .020); [put(spring(140, .6), a + .85, .010) for a in (17.55, 18.05, 18.55)]
for a, b in ((20.35, 20.9), (21.30, 21.85), (21.75, 22.25), (22.15, 22.62)): put(call(.55), a, .020); put(cloth(.4), b, .026); put(soft(), b + .44, .050)
put(field(3.8), 19.8, .016)
for a in (23.75, 24.35): put(call(.55), a, .018, pan=.3)
put(field(5.5), 23.6, .018); put(call(.9), 25.35, .010, pan=.4); put(call(.9), 26.2, .008, pan=.4); put(whoosh(1.2), 25.2, .014)
put(stretch(1.7), 27.2, .016, pan=.4); put(bird(2900), 27.5, .006, pan=.5); put(bird(3200), 28.55, .005, pan=-.5)
for a in (30.0, 30.62): _raw(stretch(.58)[::-1], a, .030, .3); _raw(whoosh(.55), a, .020, .4); _raw(soft(), a + .50, .09 if a < 30.5 else .15); _raw(spring(180, .6), a + .52, .016)        # two steps, and they sit side by side
for k in range(6): _raw(btn(), 31.50 + .11 * k, .045, -.2 + .1 * k)
_raw(bird(3000), 34.25, .006, .4); _raw(bird(3300), 34.5, .005, -.4)
put(crowd(1.7), 30.55, .020); put(bell(784), 30.62, .008); put(cloth(.3), 31.1, .010)
put(field(3.3), 32.15, .018); [put(soft(), 32.37 + .072 * k, .022 - .0004 * k, pan=.6 * np.sin(k * 2.1)) for k in range(24)]                       # twenty-five chairs land
put(stretch(2.0), 35.5, .018); put(field(3.4), 35.4, .020)
put(field(4.0), 38.8, .018); put(call(.5), 38.95, .016); put(stretch(1.9)[::-1], 39.25, .028); put(whoosh(1.5), 39.5, .022); put(soft(), 41.22, .14); put(spring(170, .9), 41.24, .018); put(bell(587), 41.3, .008); put(bell(880), 41.42, .006)
put(stretch(.85), 41.95, .030)
put(lp(rng.standard_normal(int(1.6 * SR)), 900) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 24 * np.arange(int(1.6 * SR)) / SR))), 30.6, .006, pan=.5)   # the projector behind them

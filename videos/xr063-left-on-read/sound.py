# xr063: her phone on a night desk (a soft pop for "Seen", typing dots that stop), her night room, a clock, a dry
# desert that lives in a monitor, a wall that drops stones. Music: a slow open question in minor, silence before the answer, major on "you don't know".
MUSIC.update(tension_start=6.0, tension_len=49.0, resolve=78.5, dip=39.3, dip_w=0.42, gain=.70, motif=dict(start=0.0, bpm=58, minor=[220.0, 329.63, 261.63, 329.63, 196.0, 293.66, 246.94, 293.66], major=[220.0, 329.63, 277.18, 329.63], gain=.09))
def air(d, g=.35): return under(d) * g
def cloth(d=.35): t = t_(d); return bp(rng.standard_normal(len(t)), 500, 3800) * np.sin(np.pi * t / d) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 9 * t))
def step(): t = t_(.22); return lp(rng.standard_normal(len(t)), 260) * np.exp(-t * 26) * 2 + .5 * np.sin(2 * np.pi * 72 * t) * np.exp(-t * 24)
def stone(): t = t_(1.0); return .9 * np.sin(2 * np.pi * (58 * t - 14 * t * t)) * np.exp(-t * 7) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 16) * 1.3 + bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 34) * .5
def grit(d=.9): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 5200) * (rng.random(len(t)) > .985) * 3 * np.exp(-t * 3.2)
def scan(d=.9): t = t_(d); f = 420 + 900 * (t / d); return (.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def beads(d=1.0, r=26): t = t_(d); y = np.zeros(len(t)); [y.__iadd__(np.where(t >= k / r, np.sin(2 * np.pi * (2600 + 500 * rng.random()) * (t - k / r)) * np.exp(-np.clip(t - k / r, 0, 9) * 160), 0)) for k in range(int(d * r))]; return y * env(d, .15, .3)
def wind(d): t = t_(d); return bp(rng.standard_normal(len(t)), 180, 900) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + 1)) * env(d, .4, .3)
def pop(f=1500): t = t_(.07); return np.sin(2 * np.pi * (f + 900 * t / .07) * t) * np.exp(-t * 55)
_put = put; LATE = 1.337      # the volunteers' job was added at 21.5 s: everything after it moves together
def put(x, at, g=.01, *a, **k): return _put(x, at + (LATE if at > 21.4 else 0), g * .80, *a, **k)      # everything a little under the voice
def zaps(a, b, g=.007, step=.062): [put(bp(rng.standard_normal(int(SR * .05)), 1800, 7000)[:len(t_(.05))] * np.exp(-t_(.05) * 60), a + k * step, g + .003 * (k % 3 == 0)) for k in range(int((b - a) / step))]; put(hum(b - a), a, .005)
def scrape(d=.35): t = t_(d); return bp(rng.standard_normal(len(t)), 240, 1700) * np.sin(np.pi * t / d) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 21 * t))      # stone against stone: a guess that does not fit
def fallin(a, g): put(whoosh(.36), a - .36, .012); put(stone(), a, g); put(grit(.6), a + .02, .018)
# her phone goes down, "Seen", the dots start and stop
put(air(2.7), 0, .010); put(cloth(.3), 0.0, .018); put(thump(120, .16), .26, .09); put(click(900, .05), .26, .05); put(pop(), .32, .030); [put(tick(k % 2 == 0), 1.32 + k * .16, .006) for k in range(5)]; put(sweep(520, 300, .2), 2.03, .008)
put(air(2.0, .3), 2.7, .007); put(cloth(.4), 2.7, .010); fallin(3.86, .085); put(whoosh(.3), 4.56, .010)
[put(tick(k % 2 == 0), 6.08 + k * .25, .014) for k in range(6)]; put(wind(1.55), 6.05, .012)
put(scan(.95), 7.90, .020); put(sweep(300, 760, .9), 8.6, .005); [put(tick(k % 2 == 0), 8.8 + k * .12, .003) for k in range(8)]
[(put(glass(), a, .010), put(click(900, .04), a, .012)) for a in (10.33, 10.52, 10.76)]; put(thump(60, .4), 10.78, .06); put(wind(1.4), 10.0, .008); put(air(1.9, .3), 11.4, .008); put(cloth(.7), 11.9, .012)
# the clear no lands
put(wind(1.4), 13.4, .010); fallin(14.19, .115); put(air(1.7, .3), 14.6, .006); put(cloth(.4), 16.4, .010)
# the study: a screen, rocks, the snake, the shock
put(hum(4.9), 17.8, .0035); [put(tick(k % 2 == 0), 19.45 + k * .42, .008) for k in range(8)]
put(wind(2.9), 21.45, .013); put(scan(1.7), 22.0, .024); put(beads(1.6, 24), 23.0, .006); put(thump(48, .6), 23.46, .06)
put(beads(1.6, 28), 24.4, .005); zaps(25.95, 26.95); put(scan(.8), 27.0, .012); put(thump(56, .5), 27.10, .08); put(zap(.18), 27.10, .016); zaps(27.10, 28.70, .008)
# almost certain, then 50-50
put(wind(2.6), 28.7, .011); put(scan(1.2), 28.95, .022); put(thump(48, .6), 30.68, .05); put(beads(1.0, 24), 30.3, .005)
put(scan(.7), 31.60, .020); put(thump(70, .3), 33.15, .05)
put(whoosh(.4), 34.05, .012); [put(tick(k % 2 == 0), 34.35 + k * .52, .005) for k in range(5)]
put(beads(1.0, 30), 36.85, .007); put(whoosh(.5), 36.77, .010); put(thump(44, .7), 38.41, .09); put(beads(1.6, 26), 38.5, .006)
[(put(thump(58, .16), 40.65 + k * .78, .055), put(thump(50, .16), 40.83 + k * .78, .035)) for k in range(3)]; put(hum(1.6), 42.9, .004); put(thump(56, .5), 44.48, .08); put(zap(.18), 44.48, .014); zaps(44.48, 45.05, .007)
# why: the alarm in the head, soft and round, never a siren
def bell2(): t = t_(.55); return (np.sin(2 * np.pi * 740 * t) + .5 * np.sin(2 * np.pi * 1110 * t)) * np.exp(-t * 7.5) * np.minimum(1, t / .012)
put(air(1.4, .3), 45.1, .008); put(cloth(.4), 45.3, .010); put(scan(.9), 46.55, .020); [put(bell2(), 47.50 + .92 * k, .010) for k in range(4)]; [put(thump(52, .3), 47.50 + .92 * k, .045) for k in range(4)]
put(wind(2.4), 50.83, .011); [(put(whoosh(.36), a - .10, .011), put(scrape(.35), a + .20, .020)) for a in (52.26 - LATE, 53.38 - LATE)]; put(whoosh(.3), 52.92 - LATE, .009); put(scrape(.8), 53.80 - LATE, .010)
put(sweep(300, 760, 1.0), 55.40 - LATE, .009); put(scan(1.0), 55.40 - LATE, .014); put(sweep(760, 300, .7), 56.75 - LATE, .008); put(scan(.7), 56.75 - LATE, .012); put(hum(2.0), 56.55, .003); put(scan(.35), 57.05, .016); put(pop(1200), 57.38, .022); put(scan(.35), 57.95, .016); put(pop(1400), 58.28, .022)
# back to the phone: maybe, maybe
put(air(4.8, .3), 58.6, .007); put(cloth(.5), 61.9, .012); put(wind(6.1), 64.84 - LATE, .011); [(put(whoosh(.36), a - .10, .011), put(scrape(.35), a + .20, .022), put(thump(54, .3), a + .40, .045)) for a in (66.34 - LATE, 67.74 - LATE, 69.14 - LATE)]; [put(whoosh(.3), a - LATE, .009) for a in (67.38, 68.66)]; put(scrape(.9), 69.95 - LATE, .010)
[put(bell2(), a, .010) for a in (69.72, 70.54)]; [put(thump(52, .3), a, .045) for a in (69.72, 70.54)]
put(wind(3.4), 71.45, .013)
for a, o in ((72.45, 72.94), (73.70, 73.92), (74.68, None)):
    put(whoosh(.36), a - .36, .012); put(stone(), a, .085); put(grit(.6), a + .02, .018)
    if o: put(whoosh(.3), o, .008)
put(cloth(.4), 75.0, .010); [put(tick(k % 2 == 0), 77.23 + k * .16, .005) for k in range(6)]; put(sweep(520, 300, .2), 78.28, .007); put(wind(1.8), 78.7, .010); put(cloth(.8), 79.2, .014)
put(wind(3.3), 80.48, .013); put(whoosh(.6), 81.41, .020); put(stone(), 81.83, .05); put(bell(392), 82.28, .004)

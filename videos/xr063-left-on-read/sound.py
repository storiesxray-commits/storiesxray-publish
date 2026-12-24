# xr063 "The Other Phone": the desk of the one who read it (wood, a sleeve, two steps away, a tiny lock click), her night room, a dry
# desert that lives in a monitor, a wall that drops stones. Music: a slow open question in minor, silence before the answer, major on "you don't know".
MUSIC.update(tension_start=6.2, tension_len=24.0, resolve=49.6, dip=30.05, dip_w=0.42, gain=1.0, motif=dict(start=0.0, bpm=58, minor=[220.0, 329.63, 261.63, 329.63, 196.0, 293.66, 246.94, 293.66], major=[220.0, 329.63, 277.18, 329.63], gain=.09))
def air(d, g=.35): return under(d) * g
def cloth(d=.35): t = t_(d); return bp(rng.standard_normal(len(t)), 500, 3800) * np.sin(np.pi * t / d) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 9 * t))
def step(): t = t_(.22); return lp(rng.standard_normal(len(t)), 260) * np.exp(-t * 26) * 2 + .5 * np.sin(2 * np.pi * 72 * t) * np.exp(-t * 24)
def stone(): t = t_(1.0); return .9 * np.sin(2 * np.pi * (58 * t - 14 * t * t)) * np.exp(-t * 7) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 16) * 1.3 + bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 34) * .5
def grit(d=.9): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 5200) * (rng.random(len(t)) > .985) * 3 * np.exp(-t * 3.2)
def scan(d=.9): t = t_(d); f = 420 + 900 * (t / d); return (.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def beads(d=1.0, r=26): t = t_(d); y = np.zeros(len(t)); [y.__iadd__(np.where(t >= k / r, np.sin(2 * np.pi * (2600 + 500 * rng.random()) * (t - k / r)) * np.exp(-np.clip(t - k / r, 0, 9) * 160), 0)) for k in range(int(d * r))]; return y * env(d, .15, .3)
def wind(d): t = t_(d); return bp(rng.standard_normal(len(t)), 180, 900) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + 1)) * env(d, .4, .3)
# the reader's desk
put(air(2.95), 0, .010); put(cloth(.3), 0.0, .018); put(thump(120, .16), .26, .10); put(click(900, .05), .26, .05); put(cloth(.5), 1.30, .016); put(step(), 1.95, .055, pan=.4); put(step(), 2.45, .035, pan=.6); put(click(1500, .03), 2.36, .030)
# her room
put(air(2.0, .3), 2.95, .007); put(air(3.0, .3), 6.3, .006); put(cloth(.4), 2.95, .010); put(blip(1180, .09), 3.52, .010); put(wind(1.6), 6.15, .006)
put(scan(.95), 8.05, .020); put(sweep(300, 760, .9), 8.75, .005); [put(tick(k % 2 == 0), 8.95 + k * .12, .003) for k in range(8)]
# the sentence changes its tone
put(whoosh(.45), 9.95, .014); [put(glass(), a, .010) for a in (10.05, 10.36, 10.70)]; put(thump(60, .4), 10.70, .05); put(wind(1.2), 10.05, .009)
put(air(1.9, .3), 11.3, .008); put(cloth(.7), 11.7, .012)
# the gap: wind, then a stone that fits
put(wind(1.2), 13.15, .016); put(whoosh(.42), 13.84, .020); put(stone(), 14.25, .16); put(grit(), 14.27, .030); put(air(2.2, .3), 14.3, .006); put(cloth(.4), 16.6, .010)
# the desert, then the monitor
put(wind(1.9), 18.0, .015); put(hum(2.0), 19.75, .0035); put(cloth(.3), 20.2, .007); put(click(500, .05), 19.8, .012)
put(scan(1.4), 21.62, .024); put(beads(1.7, 24), 22.3, .006); put(thump(48, .6), 23.14, .06); [put(bp(rng.standard_normal(int(SR * .05)), 1800, 7000)[:len(t_(.05))] * np.exp(-t_(.05) * 60), 23.0 + k * .062, .007 + .003 * (k % 3 == 0)) for k in range(14)]; put(hum(.95), 22.98, .005)
put(scan(.55), 24.2, .020); put(zap(.18), 24.74, .012); put(scan(.45), 25.0, .020); put(zap(.18), 25.46, .012); put(thump(70, .3), 25.46, .04)
put(whoosh(.4), 25.78, .012); [put(tick(k % 2 == 0), 26.05 + k * .52, .005) for k in range(4)]
put(beads(1.1, 30), 28.45, .007); put(whoosh(.5), 28.4, .010)
[put(scan(.55), 30.4 + .74 * k, .014) for k in range(3)]; put(thump(44, .7), 30.54, .09); [put(zap(.15), 30.98 + .74 * k, .009) for k in range(3)]
put(wind(2.5), 32.5, .010); put(scan(1.9), 32.75, .010); put(thump(50, .5), 34.35, .05)
# back to the wall: a question of stone, three guesses, then nothing
put(click(1500, .03), 38.62, .014); put(cloth(.5), 39.6, .012); put(tick(), 40.1, .004); put(wind(2.2), 41.1, .013); put(whoosh(.42), 41.92, .018); put(stone(), 42.32, .13); put(grit(), 42.34, .026)
put(whoosh(.3), 43.16, .008)
for a, o in ((43.90, 44.84), (45.62, None)):
    put(whoosh(.36), a - .36, .012); put(stone(), a, .085); put(grit(.6), a + .02, .018)
    if o: put(whoosh(.3), o, .008)
put(cloth(.4), 46.5, .010); put(whoosh(.6), 48.40, .020); put(wind(1.6), 48.5, .014); put(cloth(.8), 49.9, .014); put(wind(3.4), 51.5, .013); put(bell(392), 53.2, .004)

# xr063: a quiet room. Room tone, a soft pop per typing dot that never becomes a message; a typewriter that gets faster; one stamp
# thud and then stillness against a paper tremble; a coin that whirrs and never falls; at the end everything drops out: the blank.
MUSIC.update(tension_start=6.2, tension_len=28.0, resolve=49.5, dip=30.2, dip_w=0.3, gain=1.05, motif=dict(start=0.0, bpm=58, minor=[220.0, 329.63, 261.63, 329.63, 196.0, 293.66, 246.94, 293.66], major=[220.0, 329.63, 277.18, 329.63], gain=.09))
C = [0, 6.2, 11.45, 18.1, 34.98, 38.2, TOT]
def room(d): return under(d) * .35
def key(): t = t_(.06); return (bp(rng.standard_normal(len(t)), 1200, 5200) * np.exp(-t * 90) + .6 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 70))
def coin_spin(d, f=9.0 / np.pi): t = t_(d); return bp(rng.standard_normal(len(t)), 2400, 6000) * (.55 + .45 * np.sin(2 * np.pi * f * t)) ** 2 * env(d, .4, .4)
put(thump(46, .6), 0, .09); put(room(C[1]), 0, .008)
for k in range(3): put(bubble(620 + 60 * k), .62 + k * .16, .008)
put(sweep(520, 300, .28), 2.38, .006); put(thump(52, .4), 5.05, .035)
T0, rate = 6.2 + .12, 12.5; L = ["they hate me", "I ruined it", "they laughed", "it's over"]
for li, s in enumerate(L):
    t0 = T0 + sum(len(x) for x in L[:li]) / rate + li * .27
    for k, ch in enumerate(s): put(key(), t0 + k / rate, .016 if ch != " " else .009)
    if li < 3: put(bell(1567), t0 + len(s) / rate, .004); put(whoosh(.22), t0 + len(s) / rate + .03, .006)
put(room(C[2] - C[1]), C[1], .007); put(whoosh(.35), C[2] - .1, .010); put(room(C[3] - C[2]), C[2], .007)
put(whoosh(.30), 11.98, .006); put(thud(), 12.28, .022); put(paper(.12), 12.45, .006); put(whoosh(.7), 12.75, .007)          # the stamp takes ink
put(thud(), 14.21, .07); put(thump(48, .5), 14.21, .06); put(paper(.2), 14.55, .010); put(whoosh(.8), 14.75, .006)
for k in range(9): put(paper(.10), 15.2 + k * .30, .0035 + .0004 * k)
put(whoosh(.4), C[3] - .12, .012); put(hum(C[4] - C[3]), C[3], .003); put(coin_spin(C[4] - C[3]), C[3], .0021)
for k in range(14): put(bp(rng.standard_normal(int(SR * .05)), 1800, 7000) * np.exp(-t_(.05) * 60), 20.6 + k * .067, .010 + .004 * (k % 3 == 0))          # the arc crackles
put(hum(1.0), 20.58, .006); put(click(700, .05), 21.75, .03); put(hum(1.4), 21.8, .005); put(tick(), 22.7, .006); put(tick(False), 25.9, .006); put(thump(50, .4), 25.1, .045); put(thump(46, .6), 30.52, .07)
for k in range(14): put(tick(k % 2 == 0), 30.9 + k * .27, .0035)
put(room(TOT - C[5]), C[5], .007); put(coin_spin(11.2), C[5], .0034)
for k in range(11): put(paper(.14), 39.05 + 3.05 + k * .36 + 1.45, .007)
for k in range(3): put(bubble(620 + 60 * k), 47.0 + k * .16, .008)
put(sweep(520, 300, .28), 48.5, .006); put(whoosh(1.3), 48.85, .014); put(bubble(470), 52.95, .010); put(bell(392), 53.2, .005)

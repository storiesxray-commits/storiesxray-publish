# xr062: a wet crossing at night. Rain-damp street tone and distant traffic; a low hit on frame 0; the motorcycle is audible
# in plain hearing too (soft engine pass). Rewind = tape-like reverse sweep. Study: a dry room, one soft tick per car that goes
# dark. Eye tunnel: air + sub. Trapdoor: wood/steel clack. The fall: air, falling tone. Echo: the street again.
C = [0, 5.3, 9.45, 11.05, 14.4, 17.7, 28.62, 32.95, 39.35, 44.7, TOT]
MUSIC.update(tension_start=5.3, tension_len=33.0, resolve=49.0, dip=19.15, dip_w=0.3)
def moto_pass(d, f0=62, f1=54):
    t = t_(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + .6 * np.sin(2 * ph + .4) + .35 * np.sin(3 * ph) + .25 * lp(rng.standard_normal(len(t)), 500)
    return lp(x * (1 + .35 * np.sin(ph / 2)), 900) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
def street(d): return under(d) * .5 + hp(lp(rng.standard_normal(int(SR * d)), 2600), 700) * env(d, .3, .3) * .10
# S1 the crossing
put(thump(46, .6), 0, .11); put(street(C[1]), 0, .010)
put(moto_pass(2.7), .45, .020); put(whoosh(.7), .3, .006); put(whoosh(.7), 2.5, .006)
put(click(900, .04), 3.82, .035); put(blip(880, .08), 3.84, .010)          # relay click: green
# S2 the eye
put(whoosh(.35), C[1] - .12, .012); put(hum(C[2] - C[1]), C[1], .003)
for k in range(4): put(heartbeat(), C[1] + .35 + k * .95, .022)
put(thump(55, .35), 8.25, .045)
# S3 rewind, X-ray line
put(sweep(1700, 260, 1.15), C[2], .010); put(whoosh(.5), C[2], .018); put(zap(.5), 10.05, .014); put(thump(50, .4), 10.68, .05)
# S4 the motorcycle comes by
put(moto_pass(3.4, 58, 66), C[3] - .05, .030); put(street(C[4] - C[3]), C[3], .009); put(click(1200, .04), 12.3, .012)
# S5 inside the pupil
put(whoosh(.4), C[4] - .12, .014); put(hum(C[5] - C[4]), C[4], .003); put(bell(523), 14.95, .004)
for k in range(3): put(heartbeat(), C[4] + .5 + k * .95, .022)
put(thump(46, .55), 15.85, .05)
# S6 one hundred cars: ticks while they go dark
put(whoosh(.7), C[5] - .1, .012); put(hum(C[6] - C[5]), C[5], .003); put(thump(50, .5), 19.44, .06)
for k in range(26): put(tick(k % 3 == 0), 19.68 + k * .034, .0045)
put(moto_pass(1.2, 60, 74), 21.4, .014); put(whoosh(.6), 21.7, .008); put(thump(52, .45), 24.18, .05)
for k in range(12): put(tick(k % 3 == 0), 23.34 + k * .062, .0045)
put(moto_pass(1.6, 66, 56), 24.75, .012); put(bell(659), 28.2, .004)
# S8 out of the eye, down the road, through the gate
put(whoosh(.9), C[7] - .25, .018); put(under(C[8] - C[7]), C[7], .007); put(sweep(70, 130, 3.0), C[7], .006)
for T0 in (37.74, 38.20, 38.70): put(thud(), T0, .035); put(click(420, .05), T0 + .02, .02)
put(whoosh(.6), 38.8, .016)
# S9 the fall: the doors close
put(sweep(420, 120, 4.6), C[8], .005); put(under(C[9] - C[8]), C[8], .008); put(whoosh(.9), C[8], .012)
put(thump(44, .6), 40.1, .055); put(thud(), 43.75, .05); put(rumble(1.0), 43.7, .004)
# S10 the same crossing, looking for it
put(whoosh(.4), C[9] - .12, .012); put(street(TOT - C[9]), C[9], .010); put(whoosh(.7), 45.0, .005); put(whoosh(.7), 47.1, .005)
put(moto_pass(3.4), 49.7, .022); put(zap(.5), 50.3, .012); put(bell(392), 51.4, .006); put(bell(523), 51.55, .004)

# xr061 "The Woman in the Mirror". Two rooms and one body: THEN (cotton, breath, warm air), NOW (a clock and wool), INSIDE (blood heard from within).
# The son's light is one wet glass note (A5), the mother's is the same note a fifth lower (D5): the ear learns whose cell it is. The clock stops when
# she understands (s32). No real clip audio, everything is synthesised here.
_put = put
def put(x, t, g=1.0, pan=0.0): _put(x, t, g * 2.1, pan)
MUSIC.update(tension_start=18.0, tension_len=60.0, resolve=99.9, dip=81.2, dip_w=0.5, gain=1.55, sfx_duck=1.0, sting_gain=0.7,
             motif=dict(start=5.9, bpm=60, minor=[220.0, 261.63, 329.63, 440.0, 392.0, 329.63], major=[220.0, 277.18, 329.63, 440.0, 554.37, 440.0], gain=0.20))
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 2600) * np.sin(np.pi * t / d) ** 2
def breath(d=1.3): t = t_(d); return bp(rng.standard_normal(len(t)), 350, 1500) * np.sin(np.pi * t / d) ** 2 * .8
def warm(d): t = t_(d); return lp(rng.standard_normal(len(t)), 380, 3) * 2.2 * env(d, .3, .4)
def clock(a, b, g=.010):
    k = 0; t = a
    while t < b: put(tick(k % 2 == 0), t, g, pan=.25); t += .5; k += 1
def his(d=1.6, f=880.): t = t_(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.007 * t) + .12 * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 2.6) * np.clip(t / .02, 0, 1)
def hers(d=1.6): return his(d, 587.33)
def blood(d): t = t_(d); p = .55 + .45 * np.clip(np.sin(2 * np.pi * 1.0 * t), 0, 1) ** 2; return (lp(rng.standard_normal(len(t)), 260, 3) * 3.0 + bp(rng.standard_normal(len(t)), 300, 900) * .25) * p * env(d, .15, .25)
def squash(): t = t_(.5); f = 210 - 120 * t / .5; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .5) ** 2 + bp(rng.standard_normal(len(t)), 300, 1200) * .25 * np.sin(np.pi * t / .5) ** 3
def beatm(): return lp(heartbeat(), 260)
def fibre(d=.25): t = t_(d); return bp(rng.standard_normal(len(t)), 900, 2400) * np.exp(-t * 16) * .6
# 1. then: she rocks him; the light leaves his head and stays in her
put(warm(2.6), 0, .016); put(cloth(.8), 0, .016); put(his(2.4), .62, .030); put(breath(1.5), .2, .012); put(cloth(.7), 1.3, .012)
# 2. now: the mirror; the scan goes down her reflection; one heartbeat
clock(2.7, 5.0); put(cloth(.5), 3.1, .012); put(cloth(.6), 4.55, .016); put(zap(1.3), 4.98, .012); put(sweep(900, 260, 1.3), 4.98, .006); put(his(1.6), 5.55, .034); put(beatm(), 5.92, .16); put(whoosh(.8), 6.35, .010)
# 3. inside: blood; three of them come by
put(blood(3.9), 7.08, .050); put(his(1.2), 7.7, .018, -.3); put(his(1.2, 987.77), 8.25, .012, .3); put(squash(), 10.05, .020); put(his(1.5), 10.3, .024)
# 4. then again
put(warm(2.8), 10.95, .016); put(cloth(.9), 11.6, .014); put(breath(1.4), 12.2, .012)
# 5. the belly opens; what feeds him travels down the cord; the wall between two rivers
put(cloth(.7), 13.8, .012); put(zap(.95), 13.85, .012); put(sweep(300, 760, .95), 13.85, .005); put(beatm(), 14.9, .10); put(beatm(), 15.35, .08); put(beatm(), 15.8, .10)
for k in range(5): put(bubble(300 + 40 * k), 15.45 + .16 * k, .014, pan=-.3 + .15 * k)
put(whoosh(.7), 16.2, .012); put(blood(2.2), 16.6, .045, -.35); put(blood(2.2), 16.6, .045, .35)
# 6. one slips across
put(blood(4.3), 18.72, .034); put(fibre(.5), 19.75, .012); put(squash(), 20.9, .030); put(squash(), 21.45, .009); put(his(1.8), 22.45, .024); put(whoosh(.6), 22.35, .008)
# 7. he goes up into the light, and comes back
put(cloth(.5), 23.0, .016); put(whoosh(.9), 24.7, .010); put(cloth(.6), 25.5, .014); put(warm(3.4), 22.95, .012)
# 8. some stay
put(blood(1.6), 26.42, .036); put(whoosh(.9), 26.2, .007); put(thump(70, .25), 27.12, .050); put(his(1.3), 27.15, .034)
# 9. eight tubes: glass, liquid settling
put(warm(4.8), 27.95, .006); put(glass(), 28.0, .010, -.3); put(trickle(1.4), 28.0, .010)
for k in range(8): put(glass(), 28.5 + .30 * k, .006 + .0008 * k, pan=-.4 + .11 * k)
put(whoosh(2.2), 28.6, .006)
# 10. down into one cell; the Y wakes
put(under(1.3), 32.6, .012); put(whoosh(1.0), 32.75, .014); put(airin(3.4), 33.8, .010); put(his(2.2), 36.42, .040); put(thump(52, .5), 36.44, .06)
# 11. "And?": only the clock
clock(37.55, 38.8, .014)
# 12. six answers, two silences
for a, p in zip((.62, .84, 1.06, 1.28, 1.5, 1.72), (-.4, -.15, .1, .4, -.25, .2)): put(his(1.5, (880., 987.77, 1108.73, 1174.66, 1318.5, 1479.98)[int(round((a - .62) / .22))]), 38.8 + a, .020, pan=p)
put(under(3.4), 38.8, .005)
# 13. twenty-seven years go by over her shoulder: birds, rain, birds
put(warm(3.4), 42.28, .014); put(trickle(1.0), 43.5, .012)
for t0 in (42.7, 43.05, 45.0, 45.2): put(blip(2600 + 300 * rng.random(), .09), t0, .006, pan=.4)
put(cloth(.5), 42.6, .012)
# 14. twenty-seven YEARS
clock(45.7, 48.0, .012); put(thump(50, .5), 46.83, .06); put(cloth(.6), 46.3, .014)
# 15. the body has noticed
put(breath(1.6), 48.3, .016); put(beatm(), 49.0, .10); put(beatm(), 50.0, .11)
for k in range(5): put(fibre(.35), 48.9 + .3 * k, .012, pan=(-.6, .6, -.4, .5, 0)[k])
# 16. the guard cell hunts
put(blood(4.3), 50.62, .040)
for k in range(7): put(fibre(.3), 51.0 + .38 * k, .013, pan=-.5 + .1 * k)
put(squash(), 53.2, .040); put(thump(58, .5), 53.35, .08); put(bubble(180), 53.9, .020); put(bubble(150), 54.2, .016); put(his(1.0), 54.3, .012, .5)
# 17. it feels him, and lets him be
put(blood(3.2), 54.82, .034); put(fibre(.4), 55.2, .012); put(fibre(.4), 55.7, .012); put(airin(1.6), 56.4, .010); put(his(2.0), 56.6, .028)
# 18. whose cell it is
put(under(2.9), 58.0, .010); put(his(2.2), 58.1, .016); put(breath(1.2), 58.9, .008)
# 19. she looks down at herself
clock(60.9, 63.6, .010); put(cloth(.5), 61.1, .014); put(breath(.9), 62.8, .012)
# 20. the mouse asleep: tiny fast heart, straw
put(warm(3.4), 63.7, .010); put(paper(.3), 63.9, .006); put(paper(.3), 65.1, .005)
for k in range(16): put(lp(thump(150, .10), 700), 63.8 + k / 3.2 * .625, .040)
# 21-22. the heart as a landscape; they arrive; some join in
for k in range(10): put(beatm(), 66.88 + .6 * k, .13)
put(whoosh(1.2), 68.6, .010)
for k in range(8): put(his(.7, (880., 987.77, 1108.73, 1318.5)[k % 4]), 68.95 + .11 * k, .010, pan=-.4 + .1 * k)
put(squash(), 71.3, .009); put(his(1.6), 72.6, .014)
# 23. fixing her?
put(cloth(.4), 73.2, .010); put(breath(.8), 74.5, .012); clock(73.1, 75.1, .007)
# 24. the opposite: the same heart limps, the notes sink
for t0 in (75.2, 75.8, 76.4, 77.0, 77.6, 78.45): put(beatm(), t0, .13 if t0 < 77.8 else .08)
put(sweep(440, 300, 1.2), 77.75, .006); put(his(1.4, 783.99), 77.95, .016)
# 25. a scan that cannot open her
put(warm(2.8), 78.85, .012); put(zap(.9), 79.2, .008); put(sweep(300, 460, .9), 79.2, .005); put(airin(1.1), 80.1, .006)
# 27-28. a shape in the dark; then all of them
put(airin(3.2), 85.45, .012); put(thump(44, .8), 87.7, .06); put(whoosh(1.6), 88.95, .010)
for k in range(22): put(bell((440., 554.37, 659.25, 880.)[k % 4]), 89.2 + 1.7 * k / 21., .0045, pan=.6 * np.sin(k * 1.7))
# 29. my brain
put(cloth(.35), 92.2, .016); put(zap(.8), 92.7, .013); put(sweep(320, 900, .8), 92.7, .006); put(his(1.4), 93.4, .034); put(whoosh(.6), 93.6, .010)
# 30. thirty-seven
for k in range(37): put(his(.6, (880., 987.77, 1108.73, 1318.5, 1479.98, 1760.)[k % 6]), 95.15 + 1.0 * (k / 36.) ** .9, .0060, pan=.7 * np.sin(k * 2.3))
put(thump(50, .6), 96.1, .06)
# 31. among nerve fibres
put(under(2.2), 97.5, .010); put(his(2.0), 97.7, .020); put(fibre(.4), 98.3, .006)
# 32. on her chest; the clock has stopped
put(cloth(.7), 100.1, .016); put(breath(1.6), 101.3, .012)
# 33. the other way: her note
put(blood(2.2), 103.0, .036); put(squash(), 103.7, .028); put(hers(1.8), 104.5, .034)
# 34. she rocks him; her light goes into him
put(warm(3.0), 105.15, .014); put(cloth(.9), 105.4, .014); put(hers(2.0), 107.25, .030)
# 35. still there
put(warm(4.6), 108.05, .007); put(zap(.95), 108.4, .010); put(sweep(700, 300, .95), 108.4, .005); put(hers(2.0), 109.7, .032); put(sweep(300, 520, .85), 110.6, .004); put(breath(.6), 112.0, .010)
# 36. both lights; one heartbeat; the note that opens the video
put(warm(2.4), 113.45, .016); put(cloth(.9), 113.7, .014); put(beatm(), 114.44, .15); put(his(2.0), 114.5, .030)
# inserts of the second cut: a mother and hers; the arms of the guard cell shut on the germ
put(cloth(.6), 31.55, .012); put(breath(1.0), 31.6, .010); put(squash(), 53.35, .026); put(fibre(.5), 53.2, .012)

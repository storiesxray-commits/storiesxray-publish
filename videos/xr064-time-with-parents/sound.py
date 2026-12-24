# xr064: a quiet kitchen at night. Frame 0 hits with the phone buzzing on wood (Mom calling) until it gives up; the family
# table: a clock ticking too fast, cutlery, places lifting away; thirty years of days: one soft tick per lit day, then the 300
# fly with air and settle with a hollow click; the hourglass: sand trickle and a low drone, the sting; the study: marbles clicking
# into glass, a cardboard box sliding, marbles hopping; the payoff: the music drops out just before 'end'; outgoing ring tone.
C = [0, 6.75, 14.95, 25.2, 32.6, 45.9, 53.8, TOT]
_put = put
def put(x, t, g=1.0, pan=0.0): _put(x, t, g * 1.5, pan)   # effects present but well under the voice
MUSIC.update(tension_start=6.75, tension_len=38.0, resolve=48.3, dip=51.5, dip_w=0.35, gain=1.5, sfx_duck=1.0, sting_gain=0.5,
             motif=dict(start=0.0, bpm=60, minor=[196.0, 293.66, 392.0, 466.16, 392.0, 293.66], major=[196.0, 293.66, 392.0, 493.88, 587.33, 493.88], gain=0.2))
def buzz(d):   # phone vibrating on a wooden table: 150 Hz motor + rattle
    t = t_(d); return (np.sin(2 * np.pi * 152 * t) * .6 + bp(rng.standard_normal(len(t)), 180, 900) * .8) * env(d, .03, .05)
def marble(): t = t_(.09); return (np.sin(2 * np.pi * 2650 * t) + .6 * np.sin(2 * np.pi * 4100 * t)) * np.exp(-t * 60) + hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120) * .4
def slide(d): t = t_(d); return bp(rng.standard_normal(len(t)), 200, 1600) * env(d, .1, .25)
def ring(): t = t_(1.6); return (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * .5 * env(1.6, .02, .05)
# 1. call: hit on frame 0, vibration bursts every 1.7 s until the missed call (6.1)
put(thump(46, .6), 0, .09); put(under(C[1]), 0, .006)
for k in range(4): put(buzz(.9), k * 1.7, .010)
put(blip(900, .08), 6.1, .006)
# 2. table: a fast clock, cutlery, then each place lifts away and the room goes quiet
put(whoosh(.35), C[1] - .1, .010); put(under(C[2] - C[1]), C[1], .007)
for k in range(int((11.56 - C[1]) / .25)): put(tick(k % 2 == 0), C[1] + .1 + k * .25, .004)
put(click(2600, .04), 7.3, .010); put(click(2300, .04), 8.6, .008)
for j in range(5): put(whoosh(.3), 11.56 + .15 + j * .36, .006); put(glass(), 11.56 + .1 + j * .36, .004)
put(thump(44, .7), 13.69, .07)
# 3. days: one tick per lit day near the camera, then the flight and the settle
put(under(C[3] - C[2]), C[2], .006); put(whoosh(.4), C[2] - .1, .010)
for k in range(10): put(tick(k % 2 == 1), 18.13 + k * .07, .004)
put(sweep(300, 900, 1.2), 19.9, .004); put(whoosh(1.4), 21.25, .014)
for k in range(12): put(click(1500 + 60 * k, .03), 22.4 + k * .045, .006)
put(thump(52, .5), 23.6, .05)
# 4. hourglass in the dark: sand and a drone under the sting
put(trickle(C[4] - C[3]), C[3], .0025); put(hum(C[4] - C[3]), C[3], .003); put(whoosh(.35), C[3] - .1, .010)
# 5. study: marbles falling into the tubes, the box, the hop
put(under(C[5] - C[4]), C[4], .006); put(whoosh(.35), C[4] - .1, .010)
for i in range(100): put(marble(), C[4] + .5 + (36.6 - C[4] - .5) * (i / 99) ** .8, .006 + .002 * (i % 3), pan=(-.3 if i % 2 else .3))
put(thump(50, .4), 36.85, .04); put(slide(1.1), 40.2, .010); put(thud(), 41.3, .035)
for j in range(45): put(marble(), 43.75 + j * .026 + .55, .005, pan=-.2)
put(bell(784), 45.1, .003)
# 6. sand: trickle, riser, then the music and the room drop away just before 'end'
put(whoosh(.35), C[5] - .1, .010); put(trickle(C[6] - C[5]), C[5], .003); put(sweep(200, 520, 3.2), 48.3, .003)
put(airin(1.6), 51.4, .006)
# 7. calling back: outgoing ring, the phone picked up
put(under(TOT - C[6]), C[6], .006); put(whoosh(.3), C[6] - .1, .008); put(ring(), 54.0, .004); put(slide(.4), 55.95, .006)

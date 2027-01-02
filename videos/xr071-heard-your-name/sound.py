# xr071 "The Ring With No Centre": white ring = a real sound (it has water, wood or air in it); mint ring = a ghost, the same note backwards, with no place.
# 1/1/2027 short cut: times are on the OLD 105 s clock and put() moves them with seg.json (recut.py); what was cut away is dropped.
# Between 23.8 and 33.6 (old clock) there is no music at all: the viewer is taking a listening test. At 30.00 nothing plays, on purpose.
import json as _j; _G=_j.load(open(f'{ROOT}/videos/{VID}/seg.json'))
def old(t):
    for (a,b),f in zip(_G['seg'],_G['off']):
        if a-.001<=t<b-.001: return f+t-a
MUSIC.update(tension_start=16.0, tension_len=19.0, resolve=56.8, dip=2.55, dip_w=.9, gain=1.30, sfx_duck=1.0, sting_gain=.62, mute=[(6.25, 16.8), (54.4, 56.7)], motif=dict(start=0.0, bpm=46, minor=[293.66, 440.0, 349.23, 329.63, 220.0], major=[293.66, 440.0, 369.99, 554.37, 440.0], gain=.13))
_put = put
def put(x, at, g=.01, *a, **k):
    t = old(at)
    if t is not None: return _put(x, t, g * 1.35, *a, **k)
def room(d): return under(d) * .35
def cloth(d=.4): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3200) * np.sin(np.pi * t / d) ** 2 * (.65 + .35 * np.sin(2 * np.pi * 7 * t))
def page(d=.45): t = t_(d); return (hp(rng.standard_normal(len(t)), 2200) * .8 + bp(rng.standard_normal(len(t)), 600, 1800)) * np.sin(np.pi * t / d) ** 1.4 * (.5 + .5 * np.sin(2 * np.pi * 11 * t + 1))
def lamp(d): t = t_(d); return (np.sin(2 * np.pi * 120 * t) + .35 * np.sin(2 * np.pi * 240 * t)) * env(d, .3, .3)
def clock(): t = t_(.05); return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 170) + .5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t * 120)
def real(f=1000, d=.35): t = t_(d); return np.sin(2 * np.pi * f * t) * env(d, .012, .06)
def hall(d=1.5, f=1000): t = t_(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 3.6) * env(d, .03, .3)          # the pool gives the beep its tail
def ghost(d=1.1, f=1000): t = t_(d); return (np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * 4.6 * t)) + .4 * np.sin(2 * np.pi * f * .5 * t)) * (t / d) ** 2.4 * env(d, .02, .10)
def swell(d=1.4, f=220.): t = t_(d); return sum(np.sin(2 * np.pi * f * k * t + k) / (k + .6) for k in (1, 1.5, 2)) * np.sin(np.pi * t / d) ** 1.6
def drip(f=900): t = t_(.38); return np.sin(2 * np.pi * (f * t + 420 * t * t)) * np.exp(-t * 14) * np.minimum(1, t / .004)
def clink(): f = 2100 + 1700 * rng.random(); t = t_(.22); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.71 * t)) * np.exp(-t * 32)
def scanl(d=.9): t = t_(d); f = 420 + 800 * (t / d); return (.32 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .45 * bp(rng.standard_normal(len(t)), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def breath(d=1.6): t = t_(d); return bp(rng.standard_normal(len(t)), 260, 1100) * np.sin(np.pi * t / d) ** 2
def night(d): t = t_(d); return bp(rng.standard_normal(len(t)), 3800, 5200) * .10 * (.5 + .5 * np.sin(2 * np.pi * 14 * t)) * env(d, .5, .5) + under(d) * .3
def tile(d): t = t_(d); return bp(rng.standard_normal(len(t)), 180, 620) * env(d, .5, .4)
# 1. the page, the call, the empty house
put(tile(1.4), 0, .012); put(swell(1.3), .0, .030); put(thump(95, .16), .10, .050); put(thump(90, .16), .82, .045)
put(swell(.9, 330.), 1.18, .016); put(whoosh(.9), 2.12, .010); put(tile(1.8), 2.12, .012); put(clock(), 2.5, .010, pan=-.5); put(clock(), 3.5, .008, pan=-.5)
put(tile(1.0), 3.94, .010); put(swell(1.3, 293.7), 4.2, .012); put(swell(1.3, 293.7), 5.75, .010); put(thump(120, .12), 6.42, .030, pan=.3); put(lp(rng.standard_normal(int(SR * .3)), 700) * np.exp(-np.arange(int(SR * .3)) / 3000.), 6.43, .02, pan=.3)
put(room(2.0), 8.15, .008); put(cloth(.4), 8.3, .012)
for k in range(2): put(clock(), 8.6 + k, .010, pan=-.5)
for k, a in enumerate((1.16, 1.32, 1.47, 1.62, 1.76)): put(blip(560 + 90 * k, .12), a, .016, pan=.5 - .12 * k); put(click(900, .02), a + .02, .008)
# 2. one float, 375 floats, 135
put(tile(8.0), 10.1, .007); put(clink(), 10.2, .022)
for k in range(64): put(clink(), 11.3 + 2.7 * (k / 63.) ** .6, .0045 + .003 * rng.random(), pan=.6 * np.sin(k * 2.1))
put(swell(2.4, 220.), 11.6, .016)
for k in range(44): put(clink(), 16.12 + 1.1 * rng.random(), .0050, pan=.6 * np.sin(k * 1.7))
put(ghost(1.3, 880), 16.1, .010)
# 3. alone; the headphones
put(room(2.5), 18.0, .008); put(lamp(2.5), 18.0, .0040); put(room(1.6), 20.4, .007); put(click(900, .03), 20.62, .020); put(cloth(.5), 21.3, .010)
put(click(700, .03), 22.20, .030); put(lamp(1.6), 22.1, .0035); put(swell(1.3, 250.), 22.45, .014)   # the lamp goes down, the squares come up
# 4. THE TEST. two real beeps. then the squares alone: nothing
put(tile(3.0), 23.86, .009); put(swell(1.3, 250.), 24.15, .012); put(drip(620), 24.05, .016, pan=.4)
for a in (27.20, 28.60): put(real(), a, .15); put(hall(), a + .02, .030); put(swell(1.2, 250.), a + .02, .010)
# 5. the last one was silent
put(page(.4), 31.2, .012); put(room(2.2), 31.1, .007); put(thump(52, .6), 33.62, .080)
# 6. Yale: beeps leak out of the headphones, the missing one is a hole
put(room(3.2), 36.4, .008)
for a in (36.75, 37.75, 38.75): put(bp(real(1000, .28), 700, 1500), a, .024); put(click(420, .03), a, .012)
for a in (.10, .95, 1.80): put(real(1000, .16), 39.5 + a, .045); put(hall(.8), 39.52 + a, .016); put(click(420, .03), 39.5 + a, .012)
put(click(420, .03), 42.12, .014); put(room(2.0), 42.9, .008); put(cloth(.5), 43.9, .010)
put(room(1.9), 44.9, .007); put(page(.5), 45.3, .018)
# 7. where it gets strange
put(tile(3.0), 51.8, .006); put(click(420, .03), 51.90, .012); put(scanl(1.1), 52.35, .018); put(ghost(1.0), 52.88, .024); put(hall(1.0), 53.85, .012)
put(lamp(1.5), 54.72, .0035); put(room(1.5), 54.72, .007); put(swell(1.4, 293.7), 54.75, .012)
put(tile(2.8), 55.95, .007); put(click(420, .03), 56.25, .014); put(ghost(1.0), 56.0, .032); put(hall(1.6), 56.98, .022); put(whoosh(.9), 57.3, .006)
# 8. the brain
put(room(1.4), 58.75, .007); put(lamp(1.4), 58.75, .0030)
put(room(3.3), 60.1, .007); put(scanl(1.1), 60.35, .024); put(drip(760), 61.75, .030, pan=.7); put(swell(1.4, 330.), 62.1, .012); put(blip(700, .18), 63.0, .016)
put(tile(3.0), 63.4, .006); put(drip(520), 63.50, .044); put(drip(560), 64.30, .052); put(ghost(.9, 540), 64.35, .015); put(swell(1.2, 270.), 65.12, .009)
put(room(2.4), 66.35, .007); put(ghost(1.0), 66.45, .030); put(swell(1.6, 220.), 67.4, .012)
put(page(.6), 68.8, .026); put(thump(150, .10), 69.6, .020); put(cloth(.4), 70.4, .014)
# 9. your name
put(night(9.6), 71.3, .010); put(breath(1.7), 73.0, .010); put(breath(1.8), 76.9, .010)
put(whoosh(1.3), 77.7, .008); put(swell(1.4, 293.7), 78.75, .022); put(bell(587.3), 78.88, .014); put(bell(880), 79.02, .010); put(blip(520, .12), 80.40, .010, pan=-.4); put(blip(470, .12), 80.48, .010, pan=.4)
# 10. the quiet house
put(lamp(1.5), 81.2, .0040); put(clock(), 81.5, .010, pan=-.5); put(clock(), 82.5, .006, pan=-.5)
put(room(3.7), 83.85, .006); put(ghost(1.6, 440), 84.2, .008, pan=-.5); put(ghost(1.6, 520), 84.6, .008, pan=.5); put(swell(2.6, 220.), 86.4, .010)
put(room(1.6), 87.6, .008); put(breath(1.0), 88.2, .012)
# 11. common; and when to ask for help
put(tile(7.6), 89.2, .006)
for k in range(26): put(clink(), 89.5 + 2.2 * rng.random(), .0045, pan=.6 * np.sin(k * 1.7))
for a in (92.75, 93.30, 93.75, 94.10, 94.38, 94.62): put(swell(.6, 196.), a, .016); put(drip(420), a, .010)
put(swell(2.2, 293.7), 95.2, .022); put(bell(440), 95.30, .010)
# 12. tonight
put(room(1.7), 96.85, .008); put(clock(), 97.0, .010, pan=-.5); put(clock(), 98.0, .010, pan=-.5)
put(room(4.9), 98.5, .007); put(swell(2.0), 98.5, .014); put(scanl(1.2), 100.75, .022); put(thump(56, .4), 101.6, .045); put(thump(56, .4), 102.0, .035); put(swell(1.4, 293.7), 101.9, .022)
put(tile(2.0), 103.45, .004); put(ghost(1.5, 293.7), 103.65, .010)

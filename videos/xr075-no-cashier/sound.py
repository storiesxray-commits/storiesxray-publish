# xr075: being watched has a sound (room drops, one low hum). Nobody watching = finger snaps, bass and wet food landing.
MUSIC.update(tension_start=60.0, tension_len=20.0, resolve=80.9, dip=53.4, dip_w=.8, gain=.55, sfx_duck=.9, sting_gain=.62, mute=[(9.4, 14.6), (52.4, 54.3), (76.7, 80.6)])
def splat(f=150., d=.22, wet=1.): t = t_(d); return np.sin(2*np.pi*(f*t-f*.9*t*t))*np.exp(-t*22)+wet*.55*bp(rng.standard_normal(len(t)), 350, 1900)*np.exp(-t*30)+wet*.30*bp(rng.standard_normal(len(t)), 1800, 5200)*np.exp(-((t-.035)/.022)**2)
def bunn(): t = t_(.25); return np.sin(2*np.pi*(112*t-120*t*t))*np.exp(-t*17)+.35*lp(rng.standard_normal(len(t)), 700)*np.exp(-t*24)
def tap(f=1046.): t = t_(.16); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*30)
def snap(): t = t_(.09); return bp(rng.standard_normal(len(t)), 1500, 4200)*np.exp(-t*75)+.35*np.sin(2*np.pi*1750*t)*np.exp(-t*90)
def bass(f, d=.42): t = t_(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*7)+.18*np.sin(6*np.pi*f*t)*np.exp(-t*12))*np.exp(-t*5.5)*np.minimum(1, t/.006)
def stare(d): t = t_(d); return (np.sin(2*np.pi*58*t)+.5*np.sin(2*np.pi*61.5*t)+.25*np.sin(2*np.pi*116*t))*env(d, .15, .25)
def scan(d): t = t_(d); f = 420+900*(t/d); return (.3*np.sin(2*np.pi*np.cumsum(f)/SR)+.45*bp(rng.standard_normal(len(t)), 1800, 5200))*np.sin(np.pi*t/d)**1.4
def printer(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1300, 4600)*(.35+.65*(np.sin(2*np.pi*31*t) > .2))*env(d, .02, .02)
def sizz(d): t = t_(d); return hp(rng.standard_normal(len(t)), 3800)*(.5+.5*rng.random(len(t)))*env(d, .1, .4)
def boing(f=330.): t = t_(.4); return np.sin(2*np.pi*(f*t+18*np.sin(2*np.pi*9*t)/9*np.exp(-t*4)))*np.exp(-t*9)
def coin(f=1900.): t = t_(.35); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.53*t))*np.exp(-t*16)
BE = 60/104
def groove(a, b, g=1.):   # A minor walk, snaps on 2 and 4
    W = [110, 110, 130.81, 146.83, 164.81, 146.83, 130.81, 98]; k = 0; x = a
    while x < b-.1: put(bass(W[k % 8]), x, .062*g); k % 2 and put(snap(), x, .026*g, pan=.25); k += 1; x += BE
def shut(x, g=.05, f=150., pan=0.): put(splat(f), x, g, pan=pan)
put(coin(620), 1.36, .030); put(boing(210), 1.36, .022)
# 1. the order lands under his nose
put(boom(.8), 0, .07); put(sweep(1500, 240, .62), .02, .012); put(airin(.9), 0, .030)
for i in range(15): put(blip(420+48*i, .05), .03+i*.012, .008, pan=.25)
for i, a in enumerate((1.02, 1.06, 1.10, 1.14, 1.18, 1.22)): put(splat(150-9*i, .2), a, .05, pan=(-1)**i*.2)
put(bunn(), 1.27, .13); put(splat(85, .3), 1.27, .10); put(thump(55, .45), 1.28, .13); put(sizz(3.0), .9, .010); put(stare(2.9), .05, .030)
put(whoosh(.3), 1.36, .022); put(bunn(), 1.98, .085); put(boing(150), 1.99, .018)
# 2. screen
put(tap(784), 3.05, .045); put(thump(80, .2), 3.05, .06); groove(3.05, 4.95)
for a, f in ((3.62, 1046), (4.12, 1174), (4.5, 1318)): put(tap(f), a, .034)
shut(3.95, .07); put(bunn(), 4.18, .06)
# 3. what you want, his look, what you say
put(stare(9.5), 5.0, .024); put(scan(1.7), 5.2, .018)
for i in range(13): put(blip(520+55*i, .07), 5.42+1.53*i/12, .013, pan=.3)
put(airin(1.9), 7.3, .012); put(scan(.62), 7.72, .030); put(sweep(500, 1000, .24), 8.50, .016); put(coin(1900), 8.62, .026); put(stare(1.9), 7.35, .030); put(sweep(900, 140, .62), 9.55, .018); put(whoosh(.5), 9.6, .024); put(splat(70, .3), 10.14, .06)
for i in range(4): put(splat(210+30*i, .14, .6), wd(3, 17)+.10+i*.045, .04)
put(boing(520), wd(3, 17)+.30, .014)
for a in (11.58, 12.72, 13.9): put(bunn(), a, .022)
# 4. swap, no eyebrow, growth
put(scan(1.27), 15.18, .032); put(whoosh(.6), 15.8, .016); put(bunn(), 16.5, .03); put(tap(784), 16.45, .026); put(hum(2.0), 17.05, .003)
put(blip(700, .1), 17.12, .014); put(sweep(700, 300, .4), 17.62, .008); put(boing(640), 18.02, .012); put(sweep(1200, 300, .56), 18.26, .008); put(coin(1900), 18.84, .034); put(coin(2100), 19.09, .014)
groove(19.08, 27.2, 1.0); A = [19.34, 19.62, 19.86, 20.1, 20.34, 20.62, 20.86]
for i, a in enumerate(A): put(tap(880*2**(i/12*1.5)), a, .028); shut(a+.12, .05, 130+12*i, pan=(-1)**i*.25)
put(bunn(), 21.12, .08); put(thump(62, .3), 21.12, .06)
# 5. receipts
put(whoosh(.35), 21.4, .02, pan=.3); put(thump(140, .12), 21.68, .05); put(printer(1.9), 21.62, .017, pan=0); put(thump(120, .12), 23.52, .07, pan=-.4); put(blip(600, .1), 23.7, .010); put(whoosh(.5), 27.08, .028); put(bunn(), 27.60, .05); a14 = wd(6, 11)+.1
put(printer(.42), a14-.16, .026, pan=.45); put(bell(880), 25.48, .020, pan=.3); put(thump(70, .3), 25.46, .06)
# 6. the machine
groove(27.9, 32.3, .9)
for a, f in ((28.2, 660), (29.3, 740), (30.0, 830), (31.12, 988)): put(tap(f), a, .030); put(whoosh(.2), a-.04, .010)
for a in (28.75, 29.72, 30.45, 31.62): put(tap(1318), a, .020)
put(whoosh(.4), 31.45, .020, pan=-.4); put(whoosh(.25), 32.02, .012); put(paper(.3), 31.85, .035, pan=-.3); shut(31.87, .04, 170, pan=-.3)
# 7. pizza
put(whoosh(.5), 32.3, .022, pan=-.4); put(whoosh(.5), 32.5, .022, pan=.4); put(thud(), 32.78, .05, pan=-.3); put(thud(), 32.95, .05, pan=.3); groove(34.0, 41.2, .8)
put(thud(), 33.40, .022, pan=-.4); put(tap(700), 33.53, .024, pan=.4)
for i in range(3): i == 0 and (shut(36.05, .036, 190, pan=-.4), shut(36.05, .036, 200, pan=.4))
for k, j in ((1, 15), (2, 17)):
    put(tap(880+150*k), wd(8, j), .030)
    for i in range(3): shut(wd(8, j)+.1+i*.09, .052, 170-15*k)
for i in range(8): shut(wd(8, 18)+.06+i*.16, .040, 150-6*i, pan=-.1+.05*i)
for i in range(2): put(bell(1480), 40.45+.12*i, .010, pan=-.4); put(bell(1760), 40.5+.12*i, .008, pan=-.4)
for i in range(2): put(whoosh(.2), 33.60+.1*i, .010); put(thud(), 33.94+.1*i, .04, pan=(-1)**(i+1)*.3)
# 8. towers of bacon, one lonely ring
put(whoosh(.4), 41.04, .026, pan=.3)
for i in range(13): shut(41.52+i*.045, .032, 120+9*i, pan=-.3); put(blip(440*2**(i/12), .06), 41.52+i*.045, .010, pan=-.3)
put(bell(880), wd(9, 2)-.05, .020, pan=-.2); put(coin(1500), wd(9, 1)+.24, .022, pan=.4); put(coin(1650), wd(9, 1)+.34, .018, pan=.4)
# 9. same customer; jammed
put(paper(.3), 45.2, .035, pan=-.3); put(paper(.3), 45.4, .035, pan=.3)
for a in (45.6, 45.7, 45.83, 45.96): shut(a, .020, 210)
put(whoosh(.32), 47.26, .026)
put(bp(rng.standard_normal(int(SR*.45)), 2200, 5200)*env(.45, .05, .1), 46.1, .010, pan=-.3); put(bp(rng.standard_normal(int(SR*.45)), 2200, 5200)*env(.45, .05, .1), 46.4, .010, pan=.3)
put(hum(4.6), 47.7, .0035); put(scan(1.1), 49.2, .030)
for i in range(7): shut(48.4+2.2*(1+i/7*.22)-.02+i*.02, .016, 200, pan=-.35)
for j in (14, 17, 19): put(lp(splat(90, .3), 700), wd(10, j)+.08, .10, pan=-.3); put(boing(180), wd(10, j)+.08, .016, pan=-.3)
# 10. dead quiet for the whisper. 11. the witness
[put(blip(520+110*i, .08), 53.04+.2*i, .010, pan=.3) for i in range(3)]; put(stare(1.4), 52.76, .014); put(scan(1.85), 57.75, .024); put(stare(3.6), 58.4, .034); put(airin(1.6), 60.9, .016)
put(sweep(420, 70, .8), wd(13, 13)+.1, .016); put(bunn(), wd(13, 13)+1.12, .06); shut(wd(13, 13)+1.0, .05)
# 12. a line behind you
for a, g in ((63.98, 1), (68.32, .9), (68.5, .8)): put(thump(48, .7), a+.25, .085*g); put(bp(rng.standard_normal(int(SR*.18)), 200, 900)*env(.18, .02, .1), a+.1, .03*g); put(bp(rng.standard_normal(int(SR*.18)), 200, 900)*env(.18, .02, .1), a+.55, .025*g)
put(whoosh(.5), 63.22, .034); put(stare(7.6), 64.4, .028)
for a in (64.42, 68.78, 68.96): put(tap(1568), a, .014); put(tap(1760), a+.10, .010)
for a in (65.5, 67.0, 69.5): put(snap(), a, .010)
for a, f in ((70.24, 500), (70.36, 600), (70.48, 720)): put(sweep(f, f*2, .24), a, .014)
for k in range(7): put(heartbeat(), 69.0+.42*k, .030)
for i, a in enumerate((71.16, 71.30, 71.46, 71.60, 71.76, 71.88, 71.98, 72.06, 72.16, 72.24, 72.32)): put(whoosh(.24), a, .020, pan=(-1)**i*.4); put(blip(1000-90*i, .08), a, .012)
put(bunn(), 72.42, .06); put(whoosh(.45), 72.34, .034)
# 13. same menu, 14. we turn round, 15. out loud
put(scan(.9), 73.0, .016); put(tap(880), 74.5, .024); put(bunn(), 74.76, .02)
groove(73.0, 75.0, .55); put(stare(2.0), 75.0, .030); put(airin(1.3), 75.0, .012)
put(whoosh(.9), 76.05, .040); put(under(3.7), 76.95, .010); put(paper(.35), 78.9, .018); put(paper(.3), 79.9, .016)
put(whoosh(.35), 80.68, .020, pan=-.3); put(bunn(), 81.1, .05); put(whoosh(.4), 81.35, .022)
for i, a in enumerate((81.60, 81.70, 81.80, 81.90, 81.98, 82.08, 82.16, 82.26, 82.34, 82.44, 82.52)): shut(a, .05, 120+8*i, pan=(-1)**i*.3)
put(bunn(), 82.72, .11); put(splat(80, .35), 82.72, .09); put(thump(52, .5), 82.73, .11); put(bell(880), 82.75, .02); put(bell(1318), 82.80, .014); put(sizz(1.6), 82.7, .012); groove(82.72, 84.2, .8)

# last second: the layers lift off again (loop)
put(sweep(240, 1500, .75), 83.55, .010); put(airin(.95), 83.45, .022)

for a in (47.7, 48.75):
    for k in range(7 if a < 48 else 5): put(bell(1480 if k % 2 else 1760), a+.075*k, .010)
for a in (12.49, 13.65): put(sweep(760, 260, .24), a, .016); put(boing(420), a+.05, .010)

for i in range(13): put(blip(520+55*i, .06), wd(16, 3)+.1+.085*i, .010, pan=-.3)


# the camera leans in: a soft push of air each time
for a in (12.42, 24.36, 29.2, 34.66, 60.45, 65.16): put(whoosh(.32), a, .013)
put(airin(1.0), 55.1, .012); put(splat(110, .2), 57.5, .03); put(tap(1318), 66.22, .010); put(tap(1318), 67.08, .010)

# the skeleton chews behind the glass; his bacon lands on the burger; the hidden order flies in
for a in (59.27, 59.64, 60.01): put(coin(700), a+.05, .012, pan=-.3)
for a in (54.42, 54.47, 54.52): shut(a, .022, 170, pan=.2)
put(whoosh(.3), 42.7, .012, pan=-.2)
for a in (57.46, 74.08): put(whoosh(.32), a, .013)
put(lp(whoosh(.4), 900), 12.42, .02); put(boing(260), 50.98, .024); put(boing(240), 81.72, .022); put(scan(.55), 81.52, .024); put(boing(330), 1.98, .012)

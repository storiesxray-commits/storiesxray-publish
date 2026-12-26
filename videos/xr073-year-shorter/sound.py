# xr073 "Same Moon, Fewer Doors": wooden doors are the only percussion. Dense in the left ear, sparse in the right, one moon tone for both.
MUSIC.update(tension_start=8.0, tension_len=40.0, resolve=75.2, dip=51.9, dip_w=.9, gain=1.15, sfx_duck=1.0, sting_gain=.62, mute=[(17.3, 19.7), (51.5, 53.9), (66.7, 69.3)],
    motif=dict(start=0.0, bpm=84, minor=[659.25, 880.0, 783.99, 659.25, 587.33, 659.25, 523.25, 440.0], major=[659.25, 830.61, 987.77, 880.0, 830.61, 659.25, 739.99, 880.0], gain=.20))
_put = put
def put(x, at, g=.01, *a, **k): return _put(x, at, g * 1.3, *a, **k)
def wood(f=420., d=.16, b=1.): t = t_(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*46) + .55*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*75) + .30*np.sin(2*np.pi*f*.5*t)*np.exp(-t*28)*b + .45*bp(rng.standard_normal(len(t)), 900, 4200)*np.exp(-t*170))
def creak(d=.35, f=230.): t = t_(d); p = np.cumsum(f*(1+.35*np.sin(2*np.pi*2.1*t))*(.8+.5*t/d))/SR; return bp(signal.sawtooth(2*np.pi*p)*(rng.standard_normal(len(t))*.35+.65), 500, 2600)*np.sin(np.pi*t/d)**1.3
def door(at, h=.13, g=1., pan=0.):   # hinge first, then the leaf meets its stop; a tall leaf is lower and slower
    f = 620 - 520*min(.6, h); put(creak(.10+.35*h, 210+90*(1-h)), at, .0045*g, pan=pan); put(wood(f, .16+.12*h, 1+h), at+.05+.22*h, .040*g, pan=pan)
def shut(at, h=.13, g=1., pan=0.): put(wood(360-220*min(.6, h), .15), at, .016*g, pan=pan)
def room(d): return under(d)*.35
def rattle(d=.5): t = t_(d); return bp(rng.standard_normal(len(t)), 2400, 6800)*(.5+.5*np.sign(np.sin(2*np.pi*17*t)))*np.sin(np.pi*t/d)**1.2
def cloth(d=.5): t = t_(d); return bp(rng.standard_normal(len(t)), 450, 3200)*np.sin(np.pi*t/d)**2*(.65+.35*np.sin(2*np.pi*7*t))
def pine(d=.8): t = t_(d); return hp(rng.standard_normal(len(t)), 3600)*np.sin(np.pi*t/d)**2*(.6+.4*np.sin(2*np.pi*9*t))
def moon(d, f=220., f1=None): t = t_(d); g = np.linspace(f, f1 or f, len(t)); p = np.cumsum(g)/SR; return (np.sin(2*np.pi*p)+.45*np.sin(4*np.pi*p+.6)+.18*np.sin(6*np.pi*p))*env(d, .5, .4)*(.88+.12*np.sin(2*np.pi*4.7*t))
def scanl(d=.9): t = t_(d); f = 420+800*(t/d); return (.32*np.sin(2*np.pi*np.cumsum(f)/SR)+.45*bp(rng.standard_normal(len(t)), 1800, 5200))*np.sin(np.pi*t/d)**1.5
def felt(f=330.): t = t_(.4); return np.sin(2*np.pi*f*t)*np.exp(-t*11)*np.minimum(1, t/.008)
def chime(f): t = t_(2.4); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*7))*np.exp(-t*1.9)
# 1. a year goes off in her head; then every door slams
put(wood(300, .3, 1.6), 0, .085); put(thump(70, .4), 0, .10); put(rattle(.45), .02, .020); put(airin(1.6), 0, .012); put(moon(1.9, 330, 440), 0, .010)
for a, g in ((.03, .040), (.20, .050), (.62, .058), (1.10, .060)): put(creak(.10, 240), a-.02, .004, pan=.2); put(wood(430+60*(a > .5), .16), a+.05, g, pan=.2)
put(wood(230, .3, 1.7), 1.56, .080); put(thump(56, .5), 1.57, .085); put(rattle(.4), 1.6, .016)
for k in range(12): put(wood(560-14*k, .08), 2.09+.036*k, .013+.0012*k, pan=-.4+.07*k)
put(thump(64, .35), 2.50, .060)
for k in range(12): put(wood(300+26*k, .10), 2.70+.0909*k, .016+.0012*k, pan=-.2)
put(wood(270, .28, 1.6), 3.70, .060); put(thump(58, .5), 3.71, .060); put(room(4.6), 0, .007)
# 2. she shakes the calendar: hinges, and one paper star. Then four heads flap
put(creak(.6, 150), 4.62, .009); put(cloth(.5), 4.75, .010)
for k in range(9): put(rattle(.09), 5.42+.10*k, .012, pan=.2*(-1)**k); put(wood(500+70*(k % 3), .06), 5.45+.10*k, .010, pan=.2*(-1)**k)
put(felt(1318), 5.98, .010); put(paper(.2), 6.60, .008)
put(room(4.1), 6.65, .008); put(cloth(.8), 8.4, .008, pan=.3)
for h in range(4):
    a = 7.82+.24*h
    for n in range(1, 13):
        x = (-1.6+np.sqrt(2.56+3.8*n))/1.9
        if a+x < 10.6: put(whoosh(.10), a+x, .0045+.0004*n, pan=-.45+.3*h); put(wood(520+60*h, .05), a+x, .0050, pan=-.45+.3*h)
put(whoosh(.9), 9.75, .012)
# 3. ten years, twice
put(room(6.3), 10.7, .006); put(whoosh(1.4), 11.7, .006); put(whoosh(.5), 14.78, .013)
for i in range(10):
    p = -.5+.25*(i % 5)
    for j in range(5): put(wood(300+22*i+14*j, .11), 11.85+1.35*i/9+j*.05, .0085, pan=p); put(wood(460+22*i+14*j, .09), 14.88+.26*i/9+j*.012, .0105, pan=p)
    put(wood(240, .1), 13.0+1.35*i/9*.9, .006, pan=p)
put(whoosh(.5), 13.9, .010); put(wood(700, .10), 14.44, .030); put(felt(660), 14.46, .010)
put(creak(.5, 190), 15.35, .006); put(wood(190, .3, 1.5), 15.55, .020)
# 4. why?
put(room(2.9), 17., .004)
for k in range(12):
    a = 17.35+.11*k
    for n in range(4): put(wood(560+30*(k % 4), .05), a+.17*n, .0035, pan=-.3+.05*k)
for k in range(12): put(wood(420-14*k, .12), 18.98+.055*k, .009, pan=-.2+.03*k)
put(moon(.9, 294, 330), 18.95, .007)
put(room(3.4), 19.9, .005)
for a in (20.15, 20.32, 20.5, 20.9, 21.06, 21.24, 21.6, 21.8, 22.0, 22.2): put(wood(520+80*rng.random(), .07), a, .012); put(click(2600, .02), a+.03, .008)
put(scanl(2.0), 22.62, .020); put(moon(1.0, 220), 22.9, .010)
# 5. inside her head, two scanners, one show
put(scanl(1.3), 23.4, .022); put(room(4.1), 23.3, .006)
for a in (25.90, 26.80): put(wood(560, .14), a, .038); put(felt(880), a, .012)
put(hum(4.6), 27.4, .0040); put(click(900, .04), 29.77, .034, pan=-.4); put(click(900, .04), 29.77, .034, pan=.4); put(blip(700, .14), 29.8, .010); put(airin(1.8), 29.7, .006)
# 6. the moon leaves the screen: from here one tone belongs to it
put(moon(8.0, 196, 220), 31.5, .013); put(whoosh(1.0), 33.6, .007); put(room(7), 31.95, .005)
for a, b in ((35.35, 36.40), (36.6, 37.66)): put(sweep(500, 900, b-a), a, .0035); put(felt(1174), b-.02, .014)
door(36.45, .2, 1.); shut(37.0, .2); door(37.72, .29, 1.2); shut(38.2, .2)
# 7. the race
TH = 1.62; mk = lambda y: (y*TH-.088*.9)/(TH-1.9*.088); A0, A1 = 38.92, 51.32
Y = [0, .125, .22, .345, .45, .555, .68, .775, .885, 1]; O = [0, .24, .41, .63, .80, 1]
put(moon(12.6, 220, 330), 38.8, .015)
for E, p, g in ((Y, -.62, 1.15), (O, .62, 1.25)):
    for i in range(len(E)-1):
        h = (E[i+1]-E[i])*TH; a = A0+(A1-A0)*max(0, mk(E[i])-(.012 if i else 0)); door(a, h, g, pan=p)
        if i < len(E)-2: shut(A0+(A1-A0)*(mk(E[i+1])+.02)+.36, h, .8, pan=p)
put(room(2.6), 47.95, .008); put(sweep(700, 1000, .5), 49.2, .005)
put(chime(659.25), A1, .034); put(chime(987.77), A1, .018); put(felt(329.6), A1, .03); put(sweep(900, 420, .7), 52.05, .004)
# 8. the name
put(room(4.6), 54., .007); put(cloth(.8), 55.2, .008); put(pine(.7), 57.2, .008, pan=.4); put(creak(1.0, 120), 57.6, .010)
# 9. a year: the tower grows, the dividers go
put(creak(1.3, 110), 59.1, .014); put(moon(8.2, 233, 311), 58.6, .011); put(room(8.4), 58.55, .005)
for a in (60.42, 60.50, 60.57): shut(a, .14, 1.3)
put(scanl(.8), 60.62, .016)
for i in range(4): put(wood(300-28*i, .16, 1.4), 60.75+i*.17, .014)
door(61.42, .30, 1.3)
put(airin(1.4), 62.1, .008)
for i in range(9): put(felt(392+22*i), 63.05+i*.17, .020, pan=-.5)
for i in range(5): put(felt(294-6*i), 63.05+i*.42, .026, pan=.5)
# 10. how do I get more doors
put(room(2.6), 66.95, .008); put(cloth(.4), 67.0, .006); put(creak(.7, 180), 69.0, .008, pan=.4)
put(room(5.8), 69.5, .005); put(moon(5.6, 247, 262), 69.6, .009); put(whoosh(.7), 69.8, .006); put(felt(740), 70.4, .012); put(felt(622), 70.62, .010); put(wood(300, .08), 73.30, .014)
put(blip(900, .08), 73.2, .008); put(paper(.3), 73.5, .020); put(rattle(.25), 74.0, .010); put(paper(.25), 74.45, .018); put(paper(.2), 74.6, .014)
# 11. people; a new door
put(room(2.7), 75.25, .010); put(cloth(.9), 75.9, .016)
put(creak(.3, 200), 79.05, .006); door(79.18, .22, 1.2); put(chime(880), 79.3, .016); put(airin(1.5), 79.1, .010)
for k in range(5): put(wood(560, .05), 79.98+.10*k, .007)
door(80.50, .28, 1.4); put(chime(987.77), 80.62, .016); put(chime(1318.5), 80.70, .012); put(airin(1.4), 80.5, .010); put(room(2.2), 79.85, .007); put(wood(300, .3, 1.6), 82.0, .030)

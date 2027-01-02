# xr077 "Every house has a face": a cheerful music box on the street side, bare timber and wind behind it. Wood is the only instrument.
_TM=json.load(open(f"{ROOT}/videos/{VID}/timemap.json")); _N=lambda o:float(np.interp(o,[b for a,b in _TM],[a for a,b in _TM]))   # cues are written on the clock of film.py
_put=put
def put(x,at,g=.01,*a,**k):
    if 13.86<=at<17.40: return
    return _put(x,_N(at),g*2.3,*a,**k)
MUSIC.update(tension_start=12.5, tension_len=19.0, resolve=45.6, dip=32.2, dip_w=.45, gain=3.0, sfx_duck=.9, sting_gain=.6, mute=[(35.0,36.5),(39.15,40.2)],
    motif=dict(start=0.0, bpm=84, minor=[659.25,783.99,987.77,783.99,659.25,587.33,523.25,587.33], major=[523.25,659.25,783.99,1046.5,783.99,659.25,587.33,783.99], gain=.20))
def wood(f=180,d=.20): t=t_(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.4*t)*np.exp(-t*30)+.35*lp(rng.standard_normal(len(t)),1400))*np.exp(-t*26)
def creak(d=.7,f0=210.,f1=330.):
    t=t_(d); f=np.linspace(f0,f1,len(t))*(1+.03*np.sin(2*np.pi*11*t)); return lp(signal.sawtooth(2*np.pi*np.cumsum(f)/SR),1500)*(np.sin(2*np.pi*23*t)>-.2)*np.sin(np.pi*t/d)**1.3
def wind(d): t=t_(d); return bp(rng.standard_normal(len(t)),180,620)*env(d,.5,.6)*(1+.5*np.sin(2*np.pi*.4*t))
def birds(at,n,span,g):
    for k in range(n): f=float(rng.uniform(2400,3600)); put(blip(f,.06),at+span*float(rng.random()),g,pan=float(rng.uniform(-.6,.6)))
def slam(): t=t_(.34); return wood(120,.34)+np.sin(2*np.pi*(78*t-50*t*t))*np.exp(-t*13)
# street
put(boom(1.0),0,.11); put(creak(.55),.22,.030,pan=-.4); put(creak(.5,250,370),.30,.026,pan=.4); birds(.2,5,1.4,.006)
put(slam(),1.76,.13); put(creak(.8,190,120),1.80,.040); put(rumble(1.2),1.75,.016)
put(creak(1.0,160,260),3.15,.045,pan=-.5); put(creak(1.0,180,290),3.25,.042,pan=.5); put(creak(.35,300,520),3.95,.050,pan=-.6); put(slam(),4.68,.085,pan=-.6)
# town
put(whoosh(1.5),4.85,.040); put(airin(2.0),5.2,.014); put(whoosh(1.1),6.5,.026)
put(creak(.7,220,360),7.55,.034,pan=-.2); put(wood(420,.1),8.30,.030); put(creak(.6,300,160),8.55,.050,pan=.3); put(slam(),8.92,.060,pan=.2); put(sweep(620,240,.45),8.95,.010,pan=-.2); put(wood(560,.1),9.78,.040,pan=-.2); put(whoosh(1.2),9.95,.030); birds(7.4,3,.9,.003)
for k in range(22): put(wood(300-3*k,.14),11.20+.020*k,.016,pan=-.4+.036*k)
for k in range(9): put(slam(),12.80+.040*k,.050,pan=-.4+.1*k)
put(boom(.9),12.82,.08)
put(whoosh(.5),13.84,.030)
for k in range(30): put(wood(320-3*k,.14),15.42+.020*k,.013,pan=-.5+.033*k)
for k in range(13): put(slam(),16.57+.040*k,.042,pan=-.5+.08*k)
put(boom(.9),16.58,.08)
# friend, pairs
put(whoosh(.7),17.42,.022); birds(18,6,2.6,.006); put(creak(.5,240,330),20.3,.034); put(slam(),20.72,.050,pan=-.3); put(wood(520,.10),21.02,.05); put(wood(640,.10),21.55,.03)
for a,p in((22.62,0),(23.42,-.3),(23.52,.3),(24.64,-.3),(24.74,.3)): put(creak(.4,230,340),a,.026,pan=p); put(wood(200,.18),a+.28,.045,pan=p)
# something is loose
put(creak(.5,150,420),26.22,.055); put(slam(),26.45,.05); put(wind(3.6),27.5,.016)
put(thump(64,.35),29.96,.07); put(hum(1.1),29.96,.009); put(wood(420,.1),31.2,.045); put(creak(.9,130,210),30.2,.030)
# behind
put(creak(.5,160,300),32.5,.040); put(creak(.9,110,190),32.95,.030); put(whoosh(.9),33.5,.045); put(boom(1.4),34.45,.13); put(wind(2.4),34.3,.034); put(creak(1.0,90,150),35.5,.034,pan=.5)
# shutters
put(slam(),37.06,.10)
for k in range(1,6): put(slam(),38.78+.11*k,.10,pan=-.5+.2*k)
put(whoosh(.5),40.42,.022); birds(40.45,3,.35,.002)
put(slam(),41.68,.11,pan=.3); put(slam(),41.84,.10,pan=-.2)
# corridor
put(wind(3.6),42.8,.036); put(creak(1.0,90,140),43.1,.030,pan=.5); put(whoosh(1.5),44.4,.040); put(boom(1.0),46.0,.06)
# ease
put(creak(.9,260,180),47.0,.040,pan=-.5); put(creak(.9,280,190),47.1,.036,pan=.5); put(airin(1.6),47.2,.012); put(bell(1046.5),47.5,.010)
# your own front goes up
put(creak(.8,140,360),48.85,.055); put(slam(),49.62,.13); put(boom(1.0),49.64,.09); put(whoosh(1.2),49.75,.028)
for k in range(4): put(thud(),51.42+.50*k,.016,pan=.3)
put(bell(1318.5),52.25,.014); put(bell(1046.5),52.7,.010)

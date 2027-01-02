# xr082 "FOREVER": everything is ink. Drops, a wet swell under the skin, one low pulse like a heart. Nobody has listened to it.
MUSIC.update(tension_start=3.3, tension_len=19.0, resolve=35.9, dip=17.9, dip_w=.40, gain=1.75, sfx_duck=.7, mute=[(18.02,18.35),(37.85,38.40)],
    motif=dict(start=0.0, bpm=66, minor=[196.0,233.08,293.66,277.18,233.08,220.0,185.0,196.0], major=[196.0,246.94,293.66,392.0,369.99,293.66,246.94,293.66], gain=.19))
G=1.05
_put=put
def put(x,at,g=.01,*a,**k): return _put(x,at,g*G,*a,**k)
def drop(f=420.,d=.16): t=t_(d); return np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t*26)*np.minimum(t/.004,1)
def wet(d=1.0,a=300,b=1500): t=t_(d); n=rng.standard_normal(len(t)); return bp(n,a,b)*(.5+.5*np.abs(np.sin(2*np.pi*(7+5*t)*t)))*np.sin(np.pi*t/d)**1.3
def thud(f=58.): t=t_(.42); return np.sin(2*np.pi*(f*t-16*t*t))*np.exp(-t*11)
def heart_(at,g=.10): put(thud(60),at,g); put(thud(52),at+.24,g*.72)
def drops(at,n,span,g,lo=300,hi=900):
    for k in range(n): put(drop(float(rng.uniform(lo,hi))),at+span*float(rng.random()),g*float(rng.uniform(.35,1.)),pan=float(rng.uniform(-.6,.6)))
# 1 the ink is already leaving
put(boom(1.1),0,.12); heart_(.02,.11); put(wet(1.6),0,.030); drops(.05,9,1.3,.020); heart_(1.25,.07)
put(wet(2.2,220,1900),1.55,.050); drops(1.7,26,1.8,.022); put(whoosh(1.6),2.5,.030)
# 2 the others
put(whoosh(1.9),3.35,.040); put(hum(2.6),4.1,.010); put(boom(1.1),5.10,.11); put(airin(2.6),5.4,.012); drops(7.25,22,1.1,.014)
# 3 the last ten years: a lot
put(whoosh(1.1),8.35,.032)
for a,d in((8.80,.45),(9.62,.45),(10.42,.45),(11.14,.45),(12.0,.6)): put(wet(d+.1,350,2200),a,.050); drops(a,12,d,.024); put(thud(70),a+d*.8,.085)
# 4 the next ten: barely
put(drop(520,.2),14.06,.045,pan=.2); put(drop(340,.22),15.06,.050,pan=.2); put(hum(1.2),13.9,.006)
# 5 the years go over the arm
put(sweep(300,150,1.5),15.45,.012); put(wet(1.5,180,700),15.45,.028); put(breath_(1.2) if 'breath_' in globals() else airin(1.2),16.3,.012)
# 6 wrong: it does not stop
put(boom(1.2),18.20,.16); 
for a in(18.16,19.02,19.72): put(wet(.5,350,2400),a,.055); drops(a,14,.45,.026); put(thud(74),a+.34,.09)
for k,a in enumerate((20.35,20.50,20.66,20.80,20.95,21.05,21.10,21.20,21.25,21.30)): put(thud(84+6*k),a,.050,pan=-.5+.11*k); drops(a,3,.2,.020)
put(wet(1.5,250,2600),20.2,.045); put(boom(.9),21.38,.10)
put(wet(1.1,200,1200),22.1,.030); heart_(23.0,.07)
# 7 the mint line: what is under the skin, and what is not there yet
put(sweep(160,430,4.2),24.6,.014); put(hum(3.6),24.7,.011); [put(bell(f),a,.011) for a,f in((25.5,659.3),(26.2,784),(26.8,880),(27.3,1046.5))]
put(airin(2.8),28.0,.016); put(wet(1.1,500,2600),29.0,.014); put(sweep(430,250,1.2),31.0,.008)
heart_(32.2,.06); heart_(33.3,.06)
# 8 the one you have not met
put(whoosh(1.6),34.0,.026); put(wet(1.9,240,2000),35.95,.048); drops(36.0,26,1.6,.022); put(boom(1.0),37.35,.10); put(bell(783.99),37.40,.012)
# 9 would they love it
heart_(38.35,.08); put(wet(1.3),38.75,.028); drops(38.9,10,1.0,.020); heart_(39.5,.09)

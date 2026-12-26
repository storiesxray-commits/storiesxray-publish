# xr076 "The wheel in your ear": water inside glass is the only instrument. Every turn pours; the phone world is dry and silent.
_put=put
def put(x,at,g=.01,*a,**k):   # take time -> film time
    if 4.55<=at<8.80 or 104.10<=at<111.35: return
    return _put(x, at if at<4.55 else at-4.25 if at<104.1 else at-11.5, g, *a, **k)
MUSIC.update(tension_start=6.0, tension_len=60.0, resolve=88.35, dip=83.15, dip_w=.5, gain=1.05, sfx_duck=.9, sting_gain=.7, mute=[(28.4,30.4),(82.65,83.75)],
    motif=dict(start=0.0, bpm=76, minor=[440.0,523.25,659.25,523.25,587.33,493.88,659.25,440.0], major=[440.0,554.37,659.25,880.0,739.99,659.25,554.37,659.25], gain=.19))
def pour(d, f0=300., f1=1500.): t=t_(d); x=rng.standard_normal(len(t)); m=np.sin(np.pi*t/d)**1.4; return (bp(x,f0,f1)*m*(.6+.4*np.sin(2*np.pi*(5+3*t)*t)))
def drops(at,n,span,g,lo=500,hi=1500,pan=0.):
    for k in range(n): put(bubble(float(rng.uniform(lo,hi))), at+span*float(rng.random()), g*float(rng.uniform(.5,1.)), pan=pan+float(rng.uniform(-.4,.4)))
def servo(d,f=180.): t=t_(d); p=np.cumsum(f*(1+.25*np.sin(np.pi*t/d)))/SR; return (np.sin(2*np.pi*p)+.4*np.sin(4*np.pi*p))*np.sin(np.pi*t/d)**1.2
def cork(): t=t_(.16); return np.sin(2*np.pi*(260*t+1500*t*t))*np.exp(-t*30)
def steps(f): t=t_(.22); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*30))*np.exp(-t*22)
def road(d): t=t_(d); return lp(rng.standard_normal(len(t)),260,3)*3*env(d,.25,.25)
# 1 the wheel turns by itself, the water comes after
put(boom(1.1),0,.10); put(servo(2.0),.15,.012); put(pour(2.2),.35,.030); drops(.2,16,3.2,.010); put(thump(48,.6),3.95,.10); put(pour(.8,200,900),3.95,.022)
put(road(9.6),4.6,.010); put(road(5.4),8.85,.008)
put(sweep(120,70,1.9),2.45,.030); put(pour(1.8,180,700),2.5,.040); drops(2.6,14,1.5,.020,110,300); put(rumble(1.6),2.6,.030)   # nausea
put(sweep(1200,300,.75),8.82,.012); put(whoosh(.8),8.8,.022)
# 2 it becomes glass and fills
put(sweep(320,1250,1.3),10.65,.010); put(whoosh(1.2),10.65,.020); put(glass(),11.95,.016); put(pour(1.5,350,2200),12.4,.034); drops(12.5,14,1.3,.010,600,1900); put(glass(),13.72,.010)
put(servo(2.2),14.45,.016); put(pour(2.6),15.0,.034); drops(15.2,18,2.6,.011)
# 3 into the ear
put(whoosh(1.4),18.05,.040); put(rumble(2.4),18.4,.012); put(whoosh(.8),20.7,.034); put(airin(1.6),20.9,.012)
for k,a in enumerate((21.6,22.05,22.5)): put(bell(660*(1+.25*k)),a,.014,pan=-.3+.3*k)
put(pour(1.6),24.8,.034,pan=-.3); drops(24.9,12,1.8,.009); put(pour(1.6),26.2,.030,pan=.3); drops(26.3,10,1.4,.008)
# 4 the phone: the car goes away, everything goes dry
put(whoosh(.7),27.5,.026); put(road(4.6),27.55,.012); put(click(1500),28.35,.02); put(whoosh(1.3),31.8,.030); put(thump(70,.35),33.25,.06)
# 5 the ears shout
put(boom(.9),34.85,.09); put(pour(2.8),34.9,.036); put(road(3.3),34.85,.016); drops(35,16,3.,.010); put(whoosh(.9),36.7,.03,pan=.3)
put(thump(60,.4),38.15,.07); put(glass(),39.3,.010); put(zap(.6),40.1,.018); put(thump(52,.5),40.35,.09); put(rumble(1.7),40.3,.014)
put(road(9.1),42.35,.011); put(servo(1.6),42.5,.010)
# 6 the warning
put(road(8.2),51.45,.012); put(whoosh(.5),54.9,.020)
for k in range(5): put(bell(880*(1+.0594*2*k)),55.18+.16*k,.013,pan=-.3+.15*k)
put(sweep(420,980,1.1),55.2,.006); put(servo(1.8,140),57.4,.012); put(pour(1.6),57.8,.018)
# 7 seventeen people on a rail
put(whoosh(1.4),59.65,.034); put(rumble(1.4),59.7,.014); put(thud(),61.0,.06)
for k in range(17): put(steps(420+22*k),61.17+.055*k,.015,pan=-.4+.05*k)
ST=[63.55,64.35,65.35,66.15,66.95,67.85,68.2,69.15,69.45,70.15,70.95,71.3]
for k,a in enumerate(ST):
    if k<5: put(bell(1175),a-.40,.014)
    put(rumble(.45),a,.020); put(whoosh(.36),a,.020,pan=.35*(-1)**k); put(thud(),a+.40,.045)
drops(70.4,10,1.4,.012,180,420)
# 8 nobody warns you
put(road(4.6),71.95,.011); put(sweep(900,240,.7),74.3,.010); put(thump(60,.4),74.95,.06); put(pour(1.6),75.0,.022)
# 9 the stomach
put(whoosh(.6),76.5,.024); drops(77.7,7,1.0,.020,110,260); put(bell(988),80.9,.010,pan=-.3); put(pour(1.2),81.1,.014,pan=.3); put(zap(.5),82.05,.012)
put(sweep(1300,420,.85),83.1,.012); put(splash(.8),84.0,.045); drops(84.1,10,1.2,.014,200,700)
for k in range(4): put(beep(520,.16),84.9+.62*k,.010)
drops(85.5,16,1.9,.016,90,240); put(rumble(1.6),85.6,.012); put(cork(),87.92,.16); put(whoosh(.7),87.9,.046); put(splash(.7),87.98,.030); put(bell(1318),88.55,.012); put(airin(1.8),89.2,.008)
# 10 out of the window
put(road(11.8),92.3,.010); put(whoosh(1.5),95.2,.016); put(airin(2.4),95.6,.016)
put(bell(880),97.7,.012,pan=-.3); put(bell(1109),100.05,.012,pan=.3); put(pour(2.2),98.9,.016); put(whoosh(.8),102.1,.022); put(bell(1318),102.95,.018); put(glass(),102.95,.010)
put(road(7.),104.2,.010)
for k in range(4): put(blip(1500+140*k,.06),104.9+.22*k,.008)
put(whoosh(1.6),107.6,.024); put(airin(2.),109.5,.012); 

for k,f in enumerate((880,1109,1318)): put(bell(f),111.5+.16*k,.010,pan=-.3+.3*k)
drops(111.9,6,2.6,.010,180,420); put(bubble(230),114.7,.024)

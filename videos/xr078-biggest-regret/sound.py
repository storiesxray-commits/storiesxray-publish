# xr078 "the person inside the stone": stone is the only instrument. Low strings of stone under the block, one clear chisel strike at the end. Nobody has listened to it.
MUSIC.update(tension_start=5.4, tension_len=29.0, resolve=55.0, dip=29.3, dip_w=.45, gain=2.0, sfx_duck=.75, mute=[(18.55,19.5),(50.55,51.3)],
    motif=dict(start=0.0, bpm=58, minor=[220.0,261.63,329.63,311.13,261.63,246.94,207.65,220.0], major=[220.0,277.18,329.63,440.0,415.3,329.63,277.18,329.63], gain=.20))
G=1.25
_put=put
def put(x,at,g=.01,*a,**k): return _put(x,at,g*G,*a,**k)
def grind(d=1.0,f0=90.,f1=150.):                                       # marble moving against itself
    t=t_(d); n=rng.standard_normal(len(t)); f=np.linspace(f0,f1,len(t)); s=bp(n,120,900)*(.45+.55*np.abs(np.sin(2*np.pi*np.cumsum(f/9)/SR)))+.5*lp(n,140,3)*3; return s*np.sin(np.pi*t/d)**.8
def breath(d=1.1): t=t_(d); return bp(rng.standard_normal(len(t)),260,1100)*np.sin(np.pi*t/d)**2
def knock(): t=t_(.5); return np.sin(2*np.pi*(82*t-46*t*t))*np.exp(-t*12)+.5*lp(rng.standard_normal(len(t)),700)*np.exp(-t*38)
def crack(): t=t_(.22); return hp(rng.standard_normal(len(t)),1500)*np.exp(-t*60)+.8*bp(rng.standard_normal(len(t)),300,1400)*np.exp(-t*26)
def chunk(f=150): t=t_(.5); return .9*np.sin(2*np.pi*(f*t-f*.4*t*t))*np.exp(-t*15)+lp(rng.standard_normal(len(t)),2200)*np.exp(-t*20)*.8
def strike(): t=t_(1.3); return (np.sin(2*np.pi*2310*t)+.6*np.sin(2*np.pi*3745*t)+.35*np.sin(2*np.pi*5210*t))*np.exp(-t*7)*.5+crack_pad(t)
def crack_pad(t): return hp(rng.standard_normal(len(t)),1200)*np.exp(-t*70)
def lampon(): t=t_(.16); return lp(rng.standard_normal(len(t)),900)*np.exp(-t*50)+np.sin(2*np.pi*130*t)*np.exp(-t*34)
def grains(at,n,span,g):
    for k in range(n): put(click(float(rng.uniform(900,2600)),.03),at+span*float(rng.random())**1.4,g*float(rng.uniform(.4,1.)),pan=float(rng.uniform(-.6,.6)))
# 1 she pushes, and the stone takes her back
put(boom(1.2),0,.13); put(grind(1.5),0,.060); put(breath(1.2),.15,.030); put(grind(.9,150,80),1.45,.060); put(knock(),2.28,.10)
# 2 the light leaves the broken one
put(hum(1.4),2.45,.010); put(lampon(),3.50,.060,pan=.4); put(lampon(),3.72,.080,pan=-.2); put(grind(1.1),3.98,.040)
# 3 it pushes harder
put(knock(),6.60,.12); grains(6.62,8,.5,.014); put(knock(),7.05,.15); grains(7.08,12,.6,.016); put(grind(1.0),7.2,.060); put(breath(1.),7.3,.022); grains(7.6,16,.8,.014)
# 4 a hall of them
put(whoosh(1.4),8.35,.034)
for b in range(10): put(lampon(),8.50+.20*b,.050-.0035*b)
put(whoosh(1.2),10.9,.024); put(lampon(),12.62,.060,pan=-.4); put(lampon(),12.78,.060,pan=.4); put(hum(1.3),12.7,.009)
# 5 somebody else breaks, on the words
put(crack(),15.55,.10,pan=.2); grains(15.7,8,.7,.016); put(chunk(260),16.15,.05,pan=.4); put(crack(),17.02,.11,pan=.2); put(chunk(210),17.66,.07,pan=.4); put(crack(),17.90,.10,pan=.2); put(chunk(180),18.42,.07,pan=.4); put(crack(),18.58,.16); put(boom(1.0),18.62,.08)
for k,a in enumerate((18.98,19.06,19.13,19.24,19.36)): put(chunk(150-12*k),a,.14-.014*k,pan=.2+.1*k)
grains(19.1,26,.9,.020)
# 6 the mint line goes through the stone
put(sweep(420,160,2.0),20.72,.016); put(hum(2.2),20.7,.013); put(bell(880),22.72,.014); put(breath(1.3),22.9,.022)
# 7 the question looks for somebody
put(whoosh(2.2),24.4,.040); put(airin(2.4),25.2,.012); put(lampon(),26.05,.050); put(sweep(300,380,2.6),26.2,.006)
# 8 76 of them
for k in range(76): put(lampon(),29.86+.0155*k,.020+.0002*k,pan=-.6+.13*(k%10))
put(boom(1.1),31.08,.13); put(whoosh(1.8),31.6,.030); put(grind(1.5,70,160),32.15,.080); put(breath(1.4),32.5,.030); put(boom(1.2),33.35,.12)
# 9 not a scratch on it, and still
put(whoosh(1.3),35.0,.020); put(knock(),37.52,.13); put(knock(),37.96,.16); grains(38.0,10,.5,.014); put(grind(.9),38.25,.070); put(breath(.9),38.5,.024); put(boom(.9),38.7,.08)
# 10 the other one gets repaired
grains(39.5,6,.8,.012); put(hum(1.5),40.0,.006); put(paper(.3),41.80,.030); put(paper(.3),42.25,.026); put(paper(.3),42.70,.028)
put(sweep(260,620,1.9),43.35,.010); put(airin(1.9),43.3,.016)
for k in range(13): put(chunk(210+14*k),44.28+.09*k,.045,pan=.35-.04*k); put(bell(523.25*[1,1.25,1.5,2][k%4]),44.30+.09*k,.006)
put(bell(1046.5),45.50,.018); put(hum(.9),45.2,.008)
# 11 the light finds no way in
put(hum(4.4),46.1,.013); put(sweep(620,520,1.6),46.3,.006); put(sweep(540,700,1.5),48.0,.006); put(breath(1.5),48.9,.024); put(bell(1318.5),49.95,.012); put(sweep(520,90,.5),50.35,.016); put(knock(),50.70,.07)
# 12 days go by and the chisel waits
for k in range(5): u=((k+.45-.16)/4.5)**(1/1.5); put(whoosh(.9-.1*k),50.9+3.9*min(u,1)-.35,.026)
grains(51.0,40,3.6,.007)
# 13 you already thought of it
put(grind(2.0,70,150),54.9,.075); put(breath(1.6),55.5,.030); grains(56.0,10,.9,.012); put(boom(1.2),56.65,.10); put(strike(),58.02,.040); put(chunk(300),58.34,.040,pan=.3)

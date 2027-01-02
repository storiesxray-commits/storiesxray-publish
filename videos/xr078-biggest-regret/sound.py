# xr078 "the person inside the stone": stone is the only instrument. Low strings of stone under the block, one clear chisel strike at the end. Nobody has listened to it.
MUSIC.update(tension_start=5.4, tension_len=29.0, resolve=55.0, dip=29.3, dip_w=.45, gain=1.85, sfx_duck=.7, mute=[(18.55,19.5),(50.55,51.3)],
    motif=dict(start=0.0, bpm=58, minor=[220.0,261.63,329.63,311.13,261.63,246.94,207.65,220.0], major=[220.0,277.18,329.63,440.0,415.3,329.63,277.18,329.63], gain=.20))
G=1.12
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
# 1 the line goes up and the stone closes over her
put(boom(1.2),0,.13); put(grind(2.1,70,150),0,.060); put(sweep(170,420,2.0),0,.016); put(breath(1.4),.15,.030); put(knock(),2.08,.12)
# 2 the camera backs away, and she comes out of the other one
put(whoosh(1.8),2.1,.040); put(hum(1.6),2.6,.008); put(grind(.95,80,160),4.25,.070); put(knock(),5.05,.07)
# 3 it pushes harder
put(knock(),6.60,.12); grains(6.62,8,.5,.014); put(knock(),7.05,.15); grains(7.08,12,.6,.016); put(grind(1.0),7.2,.060); put(breath(1.),7.3,.022); grains(7.6,16,.8,.014)
# 4 a hall of them
put(whoosh(1.4),8.35,.034)
for b in range(10): put(lampon(),8.50+.20*b,.050-.0035*b)
put(whoosh(1.2),10.9,.024); put(lampon(),12.62,.060,pan=-.4); put(lampon(),12.78,.060,pan=.4); put(hum(1.3),12.7,.009)
# 5 somebody else breaks, on the words
put(crack(),15.55,.10,pan=.2); grains(15.7,8,.7,.016); put(chunk(260),16.15,.05,pan=.4); put(crack(),17.02,.14,pan=.2); put(chunk(170),17.60,.12,pan=.4); grains(17.62,12,.7,.018); put(crack(),18.58,.16); put(boom(1.0),18.62,.08)
for k,a in enumerate((18.98,19.06,19.13,19.24,19.36)): put(chunk(150-12*k),a,.14-.014*k,pan=.2+.1*k)
grains(19.1,26,.9,.020)
# 6 the mint line goes through the stone
put(sweep(420,160,2.0),20.72,.016); put(hum(2.2),20.7,.013); put(bell(880),22.72,.014); put(breath(1.3),22.9,.022)
# 7 the question looks for somebody
put(whoosh(2.2),24.4,.040); put(airin(2.4),25.2,.012); [put(tick(k%2==0),a,.020+.002*k) or put(lampon(),a,.030) for k,a in enumerate((26.05,26.80,27.40,27.90,28.32,28.66,28.94,29.16,29.33,29.47))]
# 8 76 of them
for k in range(76): put(lampon(),29.82+.0095*k,.020+.0002*k,pan=-.6+.13*(k%10))
put(boom(1.1),30.62,.13); put(whoosh(1.8),31.6,.030); put(grind(1.5,70,160),32.15,.080); put(breath(1.4),32.5,.030); put(boom(1.2),33.35,.12)
# 9 not a scratch on it, and still
put(whoosh(1.3),35.0,.020); put(knock(),36.13,.13); grains(36.2,8,.5,.012); put(knock(),36.58,.16); grains(36.6,10,.5,.014); put(grind(1.1),36.95,.070); put(breath(1.),37.4,.024); put(boom(.9),38.0,.08)
# 10 the other one gets repaired
grains(39.5,6,.8,.012); put(hum(1.5),40.0,.006); grains(40.5,14,1.2,.012); put(sweep(260,620,2.6),42.0,.010); put(airin(2.4),42.0,.014)
for k in range(13): put(chunk(210+14*k),42.90+.185*k,.045,pan=.35-.04*k); put(bell(523.25*[1,1.25,1.5,2][k%4]),42.92+.185*k,.005)
put(bell(1046.5),45.30,.016); put(hum(.9),45.1,.008)
# 11 the light finds no way in
put(hum(4.4),46.1,.013); put(sweep(620,520,1.6),46.3,.006); put(sweep(540,700,1.5),48.0,.006); put(breath(1.5),48.9,.024); put(bell(1318.5),49.95,.012); put(sweep(520,90,.5),50.35,.016); put(knock(),50.70,.07)
# 12 days go by and the chisel waits
for k in range(3): put(whoosh(1.2),51.0+1.5*k,.020)
grains(51.0,40,3.6,.007)
# 13 you already thought of it: the line opens the stone again, and the first blow
put(sweep(420,160,2.3),55.0,.016); put(hum(2.6),55.0,.011); put(breath(1.6),56.6,.028); put(bell(880),57.32,.012); put(strike(),58.0,.060); put(crack(),58.0,.060); grains(58.1,12,.45,.018)

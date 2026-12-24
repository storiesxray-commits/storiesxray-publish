import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U, numpy as np, soundfile as sf, subprocess
R=U.R; src=open(f'{R}/longform/lf002-blink-back/mix.py').read(); src=src[:src.index('# ---- ages')].replace('TOT = tm["total"]',f'TOT = {U.TOTAL}').replace('os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))',repr(R)); src=src.replace("rng = np.random.default_rng(22)","rng = np.random.default_rng(22)"); exec(src)
w,e,wd=U.w,U.e,U.wd; T0=U.TOTAL; C=U.C+[(T0,'',{})]; JD=U.JD
def hit(t,g=1.,f=42):
    d=2.4; q=t_(d); y=np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-q*22)))/SR)*np.exp(-q*2.1)+lp(noise(d),240)*np.exp(-q*5)*.6; put(np.tanh(y*1.6),t,.55*g); put(hp(noise(.10),1800)*np.exp(-t_(.10)*60),t,.08*g)
def rise(t0,t1,g): d=t1-t0; q=t_(d); put((bp(noise(d),500,5000)*(q/d)**3+np.sin(2*np.pi*np.cumsum(80*2**(q/d*2.2))/SR)*(q/d)**2.5*.5),t0,g)
def pluck(t,f,g,pan=0.,d=1.6,br=1.): q=t_(d); y=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(2.2+h*1.7/br))/h**1.25 for h in range(1,8)); a=int(.004*SR); y[:a]*=np.linspace(0,1,a); put(y,t,g,pan)
def pad(t0,t1,fs,g,br=700):
    d=t1-t0
    if d<.6: return
    q=t_(d); fi=min(1.2,d*.3); en=np.minimum(1,q/fi)*np.minimum(1,(d-q)/fi)
    for pan,dt in((-.7,.997),(.7,1.003)): y=sum(lp(signal.sawtooth(2*np.pi*f*dt*q+k*1.7)+.6*signal.sawtooth(2*np.pi*f*dt*1.004*q),br+90*k)/(1+.25*k) for k,f in enumerate(fs)); put(y*en*(.85+.15*np.sin(2*np.pi*.11*q)),t0,g,pan)
def amb(n,a,b,k,g=1.):
    d=b-a; f=dict(fi=min(.45,d/3),fo=min(.55,d/3)); B=lambda fn,gg,**q:bed(max(0,a-.15),min(T0,b+.25),fn,gg*g,f['fi'],f['fo'],**q); st=lambda fr,dt,gg:[put(step(fr),a+.08+i*dt,gg*g,(-1)**i*.3) for i in range(int(d/dt))]
    if n=='viking': B(waves,.12); B(wind(200,700,3),.05); [put(moan(.9,90),a+.5+i*2.7,.03*g) for i in range(int(d/2.7))]
    elif n=='warriors': B(waves,.05); st(190,.27,.13); [put(growl(1.1),a+.3+i*1.5,.05*g,.4) for i in range(int(d/1.5))]; [put(bell(1900,.25) if False else click(900,.05),a+.2+i*.54,.08*g) for i in range(int(d/.54))]
    elif n in('giza',): B(wind(300,1100,5),.07); B(murmur,.07); st(180,.55,.10)
    elif n in('london','beak','beak0','beakout'): B(fire,.07); B(wind(120,420,8),.07); st(420,.58,.09) if n=='london' else st(300,.95,.07)
    elif n in('dino',): B(bugs,.035); B(water,.02); put(growl(1.7),a+.35,.10*g); [put(thump(46,.5),a+.3+i*1.05,.14*g) for i in range(int(d/1.05))]
    elif n=='molten': B(fire,.11); B(lambda q:lp(noise(q),90)*3,.13); [put(bubble(180+60*(i%4)),a+.2+i*.43,.04*g) for i in range(int(d/.43))]
    elif n=='bed': B(static,.010); [put(tick(i%2==0),a+.3+i*.5,.045*g,.3) for i in range(int(d/.5))]
    elif n in('tv','snow'): B(static,.035)
    elif n=='street': B(wind(200,700,2),.04); B(murmur,.05); B(lambda q:lp(signal.sawtooth(2*np.pi*27*t_(q)),420)*(.6+.4*np.sin(2*np.pi*13.5*t_(q))),.05); [put(bird(2500+300*(i%3)),a+.6+i*.9,.02*g,.5) for i in range(int(d/.9))]
    elif n=='tennis': B(wind(300,900,4),.03); [put(bird(2300+250*(i%4)),a+.4+i*.8,.025*g,-.5) for i in range(int(d/.8))]; [(put(thud(),a+.15+i*1.11,.16*g),put(click(700,.05),a+.15+i*1.11,.12*g)) for i in range(int(d/1.11))]
    elif n=='sick': [put(tick(i%2==0),a+.2+i*.5,.09*g,.2) for i in range(int(d/.5))]
    elif n in('germs','plague','cell','hyd'): B(lambda q:lp(noise(q),300)*slow(q,1.2,.5,1,4),.08); [put(bubble(140+50*(i%5)),a+.15+i*.31,.04*g,(-1)**i*.5) for i in range(int(d/.31))]; n!='hyd' and [put(heartbeat(),a+.1+i*.95,.16*g) for i in range(int(d/.95))]
    elif n in('foot',): put(heartbeat(),a+.1,.22*g); put(heartbeat(),a+1.,.22*g) if d>1.6 else None
    elif n in('pills',): put(glass(),a+.05,.05*g)
    elif n=='trench': B(wind(100,500,6),.10); [put(thud(),a+.5+i*1.3,.10*g,.4) for i in range(int(d/1.3))]
    elif n=='candles': B(fire,.05); [put(airin(.35),a+1.3+i*.28,.03*g,(-1)**i*.6) for i in range(int((d-1.3)/.28))]
    elif n in('monk',): B(fire,.03); [put(hp(noise(.18),2500)*np.sin(np.pi*t_(.18)/.18),a+.2+i*.42,.035*g) for i in range(int(d/.42))]
    elif n=='bath': B(water,.045); B(fire,.03); [put(splash(),a+.4+i*1.6,.05*g) for i in range(int(d/1.6))]
    elif n in('grave','coin','bones','comb'): B(lambda q:hp(noise(q),2200)*slow(q,3,0,1,5)**3,.03); put(click(1800,.05),a+.05,.05*g)
    elif n in('temple','under'): B(murmur,.10 if n=='temple' else .05); B(wind(300,900,5),.03); st(260,.31,.06)
    elif n=='pilate': B(wind(200,800,4),.06); [put(bird(1900+200*(i%3)),a+.7+i*1.3,.015*g,.6) for i in range(int(d/1.3))]
    elif n in('arctic','split'): B(wind(250,1300,7),.11); [put(moan(1.8,78),a+.3+i*2.4,.06*g,.3) for i in range(int(d/2.4)+1) if a+.3+i*2.4+1.8<b+.6]; [put(thump(44,.4),a+.2+i*.8,.10*g) for i in range(int(d/.8))]
    elif n in('tracks','slip','ghost','alone','walk'): B(wind(180,900,9),.07); B(water,.015); n in('walk',) and [put(splash() if False else lp(noise(.14),900)*np.exp(-t_(.14)*26),a+.05+i*.58,.16*g) for i in range(int(d/.58))]
    elif n=='sloth': B(wind(120,500,9),.07); put(growl(2.4),a+.2,.16*g); d>3.5 and put(growl(2.),a+3.,.13*g); [put(thump(40,.6),a+.1+i*1.2,.18*g) for i in range(int(d/1.2))]
    elif n in('out','wide','man','feed'): B(fire,.10 if n!='out' else .05); B(wind(90,300,8),.04)
    elif n=='impact': B(lambda q:lp(noise(q),70)*4,.16); k.get('z',1)==1 and hit(a+.05,1.1,30)
    elif n=='three': B(lambda q:lp(noise(q),70)*4,.15)
    elif n=='river': B(water,.10); B(lambda q:lp(noise(q),110)*3,.14); [put(moan(1.2,60),a+1.7,.05*g)]
    elif n=='logstill': B(bugs,.045); B(water,.018)
    elif n in('rain','wave'): B(lambda q:hp(noise(q),3500)*slow(q,9,.3,1,6),.05); B(lambda q:lp(noise(q),160)*2.4,.12 if n!='wave' else .22); [put(glass(),a+.05+i*.19,.022*g,(-1)**i*.7) for i in range(int(d/.19))]
    elif n=='fish': B(lambda q:lp(noise(q),500)*1.3,.09); [put(bubble(260+80*(i%4)),a+.1+i*.22,.035*g,(-1)**i*.6) for i in range(int(d/.22))]
    elif n=='burrow': B(lambda q:lp(noise(q),110)*2.5,.10); [put(heartbeat(),a+.1+i*.34,.12*g) for i in range(int(d/.34))]
    elif n in('log','fly'): B(bugs,.045); B(water,.018); n=='fly' and B(lambda q:buzz(q,31),.075); (n=='log' and not k.get('still')) and [put(click(500+90*(i%5),.03),a+i*.055,.05*g,(-1)**i*.5) for i in range(int(d/.055))]
    elif n in('icew','ice'): B(wind(300,1600,7),.12 if n=='icew' else .05); n=='icew' and put(bell(210),a+.9,.03*g)
    elif n=='crack': B(lambda q:lp(noise(q),300),.05); [put(bubble(700+130*(i%3)),a+.2+i*.6,.06*g) for i in range(int(d/.6))]
    elif n=='crash': B(lambda q:lp(noise(q),80)*4,.18); k.get('z',1)==1 and hit(a+.05,1.15,28)
    elif n in('fog','clear'): B(lambda q:lp(noise(q),260)*slow(q,.7,.6,1,4),.10); n=='fog' and [put(beep(900+140*(i%5),.05) if False else click(1400+160*(i%5),.03),a+.4+i*.37,.035*g,(-1)**i*.5) for i in range(int(d/.37))]
    elif n=='roof': B(wind(200,900,7),.07); B(static,.006)
for (a,n,k),(b,_,_) in zip(C,C[1:]): amb(n,a,b,k)
# ---------- score: every age has its own chord, colour and pulse
mt=lambda *m:[440*2**((q-69)/12) for q in m]
J=[(e(*k)+JD-.3) for k in U.JUMP]; SEC=[0]+J+[e(15,37)+.4,w(15,38)-.5,T0]
MU=[ # (chords, beat s, pad gain, pluck gain, brightness)
 ([(38,45,53,57),(36,43,52,55),(34,41,50,53),(33,45,49,52)],.56,.030,.050,520),   # the rule
 ([(41,48,57,60),(38,45,53,60),(34,46,53,58),(36,43,52,58)],.60,.028,.050,650),   # 1926
 ([(33,40,45,52),(33,41,45,53),(32,40,44,53),(33,40,45,48)],.74,.038,.030,380),   # plague
 ([(38,45,50,57),(36,43,50,55),(34,41,46,53),(38,45,50,54)],.46,.034,.045,520),   # Vikings
 ([(40,47,52,55),(41,48,53,57),(40,47,52,56),(38,45,53,57)],.62,.032,.045,600),   # Jerusalem
 ([(43,50,55,59),(41,48,57,60),(39,46,55,58),(43,50,54,59)],.52,.034,.050,760),   # Giza
 ([(37,44,49,52),(37,44,49,53),(33,40,49,52),(35,42,47,51)],.70,.036,.034,420),   # White Sands
 ([(36,43,51,55),(39,46,51,55),(41,48,53,56),(34,41,50,53)],.66,.032,.045,520),   # the cave
 ([(33,40,48,52),(32,39,47,51),(31,38,46,50),(30,37,45,49)],.50,.044,.030,420),   # the last day
 ([(34,41,46,49),(34,40,46,49),(33,40,45,48),(34,41,46,53)],.44,.030,.045,480),   # swamp
 ([(45,52,59,64),(43,50,57,62),(41,48,55,64),(40,47,55,59)],.86,.030,.040,900),   # ice
 ([(29,36,41,44),(29,36,41,45),(28,35,40,44),(29,36,41,48)],.64,.046,.026,360),   # crash
 ([(41,48,55,64),(43,50,57,62),(45,52,60,64),(40,47,55,62)],.72,.040,.050,1000),  # first light
 None, ([(41,48,57,64),(36,48,55,64),(38,45,57,65),(34,46,53,62)],.80,.036,.050,900)]
for i,(a,b) in enumerate(zip(SEC,SEC[1:])):
    if MU[i] is None: continue
    ch,bt,pg,kg,br=MU[i]; bar=bt*8; t=a; q=0; r=np.random.default_rng(100+i)
    while t<b-.5:
        c=ch[q%4]; t2=min(b,t+bar); pad(t,min(b,t2+.5),mt(*c),pg*1.25,br); up=[x+12 for x in c]+[c[1]+24,c[2]+24]
        pat=[0,2,4,1,3,5,4,2] if i%3 else [0,1,2,4,3,5,2,1]
        for s_ in range(8):
            tt=t+s_*bt
            if tt>b-.6: break
            if s_%2==0 or r.random()<.55+.03*q: pluck(tt,mt(up[pat[s_]%len(up)])[0],kg*(1. if s_%4==0 else .7),(-1)**s_*.45)
            if i in(3,8,9,11) : put(thump(52,.26),tt,.15 if s_%4==0 else .07)
            if i in(0,4,5) and s_%2: put(thump(58,.2),tt,.06)
        t=t2; q+=1
# ---------- grammar of the game
for a in U.BLK[:-1]+[U.MONT[0]]: put(swell(.22),a-.24,.09); hit(a,.5,52); put(whoosh(.4),a-.05,.09)
for k_ in U.JUMP:
    a=e(*k_); put(swell(.3),a-.25,.10); hit(a+.03,.8,40); rise(a+.15,a+JD-.25,.13); n=26
    for i in range(n): put(click(1500+40*i,.02),a+.2+(JD-.62)*(1-(1-i/n)**1.8),.05,(-1)**i*.4)
    hit(a+JD-.28,.75,46)
Qs=[(wd(11,13,'Which'),e(11,13)+.5),(wd(12,4,'Where'),e(12,4)+.5),(wd(12,16,'What'),e(12,16)+.5),(wd(12,25,'who'),e(12,25)+.4),(wd(13,4,'which'),e(13,4)+.5),(wd(14,3,'are'),e(14,3)+.4),(wd(14,14,'find'),e(14,14)+.5),(wd(15,5,'You'),e(15,5)+2.0),(w(15,14),e(15,14)+.5),(wd(15,29,'Did'),e(15,29)+.6)]
for a,b in Qs: [put(tick(i%2==0),a+i*.31,.10,(-1)**i*.35) for i in range(int((b-a)/.31)+1)]
for a in(wd(11,17,'dead'),wd(12,6,'Nowhere'),wd(12,29,'Pontius'),wd(13,19,'Alone'),wd(14,16,'already'),w(15,7),wd(15,30,'TV'),wd(15,31,'static')): hit(a,.62,44)
hit(U.BT+.45,.8,50); put(glass(),U.BT+.95,.05); hit(w(15,1)+0*1,.01); put(boom(2.4),w(14,17),.16); hit(e(15,37)+.5,.72,34)
for i in range(3): put(heartbeat(),e(15,37)+1.0+i*.85,.34)
for i in range(3): put(heartbeat(),w(15,40)+1.+i*.9,.28)
hit(e(15,43)+.12,.9,38)
v,sr=sf.read('/tmp/b/voice_full.wav'); v=signal.resample_poly(v,SR,sr)[:N]; v=np.pad(v,(0,N-len(v))).astype(np.float64); v=hp(v,75); v=v+.10*bp(v,2500,5500)
# even out the takes sentence by sentence
g=np.ones(N); lv=[]; seg=[]
for (c,s) in U.POS: a,b=int(U.w(c,s)*SR),int(U.e(c,s)*SR); x=v[a:b]; x=x[np.abs(x)>.01*np.abs(v).max()] if len(x) else x; lv.append(np.sqrt((x**2).mean()) if len(x) else 1e-3); seg.append((a,b))
md=np.median(lv)
for l,(a,b) in zip(lv,seg): g[max(0,a-2400):b+4800]=np.clip((md/l)**.75,.6,3.2)
g[max(0,int(U.w(11,10,-1)*SR)-2400):int(U.e(11,10)*SR)+4800]*=1.45
g[max(0,int(U.w(13,22)*SR)-2400):int(U.e(13,22)*SR)+4800]*=1.45   # a single soft word that has to be heard
g=signal.sosfiltfilt(signal.butter(1,8,'low',fs=SR,output='sos'),g); v=v*g; v=v/np.percentile(np.abs(v),99.97)*.66   # the take as recorded: levelled sentence by sentence, no saturation
k_=np.hanning(int(.12*SR)); en=np.sqrt(signal.fftconvolve(v**2,k_/k_.sum(),'same').clip(0)); du=1-.74*np.clip(en/.05,0,1); du=signal.sosfiltfilt(signal.butter(2,5,'low',fs=SR,output='sos'),du); L,R_=A()
# owner rule 22/12/2026: the voice always at least 10 dB over everything else, sentence by sentence
ir=np.random.default_rng(4).standard_normal((int(1.5*SR),2))*np.exp(-t_(1.5)*4.4)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([signal.oaconvolve(v,ir[:,k])[:N] for k in(0,1)],1)*.04
m=np.stack([L[:N],R_[:N]],1).astype(np.float64); m/=np.percentile(np.abs(m),99.95); m=np.tanh(m*.85)*.72; gb=np.ones(N)
for (a_,b_) in seg:
    q_=(m[a_:b_]*du[a_:b_,None]).mean(1); r_=20*np.log10((np.sqrt((v[a_:b_]**2).mean())+1e-9)/(np.sqrt((q_**2).mean())+1e-9)); gb[max(0,a_-1200):b_+2400]=np.minimum(gb[max(0,a_-1200):b_+2400],min(1.,10**((r_-14.5)/20)))
du=du*signal.sosfiltfilt(signal.butter(2,4,'low',fs=SR,output='sos'),gb).clip(0,1); mix=m*du[:,None]+v[:,None]+wet; mix[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]; sf.write('/tmp/b/raw_full.wav',(mix/np.abs(mix).max()*.9).astype(np.float32),SR)
sf.write('/tmp/b/stem_voice.wav',v.astype(np.float32),SR); sf.write('/tmp/b/stem_bed.wav',(m*du[:,None]).astype(np.float32),SR); sp=en>.05; mg=20*np.log10(np.sqrt((v[sp]**2).mean())/np.sqrt(((m*du[:,None])[sp]**2).mean())); worst=[]
for (c,s),(a,b) in zip(U.POS,seg): q=(m[a:b]*du[a:b,None]); worst.append((round(20*np.log10(np.sqrt((v[a:b]**2).mean())/np.sqrt((q**2).mean()+1e-12)),1),c,s))
print('voice over bed dB',round(mg,1),'worst',sorted(worst)[:6])
I=float([l for l in subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','/tmp/b/raw_full.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if ' I:' in l][-1].split()[1]); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/b/raw_full.wav','-af',f'volume={-14-I+.2:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000','-ar','48000','/tmp/b/mix_full.wav'],check=True); print(subprocess.run('ffmpeg -hide_banner -nostats -i /tmp/b/mix_full.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3',shell=True,capture_output=True,text=True).stdout)

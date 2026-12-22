import numpy as np, soundfile as sf, subprocess, sys
R='/home/claude/storiesxray-publish'; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import film as F
src=open(f'{R}/longform/lf002-blink-back/mix.py').read(); src=src[:src.index('# ---- ages')].replace('TOT = tm["total"]',f'TOT = {F.TOTAL}').replace('os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))',repr(R)); exec(src)
w=F.w
def drone(t0,t1,fs,g,br=500):
    def f(d): t=t_(d); return sum(lp(signal.sawtooth(2*np.pi*q*(1+.0015*k)*t+k),br)/(k+1)**.4 for k,q in enumerate(fs))*slow(d,.5,.6,1,int(fs[0]))
    bed(t0,t1,f,g,.8,.6)
def hit(t,g=1.,f=42):   # deep cinematic impact
    d=2.6; q=t_(d); y=np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-q*22)))/SR)*np.exp(-q*2.1)+lp(noise(d),240)*np.exp(-q*5)*.6; y=np.tanh(y*1.6); put(y,t,.55*g); put(hp(noise(.10),1800)*np.exp(-t_(.10)*60),t,.10*g)
def rise(t0,t1,g):
    d=t1-t0; q=t_(d); y=(bp(noise(d),500,5000)*(q/d)**3+np.sin(2*np.pi*np.cumsum(80*2**(q/d*2.2))/SR)*(q/d)**2.5*.5); put(y,t0,g)
def blinkfx(t): put(swell(.22),t-.24,.10); hit(t,.55,52); put(whoosh(.4),t-.05,.10)
# --- eye
for k in range(2): put(heartbeat(),.05+k*.72,.42)
drone(0,1.45,(55,82.5),.10,300); hit(1.36,1.0,40)
for i,b in enumerate(F.BL[1:]): blinkfx(b)
# worlds
def amb(n,a,b,g=1.):
    if n=='viking': bed(a,b,waves,.13*g,.12,.12); bed(a,b,wind(200,700,3),.05*g,.12,.12); [put(moan(.9,90),a+.5+k*2.7,.030*g) for k in range(int((b-a)/2.7)+1) if a+.5+k*2.7<b-.6]
    if n=='giza': bed(a,b,wind(300,1100,5),.07*g,.12,.12); bed(a,b,murmur,.07*g,.12,.12); [put(step(180),a+.1+k*.55,.11*g) for k in range(int((b-a)/.55))]
    if n=='london': bed(a,b,fire,.09*g,.12,.12); bed(a,b,wind(120,420,8),.06*g,.12,.12); [put(step(420),a+.05+k*.58,.10*g) for k in range(int((b-a)/.58))]; bed(a,b,lambda d:bp(noise(d),200,900)*(np.sin(2*np.pi*1.7*t_(d))>.6),.02*g,.12,.12)
    if n=='dino': bed(a,b,bugs,.04*g,.12,.12); bed(a,b,water,.02*g,.12,.12); put(growl(1.7),a+.35,.12*g); [put(thump(46,.5),a+.3+k*1.05,.16*g) for k in range(int((b-a)/1.05))]
    if n=='molten': bed(a,b,fire,.12*g,.12,.12); bed(a,b,lambda d:lp(noise(d),90)*3,.14*g,.12,.12); [put(bubble(180+60*(k%4)),a+.2+k*.43,.05*g) for k in range(int((b-a)/.43))]
    if n in('bed','tv'): bed(a,b,static,(.012 if n=='bed' else .035)*g,.05,.05); [put(tick(k%2==0),a+.3+k*.5,.05*g,.3) for k in range(int((b-a)/.5))]
C=F.CUT+[(F.TOTAL,'',0)]
for (a,n,o),(b,_,_) in zip(C,C[1:]): amb(n,a,b)
# score
rise(1.6,5.15,.20); drone(1.5,5.2,(36.7,55,73.4),.12,420)
drone(5.5,13.4,(49,73.4),.045,260); [put(heartbeat(),6.3+k*1.15,.16) for k in range(6)]
hit(w(4,6)-.1,.35)
hit(13.44,.55); drone(13.4,22.9,(41.2,61.7,82.4),.075,420)
for k in range(34): put(thump(55,.22),13.6+k*.272,.10+.10*(k%4==0)+.003*k)
put(whoosh(.35),w(5,5)-.1,.12); hit(w(5,5)+.08,.6)
for k in(w(5,14)-.12,w(5,18)-.12,w(5,21)-.12): hit(k,.6); put(whoosh(.4),k-.2,.12)
rise(20.8,22.85,.13); hit(22.9,.8); drone(22.9,29.9,(36.7,55,87.3),.075,420)
for q in(Yr:=F.Yr-.12,F.NO-.1): hit(q,.45)
for k in range(24): put(thump(50,.2),23.1+k*.272,.12)
hit(w(7,2)-.12,.35); put(glass(.7) if False else click(2400,.05),w(7,2)+.02,.10); drone(29.9,36.1,(49,73.4,98),.06,520)
hit(32.88,.6); hit(36.1,.7); drone(36.1,40.8,(34.6,51.9,69.3),.10,330); put(boom(2.4),w(9,5),.16); put(moan(1.8,120),w(9,8)+.1,.09)
rise(39.4,40.7,.10); hit(40.75,.85); drone(40.75,44.3,(32.7,49,65.4),.12,420)
hit(44.3,.3); [put(heartbeat(),44.4+k*.85,.3) for k in range(2)]
rise(46.1,47.6,.14); hit(47.55,1.); 
def choir(d): t=t_(d); return sum(np.sin(2*np.pi*f*(1+.002*np.sin(2*np.pi*(4.6+.2*i)*t))*t+i)*(.5+.5*slow(d,1.,0,1,i)) for i,f in enumerate((146.8,220,293.7,370,440,587.3)))*.35
bed(47.3,w(12,9)-.1,choir,.10,.9,.5); drone(47.4,52.5,(36.7,73.4),.08,400)
rise(51.,52.6,.08); drone(52.6,54.3,(55,58.3),.06,300); [put(heartbeat(),52.7+k*.62,.42) for k in range(3)]; hit(F.w(13,1)+.24,1.15,36); put(boom(2.6),F.w(13,1)+.25,.20)
v,sr=sf.read('/tmp/b/voice.wav'); v=signal.resample_poly(v,SR,sr)[:N]; v=np.pad(v,(0,N-len(v))); v=hp(v,75); v=v+.18*bp(v,2500,5500); v=np.tanh(v/np.abs(v).max()*1.5)*.62
en=np.sqrt(signal.fftconvolve(v**2,np.hanning(int(.12*SR))/np.hanning(int(.12*SR)).sum(),'same').clip(0)); du=1-.62*np.clip(en/.06,0,1); L,R_=A(); du=signal.sosfiltfilt(signal.butter(2,6,'low',fs=SR,output='sos'),du)
ir=np.random.default_rng(4).standard_normal((int(1.6*SR),2))*np.exp(-t_(1.6)*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([signal.fftconvolve(v,ir[:,k])[:N] for k in(0,1)],1)*.045
m=np.stack([L[:N],R_[:N]],1).astype(float); m=m/max(1e-9,np.abs(m).max())*.75; m=np.tanh(m*1.25)*.8; mix=m*du[:,None]+v[:,None]*1.0+wet; mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]; sf.write('/tmp/b/raw.wav',mix/np.abs(mix).max()*.9,SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/b/raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000','/tmp/b/mix.wav'],check=True); print(subprocess.run('ffmpeg -hide_banner -nostats -i /tmp/b/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3',shell=True,capture_output=True,text=True).stdout)
sp=en>.05; bg=np.abs(m*du[:,None]).mean(1); rv=20*np.log10(np.sqrt((v[sp]**2).mean())/np.sqrt(((m*du[:,None])[sp]**2).mean())); print('voice over bed dB',round(rv,1))

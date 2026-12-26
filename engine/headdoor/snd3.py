import numpy as np, scipy.io.wavfile as W, scipy.signal as S
SR,x=W.read("full2.wav"); x=x.astype(float)/32768; rng=np.random.default_rng(9); T0=48.7167; L=int(round(3067/60*SR)); y=np.zeros((L,2)); T=lambda d:np.arange(int(d*SR))/SR
m=x[:,0]; print(len(x)/SR," ".join(f"{q:.1f}:{20*np.log10(np.sqrt((m[int(q*SR):int((q+.1)*SR)]**2).mean())+1e-9):.0f}" for q in np.arange(48,49.7,.1)))
n0=min(len(x),L); y[:n0]=x[:n0]; bp=lambda z,a,b:S.sosfilt(S.butter(2,[a,b],"band",fs=SR,output="sos"),z); lp=lambda z,f:S.sosfilt(S.butter(3,f,"low",fs=SR,output="sos"),z)
def put(z,at,g,pan=0):
    i=int((T0+at)*SR); k=min(len(z),L-i); y[i:i+k,0]+=z[:k]*g*(1-pan); y[i:i+k,1]+=z[:k]*g*(1+pan)
u=T(1.5); r=np.sin(np.pi*np.clip(u/1.5,0,1))**2
for p in(-.55,.55): put(bp(rng.standard_normal(len(u)),240,2800)*r,.05,.085,p)
put(lp(rng.standard_normal(len(u)),110)*r,.05,.55)
for i,q in enumerate((.50,.63,.76,.88,1.0)): v=T(.16); put(bp(rng.standard_normal(len(v)),380,2100)*np.sin(np.pi*v/.16)**2,q-.08,.06,.6*(-1)**i)
u=T(.72); v=u/.72; ph=np.cumsum(30+40*v)/SR; st=np.clip(np.sin(2*np.pi*ph),0,1)**5; body=sum(np.sin(2*np.pi*np.cumsum(f*(1+.10*v))/SR)*a for f,a in((318,1),(642,.6),(1010,.4))); put(body*st*np.minimum(1,u/.05)*np.minimum(1,(.72-u)/.05),.96,.075,-.2)
c=1.70; u=T(.6); put(np.sin(2*np.pi*(70*u+24*(1-np.exp(-u*11))/11))*np.exp(-u*9)*np.minimum(1,u/.003),c,.42); u=T(.2); put(bp(rng.standard_normal(len(u)),180,1500)*np.exp(-u*30),c,.40)   # shut: solid wood
for d,g in((.02,.13),(.085,.10)): u=T(.22); put(sum(np.sin(2*np.pi*f*u+i)*np.exp(-u*(20+i*9)) for i,f in enumerate((620,1310,2240,3650)))*np.minimum(1,u/.001),c+d,g*.7,.15)     # and the latch
u=T(1.6); e=np.minimum(1,u/.12)*np.exp(-u*1.5)      # the room is quiet: one soft major chord
for f,p in((220,0),(277.18,.3),(329.63,-.3),(440,.15)): put(np.sin(2*np.pi*f*u)*e,c-.02,.022,p)
# the photos: one snap per door, down both sides of the hallway, inside a move out and a move back
add=y*0; y0=y; y=add; K0=14.3-T0
u=T(1.6); r=np.sin(np.pi*u/1.6)**2
for p in(-.5,.5):
    put(bp(rng.standard_normal(len(u)),240,2600)*r,K0+.05,.040,p); put(bp(rng.standard_normal(len(u)),240,3000)*r,K0+1.45,.050,p)
put(lp(rng.standard_normal(len(u)),110)*r,K0+1.45,.30)
for i in range(16):
    v=T(.14); put(sum(np.sin(2*np.pi*f*v+i)*np.exp(-v*(34+j*8)) for j,f in enumerate((2150+45*(i%5),3480,5200)))*np.minimum(1,v/.001),K0+.60+.0525*i,.013,.5*(-1)**i); put(np.sin(2*np.pi*(150-3*i)*v)*np.exp(-v*32)*np.minimum(1,v/.002),K0+.60+.0525*i,.040,.3*(-1)**i)
sig=lambda z,a,b:np.sqrt((S.sosfilt(S.butter(2,200,"high",fs=SR,output="sos"),z.mean(1))[int(a*SR):int(b*SR)]**2).mean()); print("voice over new effects dB, photos",[round(20*np.log10(sig(y0,a,b)/sig(y,a,b)),1) for a,b in((14.47,15.2),(15.33,16.09),(16.17,16.7))])
y=y0+add
k=int(.12*SR); y[-k:]*=np.linspace(1,0,k)[:,None]; pk=10**(-3.2/20); a=np.abs(y); o=a>.60; o[:int(14*SR)]=False; o[int(18*SR):int(48*SR)]=False; y[o]=np.sign(y[o])*(.6+(pk-.6)*np.tanh((a[o]-.6)/(pk-.6))); W.write("full3.wav",SR,(np.clip(y,-1,1)*32767).round().astype(np.int16))
m=y.mean(1); print(" ".join(f"{q:.1f}:{20*np.log10(np.sqrt((m[int(q*SR):int((q+.1)*SR)]**2).mean())+1e-9):.0f}" for q in np.arange(48.6,51,.1)))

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
k=int(.12*SR); y[-k:]*=np.linspace(1,0,k)[:,None]; pk=10**(-3.2/20); a=np.abs(y); o=a>.60; o[:int(48*SR)]=False; y[o]=np.sign(y[o])*(.6+(pk-.6)*np.tanh((a[o]-.6)/(pk-.6))); W.write("full3.wav",SR,(np.clip(y,-1,1)*32767).round().astype(np.int16))
m=y.mean(1); print(" ".join(f"{q:.1f}:{20*np.log10(np.sqrt((m[int(q*SR):int((q+.1)*SR)]**2).mean())+1e-9):.0f}" for q in np.arange(48.6,51,.1)))

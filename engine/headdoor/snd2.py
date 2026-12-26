# the face opens (wood, old hinge, latch), the hallway breathes and rushes past, the front door lands
import numpy as np, scipy.io.wavfile as W, scipy.signal as S
SR,x=W.read("full.wav"); x=x.astype(float)/32768; rng=np.random.default_rng(5); n=int(3.6*SR); t=np.arange(n)/SR; add=np.zeros((n,2)); T=lambda d:np.arange(int(d*SR))/SR
bp=lambda y,a,b:S.sosfilt(S.butter(2,[a,b],"band",fs=SR,output="sos"),y); lp=lambda y,f:S.sosfilt(S.butter(3,f,"low",fs=SR,output="sos"),y)
def put(y,at,g,pan=0):
    i=int(at*SR); m=min(len(y),n-i); add[i:i+m,0]+=y[:m]*g*(1-pan); add[i:i+m,1]+=y[:m]*g*(1+pan)
u=T(.5); put(np.sin(2*np.pi*(64*u+26*(1-np.exp(-u*11))/11))*np.exp(-u*8)*np.minimum(1,u/.003),0,.34)       # a heavy latch lets go in frame 0
u=T(.16); put(sum(np.sin(2*np.pi*f*u+i)*np.exp(-u*(24+i*9)) for i,f in enumerate((410,935,1720,2890)))*np.minimum(1,u/.001),0,.11,.15); put(bp(rng.standard_normal(len(u)),500,3600)*np.exp(-u*42),0,.13,.1)
d=1.25; u=T(d); v=u/d; rate=26+58*np.exp(-u*2.6); ph=np.cumsum(rate)/SR; stick=np.clip(np.sin(2*np.pi*ph),0,1)**5       # the creak: stick and slip, slowing with the door
body=sum(np.sin(2*np.pi*np.cumsum(f*(1+.10*np.sin(2*np.pi*1.1*u+i)-.12*v))/SR)*a for i,(f,a) in enumerate(((318,1),(642,.6),(1010,.42),(1590,.22)))); put((body*stick+.5*bp(rng.standard_normal(len(u)),700,2600)*stick)*np.minimum(1,u/.05)*(1-v)**.8,.05,.115,-.25)
u=T(2.1); r=np.clip(u/1.25,0,1)**1.8*np.clip((2.1-u)/.75,0,1)**1.2                                            # down the hallway
for p in(-.55,.55): put(bp(rng.standard_normal(len(u)),260,3400)*r,1.02,.105,p)
put(lp(rng.standard_normal(len(u)),110)*r,1.02,.75); put(np.sin(2*np.pi*(62*u+16*u*u))*r,1.02,.055)
for i,q in enumerate((1.42,1.55,1.66,1.77,1.89,2.03,2.22)): u=T(.16); put(bp(rng.standard_normal(len(u)),380,2100)*np.sin(np.pi*u/.16)**2,q-.08,.085,.6*(-1)**i)       # doors going by, left, right
u=T(.55); put(np.sin(2*np.pi*(58*u-14*u*u))*np.exp(-u*8)*np.minimum(1,u/.008),2.80,.16)
W0=[(.018,1.098),(1.188,2.498)]; duck=np.ones(n)
for a,b in W0: duck*=1-.45*np.clip(np.minimum((t-a+.03)/.05,(b-t)/.10),0,1)
G=1.35; y=x.copy(); y[:n]+=add*duck[:,None]*G; pk=10**(-3.2/20); a=np.abs(y); k=.60; o=np.zeros(a.shape,bool); o[:n]=a[:n]>k; y[o]=np.sign(y[o])*(k+(pk-k)*np.tanh((a[o]-k)/(pk-k))); W.write("full2.wav",SR,(np.clip(y,-1,1)*32767).round().astype(np.int16))
v=x[:n].mean(1); s=(add*duck[:,None]*G).mean(1); hp=S.butter(2,200,"high",fs=SR,output="sos")
for a,b in((.02,.4),(.4,1.09),(1.19,1.7),(1.7,2.48)): i,j=int(a*SR),int(b*SR); print("voice over effects dB",a,round(20*np.log10(np.sqrt((v[i:j]**2).mean())/np.sqrt((S.sosfilt(hp,s)[i:j]**2).mean())),1))
m=y[:n].mean(1); print(" ".join(f"{i*.2:.1f}:{20*np.log10(np.sqrt((m[int(i*.2*SR):int((i+1)*.2*SR)]**2).mean())+1e-9):.0f}" for i in range(18)))

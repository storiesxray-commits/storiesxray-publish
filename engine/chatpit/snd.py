import numpy as np, scipy.io.wavfile as W, scipy.signal as S
SR,x=W.read("full.wav"); x=x.astype(float)/32768; rng=np.random.default_rng(7); n=int(3.0*SR); t=np.arange(n)/SR; add=np.zeros((n,2))
def lp(y,f): return S.sosfilt(S.butter(3,f,"low",fs=SR,output="sos"),y)
def bp(y,a,b): return S.sosfilt(S.butter(2,[a,b],"band",fs=SR,output="sos"),y)
def put(y,at,g,pan=0):
    i=int(at*SR); m=min(len(y),n-i); add[i:i+m,0]+=y[:m]*g*(1-pan); add[i:i+m,1]+=y[:m]*g*(1+pan)
T=lambda d:np.arange(int(d*SR))/SR
# 0.00 the place hits: a sub drop and a wide low chord of the pit, already sounding in frame 0
u=T(1.1); put(np.sin(2*np.pi*(46*u+22*(1-np.exp(-u*9))/9))*np.exp(-u*4.2)*np.minimum(1,u/.004),0,.42)
u=T(.25); put(bp(rng.standard_normal(len(u)),300,2600)*np.exp(-u*24),0,.16)
u=T(1.75); ev=np.minimum(1,u/.03)*np.minimum(1,(1.75-u)/.12)
for f,p in((55,0),(82.4,.4),(110.3,-.4),(164.8,.6),(220.5,-.6)): put(np.sin(2*np.pi*f*u+3*p)*ev*(1+.25*np.sin(2*np.pi*3.1*u+p)),0,.018,p)
# the orbs die one after the other, then the fall: air, rumble, pitch going down, cut dead on the cut
for i in range(3):
    u=T(.5); f=np.array([520,460,400])[i]; put(np.sin(2*np.pi*(f*u-260*u*u))*np.exp(-u*9)*np.minimum(1,u/.004),1.60+i*.085,.075,(i-1)*.5)
u=T(1.08); r=(u/1.08)**1.7; air=bp(rng.standard_normal(len(u)),350,5200)*r; air2=bp(rng.standard_normal(len(u)),350,5200)*r
tail=np.minimum(1,(1.08-u)/.018); put(air*tail,1.61,.17,-.5); put(air2*tail,1.61,.17,.5)
put(lp(rng.standard_normal(len(u)),120)*r*tail,1.61,1.1); put(np.sin(2*np.pi*(150*u-48*u*u))*r*tail,1.61,.13)
for i,f in enumerate((330,294,262)):   # the lights die far away, inside the wall
    u=T(.32); put(np.sin(2*np.pi*(f*u-150*u*u))*np.exp(-u*11)*np.minimum(1,u/.02),2.74+i*.07,.020,(i-1)*.4)
u=T(.5); put(np.sin(2*np.pi*(52*u-10*u*u))*np.exp(-u*8)*np.minimum(1,u/.01),2.70,.10)
duck=np.ones(n)   # the voice stays in front
for a,b in((.17,1.10),(1.63,2.18)): duck*=1-.42*np.clip(np.minimum((t-a)/.04,(b-t)/.10),0,1)
y=x.copy(); y[:n]+=add*duck[:,None]*1.7; pk=10**(-3.8/20); a=np.abs(y); k=.60; o=np.zeros(a.shape,bool); o[:int(3.0*SR)]=a[:int(3.0*SR)]>k; o=o*1>0; _=a>k; y[o]=np.sign(y[o])*(k+(pk-k)*np.tanh((a[o]-k)/(pk-k)))
W.write("full2.wav",SR,(y*32767).round().astype(np.int16))
m=y[:n].mean(1); print(" ".join(f"{i*.1:.1f}:{20*np.log10(np.sqrt((m[int(i*.1*SR):int((i+1)*.1*SR)]**2).mean())+1e-9):.0f}" for i in range(29)))
v=x[:n].mean(1); s=(add*duck[:,None]*1.7).mean(1)
for a,b in((.2,1.05),(1.65,2.15)): i,j=int(a*SR),int(b*SR); print("voz sobre efectos dB",20*np.log10(np.sqrt((v[i:j]**2).mean())/np.sqrt((S.sosfilt(S.butter(2,200,"high",fs=SR,output="sos"),s)[i:j]**2).mean())))

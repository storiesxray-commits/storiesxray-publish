"""The real take (xr11) breathes 32 s in 66: the words keep their exact speed, only the silences are shorter. Run after tools/voice.py.
[first word, last word, from, to (s in the take), place in the film (s)]"""
import json,os,numpy as np,soundfile as sf
R=os.path.abspath(os.path.dirname(__file__)+'/../..'); O=R+'/out/xr079-friend-moved-away'; T=json.load(open(O+'/timing.json')); assert T['engine'].startswith('elevenlabs') and T['total']>60,'run tools/voice.py first'
x,sr=sf.read(O+'/voice.wav'); x=x if x.ndim==1 else x.mean(1); END=45.2
P=[(6,.00,1.96,.00),(5,3.33,5.25,1.90),(6,6.33,8.30,3.76),(6,9.06,12.02,5.86),(8,12.88,15.64,9.06),(2,17.22,17.90,12.04),(3,18.20,19.14,12.90),(2,20.08,20.80,14.30),(3,21.90,23.24,15.18),(2,23.54,24.23,16.60),
   (4,25.60,26.61,17.64),(4,27.27,28.49,18.94),(5,29.40,30.99,20.48),(5,32.20,34.22,22.18),(4,35.38,36.30,24.38),(5,37.27,39.62,25.46),(5,41.12,42.78,28.06),(3,44.02,45.40,29.93),(2,46.38,46.97,31.52),(3,47.83,48.59,32.30),
   (4,49.95,51.86,33.80),(3,52.78,54.40,35.72),(3,55.82,56.77,37.44),(5,57.50,59.72,38.46),(2,60.88,61.46,40.90),(2,62.67,63.31,41.72),(5,64.42,65.68,42.72)]
W=[(s,w) for s,S in enumerate(T['sentences']) for w in S['words']]; y=np.zeros(int(END*sr)); f=int(.02*sr); r=np.sin(np.linspace(0,np.pi/2,f))**2; k=0; last=0
for n,a,b,p in P:
    c=x[int(a*sr):int(b*sr)].copy(); c[:f]*=r; c[-f:]*=r[::-1]; i=int(p*sr); assert p>=last-.10,(p,last); y[i:i+len(c)]+=c; last=p+b-a
    for _,w in W[k:k+n]: s,e=min(max(w['s'],a+.03),b-.1),min(w['e'],b-.03); w['s']=round(p+s-a,3); w['e']=round(max(p+e-a,w['s']+.06),3)
    k+=n
assert k==len(W),(k,len(W))
for S in T['sentences']:
    for q,v in (('start',S['words'][0]['s']),('end',S['words'][-1]['e'])): S[q]=v
T['total']=END-.12; T['seams']=[]; sf.write(O+'/voice.wav',y,sr); json.dump(T,open(O+'/timing.json','w'),indent=1)
for S in T['sentences']: print(S['words'][0]['s'],S['words'][-1]['e'],' '.join(w['w'] for w in S['words']))
n=len(W); print(n,'words',round(n/(W[-1][1]['e'])*60),'wpm')

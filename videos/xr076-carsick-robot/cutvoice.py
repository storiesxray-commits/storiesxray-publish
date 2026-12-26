"""xr076: takes two sentences out of the recorded voice (they sit between silences). Run once after voice.py on the full take."""
import json,soundfile as sf,numpy as np,sys,os
O=os.path.dirname(os.path.abspath(__file__))+'/../../out/xr076-carsick-robot/'; REM=[(4.55,8.80),(104.10,111.35)]
tm=json.load(open(O+'timing_full.json')); v,sr=sf.read(O+'voice_full.wav')
new=lambda t:t-sum(b-a for a,b in REM if t>=b-1e-6)
keep=[];p=0
for a,b in REM: keep.append(v[int(p*sr):int(a*sr)]); p=b
keep.append(v[int(p*sr):]); n=int(.006*sr)
for k in keep: k[:n]*=np.linspace(0,1,n); k[-n:]*=np.linspace(1,0,n)
sf.write(O+'voice.wav',np.concatenate(keep),sr); S=[]
for s in tm['sentences']:
    if any(a<=s['words'][0]['s']<b for a,b in REM): continue
    s=json.loads(json.dumps(s)); 
    for w in s['words']: w['s']=round(new(w['s']),4); w['e']=round(new(w['e']),4)
    for k in ('s','e','start','end'):
        if isinstance(s.get(k),(int,float)): s[k]=round(new(s[k]),4)
    s['i']=len(S); S.append(s)
print({k:v for k,v in tm['sentences'][1].items() if k!='words'})
tm['sentences']=S; tm['total']=round(new(tm['total']),3); tm['seams']=[round(new(x),4) for x in tm['seams'] if not any(a<=x<b for a,b in REM)]; json.dump(tm,open(O+'timing.json','w')); print(tm['total'],len(S))

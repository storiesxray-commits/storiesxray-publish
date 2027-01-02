"""after tools/voice.py: shorten true silence only (below -40 dB). The voice itself is never touched or sped up."""
import json,numpy as np,soundfile as sf
O='out/xr082-forever-tattoo/'; x,sr=sf.read(O+'voice.wav'); T=json.load(open(O+'timing.json')); fr=int(.01*sr); m=x if x.ndim==1 else x.mean(1); q=np.array([20*np.log10(np.sqrt(np.mean(m[i:i+fr]**2))+1e-9)<-40 for i in range(0,len(m)-fr,fr)])
runs=[];j=0
while j<len(q):
    if q[j]:
        k=j
        while k<len(q) and q[k]: k+=1
        runs.append((j*.01,k*.01)); j=k
    else: j+=1
ST=[s['start'] for s in T['sentences']]; GAP={1:.42,2:.42,3:.55,4:.45,5:.48,6:.50,7:.62,8:.48,9:.50,10:.70,11:.75}; cuts=[]
for a,b in runs:
    if a<.05 : keep=.02
    elif b>=len(q)*.01-.03: keep=1.0
    else: n=[i for i,s in enumerate(ST) if a-.25<s<b+.35 and i]; keep=GAP[n[0]] if n else .34
    if b-a>keep: cuts.append((a+keep*.55,b-keep*.45))
f=lambda t:t-sum(min(max(t-a,0),b-a) for a,b in cuts); out=[];p=0
for a,b in cuts+[(len(x)/sr,None)]: s=x[int(p*sr):int(a*sr)].copy(); n=min(int(.004*sr),len(s)//4); w=np.linspace(0,1,n); s[:n]=(s[:n].T*w).T; s[-n:]=(s[-n:].T*w[::-1]).T; out.append(s); p=b
def snap(t):                                                          # a word stamped inside silence starts when the sound does
    for a,b in runs:
        if a<t<b-.02: return b-.02
    return t
for s in T['sentences']:
    for w in s['words']: w['s']=round(f(snap(w['s'])),3); w['e']=round(max(f(w['e']),w['s']+.08),3)
    s['start']=s['words'][0]['s']; s['end']=s['words'][-1]['e']
y=np.concatenate(out); T['total']=round(len(y)/sr,3); T['seams']=[round(f(t),4) for t in T.get('seams',[])]; sf.write(O+'voice.wav',y,sr); json.dump(T,open(O+'timing.json','w'),indent=1)
n=sum(len(s['words']) for s in T['sentences']); print(T['total'],'s',round(n/T['total']*60),'wpm')
for i,s in enumerate(T['sentences']): print(i,' '.join('%s@%.2f'%(w['w'],w['s']) for w in s['words']),'->',s['end'])

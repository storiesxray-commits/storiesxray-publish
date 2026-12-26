"""After voice.py: long silences of the take become natural pauses (speed of the voice untouched) and every word moves to where it really sounds."""
import json,numpy as np,soundfile as sf,shutil,os
O=os.path.join(os.path.dirname(__file__),'../../out/xr074-friend-got-rich/')
if not os.path.exists(O+'voice0.wav') or os.path.getmtime(O+'timing.json')>os.path.getmtime(O+'voice0.wav')+5: shutil.copy(O+'voice.wav',O+'voice0.wav');shutil.copy(O+'timing.json',O+'timing0.json')
x,sr=sf.read(O+'voice0.wav');tm=json.load(open(O+'timing0.json'));m=x if x.ndim==1 else x.mean(1)
h=int(sr*.01);n=len(m)//h;db=20*np.log10(np.sqrt((m[:n*h].reshape(n,h)**2).mean(1))+1e-9);q=db<-34
S=[];i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if j-i>=30:S.append((i*.01,j*.01))
        i=j
    else:i+=1
ends={round(s['words'][-1]['e'],2):s['i'] for s in tm['sentences']};LONG={2:.62,3:.70,4:.62,7:.85,8:.60,9:.45,12:.95,14:.70,15:.70,16:.70}
def want(a,b):
    if b>tm['total']-.2: return 1.35                                    # the last glass keeps ringing
    for s in tm['sentences']:
        if a-.75<s['words'][-1]['e']<b+.35: return LONG.get(s["i"],.52)+.13
    return .34 if b-a<.95 else .42
W=[(a,b,min(b-a,want(a,b))) for a,b in S];cut=[]
for a,b,w in W:
    d=b-a-w
    if d>.02: c=(a+b)/2;cut.append((c-d/2,c+d/2))
def mp(t):
    r=0
    for a,b in cut:
        if t>=b:r+=b-a
        elif t>a:r+=t-a
    return t-r
def snap(t):                                                            # a word never starts inside silence
    for a,b in S:
        if a-.02<=t<b-.02:return b-.02
    return t
P=[];l=0;f=int(sr*.004);R=np.linspace(0,1,f)
for a,b in cut+[(len(m)/sr,0)]:
    p=x[int(l*sr):int(a*sr)].copy()
    if P and x.ndim==1:p[:f]*=R
    if x.ndim==1:p[-f:]*=R[::-1]
    P.append(p);l=b
y=np.concatenate(P);sf.write(O+'voice.wav',y,sr)
for s in tm['sentences']:
    L=s['words']
    for w in L:w['s']=snap(w['s'])
    for k in range(len(L)-1,0,-1):
        if L[k-1]['s']>=L[k]['s']-.05:L[k-1]['s']=L[k]['s']-.08*1
    for k,w in enumerate(L):
        e=L[k+1]['s'] if k+1<len(L) else w['e']
        for a,b in S:
            if w['s']<a<e:e=a;break
        w['e']=max(e,w['s']+.06)
    for w in L:w['s'],w['e']=round(mp(w['s']),3),round(mp(w['e']),3)
    for k in('s','start'):
        if isinstance(s.get(k),(int,float)):s[k]=L[0]['s']
    for k in('e','end'):
        if isinstance(s.get(k),(int,float)):s[k]=L[-1]['e']
tm['total']=round(len(y)/sr,3);json.dump(tm,open(O+'timing.json','w'),indent=1);print(tm['total'])

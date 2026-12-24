"""word starts right after a full stop come early (they include the pause): move them to where the voice really resumes. python3 refine.py"""
import json,numpy as np,wave
R='/home/claude/storiesxray-publish/out/xr065-deja-vu-layout/';t=json.load(open(R+'timing.json'));w=wave.open(R+'voice.wav');sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float);a=a.reshape(-1,w.getnchannels()).mean(1)
h=int(sr*.01);e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]);th=max(60,np.percentile(e,95)*.02)
for s in t['sentences']:
    W=s['words']
    for i in range(len(W)):
        if i and W[i-1]['w'][-1] not in '.?!,' : continue
        x0=int(W[i]['s']*100);x1=int((W[i+1]['s'] if i+1<len(W) else W[i].get('e',W[i]['s']+.4))*100);q=e[x0:x1]<th;best=(0,0);k=0
        while k<len(q):
            if q[k]:
                j=k
                while j<len(q) and q[j]:j+=1
                if j-k>best[0]:best=(j-k,j)
                k=j
            k+=1
        if best[0]>=12 and best[1]<len(q)-3:
            n=(x0+best[1])/100
            if n-W[i]['s']>.05:print(W[i]['w'],W[i]['s'],'->',n);W[i]['s']=n
json.dump(t,open(R+'timing.json','w'),indent=1)

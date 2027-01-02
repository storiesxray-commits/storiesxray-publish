"""xr071 short cut (owner 1/1/2027: first 5 s understood, answer at the end): 105 s -> ~66 s with the recorded voices, speed untouched.
Run tools/voice.py first (full voice + timing), then this file. Writes out/<id>/voice.wav, timing.json, shots.json and hyperframes/shots.json. seg.json is read by sound.py."""
import json,os,shutil,numpy as np,soundfile as sf
V=os.path.dirname(os.path.abspath(__file__));R=V+'/../..';O=f'{R}/out/xr071-heard-your-name';FPS=60;q=lambda t:round(t*FPS)/FPS
W=f'{O}/full';os.makedirs(W,exist_ok=True)
if not os.path.exists(W+'/voice.wav'):shutil.copy(O+'/voice.wav',W);shutil.copy(O+'/timing.json',W)
x,sr=sf.read(W+'/voice.wav');full=json.load(open(W+'/timing.json'))
def quiet(a,b):   # the quietest 20 ms between two words: the cut never touches a syllable
    g=np.arange(a,b,.005);return float(g[np.argmin([np.sqrt(np.mean(x[int((t-.01)*sr):int((t+.01)*sr)]**2)) for t in g])])
SEG=[(0,3.95),(20.45,quiet(21.8,22.1)),(22.05,quiet(44.72,45.1)),(51.80,quiet(68.45,68.9)),(quiet(69.8,70.12),quiet(70.95,71.25)),(71.15,quiet(74.6,75.1)),(81.20,quiet(87.25,87.8)),(89.15,quiet(96.4,97.0)),(103.45,105.4)]
SEG=[(q(a),q(b)) for a,b in SEG];OFF=[];o=0
for a,b in SEG:OFF.append(o);o+=b-a
TOT=o
def remap(t,pad=0):
    for (a,b),f in zip(SEG,OFF):
        if a-pad-1e-3<=t<b+1e-3:return f+t-a
# picture: [id, start on the old clock, clip, clip start]
P=[('s01e',0,0),('s02',2.12,.95),('s08',20.45,0),('s09',22.05,0),('s10',23.85,0),('s12',31.08,0),('s13',33.4,0),('s14',36.4,0),('s15p',39.5,0),('s16',42.9,0),('s19',51.80,0),('s20',54.72,0),('s21',56.25,0),('s22',58.75,0),('s23',60.1,0),('s24',63.4,0),('s25',66.35,0),('s02b',SEG[4][0],.4),('s28n',SEG[5][0],0),('s30h',81.2,0),('s31',83.85,0),('s33',89.2,0),('s33b',95.28,0),('s38',103.45,0)]
S=[dict(id=i,start=round(q(remap(t,.1)),4),clip_in=c) for i,t,c in P]
for i,s in enumerate(S):s['end']=S[i+1]['start'] if i+1<len(S) else round(TOT,4)
if __name__=='__main__':
    f=int(.008*sr);r=np.linspace(0,1,f);Y=[]
    for a,b in SEG:
        n=round((b-a)*sr);p=x[int(a*sr):int(a*sr)+n].copy();p=np.pad(p,(0,n-len(p)));p[:f]*=r;p[-f:]*=r[::-1];Y.append(p)
    y=np.concatenate(Y)[:-int(.12*sr)];sf.write(O+'/voice.wav',y,sr);N=[]
    for s in full['sentences']:
        ws=[dict(w,s=round(remap(w['s'],.05),3),e=round(remap(w['s'],.05)+w['e']-w['s'],3)) for w in s['words'] if remap(w['s'],.05) is not None and remap(min(w['e'],w['s']+.15)) is not None]
        if s['i']==19:ws=[w for w in ws if w['w'] in('Nobody','knows','for','sure.','But','your','name','is','special.')][:9]
        if s['i']==18:ws=[w for w in ws if w['w']!='Okay.']
        if not ws or s['i'] in(4,5,6,7,13,14,21,23,24):continue
        s=dict(s,words=ws,text=' '.join(w['w'] for w in ws))
        for k,v in(('s',ws[0]['s']),('start',ws[0]['s']),('e',ws[-1]['e']),('end',ws[-1]['e'])):
            if isinstance(s.get(k),(int,float)):s[k]=v
        N.append(s)
    for i,s in enumerate(N):s['i']=i+1
    full.update(sentences=N,seams=[round(v,3) for v in OFF[1:]],total=round(len(y)/sr,3));json.dump(full,open(O+'/timing.json','w'),indent=1)
    json.dump(S,open(O+'/shots.json','w'),indent=1);json.dump(S,open(V+'/hyperframes/shots.json','w'),indent=1);json.dump(dict(seg=SEG,off=OFF,total=TOT),open(V+'/seg.json','w'))
    lv=lambda t:round(float(20*np.log10(np.sqrt(np.mean(x[max(0,int((t-.01)*sr)):int((t+.01)*sr)]**2))+1e-9)));print('dB at cuts',[(round(a,2),lv(a),round(b,2),lv(b)) for a,b in SEG],'total',TOT)
    own=sum(s['end']-s['start'] for s in S if s['id'] in('s10','s13','s15p','s21','s24','s28n','s30h','s33','s38'));real=sum(s['end']-s['start'] for s in S if s['id'] in('s08','s12','s20','s22','s33b','s02b'));print('ours %.1f real %.1f'%(own/TOT*100,real/TOT*100))
    for s in S:print(s['id'],s['start'],round(s['end']-s['start'],2))
    for s in N:print(s['i'],s['words'][0]['s'],s['words'][-1]['e'],s['text'])
